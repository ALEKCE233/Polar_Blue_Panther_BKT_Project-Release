# -*- coding: utf-8 -*-
"""
sandbox.py
==========
在隔离 Python 子进程中执行重活（llama 推理服务、Office 文件解析 / 生成）。

v2.1 起改为「本机优先」三级环境（与 python_env_detector 一致，企划 §2.8）：
  ① 本机 Python 3.12 / 3.11 / Anaconda，依赖齐全就直接复用（启动快、免安装）；
  ② 否则联动 pbp.python_runtime 底座模组的官方便携式 Python 3.12：
     离线 wheel 已解压到本模组 work/pylibs，由 _py_bootstrap.py 进程内注入
     sys.path（便携 Python 的 ._pth 会忽略 PYTHONPATH，不能靠环境变量）；
  ③ 都不可用时由调用方降级，绝不抛异常炸主程序。

只把任务脚本与 JSON 喂给子进程，子进程离线运行，不访问外网；
业务结果通过标准输出的哨兵行 __PBP_WORKER_RESULT__ 回传，避免日志污染。
"""
from __future__ import annotations

import json
import os
import subprocess
import sys

from .python_env_detector import PythonEnvDetector, _BOOTSTRAP, _PYLIBS_DIR

_ADDON_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_RESULT_SENTINEL = "__PBP_WORKER_RESULT__"

# registry.id -> detector，避免重复扫描
_DETECTORS = {}


def get_detector(registry=None, addon_root=None):
    key = id(registry) if registry is not None else 0
    d = _DETECTORS.get(key)
    if d is None:
        d = PythonEnvDetector(registry, addon_root or _ADDON_ROOT)
        _DETECTORS[key] = d
    return d


def _runtime_python_path(registry):
    """通过 python_runtime 模组取便携 Python；失败返回 None（仅便携路径）。"""
    if registry is None:
        return None
    try:
        p = registry.call("pbp.addons.python_runtime.get_python_path")
        if isinstance(p, str) and os.path.isfile(p):
            return p
    except Exception:
        return None
    return None


def resolve_python(registry=None):
    """返回 (python_exe, source)。

    source 取值：local_py312 / local_py311 / local_anaconda /
                 portable / sys.executable（无可用环境时的兜底）。
    """
    env = get_detector(registry).detect()
    sel = env.get("selected_candidate")
    if sel and sel.get("python_exe"):
        src = "portable" if sel.get("source") == "portable" else sel.get("kind", "local")
        return sel["python_exe"], src
    p = _runtime_python_path(registry)
    if p:
        return p, "portable"
    return sys.executable, "sys.executable"


def _build_env(python_exe=None):
    """子进程环境：干净、离线。便携环境的 wheel 路径由引导脚本注入，不在这里。"""
    env = dict(os.environ)
    env.pop("PYTHONPATH", None)  # 避免本机环境的 PYTHONPATH 污染隔离子进程
    env["PYTHONIOENCODING"] = "utf-8"
    env["PBP_NO_NETWORK"] = "1"
    return env


def _build_argv(python_exe, script, registry, via_bootstrap, extra_pylibs=None):
    if via_bootstrap:
        libs = _PYLIBS_DIR
        if extra_pylibs:
            # 引导脚本只接收一个 pylibs 目录；extra_paths 改由环境变量传给脚本
            pass
        return [python_exe, _BOOTSTRAP, libs, script]
    return [python_exe, script]


def probe_imports(modules, registry=None, python_exe=None):
    """在目标解释器中检查若干模块能否 import，返回 {module: bool}。"""
    portable = False
    if python_exe is None:
        env = get_detector(registry).detect()
        sel = env.get("selected_candidate") or {}
        python_exe = sel.get("python_exe") or sys.executable
        portable = sel.get("source") == "portable"
    code = "import importlib.util as u,json;" \
           "print('" + _RESULT_SENTINEL + "'+json.dumps({m:bool(u.find_spec(m)) for m in %r}))" \
           % list(modules)
    try:
        if portable:
            probe_file = os.path.join(_ADDON_ROOT, "work", "_probe_run.py")
            os.makedirs(os.path.dirname(probe_file), exist_ok=True)
            with open(probe_file, "w", encoding="utf-8") as f:
                f.write(code)
            argv = [python_exe, _BOOTSTRAP, _PYLIBS_DIR, probe_file]
        else:
            argv = [python_exe, "-c", code]
        out = subprocess.run(argv, env=_build_env(python_exe), capture_output=True,
                             text=True, timeout=60)
        for line in out.stdout.splitlines():
            if line.startswith(_RESULT_SENTINEL):
                return json.loads(line[len(_RESULT_SENTINEL):])
    except Exception as e:
        return {m: False for m in modules} | {"_error": str(e)}
    return {m: False for m in modules}


def run_worker(worker_script, payload, registry=None, python_exe=None,
               timeout=180, extra_paths=None):
    """在隔离 Python 中运行 worker 脚本。

    :param worker_script: worker .py 的绝对路径
    :param payload: 可 JSON 序列化的字典（含 base64 文件内容 / 数据）
    :return: worker 回传的字典（必含 ok）；失败为 {ok:False,error}
    """
    portable = False
    if python_exe is None:
        env = get_detector(registry).detect()
        sel = env.get("selected_candidate") or {}
        if sel.get("python_exe"):
            python_exe = sel["python_exe"]
            portable = sel.get("source") == "portable"
        else:
            python_exe = sys.executable
    if not os.path.isfile(worker_script):
        return {"ok": False, "error": "worker 脚本不存在：%s" % worker_script}
    env = _build_env(python_exe)
    if extra_paths:
        env["PBP_EXTRA_PATHS"] = os.pathsep.join(str(p) for p in extra_paths)
    if portable:
        argv = [python_exe, _BOOTSTRAP, _PYLIBS_DIR, worker_script]
    else:
        argv = [python_exe, worker_script]
    try:
        proc = subprocess.run(
            argv,
            input=json.dumps(payload, ensure_ascii=False),
            env=env, capture_output=True, text=True,
            encoding="utf-8", timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        return {"ok": False, "error": "子进程执行超时（%ss）" % timeout}
    except Exception as e:
        return {"ok": False, "error": "无法启动子进程：%s" % e}

    out = proc.stdout or ""
    result = None
    for line in out.splitlines():
        if line.startswith(_RESULT_SENTINEL):
            try:
                result = json.loads(line[len(_RESULT_SENTINEL):])
            except Exception:
                result = None
    if result is None:
        err = (proc.stderr or "").strip()[-800:]
        return {"ok": False,
                "error": "子进程未返回结果（exit=%s）。%s" % (proc.returncode, err)}
    result["_exit_code"] = proc.returncode
    result["_python_source"] = "portable" if portable else "local"
    return result
