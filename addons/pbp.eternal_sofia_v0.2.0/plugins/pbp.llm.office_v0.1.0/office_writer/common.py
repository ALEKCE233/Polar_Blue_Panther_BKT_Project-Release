# -*- coding: utf-8 -*-
"""office 插件自用的结果归一化与等级判定（不依赖引擎内部，保持插件独立）。"""
from __future__ import annotations


def _to_prob(v):
    if v is None:
        return None
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    if f != f:
        return None
    if f > 1.0:
        f /= 100.0
    return round(max(0.0, min(1.0, f)), 6)


def _unique(seq):
    seen, out = set(), []
    for x in seq:
        if x is None or x in seen:
            continue
        seen.add(x)
        out.append(x)
    return out


def grade_of(p):
    if p is None:
        return ("—", "—")
    if p >= 0.80:
        return ("熟练掌握", "Mastered")
    if p >= 0.40:
        return ("基本掌握", "Proficient")
    return ("未掌握", "Needs Help")


def normalize(data):
    """归一化真实结果 {scores} 或 payload {students,items,data}。"""
    data = data or {}
    scores = data.get("scores")
    if isinstance(scores, list) and scores:
        students, items = [], []
        pm = {}
        for row in scores:
            if not isinstance(row, dict):
                continue
            uid = row.get("user_id", row.get("student"))
            skill = row.get("skill", row.get("item"))
            if uid is None or skill is None:
                continue
            uid, skill = str(uid), str(skill)
            students.append(uid)
            items.append(skill)
            pm[(uid, skill)] = _to_prob(row.get("final", row.get("score")))
        students = _unique(students)
        items = _unique(items)
        matrix = [[pm.get((u, s)) for s in items] for u in students]
    else:
        students = [str(x) for x in data.get("students", [])]
        items = [str(x) for x in (data.get("items") or [])]
        matrix = []
        for r in data.get("data", []):
            if isinstance(r, (list, tuple)):
                row = [_to_prob(c) for c in r]
                if len(row) < len(items):
                    row += [None] * (len(items) - len(row))
                matrix.append(row[:len(items)] if items else row)
            else:
                matrix.append([None] * len(items))
        if not items:
            width = max((len(r) for r in matrix), default=0)
            items = ["知识点%d" % (i + 1) for i in range(width)]

    item_stats, student_stats = [], []
    for j, s in enumerate(items):
        col = [matrix[i][j] if j < len(matrix[i]) else None for i in range(len(students))]
        vals = [v for v in col if v is not None]
        avg = round(sum(vals) / len(vals), 3) if vals else None
        item_stats.append({"item": s, "avg": avg, "weak": (avg is not None and avg < 0.4)})
    for i, u in enumerate(students):
        vals = [v for v in matrix[i] if v is not None]
        avg = round(sum(vals) / len(vals), 3) if vals else None
        student_stats.append({"student": u, "avg": avg,
                              "at_risk": (avg is not None and avg < 0.4)})
    allp = [p for row in matrix for p in row if p is not None]
    return {
        "students": students,
        "items": items,
        "matrix": matrix,
        "class_avg": round(sum(allp) / len(allp), 3) if allp else None,
        "item_stats": item_stats,
        "student_stats": student_stats,
        "weak_items": [s["item"] for s in item_stats if s["weak"]],
        "at_risk_students": [s["student"] for s in student_stats if s["at_risk"]],
    }
