# -*- coding: utf-8 -*-
"""layout.py —— Panther-Paw OMR 答题卡的【唯一几何真源】。

v2（pp-omr-2）：与采集台“答题卡编辑器”同形状。
  * 编辑器（ui/panel.js 的 buildCardHTML）是卡面形制的权威：按题目顺序连续排版，
    客观题攒成 columns 列网格，遇到主观题先把已攒的客观题刷成一张网格、再插入该
    主观题作答块，之后的客观题另起新网格。v2 把这一“流式交错”逻辑在 OMR 几何里
    1:1 复刻，不再是“客观题先排完、主观题另起页”。
  * OMR 相对编辑器额外叠加的只有识别必需的东西：四角实心定位块、固定二维码位、
    页脚页码。其余题面（方括号选项、判断横线、填空横线、简答框、方格/横线纸）与
    编辑器完全一致。

设计原则（不变）：
  * 渲染端（sheet_render.py）按本模块给出的像素坐标绘制答题卡；
  * 识别端（runner / bubbles / cropper）对透视校正后的卡面，同样按本模块的
    坐标取气泡框与主观题框。两端共用同一套几何，因此“印出来的”与“识别的”严格对齐。
  * 标准卡面：A4 @200DPI，PAGE_W x PAGE_H = 1654 x 2339。
  * 纯标准库、无 cv2/numpy 依赖，渲染端与识别端都可安全导入。

坐标约定：所有 box 均为 (x, y, w, h)，原点在左上角，单位 200DPI 像素。
"""
import zlib

LAYOUT_VERSION = "pp-omr-2"


def assessment_id(profile):
    """确定性考核 ID（科目+考试名+日期，crc32，跨进程一致）。"""
    subj = str(profile.get("subject") or "").strip()
    test = str(profile.get("test_name") or "").strip()
    date = str(profile.get("date") or "").strip()
    raw = "%s|%s|%s" % (subj, test, date)
    return zlib.crc32(raw.encode("utf-8")) % (10 ** 10)

# A4 @200DPI
PAGE_W = 1654
PAGE_H = 2339

# 页边距 / 定位块
MARGIN = 72
FID_SIDE = 60            # 四角实心定位块边长
FID_INSET = 92           # 定位块中心到页边的距离
BORDER_PAD = 60          # 细边框到页边的距离

# 卡头（每页右上角固定 QR；QR 底边 362，故所有页正文统一从 410 开始）
QR_BOX = (PAGE_W - MARGIN - 230, 132, 230, 230)   # 右上角固定二维码位
HEADER_Y = 150
SUBJECT_Y = 168
INFO_Y = 320
SEPARATOR_Y = 388

# 正文区（客观/主观共用一条从上到下的流式光标）
CONTENT_TOP = 410
OBJ_TOP = 410           # 兼容旧名
SUB_TOP = 410
CONTENT_BOTTOM = PAGE_H - 130      # 2209，避开底部四角定位块（顶边 2217）
OBJ_BOTTOM = CONTENT_BOTTOM
SUB_BOTTOM = CONTENT_BOTTOM
CONTENT_LEFT = 120
CONTENT_RIGHT = PAGE_W - 120
CONTENT_W = CONTENT_RIGHT - CONTENT_LEFT
BUBBLE_LINE_H = 40
OBJ_ROW_H = 52          # 每道客观题占一行（含可能的两行气泡）
SUB_GAP = 14            # 主观题块之间的间距
CELL_PAD = 8

# 主观题行 / 网格几何
SUB_LINE_H = 36
CHAR_W = 15              # 填空横线：每字符约 15px
SHORT_ROW_H = 38
SQUARE_MAX = 34          # 方格最大边长
LINE_GAP = 34

# 简答题素材图（嵌入“作答矩形内部”）几何常量（A4 @200DPI）
SHORT_IMG_PAD = 14       # 图片距作答框内边距
SHORT_IMG_GAP = 10       # 自动堆叠图片间距
SHORT_IMG_W_FRAC = 0.36  # 图片默认占作答框内宽比例
SHORT_IMG_MAX_H = 250    # 图片最大高度（px），防止竖长图把作答区撑爆


def _img_float(v, default, lo, hi):
    """容错读取浮点字段：非法/超界回退并夹取。"""
    try:
        f = float(v)
        if f != f:  # NaN
            return default
        return max(lo, min(hi, f))
    except (TypeError, ValueError):
        return default


def short_image_specs(it, box_w):
    """简答题素材图的纯几何规格（不解码图片，只做几何）。

    每张图字段：
      fw     —— 占作答框内宽比例
      ar     —— 自然宽高比（width/height）
      fx/fy  —— 相对框内可移动范围的位置（0~1）；任一 <0 表示“自动堆叠”（未手动拖过）
      iw/ih  —— 像素宽 / 高（按 200DPI 几何）
      auto   —— 是否自动堆叠位置
      src    —— 原始图片 dict（含 dataURL）
    """
    specs = []
    inner_w = max(40.0, float(box_w) - 2 * SHORT_IMG_PAD)
    for im in (it.get("images") or []):
        if not isinstance(im, dict):
            continue
        fw = _img_float(im.get("fw"), SHORT_IMG_W_FRAC, 0.10, 0.95)
        ar = _img_float(im.get("ar"), 1.8, 0.3, 6.0)
        try:
            fx = float(im.get("fx", -1))
            fy = float(im.get("fy", -1))
        except (TypeError, ValueError):
            fx = fy = -1.0
        # 显式缩放百分比（1~1000，100=默认；在 fw 基准宽上再乘 scale）
        try:
            scale = int(round(float(im.get("scale", 100))))
        except (TypeError, ValueError):
            scale = 100
        scale = max(1, min(1000, scale))
        auto = fx < 0 or fy < 0
        iw = inner_w * fw * (scale / 100.0)
        ih = iw / ar
        if auto and ih > SHORT_IMG_MAX_H:
            # 自动堆叠图夹最大高度，防止放大图把作答区撑爆；手动图在 positions 夹框
            ih = float(SHORT_IMG_MAX_H)
            iw = ih * ar
        specs.append({"fw": fw, "ar": ar, "fx": fx, "fy": fy, "scale": scale,
                      "iw": iw, "ih": ih, "auto": auto, "src": im})
    return specs


def short_auto_band_h(specs):
    """自动堆叠图片在作答框顶部预留的总高度（手动拖动的图不预留，浮于横格之上）。"""
    auto = [s for s in specs if s["auto"]]
    if not auto:
        return 0
    h = SHORT_IMG_PAD
    for s in auto:
        h += s["ih"] + SHORT_IMG_GAP
    return max(0, h - SHORT_IMG_GAP) + SHORT_IMG_PAD


def short_image_positions(specs, bx, by, bw, bh):
    """计算每张图在作答框内的左上角像素坐标（bx/by 为框左上角，bw/bh 为框尺寸）。

    自动图：框顶自上而下依次排列；手动图：按 fx/fy 落在框内可移动范围，且夹取不越界。
    """
    positions = []
    inner_w = max(1.0, bw - 2 * SHORT_IMG_PAD)
    inner_h = max(1.0, bh - 2 * SHORT_IMG_PAD)
    auto_y = by + SHORT_IMG_PAD
    for s in specs:
        iw, ih = s["iw"], s["ih"]
        if s["auto"]:
            px = bx + SHORT_IMG_PAD
            py = auto_y
            auto_y += ih + SHORT_IMG_GAP
            # 自动图已夹 MAXH；这里再夹取保证不越过框底
            if py + ih > by + bh - SHORT_IMG_PAD:
                ih = max(1.0, by + bh - SHORT_IMG_PAD - py)
        else:
            # 手动图尊重缩放（可能比框大）：图比框大时 (inner-iw) 为负，fx/fy 平移只露
            # 框内一块（渲染端按 body 矩形裁剪，不覆盖框外题目）；比框小时在框内拖动。
            fx = max(0.0, min(1.0, s["fx"]))
            fy = max(0.0, min(1.0, s["fy"]))
            px = bx + SHORT_IMG_PAD + fx * (inner_w - iw)
            py = by + SHORT_IMG_PAD + fy * (inner_h - ih)
        positions.append((px, py, iw, ih))
    return positions


# 填涂判定阈值（暗像素占内框比例）。内框内印的选项字最高约 0.33，
# 学生整格涂满约 0.95~1.0，二者留安全间隔：
FILL_FILLED = 0.60       # >= 判为已涂
FILL_AMBIG = 0.42        # [FILL_AMBIG, FILL_FILLED) 灰区，低置信 -> 黄标复核


def fid_centers():
    """返回四角定位块中心 (tl, tr, br, bl)。"""
    c = FID_INSET
    return {
        "tl": (c, c),
        "tr": (PAGE_W - c, c),
        "br": (PAGE_W - c, PAGE_H - c),
        "bl": (c, PAGE_H - c),
    }


def fid_squares():
    """返回四角实心定位块的外接矩形 (x, y, w, h)（边长 FID_SIDE）。"""
    s = FID_SIDE
    out = {}
    for name, (cx, cy) in fid_centers().items():
        out[name] = (cx - s // 2, cy - s // 2, s, s)
    return out


def _norm_item_list(profile):
    """从归一化 profile 取题目；兼容旧模板（answer_key + subjective_regions）。"""
    items = profile.get("items")
    if isinstance(items, list) and items:
        return items
    # 旧模板：无 items 时，用 answer_key 造客观题（逐题 A..H）
    key = profile.get("answer_key", [])
    n = int(profile.get("num_items", len(key) or 10))
    gopts = int(profile.get("options_per_item", 4))
    out = []
    for i in range(n):
        ak = key[i] if i < len(key) else {}
        ans = ak.get("answer", "") if isinstance(ak, dict) else ""
        opts = [chr(ord("A") + j) for j in range(gopts)]
        out.append({
            "item_id": "Q%d" % (i + 1), "type": "choice", "kind": "objective",
            "options": opts, "choice_mode": "single", "answer": ans or "",
            "module_id": "", "judge_line": False,
        })
    return out


def objective_items(items):
    return [it for it in items if it.get("type") in ("choice", "judge")]


def subjective_items(items):
    return [it for it in items if it.get("type") in ("blank", "short", "write")]


def judge_line_items(items):
    """判断题勾选“题后加横线”的：√× 客观判读 + 横线书写派教师。"""
    return [it for it in items if it.get("type") == "judge" and it.get("judge_line")]


def _option_labels(it):
    if it.get("type") == "judge":
        return ["√", "×"]
    opts = it.get("options") or []
    labels = [str(o) for o in opts]
    return labels[:8] if labels else ["A", "B", "C", "D"]


def _bubble_geom_for_cell(x, y, w, labels):
    """在一个客观题单元格内排布选项气泡；必要时折成两行。

    返回 (boxes, line_count)：boxes 为与 labels 等长的 (x,y,w,h) 列表。
    """
    n = len(labels)
    inner_w = w - CELL_PAD * 2
    # 题号约占 34px
    avail = inner_w - 40
    gap = 8
    size = min(30, int((avail - gap * (n - 1)) / n))
    if size < 18:
        # 一行放不下，折两行
        per_line = max(1, int((avail + gap) / (18 + gap)))
        size = 18
        boxes = []
        for k in range(n):
            line = k // per_line
            col = k % per_line
            bx = x + CELL_PAD + 40 + col * (size + gap)
            by = y + 8 + line * (size + 6)
            boxes.append((bx, by, size, size))
        return boxes, 2
    boxes = []
    for k in range(n):
        bx = x + CELL_PAD + 40 + k * (size + gap)
        by = y + (BUBBLE_LINE_H - size) // 2
        boxes.append((bx, by, size, size))
    return boxes, 1


def _build_objective_row(row_items, y, cell_w):
    """把一行（最多 columns 道）客观题排在 y 上，返回 layout entry 列表。"""
    entries = []
    for idx, it in enumerate(row_items):
        x = int(CONTENT_LEFT + idx * cell_w)
        labels = _option_labels(it)
        boxes, line_count = _bubble_geom_for_cell(x, y, int(cell_w), labels)
        entry = {
            "item_id": str(it.get("item_id") or ("Q%d" % (idx + 1))),
            "type": it.get("type", "choice"),
            "module_id": str(it.get("module_id") or ""),
            "score": it.get("score", 0),
            "choice_mode": it.get("choice_mode", "single"),
            "answer": str(it.get("answer") or ""),
            "options": [{"label": labels[k], "box": boxes[k]} for k in range(len(labels))],
            "judge_line_box": None,
        }
        # 判断题后加横线：横线就在该单元格内 √× 之后（或第二行）
        if it.get("type") == "judge" and it.get("judge_line"):
            line_len = int(it.get("judge_line_len") or 18)
            lw = max(40, min(int(cell_w) - 40, line_len * 14))
            if line_count == 1:
                ly = y + BUBBLE_LINE_H - 6
                lx = x + CELL_PAD + 40 + 2 * (30 + 8) + 8
            else:
                ly = y + 8 + 2 * (18 + 6) + 6
                lx = x + CELL_PAD + 40
            entry["judge_line_box"] = (int(lx), int(ly), int(lw), 16)
            # 派教师的“√× + 书写线”题块（与客观题同页，几何随该单元格走）
            first = boxes[0]
            rx = int(x + CELL_PAD)
            ry = int(first[1] - 8)
            rx2 = max(int(lx + lw), int(boxes[-1][0] + boxes[-1][2]))
            entry["judge_line_region"] = {
                "region_id": "%s:line" % str(it.get("item_id")),
                "item_id": str(it.get("item_id")),
                "type": "judge",
                "sub_type": "judge_line",
                "module_id": str(it.get("module_id") or ""),
                "full_score": 0,
                "label_y": ry,
                "box": (rx, ry, rx2 - rx, 50),
            }
        entries.append(entry)
    return entries


# ---------------- 主观题块 ----------------

def _subjective_body(it, y):
    """计算主观题在 y 处的题块（含题头 label_y + 正文 box），返回 (block, total_h)。

    与编辑器 buildCardHTML 的留白/行数保持同一口径；超长（如写作大页）会被
    compute_layout 调用 _clamp_block 截到一页可容纳。
    """
    t = it.get("type")
    x = CONTENT_LEFT
    w = CONTENT_W
    head = 34
    body_y = y + head

    if t == "blank":
        bc = max(1, min(10, int(it.get("blank_count", 1))))
        body_h = bc * SUB_LINE_H
    elif t == "short":
        rows = max(1, min(40, int(it.get("answer_rows", 4))))
        # 简答题作答区：一个完整矩形，自动堆叠图片在顶部预留图片带，
        # 书写横格排在图片带下方；手动拖动的图不额外预留（浮于横格上，由白底遮盖）。
        specs = short_image_specs(it, w)
        body_h = rows * SHORT_ROW_H + short_auto_band_h(specs)
    elif t == "write":
        rr = max(1, min(40, int(it.get("paper_rows", 12))))
        body_h = rr * LINE_GAP
    else:
        body_h = 80

    block = {
        "region_id": str(it.get("item_id")),
        "item_id": str(it.get("item_id")),
        "type": t,
        "sub_type": t,
        "module_id": str(it.get("module_id") or ""),
        "full_score": it.get("score", 0),
        "box": (x, body_y, w, body_h),
        "label_y": y,
        "ref": it,
    }
    return block, head + body_h


def _clamp_block(it, y, max_total):
    """把单个主观题块截到一页可容纳高度（目前主要裁写作行数/简答行数）。"""
    t = it.get("type")
    head = 34
    max_body = max(2 * LINE_GAP, max_total - head)
    if t == "blank":
        bc = max(1, min(10, int((max_body - head) // SUB_LINE_H)))
        it = dict(it, blank_count=bc)
    elif t == "short":
        rows = max(1, int((max_body - head) // SHORT_ROW_H))
        it = dict(it, answer_rows=rows)
    elif t == "write":
        rr = max(1, int((max_body - head) // LINE_GAP))
        it = dict(it, paper_rows=rr)
    block, _ = _subjective_body(it, y)
    return block


def _build_blank_row(row_items, y, per_row):
    """把一行（最多 per_row 道）填空题排在 y 上，返回 (block, total_h)。

    每道填空题占一个等宽单元格：题头（题号 + 分值）在上方，其下按该题
    blank_count 画横线；整行高度取各题 blank_count 的最大值。列宽固定按
    per_row 平分（即使最后一组不足 per_row 道也不拉伸），与编辑器
    flushBlank 补空 td 的均摊口径一致。block 类型为 blank_row，由
    sheet_render._draw_subjective 的同名分支绘制。
    """
    n = max(1, int(per_row))
    cell_w = CONTENT_W / n
    head = 34
    max_bc = 1
    cells = []
    for idx, it in enumerate(row_items):
        bc = max(1, min(10, int(it.get("blank_count", 1))))
        max_bc = max(max_bc, bc)
        cx = CONTENT_LEFT + idx * cell_w
        # 题号约占 40px；横线至少 40px，至多填满单元格剩余宽
        line_w = int(max(40, min(cell_w - 44,
                                 int(it.get("line_len", 18)) * CHAR_W)))
        cells.append({
            "item_id": str(it.get("item_id") or ("Q%d" % (idx + 1))),
            "score": it.get("score", 0),
            "x": int(cx), "w": int(cell_w),
            "blank_count": bc,
            "line_w": line_w,
        })
    body_h = max_bc * SUB_LINE_H
    block = {
        "region_id": "blankrow:%s" % cells[0]["item_id"],
        "item_id": cells[0]["item_id"],
        "type": "blank_row",
        "sub_type": "blank_row",
        "module_id": "",
        "full_score": 0,
        "box": (CONTENT_LEFT, int(y + head), CONTENT_W, body_h),
        "label_y": int(y),
        "cells": cells,
    }
    return block, head + body_h


def _stream_tokens(items, columns, blank_per_row=1):
    """按题目顺序生成流单元：('row', [客观题...])、('blankrow', [填空题...]) 或 ('sub', 主观题)。

    与编辑器 flushObj / flushBlank 一致：
      · 连续客观题攒满 columns 道成一行；
      · 连续填空题攒满 blank_per_row 道成一行（1=每题独占一行）；
      · 遇到其它题型先把已攒的行刷出，再放该题块；之后重新攒。
    """
    cols = max(1, min(6, int(columns or 4)))
    bpr = max(1, min(5, int(blank_per_row or 1)))
    tokens = []
    buf = []     # 客观题
    bbuf = []    # 填空题

    def flush_obj():
        nonlocal buf
        if buf:
            tokens.append(("row", list(buf)))
            buf = []

    def flush_blank():
        nonlocal bbuf
        if bbuf:
            for i in range(0, len(bbuf), bpr):
                tokens.append(("blankrow", list(bbuf[i:i + bpr])))
            bbuf = []

    for it in items:
        if it.get("type") in ("choice", "judge"):
            flush_blank()
            buf.append(it)
            if len(buf) == cols:
                flush_obj()
        elif it.get("type") == "blank":
            flush_obj()
            bbuf.append(it)
        else:
            flush_obj()
            flush_blank()
            tokens.append(("sub", it))
    flush_obj()
    flush_blank()
    return tokens, cols


def compute_layout(profile):
    """计算整份卡的分页几何（v2：按题目顺序流式交错排版）。

    返回 dict：
      {version, page_w, page_h, qr_box, fid:{...},
       pages:[ {page_no, page_total, first, objective:[...], subjective:[...],
                qr_box, fid} , ... ]}
    客观题与主观题共用一条从上到下的光标，严格按题目顺序落位；每页都带
    卡头 + QR + 四角定位块。
    """
    items = _norm_item_list(profile)
    columns = profile.get("columns", 4)
    blank_per_row = profile.get("blank_per_row", 1)
    tokens, cols = _stream_tokens(items, columns, blank_per_row)
    cell_w = CONTENT_W / cols

    pages = []
    cur_obj = []
    cur_sub = []
    y = CONTENT_TOP

    def new_page():
        nonlocal cur_obj, cur_sub, y
        pages.append({"objective": cur_obj, "subjective": cur_sub})
        cur_obj = []
        cur_sub = []
        y = CONTENT_TOP

    for kind, val in tokens:
        if kind == "row":
            if y + OBJ_ROW_H > CONTENT_BOTTOM:
                new_page()
            cur_obj.extend(_build_objective_row(val, y, cell_w))
            y += OBJ_ROW_H
        elif kind == "blankrow":
            block, total = _build_blank_row(val, y, blank_per_row)
            if y + total > CONTENT_BOTTOM:
                # 填空题行整块不跨页（题头+横线在一起）：换页再放
                new_page()
                block, total = _build_blank_row(val, y, blank_per_row)
            cur_sub.append(block)
            y += total + SUB_GAP
        else:
            block, total = _subjective_body(val, y)
            if y + total > CONTENT_BOTTOM:
                # 主观题整块不跨页（题头+作答区在一起）：换页再放
                new_page()
                block, total = _subjective_body(val, y)
            page_cap = CONTENT_BOTTOM - CONTENT_TOP
            if total > page_cap:
                block = _clamp_block(val, y, page_cap)
                total = page_cap
            cur_sub.append(block)
            y += total + SUB_GAP

    # 收尾：最后一页内容（流式光标里的）落盘；无任何内容时至少留一页
    if cur_obj or cur_sub:
        pages.append({"objective": cur_obj, "subjective": cur_sub})
    if not pages:
        pages.append({"objective": [], "subjective": []})

    total = len(pages)
    out_pages = []
    for i, pg in enumerate(pages):
        out_pages.append({
            "page_no": i + 1,
            "page_total": total,
            "first": i == 0,
            "fid": fid_squares(),
            "fid_centers": fid_centers(),
            "qr_box": QR_BOX,
            "objective": pg["objective"],
            "subjective": pg["subjective"],
        })
    return {
        "version": LAYOUT_VERSION,
        "page_w": PAGE_W,
        "page_h": PAGE_H,
        "qr_box": QR_BOX,
        "fid": fid_squares(),
        "fid_centers": fid_centers(),
        "pages": out_pages,
    }


# ---- 兼容旧调用：以下函数保留，供外部脚本/旧测试直接取几何 ----
def _materialize_subjective(blocks):
    """旧接口：把带 y 的主观题块（流式分页中间产物）换算成具体 box。"""
    out = []
    for b in blocks:
        if b.get("sub_type") == "judge_line":
            lw = max(40, min(CONTENT_W - 200, int(b.get("line_len", 18)) * 14))
            out.append({
                "region_id": "%s:line" % b["item_id"],
                "item_id": b["item_id"],
                "type": "judge",
                "sub_type": "judge_line",
                "module_id": b.get("module_id", ""),
                "full_score": 0,
                "box": (CONTENT_LEFT, b["y"] + 30, lw, 20),
                "label_y": b["y"],
            })
            continue
        it = b["ref"]
        block, _ = _subjective_body(it, b["y"])
        out.append(block)
    return out


def _subjective_height(it):
    """估算单个主观题块占用高度（含题头）。"""
    block, total = _subjective_body(it, 0)
    return total
