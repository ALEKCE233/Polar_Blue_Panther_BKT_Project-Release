# -*- coding: utf-8 -*-
"""
OfficeWriter
============
Aioffice 办公文档生成 Plugin 入口。

优先在当前解释器直接生成（已装 python-docx/openpyxl/python-pptx 时）；
依赖缺失则通过宿主 run_python_worker 在便携 Python 子进程中生成，
返回 base64，由前端触发浏览器下载。
"""
from __future__ import annotations

import base64
import importlib.util
import io
import os
import time

from .common import normalize

NAMESPACE = "pbp.plugins.llm.office"
HOST_NS = "pbp.addons.eternal_sofia"

_HERE = os.path.dirname(os.path.abspath(__file__))
_ADDON_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(_HERE)))
_WORK = os.path.join(_ADDON_ROOT, "work")
_WORKER = os.path.join(_HERE, "write_worker.py")

_LIB_BY_FMT = {"docx": "docx", "xlsx": "openpyxl", "pptx": "pptx"}
SUPPORTED = ("docx", "xlsx", "pptx")
_MEDIA = {
    "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    "pptx": "application/vnd.openxmlformats-officedocument.presentationml.presentation",
}


def _has_lib(mod):
    try:
        return importlib.util.find_spec(mod) is not None
    except Exception:
        return False


class OfficeWriter:
    def __init__(self, registry, host_addon):
        self.registry = registry
        self.host_addon = host_addon
        self.namespace = NAMESPACE

    def on_load(self):
        for name, fn in [
            ("generate", self.generate),
            ("generate_docx", self.generate_docx),
            ("generate_xlsx", self.generate_xlsx),
            ("generate_pptx", self.generate_pptx),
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

    def capability(self):
        return {"ok": True, "supported": list(SUPPORTED),
                "in_process": {f: _has_lib(m) for f, m in _LIB_BY_FMT.items()}}

    # ---- 生成 ----
    def _gen_in_process(self, fmt, norm, analysis, buf):
        if fmt == "docx":
            from . import docx_writer
            return docx_writer.write(buf, norm, analysis)
        if fmt == "xlsx":
            from . import xlsx_writer
            return xlsx_writer.write(buf, norm, analysis)
        if fmt == "pptx":
            from . import pptx_writer
            return pptx_writer.write(buf, norm, analysis)
        return {"ok": False, "error": "不支持的格式：%s" % fmt}

    def _gen_via_worker(self, fmt, data, analysis):
        payload = {"fmt": fmt, "data": data, "analysis": analysis}
        try:
            res = self.registry.call("%s.run_python_worker" % HOST_NS, _WORKER, payload)
            if isinstance(res, dict):
                return res
            return {"ok": False, "error": "worker 返回异常：%r" % res}
        except Exception as e:
            return {"ok": False,
                    "error": "便携 Python 生成失败：%s。请确认已安装 PBP_Python_module_addon，"
                             "并把 python-docx/openpyxl/python-pptx 的 cp312 wheel 放入 offline_pkgs。" % e}

    def _generate(self, fmt, data, analysis=None, filename=None):
        if fmt not in SUPPORTED:
            return {"ok": False, "error": "不支持的格式：%s（仅 docx/xlsx/pptx）" % fmt}
        norm = normalize(data)
        if not norm["students"] and not norm["items"]:
            return {"ok": False, "error": "结果中没有可写入报告的学生或知识点数据"}

        if _has_lib(_LIB_BY_FMT[fmt]):
            try:
                buf = io.BytesIO()
                self._gen_in_process(fmt, norm, analysis, buf)
                b64 = base64.b64encode(buf.getvalue()).decode("ascii")
            except Exception as e:
                return {"ok": False, "error": "生成失败：%s" % e}
        else:
            r = self._gen_via_worker(fmt, data, analysis)
            if not r.get("ok"):
                return r
            b64 = r.get("b64")

        fname = filename or ("bkt_report_%s.%s" % (time.strftime("%Y%m%d_%H%M%S"), fmt))
        if not fname.lower().endswith("." + fmt):
            fname += "." + fmt
        return {"ok": True, "filename": fname, "fmt": fmt,
                "media_type": _MEDIA[fmt], "b64": b64}

    # ---- 对外接口 ----
    def generate(self, fmt, data, filename=None, analysis=None, b64=True):
        return self._generate(fmt, data, analysis, filename)

    def generate_docx(self, data, output_path=None, analysis=None):
        return self._generate("docx", data, analysis, None)

    def generate_xlsx(self, data, output_path=None):
        return self._generate("xlsx", data, None, None)

    def generate_pptx(self, data, output_path=None, analysis=None):
        return self._generate("pptx", data, analysis, None)
