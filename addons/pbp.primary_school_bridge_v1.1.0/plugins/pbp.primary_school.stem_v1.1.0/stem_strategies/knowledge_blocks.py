# -*- coding: utf-8 -*-
"""小学 STEM 跨学科项目知识组块划分（科学·技术·工程·数学融合，不含艺术）。

STEM 以项目式学习为主，组块按跨学科任务域组织，而非单一学科章节。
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
        "id": "system_project",
        "name": "系统集成与项目实践",
        "children": [
            "系统分析",
            "方案集成",
            "测试优化",
            "项目协作与展示",
        ],
    },
]


class KnowledgeBlocks:
    def get(self):
        return BLOCKS
