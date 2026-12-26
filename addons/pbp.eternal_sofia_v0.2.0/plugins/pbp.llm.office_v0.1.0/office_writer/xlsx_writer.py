# -*- coding: utf-8 -*-
"""xlsx_writer.py：Excel 掌握概率矩阵 + 条件格式（绿/黄/红）+ 知识点汇总。"""
from __future__ import annotations

from .common import grade_of


def _fill(hex_color):
    from openpyxl.styles import PatternFill
    return PatternFill(start_color=hex_color, end_color=hex_color, fill_type="solid")


def _color_for(p):
    if p is None:
        return None
    if p >= 0.80:
        return _fill("C6EFCE")   # 绿
    if p >= 0.40:
        return _fill("FFEB9C")   # 黄
    return _fill("FFC7CE")       # 红


def write(stream, norm, analysis=None):
    from openpyxl import Workbook
    from openpyxl.styles import Font, Alignment

    wb = Workbook()

    # Sheet1：学生×知识点 概率矩阵
    ws = wb.active
    ws.title = "掌握概率矩阵"
    head = ["学生"] + [str(x) for x in norm["items"]] + ["平均"]
    ws.append(head)
    for c in ws[1]:
        c.font = Font(bold=True)
        c.alignment = Alignment(horizontal="center")
    for i, stu in enumerate(norm["students"]):
        row = [stu]
        rowvals = norm["matrix"][i] if i < len(norm["matrix"]) else []
        for p in rowvals:
            row.append(None if p is None else round(p, 3))
        avg = norm["student_stats"][i]["avg"] if i < len(norm["student_stats"]) else None
        row.append(avg)
        ws.append(row)
        for j, p in enumerate(rowvals, start=2):
            fill = _color_for(p)
            if fill:
                ws.cell(row=ws.max_row, column=j).fill = fill
    ws.freeze_panes = "B2"

    # Sheet2：知识点汇总
    ws2 = wb.create_sheet("知识点汇总")
    ws2.append(["知识点", "班级平均掌握", "等级", "是否薄弱"])
    for c in ws2[1]:
        c.font = Font(bold=True)
    for s in norm["item_stats"]:
        ws2.append([str(s["item"]),
                    None if s["avg"] is None else round(s["avg"], 3),
                    grade_of(s["avg"])[0],
                    "薄弱" if s["weak"] else "正常"])
        if s["weak"]:
            ws2.cell(row=ws2.max_row, column=4).fill = _fill("FFC7CE")

    # Sheet3：预警名单 / AI 分析
    ws3 = wb.create_sheet("预警与说明")
    ws3.append(["重点关注学生"])
    ws3["A1"].font = Font(bold=True)
    ws3.append([ "、".join(norm["at_risk_students"]) or "无"])
    ws3.append([])
    ws3.append(["AI 分析（受控润色）"])
    ws3.cell(row=ws3.max_row, column=1).font = Font(bold=True)
    if analysis:
        for line in str(analysis).splitlines() or [analysis]:
            ws3.append([line])
    else:
        ws3.append(["（未提供 AI 润色，结论以确定性规则判定为准）"])

    for sheet in wb.worksheets:
        for col in sheet.columns:
            width = max((len(str(c.value)) for c in col if c.value is not None), default=8)
            sheet.column_dimensions[col[0].column_letter].width = min(40, max(10, width + 2))

    wb.save(stream)
    return {"ok": True}
