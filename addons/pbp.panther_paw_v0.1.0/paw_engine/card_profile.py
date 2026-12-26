# -*- coding: utf-8 -*-
"""答题卡配置模板（card profile）：读写、逐题配置、归一化、按题型推导。

v2（高模块化，仿通用答题卡形制）：
支持 5 种题型，逐题可增删、排序、调分：
  · choice  选择题（方括号带字母，选项数 2~8 可调；单选/多选/不定项）
  · blank   填空题（横线，横线长度与空数可调）
  · judge   判断题（[√][×]，可在其后加横线）
  · short   简答题（作答区行数可调，可插入图片素材）
  · write   写作题（中文方格纸 / 英文横线纸，行列可调）

兼容性：旧版只有 kind(objective/subjective)+options+answer 的模板照常读取；
objective 映射为 choice（固定 √× 则 judge），subjective 映射为 short。
OMR 仍只消费 kind=objective（choice/judge）的题，其余转教师阅卷。
"""
import json
import os

# 题型 -> 客观/主观（客观题可 OMR 0/1，主观题转教师阅卷）
TYPES = ("choice", "blank", "judge", "short", "write")
TYPE_KIND = {
    "choice": "objective",
    "judge": "objective",
    "blank": "subjective",
    "short": "subjective",
    "write": "subjective",
}
CHOICE_MODES = ("single", "multi", "indef")
PAPERS = ("square", "lined")

_TYPE_LABEL = {
    "choice": "选择题", "blank": "填空题", "judge": "判断题",
    "short": "简答题", "write": "写作题",
}


def _clamp_int(value, default, lo, hi):
    try:
        n = int(value)
    except (TypeError, ValueError):
        return default
    return max(lo, min(hi, n))


def _clamp_float(value, default, lo, hi):
    try:
        n = float(value)
    except (TypeError, ValueError):
        return default
    return max(lo, min(hi, n))


def _type_label(t):
    return _TYPE_LABEL.get(t, t)


def default_card_profile():
    """默认答题卡配置（学科大字标题 + 10 道单选选择题）。"""
    return {
        "name": "默认答题卡",
        "subject": "考试通用答题卡",     # 顶部大字标题（可编辑，学科/考试名）
        "test_name": "",
        "class_name": "",
        "date": "",
        "sid_digits": 2,
        "columns": 4,                   # 客观题排版列数（1~6）
        "blank_per_row": 1,             # 填空题每行题数（1~5；1=每题独占一行）
        "layout": "single",
        "page_size": "A4",
        "options_per_item": 4,          # 全局默认每题选项数（逐题可覆盖）
        "num_items": 10,
        "answer_key": [],
        "subjective_regions": [],
        "items": [],
    }


def make_item(item_id=None, type_="choice", options=None, answer=None,
              score=2, **extra):
    """构造一道题的配置（兼容旧 kind 参数）。"""
    kind = extra.pop("kind", None)
    if type_ not in TYPES:
        # 旧数据：只有 kind
        if kind == "subjective":
            type_ = "short"
        else:
            type_ = "choice"
    if options is None:
        options = ["A", "B", "C", "D"] if type_ == "choice" else []
    item = {
        "item_id": item_id or "",
        "type": type_,
        "kind": TYPE_KIND[type_],
        "score": _clamp_float(score, _default_score(type_), 0, 100),
        "options": list(options),
        "choice_mode": extra.get("choice_mode", "single"),
        "answer": answer if answer is not None else "",
        # 填空
        "blank_count": extra.get("blank_count", 1),
        "line_len": extra.get("line_len", 18),
        # 判断
        "judge_line": extra.get("judge_line", False),
        # 简答
        "answer_rows": extra.get("answer_rows", 4),
        "images": extra.get("images", []),
        # 写作
        "paper": extra.get("paper", "square"),
        "paper_rows": extra.get("paper_rows", 12),
        "paper_cols": extra.get("paper_cols", 20),
        "note": extra.get("note", ""),
        # 判断题后横线长度（字符数，4~60）；每题对应知识组块（module）
        "judge_line_len": _clamp_int(extra.get("judge_line_len", 18), 18, 4, 60),
        "module_id": str(extra.get("module_id", "") or "").strip()[:64],
    }
    return item


def _default_score(type_):
    return {
        "choice": 2, "judge": 1, "blank": 2,
        "short": 6, "write": 25,
    }.get(type_, 2)


def _normalize_item(raw, idx, global_opts):
    """归一化单题；返回 (item_dict_or_None, errors)。"""
    errors = []
    if not isinstance(raw, dict):
        return None, errors

    item_id = str(raw.get("item_id") or ("Q%d" % (idx + 1))).strip() or ("Q%d" % (idx + 1))

    # 题型识别：优先 type，回退旧 kind
    type_ = raw.get("type")
    if type_ not in TYPES:
        type_ = "short" if raw.get("kind") == "subjective" else "choice"

    # 判断题特征：选项为 √/×
    opts = raw.get("options")
    if isinstance(opts, list):
        opts = [str(x).strip() for x in opts if str(x).strip()]
    else:
        opts = []
    norm_opts = [o for o in opts if o and o not in ("√", "×")]
    if type_ == "choice" and set(o for o in opts if o in ("√", "×")) and not norm_opts:
        type_ = "judge"
    if type_ == "judge":
        opts = ["√", "×"]
    elif type_ == "choice":
        if not opts:
            opts = [chr(ord("A") + i) for i in range(global_opts)]
        opts = opts[:8]
    else:
        opts = []

    choice_mode = raw.get("choice_mode", "single")
    if choice_mode not in CHOICE_MODES:
        choice_mode = "single"

    answer = str(raw.get("answer", "") if raw.get("answer") is not None else "").strip()
    if type_ == "choice" and answer:
        # 选中答案解析（支持可自由编辑的选项标签）：
        #  · 含逗号：按逗号拆分（用于多字符标签，如 "对,错"）；
        #  · 无逗号且所有选项均为单字符：逐字符连写（兼容旧版 "AB"）；
        #  · 选项含多字符：整串视为一个标签。
        if ("," in answer) or ("，" in answer):
            chosen = [x.strip() for x in answer.replace("，", ",").split(",") if x.strip()]
        elif all(len(o) <= 1 for o in opts):
            chosen = list(answer.replace(" ", "").upper())
        else:
            chosen = [answer]
        bad = [c for c in chosen if c not in opts]
        if bad:
            errors.append("题 %s 的答案 %s 含非选项 %s" % (item_id, answer, bad))
        else:
            # 规范化：单字符标签连写；含多字符标签时逗号分隔
            valid = [c for c in chosen if c in opts]
            answer = "".join(valid) if all(len(o) <= 1 for o in opts) else ",".join(valid)

    score = _clamp_float(raw.get("score", _default_score(type_)), _default_score(type_), 0, 100)

    # 图片素材（简答）：保留 {id,name,data} 及框内几何字段
    #   fw —— 占作答框内宽比例；ar —— 自然宽高比；
    #   fx/fy —— 框内相对位置（0~1），任一 <0 表示自动堆叠（未手动拖动）。
    images = []
    if type_ == "short" and isinstance(raw.get("images"), list):
        for im in raw["images"][:12]:
            if not isinstance(im, dict):
                continue
            data = im.get("data")
            entry = {
                "id": str(im.get("id") or "")[:64],
                "name": str(im.get("name") or "图片")[:120],
                "data": data if isinstance(data, str) and len(data) < 8_000_000 else "",
            }
            fw = _clamp_float(im.get("fw", 0.36), 0.36, 0.10, 0.95)
            ar = _clamp_float(im.get("ar", 1.8), 1.8, 0.3, 6.0)
            try:
                fx = float(im.get("fx", -1))
                fy = float(im.get("fy", -1))
            except (TypeError, ValueError):
                fx = fy = -1.0
            entry["fw"] = fw
            entry["ar"] = ar
            # 图片显式缩放百分比（1~1000，100=默认大小；按钮步进 5，输入精度 1）
            entry["scale"] = _clamp_int(im.get("scale", 100), 100, 1, 1000)
            if fx >= 0 and fy >= 0:
                entry["fx"] = max(0.0, min(1.0, fx))
                entry["fy"] = max(0.0, min(1.0, fy))
            else:
                # 任一坐标缺失 => 自动堆叠
                entry["fx"] = -1.0
                entry["fy"] = -1.0
            images.append(entry)

    item = {
        "item_id": item_id,
        "type": type_,
        "kind": TYPE_KIND[type_],
        "type_label": _TYPE_LABEL[type_],
        "score": score,
        "options": opts,
        "choice_mode": choice_mode,
        "answer": answer,
        "blank_count": _clamp_int(raw.get("blank_count", 1), 1, 1, 10),
        "line_len": _clamp_int(raw.get("line_len", 18), 18, 4, 60),
        "judge_line": bool(raw.get("judge_line", False)),
        "answer_rows": _clamp_int(raw.get("answer_rows", 4), 4, 1, 40),
        "images": images,
        "paper": raw.get("paper") if raw.get("paper") in PAPERS else "square",
        "paper_rows": _clamp_int(raw.get("paper_rows", 12), 12, 1, 40),
        "paper_cols": _clamp_int(raw.get("paper_cols", 20), 20, 5, 40),
        "note": str(raw.get("note", "") or "")[:200],
        "judge_line_len": _clamp_int(raw.get("judge_line_len", 18), 18, 4, 60),
        "module_id": str(raw.get("module_id", "") or "").strip()[:64],
    }
    return item, errors


def normalize_profile(profile):
    """把前端传入的 profile 归一化并补齐 items；返回 (normalized, errors)。"""
    p = default_card_profile()
    if isinstance(profile, dict):
        for k in p:
            if k in profile:
                p[k] = profile[k]
        # 顶部大标题
        for k in ("subject", "test_name", "class_name", "date"):
            if k in profile:
                p[k] = str(profile.get(k) or "")[:120]

    p["sid_digits"] = _clamp_int(p.get("sid_digits", 2), 2, 1, 4)
    p["columns"] = _clamp_int(p.get("columns", 4), 4, 1, 6)
    p["blank_per_row"] = _clamp_int(p.get("blank_per_row", 1), 1, 1, 5)
    global_opts = _clamp_int(p.get("options_per_item", 4), 4, 2, 8)
    p["options_per_item"] = global_opts

    errors = []
    norm_items = []
    items = p.get("items")
    if isinstance(items, list) and items:
        seen = set()
        for idx, raw in enumerate(items):
            item, ierr = _normalize_item(raw, idx, global_opts)
            errors.extend(ierr)
            if item is None:
                continue
            if item["item_id"] in seen:
                errors.append("题号重复：%s" % item["item_id"])
            seen.add(item["item_id"])
            norm_items.append(item)
    else:
        try:
            n = int(p.get("num_items", 10))
        except (TypeError, ValueError):
            n = 10
        n = max(1, min(200, n))
        for i in range(n):
            norm_items.append(make_item("Q%d" % (i + 1), "choice",
                                        [chr(ord("A") + j) for j in range(global_opts)]))

    p["items"] = norm_items
    p["num_items"] = len(norm_items)

    # 客观题答案键（OMR 消费）；主观题作答区（带满分）
    p["answer_key"] = [
        {"item_id": it["item_id"], "answer": it["answer"], "score": it["score"],
         "module_id": it.get("module_id", "")}
        for it in norm_items if it["kind"] == "objective"
    ]
    p["subjective_regions"] = [
        {"item_id": it["item_id"], "region_id": it["item_id"],
         "type": it["type"], "type_label": it["type_label"], "full_score": it["score"],
         "module_id": it.get("module_id", "")}
        for it in norm_items if it["kind"] == "subjective"
    ]
    return p, errors


def validate_card_profile(profile):
    """校验答题卡配置（保留旧接口，返回错误列表）。"""
    p, errors = normalize_profile(profile)
    if not p["items"]:
        errors.append("题目数必须大于 0")
    return errors
