# -*- coding: utf-8 -*-
"""
server_launcher.py
==================
拉起 / 停止 llama-cpp-python 推理子进程（127.0.0.1:5010），并做健康检查。

v2.1 起：
* 解释器由 python_env_detector 三级探测选出（本机 Py312/Py311/Anaconda 优先，
  依赖齐全才用；否则联动 pbp.python_runtime 底座模组的官方便携 Python 3.12，
  经 _py_bootstrap.py 进程内注入离线 wheel 解压目录）；
* GPU 开关由 gpu_detector 决定：仅检测到 NVIDIA 且 CUDA>=12 时允许
  n_gpu_layers=-1；其余一律 0（纯 CPU）；
* 双重 GPU 容错：llm_server 内部先做一次 CUDA->CPU 重试；若进程仍直接退出
  且日志含 GPU 错误，启动器再用 CPU 整体重启一次；
* 启动前探测 llama_cpp 是否可用，缺失则返回明确提示，绝不抛异常炸主程序；
* 只绑定 127.0.0.1；禁用 Addon / 切换模型时终止进程树并确认端口释放。
"""
from __future__ import annotations

import os
import socket
import subprocess
import sys
import time

from . import sandbox
from .gpu_detector import GpuDetector
from .python_env_detector import PythonEnvDetector, _BOOTSTRAP, _PYLIBS_DIR
from .client import LocalLLMClient

_ADDON_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SERVER_SCRIPT = os.path.join(_ADDON_ROOT, "eternal_sofia", "llm_server.py")
LOG_DIR = os.path.join(_ADDON_ROOT, "work")
_GPU_ERROR_MARKERS = ("gpu_load_failed", "cuda", "ggml-cuda", "gpu error",
                      "failed to load", "out of memory", "vram",
                      "0xc000001d", "illegal instruction", "-1073741795")
_CPU_INCOMPAT_MARKERS = ("cpu_incompatible", "0xc000001d", "illegal instruction",
                         "-1073741795")


class ServerLauncher:
    def __init__(self, registry=None, host="127.0.0.1", port=5010,
                 addon_root=None, env_detector=None, gpu_detector=None):
        self.registry = registry
        self.host = host
        self.port = port
        self.addon_root = addon_root or _ADDON_ROOT
        self.proc = None
        self.current_model = None
        self.mode = None  # "llm" | "mock"
        self.gpu_enabled_pref = False
        self.actual_device = "cpu"
        self.log_path = os.path.join(LOG_DIR, "llm_server.log")
        self._client = LocalLLMClient(host, port, timeout=180)
        self.env_detector = env_detector or PythonEnvDetector(registry, self.addon_root)
        self.gpu_detector = gpu_detector or GpuDetector()

    # ---------- 环境探测 ----------
    def environment(self):
        """聚合 Python 环境与 GPU 状态（兼容旧字段 python_exe/python_source）。

        GPU 状态使用“硬件 × 当前环境”的有效状态：有 N 卡但当前解释器没有
        兼容的 CUDA wheel 时，GPU 仍锁定为 CPU。
        """
        env = self.env_detector.detect()
        sel = env.get("selected_candidate") or {}
        gpu = self.gpu_detector.effective_status(env)
        return {
            "python_exe": env.get("python_exe"),
            "python_source": env.get("kind"),
            "python_version": env.get("python_version"),
            "llama_cpp_available": bool(env.get("inference_ready")),
            "office_ready": bool(env.get("office_ready")),
            "env_message_zh": env.get("message_zh", ""),
            "env_message_en": env.get("message_en", ""),
            "env": env,
            "gpu": gpu,
            "gpu_hardware": self.gpu_detector.get_status(),
            "gpu_enabled_pref": self.gpu_enabled_pref,
            "error": "" if env.get("inference_ready") else "；".join(
                c.get("kind", "") + " 缺:" + ",".join(c.get("missing", []))
                for c in env.get("candidates", []) if c.get("missing"))[:300],
        }

    def is_port_in_use(self):
        """端口是否被占用（以操作系统 LISTENING 表为唯一权威依据）。

        用 netstat/lsof 直接读 LISTENING 表：不建立连接、不受 backlog 影响，
        也能识别“只 listen 不 accept”的孤儿进程（它仍处于 LISTEN 状态）。

        注意：不能再用 connect_ex 的 10035(WSAEWOULDBLOCK) 判定占用——
        在带超时（非阻塞）的 socket 上，Windows 对**空闲端口**同样会先返回
        10035（连接进行中，RST 尚未到达），会把空闲端口误判成被占用，导致
        stop() 永远等不到端口释放、页面关闭卸载被误判失败。只有 0（确实建立了
        连接）才代表有服务，且仅作为 netstat 完全不可用时的兜底。
        """
        try:
            return bool(self._listening_pids())
        except Exception:
            pass
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(0.4)
            rc = s.connect_ex((self.host, self.port))
            s.close()
            # 只认 0 = 真正建立了连接；10035 对空闲端口也会出现，不可当作占用。
            return rc == 0
        except Exception:
            return False

    def _listening_pids(self):
        """返回本机当前占用本端口（LISTENING）的 PID 列表（排除自身）。

        仅做读取，不依赖第三方库。Windows 用 netstat，POSIX 用 lsof/fuser。
        注意：中文 Windows 下 netstat 输出含本地编码（GBK），这里一律按
        字节读取再宽松解码（地址/状态/PID 均为 ASCII，足够解析），避免
        text=True 按 UTF-8 解码失败导致拿不到输出、孤儿清理静默失效。
        同时按列精确匹配端口，避免把 50100 误判为 5010。
        """
        pids = set()
        try:
            if sys.platform == "win32":
                r = subprocess.run(
                    ["netstat", "-ano", "-p", "tcp"],
                    capture_output=True,
                    creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
                raw = r.stdout or b""
                try:
                    text = raw.decode("utf-8")
                except Exception:
                    text = raw.decode("latin-1", errors="ignore")
                for line in text.splitlines():
                    if "LISTENING" not in line:
                        continue
                    parts = line.split()
                    if len(parts) < 5:
                        continue
                    local = parts[1]
                    if ":" not in local:
                        continue
                    host, port_s = local.rsplit(":", 1)
                    if port_s != str(self.port):
                        continue
                    host = host.strip("[]").lower()
                    if host not in ("127.0.0.1", "0.0.0.0", "::1", "*"):
                        continue
                    try:
                        pids.add(int(parts[-1]))
                    except Exception:
                        pass
            else:
                try:
                    r = subprocess.run(["lsof", "-t", "-iTCP:%d" % self.port,
                                        "-sTCP:LISTEN"],
                                       capture_output=True)
                    text = (r.stdout or b"").decode("latin-1", errors="ignore")
                    for tok in text.split():
                        if tok.strip().isdigit():
                            pids.add(int(tok))
                except Exception:
                    pass
        except Exception:
            return []
        return [p for p in pids if p != os.getpid()]

    @staticmethod
    def _kill_tree(pid):
        """终止一个进程及其子进程（Windows 用 /T /F；POSIX 用进程组）。"""
        try:
            if sys.platform == "win32":
                subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"],
                               capture_output=True,
                               creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            else:
                import signal
                os.killpg(os.getpgid(pid), signal.SIGTERM)
        except Exception:
            try:
                os.kill(pid, getattr(__import__("signal"), "SIGKILL", 9))
            except Exception:
                pass

    def cleanup_orphan(self):
        """v2.4.1 生命周期：启动时清理上一次会话残留、占用本端口的推理子进程。

        上一次主程序被强杀（断电/任务管理器/关窗）时，推理子进程可能变成
        孤儿，新会话误判为“模型已在后台加载”。这里在 on_load 阶段主动回收，
        保证模型只在用户点击“加载模型”后才运行。
        """
        try:
            if self.proc is not None:
                return {"ok": True, "cleaned": False}
            if not self.is_port_in_use():
                return {"ok": True, "cleaned": False}
            pids = self._listening_pids()
            for pid in pids:
                self._kill_tree(pid)
            for _ in range(24):
                if not self.is_port_in_use():
                    break
                time.sleep(0.25)
            return {"ok": True, "cleaned": True, "pids": pids}
        except Exception as e:
            return {"ok": True, "cleaned": False, "error": str(e)}

    # ---------- 生命周期 ----------
    def start(self, model_meta, gpu_enabled=None, wait_seconds=90):
        """启动真实推理服务。model_meta 来自 ModelManager。"""
        if self.host not in ("127.0.0.1", "localhost", "::1"):
            return {"ok": False, "error": "只允许绑定本机地址"}

        env_info = self.env_detector.detect()
        if gpu_enabled is not None:
            self.gpu_enabled_pref = bool(gpu_enabled)
        # 硬件 × 当前环境综合判定：没有兼容 CUDA wheel 时强制 0
        gpu_eff = self.gpu_detector.effective_status(env_info)
        gpu_layers = (-1 if (self.gpu_enabled_pref and gpu_eff.get("available"))
                      else 0)

        # 已在运行同一模型且 GPU 偏好一致 → 直接成功
        if self.proc and self.proc.poll() is None and self.current_model == model_meta.get("plugin_id"):
            if self._health_ok():
                return {"ok": True, "already": True, "port": self.port,
                        "device": self.actual_device}
            self.stop()

        model_path = model_meta.get("resolved_path")
        if not model_path:
            return {"ok": False,
                    "error": "未找到模型文件 %s，请按 README 将 GGUF 放入 models/ 或模组父目录。"
                             % model_meta.get("gguf_filename")}

        env_info = self.env_detector.detect()
        if not env_info.get("inference_ready"):
            return {"ok": False, "missing_dependency": "llama_cpp_python",
                    "error": "没有可用的推理环境：%s。请在本机安装含 llama_cpp_python 的"
                             "Python 3.11/3.12，或安装官方 PBP_Python_module_addon 底座模组"
                             "（offline_pkgs 含 llama_cpp wheel）。"
                             % env_info.get("message_zh", ""),
                    "environment": self.environment()}

        script_args = [
            "--model", model_path,
            "--host", self.host,
            "--port", str(self.port),
            "--context", str(int(model_meta.get("context_length", 8192))),
            "--threads", str(int(model_meta.get("n_threads", 4))),
            "--gpu-layers", str(gpu_layers),
        ]
        if model_meta.get("no_mtp"):
            script_args.append("--no-mtp")

        # v0.2.0 多模态：视觉模型追加 --mmproj 投影器（须与 GGUF 一起就位）
        if model_meta.get("supports_vision"):
            mmproj = model_meta.get("mmproj_resolved_path")
            if not mmproj:
                return {"ok": False,
                        "error": "视觉模型缺少 mmproj 投影器 %s，请按 README 将其与 GGUF 一起放入 "
                                 "models/ 或模组父目录。" % model_meta.get("mmproj_filename", "")}
            script_args.extend(["--mmproj", mmproj])

        r = self._spawn_and_wait(script_args, wait_seconds, model_meta, gpu_layers)

        # 启动器级 GPU 兜底：进程因 GPU 错误退出，且尚未在服务内完成回退，则整体改 CPU 重启一次
        if not r.get("ok") and gpu_layers != 0 and self._log_has_gpu_error():
            cpu_args = self._replace_gpu_layers(script_args, 0)
            r2 = self._spawn_and_wait(cpu_args, wait_seconds, model_meta, 0, gpu_fallback=True)
            if r2.get("ok"):
                return r2
            # CPU 重启仍失败且日志为非法指令：wheel 与本机 CPU 不兼容（AVX-512）
            if self._log_has_cpu_incompat():
                r2["cpu_incompatible"] = True
                r2["error"] = (
                    "llama_cpp 构建与本机 CPU 不兼容（0xc000001d 非法指令，常见于该 wheel "
                    "为 AVX-512 构建而本机 CPU 不支持）。GPU/CPU 均无法启动，请更换与本机 "
                    "CPU 兼容的 llama_cpp 预编译 wheel（CPU 版或 AVX2 构建的 CUDA 版）。"
                    "日志末尾：%s" % self._read_log_tail()[-400:])
            return r2
        # 老 CPU/老 Windows 白板机上 llama_backend_init 偶发 access violation（非非法指令）：
        # 用全新子进程以单线程 n_threads=1 重启一次，规避 OpenMP 线程池/CPU 拓扑探测崩溃。
        if not r.get("ok") and gpu_layers == 0 and self._log_has_access_violation():
            single_args = self._replace_threads(script_args, 1)
            r3 = self._spawn_and_wait(single_args, wait_seconds, model_meta, 0, gpu_fallback=False)
            if r3.get("ok"):
                r3["fallback_message_zh"] = "老机型访问违例，已自动切换单线程 CPU 推理。"
                r3["fallback_message_en"] = "AV on old CPU; retried with single-thread CPU."
                return r3
            r = r3
        # 纯 CPU 启动失败且日志为非法指令：同样判定为 wheel 不兼容
        if not r.get("ok") and gpu_layers == 0 and self._log_has_cpu_incompat():
            r["cpu_incompatible"] = True
            r["error"] = (
                "llama_cpp 构建与本机 CPU 不兼容（0xc000001d 非法指令，常见于该 wheel "
                "为 AVX-512 构建而本机 CPU 不支持）。请更换与本机 CPU 兼容的 llama_cpp "
                "预编译 wheel。日志末尾：%s" % self._read_log_tail()[-400:])
        return r

    def start_mock(self, wait_seconds=20):
        """启动无模型协议自检服务（--mock），纯标准库，任何可用 Python 都行。"""
        env = self.env_detector.detect()
        sel = env.get("selected_candidate") or {}
        exe = sel.get("python_exe") or sys.executable
        portable = sel.get("source") == "portable"
        self.stop()
        os.makedirs(LOG_DIR, exist_ok=True)
        from .python_env_detector import _BOOTSTRAP, _PYLIBS_DIR
        inner = [SERVER_SCRIPT, "--mock", "--host", self.host, "--port", str(self.port)]
        argv = ([exe, _BOOTSTRAP, _PYLIBS_DIR] + inner) if portable else [exe] + inner
        logf = open(self.log_path, "ab")
        try:
            self.proc = subprocess.Popen(
                argv, env=sandbox._build_env(), stdout=logf, stderr=subprocess.STDOUT,
                cwd=self.addon_root,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        except Exception as e:
            return {"ok": False, "error": "启动 mock 服务失败：%s" % e}
        self.current_model = "__mock__"
        self.mode = "mock"
        self.actual_device = "cpu"
        return self._wait_ready(wait_seconds, None)

    @staticmethod
    def _replace_gpu_layers(args, value):
        out = list(args)
        for i, a in enumerate(out):
            if a == "--gpu-layers" and i + 1 < len(out):
                out[i + 1] = str(value)
        return out

    @staticmethod
    def _replace_threads(args, value):
        out = list(args)
        for i, a in enumerate(out):
            if a == "--threads" and i + 1 < len(out):
                out[i + 1] = str(value)
        return out

    def _build_inference_argv(self, sel, script, script_args, gpu_layers):
        """按 GPU 开关与解释器类型，构造“注入正确 llama 变体”的子进程 argv。

        路径注入优先级（越靠前越高）：
          GPU 模式：work/variants/cuda12（hybrid CUDA 变体，含 cuBLAS）
          CPU 兜底：work/variants/cpu（仅当本机已装 llama 不可用时）
          便携公共：work/pylibs（便携 Python 的公共依赖）
        本机 Python 健康时可直接运行（无注入路径），变体目录提供给它时经
        bootstrap 注入（覆盖已装的 CPU 版以启用 GPU），不污染用户 site-packages。
        """
        exe = sel.get("python_exe")
        portable = sel.get("source") == "portable"
        paths = []
        if int(gpu_layers or 0) != 0 and sel.get("cuda_variant_dir"):
            paths.append(sel["cuda_variant_dir"])
        elif sel.get("cpu_variant_dir"):
            paths.append(sel["cpu_variant_dir"])
        if portable:
            paths.append(_PYLIBS_DIR)
        # 去重保序
        seen, ordered = set(), []
        for p in paths:
            if p and os.path.isdir(p) and p not in seen:
                seen.add(p)
                ordered.append(p)
        if ordered:
            return [exe, _BOOTSTRAP, os.pathsep.join(ordered), script] + list(script_args)
        return [exe, script] + list(script_args)

    def _spawn_and_wait(self, script_args, wait_seconds, model_meta, gpu_layers,
                        gpu_fallback=False):
        env = self.env_detector.detect()
        sel = env.get("selected_candidate") or {}
        exe = sel.get("python_exe")
        if not exe:
            return {"ok": False, "error": "推理环境不可用"}
        argv = self._build_inference_argv(sel, SERVER_SCRIPT, script_args, gpu_layers)

        self.stop()
        os.makedirs(LOG_DIR, exist_ok=True)
        logf = open(self.log_path, "ab")
        logf.write(("\n==== launch %s gpu_layers=%s %s ====\n"
                    % (model_meta.get("plugin_id"), gpu_layers,
                       time.strftime("%Y-%m-%d %H:%M:%S"))).encode("utf-8"))
        try:
            self.proc = subprocess.Popen(
                argv, env=sandbox._build_env(), stdout=logf, stderr=subprocess.STDOUT,
                cwd=self.addon_root,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        except Exception as e:
            return {"ok": False, "error": "启动推理子进程失败：%s" % e}
        self.current_model = model_meta.get("plugin_id")
        self.mode = "llm"
        r = self._wait_ready(wait_seconds, model_meta)
        if r.get("ok"):
            h = self._client.health(timeout=3)
            self.actual_device = h.get("device", "cpu")
            r["device"] = self.actual_device
            r["gpu_layers"] = h.get("gpu_layers", gpu_layers)
            r["gpu_fallback"] = bool(gpu_fallback or self.actual_device == "cpu" and gpu_layers != 0)
            if r["gpu_fallback"]:
                r["fallback_message_zh"] = "GPU 初始化失败，已自动切换为 CPU 模式。"
                r["fallback_message_en"] = "GPU initialization failed; switched to CPU mode automatically."
        return r

    def _wait_ready(self, wait_seconds, model_meta):
        deadline = time.time() + wait_seconds
        last_err = ""
        while time.time() < deadline:
            if self.proc and self.proc.poll() is not None:
                tail = self._read_log_tail()
                return {"ok": False,
                        "error": "推理子进程启动后退出（exit=%s）。日志末尾：%s"
                                 % (self.proc.returncode, tail)}
            h = self._client.health(timeout=2)
            if h.get("status") == "ok":
                return {"ok": True, "port": self.port,
                        "model": (model_meta or {}).get("display_name"),
                        "mode": self.mode}
            last_err = h.get("error", "")
            time.sleep(1.0)
        return {"ok": False, "error": "健康检查超时（%ss）。%s" % (wait_seconds, last_err)}

    def _health_ok(self):
        return self._client.health(timeout=2).get("status") == "ok"

    def _log_has_gpu_error(self):
        tail = self._read_log_tail().lower()
        return any(m in tail for m in _GPU_ERROR_MARKERS)

    def _log_has_cpu_incompat(self):
        tail = self._read_log_tail().lower()
        return any(m in tail for m in _CPU_INCOMPAT_MARKERS)

    def _log_has_access_violation(self):
        tail = self._read_log_tail().lower()
        return ("access violation" in tail) or ("0xc0000005" in tail)

    def stop(self):
        """终止子进程并确认端口释放。"""
        if not self.proc:
            # 兜底：可能残留占用 5010 的进程（孤儿推理子进程）。主动回收，
            # 确保页面关闭/停止后端口与模型显存都被释放，不留“看起来已加载”。
            if self.is_port_in_use():
                self.cleanup_orphan()
            return {"ok": True, "port_free": not self.is_port_in_use()}
        pid = self.proc.pid
        try:
            self.proc.terminate()
            try:
                self.proc.wait(timeout=5)
            except Exception:
                if sys.platform == "win32":
                    subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"],
                                   capture_output=True)
                else:
                    self.proc.kill()
        except Exception:
            pass
        finally:
            self.proc = None
        # 等待端口释放
        for _ in range(20):
            if not self.is_port_in_use():
                break
            time.sleep(0.25)
        self.current_model = None
        self.mode = None
        self.actual_device = "cpu"
        return {"ok": True, "port_free": not self.is_port_in_use()}

    def status(self):
        running = bool(self.proc and self.proc.poll() is None)
        health = self._health_ok() if running else False
        return {
            "running": running and health,
            "process_alive": running,
            "mode": self.mode,
            "current_model": self.current_model,
            "device": self.actual_device,
            "gpu_enabled_pref": self.gpu_enabled_pref,
            "host": self.host,
            "port": self.port,
            "port_in_use": self.is_port_in_use(),
            "log_path": self.log_path,
        }

    def client(self):
        return self._client

    def _read_log_tail(self):
        try:
            with open(self.log_path, "rb") as f:
                f.seek(0, os.SEEK_END)
                size = f.tell()
                f.seek(max(0, size - 2000))
                return f.read().decode("utf-8", "replace")[-1200:]
        except Exception:
            return ""
