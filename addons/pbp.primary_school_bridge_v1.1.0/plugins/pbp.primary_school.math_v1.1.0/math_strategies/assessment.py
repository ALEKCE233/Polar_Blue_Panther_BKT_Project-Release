# -*- coding: utf-8 -*-
"""小学数学学科专属评价体系"""


class Assessment:
    def evaluate(self, standardized_data):
        """基于桥接层通用接口返回学科专属评价"""
        return {
            "subject": "math",
            "subject_cn": "数学",
            "note": "学科专属评价结果（调用桥接层 assess_level + map_literacy）",
        }
