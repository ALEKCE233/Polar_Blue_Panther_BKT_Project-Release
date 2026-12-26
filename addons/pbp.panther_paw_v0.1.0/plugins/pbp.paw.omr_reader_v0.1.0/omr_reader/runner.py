# -*- coding: utf-8 -*-
"""OMR 答题卡识别插件入口（v0.2：与 layout 几何严格对齐，真实可判卷）。

管线：
  解码图片 → 四角定位块透视校正到 A4@200DPI → 解 QR 身份/页码
  → 按 layout 取该页气泡 → 逐题填涂判分（空涂/多涂/低置信标黄）
  → 主观题（含判断题书写线）与争议题裁题块（base64）派教师。

同时提供答题卡渲染：render_sheet_pdf / render_sheet_png（PIL+qrcode）。
OpenCV / numpy / Pillow / qrcode 均为懒加载，缺依赖时不影响插件加载。
"""
import base64

from . import fiducial
from . import bubbles
from . import qr_id
from . import cropper
from . import layout

cv2 = None
np = None


def _require_cv():
    global cv2, np
    if cv2 is None:
        try:
            import cv2 as _cv2
            import numpy as _np
            cv2, np = _cv2, _np
        except Exception:
            raise RuntimeError(
                "未安装 OpenCV/numpy，请在底座便携 Python 或离线包中安装 "
                "opencv-python-headless 与 numpy 后再进行 OMR 识别。")


def _clean_item(item):
    """去掉内部字段后再返回给前端。"""
    out = {k: v for k, v in item.items() if k != "_entry"}
    return out


class OmrReader:
    """OMR 答题卡识别插件。"""

    def __init__(self, registry, host_addon):
        self.registry = registry
        self.host_addon = host_addon
        self.namespace = "pbp.plugins.paw.omr"

    def on_load(self):
        self.registry.register(self.namespace, "recognize_batch", self.recognize_batch)
        self.registry.register(self.namespace, "recognize_single", self.recognize_single)
        self.registry.register(self.namespace, "render_sheet_pdf", self.render_sheet_pdf)
        self.registry.register(self.namespace, "render_sheet_png", self.render_sheet_png)
        print("[OMR] 答题卡识别插件已加载（管线 v0.2：几何对齐 + 真实判卷）")

    def on_unload(self):
        self.registry.unregister_namespace(self.namespace)

    # ---------------- 识别 ----------------
    def recognize_single(self, image_b64, card_profile, answer_key=None, expected=None):
        try:
            _require_cv()
            raw = base64.b64decode(image_b64)
            nparr = np.frombuffer(raw, np.uint8)
            img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            if img is None:
                return {"ok": False, "error": "图片解码失败"}

            warped, corners, status = fiducial.detect_fiducials_and_warp(img)
            if status != "ok":
                return {"ok": False, "error": "定位失败（未找到四角定位块）：%s" % status,
                        "status": status}

            qr = qr_id.decode_qr(warped)
            student_id = qr.get("student_id") if qr else None
            page_no = int(qr.get("page_no") or 1) if qr else 1

            lay = layout.compute_layout(card_profile)
            page_idx = min(max(page_no - 1, 0), len(lay["pages"]) - 1)
            page = lay["pages"][page_idx]

            results, disputed = bubbles.judge_page(warped, page)

            # 自动判分（高置信、有答案键）
            auto_judged = [_clean_item(r) for r in results
                           if r["score"] in (0, 1) and r["dispute_type"] == "none"]
            dispute_queue = [cropper.crop_dispute(warped, r, page_no) for r in disputed]
            dispute_queue = [d for d in dispute_queue if d]

            subjective_blocks = [
                cropper.crop_subjective(warped, b, page_no)
                for b in page.get("subjective", [])
            ]
            # 判断题勾选“题后加横线”的书写线：√× 客观判 + 书写内容派教师
            for e in page.get("objective", []):
                reg = e.get("judge_line_region")
                if reg:
                    subjective_blocks.append(cropper.crop_subjective(warped, reg, page_no))
            subjective_blocks = [b for b in subjective_blocks if b]

            # 身份 / 考核匹配（科目 + 日期 + 考核 ID）
            match = self._identity_match(qr, card_profile) if qr else {"matched": False}
            expected_meta = expected or {}

            answers = []
            for r in results:
                answers.append({
                    "item_id": r["item_id"], "module_id": r.get("module_id", ""),
                    "type": r["type"], "score": r["score"],
                    "confidence": r["confidence"], "dispute_type": r["dispute_type"],
                    "filled": r["filled"], "ambiguous": r["ambiguous"],
                    "expected": r["expected"],
                    "ratios": {o["label"]: o["ratio"] for o in r["options"]},
                })

            return {
                "ok": True,
                "student_id": student_id,
                "page_no": page_no,
                "page_total": (qr.get("page_total") if qr else len(lay["pages"])),
                "qr": qr,
                "identity_source": "qr" if qr and student_id else "unconfirmed",
                "match": match,
                "answers": answers,
                "auto_judged": auto_judged,
                "dispute_queue": dispute_queue,
                "subjective_blocks": subjective_blocks,
            }
        except Exception as e:
            return {"ok": False, "error": "识别异常: %s" % e}

    def _identity_match(self, qr, profile):
        """核对 QR 中的科目/日期/考核 ID 是否与当前模板一致。"""
        reasons = []
        subj = str(profile.get("subject") or profile.get("test_name") or "").strip()
        date = str(profile.get("date") or "").strip()
        if qr.get("subject") and subj and qr["subject"] != subj:
            reasons.append("科目不一致(卡:%s/模板:%s)" % (qr["subject"], subj))
        if qr.get("date") and date and qr["date"] != date:
            reasons.append("日期不一致(卡:%s/模板:%s)" % (qr["date"], date))
        want_aid = layout.assessment_id(profile)
        qr_aid = qr.get("assessment_id")
        if qr_aid not in (None, "") and want_aid is not None and str(qr_aid) != str(want_aid):
            reasons.append("考核ID不一致")
        return {"matched": not reasons, "reasons": reasons,
                "expected_aid": want_aid, "card_aid": qr_aid}

    def recognize_batch(self, card_profile, images_b64_list, answer_key=None, expected=None):
        results, errors = [], []
        for i, img_b64 in enumerate(images_b64_list):
            r = self.recognize_single(img_b64, card_profile, answer_key, expected)
            if r.get("ok"):
                results.append(r)
            else:
                errors.append({"index": i, "error": r.get("error", "unknown")})
        return {
            "ok": True,
            "total": len(images_b64_list),
            "success": len(results),
            "failed": len(errors),
            "results": results,
            "errors": errors,
        }

    # ---------------- 渲染 ----------------
    def _renderer(self):
        from . import sheet_render
        return sheet_render

    def render_sheet_pdf(self, card_profile, student_ids):
        """合成为多名学生的答题卡 PDF（base64）。"""
        try:
            sr = self._renderer()
            data = sr.render_pdf_bytes(card_profile, student_ids or [""])
            return {"ok": True, "format": "pdf", "mime": "application/pdf",
                    "count": len(student_ids or []),
                    "data_b64": base64.b64encode(data).decode("ascii")}
        except Exception as e:
            return {"ok": False, "error": "答题卡渲染失败: %s" % e}

    def render_sheet_png(self, card_profile, student_id="", page_no=1):
        """渲染单页 PNG（base64，用于网页预览）。"""
        try:
            sr = self._renderer()
            return {"ok": True, "format": "png", "mime": "image/png",
                    "data_b64": sr.render_png_b64(card_profile, student_id, page_no)}
        except Exception as e:
            return {"ok": False, "error": "答题卡渲染失败: %s" % e}
