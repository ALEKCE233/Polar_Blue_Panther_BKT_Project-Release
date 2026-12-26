# -*- coding: utf-8 -*-
"""小学 STEAM 跨学科项目知识组块划分（科学·技术·工程·艺术·数学融合）。

STEAM 以项目式学习为主，组块按跨学科任务域组织，而非单一学科章节。
"""

BLOCKS = [
    {
        "id": "scientific_inquiry",
        "name": "科学探究",
        "children": [
            "提出问题与假设",
            "观察与实验",
            "搜集证据",
            "解释与结论",
        ],
    },
    {
        "id": "technology_application",
        "name": "技术应用",
        "children": [
            "工具使用",
            "编程与控制",
            "信息与数字技术",
            "技术安全与规范",
        ],
    },
    {
        "id": "engineering_design",
        "name": "工程设计",
        "children": [
            "需求分析",
            "方案设计",
            "原型制作",
            "测试与改进",
        ],
    },
    {
        "id": "artistic_creation",
        "name": "艺术创意",
        "children": [
            "造型与色彩",
            "审美表达",
            "创意设计",
            "人文呈现",
        ],
    },
    {
        "id": "math_modeling",
        "name": "数学建模",
        "children": [
            "测量与数据",
            "模型建构",
            "计算与统计",
            "图表呈现",
        ],
    },
    {
        "id": "cross_project",
        "name": "跨学科项目实践",
        "children": [
            "项目主题与情境",
            "跨学科协作",
            "成果制作与展示",
            "反思与迭代",
        ],
    },
]


class KnowledgeBlocks:
    def get(self):
        return BLOCKS
