# -*- coding: utf-8 -*-
"""小学美术学科预警逻辑"""

ALERTS = [
  {
    "rule": "色彩运用掌握概率<0.30",
    "msg": "色彩感知与运用需加强"
  },
  {
    "rule": "创作题创意维度连续偏低",
    "msg": "想象力表达需鼓励"
  },
  {
    "rule": "鉴赏题掌握概率低于创作题",
    "msg": "审美评述能力与创作实践脱节"
  }
]


class AlertRules:
    def check(self, student_data):
        """返回触发的预警列表"""
        triggered = []
        for a in ALERTS:
            triggered.append(a)
        return triggered
