# -*- coding: utf-8 -*-
"""qr_id.py —— 学生身份二维码（cv2.QRCodeDetector 解码 + 载荷构建）。

QR 载荷（JSON，紧凑）：
  v      布局版本（layout.LAYOUT_VERSION）
  sid    学生学号
  sub    考试科目（学科大字标题）
  test   考试名称
  date   考试日期/时间
  aid    考核 ID（科目+考试名+日期派生，用于把卡面与快照/题目匹配）
  p/t    第 p 页 / 共 t 页
"""
import cv2
import json

from . import layout


def _detector():
    return cv2.QRCodeDetector()


def decode_qr(warped_img):
    """从校正后的卡面图解码 QR；返回 dict 或 None。"""
    gray = cv2.cvtColor(warped_img, cv2.COLOR_BGR2GRAY)
    detector = _detector()

    candidates = []
    # 1) 直接整页解码
    try:
        data, points, _ = detector.detectAndDecode(gray)
        if data:
            candidates.append(data)
    except Exception:
        pass

    # 2) 固定 QR 位裁剪后再解（提高拍照/阴影下的成功率）；
    #    并尝试放大 2x 与二值化版本，覆盖轻微模糊/透视残留。
    if not candidates:
        try:
            qx, qy, qw, qh = layout.QR_BOX
            pad = 28
            x0 = max(0, qx - pad); y0 = max(0, qy - pad)
            x1 = min(gray.shape[1], qx + qw + pad); y1 = min(gray.shape[0], qy + qh + pad)
            roi = gray[y0:y1, x0:x1]
            for variant in (roi,
                            cv2.resize(roi, None, fx=2, fy=2,
                                       interpolation=cv2.INTER_CUBIC)):
                d2, _, _ = detector.detectAndDecode(variant)
                if d2:
                    candidates.append(d2)
                    break
                try:
                    _, bw = cv2.threshold(variant, 0, 255,
                                          cv2.THRESH_BINARY + cv2.THRESH_OTSU)
                    d3, _, _ = detector.detectAndDecode(bw)
                    if d3:
                        candidates.append(d3)
                        break
                except Exception:
                    pass
        except Exception:
            pass

    # 3) 多 QR（批量照片）兜底
    if not candidates:
        try:
            ok, datas, _, _ = detector.detectAndDecodeMulti(gray)
            if ok and datas:
                candidates.extend([d for d in datas if d])
        except Exception:
            pass

    if not candidates:
        return None
    return parse_payload(candidates[0])


def parse_payload(data):
    """把 QR 文本解析为统一字段（兼容旧 4 字段载荷）。"""
    try:
        q = json.loads(data)
        if isinstance(q, dict):
            return {
                "raw": data,
                "version": q.get("v", ""),
                "student_id": q.get("sid") or q.get("student_id"),
                "subject": q.get("sub", ""),
                "test_name": q.get("test", ""),
                "date": q.get("date", ""),
                "assessment_id": q.get("aid") or q.get("assessment_id"),
                "page_no": q.get("p") or q.get("page_no", 1),
                "page_total": q.get("t") or q.get("page_total", 1),
            }
    except (json.JSONDecodeError, TypeError):
        pass
    return {"raw": data, "student_id": data, "page_no": 1, "page_total": 1,
            "subject": "", "test_name": "", "date": "", "assessment_id": None}


def build_qr_payload(student_id, assessment_id, page_no=1, page_total=1,
                     subject="", test_name="", date=""):
    """构建 QR 码内容（供打印用）。"""
    return json.dumps({
        "v": layout.LAYOUT_VERSION,
        "sid": str(student_id),
        "sub": str(subject),
        "test": str(test_name),
        "date": str(date),
        "aid": assessment_id,
        "p": int(page_no),
        "t": int(page_total),
    }, ensure_ascii=False, separators=(",", ":"))
