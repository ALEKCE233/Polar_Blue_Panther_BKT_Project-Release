# -*- coding: utf-8 -*-
"""小学 STEM 跨学科项目分组策略（异质角色小组：探究/工程/技术/数据分工）"""


class GroupingRules:
    def group(self, students, group_size=4):
        """项目式异质分组，按跨学科角色分工，默认 4 人一组"""
        return {
            "strategy": "stem_project_role_team",
            "size": group_size,
            "roles": ["科学探究", "工程技术", "技术编程", "数据测量"],
        }
