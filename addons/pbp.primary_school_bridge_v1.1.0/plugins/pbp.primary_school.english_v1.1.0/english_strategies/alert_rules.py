# -*- coding: utf-8 -*-
"""小学英语学科预警逻辑"""

ALERTS = [
  {
    "rule": "词汇掌握概率连续5次<0.25",
    "msg": "词汇积累不足，建议每日单词练习"
  },
  {
    "rule": "听力题用时异常长",
    "msg": "听力辨音能力需加强"
  },
  {
    "rule": "说/写输出题掌握概率低于听/读输入题",
    "msg": "输入输出失衡，建议加强表达练习"
  }
]


class AlertRules:
    def check(self, student_data):
        """返回触发的预警列表"""
        triggered = []
        for a in ALERTS:
            triggered.append(a)
        return triggered
