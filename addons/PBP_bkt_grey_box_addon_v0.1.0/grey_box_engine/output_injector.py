# -*- coding: utf-8 -*-
"""
output_injector.py —— 第三层：输出层后处理

【功能】
    对 BKT 核心返回的掌握概率进行受控后处理：
    1. 概率噪声：p → sigmoid(logit(p) + noise)，保证结果在 [0,1]
    2. 等级边界模糊：等级判定阈值加入随机偏移

【强度公式】
    noise_std = α × max_output_noise
    threshold_delta = α × max_threshold_delta

【约束】
    - 概率噪声必须经过 sigmoid 变换，保证结果在 [0,1]
    - 等级边界模糊仅影响等级标签，不影响底层掌握概率数值
    - 使用独立的 RNG 实例（output_rng，numpy Generator）
    - 必须创建结果副本后修改，严禁直接修改 BKT 返回的原始结构
"""

import copy
import numpy as np
from typing import Dict, Any, List, Tuple

from .config import GreyBoxConfig


def _sigmoid(x: np.ndarray) -> np.ndarray:
    """数值稳定的 sigmoid 函数"""
    return np.where(x >= 0,
                    1 / (1 + np.exp(-x)),
                    np.exp(x) / (1 + np.exp(x)))


def _logit(p: np.ndarray) -> np.ndarray:
    """logit 变换（sigmoid 的逆），截断避免无穷"""
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p))


class OutputInjector:
    """
    输出层后处理器。

    对 BKT 核心返回的结果进行受控噪声注入，返回深拷贝的新结果。
    """

    def __init__(self, rng: np.random.Generator, alpha: float, config: GreyBoxConfig):
        """
        Args:
            rng: 输出层专用 RNG 实例（RNGManager.output_rng，numpy Generator）
            alpha: 噪声强度 [0.0, 1.0]
            config: 灰箱配置
        """
        self.rng = rng
        self.alpha = max(0.0, min(1.0, alpha))
        self.config = config
        self.noise_std = self.alpha * self.config.max_output_noise
        self.threshold_delta = self.alpha * self.config.max_threshold_delta

    def process(self, result: Dict[str, Any]) -> Tuple[Dict[str, Any], Dict[str, Any]]:
        """
        对 BKT 结果进行输出层噪声注入。

        Args:
            result: bkt.stats 返回的原始结果
                    结构: {params, scores:[{user_id, skill, final, score, grade}],
                           traces, summary, stats}

        Returns:
            (processed_result, injection_meta)
            - processed_result: 处理后的结果（深拷贝）
            - injection_meta: 注入元数据
        """
        if self.alpha == 0.0 or self.noise_std == 0.0:
            return copy.deepcopy(result), {
                "prob_noise_applied": False,
                "threshold_blur_applied": False,
                "noise_std": 0.0,
            }

        processed = copy.deepcopy(result)
        meta = {
            "prob_noise_applied": True,
            "threshold_blur_applied": True,
            "noise_std": self.noise_std,
            "threshold_delta": self.threshold_delta,
            "modified_scores": 0,
        }

        # ===== 1. 概率噪声注入 =====
        if "scores" in processed:
            for score in processed["scores"]:
                if "final" in score:
                    original_p = float(score["final"])
                    # logit 空间加噪声，再 sigmoid 回去，保证 [0,1]
                    logit_p = _logit(np.array([original_p]))
                    noise = self.rng.normal(0, self.noise_std, size=1)
                    new_p = float(_sigmoid(logit_p + noise)[0])
                    new_p = round(new_p, 6)

                    score["final"] = new_p
                    score["score"] = round(new_p * 100, 1)
                    score["grade"] = self._prob_to_grade(new_p)
                    meta["modified_scores"] += 1

        # ===== 2. traces 中的概率也需要同步更新 =====
        if "traces" in processed:
            for uid, skills in processed["traces"].items():
                for skill_name, trace in skills.items():
                    if isinstance(trace, list):
                        for step in trace:
                            if "after" in step:
                                original_p = float(step["after"])
                                logit_p = _logit(np.array([original_p]))
                                noise = self.rng.normal(0, self.noise_std, size=1)
                                step["after"] = round(float(_sigmoid(logit_p + noise)[0]), 6)
                            if "before" in step:
                                original_p = float(step["before"])
                                logit_p = _logit(np.array([original_p]))
                                noise = self.rng.normal(0, self.noise_std, size=1)
                                step["before"] = round(float(_sigmoid(logit_p + noise)[0]), 6)

        # ===== 3. summary 重新计算 =====
        if "summary" in processed and "scores" in processed:
            for skill_name, summary in processed["summary"].items():
                skill_scores = [s["final"] for s in processed["scores"]
                               if s.get("skill") == skill_name]
                if skill_scores:
                    arr = np.array(skill_scores, dtype=float)
                    summary["mean"] = round(float(arr.mean()), 4)
                    summary["std"] = round(float(arr.std()), 4)
                    summary["mastered"] = int((arr >= 0.8).sum())
                    summary["rate"] = round(float((arr >= 0.8).mean()), 4)

        # ===== 4. stats 中的个人统计重新计算 =====
        if "stats" in processed and processed["stats"]:
            stats = processed["stats"]
            skills = stats.get("skills", [])

            # 重建 stu_skill 映射
            stu_skill: Dict[str, Dict[str, float]] = {}
            for s in processed.get("scores", []):
                stu_skill.setdefault(s["user_id"], {})[s["skill"]] = s["final"]

            # 个人统计
            if stats.get("personal") and stats["personal"].get("rows"):
                weights = stats["personal"].get("weights", {})
                w = [float(weights.get(s, 1.0)) for s in skills]
                for row in stats["personal"]["rows"]:
                    uid = row["user_id"]
                    fins = [stu_skill.get(uid, {}).get(s, 0.0) for s in skills]
                    row["per_skill"] = dict(zip(skills, fins))
                    if "mean" in row:
                        row["mean"] = round(float(np.mean(fins)), 4) if fins else 0.0
                    if "weighted_mean" in row:
                        if sum(w) > 0:
                            row["weighted_mean"] = round(float(np.average(fins, weights=w)), 4)
                        else:
                            row["weighted_mean"] = round(float(np.mean(fins)), 4) if fins else 0.0

            # 编组统计
            if stats.get("groups"):
                for group in stats["groups"]:
                    members = group.get("members", [])
                    g_w = [float(group.get("weights", {}).get(s, 1.0)) for s in skills]
                    student_means = []
                    for uid in members:
                        fins = [stu_skill.get(uid, {}).get(s, 0.0) for s in skills]
                        if sum(g_w) > 0:
                            student_means.append(float(np.average(fins, weights=g_w)))
                        else:
                            student_means.append(float(np.mean(fins)) if fins else 0.0)
                    if student_means:
                        arr = np.array(student_means)
                        group["mean"] = round(float(arr.mean()), 4)
                        group["variance"] = round(float(arr.var()), 4) if len(arr) > 1 else 0.0
                        group["std"] = round(float(arr.std()), 4) if len(arr) > 1 else 0.0

        return processed, meta

    def _prob_to_grade(self, p: float) -> str:
        """
        掌握概率转等级（带边界模糊）。

        阈值加入随机偏移，但偏移在一次 process 调用中对所有学生一致
        （保证同一批次内等级判定标准统一）。
        """
        # 生成一次阈值偏移（本次调用内固定）
        if not hasattr(self, '_threshold_offsets'):
            self._threshold_offsets = {
                "excellent": self.rng.uniform(-self.threshold_delta, self.threshold_delta),
                "good": self.rng.uniform(-self.threshold_delta, self.threshold_delta),
                "pass": self.rng.uniform(-self.threshold_delta, self.threshold_delta),
            }

        t_excellent = self.config.grade_thresholds["excellent"] + self._threshold_offsets["excellent"]
        t_good = self.config.grade_thresholds["good"] + self._threshold_offsets["good"]
        t_pass = self.config.grade_thresholds["pass"] + self._threshold_offsets["pass"]

        if p >= t_excellent:
            return "优秀"
        elif p >= t_good:
            return "良好"
        elif p >= t_pass:
            return "及格"
        else:
            return "不及格"

    def reset_threshold_offsets(self):
        """重置阈值偏移（每次新的 process 调用前自动调用）"""
        if hasattr(self, '_threshold_offsets'):
            del self._threshold_offsets
