# -*- coding: utf-8 -*-
"""
parse_worker.py
===============
在便携 Python 子进程中执行文件解析（由 FileReader 经宿主 run_python_worker 拉起）。
stdin 读取 JSON {"path": ..., "ext": ...}，stdout 输出哨兵行 + JSON。
"""
import json
import os
import sys

# 以“包”的方式导入 file_reader，使解析器的相对导入生效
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
    path = payload.get("path", "")
    ext = (payload.get("ext") or (path.rsplit(".", 1)[-1] if "." in path else "")).lower()
    try:
        if ext == "xlsx":
            from file_reader import xlsx_parser as mod
        elif ext == "docx":
            from file_reader import docx_parser as mod
        elif ext == "pptx":
            from file_reader import pptx_parser as mod
        else:
            print(SENTINEL + json.dumps({"ok": False, "error": "不支持的格式：.%s" % ext},
                                        ensure_ascii=False))
            return
        result = mod.parse(path)
    except ImportError as e:
        result = {"ok": False,
                  "error": "便携 Python 缺少解析依赖（%s）。请把 python-docx/openpyxl/python-pptx "
                           "的 cp312 win_amd64 wheel 放入 offline_pkgs。" % e}
    except Exception as e:
        result = {"ok": False, "error": "%s: %s" % (type(e).__name__, e)}
    print(SENTINEL + json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
