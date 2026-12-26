# -*- coding: utf-8 -*-
"""
chart3d_engine —— PBP-BKT 三维图表渲染与导出外挂模组（v0.1.0）

纯 Python 后端仅负责：
  1. 按 v2.4.0 Addon 协议注册命名空间接口（版本、图表类型、权限、矩阵归一化）；
  2. 把 BKT 内核 /api/run 的 result（scores / traces）归一化为前端 3D 渲染所需的
     学生 × 知识点概率矩阵；
  3. 不做任何 3D 渲染（渲染完全在前端 ui/ 内完成，纯 Canvas2D / SVG，无第三方依赖）。

本包不 import 任何 BKT 内核文件，不触碰全局状态，仅通过注册表桥接通信。
"""

__all__ = ["addon_entry"]
__version__ = "0.1.0"
