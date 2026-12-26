# -*- coding: utf-8 -*-
"""
rng_manager.py —— 随机数生成器管理（多 RNG 实例，Seed 派生）

【关键规范】
    1. 严禁使用全局 random 或 numpy.random 状态
    2. 每个 RNG 实例从同一个 Base Seed 派生，使用不同偏移量
    3. 三层注入的随机序列互不相关
    4. 相同 Seed → 相同 RNG 序列 → 相同扰动 → 相同输出（可复现性保证）

【RNG 流分配】
    data_rng    (seed + 0)  数据层注入用（作答翻转、缺失制造）
    param_rng   (seed + 1)  参数层注入用（个体参数扰动）
    output_rng  (seed + 2)  输出层注入用（概率噪声、等级边界模糊）
    mc_rng      (seed + 3)  蒙特卡洛子种子用
"""

import random
import numpy as np
from typing import Optional


class RNGManager:
    """
    多 RNG 实例管理器。

    所有随机数操作必须通过本类的实例进行，严禁直接调用 random.* 或 np.random.*。
    """

    def __init__(self, seed: int):
        """
        初始化四个独立 RNG 流。

        Args:
            seed: 基础种子（0 ~ 2^31-1）
        """
        self.seed = self._validate_seed(seed)

        # 四个独立 RNG 流，使用不同偏移量保证互不相关
        self.data_rng = random.Random(self.seed)           # 数据层注入
        self.param_rng = random.Random(self.seed + 1)      # 参数层注入
        self.output_rng = np.random.default_rng(self.seed + 2)  # 输出层注入
        self.mc_rng = random.Random(self.seed + 3)         # 蒙特卡洛子种子

    @staticmethod
    def _validate_seed(seed: int) -> int:
        """校验种子范围"""
        if not isinstance(seed, int):
            try:
                seed = int(seed)
            except (TypeError, ValueError):
                raise ValueError(f"Seed 必须是整数，收到: {type(seed)}")
        if seed < 0:
            seed = -seed  # 负数取绝对值
        if seed > (2**31 - 1):
            seed = seed % (2**31 - 1)  # 超限取模
        return seed

    def get_sub_seed(self, index: int) -> int:
        """
        蒙特卡洛第 i 次采样的子种子。

        Args:
            index: 采样索引（0-based）

        Returns:
            子种子（保证与基础种子不同，但可复现）
        """
        return self.seed * 100000 + index + 7

    def reset(self, seed: Optional[int] = None):
        """
        重置所有 RNG 流。

        Args:
            seed: 新种子；为 None 时使用原种子
        """
        if seed is not None:
            self.seed = self._validate_seed(seed)
        self.data_rng = random.Random(self.seed)
        self.param_rng = random.Random(self.seed + 1)
        self.output_rng = np.random.default_rng(self.seed + 2)
        self.mc_rng = random.Random(self.seed + 3)

    def __repr__(self) -> str:
        return f"RNGManager(seed={self.seed}, streams=[data, param, output, mc])"
