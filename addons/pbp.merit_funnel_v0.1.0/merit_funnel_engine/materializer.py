# -*- coding: utf-8 -*-
"""
materializer.py —— 卓越漏斗：拆题计划校验 + 结构快照物化
=========================================================
核心概念（方案甲，零改内核）：
  - 一道大题(question) 可拆成若干「维度(dimension)」；
  - 每个维度只挂一个知识组块(group / BKT 中的 module)；
  - 每个维度在它所属组块里就是一个“观测项”(item)。
  - BKT 本就支持“每个学生对每个组块的观测数不同（序列可变长）”，
    因此维度归组后，每个组块天然收到一串连续 0/1 观测，未考该组块的
    题目根本不会出现在该组块序列里——既不填 0（不会误判为不会），
    也不依赖空白（BKT 不承认空白）。

本模块只做纯数据处理（不依赖 Flask、不碰 DOM）：
  - validate_plan(plan)：拆题计划校验
  - build_snapshot(plan, base, mode)：物化为主控 applySnapshot 同构快照
"""
from __future__ import annotations

# 每题最多 256 个维度（用户指定）
DIMENSIONS_PER_QUESTION_CAP = 256
# 与主程序 v2.4.2 容量上限保持一致（防御性，最终仍由主程序宿主桥把关）
MAX_STUDENTS = 1024
MAX_MODULES = 2048
MAX_ITEMS_PER_MODULE = 2048

# 冻结的 BKT 默认四参数（与 bkt_core 一致；新建组块使用）
DEFAULT_PARAMS = {"PL0": 0.30, "Pt": 0.15, "Pg": 0.20, "Ps": 0.10}

# 支持的维度题型（沿用 Panther-Paw 五型，仅作元数据，不影响 BKT 结构）
QTYPES = ("choice", "blank", "judge", "short", "writing")


def _is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _clean_score(v):
    try:
        f = float(v)
        if f < 0 or f != f:  # 负数 / NaN
            return 0.0
        return f
    except (TypeError, ValueError):
        return 0.0


def normalize_plan(plan):
    """把前端传来的计划规范化为内部结构；返回 (clean, errors, warnings)。"""
    errors, warnings = [], []
    clean = {"paper": {"title": "", "subject": ""}, "groups": [], "questions": []}
    if not isinstance(plan, dict):
        errors.append("计划不是对象 / plan is not an object")
        return clean, errors, warnings

    paper = plan.get("paper") or {}
    if isinstance(paper, dict):
        clean["paper"]["title"] = str(paper.get("title") or "")
        clean["paper"]["subject"] = str(paper.get("subject") or "")

    # 声明的组块目录（可选，用于排序与限定；未提供则按维度引用自动收集）
    declared_groups = []
    for g in plan.get("groups") or []:
        name = str(g).strip() if not isinstance(g, dict) else str(g.get("name") or "").strip()
        if name and name not in declared_groups:
            declared_groups.append(name)
    clean["groups"] = declared_groups

    raw_questions = plan.get("questions") or []
    if not isinstance(raw_questions, list):
        errors.append("questions 不是数组 / questions is not a list")
        return clean, errors, warnings

    for qi, q in enumerate(raw_questions):
        if not isinstance(q, dict):
            errors.append("第 %d 道大题格式错误 / malformed question #%d" % (qi + 1, qi + 1))
            continue
        qno = str(q.get("qno") or str(qi + 1)).strip()
        qtitle = str(q.get("title") or "").strip()
        dims_raw = q.get("dimensions") or []
        if not isinstance(dims_raw, list):
            errors.append("第 %s 题 dimensions 不是数组" % qno)
            continue
        cdims = []
        for di, d in enumerate(dims_raw):
            if not isinstance(d, dict):
                errors.append("第 %s 题第 %d 个维度格式错误" % (qno, di + 1))
                continue
            label = str(d.get("label") or "(%d)" % (di + 1)).strip()
            qtype = str(d.get("qtype") or "choice").strip()
            if qtype not in QTYPES:
                warnings.append("第 %s 题维度 %s 题型非法，已按 choice 处理" % (qno, label))
                qtype = "choice"
            group = str(d.get("group") or "").strip()
            opts = d.get("options")
            try:
                opts = max(2, min(8, int(opts)))
            except (TypeError, ValueError):
                opts = 4
            mode = str(d.get("mode") or "single").strip()
            if mode not in ("single", "multi", "indef"):
                mode = "single"
            cdims.append({
                "label": label,
                "qtype": qtype,
                "score": _clean_score(d.get("score")),
                "group": group,
                "options": opts,
                "mode": mode,
            })
        clean["questions"].append({"qno": qno, "title": qtitle, "dimensions": cdims})

    return clean, errors, warnings


def validate_plan(plan):
    """校验拆题计划。返回结构化结果（含两份投影的统计信息）。"""
    clean, errors, warnings = normalize_plan(plan)

    # 每个维度必须挂一个组块
    total_dims = 0
    per_group = {}          # group -> 维度数（跨题累计）
    per_question = []       # 每题维度数
    group_order = list(clean["groups"])  # 以声明目录为初始顺序
    for q in clean["questions"]:
        n = len(q["dimensions"])
        per_question.append(n)
        total_dims += n
        if n > DIMENSIONS_PER_QUESTION_CAP:
            errors.append(
                "第 %s 题维度数 %d 超过每题上限 %d"
                % (q["qno"], n, DIMENSIONS_PER_QUESTION_CAP))
        for d in q["dimensions"]:
            g = d["group"]
            if not g:
                errors.append("第 %s 题维度 %s 未选择知识组块（每个维度必须挂一个组块）"
                              % (q["qno"], d["label"]))
                continue
            if clean["groups"] and g not in clean["groups"]:
                errors.append("第 %s 题维度 %s 引用了不在组块目录中的组块：%s"
                              % (q["qno"], d["label"], g))
            if g not in per_group:
                per_group[g] = 0
                if g not in group_order:
                    group_order.append(g)
            per_group[g] += 1

    if total_dims == 0:
        errors.append("没有任何维度：请至少在一道大题下添加一个维度")

    # 声明了但没有任何维度引用的组块（不会创建为空模块，items 至少为 1）
    for g in clean["groups"]:
        if per_group.get(g, 0) == 0:
            warnings.append("组块「%s」未被任何维度引用，导入时不会创建为空模块" % g)

    if len(per_group) > MAX_MODULES:
        errors.append("组块数 %d 超过上限 %d" % (len(per_group), MAX_MODULES))
    for g, c in per_group.items():
        if c > MAX_ITEMS_PER_MODULE:
            errors.append("组块「%s」维度数 %d 超过单组块项上限 %d"
                          % (g, c, MAX_ITEMS_PER_MODULE))

    return {
        "ok": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "group_order": group_order,
        "per_group": per_group,
        "per_question": per_question,
        "total_dimensions": total_dims,
        "dimension_cap": DIMENSIONS_PER_QUESTION_CAP,
        "clean": clean,
    }


def _norm_cell(v):
    return 1 if v == 1 else (0 if v == 0 else None)


def _params_from(base_mod):
    p = (base_mod or {}).get("params") or {}
    try:
        return {
            "PL0": float(p.get("PL0", DEFAULT_PARAMS["PL0"])),
            "Pt": float(p.get("Pt", DEFAULT_PARAMS["Pt"])),
            "Pg": float(p.get("Pg", DEFAULT_PARAMS["Pg"])),
            "Ps": float(p.get("Ps", DEFAULT_PARAMS["Ps"])),
        }
    except (TypeError, ValueError):
        return dict(DEFAULT_PARAMS)


def build_projection(clean):
    """构造两份投影（供前端展示，不参与写入）。

    投影 A（教师视图，纵向对齐）：行=维度，列=组块，●=该维度考此组块，—=不考。
    投影 B（BKT 视图，横向连贯）：每个组块一串按题号顺序的观测槽位（待录入 0/1）。
    """
    group_order = []
    rows = []
    sequences = {}
    for q in clean["questions"]:
        for d in q["dimensions"]:
            g = d["group"]
            if not g:
                continue
            if g not in sequences:
                sequences[g] = []
                group_order.append(g)
            item_index = len(sequences[g])
            sequences[g].append({
                "qno": q["qno"], "label": d["label"], "qtype": d["qtype"],
                "score": d["score"], "item_index": item_index,
                "source": "Q%s%s" % (q["qno"], d["label"]),
            })
            rows.append({
                "qno": q["qno"], "qtitle": q["title"],
                "label": d["label"], "qtype": d["qtype"],
                "score": d["score"], "group": g,
                "item_index": item_index,
            })
    return {"group_order": group_order, "matrix": rows, "sequences": sequences}


def build_snapshot(plan, base, mode):
    """把拆题计划物化为主控 applySnapshot 同构快照。

    base: 主程序 hostConsole() 返回的只读底稿
          {nStudents, modules:[{name, items, params, data(1/0/null)}]}
    mode: "append"（追加，保留现有组块与已录数据）|
          "replace"（覆盖，仅按本卷重建，会二次确认）
    """
    v = validate_plan(plan)
    if not v["ok"]:
        return {"ok": False, "errors": v["errors"], "warnings": v["warnings"]}
    clean = v["clean"]
    projection = build_projection(clean)

    if mode not in ("append", "replace"):
        mode = "append"
    base = base if isinstance(base, dict) else {}
    try:
        n_students = int(base.get("nStudents") or 80)
    except (TypeError, ValueError):
        n_students = 80
    n_students = max(1, min(MAX_STUDENTS, n_students))

    base_mods = {}
    base_order = []
    for m in base.get("modules") or []:
        if not isinstance(m, dict) or not m.get("name"):
            continue
        name = str(m["name"])
        base_mods[name] = m
        if name not in base_order:
            base_order.append(name)

    # 以 (组块, 全局顺序) 汇总本卷维度
    new_counts = {g: len(seq) for g, seq in projection["sequences"].items()}
    plan_groups = projection["group_order"]

    modules_out = []

    if mode == "append":
        # 先放未被本卷触及的既有组块（原样保留），再处理被触及/新增组块
        for name in base_order:
            bm = base_mods[name]
            try:
                old_items = max(0, int(bm.get("items") or 0))
            except (TypeError, ValueError):
                old_items = 0
            old_rows = bm.get("data") or []
            norm_rows = []
            for s in range(n_students):
                row = old_rows[s] if s < len(old_rows) else []
                row = [_norm_cell(x) for x in (row or [])]
                # 行宽对齐到 old_items
                if len(row) < old_items:
                    row = row + [None] * (old_items - len(row))
                else:
                    row = row[:old_items]
                norm_rows.append(row)
            if name in new_counts:
                add = new_counts[name]
                items = old_items + add
                for r in norm_rows:
                    r.extend([None] * add)  # 新观测槽位留空，待录入
            else:
                items = old_items
            modules_out.append({
                "name": name, "items": items,
                "params": _params_from(bm), "data": norm_rows,
            })
        # 本卷引入的全新组块（追加到末尾）
        for g in plan_groups:
            if g in base_mods:
                continue
            add = new_counts[g]
            data = [[None] * add for _ in range(n_students)]
            modules_out.append({
                "name": g, "items": add,
                "params": dict(DEFAULT_PARAMS), "data": data,
            })
    else:  # replace：仅按本卷组块重建，全部观测留空
        for g in plan_groups:
            add = new_counts[g]
            bm = base_mods.get(g)
            data = [[None] * add for _ in range(n_students)]
            modules_out.append({
                "name": g, "items": add,
                "params": _params_from(bm), "data": data,
            })

    # 最终防御性闸门（宿主桥还会再校验一次）
    if len(modules_out) > MAX_MODULES:
        return {"ok": False, "errors": ["物化后模块数 %d 超过上限 %d"
                                        % (len(modules_out), MAX_MODULES)]}
    for m in modules_out:
        if m["items"] < 1 or m["items"] > MAX_ITEMS_PER_MODULE:
            return {"ok": False, "errors": ["组块「%s」项数越界: %s"
                                            % (m["name"], m["items"])]}

    # 汇总追加/新建统计（供 UI 提示）
    created = [g for g in plan_groups if g not in base_mods]
    extended = [g for g in plan_groups if g in base_mods]
    snapshot = {
        "nStudents": n_students,
        "modules": modules_out,
        # 来源标记：applySnapshot 忽略未知字段，不影响主程序
        "merit_funnel": {
            "version": "0.1.0", "mode": mode,
            "paper": clean["paper"],
            "group_order": plan_groups,
            "projection": projection,
        },
    }
    return {
        "ok": True,
        "snapshot": snapshot,
        "projection": projection,
        "summary": {
            "mode": mode,
            "nStudents": n_students,
            "moduleCount": len(modules_out),
            "itemCount": sum(m["items"] for m in modules_out),
            "planGroups": plan_groups,
            "createdGroups": created,
            "extendedGroups": extended,
            "newDimensions": v["total_dimensions"],
            "warnings": v["warnings"],
        },
    }
