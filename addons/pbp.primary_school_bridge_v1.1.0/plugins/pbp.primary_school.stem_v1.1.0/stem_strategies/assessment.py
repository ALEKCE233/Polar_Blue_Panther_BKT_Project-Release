# -*- coding: utf-8 -*-
"""小学 STEM 跨学科专属评价体系（具体素养维度由桥接层 literacy_dimensions 计算）"""


class Assessment:
    def evaluate(self, standardized_data):
        """基于桥接层通用接口返回学科专属评价"""
        return {
            "subject": "stem",
            "subject_cn": "STEM 跨学科",
            "cross_disciplinary": True,
            "note": "跨学科项目式评价（科学探究/技术应用/工程设计/数学建模/系统思维）",
        }
