# -*- coding: utf-8 -*-
"""pptx_parser.py：PPT 文字 / 表格 / 备注 -> 知识点名称与教学内容标签。"""
from __future__ import annotations


def _iter_shape_text(shapes, lines):
    for shape in shapes:
        if shape is None:
            continue
        if getattr(shape, "has_text_frame", False) and shape.text_frame:
            for p in shape.text_frame.paragraphs:
                t = "".join(r.text for r in p.runs).strip()
                if t:
                    lines.append(t)
        if getattr(shape, "has_table", False) and shape.has_table:
            for row in shape.table.rows:
                cells = [c.text.strip() for c in row.cells]
                if any(cells):
                    lines.append(" | ".join(cells))
        # 组合形状
        if getattr(shape, "shapes", None) is not None:
            try:
                _iter_shape_text(shape.shapes, lines)
            except Exception:
                pass


def parse(path):
    from pptx import Presentation

    prs = Presentation(path)
    lines, slide_titles = [], []
    for idx, slide in enumerate(prs.slides, start=1):
        before = len(lines)
        _iter_shape_text(slide.shapes, lines)
        if hasattr(slide, "has_notes_slide") and slide.has_notes_slide:
            note = slide.notes_slide.notes_text_frame
            if note and note.text.strip():
                lines.append(note.text.strip())
        if len(lines) > before:
            # 该页第一行作为标题候选
            slide_titles.append(lines[before])

    # 去重保序，作为知识点名称候选
    seen, knowledge = set(), []
    for t in slide_titles:
        key = t.strip()
        if key and key not in seen and len(key) <= 30:
            seen.add(key)
            knowledge.append(key)
    return {
        "ok": True,
        "format": "pptx",
        "slides": len(prs.slides),
        "knowledge_items": knowledge,
        "raw_text": "\n".join(lines),
        "summary": "从 PPT 提取 %d 页，知识点候选 %d 个" % (len(prs.slides), len(knowledge)),
    }
