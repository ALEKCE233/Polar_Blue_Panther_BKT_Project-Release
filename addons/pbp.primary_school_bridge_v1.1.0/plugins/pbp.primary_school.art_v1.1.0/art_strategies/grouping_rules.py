# -*- coding: utf-8 -*-
"""小学美术学科专属分组策略"""


class GroupingRules:
    def group(self, students, group_size=4):
        """学科专属分组（基于桥接层基础策略）"""
        return {"strategy": "art_default", "size": group_size}
