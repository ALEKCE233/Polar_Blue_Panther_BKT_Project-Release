# -*- coding: utf-8 -*-
"""
monte_carlo.py —— 蒙特卡洛采样（可选功能）

【功能】
    运行 N 次灰箱 BKT，每次使用 Seed + i 作为子种子，
    收集每次的掌握概率，计算均值、标准差、95% 置信区间。

【用途】
    - 区间估计：输出"均值 ± 标准差（95% CI: 下限~上限）"
    - 预警稳定性判断：置信区间是否跨越预警阈值
    - 参数敏感性分析

【注意】
    本模块为可选功能，MVP 版本可延后。
    采样过程较慢（N 次 BKT 计算），需要显示进度条。
"""

import numpy as np
from typing import Dict, Any, List, Optional, Callable

from .config import GreyBoxConfig
from .rng_manager import RNGManager
from .grey_box_runner import GreyBoxRunner


class MonteCarloSampler:
    """
    蒙特卡洛采样器。

    运行 N 次灰箱 BKT，统计掌握概率的分布。
    """

    def __init__(self, base_seed: int, alpha: float, n_samples: int = 20,
                 config: Optional[GreyBoxConfig] = None):
        """
        Args:
            base_seed: 基础种子
            alpha: 噪声强度 [0.0, 1.0]
            n_samples: 采样次数（10~100，默认20）
            config: 灰箱配置
        """
        self.base_seed = base_seed
        self.alpha = max(0.0, min(1.0, alpha))
        self.n_samples = max(10, min(100, n_samples))
        self.config = config or GreyBoxConfig()
        self.rng = RNGManager(base_seed)

    def run(self, payload: Dict[str, Any], registry,
            progress_callback: Optional[Callable[[int, int], None]] = None
            ) -> Dict[str, Any]:
        """
        执行蒙特卡洛采样。

        Args:
            payload: BKT 计算 payload
            registry: 注册表对象
            progress_callback: 进度回调 (current, total) -> None

        Returns:
            {
                "mean": {student_id: {skill: 均值}},
                "std": {student_id: {skill: 标准差}},
                "ci95": {student_id: {skill: (下限, 上限)}},
                "n_samples": N,
                "base_seed": seed,
                "alpha": alpha,
                "raw_samples": [...],  # 可选，原始采样结果
            }
        """
        all_results = []

        for i in range(self.n_samples):
            # 每次使用不同的子种子
            sub_seed = self.rng.get_sub_seed(i)
            runner = GreyBoxRunner(sub_seed, self.alpha, "grey_box", self.config)
            result = runner.run(payload, registry)
            all_results.append(result)

            if progress_callback:
                progress_callback(i + 1, self.n_samples)

        # 统计分析
        return self._analyze(all_results)

    def _analyze(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        对 N 次采样结果进行统计分析。

        Args:
            results: N 次 bkt.stats 结果列表

        Returns:
            统计结果
        """
        # 收集每个学生每个模块的掌握概率
        prob_matrix: Dict[str, Dict[str, List[float]]] = {}

        for result in results:
            for score in result.get("scores", []):
                uid = score["user_id"]
                skill = score["skill"]
                p = float(score["final"])
                prob_matrix.setdefault(uid, {}).setdefault(skill, []).append(p)

        # 计算均值、标准差、95% CI
        mean_out = {}
        std_out = {}
        ci95_out = {}

        for uid, skills in prob_matrix.items():
            mean_out[uid] = {}
            std_out[uid] = {}
            ci95_out[uid] = {}

            for skill, probs in skills.items():
                arr = np.array(probs, dtype=float)
                mean_out[uid][skill] = round(float(arr.mean()), 6)
                std_out[uid][skill] = round(float(arr.std()), 6)

                # 95% 置信区间（百分位法）
                lower = float(np.percentile(arr, 2.5))
                upper = float(np.percentile(arr, 97.5))
                ci95_out[uid][skill] = (round(lower, 6), round(upper, 6))

        return {
            "method": "monte_carlo",
            "n_samples": self.n_samples,
            "base_seed": self.base_seed,
            "alpha": self.alpha,
            "noise_level": f"{int(self.alpha * 100)}%",
            "mean": mean_out,
            "std": std_out,
            "ci95": ci95_out,
            "warning_stability": self._check_warning_stability(mean_out, ci95_out),
        }

    def _check_warning_stability(self, mean: Dict[str, Dict[str, float]],
                                 ci95: Dict[str, Dict[str, tuple]]) -> Dict[str, Any]:
        """
        检查预警稳定性：置信区间是否跨越预警阈值（0.6）。

        Returns:
            {
                "stable": [...],      # 稳定的学生列表
                "unstable": [...],    # 不稳定的学生列表（CI 跨越阈值）
                "threshold": 0.6,
            }
        """
        threshold = 0.6  # 预警阈值
        stable = []
        unstable = []

        for uid, skills in mean.items():
            for skill, m in skills.items():
                ci = ci95.get(uid, {}).get(skill, (m, m))
                lower, upper = ci
                # 如果 CI 跨越阈值，则不稳定
                if lower < threshold <= upper:
                    unstable.append({"user_id": uid, "skill": skill,
                                    "mean": m, "ci95": ci})
                else:
                    stable.append({"user_id": uid, "skill": skill,
                                  "mean": m, "ci95": ci})

        return {
            "threshold": threshold,
            "stable_count": len(stable),
            "unstable_count": len(unstable),
            "unstable": unstable[:50],  # 最多返回50条
        }
