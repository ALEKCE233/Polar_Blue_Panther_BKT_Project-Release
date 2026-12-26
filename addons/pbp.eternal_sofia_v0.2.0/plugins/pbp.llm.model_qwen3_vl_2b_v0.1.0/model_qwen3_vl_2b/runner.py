# -*- coding: utf-8 -*-
"""
Qwen3VlModel
============
Qwen3-VL-2B 视觉模型声明 Plugin（低配）。只把模型元信息注册到 Eternal-Sofia
引擎，不含模型文件（GGUF 与 mmproj 由用户按 README 放置，引擎多级搜索）。

多模态：须同时提供主模型 GGUF 与 mmproj 视觉投影器 GGUF；引擎启动推理服务时
自动追加 --mmproj，图像以 OpenAI 风格 image_url(data URI) 传入。
"""
from __future__ import annotations

PLUGIN_ID = "pbp.llm.model_qwen3_vl_2b"
NAMESPACE = "pbp.plugins.llm.model_qwen3_vl_2b"
HOST_NS = "pbp.addons.eternal_sofia"

MODEL_META = {
    "plugin_id": PLUGIN_ID,
    "display_name": "Qwen3-VL-2B（低配视觉）",
    "display_name_en": "Qwen3-VL-2B Vision (Low Spec)",
    "gguf_filename": "qwen3-vl-2b.gguf",
    "mmproj_filename": "mmproj-qwen3-vl-2b.gguf",
    "gguf_size_mb": 2100,
    "context_length": 16384,
    "native_context": 131072,
    "n_gpu_layers": -1,
    "n_threads": 4,
    "recommended_memory_gb": 6,
    "arch": "qwen3_vl",
    "no_mtp": False,
    "supports_thinking": True,
    "supports_vision": True,
    "think_tag": "think",
    "capabilities": ["text", "vision", "thinking"],
    "vision": {
        "handler": "qwen3_vl",
        "max_image_side": 1024,
        "max_images_per_request": 4,
    },
    "description": "2B 参数多模态视觉模型，支持识别图表/答题卡图片与原生思考；"
                   "低配机型推荐，CPU 可运行但较慢。",
}


class Qwen3VlModel:
    def __init__(self, registry, host_addon):
        self.registry = registry
        self.host_addon = host_addon
        self.namespace = NAMESPACE

    def on_load(self):
        try:
            self.registry.register(self.namespace, "get_model_meta", lambda: MODEL_META)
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
