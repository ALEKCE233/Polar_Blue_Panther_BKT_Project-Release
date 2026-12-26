# -*- coding: utf-8 -*-
"""
config.py —— 灰箱模组噪声参数默认值配置

【说明】
    所有噪声上限参数在此统一管理，UI 不暴露（避免用户误调导致无意义结果）。
    如需调整，直接修改本文件后重启程序即可。

【参数来源】
    PBP_bkt_grey_box_addon_v0.0.1_DEV_PROMPT.md 第 2.2 节
"""

from dataclasses import dataclass, field
from typing import Dict, Any


@dataclass
class GreyBoxConfig:
    """灰箱模组配置（所有噪声上限参数）"""

    # ===== 数据层注入上限 =====
    max_flip_ratio: float = 0.10      # 最大作答翻转比例（10%）
    max_miss_ratio: float = 0.05      # 最大缺失制造比例（5%）

    # ===== 参数层注入上限 =====
    max_param_delta: float = 0.05     # 最大个体参数扰动幅度（±5%）

    # ===== 输出层注入上限 =====
    max_output_noise: float = 0.08    # 最大概率噪声标准差（0.08）
    max_threshold_delta: float = 0.03  # 最大等级阈值偏移（±3%）

    # ===== 默认值 =====
    default_alpha: float = 0.20       # 默认滑条位置（20%）
    default_mc_samples: int = 20      # 默认蒙特卡洛采样次数

    # ===== 等级判定阈值（与 bkt_core 保持一致）=====
    grade_thresholds: Dict[str, float] = field(default_factory=lambda: {
        "excellent": 0.80,   # 优秀
        "good": 0.60,        # 良好
        "pass": 0.40,        # 及格
    })

    # ===== 预警阈值（与 bkt_core 保持一致）=====
    warn_thresholds: Dict[str, float] = field(default_factory=lambda: {
        "yellow": 0.75,
        "orange": 0.65,
        "red": 0.55,
    })

    def to_dict(self) -> Dict[str, Any]:
        """转为字典（用于日志和导出）"""
        return {
            "max_flip_ratio": self.max_flip_ratio,
            "max_miss_ratio": self.max_miss_ratio,
            "max_param_delta": self.max_param_delta,
            "max_output_noise": self.max_output_noise,
            "max_threshold_delta": self.max_threshold_delta,
            "default_alpha": self.default_alpha,
            "default_mc_samples": self.default_mc_samples,
        }

    def validate(self) -> bool:
        """校验参数合法性"""
        checks = [
            0.0 <= self.max_flip_ratio <= 1.0,
            0.0 <= self.max_miss_ratio <= 1.0,
            0.0 <= self.max_param_delta <= 1.0,
            0.0 <= self.max_output_noise <= 1.0,
            0.0 <= self.max_threshold_delta <= 1.0,
            0.0 <= self.default_alpha <= 1.0,
            1 <= self.default_mc_samples <= 1000,
        ]
        return all(checks)


def load_config() -> GreyBoxConfig:
    """
    加载配置。

    【扩展点】
        未来可支持从外部 JSON 文件加载配置，当前使用默认值。
    """
    cfg = GreyBoxConfig()
    if not cfg.validate():
        raise ValueError("GreyBoxConfig 参数校验失败，请检查 config.py")
    return cfg
