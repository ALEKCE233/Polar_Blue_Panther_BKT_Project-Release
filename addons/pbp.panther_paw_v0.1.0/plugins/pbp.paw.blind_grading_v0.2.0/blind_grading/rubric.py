# -*- coding: utf-8 -*-
"""
rubric.py —— 评分量规 + 得分率→0/1 换算
"""


class Rubric:
    """评分量规"""

    def __init__(self, region_id, full_score=10, levels=None):
        """
        levels: [
            {"name": "优秀", "min_ratio": 0.8, "score": 1},
            {"name": "合格", "min_ratio": 0.6, "score": 1},
            {"name": "待改进", "min_ratio": 0.0, "score": 0}
        ]
        """
        self.region_id = region_id
        self.full_score = full_score
        self.levels = levels or [
            {"name": "完全正确", "min_ratio": 1.0, "score": 1},
            {"name": "基本正确", "min_ratio": 0.6, "score": 1},
            {"name": "部分正确", "min_ratio": 0.3, "score": 0},
            {"name": "错误", "min_ratio": 0.0, "score": 0}
        ]

    def score_to_binary(self, score):
        """
        得分 → 0/1
        根据得分率和量规阈值
        """
        if score is None:
            return None

        try:
            s = float(score)
        except (TypeError, ValueError):
            return None

        ratio = s / self.full_score if self.full_score > 0 else 0

        # 从高到低匹配
        for level in sorted(self.levels, key=lambda x: -x["min_ratio"]):
            if ratio >= level["min_ratio"]:
                return level["score"]

        return 0

    def get_level_name(self, score):
        """获取等级名称"""
        if score is None:
            return "未评"

        try:
            s = float(score)
        except (TypeError, ValueError):
            return "无效"

        ratio = s / self.full_score if self.full_score > 0 else 0

        for level in sorted(self.levels, key=lambda x: -x["min_ratio"]):
            if ratio >= level["min_ratio"]:
                return level["name"]

        return "错误"

    def describe(self):
        """量规描述（用于 UI 显示）"""
        return {
            "region_id": self.region_id,
            "full_score": self.full_score,
            "levels": self.levels
        }


def default_rubrics(subjective_regions):
    """
    为所有主观题生成默认量规
    """
    rubrics = {}
    for region in subjective_regions:
        region_id = region.get("region_id", "S1")
        full_score = region.get("full_score", 10)
        rubrics[region_id] = Rubric(region_id, full_score)
    return rubrics
