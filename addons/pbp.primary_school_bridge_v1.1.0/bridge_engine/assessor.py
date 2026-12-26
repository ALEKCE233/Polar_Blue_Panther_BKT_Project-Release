# -*- coding: utf-8 -*-
"""2.2.2 小学学情等级与评价话术模板（对标 2022 新课标）"""

LEVELS = [
    {"min": 0.90, "level": "已稳固掌握", "label": "能独立、熟练运用",
     "advice": "已能独立运用该知识点，可进入下一阶段学习"},
    {"min": 0.75, "level": "基本掌握", "label": "基本理解，偶有疏漏",
     "advice": "已基本掌握，建议少量巩固练习"},
    {"min": 0.50, "level": "正在形成", "label": "初步理解，需引导",
     "advice": "正在形成中，建议针对性练习"},
    {"min": 0.25, "level": "初步接触", "label": "开始建立认知",
     "advice": "刚开始接触，建议教师讲解"},
    {"min": 0.0,  "level": "未建立",   "label": "尚未建立认知",
     "advice": "尚未建立该知识点认知，建议重新教学"},
]


class Assessor:
    """基于 BKT 掌握概率映射学情等级"""

    def assess(self, probability):
        p = max(0.0, min(1.0, float(probability)))
        for lv in LEVELS:
            if p >= lv["min"]:
                return (lv["level"], lv["label"], lv["advice"])
        return ("未建立", "尚未建立认知", "尚未建立该知识点认知，建议重新教学")

    def get_thresholds(self):
        return {"levels": LEVELS}
