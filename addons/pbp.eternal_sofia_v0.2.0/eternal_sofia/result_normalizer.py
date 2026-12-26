# -*- coding: utf-8 -*-
"""
result_normalizer.py
====================
把 PBP-BKT 主程序的真实计算结果，归一化为规则映射层使用的统一结构。

主程序真实结果（已核实）形如：
    {
        "params":  {skill: {init, fitted, iterations, freeze, degenerate}},
        "scores":  [ {user_id, skill, final(0-1), score(0-100), grade}, ... ],
        "traces":  {uid: {skill: [ {step, correct, before, after}, ... ]}},
        "summary": {skill: {n, mean, std, mastered, rate}},
        "stats":   {...}
    }

reader Plugin 从 Excel 解析出的“追踪 payload”形如下，也一并支持：
    {"students": [...], "items": [...], "data": [[0/1/None, ...], ...]}
    {"students": [...], "modules": [{"name": ..., "items": n}], "data": [...]}

归一化输出：
    {
        "students": [uid, ...],
        "items":    [skill, ...],
        "matrix":   [ [prob or None] ]  # 行=学生，列=知识点
        "scores":   原始 scores（若有），
        "traces":   原始 traces（若有），
        "summary":  原始 summary（若有），
        "params":   原始 params（若有），
        "stats":    原始 stats（若有）
    }
"""
from __future__ import annotations

try:
    # 学生/知识点名称统一转字符串，避免数字 id 造成的格式化问题
    _to_name = str
except Exception:  # pragma: no cover
    _to_name = lambda v: "" if v is None else str(v)


def _unique_in_order(seq):
    seen = set()
    out = []
    for x in seq:
        if x is None:
            continue
        k = x
        if k in seen:
            continue
        seen.add(k)
        out.append(x)
    return out


def _to_prob(v):
    """把 final / score 转成 0~1 的掌握概率；无法识别返回 None。"""
    if v is None:
        return None
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    if f != f:  # NaN
        return None
    # 主程序 score 是百分制（0~100），final 是 0~1。
    if f > 1.0:
        f = f / 100.0
    if f < 0.0:
        f = 0.0
    if f > 1.0:
        f = 1.0
    return round(f, 6)


def _items_from_modules(modules):
    items = []
    for m in modules or []:
        if isinstance(m, dict):
            name = m.get("name") or m.get("title") or "知识点"
            n = int(m.get("items") or 1)
        else:
            name = str(m)
            n = 1
        n = max(1, n)
        if n == 1:
            items.append(name)
        else:
            for i in range(1, n + 1):
                items.append("%s-%d" % (name, i))
    return items


def normalize(bkt_result):
    """归一化主程序 BKT 结果 / reader payload。

    成功返回 (normalized_dict, None)；无法识别返回 (None, error_str)。
    """
    if not isinstance(bkt_result, dict):
        return None, "结果不是字典（缺少 BKT 计算数据）"

    # ---- 分支 A：真实主程序结果（含 scores） ----
    scores = bkt_result.get("scores")
    if isinstance(scores, list) and scores:
        students, items = [], []
        prob_map = {}
        for row in scores:
            if not isinstance(row, dict):
                continue
            uid = row.get("user_id")
            if uid is None:
                uid = row.get("student")
            skill = row.get("skill")
            if skill is None:
                skill = row.get("item")
            if uid is None or skill is None:
                continue
            uid = _to_name(uid)
            skill = _to_name(skill)
            students.append(uid)
            items.append(skill)
            prob = row.get("final")
            if prob is None:
                prob = row.get("score")
            prob_map[(uid, skill)] = _to_prob(prob)
        students = _unique_in_order(students)
        items = _unique_in_order(items)
        matrix = []
        for uid in students:
            line = []
            for sk in items:
                line.append(prob_map.get((uid, sk)))
            matrix.append(line)
        return {
            "students": students,
            "items": items,
            "matrix": matrix,
            "scores": scores,
            "traces": bkt_result.get("traces"),
            "summary": bkt_result.get("summary"),
            "params": bkt_result.get("params"),
            "stats": bkt_result.get("stats"),
        }, None

    # ---- 分支 B：reader payload（students + data） ----
    students_raw = bkt_result.get("students")
    data = bkt_result.get("data")
    if isinstance(students_raw, list) and isinstance(data, list):
        students = [_to_name(s) for s in students_raw]
        items = bkt_result.get("items")
        if not isinstance(items, list):
            items = _items_from_modules(bkt_result.get("modules"))
        items = [_to_name(x) for x in items]
        matrix = []
        for r in data:
            if not isinstance(r, (list, tuple)):
                matrix.append([None] * len(items))
                continue
            row = []
            for cell in r:
                row.append(_to_prob(cell))
            # 行长度与列对齐
            if len(row) < len(items):
                row += [None] * (len(items) - len(row))
            matrix.append(row[:len(items)] if items else row)
        if not items:  # 没有列名时按数据宽度补编号
            width = max((len(r) for r in matrix), default=0)
            items = ["知识点%d" % (i + 1) for i in range(width)]
        return {
            "students": students,
            "items": items,
            "matrix": matrix,
            "scores": None,
            "traces": bkt_result.get("traces"),
            "summary": bkt_result.get("summary"),
            "params": bkt_result.get("params"),
            "stats": bkt_result.get("stats"),
        }, None

    return None, "无法识别的 BKT 结果结构：缺少 scores 或 students/data"
