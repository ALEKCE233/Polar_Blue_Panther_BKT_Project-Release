# -*- coding: utf-8 -*-
"""
write_worker.py
===============
便携 Python 子进程中生成 Office 文档。
stdin JSON {"fmt":..., "data":..., "analysis":...}，stdout 哨兵行 + base64。
"""
import base64
import io
import json
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
_PLUGIN_DIR = os.path.dirname(_HERE)
if _PLUGIN_DIR not in sys.path:
    sys.path.insert(0, _PLUGIN_DIR)

SENTINEL = "__PBP_WORKER_RESULT__"


def main():
    raw = sys.stdin.read()
    try:
        payload = json.loads(raw)
    except Exception as e:
        print(SENTINEL + json.dumps({"ok": False, "error": "入参 JSON 解析失败：%s" % e},
                                    ensure_ascii=False))
        return
    fmt = (payload.get("fmt") or "").lower()
    data = payload.get("data") or {}
    analysis = payload.get("analysis")
    try:
        from office_writer import common
        norm = common.normalize(data)
        buf = io.BytesIO()
        if fmt == "docx":
            from office_writer import docx_writer
            docx_writer.write(buf, norm, analysis)
        elif fmt == "xlsx":
            from office_writer import xlsx_writer
            xlsx_writer.write(buf, norm, analysis)
        elif fmt == "pptx":
            from office_writer import pptx_writer
            pptx_writer.write(buf, norm, analysis)
        else:
            print(SENTINEL + json.dumps({"ok": False, "error": "不支持的格式：%s" % fmt},
                                        ensure_ascii=False))
            return
        b64 = base64.b64encode(buf.getvalue()).decode("ascii")
        print(SENTINEL + json.dumps({"ok": True, "fmt": fmt, "b64": b64,
                                     "bytes": len(buf.getvalue())},
                                    ensure_ascii=False))
    except ImportError as e:
        print(SENTINEL + json.dumps({
            "ok": False,
            "error": "便携 Python 缺少生成依赖（%s）。请把 python-docx/openpyxl/python-pptx "
                     "的 cp312 win_amd64 wheel 放入 offline_pkgs。" % e}, ensure_ascii=False))
    except Exception as e:
        print(SENTINEL + json.dumps({"ok": False, "error": "%s: %s" % (type(e).__name__, e)},
                                    ensure_ascii=False))


if __name__ == "__main__":
    main()
