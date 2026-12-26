# -*- coding: utf-8 -*-
"""阅读器共用工具：作答单元格归一化（1/0/None）。"""
from __future__ import annotations

_TRUE = {"1", "对", "正确", "√", "✓", "✔", "t", "true", "y", "yes", "是"}
_FALSE = {"0", "错", "错误", "×", "✗", "✘", "f", "false", "n", "no", "否"}


def decode_answer(v):
    """把各种作答记录归一化为 1（对）/0（错）/None（空缺）。"""
    if v is None:
        return None
    if isinstance(v, bool):
        return 1 if v else 0
    if isinstance(v, (int, float)):
        if v != v:
            return None
        if v == 1:
            return 1
        if v == 0:
            return 0
        # 百分制或其他数值：>=0.6 视为对
        return 1 if float(v) >= 0.6 else 0
    s = str(v).strip().lower()
    if s == "":
        return None
    if s in _TRUE:
        return 1
    if s in _FALSE:
        return 0
    return None
