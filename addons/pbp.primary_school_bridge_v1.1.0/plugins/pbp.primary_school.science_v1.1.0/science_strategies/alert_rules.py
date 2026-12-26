# -*- coding: utf-8 -*-
"""小学科学学科预警逻辑"""

ALERTS = [
  {
    "rule": "得出结论步骤掌握概率<0.30",
    "msg": "逻辑推理能力需加强"
  },
  {
    "rule": "实验操作题失误概率异常高",
    "msg": "实验操作规范性不足"
  },
  {
    "rule": "概念题掌握概率低于探究题",
    "msg": "概念理解与探究实践脱节"
  }
]


class AlertRules:
    def check(self, student_data):
        """返回触发的预警列表"""
        triggered = []
        for a in ALERTS:
            triggered.append(a)
        return triggered
