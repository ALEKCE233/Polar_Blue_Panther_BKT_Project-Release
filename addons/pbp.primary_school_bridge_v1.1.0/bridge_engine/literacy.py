# -*- coding: utf-8 -*-
"""2.2.3 素养维度映射模板（2022 新课标小学核心素养框架）"""


class LiteracyMapper:
    """基于掌握概率和用时方差映射素养维度"""

    def map(self, probability, time_variance=0.0):
        p = max(0.0, min(1.0, float(probability)))
        # 知识与技能：直接对应掌握概率
        ks = round(p, 3)
        # 过程与方法：用时稳定性（方差倒数，归一化到 0~1）
        if time_variance > 0:
            stability = round(1.0 / (1.0 + time_variance), 3)
        else:
            stability = 0.5
        return {
            "knowledge_skill": ks,
            "process_method": stability,
            "attitude_value": None,  # 由学科 Plugin 补充
        }
