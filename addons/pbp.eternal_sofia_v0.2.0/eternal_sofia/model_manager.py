# -*- coding: utf-8 -*-
"""
model_manager.py
================
模型注册表与 GGUF 模型文件发现。

模型 Plugin 在 on_load 时把模型元信息（plugin_id / gguf 文件名 / 加载参数）
注册进来；本模块只负责登记、解析模型文件路径（多级搜索，内部+父目录都找）。
实际的模型加载由 server_launcher 在便携 Python 子进程中完成。
"""
from __future__ import annotations

import os

_ADDON_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_SEARCH_DEPTH = 4  # 向上搜索的层级数（内部 models/ -> 父目录 -> 项目根）


class ModelManager:
    def __init__(self, addon_root=None):
        self.addon_root = addon_root or _ADDON_ROOT
        self._models = {}        # plugin_id -> meta
        self._current = None     # 当前加载的 plugin_id

    # ---- 注册 / 列表 ----
    def register(self, plugin_id, meta):
        if not plugin_id or not isinstance(meta, dict):
            return {"ok": False, "error": "模型元信息无效"}
        meta = dict(meta)
        meta["plugin_id"] = plugin_id
        meta["resolved_path"] = self.resolve_path(meta.get("gguf_filename"))
        # v0.2.0 多模态：视觉模型解析 mmproj 投影器路径
        if meta.get("mmproj_filename"):
            meta["mmproj_resolved_path"] = self.resolve_path(meta.get("mmproj_filename"))
        self._models[plugin_id] = meta
        return {"ok": True, "count": len(self._models)}

    def list_models(self):
        out = []
        for pid, meta in self._models.items():
            m = dict(meta)
            m["resolved_path"] = self.resolve_path(meta.get("gguf_filename"))
            if m.get("mmproj_filename"):
                m["mmproj_resolved_path"] = self.resolve_path(m.get("mmproj_filename"))
            m["found"] = bool(m["resolved_path"])
            m["current"] = (pid == self._current)
            m.setdefault("generic", False)
            out.append(m)
        # 自动识别到的额外 GGUF（未由模型 Plugin 注册的）也列入，供下拉切换
        out.extend(self.discover_external())
        return out

    def get(self, plugin_id):
        return self._models.get(plugin_id)

    def find_external(self, plugin_id):
        """按 plugin_id 查找自动识别的外部 GGUF（generic::文件名）。"""
        if not isinstance(plugin_id, str) or not plugin_id.startswith("generic::"):
            return None
        for m in self.discover_external():
            if m.get("plugin_id") == plugin_id:
                return m
        return None

    def discover_external(self):
        """扫描候选目录（models/ 与模组父目录，不递归），把未被任何模型 Plugin
        注册的 *.gguf 作为“自动识别模型”返回，使用通用默认参数加载。

        已注册（按解析路径或文件名去重）的 GGUF 不会重复出现。
        """
        reg_paths, reg_names = set(), set()
        for m in self._models.values():
            # 主模型 + 视觉投影器都算“已注册文件”，避免 mmproj 被当成独立模型误识别
            for pkey, nkey in (("resolved_path", "gguf_filename"),
                               ("mmproj_resolved_path", "mmproj_filename")):
                rp = m.get(pkey)
                if rp:
                    reg_paths.add(os.path.normcase(os.path.abspath(rp)))
                if m.get(nkey):
                    reg_names.add(str(m[nkey]).lower())

        generic_defaults = {
            "context_length": 4096, "n_threads": 4, "n_gpu_layers": 0,
            "no_mtp": False, "recommended_memory_gb": 8,
            # v2.4.1：自动识别的外部 GGUF 无法确认是否支持思考，默认关闭，
            # 思考按钮按“不支持”置灰；确需思考请为其建立带 meta 的模型 Plugin。
            "supports_thinking": False,
            # v2.4.1：外部 GGUF 无法确认是否为多模态，默认按纯文本（不支持视觉）。
            "supports_vision": False,
        }
        extras = []
        seen = set()
        for d in self.candidate_dirs():
            try:
                if not os.path.isdir(d):
                    continue
                for name in os.listdir(d):
                    if not name.lower().endswith(".gguf"):
                        continue
                    # mmproj 是视觉投影器（非可独立加载的 LLM），任何情况下都不进下拉
                    if "mmproj" in name.lower():
                        continue
                    if name.lower() in reg_names:
                        continue
                    full = os.path.abspath(os.path.join(d, name))
                    key = os.path.normcase(full)
                    if key in reg_paths or key in seen:
                        continue
                    seen.add(key)
                    reg_paths.add(key)
                    reg_names.add(name.lower())
                    stem = os.path.splitext(name)[0]
                    try:
                        size_mb = round(os.path.getsize(full) / 1048576.0, 1)
                    except OSError:
                        size_mb = None
                    m = dict(generic_defaults)
                    m.update({
                        "plugin_id": "generic::" + name,
                        "display_name": stem + "（自动识别）",
                        "display_name_en": stem + " (auto-detected)",
                        "gguf_filename": name,
                        "resolved_path": full,
                        "found": True,
                        "gguf_size_mb": size_mb,
                        "generic": True,
                        "current": (self._current == "generic::" + name),
                        "description": "自动识别的 GGUF，使用通用默认参数（ctx=4096、"
                                       "threads=4、CPU）加载；如需定制参数请为其建立模型 Plugin。",
                    })
                    extras.append(m)
            except OSError:
                continue
        return extras

    def set_current(self, plugin_id):
        self._current = plugin_id

    def clear_current(self):
        self._current = None

    # ---- 模型文件发现（内部 + 父目录都找，防呆） ----
    def candidate_dirs(self):
        dirs = [os.path.join(self.addon_root, "models")]
        cur = self.addon_root
        for _ in range(_SEARCH_DEPTH):
            parent = os.path.dirname(cur)
            if parent == cur:
                break
            dirs.append(parent)
            # 同级常见模型目录
            for sub in ("models", "models_gguf", "gguf"):
                dirs.append(os.path.join(parent, sub))
            cur = parent
        # 去重
        seen, uniq = set(), []
        for d in dirs:
            if d not in seen:
                seen.add(d)
                uniq.append(d)
        return uniq

    def resolve_path(self, gguf_filename):
        """按候选目录搜索 GGUF；找到返回绝对路径，否则 None。"""
        if not gguf_filename:
            return None
        for d in self.candidate_dirs():
            cand = os.path.join(d, gguf_filename)
            if os.path.isfile(cand):
                return os.path.abspath(cand)
        # 最后：在 addon 根附近直接遍历 models/ 一层（容错）
        models_dir = os.path.join(self.addon_root, "models")
        if os.path.isdir(models_dir):
            for name in os.listdir(models_dir):
                if name.lower() == gguf_filename.lower():
                    return os.path.abspath(os.path.join(models_dir, name))
        return None
