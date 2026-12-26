# -*- coding: utf-8 -*-
"""
scoremap.py —— 分数→0/1 换算规则
"""


def objective_score_rule(score, full_score=1.0):
    """
    客观题换算：满分=1，否则=0
    """
    if score is None:
        return None
    try:
        s = float(score)
    except (TypeError, ValueError):
        return None
    return 1 if s >= full_score else 0


def subjective_score_rule(score, full_score, threshold_pct=60):
    """
    主观题换算：得分率 >= threshold_pct% 记为 1
    """
    if score is None:
        return None
    try:
        s = float(score)
    except (TypeError, ValueError):
        return None

    if full_score <= 0:
        return None

    ratio = s / full_score
    return 1 if ratio >= (threshold_pct / 100.0) else 0


def apply_scoremap(rows, scoremap_config):
    """
    应用分数换算规则到整行数据
    scoremap_config: {
        "type": "objective" / "subjective",
        "full_score": 1.0,
        "threshold_pct": 60  # 仅主观题
    }
    """
    results = []
    rule_type = scoremap_config.get("type", "objective")
    full_score = scoremap_config.get("full_score", 1.0)
    threshold_pct = scoremap_config.get("threshold_pct", 60)

    for row in rows:
        student_id = row.get("student_id")
        item_id = row.get("item_id")
        raw_score = row.get("score")

        if rule_type == "objective":
            score = objective_score_rule(raw_score, full_score)
        else:
            score = subjective_score_rule(raw_score, full_score, threshold_pct)

        results.append({
            "student_id": student_id,
            "item_id": item_id,
            "score": score,
            "raw_score": raw_score,
            "source": "vendor_excel",
            "confidence": 1.0
        })

    return results


def normalize_columns_to_rows(headers, data_rows, column_mapping):
    """
    把宽表（一行一个学生，多列小题分）转成归一化行格式
    """
    normalized_rows = []

    for row in data_rows:
        sid_idx = column_mapping.get("student_id_idx")
        if sid_idx is None:
            continue

        student_id = str(row[sid_idx]).strip() if sid_idx < len(row) else ""
        if not student_id:
            continue

        for item in column_mapping.get("item_cols", []):
            col_idx = item["col_idx"]
            item_id = item["item_id"]
            score = row[col_idx] if col_idx < len(row) else None

            normalized_rows.append({
                "student_id": student_id,
                "item_id": item_id,
                "score": score
            })

    return normalized_rows
