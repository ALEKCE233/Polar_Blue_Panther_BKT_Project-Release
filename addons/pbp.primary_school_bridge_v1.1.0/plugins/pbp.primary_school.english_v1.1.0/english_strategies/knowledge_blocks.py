# -*- coding: utf-8 -*-
"""小学英语知识组块划分（对标2022新课标）"""

BLOCKS = [
  {
    "id": "lang_knowledge",
    "name": "语言知识",
    "children": [
      "语音",
      "词汇",
      "语法",
      "语篇"
    ]
  },
  {
    "id": "lang_skills",
    "name": "语言技能",
    "children": [
      "听",
      "说",
      "读",
      "看",
      "写"
    ]
  },
  {
    "id": "culture",
    "name": "文化意识",
    "children": [
      "中外文化比较",
      "跨文化认知"
    ]
  },
  {
    "id": "learning_strategy",
    "name": "学习策略",
    "children": [
      "认知策略",
      "调控策略",
      "交际策略",
      "资源策略"
    ]
  },
  {
    "id": "thinking",
    "name": "思维品质",
    "children": [
      "逻辑性",
      "批判性",
      "创新性"
    ]
  }
]


class KnowledgeBlocks:
    def get(self):
        return BLOCKS
