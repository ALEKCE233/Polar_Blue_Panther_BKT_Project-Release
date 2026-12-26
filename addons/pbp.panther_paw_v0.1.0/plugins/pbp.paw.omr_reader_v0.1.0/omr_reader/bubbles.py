# -*- coding: utf-8 -*-
"""bubbles.py —— 按 layout 几何采样气泡填涂，并对照答案判分。

关键：
  * 每个气泡框由 layout 给出（带自由选项标签），识别端不再假定 A..H 全局字母。
  * 方括号框内印有选项字，因此采样时把 ROI 向内收缩，避开边框；
    用灰度阈值统计“暗像素占比”，并以高阈值区分印刷字（低占比）与填涂（高占比）。
  * 单/多选、空涂、多涂、低置信（灰区）统一判出，争议交教师复核。
"""
import cv2
import numpy as np

from . import layout

DARK_THRESHOLD = 160     # 灰度低于该值视为“暗”（笔迹/印刷）


def _shrink(box, frac=0.26):
    x, y, w, h = box
    dx = int(w * frac); dy = int(h * frac)
    return (x + dx, y + dy, w - 2 * dx, h - 2 * dy)


def bubble_fill_ratio(warped_img, box):
    """返回 (暗像素占比, 状态)。状态：empty / ambiguous / filled。"""
    x, y, w, h = [int(v) for v in _shrink(box)]
    if w <= 2 or h <= 2:
        return 0.0, "empty"
    roi = warped_img[y:y + h, x:x + w]
    if roi.size == 0:
        return 0.0, "empty"
    gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
    dark = int((gray < DARK_THRESHOLD).sum())
    ratio = dark / float(gray.size)
    if ratio >= layout.FILL_FILLED:
        return round(ratio, 3), "filled"
    if ratio >= layout.FILL_AMBIG:
        return round(ratio, 3), "ambiguous"
    return round(ratio, 3), "empty"


def sample_page(warped_img, page):
    """对一页的客观题逐选项采样，返回带 ratios/status 的 entry 列表。"""
    out = []
    for e in page.get("objective", []):
        opts = []
        for o in e["options"]:
            ratio, status = bubble_fill_ratio(warped_img, o["box"])
            opts.append({"label": o["label"], "ratio": ratio, "status": status,
                         "box": o["box"]})
        out.append({
            "item_id": e["item_id"], "type": e["type"], "module_id": e.get("module_id", ""),
            "score": e.get("score", 0), "choice_mode": e.get("choice_mode", "single"),
            "answer": e.get("answer", ""), "judge_line_box": e.get("judge_line_box"),
            "options": opts,
        })
    return out


def _expected_set(entry):
    """把 entry.answer 解析为期望选中标签集合（与 options 标签对齐）。"""
    labels = [o["label"] for o in entry["options"]]
    ans = str(entry.get("answer") or "").strip()
    if not ans:
        return None
    if ("," in ans) or ("，" in ans):
        toks = [t.strip() for t in ans.replace("，", ",").split(",") if t.strip()]
        return set(t for t in toks if t in labels)
    if all(len(o) <= 1 for o in labels):
        return set(ch for ch in ans.replace(" ", "").upper() if ch in labels)
    return set([ans]) if ans in labels else set()


def judge_page(warped_img, page):
    """对一页客观题判分；返回 (results, disputed_entries)。"""
    sampled = sample_page(warped_img, page)
    results, disputed = [], []
    for e in sampled:
        labels = [o["label"] for o in e["options"]]
        marked = [o["label"] for o in e["options"] if o["status"] == "filled"]
        ambiguous = [o["label"] for o in e["options"] if o["status"] == "ambiguous"]
        expected = _expected_set(e)

        item = {
            "item_id": e["item_id"], "module_id": e.get("module_id", ""),
            "type": e["type"], "filled": marked, "ambiguous": ambiguous,
            "expected": sorted(expected) if expected else [],
            "score": None, "confidence": 1.0, "dispute_type": "none",
            "options": [{"label": o["label"], "ratio": o["ratio"], "status": o["status"]}
                        for o in e["options"]],
            "_entry": e,
        }

        multi_mode = e["choice_mode"] in ("multi", "indef")
        if ambiguous:
            item["dispute_type"] = "low_confidence"
            item["confidence"] = 0.5
        elif not marked:
            item["dispute_type"] = "empty"
            item["confidence"] = 1.0
        elif not multi_mode and len(marked) > 1:
            item["dispute_type"] = "multi_fill"
            item["confidence"] = 1.0
        else:
            chosen = set(marked)
            if expected is None:
                # 无答案键：只记录填涂，不判分（不阻断）
                item["score"] = None
                item["confidence"] = 0.6
            else:
                item["score"] = 1 if chosen == expected else 0
                item["confidence"] = 0.97 if not ambiguous else 0.6

        if item["dispute_type"] != "none":
            disputed.append(item)
        results.append(item)
    return results, disputed
