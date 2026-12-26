# -*- coding: utf-8 -*-
"""
Qwen3Model
==========
Qwen3-1.7B 模型声明 Plugin。纯 Transformer Qwen3 架构，无需 --no-mtp，
CPU 推理更快，适合低端机快速分析。
"""
from __future__ import annotations

PLUGIN_ID = "pbp.llm.model_qwen3_17b"
NAMESPACE = "pbp.plugins.llm.model_qwen3_17b"
HOST_NS = "pbp.addons.eternal_sofia"

MODEL_META = {
    "plugin_id": PLUGIN_ID,
    "display_name": "Qwen3-1.7B（轻量快速）",
    "display_name_en": "Qwen3-1.7B (Light & Fast)",
    "gguf_filename": "Qwen3-1.7B-Q8_0.gguf",
    "gguf_size_mb": 2065,
    "context_length": 4096,
    "native_context": 40960,
    "n_gpu_layers": -1,
    "n_threads": 4,
    "recommended_memory_gb": 5,
    "arch": "qwen3_text",
    "no_mtp": False,
    # v2.4.1：1.7B 参数量太小，思考质量不稳定，企划明确不开放思考，按钮置灰。
    "supports_thinking": False,
    # v2.4.1 联动：两个 Qwen 均为纯文本 GGUF，不支持视觉识别图表。
    "supports_vision": False,
    "think_tag": "think",
    "description": "纯 Transformer Qwen3 架构，CPU 约 8 token/s，适合低端机快速分析。",
    "convert_env": "merge_env (transformers 4.57.6)，convert_hf_to_gguf.py 无需特殊参数",
}


class Qwen3Model:
    def __init__(self, registry, host_addon):
        self.registry = registry
        self.host_addon = host_addon
        self.namespace = NAMESPACE

    def on_load(self):
        try:
            self.registry.register(self.namespace, "get_model_meta", self._get_model_meta)
            self.registry.register(self.namespace, "plugin_id", lambda: PLUGIN_ID)
        except Exception:
            pass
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
