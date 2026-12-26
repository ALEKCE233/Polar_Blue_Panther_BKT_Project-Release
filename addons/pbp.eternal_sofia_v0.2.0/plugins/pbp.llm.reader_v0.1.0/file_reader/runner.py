# -*- coding: utf-8 -*-
"""
FileReader
==========
通用文件阅读器 Plugin 入口。

优先在当前解释器直接解析（已装 openpyxl/python-docx/python-pptx 时）；
若依赖缺失，则通过宿主 Eternal-Sofia 的 run_python_worker，
在官方便携 Python 子进程中解析（离线，不访问外网）。
浏览器上传的文件以 base64 传入，落地到本模组 work/ 临时目录后再解析。
"""
from __future__ import annotations

import base64
import importlib.util
import os
import time

NAMESPACE = "pbp.plugins.llm.reader"
HOST_NS = "pbp.addons.eternal_sofia"

_HERE = os.path.dirname(os.path.abspath(__file__))
_ADDON_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(_HERE)))
_WORK = os.path.join(_ADDON_ROOT, "work")
_WORKER = os.path.join(_HERE, "parse_worker.py")

_LIB_BY_EXT = {"xlsx": "openpyxl", "docx": "docx", "pptx": "pptx"}
SUPPORTED = ("docx", "xlsx", "pptx")


def _ext_of(path):
    return path.rsplit(".", 1)[-1].lower() if "." in path else ""


def _has_lib(mod):
    try:
        return importlib.util.find_spec(mod) is not None
    except Exception:
        return False


class FileReader:
    def __init__(self, registry, host_addon):
        self.registry = registry
        self.host_addon = host_addon
        self.namespace = NAMESPACE

    def on_load(self):
        for name, fn in [
            ("read_file", self.read_file),
            ("read_file_b64", self.read_file_b64),
            ("read_docx", self.read_docx),
            ("read_xlsx", self.read_xlsx),
            ("read_pptx", self.read_pptx),
            ("capability", self.capability),
        ]:
            try:
                self.registry.register(self.namespace, name, fn)
            except Exception:
                pass

    def on_unload(self):
        try:
            self.registry.unregister_namespace(self.namespace)
        except Exception:
            pass

    # ---- 能力探测 ----
    def capability(self):
        inproc = {e: _has_lib(m) for e, m in _LIB_BY_EXT.items()}
        return {"ok": True, "supported": list(SUPPORTED),
                "in_process": inproc,
                "worker_script": _WORKER,
                "note": "in_process 为 False 的格式将自动走便携 Python 子进程"}

    # ---- 解析 ----
    def _parse_in_process(self, path, ext):
        if ext == "xlsx":
            from . import xlsx_parser
            return xlsx_parser.parse(path)
        if ext == "docx":
            from . import docx_parser
            return docx_parser.parse(path)
        if ext == "pptx":
            from . import pptx_parser
            return pptx_parser.parse(path)
        return {"ok": False, "error": "不支持的格式：.%s" % ext}

    def _parse_via_worker(self, path, ext):
        payload = {"path": os.path.abspath(path), "ext": ext}
        try:
            res = self.registry.call("%s.run_python_worker" % HOST_NS, _WORKER, payload)
            if isinstance(res, dict):
                return res
            return {"ok": False, "error": "worker 返回异常：%r" % res}
        except Exception as e:
            return {"ok": False,
                    "error": "便携 Python 解析失败：%s。请确认已安装 PBP_Python_module_addon，"
                             "并把 python-docx/openpyxl/python-pptx 的 cp312 wheel 放入 offline_pkgs。" % e}

    def read_file(self, path):
        ext = _ext_of(path)
        if ext not in SUPPORTED:
            return {"ok": False, "error": "不支持的格式：.%s（仅支持 docx/xlsx/pptx）" % ext}
        if not os.path.isfile(path):
            return {"ok": False, "error": "文件不存在：%s" % path}
        if _has_lib(_LIB_BY_EXT[ext]):
            try:
                return self._parse_in_process(path, ext)
            except Exception as e:
                return {"ok": False, "error": "解析失败：%s" % e}
        return self._parse_via_worker(path, ext)

    def read_file_b64(self, filename, b64, ext=None):
        ext = (ext or _ext_of(filename)).lower()
        if ext not in SUPPORTED:
            return {"ok": False, "error": "不支持的格式：.%s（仅支持 docx/xlsx/pptx）" % ext}
        try:
            raw = base64.b64decode(b64)
        except Exception as e:
            return {"ok": False, "error": "base64 解码失败：%s" % e}
        os.makedirs(_WORK, exist_ok=True)
        safe = "upload_%d.%s" % (int(time.time()), ext)
        tmp = os.path.join(_WORK, safe)
        with open(tmp, "wb") as f:
            f.write(raw)
        res = self.read_file(tmp)
        if isinstance(res, dict):
            res["filename"] = filename
        return res

    # ---- 单格式别名（计划接口） ----
    def read_docx(self, path):
        return self.read_file(path)

    def read_xlsx(self, path):
        return self.read_file(path)

    def read_pptx(self, path):
        return self.read_file(path)
