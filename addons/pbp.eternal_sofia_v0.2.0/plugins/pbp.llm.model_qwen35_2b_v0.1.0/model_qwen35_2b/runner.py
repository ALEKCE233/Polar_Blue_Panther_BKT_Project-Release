# -*- coding: utf-8 -*-
"""
Qwen35Model
===========
Qwen3.5-2B 模型声明 Plugin。只负责把模型元信息注册到 Eternal-Sofia 引擎，
不包含模型文件（GGUF 由用户按 README 放置，引擎多级搜索）。

关键：Qwen3.5 为混合架构（DeltaNet + Full Attention），转换与加载都需要跳过 MTP
（转换 --no-mtp；加载时引擎据 no_mtp=True 透传 enable_mtp=False）。
"""
from __future__ import annotations

PLUGIN_ID = "pbp.llm.model_qwen35_2b"
NAMESPACE = "pbp.plugins.llm.model_qwen35_2b"
HOST_NS = "pbp.addons.eternal_sofia"

MODEL_META = {
    "plugin_id": PLUGIN_ID,
    "display_name": "Qwen3.5-2B（高精度）",
    "display_name_en": "Qwen3.5-2B (High Accuracy)",
    "gguf_filename": "Qwen3.5-2B-Q8_0.gguf",
    "gguf_size_mb": 1919,
    "context_length": 8192,
    "native_context": 262144,
    "n_gpu_layers": -1,
    "n_threads": 4,
    "recommended_memory_gb": 6,
    "arch": "qwen3_5_text",
    "no_mtp": True,
    # v2.4.1 思考能力：Qwen3.5 混合模型原生支持思考（可开关）；思考标记为 <think>。
    "supports_thinking": True,
    # v2.4.1 联动：两个 Qwen 均为纯文本 GGUF，不支持视觉识别图表。
    "supports_vision": False,
    "think_tag": "think",
    "description": "混合架构（18 层 DeltaNet + 6 层 Full Attention），262K 原生上下文，适合高精度分析与长文档。",
    "convert_env": "lf-qwen35 (transformers 5.6.2)，convert_hf_to_gguf.py 需加 --no-mtp",
}


class Qwen35Model:
    def __init__(self, registry, host_addon):
        self.registry = registry
        self.host_addon = host_addon
        self.namespace = NAMESPACE

    def on_load(self):
        # 自身命名空间（引擎可通过 registry.call 发现）
        try:
            self.registry.register(self.namespace, "get_model_meta", self._get_model_meta)
            self.registry.register(self.namespace, "plugin_id", lambda: PLUGIN_ID)
        except Exception:
            pass
        # 注册到宿主引擎（优先直接调用宿主实例；不可用时走 registry.call）
        registered = False
        try:
            if self.host_addon and hasattr(self.host_addon, "register_model"):
                self.host_addon.register_model(PLUGIN_ID, MODEL_META)
                registered = True
        except Exception:
            registered = False
        if not registered:
            try:
                self.registry.call("%s.register_model" % HOST_NS, PLUGIN_ID, MODEL_META)
            except Exception:
                pass

    def on_unload(self):
        try:
            self.registry.unregister_namespace(self.namespace)
        except Exception:
            pass

    def _get_model_meta(self):
        return MODEL_META
