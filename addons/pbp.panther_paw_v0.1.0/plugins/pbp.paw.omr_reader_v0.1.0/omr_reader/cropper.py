# -*- coding: utf-8 -*-
"""cropper.py —— 三态分流的题块裁剪（输出 base64 JPEG，供电子阅卷台展示）。

① 客观题高置信：自动判分（runner 处理）
② 争议客观题（空涂/多涂/低置信）：裁该行气泡小图，标黄复核
③ 主观题（填空/简答/写作/判断题书写线）：裁作答区，派教师阅卷
"""
import cv2
import base64
import uuid


def _to_jpeg_b64(crop_img, quality=82):
    if crop_img is None or crop_img.size == 0:
        return None
    ok, buf = cv2.imencode(".jpg", crop_img,
                           [int(cv2.IMWRITE_JPEG_QUALITY), quality])
    if not ok:
        return None
    return base64.b64encode(buf.tobytes()).decode("ascii")


def _safe_crop(warped, box, pad=18):
    x, y, w, h = [int(v) for v in box]
    H, W = warped.shape[:2]
    x0 = max(0, x - pad); y0 = max(0, y - pad)
    x1 = min(W, x + w + pad); y1 = min(H, y + h + pad)
    return warped[y0:y1, x0:x1]


def crop_subjective(warped, block, page_no=1, zoom=1):
    """裁剪主观题作答区（含题头）。block 为 layout 输出的 subjective 条目。"""
    x, y, w, h = block["box"]
    # 向上含题头（label_y），向下留 12px
    y0 = min(y, int(block.get("label_y", y))) - 8
    box = (x, max(0, y0), w, (y + h) - max(0, y0) + 12)
    crop = _safe_crop(warped, box, pad=10)
    if zoom and zoom != 1:
        crop = cv2.resize(crop, None, fx=zoom, fy=zoom,
                          interpolation=cv2.INTER_CUBIC)
    img = _to_jpeg_b64(crop)
    if not img:
        return None
    return {
        "region_id": block.get("region_id", block["item_id"]),
        "item_id": block["item_id"],
        "type": block.get("type"),
        "sub_type": block.get("sub_type"),
        "module_id": block.get("module_id", ""),
        "full_score": block.get("full_score", 0),
        "page_no": page_no,
        "image_b64": img,
        "grading_id": "%s#%s" % (block["item_id"], uuid.uuid4().hex[:6]),
        "status": "pending",
    }


def _entry_row_box(entry):
    """取一道客观题整行（题号+全部选项+判断横线）的外框。"""
    boxes = [o["box"] for o in entry["options"]]
    x0 = min(b[0] for b in boxes) - 40
    y0 = min(b[1] for b in boxes) - 6
    x1 = max(b[0] + b[2] for b in boxes) + 6
    y1 = max(b[1] + b[3] for b in boxes) + 6
    jl = entry.get("judge_line_box")
    if jl:
        x1 = max(x1, jl[0] + jl[2]); y1 = max(y1, jl[1] + jl[3])
    return (x0, y0, x1 - x0, y1 - y0)


def crop_dispute(warped, item, page_no=1):
    """裁剪争议客观题的整行小图（放大 2 倍便于复核）。"""
    entry = item.get("_entry")
    if entry is None:
        return None
    crop = _safe_crop(warped, _entry_row_box(entry), pad=8)
    crop = cv2.resize(crop, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
    img = _to_jpeg_b64(crop)
    # 争议题满分取题配置（layout entry.score）；判分阶段 item.score 在争议时为
    # None，不能用 `item.get("score") or 1`，否则满分被误写成 1。
    full = entry.get("score") or item.get("score") or 1
    return {
        "region_id": item["item_id"],
        "item_id": item["item_id"],
        "module_id": item.get("module_id", ""),
        "type": item.get("type"),
        "full_score": full,
        "is_dispute": True,
        "dispute_type": item.get("dispute_type"),
        "filled": item.get("filled", []),
        "ambiguous": item.get("ambiguous", []),
        "expected": item.get("expected", []),
        "page_no": page_no,
        "image_b64": img,
        "status": "pending",
    }
