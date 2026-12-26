# -*- coding: utf-8 -*-
"""小学 STEAM 跨学科 BKT 模组插件入口"""
from .knowledge_blocks import KnowledgeBlocks
from .assessment import Assessment
from .alert_rules import AlertRules
from .grouping_rules import GroupingRules


class SteamStrategies:
    """小学 STEAM 跨学科（科学·技术·工程·艺术·数学）BKT 模组插件"""

    def __init__(self, registry, host_addon):
        self.registry = registry
        self.host_addon = host_addon
        self.namespace = "pbp.plugins.primary_school.steam"
        self._kb = KnowledgeBlocks()
        self._as = Assessment()
        self._ar = AlertRules()
        self._gr = GroupingRules()

    def on_load(self):
        self.registry.register(self.namespace, "get_knowledge_blocks", self._kb.get)
        self.registry.register(self.namespace, "evaluate", self._as.evaluate)
        self.registry.register(self.namespace, "check_alert", self._ar.check)
        self.registry.register(self.namespace, "get_prompt_profile", self.get_prompt_profile)

    def get_prompt_profile(self):
        """本学科 AI 提示词画像（角色/指导语）。
        提示词来自学科 Plugin 自身的 data/prompt_profile.json，宿主桥接只中转，
        供 Eternal Sofia 等 LLM 模组按需索取，LLM 模组不内置任何学科角色。"""
        import os
        import json
        plugin_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        path = os.path.join(plugin_root, "data", "prompt_profile.json")
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {"subject": "steam", "subject_cn": "STEAM 跨学科",
                    "role_cn": "", "guidance_cn": ""}

    def on_unload(self):
        self.registry.unregister_namespace(self.namespace)
