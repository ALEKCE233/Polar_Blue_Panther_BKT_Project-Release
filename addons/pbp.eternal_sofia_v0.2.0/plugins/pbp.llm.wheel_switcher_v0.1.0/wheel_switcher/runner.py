# -*- coding: utf-8 -*-
"""
runner.py
==========
Wheel 自动交换器（Auto Wheel Switcher）插件入口。

职责（只做依赖/wheel 治理，不碰任何 BKT 推理与模型加载）：
  1. 按所选模型能力（text / vision）+ 可选 office 依赖，列出 wheel 需求矩阵；
  2. 两层检测：
       - 离线 wheel：Sofia 与底座 Python 两个 offline_pkgs 里有没有对应 wheel；
       - 实际可用：直接复用宿主 python_env_detector 的权威探测结果（本机
         3.12/3.11/Anaconda，或官方便携 Python312；便携环境经 _py_bootstrap
         注入 work/pylibs，llama_cpp 会真实加载 DLL），不重复造探测逻辑。
  3. 一键补齐 / 自动交换：
       - 本地优先：已有 wheel 直接使用；便携环境解压到 work/pylibs，
         本机环境用 pip --no-index 离线安装；
       - 本地缺失再联网：下载顺序固定为 官网 PyPI → 清华镜像 → 阿里镜像，
         下载的 wheel 也落进本 Addon 的 offline_pkgs，便于以后离线。

关键事实：llama_cpp_python 同一个 wheel 同时支持文本与视觉，视觉模型仅多
Pillow（PIL）。本插件据此做"按模型切换/补齐"，并不维护两套 llama wheel。
"""
from __future__ import annotations

import os
import sys
import shutil
import subprocess
import zipfile
import time
import urllib.request

# 让宿主 Addon 根可导入（与其它 assembly_plugin 一致）
_current_dir = os.path.dirname(os.path.abspath(__file__))
# wheel_switcher/ -> 插件根 -> plugins -> 宿主 Addon 根
_addon_root = os.path.dirname(os.path.dirname(os.path.dirname(_current_dir)))
if _addon_root not in sys.path:
    sys.path.insert(0, _addon_root)

from . import wheel_matrix as WM

PLUGIN_ID = "pbp.llm.wheel_switcher"
NAMESPACE = "pbp.plugins.llm.wheel_switcher"
HOST_ID = "pbp.eternal_sofia"

# 网络查找顺序（用户硬性指定）：官网 → 清华 → 阿里
INDEX_URLS = [
    ("PyPI 官网", "https://pypi.org/simple"),
    ("清华镜像", "https://pypi.tuna.tsinghua.edu.cn/simple"),
    ("阿里镜像", "https://mirrors.aliyun.com/pypi/simple"),
]

PIP_TIMEOUT = 900


class WheelSwitcher:
    """Wheel 自动交换器。"""

    def __init__(self, registry, host_addon):
        self.registry = registry
        self.host_addon = host_addon
        self.namespace = NAMESPACE

    # ------------------------------------------------------------------
    # 生命周期
    # ------------------------------------------------------------------
    def on_load(self):
        regs = [
            ("list_targets", self.list_targets),
            ("get_matrix", self.get_matrix),
            ("fill_missing", self.fill_missing),
            ("auto_switch", self.auto_switch),
            ("get_variant_status", self.get_variant_status),
            ("fill_gpu_variant", self.fill_gpu_variant),
        ]
        for name, fn in regs:
            try:
                self.registry.register(self.namespace, name, fn)
            except Exception:
                pass

    def on_unload(self):
        try:
            self.registry.unregister_namespace(self.namespace)
        except Exception:
            pass

    # ------------------------------------------------------------------
    # 环境 / 离线 wheel 工具
    # ------------------------------------------------------------------
    def _detector(self):
        return getattr(self.host_addon, "env_detector", None)

    def _detect(self, force=False):
        det = self._detector()
        if det is None:
            return None
        try:
            return det.detect(force=bool(force))
        except Exception as e:
            return {"selected": False, "kind": "none",
                    "candidates": [], "error": str(e)}

    def _addon_offline_dir(self):
        root = getattr(self.host_addon, "addon_root", _addon_root)
        d = os.path.join(root, "offline_pkgs")
        os.makedirs(d, exist_ok=True)
        return d

    def _portable_exe(self):
        """底座便携 Python 路径（找不到返回 None）。"""
        det = self._detector()
        if det is not None and hasattr(det, "_find_portable_python"):
            try:
                exe, _ = det._find_portable_python()
                return exe
            except Exception:
                return None
        return None

    def _offline_wheel_dirs(self):
        dirs = [self._addon_offline_dir()]
        exe = self._portable_exe()
        if exe:
            # portable_exe = <runtime>/python-3.12.0-embed-amd64/python.exe
            runtime_root = os.path.dirname(os.path.dirname(exe))
            d = os.path.join(runtime_root, "offline_pkgs")
            if os.path.isdir(d) and d not in dirs:
                dirs.append(d)
        return dirs

    def _local_wheels(self):
        """汇总两个 offline_pkgs 里的全部 wheel（绝对路径）。"""
        out = []
        seen = set()
        for d in self._offline_wheel_dirs():
            if not os.path.isdir(d):
                continue
            for name in os.listdir(d):
                if name.lower().endswith(".whl"):
                    p = os.path.join(d, name)
                    key = name.lower()
                    if key not in seen:
                        seen.add(key)
                        out.append(p)
        return out

    def _find_wheel_path(self, module):
        """按 wheel 文件名前缀匹配某 import 模块对应的本地 wheel。"""
        info = WM.WHEELS.get(module)
        if not info:
            return None
        prefix = info["wheel_prefix"].lower()
        for p in self._local_wheels():
            if os.path.basename(p).lower().startswith(prefix):
                return p
        return None

    def _effective_candidate(self, env):
        """矩阵的判定基准：优先选中环境；否则取便携候选；再否则第一个候选。"""
        if not env:
            return None
        if env.get("selected") and env.get("selected_candidate"):
            return env["selected_candidate"]
        cands = env.get("candidates") or []
        for c in cands:
            if c.get("source") == "portable":
                return c
        return cands[0] if cands else None

    @staticmethod
    def _missing_modules(candidate):
        """候选环境探测结果 -> 缺失模块名集合（去掉 '...(DLL加载失败)' 后缀）。"""
        out = set()
        for m in candidate.get("missing", []) or []:
            out.add(str(m).split("(", 1)[0].strip())
        return out

    def _importable(self, candidate, module):
        if not candidate:
            return False
        missing = self._missing_modules(candidate)
        if module in missing:
            return False
        # llama_cpp 必须真正能加载（推理就绪），仅有 spec 不算
        if module == "llama_cpp" and not candidate.get("inference_ready", False):
            return False
        return True

    # ------------------------------------------------------------------
    # 对外接口
    # ------------------------------------------------------------------
    def list_targets(self):
        """模型清单（含能力位）+ 当前环境摘要。"""
        models = []
        try:
            for m in (self.host_addon.models.list_models() or []):
                models.append({
                    "plugin_id": m.get("plugin_id"),
                    "display_name": m.get("display_name") or m.get("plugin_id"),
                    "supports_vision": bool(m.get("supports_vision")),
                    "found": bool(m.get("found")),
                    "current": bool(m.get("current")),
                })
        except Exception as e:
            return {"ok": False, "error": "读取模型清单失败：%s" % e}
        env = self._detect()
        cand = self._effective_candidate(env)
        label = (cand or {}).get("label_zh") or "未检测到可用 Python"
        return {
            "ok": True,
            "models": models,
            "environment": label,
            "environment_kind": (cand or {}).get("kind") or "",
            "portable": bool((cand or {}).get("source") == "portable"),
            "ready": bool((env or {}).get("selected")),
            "note": "llama_cpp 同一 wheel 同时支持文本与视觉；视觉模型仅额外需要 Pillow。",
        }

    def _build_matrix(self, model_id, include_office=False, force=False):
        env = self._detect(force=force)
        cand = self._effective_candidate(env)
        models = {m.get("plugin_id"): m
                  for m in (self.host_addon.models.list_models() or [])}
        meta = models.get(model_id)
        supports_vision = bool(meta and meta.get("supports_vision"))
        modules = WM.required_modules(supports_vision, bool(include_office))
        rows = []
        for m in modules:
            info = WM.WHEELS[m]
            wheel_path = self._find_wheel_path(m)
            rows.append({
                "module": m,
                "project": info["project"],
                "name_zh": info["name_zh"],
                "name_en": info["name_en"],
                "capability": info["capability"],
                "purpose": info["purpose"],
                "wheel_local": bool(wheel_path),
                "wheel_file": os.path.basename(wheel_path) if wheel_path else "",
                "importable": self._importable(cand, m),
            })
        missing_import = [r["module"] for r in rows if not r["importable"]]
        missing_wheel = [r["module"] for r in rows if not r["wheel_local"]]
        return {
            "ok": True,
            "model_id": model_id or "(纯文本默认)",
            "supports_vision": supports_vision,
            "include_office": bool(include_office),
            "environment": (cand or {}).get("label_zh") or "未检测到可用 Python",
            "environment_kind": (cand or {}).get("kind") or "",
            "portable": bool((cand or {}).get("source") == "portable"),
            "python_exe": (cand or {}).get("python_exe") or "",
            "ready": bool((env or {}).get("selected")),
            "rows": rows,
            "missing_import": missing_import,
            "missing_wheel": missing_wheel,
            "probe_error": (env or {}).get("error", "")
                            or (cand or {}).get("llama_err", ""),
        }

    def get_matrix(self, model_id=None, include_office=False, force=False):
        return self._build_matrix(model_id, include_office=include_office,
                                  force=force)

    # ------------------------------------------------------------------
    # 一键补齐
    # ------------------------------------------------------------------
    def _pip_capable_python(self, env):
        """找一个带 pip 的本机 Python（便携 embed python 无 pip，不用于下载）。"""
        candidates = []
        for c in (env or {}).get("candidates") or []:
            if c.get("source") != "portable":
                candidates.append(c.get("python_exe"))
        candidates.append(sys.executable)
        for py in candidates:
            if not py or not os.path.isfile(py):
                continue
            try:
                p = subprocess.run([py, "-m", "pip", "--version"],
                                   capture_output=True, text=True, timeout=30,
                                   creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
                if p.returncode != 0:
                    continue
                # 真实探测解释器版本（候选 dict 可能没有，sys.executable 兜底尤其需要）
                ver = ""
                try:
                    pv = subprocess.run([py, "-c",
                                         "import sys;print('%d.%d'%sys.version_info[:2])"],
                                        capture_output=True, text=True, timeout=30,
                                        creationflags=getattr(subprocess,
                                                             "CREATE_NO_WINDOW", 0))
                    if pv.returncode == 0:
                        ver = pv.stdout.strip().splitlines()[-1]
                except Exception:
                    ver = ""
                return py, ver
            except Exception:
                continue
        return None, ""

    def _run_pip(self, py, args, timeout=PIP_TIMEOUT):
        proc = subprocess.run([py, "-m", "pip"] + args,
                              capture_output=True, text=True, timeout=timeout,
                              encoding="utf-8", errors="replace",
                              creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        return proc.returncode, (proc.stdout or ""), (proc.stderr or "")

    def _download_wheel(self, project, offline_dir):
        """按 官网→清华→阿里 顺序下载 wheel 到 offline_dir。返回 (ok, detail)。"""
        py, ver = self._pip_capable_python(self._detect())
        if not py:
            return False, "未找到带 pip 的本机 Python，无法联网下载"
        base = ["download", "--no-deps", "--only-binary=:all:",
                "-d", offline_dir, project]
        # 非 3.12 的 pip 时锁定 cp312 / win_amd64；同时给 cp312 与 py3 两个 abi，
        # 以兼容 numpy/Pillow 这类 cp312 标签 wheel 与 llama_cpp 的 py3-none-win_amd64 wheel。
        plat = (["--python-version", "3.12", "--implementation", "cp",
                 "--abi", "cp312", "--abi", "py3",
                 "--platform", "win_amd64"]
                if not str(ver).startswith("3.12") else [])
        last_err = ""
        for label, url in INDEX_URLS:
            urlarg = ["--index-url", url]
            if plat:
                rc, out, err = self._run_pip(py, base + plat + urlarg)
                if rc == 0:
                    return True, "已从%s下载 %s（锁定 cp312/win_amd64）" % (label, project)
                # 平台锁失败则退回普通下载（取当前解释器可用 wheel）作兜底
                rc, out, err = self._run_pip(py, base + urlarg)
            else:
                rc, out, err = self._run_pip(py, base + urlarg)
            if rc == 0:
                return True, "已从%s下载 %s" % (label, project)
            last_err = ((err or out).strip().splitlines() or [""])[-1]
        return False, "三个镜像均下载失败：%s" % last_err

    def _stage_wheel(self, module, logs):
        """确保某模块 wheel 存在于本 Addon offline_pkgs（本地优先，缺失下载）。"""
        info = WM.WHEELS[module]
        offline_dir = self._addon_offline_dir()
        wheel_path = self._find_wheel_path(module)
        if wheel_path:
            if os.path.dirname(wheel_path) != offline_dir:
                try:
                    shutil.copy2(wheel_path, offline_dir)
                except Exception:
                    pass
            logs.append({"module": module, "project": info["project"],
                         "action": "use_local",
                         "detail": "使用本地 wheel：%s" % os.path.basename(wheel_path)})
            return True
        ok, detail = self._download_wheel(info["project"], offline_dir)
        logs.append({"module": module, "project": info["project"],
                     "action": "download" if ok else "download_failed",
                     "detail": detail})
        return ok

    def _materialize_portable(self, logs):
        """便携环境：把（含新 wheel 的）offline_pkgs 重新解压进 work/pylibs。"""
        det = self._detector()
        exe = self._portable_exe()
        if det is None or exe is None:
            logs.append({"action": "extract_pylibs",
                         "detail": "未找到便携 Python，跳过解压"})
            return
        try:
            wheel_dirs, wheels = det._collect_wheels(exe)
            ready = det._ensure_pylibs(wheel_dirs, wheels)
            logs.append({"action": "extract_pylibs",
                         "detail": "便携环境已解压 %d 个 wheel 到 work/pylibs（%s）"
                                   % (len(wheels), "成功" if ready else "失败")})
        except Exception as e:
            logs.append({"action": "extract_pylibs",
                         "detail": "便携环境解压失败：%s" % e})

    def _materialize_local(self, cand, projects, logs):
        """本机环境：离线优先安装，失败再按镜像顺序在线安装。"""
        py = cand.get("python_exe")
        if not py:
            return
        links = ["--no-index"]
        for d in self._offline_wheel_dirs():
            links += ["--find-links", d]
        rc, out, err = self._run_pip(py, ["install"] + links + projects)
        if rc == 0:
            logs.append({"action": "install_local",
                         "detail": "已在本机环境离线安装：%s" % " ".join(projects)})
            return
        for label, url in INDEX_URLS:
            rc, out, err = self._run_pip(
                py, ["install", "--index-url", url] + projects)
            if rc == 0:
                logs.append({"action": "install_online",
                             "detail": "已通过%s在线安装：%s" % (label, " ".join(projects))})
                return
        logs.append({"action": "install_failed",
                     "detail": "本机环境安装失败：%s"
                               % (((err or out).strip().splitlines() or [""])[-1])})

    def fill_missing(self, model_id=None, include_office=False):
        """一键补齐所选模型缺失的 wheel（本地优先，缺失再按镜像顺序下载）。"""
        matrix = self._build_matrix(model_id, include_office=include_office)
        logs = []
        projects = []
        for r in matrix["rows"]:
            if not r["importable"]:
                ok = self._stage_wheel(r["module"], logs)
                if ok:
                    projects.append(WM.WHEELS[r["module"]]["project"])
        # 让补齐的 wheel 在生效环境里可用
        env = self._detect()
        cand = self._effective_candidate(env)
        if projects:
            if cand and cand.get("source") == "portable":
                self._materialize_portable(logs)
            elif cand:
                self._materialize_local(cand, sorted(set(projects)), logs)
            else:
                logs.append({"action": "stage_only",
                             "detail": "无可用 Python，wheel 已放入 offline_pkgs，待环境就绪后生效"})
        # 强制重探测（便携环境据此重新解压 / 探测）
        after = self._build_matrix(model_id, include_office=include_office,
                                   force=True)
        return {"ok": len(after["missing_import"]) == 0,
                "logs": logs,
                "before": matrix,
                "after": after}

    def auto_switch(self, model_id=None, include_office=False):
        """切换模型时的自动交换：检查并按需补齐，返回该模型的最终 wheel 矩阵。"""
        return self.fill_missing(model_id, include_office=include_office)

    # ------------------------------------------------------------------
    # GPU 加速变体（llama CPU / CUDA12 动态选择 + hybrid 组装）
    # ------------------------------------------------------------------
    def _variants_root(self):
        return os.path.join(self._addon_offline_dir(), "llama_variants")

    def _variant_dir(self, kind):
        return os.path.join(self._variants_root(), kind)

    def _variant_wheel_present(self, kind):
        d = self._variant_dir(kind)
        if not os.path.isdir(d):
            return False, ""
        for n in os.listdir(d):
            if n.lower().startswith("llama_cpp_python-") and n.lower().endswith(".whl"):
                return True, n
        return False, ""

    def _redist_dir(self):
        return os.path.join(self._variant_dir("cuda12"), "redist")

    def _redist_present(self):
        """返回 (是否齐全, 缺失 DLL 列表, 已存在 DLL 列表)。"""
        d = self._redist_dir()
        have = {n.lower() for n in os.listdir(d)} if os.path.isdir(d) else set()
        need = []
        for spec in WM.CUDA_REDIST_PACKAGES.values():
            need.extend(spec["dlls"])
        need = [n for n in need if n.lower() not in have]
        exist = sorted(n for n in have if n.endswith(".dll"))
        return (len(need) == 0, need, exist)

    def get_variant_status(self, force=False):
        """只读返回 GPU 变体就绪状态（不下载、不重打包）。"""
        try:
            env = self._detect(force=force)
        except Exception as e:
            return {"ok": False, "error": str(e)}
        sel = self._effective_candidate(env) or {}
        cpu_ok, cpu_name = self._variant_wheel_present("cpu")
        cuda_ok, cuda_name = self._variant_wheel_present("cuda12")
        redist_ok, redist_missing, redist_have = self._redist_present()
        variants = env.get("variants", {}) if env else {}
        if isinstance(variants, dict):
            cuda_info = variants.get("cuda12", {}) or {}
        else:
            cuda_info = next((v for v in variants if v.get("kind") == "cuda12"), {})
        # 硬件 N 卡信息统一经宿主 Addon 读取（插件不反向 import 引擎，符合 X5）
        gpu_hw = {}
        host = self.host_addon
        if host is not None:
            try:
                if hasattr(host, "get_gpu_hardware"):
                    gpu_hw = host.get_gpu_hardware() or {}
                elif hasattr(host, "detect_gpu"):
                    gpu_hw = host.detect_gpu() or {}
            except Exception:
                gpu_hw = {}
        if not gpu_hw:
            gpu_hw = {"gpu_present": bool(sel.get("cuda_devices", 0) > 0)}
        cpu_tier = sel.get("cpu_tier") or (env or {}).get("cpu_tier") or {}
        ready = bool(sel.get("gpu_capable"))
        return {
            "ok": True,
            "llama_version": WM.LLAMA_VERSION,
            "cpu_wheel_present": cpu_ok, "cpu_wheel_file": cpu_name,
            "cuda_wheel_present": cuda_ok, "cuda_wheel_file": cuda_name,
            "redist_ok": redist_ok, "redist_missing": redist_missing,
            "redist_have": redist_have,
            "hybrid_staged": bool(cuda_info.get("hybrid")),
            "gpu_capable": ready,
            "cuda_devices": sel.get("cuda_devices", 0),
            "gpu_variant": sel.get("gpu_variant", ""),
            "cpu_tier": cpu_tier,
            "gpu_hardware": gpu_hw,
            "selected_label": sel.get("label_zh", ""),
            "all_assets_present": bool(cpu_ok and cuda_ok and redist_ok),
            "probe_error": sel.get("cuda_probe_error", ""),
        }

    def _http_download(self, url, dest, timeout=1800):
        """直接下载（跟随重定向），用于 GitHub Release 官方 wheel。"""
        req = urllib.request.Request(url, headers={"User-Agent": "PBP-Sofia-wheel-switcher"})
        tmp = dest + ".part"
        with urllib.request.urlopen(req, timeout=timeout) as r, open(tmp, "wb") as f:
            shutil.copyfileobj(r, f, length=1024 * 1024)
        os.replace(tmp, dest)
        return os.path.getsize(dest)

    def _download_llama_variant(self, kind, logs):
        """下载 CPU / CUDA12 llama wheel 到对应变体目录。"""
        ok, name = self._variant_wheel_present(kind)
        if ok:
            logs.append({"action": "llama_variant", "variant": kind,
                         "detail": "已存在 %s" % name})
            return True
        d = self._variant_dir(kind)
        os.makedirs(d, exist_ok=True)
        dest = os.path.join(d, WM.LLAMA_WHEEL_NAME)
        url = WM.LLAMA_VARIANT_URLS[kind]
        logs.append({"action": "llama_variant", "variant": kind,
                     "detail": "开始下载官方 %s wheel（约 %s，请耐心等待）…"
                               % (kind, "460MB" if kind == "cuda12" else "7MB")})
        try:
            size = self._http_download(url, dest)
            logs.append({"action": "llama_variant", "variant": kind,
                         "detail": "下载完成 %s（%.1fMB）" % (kind, size / 1048576.0)})
            return True
        except Exception as e:
            # GitHub 直链失败时，CUDA 变体退回 pip extra-index
            if kind == "cuda12":
                py, _ver = self._pip_capable_python(self._detect())
                if py:
                    tmp = os.path.join(self._addon_offline_dir(), "_dl_tmp")
                    os.makedirs(tmp, exist_ok=True)
                    rc, out, err = self._run_pip(
                        py, ["download", "--no-deps", "--only-binary=:all:", "-d", tmp,
                             "llama-cpp-python==%s" % WM.LLAMA_VERSION,
                             "--index-url", WM.LLAMA_CUDA12_EXTRA_INDEX])
                    if rc == 0:
                        for n in os.listdir(tmp):
                            if n.lower().startswith("llama_cpp_python-") and n.endswith(".whl"):
                                shutil.move(os.path.join(tmp, n), dest)
                                logs.append({"action": "llama_variant", "variant": kind,
                                             "detail": "经 pip extra-index 下载完成"})
                                return True
                    logs.append({"action": "llama_variant", "variant": kind,
                                 "detail": "直链与 pip 均失败：%s" %
                                           ((err or out).strip().splitlines() or [""])[-1]})
                    return False
            logs.append({"action": "llama_variant", "variant": kind,
                         "detail": "下载失败：%s" % e})
            return False

    def _extract_dll_from_wheel(self, wheel_path, prefix, dll_names, dest_dir, logs):
        """从 nvidia-* 数据 wheel（zip）里提取指定 DLL 到 dest_dir。"""
        os.makedirs(dest_dir, exist_ok=True)
        want = {n.lower(): n for n in dll_names}
        got = {}
        with zipfile.ZipFile(wheel_path) as z:
            for member in z.namelist():
                base = member.rsplit("/", 1)[-1]
                if base.lower() in want and prefix.strip("/") in member.replace("\\", "/"):
                    data = z.read(member)
                    real_name = want[base.lower()]
                    with open(os.path.join(dest_dir, real_name), "wb") as f:
                        f.write(data)
                    got[real_name] = len(data)
        for n in dll_names:
            if n not in got:
                logs.append({"action": "redist", "detail": "wheel 内未找到 %s" % n})
                return False
        return True

    def _download_redist(self, logs):
        """按 官网→清华→阿里 下载 nvidia cuBLAS/cudart 并提取 DLL。"""
        ok, missing, _have = self._redist_present()
        if ok:
            logs.append({"action": "redist", "detail": "cuBLAS/cudart 运行库已齐全"})
            return True
        py, _ver = self._pip_capable_python(self._detect())
        if not py:
            logs.append({"action": "redist", "detail": "未找到带 pip 的本机 Python，无法下载运行库"})
            return False
        redist_d = self._redist_dir()
        for project, spec in WM.CUDA_REDIST_PACKAGES.items():
            have = {n.lower() for n in os.listdir(redist_d)} if os.path.isdir(redist_d) else set()
            need = [n for n in spec["dlls"] if n.lower() not in have]
            if not need:
                continue
            logs.append({"action": "redist", "detail": "下载 %s（cuBLAS 约 500MB，请耐心等待）…" % project})
            proj_tmp = os.path.join(self._addon_offline_dir(), "_dl_tmp", project.replace("-", "_"))
            os.makedirs(proj_tmp, exist_ok=True)
            wheel_paths = []
            last = ""
            for label, url in INDEX_URLS:
                rc, out, err = self._run_pip(
                    py, ["download", "--no-deps", "--only-binary=:all:", "-d", proj_tmp,
                         project, "--index-url", url])
                if rc == 0:
                    wheel_paths = [os.path.join(proj_tmp, n) for n in os.listdir(proj_tmp)
                                   if n.endswith(".whl")]
                    logs.append({"action": "redist", "detail": "已从%s下载 %s" % (label, project)})
                    break
                last = ((err or out).strip().splitlines() or [""])[-1]
            if not wheel_paths:
                logs.append({"action": "redist", "detail": "%s 三个镜像均下载失败：%s" % (project, last)})
                return False
            extracted = False
            for wp in wheel_paths:
                if self._extract_dll_from_wheel(wp, spec["zip_prefix"],
                                                spec["dlls"], redist_d, logs):
                    extracted = True
                    break
            if not extracted:
                return False
        ok2, missing2, _have2 = self._redist_present()
        # 清理临时 wheel
        try:
            shutil.rmtree(os.path.join(self._addon_offline_dir(), "_dl_tmp"), ignore_errors=True)
        except Exception:
            pass
        if not ok2:
            logs.append({"action": "redist", "detail": "仍缺 DLL：%s" % ",".join(missing2)})
            return False
        logs.append({"action": "redist", "detail": "cuBLAS/cudart 已就位（cuda12/redist）"})
        return True

    def fill_gpu_variant(self, force=False):
        """一键补齐 GPU 变体：CPU/CUDA wheel + cuBLAS/cudart → 重打包 hybrid → 重探测。"""
        logs = []
        if not self._download_llama_variant("cpu", logs):
            return {"ok": False, "logs": logs, "error": "CPU 变体下载失败"}
        if not self._download_llama_variant("cuda12", logs):
            return {"ok": False, "logs": logs, "error": "CUDA 变体下载失败"}
        if not self._download_redist(logs):
            return {"ok": False, "logs": logs, "error": "cuBLAS/cudart 运行库补齐失败"}

        # 让检测器重新解压/组装 hybrid（强制）
        det = self._detector()
        if det is not None and hasattr(det, "_ensure_variants"):
            try:
                exe = self._portable_exe() or (self._effective_candidate(self._detect()) or {}).get("python_exe")
                dirs, _w = det._collect_wheels(exe)
                det._ensure_variants(dirs, force=True)
                logs.append({"action": "assemble", "detail": "已重新组装 hybrid 变体（CUDA + LLAMAFILE CPU）"})
            except Exception as e:
                logs.append({"action": "assemble", "detail": "hybrid 组装失败：%s" % e})

        status = self.get_variant_status(force=True)
        if status.get("ok") and status.get("gpu_capable"):
            logs.append({"action": "done",
                         "detail": "✅ GPU 变体就绪：枚举到 %d 个 CUDA 设备，可勾选 GPU 加速"
                                   % status.get("cuda_devices", 0)})
        elif status.get("gpu_hardware"):
            logs.append({"action": "done",
                         "detail": "⚠️ 资产已就位但实证未通过（无 N 卡？）：%s"
                                   % status.get("probe_error", "本机无 CUDA 设备")})
        return {"ok": bool(status.get("gpu_capable")), "logs": logs, "status": status}
