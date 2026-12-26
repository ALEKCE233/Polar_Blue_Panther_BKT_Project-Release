# -*- coding: utf-8 -*-
"""pptx_writer.py：教学汇报 5 页（封面/概况/知识点图表/预警学生/总结）。"""
from __future__ import annotations

from .common import grade_of


def _set_title(slide, text):
    try:
        slide.shapes.title.text = text
    except Exception:
        pass


def _bullet(slide, lines, left=0.6, top=1.5, width=8.6, height=5.0):
    from pptx.util import Inches, Pt
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = "• " + str(line)
        p.font.size = Pt(18)
    return tb


def write(stream, norm, analysis=None, title="PBP-BKT 教学汇报"):
    from pptx import Presentation
    from pptx.util import Inches, Pt
    from pptx.chart.data import CategoryChartData
    from pptx.enum.chart import XL_CHART_TYPE
    from pptx.enum.text import PP_ALIGN

    prs = Presentation()
    blank_layout = prs.slide_layouts[6]

    # 1. 封面
    s = prs.slides.add_slide(prs.slide_layouts[0])
    s.shapes.title.text = title
    try:
        s.placeholders[1].text = "Polar Blue Panther · 贝叶斯知识追踪（BKT）"
    except Exception:
        pass

    # 2. 班级概况
    s = prs.slides.add_slide(prs.slide_layouts[5])
    _set_title(s, "一、班级概况")
    avg = "—" if norm["class_avg"] is None else "%.2f" % norm["class_avg"]
    _bullet(s, [
        "学生人数：%d" % len(norm["students"]),
        "知识点数：%d" % len(norm["items"]),
        "班级平均掌握概率：%s（整体等级：%s）" % (avg, grade_of(norm["class_avg"])[0]),
        "薄弱知识点：%s" % ("、".join(norm["weak_items"]) or "无"),
    ])

    # 3. 知识点图表
    s = prs.slides.add_slide(prs.slide_layouts[5])
    _set_title(s, "二、各知识点平均掌握")
    items = [str(x["item"]) for x in norm["item_stats"] if x["avg"] is not None]
    vals = [x["avg"] for x in norm["item_stats"] if x["avg"] is not None]
    if items:
        cd = CategoryChartData()
        cd.categories = items
        cd.add_series("平均掌握概率", vals)
        gframe = s.shapes.add_chart(
            XL_CHART_TYPE.COLUMN_CLUSTERED,
            Inches(0.6), Inches(1.4), Inches(8.8), Inches(4.6), cd)
        try:
            val_axis = gframe.chart.value_axis
            val_axis.minimum_scale = 0.0
            val_axis.maximum_scale = 1.0
        except Exception:
            pass
    else:
        _bullet(s, ["暂无可用于绘图的掌握数据。"])

    # 4. 预警学生
    s = prs.slides.add_slide(prs.slide_layouts[5])
    _set_title(s, "三、重点关注学生")
    if norm["at_risk_students"]:
        _bullet(s, ["%s（平均掌握低于 0.40，建议重点辅导）" % x
                    for x in norm["at_risk_students"]])
    else:
        _bullet(s, ["暂无整体掌握低于阈值的学生。"])

    # 5. 总结 / AI 分析
    s = prs.slides.add_slide(prs.slide_layouts[5])
    _set_title(s, "四、总结与建议")
    lines = []
    if norm["weak_items"]:
        lines.append("薄弱知识点建议面向全班重新讲解：%s" % "、".join(norm["weak_items"]))
    if analysis:
        lines.append("AI 分析（受控润色）：" + str(analysis))
    else:
        lines.append("结论以系统确定性规则判定为准。")
    _bullet(s, lines)

    prs.save(stream)
    return {"ok": True, "slides": 5}
