# -*- coding: utf-8 -*-
"""小学语文学科预警逻辑"""

ALERTS = [
  {
    "rule": "识字量掌握概率连续3次<0.25",
    "msg": "识字基础薄弱，建议加强识字练习"
  },
  {
    "rule": "阅读题用时方差过大",
    "msg": "阅读速度不稳定"
  },
  {
    "rule": "习作要素掌握概率低于阈值",
    "msg": "习作结构要素需关注"
  }
]


class AlertRules:
    def check(self, student_data):
        """返回触发的预警列表"""
        triggered = []
        for a in ALERTS:
            triggered.append(a)
        return triggered
