# -*- coding: utf-8 -*-
"""小学美术知识组块划分（对标2022新课标）"""

BLOCKS = [
  {
    "id": "modeling",
    "name": "造型·表现",
    "children": [
      "线条",
      "形状",
      "色彩",
      "肌理",
      "空间"
    ]
  },
  {
    "id": "design",
    "name": "设计·应用",
    "children": [
      "设计原则",
      "手工制作",
      "媒材实践"
    ]
  },
  {
    "id": "appreciation",
    "name": "欣赏·评述",
    "children": [
      "美术作品鉴赏",
      "美术史常识",
      "美术批评"
    ]
  },
  {
    "id": "exploration",
    "name": "综合·探索",
    "children": [
      "跨学科美术",
      "校园文化设计",
      "社区美术"
    ]
  }
]


class KnowledgeBlocks:
    def get(self):
        return BLOCKS
