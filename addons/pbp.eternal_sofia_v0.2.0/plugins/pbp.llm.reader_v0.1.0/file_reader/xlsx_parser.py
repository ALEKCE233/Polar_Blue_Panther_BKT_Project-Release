# -*- coding: utf-8 -*-
"""xlsx_parser.py：Excel 学生×知识点作答矩阵 -> BKT 追踪 payload。"""
from __future__ import annotations

from .common import decode_answer


def parse(path):
    """读取首个工作表：首行=表头（第一列学生，其余知识点），后续行=作答。

    返回 {ok, students, items, data, source}。
    """
    from openpyxl import load_workbook

    wb = load_workbook(path, read_only=True, data_only=True)
    ws = wb.active
    rows = ws.iter_rows(values_only=True)
    try:
        header = next(rows)
    except StopIteration:
        return {"ok": False, "error": "Excel 为空"}

    items = [("知识点%d" % (i + 1)) if (h is None or str(h).strip() == "")
             else str(h).strip() for i, h in enumerate(list(header)[1:])]
    students, data = [], []
    for row in rows:
        if row is None:
            continue
        row = list(row)
        if not row or all(c is None or str(c).strip() == "" for c in row):
            continue
        name = row[0]
        if name is None or str(name).strip() == "":
            continue
        students.append(str(name).strip())
        cells = [decode_answer(c) for c in row[1:1 + len(items)]]
        if len(cells) < len(items):
            cells += [None] * (len(items) - len(cells))
        data.append(cells)
    wb.close()
    if not students:
        return {"ok": False, "error": "未在首列解析到学生姓名"}
    return {
        "ok": True,
        "format": "xlsx",
        "students": students,
        "items": items,
        "data": data,
        "summary": "%d 名学生，%d 个知识点" % (len(students), len(items)),
    }
