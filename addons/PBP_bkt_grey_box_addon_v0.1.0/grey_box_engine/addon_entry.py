# -*- coding: utf-8 -*-
"""
addon_entry.py —— v2.4.0 灰箱 Addon 入口类
=============================================
符合 v2.4.0 Addon 协议：__init__(self, registry, host_app)
内部封装 GreyBoxRunner，注册灰箱控制接口到注册表。

与小学桥接 Addon 联动：
  - 如果 pbp.primary_school_bridge 已加载，灰箱输出层可调用其 assess_level
    进行小学学情等级模糊化；否则使用内置默认等级。
"""
from .grey_box_runner import GreyBoxRunner
from .monte_carlo import MonteCarloSampler


class GreyBoxAddon:
    """v2.4.0 灰箱增强外挂模组入口"""

    def __init__(self, registry, host_app):
        self.registry = registry
        self.host_app = host_app
        self.namespace = "pbp.addons.grey_box"
        self._runner = None
        self._default_seed = 42
        self._default_alpha = 0.3
        # v2.4.1 联动：跨模组（Eternal-Sofia / 小学桥接）需要知道灰箱是否真正
        # 在本会话产生过作用。仅“加载了模组”不等于“灰箱已开启”，因此单独追踪
        # 最近一次运行的模式/噪声元数据，以及蒙特卡洛结果。
        self._ran_in_session = False
        self._last_run_mode = ""
        self._last_run_meta = None
        self._last_mc = None

    def on_load(self):
        """Addon 加载时注册灰箱控制接口"""
        # 创建默认 GreyBoxRunner（seed=42, alpha=0.3）
        self._runner = GreyBoxRunner(
            seed=self._default_seed,
            alpha=self._default_alpha,
            mode="grey_box",
        )
        # 注册控制接口
        self.registry.register(self.namespace, "run", self._run)
        self.registry.register(self.namespace, "set_seed", self._set_seed)
        self.registry.register(self.namespace, "randomize_seed", self._randomize_seed)
        self.registry.register(self.namespace, "set_alpha", self._set_alpha)
        self.registry.register(self.namespace, "set_mode", self._set_mode)
        self.registry.register(self.namespace, "get_state", self._get_state)
        # v2.4.1 联动：蒙特卡洛置信度（供小学桥接素养置信度 / Sofia 稳健性说明）
        self.registry.register(self.namespace, "run_monte_carlo", self._run_monte_carlo)
        self.registry.register(self.namespace, "get_monte_carlo_state", self._get_monte_carlo_state)

    def on_unload(self):
        self.registry.unregister_namespace(self.namespace)
        self._runner = None

    # ------------------------------------------------------------------
    # 注册接口实现
    # ------------------------------------------------------------------
    def _run(self, payload):
        """执行灰箱 BKT 计算，返回结果。"""
        # 【修复】每次运行都创建新的 Runner 实例，保证 RNG 从 seed 重新开始
        # 之前复用 self._runner 导致 RNG 状态残留，相同 seed 结果不可复现
        current_mode = self._runner.mode if self._runner else "grey_box"
        self._runner = GreyBoxRunner(
            seed=self._default_seed,
            alpha=self._default_alpha,
            mode=current_mode,
        )
        result = self._runner.run(payload, self.registry)
        # 记录本次运行的模式/噪声元数据（供跨模组读取，Sofia/小学桥接只读不改）
        meta = result.get("grey_box_meta") or {}
        self._ran_in_session = True
        self._last_run_mode = meta.get("mode", self._runner.mode)
        self._last_run_meta = meta
        # 联动小学桥接层：如果桥接已加载，用其 assess_level 重新标注等级
        try:
            bridge_assess = self.registry.call(
                "pbp.addons.primary_school_bridge.assess_level")
            if bridge_assess and "scores" in result:
                for s in result.get("scores", []):
                    p = s.get("final", 0.0)
                    level, label, advice = bridge_assess(p)
                    s["grade"] = level
                    s["grade_label"] = label
                    s["grade_advice"] = advice
        except Exception:
            pass  # 桥接未加载时静默降级
        return result

    def _invalidate_run(self):
        """参数变化后，上一次灰箱运行结果视为过期（不影响“当前配置是否激活”）。"""
        self._ran_in_session = False
        self._last_run_mode = ""
        self._last_run_meta = None
        self._last_mc = None

    def _set_seed(self, seed):
        """设置随机种子"""
        self._default_seed = int(seed)
        if self._runner:
            self._runner = GreyBoxRunner(
                seed=self._default_seed,
                alpha=self._runner.alpha,
                mode=self._runner.mode,
            )
        self._invalidate_run()
        return {"ok": True, "seed": self._default_seed}

    def _randomize_seed(self):
        """生成随机种子（0 ~ 2^31-1），不可复现实验结果。"""
        import random
        new_seed = random.randint(0, 2**31 - 1)
        self._default_seed = new_seed
        if self._runner:
            self._runner = GreyBoxRunner(
                seed=new_seed,
                alpha=self._runner.alpha,
                mode=self._runner.mode,
            )
        self._invalidate_run()
        return {"ok": True, "seed": new_seed, "random": True}

    def _set_alpha(self, alpha):
        """设置噪声强度"""
        self._default_alpha = max(0.0, min(1.0, float(alpha)))
        if self._runner:
            self._runner.alpha = self._default_alpha
        self._invalidate_run()
        return {"ok": True, "alpha": self._default_alpha}

    def _set_mode(self, mode):
        """设置模式: white_box / grey_box"""
        if self._runner:
            self._runner.mode = mode if mode in ("white_box", "grey_box") else "grey_box"
        self._invalidate_run()
        return {"ok": True, "mode": self._runner.mode if self._runner else "grey_box"}

    def _run_monte_carlo(self, payload, n_samples=20):
        """运行蒙特卡洛采样（默认 N=20），返回 μ/σ/95%CI 并缓存最近一次结果。

        供小学桥接素养置信度、Eternal-Sofia 稳健性说明只读调用。
        白箱（alpha=0）时重复采样结果完全一致，σ≈0，属正常。
        """
        if self._runner is None:
            self._runner = GreyBoxRunner(seed=self._default_seed,
                                         alpha=self._default_alpha)
        n = int(n_samples) if n_samples else 20
        sampler = MonteCarloSampler(
            base_seed=self._default_seed,
            alpha=self._default_alpha,
            n_samples=n,
        )
        result = sampler.run(payload, self.registry)
        self._last_mc = result
        return {"ok": True, "result": result}

    def _get_monte_carlo_state(self):
        """返回最近一次蒙特卡洛结果（未运行过返回 available=False）。"""
        if not self._last_mc:
            return {"available": False, "n_samples": 0,
                    "mean": {}, "std": {}, "ci95": {}}
        return {"available": True, **self._last_mc}

    def _get_state(self):
        """返回当前灰箱状态（v2.4.1 扩展：供跨模组联动读取）。

        active：当前配置是否为“灰箱增强开启”（mode=grey_box 且 alpha>0）。
        ran_in_session：本会话是否真的跑过一次灰箱/白箱计算。
        last_run：最近一次运行的模式与噪声元数据（未运行则为 None）。
        """
        mode = self._runner.mode if self._runner else "grey_box"
        alpha = self._default_alpha
        active = (mode == "grey_box" and alpha > 0.0)
        return {
            "seed": self._default_seed,
            "alpha": alpha,
            "mode": mode,
            "active": bool(active),
            "ran_in_session": bool(self._ran_in_session),
            "last_run": self._last_run_meta,
            "last_run_mode": self._last_run_mode,
            "timing": self._runner.get_timing() if self._runner else {},
        }
