# -*- coding: utf-8 -*-
"""
param_injector.py —— 参数层：个体参数扰动

【功能】
    为每个学生生成独立的参数覆盖字典，主要扰动 Pt（学习率）。
    由于 bkt_core 不支持 per-student 参数，本模组采用两阶段策略：
      阶段1：统一调用 bkt.stats 得到 fitted params
      阶段2：对每个学生的 fitted Pt 进行扰动，用扰动后的参数重新 predict

【强度公式】
    delta = α × max_param_delta × N(0, 1)，截断在 [-max_param_delta, +max_param_delta]
    student_Pt = fitted_Pt + delta

【约束】
    - 使用独立的 RNG 实例（param_rng）
    - 只扰动 Pt（学习率），PL0/Pg/Ps 保持不变（MVP 简化）
    - 扰动后的参数截断在 [0.01, 0.99]，保证数值稳定
"""

import random
from typing import Dict, Any, List, Optional

from .config import GreyBoxConfig


class ParamInjector:
    """
    个体参数扰动生成器。

    为每个学生生成独立的参数覆盖字典，不直接调用 BKT，
    实际的 per-student predict 调用由 GreyBoxRunner 编排。
    """

    def __init__(self, rng: random.Random, alpha: float, config: GreyBoxConfig):
        """
        Args:
            rng: 参数层专用 RNG 实例（RNGManager.param_rng）
            alpha: 噪声强度 [0.0, 1.0]
            config: 灰箱配置
        """
        self.rng = rng
        self.alpha = max(0.0, min(1.0, alpha))
        self.config = config
        self.max_delta = self.alpha * self.config.max_param_delta

    def generate(self, payload: Dict[str, Any],
                 fitted_params: Optional[Dict[str, Dict[str, float]]] = None
                 ) -> Dict[str, Dict[str, float]]:
        """
        为每个学生生成独立的参数覆盖字典。

        Args:
            payload: 原始 payload（用于获取学生数量和模块列表）
            fitted_params: 第一次 bkt.stats 调用得到的拟合参数
                           结构: {模块名: {"PL0":..., "Pt":..., "Pg":..., "Ps":...}}
                           为 None 时使用 payload 中的初始参数

        Returns:
            param_overrides: {student_id: {模块名: {"PL0":..., "Pt":..., "Pg":..., "Ps":...}}}
                             student_id 格式: "S01", "S02", ...
        """
        if self.alpha == 0.0 or self.max_delta == 0.0:
            return {}  # 零扰动，返回空字典表示不覆盖

        n_students = int(payload.get("nStudents", 80))
        modules = payload.get("modules", [])

        overrides: Dict[str, Dict[str, Dict[str, float]]] = {}

        for si in range(n_students):
            student_id = "S%02d" % (si + 1)
            student_params: Dict[str, Dict[str, float]] = {}

            for module in modules:
                module_name = module.get("name", "未命名模块")

                # 获取基础参数：优先用拟合后的，否则用初始参数
                if fitted_params and module_name in fitted_params:
                    base = fitted_params[module_name]
                else:
                    base = module.get("params", {})

                base_pt = float(base.get("Pt", 0.15))

                # 生成 Pt 扰动（高斯分布，截断）
                delta = self.rng.gauss(0, 1) * self.max_delta
                delta = max(-self.config.max_param_delta,
                           min(self.config.max_param_delta, delta))

                perturbed_pt = base_pt + delta
                # 截断到合理范围
                perturbed_pt = max(0.01, min(0.99, perturbed_pt))

                student_params[module_name] = {
                    "PL0": float(base.get("PL0", 0.30)),
                    "Pt": round(perturbed_pt, 6),
                    "Pg": float(base.get("Pg", 0.20)),
                    "Ps": float(base.get("Ps", 0.10)),
                }

            overrides[student_id] = student_params

        return overrides

    def generate_for_student(self, student_id: str,
                            module_params: Dict[str, float]) -> Dict[str, float]:
        """
        为单个学生生成单个模块的参数覆盖。

        Args:
            student_id: 学生 ID（仅用于日志）
            module_params: 模块基础参数 {"PL0":..., "Pt":..., "Pg":..., "Ps":...}

        Returns:
            扰动后的参数字典
        """
        if self.alpha == 0.0 or self.max_delta == 0.0:
            return dict(module_params)

        base_pt = float(module_params.get("Pt", 0.15))
        delta = self.rng.gauss(0, 1) * self.max_delta
        delta = max(-self.config.max_param_delta,
                   min(self.config.max_param_delta, delta))
        perturbed_pt = max(0.01, min(0.99, base_pt + delta))

        result = dict(module_params)
        result["Pt"] = round(perturbed_pt, 6)
        return result
