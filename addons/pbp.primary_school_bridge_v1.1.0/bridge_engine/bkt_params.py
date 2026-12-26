# -*- coding: utf-8 -*-
"""2.2.5 小学 BKT 参数适配规则"""

# 小学各年级 BKT 四参数适配（对标小学生认知特点）
# grade: 1~6
_PARAMS = {
    1: {"PL0": 0.10, "Pt": 0.10, "Pg": 0.30, "Ps": 0.20},
    2: {"PL0": 0.08, "Pt": 0.10, "Pg": 0.28, "Ps": 0.18},
    3: {"PL0": 0.08, "Pt": 0.11, "Pg": 0.27, "Ps": 0.17},
    4: {"PL0": 0.07, "Pt": 0.11, "Pg": 0.26, "Ps": 0.16},
    5: {"PL0": 0.06, "Pt": 0.12, "Pg": 0.25, "Ps": 0.15},
    6: {"PL0": 0.05, "Pt": 0.12, "Pg": 0.25, "Ps": 0.15},
}


class BKTParams:
    """按年级返回小学适配的 BKT 四参数"""

    def get_params(self, grade=3):
        g = max(1, min(6, int(grade)))
        return dict(_PARAMS.get(g, _PARAMS[3]))
