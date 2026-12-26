# -*- coding: utf-8 -*-
"""
addon_entry.py —— v2.4.2 卓越漏斗 Merit-Funnel 入口类
====================================================
符合 v2.4.0 Addon 协议：__init__(self, registry, host_app)
（Addon 实例化时 host_app 传 None；本模组也不依赖宿主实例，
  主控的读取/写入一律由前端面板通过宿主桥 window.PBPAddon 完成。）

注册的命名空间方法（pbp.addons.merit_funnel.*）：
  - get_status                 模组状态 / 上限常量
  - validate_plan(plan)        校验拆题计划
  - materialize(plan, base, mode)  物化为主控快照（含两份投影）
"""
from . import materializer as M


class MeritFunnelAddon:
    """v2.4.2 卓越漏斗（大题→维度拆题 / 一键导入 BKT）入口"""

    def __init__(self, registry, host_app):
        self.registry = registry
        self.host_app = host_app
        self.namespace = "pbp.addons.merit_funnel"

    def on_load(self):
        self.registry.register(self.namespace, "get_status", self._get_status)
        self.registry.register(self.namespace, "validate_plan", self._validate_plan)
        self.registry.register(self.namespace, "materialize", self._materialize)

    def on_unload(self):
        if hasattr(self.registry, "unregister_namespace"):
            self.registry.unregister_namespace(self.namespace)

    # ------------------------------------------------------------------
    def _get_status(self):
        return {
            "ready": True,
            "addon": "pbp.merit_funnel",
            "version": "0.1.0",
            "dimension_cap_per_question": M.DIMENSIONS_PER_QUESTION_CAP,
            "max_students": M.MAX_STUDENTS,
            "max_modules": M.MAX_MODULES,
            "max_items_per_module": M.MAX_ITEMS_PER_MODULE,
            "qtypes": list(M.QTYPES),
        }

    def _validate_plan(self, plan):
        return M.validate_plan(plan)

    def _materialize(self, plan, base, mode="append"):
        return M.build_snapshot(plan, base, mode)
