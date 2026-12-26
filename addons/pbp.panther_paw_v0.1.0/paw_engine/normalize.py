# -*- coding: utf-8 -*-
"""统一输出契约：student_id / item_id / score / source / confidence"""

def normalize_row(student_id, item_id, score, source="tap", confidence=1.0):
    """单条归一化记录"""
    return {
        "student_id": student_id,
        "item_id": item_id,
        "score": score,  # 0 / 1 / null
        "source": source,
        "confidence": confidence
    }


def build_normalized_payload(assessment_id, rows):
    """构建归一化输出载荷"""
    return {
        "assessment_id": assessment_id,
        "columns": ["student_id", "item_id", "score", "source", "confidence"],
        "rows": rows
    }
