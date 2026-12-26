# -*- coding: utf-8 -*-
"""
grey_box_engine —— PBP BKT 灰箱增强模组核心引擎

【架构定位】
    本模组属于 PBP-BKT 的外围增强插件层，严禁修改 bkt_core.py。
    所有灰箱化逻辑通过数据层、参数层、输出层三层受控噪声注入实现。

【模块组成】
    config.py          噪声参数默认值配置
    rng_manager.py     随机数生成器管理（多 RNG 实例，Seed 派生）
    data_injector.py   第一层：数据层噪声注入（作答翻转 + 缺失制造）
    param_injector.py  参数层：个体参数扰动（per-student Pt 扰动）
    output_injector.py 第三层：输出层后处理（概率噪声 + 等级边界模糊）
    grey_box_runner.py 灰箱运行器（编排三层注入 + 调用核心）
    monte_carlo.py     蒙特卡洛采样（可选功能）

【红线】
    1. 严禁 import bkt_core，必须通过 registry.call 调用
    2. 严禁使用全局 random / numpy.random 状态
    3. 严禁修改 bkt_core.py 的任何代码
"""

__version__ = "0.0.1"
__author__ = "Polar Blue Panther"
__license__ = "MIT"

from .grey_box_runner import GreyBoxRunner
from .config import GreyBoxConfig, load_config
from .rng_manager import RNGManager

__all__ = ["GreyBoxRunner", "GreyBoxConfig", "load_config", "RNGManager"]
