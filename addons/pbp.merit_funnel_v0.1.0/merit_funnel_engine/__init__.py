# -*- coding: utf-8 -*-
"""
merit_funnel_engine —— PBP 官方外挂模组「卓越漏斗 Merit-Funnel」
=================================================================
用途：把一道大题按「维度(dimension)」拆细，每个维度只挂一个知识组块，
最多每题 256 个维度；提供「教师视图（稀疏矩阵）」与「BKT 视图（每组块
连续观测序列）」两份投影，并把维度真正落成主控的组块/项（一键导入 BKT）。

铁律：
  - 本模组不包含、不修改任何 BKT 推理代码（bkt_core 自 v1 冻结）。
  - 本模组只产出“结构快照”（modules/items），最终写入由主程序宿主桥
    window.PBPAddon.importToBkt() 在受控边界内调用 applySnapshot 完成。
"""

__version__ = "0.1.0"
