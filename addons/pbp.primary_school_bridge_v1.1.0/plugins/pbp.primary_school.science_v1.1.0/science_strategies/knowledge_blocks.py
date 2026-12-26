# -*- coding: utf-8 -*-
"""小学科学知识组块划分（对标2022新课标）"""

BLOCKS = [
  {
    "id": "physics",
    "name": "物质科学",
    "children": [
      "物质的结构与性质",
      "物质的变化"
    ]
  },
  {
    "id": "biology",
    "name": "生命科学",
    "children": [
      "生命系统构成",
      "生物体稳态"
    ]
  },
  {
    "id": "earth_space",
    "name": "地球与宇宙科学",
    "children": [
      "地球系统",
      "宇宙中的地球"
    ]
  },
  {
    "id": "tech_engineering",
    "name": "技术与工程",
    "children": [
      "技术与工程性质",
      "设计与制造"
    ]
  },
  {
    "id": "inquiry",
    "name": "科学探究",
    "children": [
      "提出问题",
      "作出假设",
      "制订计划",
      "搜集证据",
      "处理信息",
      "得出结论"
    ]
  },
  {
    "id": "attitude",
    "name": "科学态度",
    "children": [
      "探究兴趣",
      "实事求是",
      "追求创新",
      "合作分享"
    ]
  }
]


class KnowledgeBlocks:
    def get(self):
        return BLOCKS
