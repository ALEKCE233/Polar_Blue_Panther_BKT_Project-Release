# -*- coding: utf-8 -*-
"""
schema.py —— 结构化输出 JSON Schema 校验 + 归一化
"""
import json


def validate_grading_output(text, expected_items=None):
    """
    校验视觉模型输出的结构化 JSON
    expected_items: 预期题号列表 ["Q1", "Q2", ...]，None 则不校验
    """
    errors = []
    warnings = []

    # 尝试提取 JSON（模型可能输出多余文字）
    json_text = extract_json_from_text(text)
    if not json_text:
        return {
            "ok": False,
            "errors": ["输出中未找到合法 JSON"],
            "warnings": warnings,
            "data": None
        }

    try:
        data = json.loads(json_text)
    except json.JSONDecodeError as e:
        return {
            "ok": False,
            "errors": [f"JSON 解析失败: {e}"],
            "warnings": warnings,
            "data": None
        }

    # 校验顶层字段
    if not isinstance(data, dict):
        return {
            "ok": False,
            "errors": ["输出不是 JSON 对象"],
            "warnings": warnings,
            "data": None
        }

    # student_id（可选）
    student_id = data.get("student_id")

    # answers 数组
    answers = data.get("answers", [])
    if not isinstance(answers, list):
        return {
            "ok": False,
            "errors": ["answers 不是数组"],
            "warnings": warnings,
            "data": None
        }

    # ---- 题号归一化 ----
    import re as _re

    def _norm_item_id(raw):
        s = str(raw if raw is not None else "").strip()
        m = _re.search(r"(\d+)", s)
        if m:
            return "Q" + m.group(1)
        return s

    # 解析出原始题项（带归一化题号），不丢弃
    parsed = []
    for ans in answers:
        if not isinstance(ans, dict):
            warnings.append("跳过非对象题项")
            continue
        score = ans.get("score")
        confidence = ans.get("confidence", 0.5)
        if score not in (0, 1, None):
            warnings.append(f"题号 {ans.get('item_id')} 的 score={score} 非法，已置 None")
            score = None
        try:
            confidence = float(confidence)
            confidence = max(0.0, min(1.0, confidence))
        except (TypeError, ValueError):
            confidence = 0.5
        parsed.append({
            "item_id": _norm_item_id(ans.get("item_id")),
            "raw_item_id": ans.get("item_id"),
            "score": score,
            "confidence": confidence,
            "mark": ans.get("mark", "unknown")
        })

    # ---- 题号映射：优先按位置对齐（模型常输出 1/2 而配置是 Q1/Q2）----
    valid_answers = []
    if expected_items and parsed and len(parsed) == len(expected_items):
        for idx, item in enumerate(parsed):
            item["item_id"] = expected_items[idx]
            valid_answers.append(item)
    else:
        for item in parsed:
            if expected_items and item["item_id"] not in expected_items:
                # 配置存在却对不上：保留但给警告，不静默丢题
                warnings.append(f"题号 {item['raw_item_id']}（归一化为 {item['item_id']}）不在预期范围，已保留待人工确认")
            valid_answers.append(item)

    return {
        "ok": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "data": {
            "student_id": student_id,
            "answers": valid_answers,
            "warnings": data.get("warnings", [])
        }
    }


def extract_json_from_text(text):
    """
    从模型输出文本中提取 JSON
    模型可能在 JSON 前后加了多余文字
    """
    # 尝试直接解析
    try:
        json.loads(text)
        return text
    except json.JSONDecodeError:
        pass

    # 找 { ... } 块
    start = text.find("{")
    end = text.rfind("}")
    if start >= 0 and end > start:
        candidate = text[start:end+1]
        try:
            json.loads(candidate)
            return candidate
        except json.JSONDecodeError:
            pass

    return None


def normalize_to_bkt_records(validated_data):
    """
    把校验后的结果归一化为 BKT 记录格式
    """
    if not validated_data or not validated_data.get("ok"):
        return []

    student_id = validated_data["data"]["student_id"] or "unknown"
    records = []

    for ans in validated_data["data"]["answers"]:
        records.append({
            "student_id": student_id,
            "item_id": ans["item_id"],
            "score": ans["score"],
            "confidence": ans["confidence"],
            "source": "vlm_eye_of_sleuth"
        })

    return records
