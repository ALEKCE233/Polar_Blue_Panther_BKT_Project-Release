# -*- coding: utf-8 -*-
"""小学数学学科预警逻辑"""

ALERTS = [
  {
    "rule": "计算类题目P(guess)异常升高",
    "msg": "计算熟练度不足"
  },
  {
    "rule": "应用题列式正确率<0.30",
    "msg": "审题与建模能力需加强"
  },
  {
    "rule": "图形题掌握概率年级递增异常",
    "msg": "空间观念发展滞后"
  }
]


class AlertRules:
    def check(self, student_data):
        """返回触发的预警列表"""
        triggered = []
        for a in ALERTS:
            triggered.append(a)
        return triggered
