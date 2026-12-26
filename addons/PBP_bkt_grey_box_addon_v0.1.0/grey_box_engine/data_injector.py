# -*- coding: utf-8 -*-
"""
data_injector.py —— 第一层：数据层噪声注入

【功能】
    在将 payload 传入 BKT 核心之前，对作答序列进行受控扰动：
    1. 作答翻转：随机选择一定比例的 0/1 作答进行翻转（0↔1）
    2. 缺失制造：随机将一定比例的作答标记为缺失（跳过该题）

【强度公式】
    flip_ratio = α × max_flip_ratio   （α = 滑条值/100）
    miss_ratio = α × max_miss_ratio

【约束】
    - 翻转和缺失只作用于作答序列，不修改学生 ID、模块名等元数据
    - 使用独立的 RNG 实例（data_rng），不污染全局随机状态
    - α = 0 时，零扰动，结果与白箱模式完全一致
"""

import copy
import random
from typing import Dict, Any, List, Tuple

from .config import GreyBoxConfig


class DataInjector:
    """
    数据层噪声注入器。

    对 payload 中的作答序列进行受控扰动，返回深拷贝的新 payload。
    """

    def __init__(self, rng: random.Random, alpha: float, config: GreyBoxConfig):
        """
        Args:
            rng: 数据层专用 RNG 实例（RNGManager.data_rng）
            alpha: 噪声强度 [0.0, 1.0]
            config: 灰箱配置
        """
        self.rng = rng
        self.alpha = max(0.0, min(1.0, alpha))
        self.config = config

        # 计算实际噪声比例
        self.flip_ratio = self.alpha * self.config.max_flip_ratio
        self.miss_ratio = self.alpha * self.config.max_miss_ratio

    def inject(self, payload: Dict[str, Any]) -> Tuple[Dict[str, Any], Dict[str, Any]]:
        """
        对 payload 进行数据层噪声注入。

        Args:
            payload: 原始 BKT 计算 payload
                     结构: {nStudents, modules:[{name, items, params, data:[[0/1,...]]}], ...}

        Returns:
            (perturbed_payload, injection_meta)
            - perturbed_payload: 扰动后的 payload（深拷贝，不修改原对象）
            - injection_meta: 注入元数据 {flips, misses, total_cells}
        """
        if self.alpha == 0.0:
            # α=0 时零扰动，直接返回深拷贝
            return copy.deepcopy(payload), {
                "flips": 0, "misses": 0, "total_cells": 0,
                "flip_ratio": 0.0, "miss_ratio": 0.0
            }

        perturbed = copy.deepcopy(payload)
        total_flips = 0
        total_misses = 0
        total_cells = 0

        for module in perturbed.get("modules", []):
            data = module.get("data", [])
            if not data:
                continue

            n_students = len(data)
            n_items = len(data[0]) if data else 0
            total_cells += n_students * n_items

            for si in range(n_students):
                for ti in range(n_items):
                    original = data[si][ti]

                    # 跳过已经是缺失状态的格子（None 或 -1）
                    if original is None or original == -1:
                        continue

                    r = self.rng.random()

                    # 1. 缺失制造（优先判断，缺失后不再翻转）
                    if r < self.miss_ratio:
                        data[si][ti] = -1  # -1 表示缺失
                        total_misses += 1
                        continue

                    # 2. 作答翻转
                    if r < self.miss_ratio + self.flip_ratio:
                        data[si][ti] = 1 if original == 0 else 0
                        total_flips += 1

        meta = {
            "flips": total_flips,
            "misses": total_misses,
            "total_cells": total_cells,
            "flip_ratio": self.flip_ratio,
            "miss_ratio": self.miss_ratio,
            "actual_flip_rate": (total_flips / total_cells) if total_cells > 0 else 0.0,
            "actual_miss_rate": (total_misses / total_cells) if total_cells > 0 else 0.0,
        }

        return perturbed, meta

    def inject_single_sequence(self, seq: List[int]) -> Tuple[List[int], Dict[str, int]]:
        """
        对单条作答序列进行注入（用于反事实推理等场景）。

        Args:
            seq: 作答序列 [0, 1, 0, 1, ...]

        Returns:
            (perturbed_seq, counts)
        """
        perturbed = list(seq)
        flips = 0
        misses = 0

        for i, val in enumerate(perturbed):
            if val is None or val == -1:
                continue
            r = self.rng.random()
            if r < self.miss_ratio:
                perturbed[i] = -1
                misses += 1
            elif r < self.miss_ratio + self.flip_ratio:
                perturbed[i] = 1 if val == 0 else 0
                flips += 1

        return perturbed, {"flips": flips, "misses": misses}
