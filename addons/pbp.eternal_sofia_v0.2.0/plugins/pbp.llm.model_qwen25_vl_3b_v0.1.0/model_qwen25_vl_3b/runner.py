# -*- coding: utf-8 -*-
"""
Qwen25VlModel
=============
Qwen2.5-VL-3B 视觉模型声明 Plugin（高配）。只把模型元信息注册到 Eternal-Sofia
引擎，不含模型文件（GGUF 与 mmproj 由用户按 README 放置）。

多模态：须同时提供主模型 GGUF 与 mmproj 视觉投影器 GGUF；支持拍照阅卷、
图表识别等视觉输入。Qwen2.5-VL 不支持可开关思考。
"""
from __future__ import annotations

PLUGIN_ID = "pbp.llm.model_qwen25_vl_3b"
NAMESPACE = "pbp.plugins.llm.model_qwen25_vl_3b"
HOST_NS = "pbp.addons.eternal_sofia"

MODEL_META = {
    "plugin_id": PLUGIN_ID,
    "display_name": "Qwen2.5-VL-3B（高配视觉）",
    "display_name_en": "Qwen2.5-VL-3B Vision (High Spec)",
    "gguf_filename": "qwen2.5-vl-3b.gguf",
    "mmproj_filename": "mmproj-qwen2.5-vl-3b.gguf",
    "gguf_size_mb": 3200,
    "context_length": 16384,
    "native_context": 131072,
    "n_gpu_layers": -1,
    "n_threads": 4,
    "recommended_memory_gb": 8,
    "arch": "qwen2_5_vl",
    "no_mtp": False,
    "supports_thinking": False,
    "supports_vision": True,
    "capabilities": ["text", "vision"],
    "vision": {
        "handler": "qwen2_5_vl",
        "max_image_side": 1024,
        "max_images_per_request": 4,
    },
    "description": "3B 参数多模态视觉模型，拍照阅卷/图表识别精度更高；建议 8GB 以上内存"
                   "或启用 GPU 加速。",
}


class Qwen25VlModel:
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
