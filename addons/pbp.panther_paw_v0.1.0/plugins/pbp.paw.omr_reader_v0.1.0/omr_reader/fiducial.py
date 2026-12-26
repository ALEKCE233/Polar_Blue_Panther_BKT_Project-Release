# -*- coding: utf-8 -*-
"""fiducial.py —— 四角实心定位块检测 + 透视校正到标准 A4@200DPI。

渲染端在四角各画一个实心黑方块（见 layout.fid_squares）。识别端检测 4 个
近似实心、近似正方形、面积在合理区间的轮廓，按 x±y 取四角，做透视变换。
"""
import cv2
import numpy as np

from . import layout


def find_fiducials(gray_img):
    """返回四角中心顺序点 (tl, tr, br, bl) 或 (None, status)。"""
    _, binary = cv2.threshold(gray_img, 0, 255,
                              cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    # 轻度闭运算，把印刷瑕疵连起来
    kernel = np.ones((3, 3), np.uint8)
    binary = cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel, iterations=2)

    contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    h, w = gray_img.shape
    area_total = float(w * h)

    candidates = []
    for cnt in contours:
        area = cv2.contourArea(cnt)
        if area < area_total * 0.00015 or area > area_total * 0.02:
            continue
        rect = cv2.minAreaRect(cnt)
        (rw, rh) = rect[1]
        if rw <= 0 or rh <= 0:
            continue
        ratio = max(rw, rh) / min(rw, rh)
        if ratio > 1.35:                      # 必须近似正方形
            continue
        # 实心度：轮廓面积 / 外接矩形面积
        fill = area / float(rw * rh)
        if fill < 0.62:                       # 实心块
            continue
        peri = cv2.arcLength(cnt, True)
        approx = cv2.approxPolyDP(cnt, 0.06 * peri, True)
        if len(approx) > 6:
            continue
        M = cv2.moments(cnt)
        if M["m00"] == 0:
            continue
        cx = M["m10"] / M["m00"]; cy = M["m01"] / M["m00"]
        # 排除明显不在四角区域的点
        if not (cx < w * 0.30 or cx > w * 0.70) or not (cy < h * 0.30 or cy > h * 0.70):
            continue
        candidates.append((cx, cy, area))

    if len(candidates) < 4:
        return None, "no_fiducial"

    # 优先选面积较大的若干候选，再按 x±y 取四角
    candidates.sort(key=lambda c: -c[2])
    pool = candidates[:12]

    tl = min(pool, key=lambda c: c[0] + c[1])
    br = max(pool, key=lambda c: c[0] + c[1])
    tr = max(pool, key=lambda c: c[0] - c[1])
    bl = min(pool, key=lambda c: c[0] - c[1])

    corners = np.float32([
        [tl[0], tl[1]], [tr[0], tr[1]], [br[0], br[1]], [bl[0], bl[1]]
    ])
    return corners, "ok"


def warp_to_standard(img, corners, target_size=None):
    W = layout.PAGE_W if target_size is None else target_size[0]
    H = layout.PAGE_H if target_size is None else target_size[1]
    fc = layout.fid_centers()
    # 目标点取四角定位块【中心】（与检测点一致）
    dst = np.float32([fc["tl"], fc["tr"], fc["br"], fc["bl"]])
    M = cv2.getPerspectiveTransform(corners, dst)
    warped = cv2.warpPerspective(img, M, (W, H), borderValue=(255, 255, 255))
    return warped, M


def detect_fiducials_and_warp(img):
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    corners, status = find_fiducials(gray)
    if status != "ok":
        return None, None, status
    warped, _ = warp_to_standard(img, corners)
    return warped, corners, "ok"
