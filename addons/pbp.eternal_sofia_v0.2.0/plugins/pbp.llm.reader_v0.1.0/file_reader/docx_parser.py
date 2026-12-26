# -*- coding: utf-8 -*-
"""docx_parser.py：Word 表格提取学生名单 / 成绩 -> BKT 追踪 payload。

约定：文档中“最像成绩表”的那个表格作为数据源——首行表头，首列学生，
其余单元格为作答。若有多个表格，取列数最多的非空表格。
"""
from __future__ import annotations

from .common import decode_answer


def _table_matrix(table):
    matrix = []
    for row in table.rows:
        matrix.append([c.text.strip() for c in row.cells])
    return matrix


def parse(path):
    from docx import Document

    doc = Document(path)
    tables = getattr(doc, "tables", [])
    if not tables:
        # 没有表格，仅返回段落文本（可能含名单）
        text = "\n".join(p.text for p in doc.paragraphs if p.text.strip())
        return {"ok": True, "format": "docx", "students": [], "items": [],
                "data": [], "raw_text": text,
                "summary": "Word 中无表格，仅提取到文本"}

    best = None
    for t in tables:
        m = _table_matrix(t)
        if not m:
            continue
        width = max((len(r) for r in m), default=0)
        if best is None or width > best[1]:
            best = (m, width)
    matrix = best[0]
    header = matrix[0]
    items = [str(h).strip() or "知识点%d" % (i + 1) for i, h in enumerate(header[1:])]
    students, data = [], []
    for r in matrix[1:]:
        if not r or not r[0]:
            continue
        name = r[0].strip()
        if not name:
            continue
        students.append(name)
        cells = [decode_answer(c) for c in r[1:1 + len(items)]]
        if len(cells) < len(items):
            cells += [None] * (len(items) - len(cells))
        data.append(cells)
    text = "\n".join(p.text for p in doc.paragraphs if p.text.strip())
    return {
        "ok": True,
        "format": "docx",
        "students": students,
        "items": items,
        "data": data,
        "raw_text": text,
        "summary": "从 Word 表格解析：%d 名学生，%d 个知识点" % (len(students), len(items)),
    }
