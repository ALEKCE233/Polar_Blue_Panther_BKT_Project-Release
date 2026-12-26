# -*- coding: utf-8 -*-
"""
rule_mapper.py
==============
确定性规则映射层（不是 AI，不调用模型）。

所有学情结论（掌握等级、班级薄弱项、预警名单、教学建议方向）都由本模块产生。
LLM 只负责把本模块的结论改写成通顺的教师口吻，不允许自行下判断。

阈值可通过 mappings/grade_thresholds.json 配置；默认三档（满足验收 E7）：
    P >= 0.80  熟练掌握 mastered
    0.40<=P<0.80 基本掌握 proficient
    P < 0.40  未掌握 needs_help
"""
from __future__ import annotations

import json
import os

_ADDON_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 内置兜底（与默认 grade_thresholds.json 一致），保证配置缺失也能工作
DEFAULT_BANDS = [
    {"min": 0.80, "grade_key": "mastered", "grade_label": "熟练掌握",
     "grade_label_en": "Mastered", "recommended_action": "保持",
     "recommended_action_en": "Maintain"},
    {"min": 0.40, "grade_key": "proficient", "grade_label": "基本掌握",
     "grade_label_en": "Proficient", "recommended_action": "巩固",
     "recommended_action_en": "Consolidate"},
    {"min": 0.00, "grade_key": "needs_help", "grade_label": "未掌握",
     "grade_label_en": "Needs Help", "recommended_action": "重点关注",
     "recommended_action_en": "Focused tutoring"},
]
DEFAULT_WEAK_BELOW = 0.40
DEFAULT_ATRISK_BELOW = 0.40


def load_thresholds(mappings_dir=None):
    """读取等级阈值配置；任何失败都回退到内置默认值。"""
    path = os.path.join(mappings_dir or os.path.join(_ADDON_ROOT, "mappings"),
                        "grade_thresholds.json")
    try:
        with open(path, "r", encoding="utf-8") as f:
            cfg = json.load(f)
        bands = sorted(cfg.get("bands", DEFAULT_BANDS),
                       key=lambda b: -float(b.get("min", 0)))
        return {
            "bands": bands,
            "weak_below": float(cfg.get("weak_item_avg_below", DEFAULT_WEAK_BELOW)),
            "atrisk_below": float(cfg.get("at_risk_student_avg_below", DEFAULT_ATRISK_BELOW)),
        }
    except Exception:
        return {"bands": DEFAULT_BANDS, "weak_below": DEFAULT_WEAK_BELOW,
                "atrisk_below": DEFAULT_ATRISK_BELOW}


def load_action_phrases(mappings_dir=None):
    path = os.path.join(mappings_dir or os.path.join(_ADDON_ROOT, "mappings"),
                        "action_phrases.json")
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return {k: v for k, v in data.items() if isinstance(v, dict)}
    except Exception:
        return {}


def _mean(values):
    vals = [v for v in values if v is not None]
    if not vals:
        return None
    return sum(vals) / len(vals)


def map_probability(p, bands=None):
    """把单个掌握概率映射为确定性等级。"""
    if bands is None:
        bands = DEFAULT_BANDS
    if p is None:
        return None
    p = float(p)
    if p != p:  # NaN
        return None
    p = max(0.0, min(1.0, p))
    for band in bands:
        if p >= float(band.get("min", 0)):
            return {
                "probability": round(p, 3),
                "grade_key": band.get("grade_key"),
                "grade_label": band.get("grade_label"),
                "grade_label_en": band.get("grade_label_en"),
                "recommended_action": band.get("recommended_action"),
                "recommended_action_en": band.get("recommended_action_en"),
            }
    return None


def map_class_summary(norm, cfg=None):
    """班级总览：纯统计，确定性。norm 为 result_normalizer.normalize 的输出。"""
    cfg = cfg or load_thresholds()
    bands = cfg["bands"]
    students = norm["students"]
    items = norm["items"]
    matrix = norm["matrix"]

    # 每个知识点的班级平均
    item_stats = []
    for j, item in enumerate(items):
        col = [matrix[i][j] if j < len(matrix[i]) else None for i in range(len(students))]
        avg = _mean(col)
        grade = map_probability(avg, bands) if avg is not None else None
        item_stats.append({
            "item": item,
            "avg": round(avg, 3) if avg is not None else None,
            "grade": grade,
            "weak": (avg is not None and avg < cfg["weak_below"]),
        })

    # 每个学生的平均
    student_stats = []
    for i, stu in enumerate(students):
        row = matrix[i] if i < len(matrix) else []
        avg = _mean(row)
        grade = map_probability(avg, bands) if avg is not None else None
        student_stats.append({
            "student": stu,
            "avg": round(avg, 3) if avg is not None else None,
            "grade": grade,
            "at_risk": (avg is not None and avg < cfg["atrisk_below"]),
        })

    all_probs = [p for row in matrix for p in row if p is not None]
    class_avg = round(sum(all_probs) / len(all_probs), 3) if all_probs else None

    return {
        "total_students": len(students),
        "total_items": len(items),
        "class_avg": class_avg,
        "class_grade": map_probability(class_avg, bands) if class_avg is not None else None,
        "weak_items": [s["item"] for s in item_stats if s["weak"]],
        "at_risk_students": [s["student"] for s in student_stats if s["at_risk"]],
        "item_stats": item_stats,
        "student_stats": student_stats,
    }


def map_student_detail(norm, student, cfg=None):
    """单生详评：逐知识点的确定性等级。"""
    cfg = cfg or load_thresholds()
    bands = cfg["bands"]
    items = norm["items"]
    students = norm["students"]
    if student not in students:
        return None
    i = students.index(student)
    row = norm["matrix"][i] if i < len(norm["matrix"]) else []
    rows = []
    for j, item in enumerate(items):
        p = row[j] if j < len(row) else None
        rows.append({
            "item": item,
            "probability": round(p, 3) if p is not None else None,
            "grade": map_probability(p, bands),
        })
    avg = _mean(row)
    return {
        "student": student,
        "avg": round(avg, 3) if avg is not None else None,
        "grade": map_probability(avg, bands) if avg is not None else None,
        "weak_items": [r["item"] for r in rows
                       if r["grade"] and r["grade"]["grade_key"] == "needs_help"],
        "rows": rows,
    }


def fallback_class_text(summary, phrases=None):
    """班级总览的确定性模板文案（模型不可用 / 输出越界时直接展示）。"""
    phrases = phrases or {}
    n = summary["total_students"]
    k = summary["total_items"]
    avg = summary["class_avg"]
    parts = []
    avg_txt = "数据不足" if avg is None else "%.2f" % avg
    grade_label = (summary.get("class_grade") or {}).get("grade_label", "")
    parts.append("本次共追踪 %d 名学生、%d 个知识点，班级平均掌握概率 %s，整体等级：%s。"
                 % (n, k, avg_txt, grade_label or "—"))
    if summary["weak_items"]:
        parts.append("班级薄弱知识点：%s（平均低于 %.2f），建议面向全班重新讲解。"
                     % ("、".join(summary["weak_items"]), 0.40))
    if summary["at_risk_students"]:
        parts.append("重点关注学生：%s，建议列入辅导名单。"
                     % "、".join(summary["at_risk_students"]))
    else:
        parts.append("暂无整体掌握低于阈值的学生。")
    return "".join(parts)


def fallback_student_text(detail, phrases=None):
    """单生详评的确定性模板文案。"""
    if detail is None:
        return "未找到该学生的追踪数据。"
    stu = detail["student"]
    avg = detail["avg"]
    avg_txt = "数据不足" if avg is None else "%.2f" % avg
    grade = (detail.get("grade") or {}).get("grade_label", "—")
    head = "学生 %s 的平均掌握概率 %s，整体等级：%s。" % (stu, avg_txt, grade)
    lines = []
    for r in detail["rows"]:
        if r["probability"] is None:
            continue
        g = (r["grade"] or {}).get("grade_label", "—")
        action = (r["grade"] or {}).get("recommended_action", "")
        lines.append("【%s】%.2f，%s，建议%s" %
                     (r["item"], r["probability"], g, action))
    body = "；".join(lines) + ("。" if lines else "")
    return head + body
