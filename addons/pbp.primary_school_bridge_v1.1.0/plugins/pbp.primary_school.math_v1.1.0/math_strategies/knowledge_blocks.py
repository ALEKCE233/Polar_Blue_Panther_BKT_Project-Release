# -*- coding: utf-8 -*-
"""小学数学知识组块划分（对标2022新课标）"""

BLOCKS = [
  {
    "id": "number_algebra",
    "name": "数与代数",
    "children": [
      "数的认识",
      "数的运算",
      "常见的量",
      "式与方程",
      "正反比例"
    ]
  },
  {
    "id": "geometry",
    "name": "图形与几何",
    "children": [
      "图形的认识",
      "测量",
      "图形的运动",
      "图形与位置"
    ]
  },
  {
    "id": "statistics",
    "name": "统计与概率",
    "children": [
      "简单数据统计",
      "随机现象可能性"
    ]
  },
  {
    "id": "practice",
    "name": "综合与实践",
    "children": [
      "主题活动",
      "项目学习"
    ]
  }
]


class KnowledgeBlocks:
    def get(self):
        return BLOCKS
