# -*- coding: utf-8 -*-
"""
vendors.py —— 厂商表头指纹与预设
智学网 / 极课 / 七天 / 通用
"""


# 厂商表头指纹库
VENDOR_PRESETS = {
    "极课大数据": {
        "keywords": ["准考证号", "姓名", "小题分", "班级", "学号"],
        "student_id_col": "准考证号",
        "name_col": "姓名",
        "score_col_pattern": r"第\d+题.*分",
        "vendor_name": "极课大数据"
    },
    "七天网络": {
        "keywords": ["考生号", "姓名", "小题得分", "学校", "班级"],
        "student_id_col": "考生号",
        "name_col": "姓名",
        "score_col_pattern": r"Q\d+.*分",
        "vendor_name": "七天网络"
    },
    "智学网": {
        "keywords": ["准考证号", "姓名", "客观题", "主观题", "总分"],
        "student_id_col": "准考证号",
        "name_col": "姓名",
        "score_col_pattern": r"\d+题.*得分",
        "vendor_name": "智学网"
    },
    "通用": {
        "keywords": ["学号", "姓名", "成绩"],
        "student_id_col": "学号",
        "name_col": "姓名",
        "score_col_pattern": r"题\d+",
        "vendor_name": "通用"
    }
}


def detect_vendor(headers):
    """
    自动识别厂商类型（表头指纹匹配）
    headers: 表头列名列表
    返回：厂商名称或 None
    """
    header_text = " ".join(headers)
    best_match = None
    best_score = 0

    for vendor_name, preset in VENDOR_PRESETS.items():
        if vendor_name == "通用":
            continue
        score = 0
        for kw in preset["keywords"]:
            if kw in header_text:
                score += 1
        if score > best_score:
            best_score = score
            best_match = vendor_name

    # 至少匹配 2 个关键字才算
    if best_score >= 2:
        return best_match

    # 否则用通用
    return "通用"


def get_vendor_preset(vendor_name):
    """获取厂商预设"""
    return VENDOR_PRESETS.get(vendor_name, VENDOR_PRESETS["通用"])


def map_columns(headers, column_map):
    """
    应用列映射
    column_map: {
        "student_id": "准考证号",
        "name": "姓名",
        "items": ["第1题分", "第2题分", ...]
    }
    返回：映射后的列索引字典
    """
    result = {}

    # 学号列
    if column_map.get("student_id"):
        sid_col = column_map["student_id"]
        if sid_col in headers:
            result["student_id_idx"] = headers.index(sid_col)

    # 姓名列
    if column_map.get("name"):
        name_col = column_map["name"]
        if name_col in headers:
            result["name_idx"] = headers.index(name_col)

    # 题目列
    item_cols = []
    for item_name in column_map.get("items", []):
        if item_name in headers:
            item_cols.append({
                "item_id": item_name,
                "col_idx": headers.index(item_name)
            })
    result["item_cols"] = item_cols

    return result
