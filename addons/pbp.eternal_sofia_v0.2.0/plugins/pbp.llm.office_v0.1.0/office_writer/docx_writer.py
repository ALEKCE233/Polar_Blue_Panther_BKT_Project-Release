# -*- coding: utf-8 -*-
"""docx_writer.py：Word 学情报告（概况 + 掌握表 + 确定性建议 + AI 润色段落）。"""
from __future__ import annotations

from .common import grade_of


def write(stream, norm, analysis=None, title="PBP-BKT 学情分析报告"):
    from docx import Document
    from docx.shared import Pt, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH

    doc = Document()
    h = doc.add_heading(title, level=1)
    h.alignment = WD_ALIGN_PARAGRAPH.CENTER

    p = doc.add_paragraph()
    p.add_run("学生人数：").bold = True
    p.add_run(str(len(norm["students"])))
    p.add_run("    知识点数：").bold = True
    p.add_run(str(len(norm["items"])))
    p.add_run("    班级平均掌握概率：").bold = True
    p.add_run("—" if norm["class_avg"] is None else "%.2f" % norm["class_avg"])

    doc.add_heading("一、知识点掌握情况", level=2)
    t = doc.add_table(rows=1, cols=4)
    t.style = "Light Grid Accent 1"
    hdr = t.rows[0].cells
    for i, c in enumerate(["知识点", "班级平均掌握", "等级", "是否薄弱"]):
        hdr[i].text = c
    for s in norm["item_stats"]:
        cells = t.add_row().cells
        cells[0].text = str(s["item"])
        cells[1].text = "—" if s["avg"] is None else "%.2f" % s["avg"]
        cells[2].text = grade_of(s["avg"])[0]
        cells[3].text = "薄弱" if s["weak"] else "正常"

    doc.add_heading("二、学生掌握情况", level=2)
    t2 = doc.add_table(rows=1, cols=3)
    t2.style = "Light Grid Accent 1"
    for i, c in enumerate(["学生", "平均掌握", "是否重点关注"]):
        t2.rows[0].cells[i].text = c
    for s in norm["student_stats"]:
        cells = t2.add_row().cells
        cells[0].text = str(s["student"])
        cells[1].text = "—" if s["avg"] is None else "%.2f" % s["avg"]
        cells[2].text = "重点关注" if s["at_risk"] else "正常"

    doc.add_heading("三、确定性教学建议", level=2)
    if norm["weak_items"]:
        doc.add_paragraph("班级薄弱知识点：%s，建议面向全班重新讲解。"
                          % "、".join(norm["weak_items"]))
    if norm["at_risk_students"]:
        doc.add_paragraph("重点关注学生：%s，建议列入辅导名单。"
                          % "、".join(norm["at_risk_students"]))
    if not norm["weak_items"] and not norm["at_risk_students"]:
        doc.add_paragraph("整体掌握情况良好，可安排保持性练习。")

    if analysis:
        doc.add_heading("四、AI 分析（受控润色）", level=2)
        note = doc.add_paragraph()
        run = note.add_run(
            "说明：本段由离线 LLM 基于系统确定性结论润色生成，"
            "等级、薄弱项、预警名单均由系统规则判定，AI 不新增数据外信息。")
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor(0x80, 0x80, 0x80)
        doc.add_paragraph(analysis)

    doc.save(stream)
    return {"ok": True}
