# -*- coding: utf-8 -*-
"""
python_env_detector.py
======================
Eternal-Sofia 的 Python 运行环境三级自动探测（企划 §2.8）+ llama_cpp 变体动态选择。

优先级（本机优先，启动快、免离线安装）：
  1. 本机 Python 3.12（%LOCALAPPDATA% 标准安装 / py 启动器）
  2. 本机 Python 3.11
  3. 本机 Anaconda / Miniconda
     —— 本机候选必须能“真正 import”要求的库（llama_cpp 做真实导入，
        顺带验证 DLL 可加载），依赖齐全才选中；
  4. 官方便携式 Python 3.12（pbp.python_runtime 底座模组）：
     首次使用时把 offline_pkgs 中的 wheel 解压到本模组 work/pylibs，
     通过 _py_bootstrap.py 在进程内注入 sys.path（便携 Python 的 ._pth 会忽略
     PYTHONPATH，故必须用引导脚本），不改写底座模组、不写注册表、不改系统 PATH；
  5. 全部不可用 -> GGUF 推理锁定，确定性报告不受影响。

llama_cpp 变体（v0.2.0 动态选择，根治 AVX2 机型无法用 GPU / 无法降级）：
  纯 CPU 版与 CUDA 版是两套不同的 llama_cpp wheel，不能解压到同一目录互相覆盖，
  故分别解压到 work/variants/cpu 与 work/variants/cuda12，按 GPU 开关注入：
    * offline_pkgs/llama_variants/cpu/   纯 CPU 官方 wheel（LLAMAFILE 运行时调度，
      AVX/AVX2 安全；作为 CUDA 变体的 CPU 后端来源）
    * offline_pkgs/llama_variants/cuda12/ 官方 cu124 wheel + redist/ 下的
      cublas64_12.dll / cublasLt64_12.dll / cudart64_12.dll
  关键事实（本机实测）：官方 cu124 wheel 自带的 ggml-cpu.dll 是 AVX-512 硬编码，
  在不支持 AVX-512 的 AVX2 机型上“能导入、能枚举 GPU，但一推理就 0xc000001d”；
  把纯 CPU 版 wheel 的 ggml-cpu.dll（LLAMAFILE 运行时调度）覆盖到 CUDA 变体，
  得到 hybrid：GPU 仍 25/25 层 offload，CPU 回退路径在 AVX2 上安全。
  本模块据此做“子进程实证探测”（真实 import + backend_init + supports_gpu_offload
  + 设备数），不再依赖 system_info 里的 'AVX512 = 1' 字符串猜测（该字符串对官方
  LLAMAFILE 构建不可靠，会误杀完全能在 AVX2 跑的 wheel）。

只做只读检测 + 向本模组自己的 work/ 目录解压 wheel，不联网、不 pip install、
不修改任何系统环境。
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import zipfile

_ADDON_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_BOOTSTRAP = os.path.join(_ADDON_ROOT, "eternal_sofia", "_py_bootstrap.py")
_WORK_DIR = os.path.join(_ADDON_ROOT, "work")
_PYLIBS_DIR = os.path.join(_WORK_DIR, "pylibs")
_STAMP_FILE = os.path.join(_WORK_DIR, "pylibs_stamp.json")
_VARIANTS_ROOT = os.path.join(_WORK_DIR, "variants")
_VARIANT_STAMP = os.path.join(_WORK_DIR, "variants_stamp.json")
_RESULT_SENTINEL = "__PBP_ENV_PROBE__"
_LLAMA_PROBE_SENTINEL = "__PBP_LLAMA_PROBE__"

# 推理必需（llama_cpp 的真实依赖：diskcache / jinja2 为 import 时硬依赖）
INFERENCE_MODULES = ["llama_cpp", "numpy", "diskcache", "jinja2", "markupsafe", "typing_extensions"]
# 文件解析 / 办公导出必需（reader + office）
OFFICE_MODULES = ["docx", "openpyxl", "pptx", "lxml", "PIL"]
ALL_MODULES = INFERENCE_MODULES + OFFICE_MODULES

# 变体名
VARIANT_CPU = "cpu"
VARIANT_CUDA12 = "cuda12"
# CUDA 变体必须随附的 cuBLAS / cuDART 运行库（redist 目录）
_CUDA_REDIST_DLLS = ("cublas64_12.dll", "cublaslt64_12.dll", "cudart64_12.dll")

# llama 变体实证探测脚本（只打印结构化结果，不做任何模型推理）
_LLAMA_PROBE_CODE = (
    "import json,sys\n"
    "res={'version':'%d.%d.%d'%sys.version_info[:3]}\n"
    "try:\n"
    "    import llama_cpp\n"
    "    res['ver']=getattr(llama_cpp,'__version__','?')\n"
    "    try:\n"
    "        llama_cpp.llama_backend_init()\n"
    "    except Exception as e:\n"
    "        res['backend_init_err']=repr(e)[:200]\n"
    "    try:\n"
    "        res['info']=llama_cpp.llama_print_system_info().decode('utf-8','ignore')\n"
    "    except Exception:\n"
    "        res['info']=''\n"
    "    try:\n"
    "        res['gpu_offload']=bool(llama_cpp.llama_supports_gpu_offload())\n"
    "    except Exception:\n"
    "        res['gpu_offload']=False\n"
    "    res['ok']=True\n"
    "except Exception as e:\n"
    "    res['ok']=False;res['error']=repr(e)[:300]\n"
    "print('" + _LLAMA_PROBE_SENTINEL + "'+json.dumps(res))\n"
)

# 依赖 spec 探测（不再用 AVX512 字符串猜 GPU；GPU 由 llama 变体实证探测决定）
_PROBE_CODE = (
    "import sys,importlib.util,json\n"
    "mods=__MODS__\n"
    "spec={m:bool(importlib.util.find_spec(m)) for m in mods}\n"
    "llama_import_ok=True;llama_err=''\n"
    "if spec.get('llama_cpp'):\n"
    "    try:\n"
    "        import llama_cpp  # noqa\n"
    "    except Exception as e:\n"
    "        llama_import_ok=False;llama_err=str(e)[:200]\n"
    "print('__SENTINEL__'+json.dumps({'version':'%d.%d.%d'%sys.version_info[:3],"
    "'spec':spec,'llama_import_ok':llama_import_ok,'llama_err':llama_err}))"
)


def _probe_script(modules):
    return (_PROBE_CODE
            .replace("__MODS__", repr(list(modules)))
            .replace("__SENTINEL__", _RESULT_SENTINEL))


def _cpu_tier():
    """本机 CPU 指令集档位（AVX/AVX2/AVX-512）。

    用 IsProcessorFeaturePresent（纯标准库 ctypes）：
      PF_AVX1_INSTRUCTIONS_AVAILABLE=10、PF_AVX2=40、PF_AVX512F=41。
    官方 llama wheel 走 LLAMAFILE 运行时调度，同一 DLL 含 AVX/AVX2/AVX512 内核，
    运行时按本机选最优；本档位仅用于 UI 展示与“下限”提示，不参与硬拦截。
    """
    tier = {"avx": False, "avx2": False, "avx512": False}
    try:
        import ctypes
        k32 = ctypes.windll.kernel32
        tier["avx"] = bool(k32.IsProcessorFeaturePresent(10))
        tier["avx2"] = bool(k32.IsProcessorFeaturePresent(40))
        tier["avx512"] = bool(k32.IsProcessorFeaturePresent(41))
    except Exception:
        pass
    return tier


def _has_nvidia_gpu():
    """轻量 NVIDIA 硬件探测（只决定要不要做重的 CUDA 变体实证探测）。"""
    try:
        creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        r = subprocess.run(["nvidia-smi", "--query-gpu=name,driver_version",
                            "--format=csv,noheader"],
                           capture_output=True, text=True, timeout=8,
                           creationflags=creationflags)
        if r.returncode == 0 and r.stdout.strip():
            return True
    except Exception:
        pass
    return False


class PythonEnvDetector:
    """三级 Python 环境探测 + llama 变体动态选择，结果缓存。"""

    def __init__(self, registry=None, addon_root=None):
        self.registry = registry
        self.addon_root = addon_root or _ADDON_ROOT
        self._cached = None
        self._cpu_tier = None
        self._variants = None  # 变体暂存结果

    # ------------------------------------------------------------------
    # 对外主接口
    # ------------------------------------------------------------------
    def detect(self, force=False):
        if self._cached is not None and not force:
            return self._cached
        self._cpu_tier = _cpu_tier()
        candidates = []

        # 先把 llama 变体（CPU / CUDA12）从 offline_pkgs 解压到 work/variants
        portable_exe, _via = self._find_portable_python()
        if portable_exe:
            wheel_dirs, _ = self._collect_wheels(portable_exe)
        else:
            wheel_dirs = [os.path.join(self.addon_root, "offline_pkgs")]
        has_nvidia = _has_nvidia_gpu()
        try:
            self._variants = self._ensure_variants(wheel_dirs, force=force)
        except Exception as e:
            self._variants = {"error": str(e)[:200]}

        # 第一级：本机 Python（3.12 -> 3.11 -> 3.13 -> Anaconda）
        for kind, label_zh, exe in self._local_candidates():
            probe = self._probe_local(exe)
            if probe is None:
                continue
            candidates.append(self._candidate(kind, label_zh, exe, probe, source="local"))

        # 第二级：官方便携式 Python 3.12（底座模组）
        portable = self._prepare_portable(portable_exe, _via, wheel_dirs)
        if portable:
            candidates.append(portable)

        # 选中：本机优先；要求推理 + 办公依赖齐全
        selected = None
        for c in candidates:
            if c["source"] == "local" and c["inference_ready"] and c["office_ready"]:
                selected = c
                break
        if selected is None:
            for c in candidates:
                if c["source"] == "local" and c["inference_ready"]:
                    selected = c
                    break
        if selected is None and portable and portable["inference_ready"]:
            selected = portable
        if selected is None and portable:
            selected = portable  # 即便依赖不全也返回，UI 可提示缺什么

        # 仅对“最终选中的解释器”做 CUDA 变体实证（重，避免对每个解释器重复加载）
        if selected is not None:
            self._apply_variant_capability(selected, has_nvidia)

        result = self._build_result(selected, candidates, portable)
        self._cached = result
        return result

    def get_status(self):
        """注册表接口：永远不抛异常。"""
        try:
            return self.detect()
        except Exception as e:  # pragma: no cover - 兜底
            return {"selected": False, "kind": "none", "error": str(e),
                    "message_zh": "❌️ Python 环境检测异常：%s" % e,
                    "message_en": "❌️ Python environment detection failed: %s" % e}

    def prepare_argv(self, script_path, script_args=None, for_inference=True):
        """把子进程命令行准备好（非推理用途；推理服务由 server_launcher 负责）。"""
        env = self.detect()
        if for_inference and not env.get("inference_ready"):
            return None, env
        info = env.get("selected_candidate") or {}
        exe = info.get("python_exe")
        if not exe:
            return None, env
        if info.get("source") == "portable":
            argv = [exe, _BOOTSTRAP, _PYLIBS_DIR, script_path] + list(script_args or [])
        else:
            argv = [exe, script_path] + list(script_args or [])
        return argv, env

    # ------------------------------------------------------------------
    # 本机候选发现
    # ------------------------------------------------------------------
    def _local_candidates(self):
        out = []
        local = os.environ.get("LOCALAPPDATA", "")
        seen = set()

        def add(kind, label, exe):
            if exe and os.path.isfile(exe) and os.path.normcase(exe) not in seen:
                seen.add(os.path.normcase(exe))
                out.append((kind, label, exe))

        for folder, ver, kind in (("Python312", "3.12", "local_py312"),
                                  ("Python311", "3.11", "local_py311"),
                                  ("Python313", "3.13", "local_py313")):
            add(kind, "本机 Python " + ver,
                os.path.join(local, "Programs", "Python", folder, "python.exe"))
        for ver, kind in (("3.12", "local_py312"), ("3.11", "local_py311")):
            add(kind, "本机 Python " + ver, self._py_launcher_path(ver))
        for root in (r"F:\anaconda3", r"D:\anaconda3", r"C:\ProgramData\anaconda3",
                     os.path.expanduser(r"~\anaconda3"), os.path.expanduser(r"~\miniconda3"),
                     r"C:\ProgramData\miniconda3"):
            add("local_anaconda", "本机 Anaconda", os.path.join(root, "python.exe"))
        return out

    @staticmethod
    def _py_launcher_path(ver):
        try:
            p = subprocess.run(["py", "-%s" % ver, "-c", "import sys;print(sys.executable)"],
                               capture_output=True, text=True, timeout=10,
                               creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            if p.returncode == 0:
                exe = p.stdout.strip().splitlines()[-1]
                if exe and os.path.isfile(exe):
                    return exe
        except Exception:
            return None
        return None

    # ------------------------------------------------------------------
    # 依赖探测（spec）
    # ------------------------------------------------------------------
    def _run_spec_probe(self, exe, code, extra_paths=None, timeout=60):
        """在目标解释器跑 spec 探测；extra_paths 经 bootstrap 注入（便携用）。"""
        try:
            if extra_paths:
                probe_file = os.path.join(_WORK_DIR, "_env_probe.py")
                os.makedirs(_WORK_DIR, exist_ok=True)
                with open(probe_file, "w", encoding="utf-8") as f:
                    f.write(code)
                argv = [exe, _BOOTSTRAP, os.pathsep.join(extra_paths), probe_file]
                proc = subprocess.run(argv, capture_output=True, text=True, timeout=timeout,
                                      creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            else:
                argv = [exe, "-c", code]
                proc = subprocess.run(argv, capture_output=True, text=True, timeout=timeout,
                                      creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        except Exception:
            return None
        return self._parse_probe(proc.stdout)

    def _probe_local(self, exe):
        """本机解释器：先 spec 依赖，再用变体兜底 CPU 推理。"""
        res = self._run_spec_probe(exe, _probe_script(ALL_MODULES), extra_paths=None,
                                   timeout=45)
        if res is None:
            return None
        # 已安装 llama_cpp 无法加载时，尝试用自带 CPU 变体（注入 work/variants/cpu）
        cpu_variant_dir = None
        if not res["inference_ready"] and self._variant_dir(VARIANT_CPU):
            lp = self._llama_probe(exe, self._variant_dir(VARIANT_CPU), None, False)
            if lp.get("ok") and self._deps_present_for_variant(exe):
                res["inference_ready"] = True
                res["llama_err"] = ""
                cpu_variant_dir = self._variant_dir(VARIANT_CPU)
        res["cpu_variant_dir"] = cpu_variant_dir
        res["cuda_variant_dir"] = None
        res["gpu_capable"] = False
        res["cuda_devices"] = 0
        return res

    def _probe_portable(self, exe):
        """便携解释器：经 bootstrap 注入 pylibs 后 spec 探测。"""
        return self._run_spec_probe(exe, _probe_script(ALL_MODULES),
                                    extra_paths=[_PYLIBS_DIR], timeout=60)

    def _deps_present_for_variant(self, exe):
        """本机解释器注入变体时，其余推理依赖（numpy 等）仍须在 site-packages 中。"""
        code = _probe_script([m for m in INFERENCE_MODULES if m != "llama_cpp"])
        try:
            proc = subprocess.run([exe, "-c", code], capture_output=True, text=True,
                                  timeout=30,
                                  creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            r = self._parse_probe(proc.stdout)
            return bool(r and r["inference_ready"])
        except Exception:
            return False

    @staticmethod
    def _parse_probe(stdout, stderr=""):
        for line in (stdout or "").splitlines():
            if line.startswith(_RESULT_SENTINEL):
                try:
                    data = json.loads(line[len(_RESULT_SENTINEL):])
                    spec = data.get("spec", {})
                    missing = [m for m in ALL_MODULES if not spec.get(m)]
                    inf_ok = all(spec.get(m) for m in INFERENCE_MODULES)
                    if spec.get("llama_cpp") and not data.get("llama_import_ok", True):
                        inf_ok = False
                        if "llama_cpp" not in missing:
                            missing.append("llama_cpp(DLL加载失败)")
                    off_ok = all(spec.get(m) for m in OFFICE_MODULES)
                    return {
                        "version": data.get("version", "?"), "missing": missing,
                        "inference_ready": inf_ok, "office_ready": off_ok,
                        "llama_err": data.get("llama_err", ""),
                        "sys_info": "", "gpu_capable": False,
                        "build_avx512": False, "build_avx2": False,
                        "cpu_avx512": False, "avx_incompatible": False,
                        "stderr": (stderr or "")[-200:]}
                except Exception:
                    return None
        return None

    @staticmethod
    def _candidate(kind, label_zh, exe, probe, source):
        label_en = {"local_py312": "Local Python 3.12",
                    "local_py311": "Local Python 3.11",
                    "local_py313": "Local Python 3.13",
                    "local_anaconda": "Local Anaconda"}.get(kind, kind)
        return {
            "kind": kind, "source": source,
            "label_zh": label_zh,
            "label_en": label_en,
            "python_exe": exe,
            "python_version": probe["version"],
            "inference_ready": probe["inference_ready"],
            "office_ready": probe["office_ready"],
            "missing": probe["missing"],
            "llama_err": probe.get("llama_err", ""),
            "gpu_capable": probe.get("gpu_capable", False),
            "cuda_devices": probe.get("cuda_devices", 0),
            "cpu_variant_dir": probe.get("cpu_variant_dir"),
            "cuda_variant_dir": probe.get("cuda_variant_dir"),
            "gpu_variant": probe.get("gpu_variant", ""),
            "cpu_tier": _cpu_tier(),
            "build_avx512": False,
            "cpu_avx512": False,
            "avx_incompatible": False,
        }

    # ------------------------------------------------------------------
    # llama 变体（CPU / CUDA12）发现与暂存
    # ------------------------------------------------------------------
    def _variant_dir(self, name):
        if isinstance(self._variants, dict):
            v = self._variants.get(name)
            if isinstance(v, dict):
                d = v.get("dir")
                if d and os.path.isdir(os.path.join(d, "llama_cpp")):
                    return d
        return None

    def _discover_variant_sources(self, wheel_dirs):
        """在 offline_pkgs/llama_variants/{cpu,cuda12} 下找变体源。

        返回 {'cpu': wheel路径, 'cuda12': {'wheel':..., 'redist':[dll路径]}}
        """
        sources = {}
        for d in wheel_dirs:
            vroot = os.path.join(d, "llama_variants")
            if not os.path.isdir(vroot):
                continue
            cpu_dir = os.path.join(vroot, VARIANT_CPU)
            if VARIANT_CPU not in sources and os.path.isdir(cpu_dir):
                for name in sorted(os.listdir(cpu_dir)):
                    if name.lower().endswith(".whl"):
                        sources[VARIANT_CPU] = os.path.join(cpu_dir, name)
                        break
            cu_dir = os.path.join(vroot, VARIANT_CUDA12)
            if VARIANT_CUDA12 not in sources and os.path.isdir(cu_dir):
                wheel = None
                for name in sorted(os.listdir(cu_dir)):
                    if name.lower().endswith(".whl"):
                        wheel = os.path.join(cu_dir, name)
                        break
                redist = []
                rdir = os.path.join(cu_dir, "redist")
                if os.path.isdir(rdir):
                    for name in sorted(os.listdir(rdir)):
                        if name.lower().endswith(".dll"):
                            redist.append(os.path.join(rdir, name))
                if wheel:
                    sources[VARIANT_CUDA12] = {"wheel": wheel, "redist": redist}
        return sources

    @staticmethod
    def _extract_llama_package(wheel, target_dir):
        """只把 wheel 里的 llama_cpp 包（含 lib/ DLL）解压到 target_dir。"""
        os.makedirs(target_dir, exist_ok=True)
        with zipfile.ZipFile(wheel) as z:
            for n in z.namelist():
                if n.endswith("/"):
                    continue
                top = n.split("/")[0]
                if top.startswith("llama_cpp"):
                    z.extract(n, target_dir)

    def _ensure_variants(self, wheel_dirs, force=False):
        """把 CPU / CUDA12 变体解压到 work/variants，并组装 CUDA hybrid。"""
        sources = self._discover_variant_sources(wheel_dirs)
        result = {}

        # --- CPU 变体 ---
        cpu_wheel = sources.get(VARIANT_CPU)
        cpu_dir = os.path.join(_VARIANTS_ROOT, VARIANT_CPU)
        if cpu_wheel:
            sig = {"wheel": os.path.basename(cpu_wheel),
                   "size": os.path.getsize(cpu_wheel),
                   "mtime": int(os.path.getmtime(cpu_wheel))}
            need = force
            if not need:
                need = not os.path.isdir(os.path.join(cpu_dir, "llama_cpp", "lib"))
            if not need:
                need = self._variant_sig(VARIANT_CPU) != sig
            if need:
                self._extract_llama_package(cpu_wheel, cpu_dir)
                self._deploy_vc_runtime(os.path.join(cpu_dir, "llama_cpp", "lib"))
                self._write_variant_sig(VARIANT_CPU, sig)
            result[VARIANT_CPU] = {"dir": cpu_dir, "wheel": os.path.basename(cpu_wheel),
                                   "sig": sig}

        # --- CUDA12 变体（hybrid：cu124 wheel + redist + 用 CPU 版 ggml-cpu 覆盖）---
        cu = sources.get(VARIANT_CUDA12)
        cu_dir = os.path.join(_VARIANTS_ROOT, VARIANT_CUDA12)
        if cu and cu.get("wheel"):
            redist = cu.get("redist", [])
            have_redist = {os.path.basename(p).lower() for p in redist}
            redist_ok = all(d.lower() in have_redist for d in _CUDA_REDIST_DLLS)
            redist_sig = [{"name": os.path.basename(p),
                           "size": os.path.getsize(p)}
                          for p in redist
                          if os.path.basename(p).lower() in _CUDA_REDIST_DLLS]
            sig = {"wheel": os.path.basename(cu["wheel"]),
                   "size": os.path.getsize(cu["wheel"]),
                   "mtime": int(os.path.getmtime(cu["wheel"])),
                   "redist": sorted(redist_sig, key=lambda x: x["name"]),
                   "cpu_ggml": bool(cpu_wheel)}
            need = force or not os.path.isdir(os.path.join(cu_dir, "llama_cpp", "lib"))
            if not need:
                need = self._variant_sig(VARIANT_CUDA12) != sig
            if need:
                # 清掉旧目录，避免残留不同变体的 DLL
                if os.path.isdir(cu_dir):
                    import shutil
                    shutil.rmtree(cu_dir, ignore_errors=True)
                self._extract_llama_package(cu["wheel"], cu_dir)
                lib_dir = os.path.join(cu_dir, "llama_cpp", "lib")
                # 放入 cuBLAS / cuDART 运行库
                for dll in redist:
                    if os.path.basename(dll).lower() in _CUDA_REDIST_DLLS:
                        import shutil
                        shutil.copy2(dll, os.path.join(lib_dir, os.path.basename(dll)))
                # hybrid：用纯 CPU 版（LLAMAFILE 运行时调度）的 ggml-cpu 覆盖
                # AVX-512 硬编码的 ggml-cpu，保证 AVX2 机型 CPU 回退路径不崩
                cpu_ggml = os.path.join(cpu_dir, "llama_cpp", "lib", "ggml-cpu.dll")
                hybrid = False
                if os.path.isfile(cpu_ggml):
                    import shutil
                    shutil.copy2(cpu_ggml, os.path.join(lib_dir, "ggml-cpu.dll"))
                    hybrid = True
                self._deploy_vc_runtime(lib_dir)
                self._write_variant_sig(VARIANT_CUDA12, sig)
            else:
                hybrid = os.path.isfile(os.path.join(
                    cu_dir, "llama_cpp", "lib", "ggml-cpu.dll"))
            result[VARIANT_CUDA12] = {
                "dir": cu_dir, "wheel": os.path.basename(cu["wheel"]),
                "redist_ok": redist_ok, "hybrid": hybrid,
                "missing_redist": [d for d in _CUDA_REDIST_DLLS
                                   if d not in have_redist],
                "sig": sig}
        # 无论本次是新解压还是戳记命中，都把随包 VC++ 运行库补齐到两变体 lib
        # （戳记命中分支上面直接跳过解压，旧版会漏 vcomp140.dll）。
        self._deploy_runtime_sweep()
        return result

    def _variant_sig(self, name):
        try:
            with open(_VARIANT_STAMP, encoding="utf-8") as f:
                return json.load(f).get(name)
        except Exception:
            return None

    def _write_variant_sig(self, name, sig):
        data = {}
        try:
            with open(_VARIANT_STAMP, encoding="utf-8") as f:
                data = json.load(f)
        except Exception:
            data = {}
        data[name] = sig
        os.makedirs(_WORK_DIR, exist_ok=True)
        with open(_VARIANT_STAMP, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)

    # ------------------------------------------------------------------
    # llama 变体实证探测（子进程真实 import / backend_init / GPU 枚举）
    # ------------------------------------------------------------------
    def _llama_probe(self, exe, variant_dir, common_pylibs, portable, timeout=120):
        """在目标解释器中实证某变体。

        variant_dir  : work/variants/cpu 或 cuda12（None=用解释器已装 llama）
        common_pylibs: 便携环境的 work/pylibs（公共依赖）
        返回 {ok, ver, info, gpu_offload, cuda_devices, error}
        """
        probe_file = os.path.join(_WORK_DIR, "_llama_probe.py")
        os.makedirs(_WORK_DIR, exist_ok=True)
        with open(probe_file, "w", encoding="utf-8") as f:
            f.write(_LLAMA_PROBE_CODE)
        paths = []
        if variant_dir:
            paths.append(variant_dir)
        if common_pylibs and os.path.isdir(common_pylibs):
            paths.append(common_pylibs)
        try:
            if paths:
                argv = [exe, _BOOTSTRAP, os.pathsep.join(paths), probe_file]
            else:
                argv = [exe, probe_file]
            proc = subprocess.run(argv, capture_output=True, text=True, timeout=timeout,
                                  creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            out, err = proc.stdout or "", proc.stderr or ""
        except subprocess.TimeoutExpired:
            return {"ok": False, "gpu_offload": False, "cuda_devices": 0,
                    "error": "llama 变体探测超时"}
        except Exception as e:
            return {"ok": False, "gpu_offload": False, "cuda_devices": 0,
                    "error": str(e)[:200]}
        res = {"ok": False, "gpu_offload": False, "cuda_devices": 0, "error": ""}
        for line in out.splitlines():
            if line.startswith(_LLAMA_PROBE_SENTINEL):
                try:
                    res.update(json.loads(line[len(_LLAMA_PROBE_SENTINEL):]))
                except Exception:
                    pass
        # 从 stderr 数真实枚举到的 CUDA 设备数
        m = re.search(r"found\s+(\d+)\s+CUDA devices", err)
        if m:
            res["cuda_devices"] = int(m.group(1))
        res["stderr_tail"] = err[-300:]
        return res

    def _apply_variant_capability(self, selected, has_nvidia):
        """对选中解释器做 CPU/CUDA 变体实证，写入 cuda_variant_dir / gpu_capable。"""
        exe = selected.get("python_exe")
        portable = selected.get("source") == "portable"
        common = _PYLIBS_DIR if portable else None
        # CPU 变体实证（选中环境若已装可用 llama，CPU 基线即就绪）
        if not selected.get("inference_ready"):
            cpu_dir = self._variant_dir(VARIANT_CPU)
            if cpu_dir:
                lp = self._llama_probe(exe, cpu_dir, common, portable)
                if lp.get("ok"):
                    selected["inference_ready"] = True
                    selected["cpu_variant_dir"] = cpu_dir
                    selected["llama_err"] = ""
        # CUDA 变体实证：有 N 卡才做重探测
        cu_dir = self._variant_dir(VARIANT_CUDA12)
        cu_meta = (self._variants or {}).get(VARIANT_CUDA12) if isinstance(
            self._variants, dict) else None
        if cu_dir and has_nvidia and cu_meta and cu_meta.get("hybrid"):
            gp = self._llama_probe(exe, cu_dir, common, portable)
            if gp.get("ok") and gp.get("gpu_offload") and gp.get("cuda_devices", 0) >= 1:
                selected["cuda_variant_dir"] = cu_dir
                selected["gpu_capable"] = True
                selected["cuda_devices"] = gp.get("cuda_devices", 0)
                selected["gpu_variant"] = VARIANT_CUDA12
                selected["gpu_sys_info"] = gp.get("info", "")
            else:
                selected["cuda_probe_error"] = gp.get("error") or gp.get(
                    "stderr_tail", "")[:200]

    # ------------------------------------------------------------------
    # 便携 Python（底座模组）
    # ------------------------------------------------------------------
    def _find_portable_python(self):
        """先经注册表拿，失败再在模组内/父目录里做文件系统防呆搜索。"""
        exe = None
        if self.registry is not None:
            try:
                p = self.registry.call("pbp.addons.python_runtime.get_python_path")
                if isinstance(p, str) and os.path.isfile(p):
                    exe = p
            except Exception:
                exe = None
        if exe:
            return exe, True
        roots = []
        cur = self.addon_root
        for _ in range(5):
            roots.append(cur)
            roots.append(os.path.join(cur, "addons"))
            parent = os.path.dirname(cur)
            if parent == cur:
                break
            cur = parent
        for root in roots:
            if not os.path.isdir(root):
                continue
            try:
                for name in os.listdir(root):
                    low = name.lower()
                    if not (low.startswith("pbp_python_module_addon")
                            or low.startswith("pbp.python_runtime")):
                        continue
                    cand = os.path.join(root, name,
                                        "python-3.12.0-embed-amd64", "python.exe")
                    if os.path.isfile(cand):
                        return cand, False
            except OSError:
                continue
        return None, False

    def _prepare_portable(self, exe, via_registry, wheel_dirs):
        if not exe:
            return None
        if not wheel_dirs:
            wheel_dirs, _ = self._collect_wheels(exe)
        wheels = []
        for d in wheel_dirs:
            for name in os.listdir(d):
                if name.lower().endswith(".whl"):
                    wheels.append(os.path.join(d, name))
        seen, uniq = set(), []
        for w in sorted(wheels):
            key = os.path.basename(w).lower()
            if key not in seen:
                seen.add(key)
                uniq.append(w)
        wheels = uniq
        ready = False
        prep_error = ""
        try:
            ready = self._ensure_pylibs(wheel_dirs, wheels)
        except Exception as e:
            prep_error = str(e)[:200]
        probe = None
        if ready:
            probe = self._probe_portable(exe)
        candidate = {
            "kind": "portable", "source": "portable",
            "label_zh": "官方便携式 Python 3.12",
            "label_en": "Official portable Python 3.12",
            "python_exe": exe,
            "python_version": "3.12",
            "inference_ready": False, "office_ready": False,
            "missing": list(ALL_MODULES),
            "gpu_capable": False, "cuda_devices": 0,
            # 关键修复：便携 Python 候选必须带上 CPU 变体目录，否则 _build_inference_argv
            # 只注入 pylibs（其顶层完整 wheel 带 CUDA），无 N 卡白板机 import llama_cpp
            # 落到带 CUDA 的旧版 -> llama_backend_init access violation。variants/cpu 是纯 CPU wheel。
            "cpu_variant_dir": (self._variant_dir(VARIANT_CPU)
                                 if os.path.isdir(os.path.join(self._variant_dir(VARIANT_CPU), "llama_cpp"))
                                 else None),
            "cuda_variant_dir": None,
            "gpu_variant": "",
            "build_avx512": False, "cpu_avx512": False,
            "avx_incompatible": False,
            "via_registry": via_registry,
            "pylibs_dir": _PYLIBS_DIR,
            "wheels_found": [os.path.basename(w) for w in wheels],
            "prepare_error": prep_error,
        }
        if probe is not None:
            candidate.update({
                "python_version": probe["version"],
                "inference_ready": probe["inference_ready"],
                "office_ready": probe["office_ready"],
                "missing": probe["missing"],
                "llama_err": probe.get("llama_err", ""),
                "gpu_capable": False,
                "cpu_avx512": False,
                "avx_incompatible": False,
            })
        elif ready:
            candidate["prepare_error"] = "pylibs 已解压但探测失败"
        return candidate

    def _collect_wheels(self, portable_exe):
        """汇总本模组 offline_pkgs 与底座模组 offline_pkgs 中的全部 wheel。"""
        dirs = [os.path.join(self.addon_root, "offline_pkgs")]
        if portable_exe:
            runtime_root = os.path.dirname(os.path.dirname(portable_exe))
            dirs.append(os.path.join(runtime_root, "offline_pkgs"))
        dirs = [d for d in dirs if os.path.isdir(d)]
        wheels = []
        for d in dirs:
            for name in os.listdir(d):
                if name.lower().endswith(".whl"):
                    wheels.append(os.path.join(d, name))
        seen, uniq = set(), []
        for w in sorted(wheels):
            key = os.path.basename(w).lower()
            if key not in seen:
                seen.add(key)
                uniq.append(w)
        return dirs, uniq

    # 干净白板机（未装 VC++ 2015-2022 redist）缺的全套 MSVC 运行库。
    # 递归 PE 导入实测（见 work/_pe_imports.py）：
    #   * ggml-base.dll / ggml-cpu.dll 隐式依赖 vcomp140.dll（OpenMP，旧版漏打包 -> WinError 126）
    #   * 全部 llama/ggml DLL 隐式依赖 msvcp140.dll / vcruntime140.dll / vcruntime140_1.dll
    # 其余 msvcp140_* / concrt140 为同套 redist 组件，一并随包以彻底兜底，
    # 使任何 Win10+ 干净机器无需系统安装 VC++ redist 即可 import llama_cpp。
    _VC_RUNTIME_FILES = (
        "msvcp140.dll", "msvcp140_1.dll", "msvcp140_2.dll",
        "msvcp140_atomic_wait.dll", "msvcp140_codecvt_ids.dll",
        "vcruntime140.dll", "vcruntime140_1.dll",
        "concrt140.dll", "vcomp140.dll",
    )

    def _vc_runtime_src_dir(self):
        return os.path.join(self.addon_root, "offline_pkgs", "_vc_runtime")

    def _deploy_vc_runtime(self, lib_dir):
        """把随包 VC++ 运行库拷贝到某个放 llama/ggml DLL 的目录（覆盖式）。

        覆盖式（按文件大小判定是否需要重拷）而不是“目标存在即跳过”，
        保证旧版只放了 3 个 DLL 的残留目录也能补齐 vcomp140.dll 等新增项。
        返回拷入的文件数。
        """
        src = self._vc_runtime_src_dir()
        if not os.path.isdir(lib_dir) or not os.path.isdir(src):
            return 0
        import shutil
        n = 0
        for name in self._VC_RUNTIME_FILES:
            s = os.path.join(src, name)
            if not os.path.isfile(s):
                continue
            d = os.path.join(lib_dir, name)
            try:
                if (not os.path.isfile(d)
                        or os.path.getsize(s) != os.path.getsize(d)):
                    shutil.copy2(s, d)
                n += 1
            except Exception:
                pass
        return n

    def _llama_lib_targets(self):
        """枚举 work/ 下所有实际加载 llama/ggml DLL 的目录（含主包 bin/lib 与两变体 lib）。

        ctypes 加载器（_ctypes_extensions.py）以 base_path（llama_cpp/lib）调用
        os.add_dll_directory，并以全路径 LoadLibrary；Windows 会先在被加载 DLL
        自身所在目录解析其隐式依赖，因此 VC 运行库必须落在每个实际加载点，
        而不是只落在主包 lib。
        """
        targets = []
        # 主公共 pylibs：llama_cpp/lib（默认加载点）与 bin（wheel 另一套完整 DLL）
        for sub in (os.path.join("llama_cpp", "lib"), "bin"):
            d = os.path.join(_PYLIBS_DIR, sub)
            if os.path.isdir(d) and any(
                    f.lower().endswith(".dll") for f in os.listdir(d)):
                targets.append(d)
        # 变体：cpu 与 cuda12 各自的 llama_cpp/lib
        for v in (VARIANT_CPU, VARIANT_CUDA12):
            d = os.path.join(_VARIANTS_ROOT, v, "llama_cpp", "lib")
            if os.path.isdir(d) and any(
                    f.lower().endswith(".dll") for f in os.listdir(d)):
                targets.append(d)
        return targets

    def _deploy_runtime_sweep(self):
        """无论 wheel 戳记是否命中，把随包 VC++ 运行库补齐到所有 llama DLL 目录。

        这样即使旧 work/ 已解压（戳记短路、不再重解压），新运行库也能落到位，
        无需用户手动删除 work/。
        """
        try:
            for d in self._llama_lib_targets():
                self._deploy_vc_runtime(d)
        except Exception:
            pass

    def _ensure_pylibs(self, wheel_dirs, wheels):
        """把公共依赖 wheel 解压到 work/pylibs；以 wheel 清单为戳，变更才重解压。

        随包 VC++ 运行库（含 vcomp140.dll）不参与 wheel 戳记——每次检测都通过
        _deploy_runtime_sweep() 无条件补齐到所有 llama DLL 目录，避免旧 work 缓存
        因 wheel 未变而短路、新运行库落不下去。
        """
        os.makedirs(_PYLIBS_DIR, exist_ok=True)
        stamp = sorted(
            ({"name": os.path.basename(w),
              "size": os.path.getsize(w),
              "mtime": int(os.path.getmtime(w))} for w in wheels),
            key=lambda x: x["name"])
        if os.path.isfile(_STAMP_FILE):
            try:
                with open(_STAMP_FILE, encoding="utf-8") as f:
                    if (json.load(f) == stamp
                            and os.path.isdir(os.path.join(_PYLIBS_DIR, "llama_cpp"))):
                        self._deploy_runtime_sweep()
                        return True
            except Exception:
                pass
        if not wheels:
            return False
        for w in wheels:
            try:
                with zipfile.ZipFile(w) as z:
                    z.extractall(_PYLIBS_DIR)
            except Exception as e:
                raise RuntimeError("解压 wheel 失败 %s：%s" % (os.path.basename(w), e))
        self._deploy_runtime_sweep()
        with open(_STAMP_FILE, "w", encoding="utf-8") as f:
            json.dump(stamp, f, ensure_ascii=False)
        return True

    # ------------------------------------------------------------------
    # 结果组装（含规定文案）
    # ------------------------------------------------------------------
    def _build_result(self, selected, candidates, portable):
        if selected is not None and selected["inference_ready"]:
            if selected["source"] == "portable":
                kind = "portable"
                msg_zh = "🛡️本机 Python 环境不支持，已使用官方便携式 Python312 环境"
                msg_en = ("🛡️ Local Python is unsupported; the official portable "
                          "Python 3.12 environment is now in use.")
            else:
                kind = selected["kind"]
                ver = selected["python_version"]
                short = ".".join(ver.split(".")[:2])
                if kind == "local_anaconda":
                    label_zh = "本机 Anaconda Python %s" % short
                    label_en = "Local Anaconda Python %s" % short
                else:
                    label_zh = "本机 Python %s" % short
                    label_en = "Local Python %s" % short
                msg_zh = "🟢 %s — 已就绪" % label_zh
                msg_en = "🟢 %s — Ready" % label_en
            selected_info = dict(selected)
            return {
                "selected": True, "kind": kind, "source": selected["source"],
                "python_exe": selected["python_exe"],
                "python_version": selected["python_version"],
                "label_zh": selected["label_zh"], "label_en": selected["label_en"],
                "inference_ready": True,
                "office_ready": selected["office_ready"],
                "gpu_capable": bool(selected.get("gpu_capable")),
                "cpu_tier": self._cpu_tier,
                "variants": self._public_variants(),
                "message_zh": msg_zh, "message_en": msg_en,
                "candidates": candidates,
                "selected_candidate": selected_info,
                "runtime_addon_found": portable is not None,
            }
        msg_zh = "❌️本机 Python 环境不支持，未检测到官方便携式 Python312 环境，GGUF 推理不可用"
        msg_en = ("❌️ Local Python is unsupported and no official portable Python 3.12 "
                  "environment was detected; GGUF inference is unavailable.")
        return {
            "selected": False, "kind": "none", "source": None,
            "python_exe": None, "python_version": "",
            "label_zh": "", "label_en": "",
            "inference_ready": False,
            "office_ready": any(c["office_ready"] for c in candidates),
            "gpu_capable": False,
            "cpu_tier": self._cpu_tier,
            "variants": self._public_variants(),
            "message_zh": msg_zh, "message_en": msg_en,
            "candidates": candidates,
            "selected_candidate": None,
            "runtime_addon_found": portable is not None,
        }

    def _public_variants(self):
        """对外暴露的变体状态（不包含内部路径细节之外的敏感信息）。"""
        out = {}
        if isinstance(self._variants, dict):
            for name, meta in self._variants.items():
                if isinstance(meta, dict):
                    out[name] = {k: v for k, v in meta.items() if k != "sig"}
        return out
