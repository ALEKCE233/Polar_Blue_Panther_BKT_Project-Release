# -*- coding: utf-8 -*-
"""sheet_render.py —— Panther-Paw OMR 可打印答题卡渲染（PIL）。

与 layout.py 共用几何：渲染端画的每个气泡 / 书写框，坐标都来自 layout.compute_layout，
识别端（fiducial 透视校正后）按同一坐标取 ROI，因此“印出来的”与“识别的”严格对齐。

产物：
  * 每名学生一份多页 A4@200DPI 卡面（含四角定位块、固定二维码位、客观题方括号、
    填空横线 / 判断横线 / 简答框 / 中文方格或英文横线）。
  * 支持合成多人 PDF。

重型依赖（Pillow / qrcode）懒加载，未安装时给出明确报错（不影响插件加载）。
"""
import io
import base64
import json
import zlib

from . import layout
from . import qr_id

_TYPE_LABEL = {
    "choice": "选择", "judge": "判断", "blank": "填空",
    "short": "简答", "write": "写作",
}

_FONT_CACHE = {}


def _font(size, bold=False):
    """字体（优先 Windows 中文字体，保证学科/姓名等中文正常）。"""
    key = (size, bold)
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]
    from PIL import ImageFont
    candidates = (
        [r"C:\Windows\Fonts\msyhbd.ttc", r"C:\Windows\Fonts\simhei.ttf", r"C:\Windows\Fonts\simsun.ttc"]
        if bold else
        [r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\simsun.ttc", r"C:\Windows\Fonts\simhei.ttf"]
    )
    f = None
    for path in candidates:
        try:
            f = ImageFont.truetype(path, size)
            break
        except Exception:
            continue
    if f is None:
        f = ImageFont.load_default()
    _FONT_CACHE[key] = f
    return f


def _draw_text(draw, xy, text, size, fill=(0, 0, 0), bold=False, anchor=None):
    draw.text(xy, str(text), font=_font(size, bold), fill=fill, anchor=anchor)


def _assessment_id(profile):
    return layout.assessment_id(profile)


def _decode_data_url(data):
    if not data or "," not in data:
        return None
    try:
        from PIL import Image
        b = base64.b64decode(data.split(",", 1)[1])
        return Image.open(io.BytesIO(b)).convert("RGB")
    except Exception:
        return None


def _draw_underline(draw, x, y, w, value="", bold=False):
    """信息行：标签 + 下划线（有值则把值填进线内）。"""
    draw.line([(x, y + 26), (x + w, y + 26)], fill=0, width=2)
    if value:
        _draw_text(draw, (x + 4, y + 2), str(value)[:18], 20, bold=bold)


def _draw_header(draw, img, page, profile, student_id):
    W = layout.PAGE_W
    subj = profile.get("subject") or profile.get("test_name") or "考试通用答题卡"
    test = profile.get("test_name")
    cls = profile.get("class_name") or ""
    date = profile.get("date") or ""

    if page.get("first", True):
        # 首页：学科大字标题（居中，避开右上角 QR）
        _draw_text(draw, (W // 2, layout.SUBJECT_Y), subj, 46, bold=True, anchor="mm")
        if test and test != subj:
            _draw_text(draw, (W // 2, layout.SUBJECT_Y + 52), test, 22, anchor="mm")
        # 信息行：与编辑器一致，姓名 / 班级 / 学号 / 日期 一行排开
        y = layout.INFO_Y
        x0 = layout.CONTENT_LEFT
        col = [x0, x0 + 300, x0 + 600, x0 + 900]
        _draw_text(draw, (col[0], y), "姓名：", 22)
        _draw_underline(draw, col[0] + 58, y, 190)
        _draw_text(draw, (col[1], y), "班级：", 22)
        _draw_underline(draw, col[1] + 58, y, 190, cls)
        _draw_text(draw, (col[2], y), "学号：", 22)
        _draw_underline(draw, col[2] + 58, y, 190, student_id or "", bold=True)
        _draw_text(draw, (col[3], y), "日期：", 22)
        _draw_underline(draw, col[3] + 58, y, 190, date)
    else:
        # 续页：左侧紧凑信息（QR 仍在右上角固定位）
        _draw_text(draw, (layout.CONTENT_LEFT, layout.SUBJECT_Y), subj, 26, bold=True)
        _draw_text(draw, (layout.CONTENT_LEFT, layout.INFO_Y),
                   "学号：%s" % (student_id or ""), 20, bold=True)
        _draw_text(draw, (layout.CONTENT_LEFT + 360, layout.INFO_Y),
                   "第 %d / %d 页" % (page["page_no"], page["page_total"]), 20)

    # 分隔线（与编辑器 .pwc-sep 对应）
    draw.line([(layout.CONTENT_LEFT, layout.SEPARATOR_Y),
               (layout.CONTENT_RIGHT, layout.SEPARATOR_Y)], fill=0, width=1)
    # 页脚页码（页底居中，避开四角定位块）
    _draw_text(draw, (W // 2, layout.PAGE_H - 42),
               "第 %d / %d 页" % (page["page_no"], page["page_total"]),
               16, anchor="mm")


def _draw_qr(img, draw, page, profile, student_id):
    import qrcode
    qx, qy, qw, qh = page["qr_box"]
    # 固定识别位外框
    draw.rectangle([qx - 6, qy - 6, qx + qw + 6, qy + qh + 6], outline=0, width=2)
    payload = qr_id.build_qr_payload(
        student_id=student_id or "",
        assessment_id=_assessment_id(profile),
        page_no=page["page_no"],
        page_total=page["page_total"],
        subject=profile.get("subject") or profile.get("test_name") or "",
        test_name=profile.get("test_name") or "",
        date=profile.get("date") or "",
    )
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M,
                       box_size=6, border=1, version=None)
    qr.add_data(payload)
    qr.make(fit=True)
    qimg = qr.make_image(fill_color="black", back_color="white").convert("RGB")
    inner = qw - 24
    qimg = qimg.resize((inner, inner))
    img.paste(qimg, (qx + 12, qy + 12))
    _draw_text(draw, (qx + qw // 2, qy + qh + 2), "扫码识别身份 / Scan", 15, anchor="ma")


def _draw_fiducials(draw):
    # 仅画四角实心定位块（不画整页边框，避免边框与定位块在拍照重采样后
    # 连成一个大外轮廓，导致定位块检测失败）。
    for (x, y, w, h) in page_fid_squares().values():
        draw.rectangle([x, y, x + w, y + h], fill=0)


def page_fid_squares():
    return layout.fid_squares()


def _draw_objective(draw, page):
    for e in page["objective"]:
        first = e["options"][0]["box"]
        last = e["options"][-1]["box"]
        row_y = first[1]
        # 题号（与编辑器一致：题面不印知识组块，组块映射走 profile/二维码数据）
        _draw_text(draw, (first[0] - 36, row_y + 2), e["item_id"], 20, bold=True)
        # 选项方括号（方框 + 内写字）
        for o in e["options"]:
            bx, by, bw, bh = o["box"]
            draw.rectangle([bx, by, bx + bw, by + bh], outline=0, width=2)
            _draw_text(draw, (bx + bw // 2, by + bh // 2 + 1), o["label"],
                       15 if bw >= 26 else 12, anchor="mm")
        if e["type"] == "choice" and e.get("choice_mode") in ("multi", "indef"):
            tag = "多选" if e["choice_mode"] == "multi" else "不定项"
            _draw_text(draw, (last[0] + last[2] + 8, row_y + 4), tag, 12, fill=(90, 90, 90))
        # 判断题后横线
        if e.get("judge_line_box"):
            lx, ly, lw, lh = e["judge_line_box"]
            draw.line([(lx, ly + lh), (lx + lw, ly + lh)], fill=0, width=2)


def _paste_short_images(img, draw, it, specs, bx, by, bw, bh):
    """把简答题素材图贴进作答矩形【内部】（自动堆叠在顶部，或按 fx/fy 定位）。

    自动堆叠图贴在顶部；手动图按 fx/fy 定位并尊重缩放（图可能比作答框大）。
    放大图只显示落在作答框内的部分（按 body 矩形裁剪），绝不画出框外覆盖其它
    题目；可在编辑器里拖动 fx/fy 查看放大图的不同区域。图完整位于框内时画
    白底细边框，放大到越界的边不画。简答题作答框为整块空白矩形（无书写横格）。
    """
    positions = layout.short_image_positions(specs, bx, by, bw, bh)
    # body 裁剪矩形（避开 body 1px 外边框）
    clip = (bx + 1, by + 1, bx + bw - 1, by + bh - 1)

    def edge_in(coord, lo, hi):
        return coord > lo and coord < hi

    for spec, (px, py, iw, ih) in zip(specs, positions):
        pim = _decode_data_url(spec["src"].get("data"))
        if pim is None:
            continue
        tw = max(8, int(round(iw))); th = max(8, int(round(ih)))
        # 精确缩放到几何尺寸（iw/ih 已按真实宽高比 ar 等比，不畸变），支持放大
        pim = pim.copy().resize((tw, th))
        px, py = int(round(px)), int(round(py))
        # 图屏幕矩形与 body 裁剪矩形求交集
        gx0, gy0, gx1, gy1 = px, py, px + tw, py + th
        cx0 = max(gx0, clip[0]); cy0 = max(gy0, clip[1])
        cx1 = min(gx1, clip[2]); cy1 = min(gy1, clip[3])
        if cx1 <= cx0 or cy1 <= cy0:
            continue
        sub = pim.crop((cx0 - px, cy0 - py, cx1 - px, cy1 - py))
        # 交集区先铺白底（保证不透明、盖住 body），再贴可见部分
        draw.rectangle([cx0, cy0, cx1 - 1, cy1 - 1], fill=(255, 255, 255))
        img.paste(sub, (cx0, cy0))
        # 边框：仅画落在 body 内部的边（图比框小时=完整细边框；放大越界边不画）
        if edge_in(gy0, clip[1], clip[3]):
            draw.line([(cx0, gy0), (cx1, gy0)], fill=(120, 120, 120), width=1)
        if edge_in(gy1, clip[1], clip[3]):
            draw.line([(cx0, gy1 - 1), (cx1, gy1 - 1)], fill=(120, 120, 120), width=1)
        if edge_in(gx0, clip[0], clip[2]):
            draw.line([(gx0, cy0), (gx0, cy1)], fill=(120, 120, 120), width=1)
        if edge_in(gx1, clip[0], clip[2]):
            draw.line([(gx1 - 1, cy0), (gx1 - 1, cy1)], fill=(120, 120, 120), width=1)


def _draw_blank_row(draw, b):
    """绘制一行多道填空题（blank_row）：每题一个单元格，题头（题号（分值））
    在上、其下按 blank_count 画横线；与单道填空题（blank）同一套纵向口径。"""
    box_y = b["box"][1]
    ly = b["label_y"]
    for c in b.get("cells", []):
        cx = int(c["x"])
        _draw_text(draw, (cx + 2, ly),
                   "%s（%s分）" % (c["item_id"], c["score"]), 18, bold=True)
        for k in range(int(c["blank_count"])):
            yy = box_y + 24 + k * layout.SUB_LINE_H
            draw.line([(cx + 2, yy), (cx + 2 + int(c["line_w"]), yy)],
                      fill=0, width=2)


def _draw_subjective(img, draw, page):
    for b in page["subjective"]:
        if b.get("type") == "blank_row":
            _draw_blank_row(draw, b)
            continue
        x, y, w, h = b["box"]
        ly = b["label_y"]
        sub = b.get("sub_type")
        if sub == "judge_line":
            # 判断题勾选“题后加横线”的书写线（题面已在客观题区画 √× 与线）
            draw.line([(x, y + h), (x + w, y + h)], fill=0, width=2)
            continue
        it = b.get("ref") or {}
        score = b.get("full_score", 0)
        # 题头与编辑器一致：题号 +（分值）+ 题型（主观题才印分值/题型）
        if b["type"] == "blank":
            label = "%s（%s分）" % (b["item_id"], score)
        elif b["type"] == "short":
            label = "%s（%s分）简答" % (b["item_id"], score)
        elif b["type"] == "write":
            kind = "English Writing" if it.get("paper") == "lined" else "书面表达"
            label = "%s（%s分）%s" % (b["item_id"], score, kind)
        else:
            label = "%s（%s分）%s" % (b["item_id"], score,
                                    _TYPE_LABEL.get(b["type"], b["type"]))
        _draw_text(draw, (x, ly), label, 19, bold=True)
        if it.get("note"):
            _draw_text(draw, (x + 260, ly + 2), str(it["note"])[:60], 13, fill=(80, 80, 80))

        if b["type"] == "blank":
            bc = max(1, min(10, int(it.get("blank_count", 1))))
            lw = max(60, min(w, int(it.get("line_len", 18)) * layout.CHAR_W))
            for k in range(bc):
                yy = y + 24 + k * layout.SUB_LINE_H
                draw.line([(x, yy), (x + lw, yy)], fill=0, width=2)
        elif b["type"] == "short":
            specs = layout.short_image_specs(it, w)
            band = layout.short_auto_band_h(specs)
            # 简答题：一整个空白矩形作答框（不画任何书写横格），素材图贴在框内
            draw.rectangle([x, y, x + w, y + h], outline=0, width=2)
            _paste_short_images(img, draw, it, specs, x, y, w, h)
        elif b["type"] == "write":
            if it.get("paper") == "lined":
                rr = max(1, min(40, int(it.get("paper_rows", 12))))
                for k in range(rr):
                    yy = y + 10 + k * layout.LINE_GAP
                    draw.line([(x, yy), (x + w, yy)], fill=0, width=2)
            else:
                cc = max(5, min(40, int(it.get("paper_cols", 20))))
                rr = max(1, min(40, int(it.get("paper_rows", 12))))
                cell = min(layout.SQUARE_MAX, int(w // cc))
                gw = cell * cc
                for r in range(rr + 1):
                    yy = y + r * cell
                    draw.line([(x, yy), (x + gw, yy)], fill=0, width=1)
                for cidx in range(cc + 1):
                    xx = x + cidx * cell
                    draw.line([(xx, y), (xx, y + rr * cell)], fill=0, width=1)


def render_pages(profile, student_id=""):
    """渲染一名学生的全部卡面页，返回 PIL.Image 列表（RGB）。"""
    from PIL import Image, ImageDraw
    if isinstance(student_id, (list, tuple)):
        student_id = ",".join(str(x) for x in student_id)
    student_id = str(student_id or "")
    lay = layout.compute_layout(profile)
    pages = []
    for page in lay["pages"]:
        img = Image.new("RGB", (layout.PAGE_W, layout.PAGE_H), (255, 255, 255))
        draw = ImageDraw.Draw(img)
        _draw_fiducials(draw)
        _draw_header(draw, img, page, profile, student_id)
        _draw_qr(img, draw, page, profile, student_id)
        _draw_objective(draw, page)
        _draw_subjective(img, draw, page)
        pages.append(img)
    return pages


def render_pdf_bytes(profile, student_ids, jpeg_quality=82):
    """把多名学生的卡面合成单个 PDF，返回 PDF 字节。"""
    first = None
    rest = []
    for sid in student_ids:
        pages = render_pages(profile, str(sid))
        for p in pages:
            if first is None:
                first = p
            else:
                rest.append(p)
    if first is None:
        pages = render_pages(profile, "")
        first = pages[0]
    buf = io.BytesIO()
    first.save(buf, format="PDF", save_all=True, append_images=rest,
               resolution=200.0)
    return buf.getvalue()


def render_png_b64(profile, student_id="", page_no=1):
    """渲染单页 PNG 的 base64（用于网页预览）。"""
    pages = render_pages(profile, student_id)
    idx = max(0, min(len(pages) - 1, int(page_no) - 1))
    buf = io.BytesIO()
    pages[idx].save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode("ascii")
