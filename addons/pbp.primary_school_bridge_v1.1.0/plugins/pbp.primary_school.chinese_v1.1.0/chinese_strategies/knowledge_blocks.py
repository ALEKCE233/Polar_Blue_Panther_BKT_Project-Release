# -*- coding: utf-8 -*-
"""小学语文知识组块划分（对标2022新课标）"""

BLOCKS = [
  {
    "id": "literacy_writing",
    "name": "识字与写字",
    "children": [
      "汉语拼音",
      "识字量",
      "写字姿势",
      "硬笔书写"
    ]
  },
  {
    "id": "reading",
    "name": "阅读",
    "children": [
      "朗读",
      "默读",
      "理解课文",
      "古诗文积累",
      "课外阅读"
    ]
  },
  {
    "id": "expression",
    "name": "表达与交流",
    "children": [
      "口语交际",
      "写话/习作",
      "综合性学习"
    ]
  },
  {
    "id": "inquiry",
    "name": "梳理与探究",
    "children": [
      "汉字规律",
      "标点符号",
      "信息提取"
    ]
  }
]


class KnowledgeBlocks:
    def get(self):
        return BLOCKS
