# -*- coding: utf-8 -*-
"""
grey_box_runner.py —— 灰箱运行器（编排三层注入 + 调用核心）

【核心逻辑】
    白箱模式（alpha=0 或 mode=white_box）：
        直接调用 registry.call("bkt.stats", payload)，零扰动

    灰箱模式（alpha>0 且 mode=grey_box）：
        阶段1：数据层注入 → 扰动作答序列
        阶段2：调用 bkt.stats → 得到 fitted params 和基础结果
        阶段3：参数层注入 → 为每个学生生成 per-student 参数，重新 predict
        阶段4：输出层注入 → 概率噪声 + 等级边界模糊
        阶段5：附加灰箱元数据

【红线】
    1. 严禁直接 import bkt_core，必须通过 registry.call
    2. 严禁修改 bkt_core.py
    3. 严禁使用全局 random / numpy.random
    4. 所有结果修改必须在深拷贝上进行
"""

import copy
import time
from typing import Dict, Any, Optional, Tuple

from .config import GreyBoxConfig, load_config
from .rng_manager import RNGManager
from .data_injector import DataInjector
from .param_injector import ParamInjector
from .output_injector import OutputInjector


class GreyBoxRunner:
    """
    灰箱运行器。

    编排三层受控噪声注入，通过 registry 调用冻结的 BKT 核心。
    每次运行创建新的 RNGManager 实例，不保留全局状态。
    """

    def __init__(self, seed: int, alpha: float, mode: str = "grey_box",
                 config: Optional[GreyBoxConfig] = None):
        """
        Args:
            seed: 随机数种子（0 ~ 2^31-1）
            alpha: 噪声强度 [0.0, 1.0]
            mode: "white_box" 或 "grey_box"
            config: 灰箱配置；为 None 时使用默认配置
        """
        self.seed = seed
        self.alpha = max(0.0, min(1.0, alpha))
        self.mode = mode if mode in ("white_box", "grey_box") else "grey_box"
        self.config = config or load_config()
        self.rng = RNGManager(seed)

        # 性能统计
        self._timing = {}

    def run(self, payload: Dict[str, Any], registry) -> Dict[str, Any]:
        """
        执行灰箱 BKT 计算。

        Args:
            payload: BKT 计算 payload
                     {nStudents, modules:[{name, items, params, data}], ...}
            registry: 注册表对象（提供 call(name, *args, **kwargs) 方法）

        Returns:
            BKT 计算结果（灰箱模式下附加 grey_box_meta 字段）
        """
        t0 = time.time()

        # ===== 白箱模式：直接调用核心，零扰动 =====
        if self.mode == "white_box" or self.alpha == 0.0:
            result = registry.call("bkt.stats", copy.deepcopy(payload))
            result["grey_box_meta"] = {
                "mode": "white_box",
                "seed": self.seed,
                "alpha": 0.0,
                "noise_level": "0%",
                "note": "白箱模式，结果与直接调用核心完全一致",
            }
            self._timing["total"] = time.time() - t0
            return result

        # ===== 灰箱模式：三层注入 =====

        # --- 第一层：数据层注入 ---
        t1 = time.time()
        data_injector = DataInjector(self.rng.data_rng, self.alpha, self.config)
        perturbed_payload, data_meta = data_injector.inject(payload)
        self._timing["data_inject"] = time.time() - t1

        # --- 第二层：调用冻结核心（得到 fitted params 和基础结果）---
        t2 = time.time()
        base_result = registry.call("bkt.stats", perturbed_payload)
        self._timing["core_call"] = time.time() - t2

        # --- 参数层注入：per-student 参数扰动 + 重新 predict ---
        t3 = time.time()
        param_result = self._apply_param_injection(
            perturbed_payload, base_result, registry
        )
        self._timing["param_inject"] = time.time() - t3

        # --- 第三层：输出层注入 ---
        t4 = time.time()
        output_injector = OutputInjector(self.rng.output_rng, self.alpha, self.config)
        output_injector.reset_threshold_offsets()
        final_result, output_meta = output_injector.process(param_result)
        self._timing["output_inject"] = time.time() - t4

        # --- 附加灰箱元数据 ---
        final_result["grey_box_meta"] = {
            "mode": "grey_box",
            "seed": self.seed,
            "alpha": self.alpha,
            "noise_level": f"{int(self.alpha * 100)}%",
            "data_injection": data_meta,
            "output_injection": {
                "noise_std": output_meta.get("noise_std", 0.0),
                "modified_scores": output_meta.get("modified_scores", 0),
            },
            "timing_ms": {k: round(v * 1000, 2) for k, v in self._timing.items()},
        }

        self._timing["total"] = time.time() - t0
        return final_result

    def _apply_param_injection(self, payload: Dict[str, Any],
                               base_result: Dict[str, Any],
                               registry) -> Dict[str, Any]:
        """
        参数层注入：为每个学生生成 per-student 参数，重新 predict。

        由于 bkt_core 不支持 per-student 参数，采用两阶段策略：
        1. 从 base_result 中提取 fitted params
        2. 为每个学生生成扰动后的参数
        3. 对每个学生的每个模块，用扰动后的参数调用 bkt.predict
        4. 用新的 final 概率更新 scores 和 traces
        5. 重新计算 summary 和 stats

        Args:
            payload: 数据层注入后的 payload
            base_result: 第一次 bkt.stats 调用的结果
            registry: 注册表对象

        Returns:
            更新后的结果（深拷贝）
        """
        result = copy.deepcopy(base_result)

        # 提取 fitted params
        fitted_params = {}
        for skill_name, param_info in result.get("params", {}).items():
            fitted_params[skill_name] = param_info.get("fitted", param_info.get("init", {}))

        # 生成 per-student 参数覆盖
        param_injector = ParamInjector(self.rng.param_rng, self.alpha, self.config)
        param_overrides = param_injector.generate(payload, fitted_params)

        if not param_overrides:
            return result  # 零扰动，直接返回

        # 对每个学生的每个模块重新 predict
        modules = payload.get("modules", [])
        new_scores = []
        new_traces = {}

        for si, module in enumerate(modules):
            module_name = module.get("name", "未命名模块")
            data = module.get("data", [])
            n_students = len(data)

            for stu_idx in range(n_students):
                student_id = "S%02d" % (stu_idx + 1)

                # 获取该学生的扰动参数
                student_params = param_overrides.get(student_id, {}).get(module_name)
                if student_params is None:
                    student_params = fitted_params.get(module_name, module.get("params", {}))

                # 获取该学生的作答序列（跳过缺失值 -1）
                seq = [v for v in data[stu_idx] if v != -1] if stu_idx < len(data) else []

                if not seq:
                    continue

                # 本地 BKT 预测（纯计算，不走 HTTP，避免双进程架构下的性能问题）
                student_trace = self._local_bkt_predict(seq, student_params)

                # 更新 traces
                new_traces.setdefault(student_id, {})[module_name] = student_trace

                # 计算 final 概率
                if student_trace and isinstance(student_trace, list) and len(student_trace) > 0:
                    final_p = float(student_trace[-1].get("after", 0.0))
                else:
                    final_p = 0.0

                final_p = round(final_p, 6)
                new_scores.append({
                    "user_id": student_id,
                    "skill": module_name,
                    "final": final_p,
                    "score": round(final_p * 100, 1),
                    "grade": self._prob_to_grade_simple(final_p),
                })

        # 更新 scores
        result["scores"] = new_scores
        result["traces"] = new_traces

        # 重新计算 summary
        import numpy as np
        for skill_name in result.get("summary", {}):
            skill_scores = [s["final"] for s in new_scores if s.get("skill") == skill_name]
            if skill_scores:
                arr = np.array(skill_scores, dtype=float)
                result["summary"][skill_name] = {
                    "n": len(skill_scores),
                    "mean": round(float(arr.mean()), 4),
                    "std": round(float(arr.std()), 4),
                    "mastered": int((arr >= 0.8).sum()),
                    "rate": round(float((arr >= 0.8).mean()), 4),
                }

        # 重新计算 stats（个人/编组）
        self._recompute_stats(result, payload)

        return result

    def _recompute_stats(self, result: Dict[str, Any], payload: Dict[str, Any]):
        """重新计算个人/编组统计"""
        import numpy as np

        stats = result.get("stats")
        if not stats:
            return

        skills = stats.get("skills", [])
        stu_skill = {}
        for s in result.get("scores", []):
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

    @staticmethod
    def _local_bkt_predict(seq, params):
        """本地 BKT 掌握概率递推（纯计算，不走 HTTP）。
        
        与内核 bkt.predict 逻辑完全一致，但直接在 Addon 内计算，
        避免双进程架构下每个学生一次 HTTP 请求的性能问题。
        """
        try:
            pL0 = float(params.get("PL0", 0.0))
            pT = float(params.get("Pt", 0.0))
            pG = float(params.get("Pg", 0.0))
            pS = float(params.get("Ps", 0.0))
        except (TypeError, ValueError):
            return []
        
        pL_before = pL0
        trace = []
        for i, o in enumerate(seq):
            pred_correct = pL_before * (1 - pS) + (1 - pL_before) * pG
            pL_after = pL_before + (1 - pL_before) * pT
            if o == 1:
                lik = (1 - pS) * pL_after + pG * (1 - pL_after)
                pL_after = ((1 - pS) * pL_after) / lik if lik > 1e-300 else pL_after
            else:
                lik = pS * pL_after + (1 - pG) * (1 - pL_after)
                pL_after = (pS * pL_after) / lik if lik > 1e-300 else pL_after
            trace.append({
                "step": i + 1,
                "correct": int(o),
                "before": round(float(pL_before), 6),
                "after": round(float(pL_after), 6),
                "pred_correct": round(float(pred_correct), 6),
            })
            pL_before = pL_after
        return trace

    @staticmethod
    def _prob_to_grade_simple(p: float) -> str:
        """简单的概率转等级（不使用模糊阈值，参数层用）"""
        if p >= 0.80:
            return "优秀"
        elif p >= 0.60:
            return "良好"
        elif p >= 0.40:
            return "及格"
        else:
            return "不及格"

    def get_timing(self) -> Dict[str, float]:
        """返回各阶段耗时（毫秒）"""
        return {k: round(v * 1000, 2) for k, v in self._timing.items()}
