# -*- coding: utf-8 -*-
"""
gpu_detector.py
===============
Eternal-Sofia 的 GPU 硬件检测与开关（企划 §2.7）。

只识别 NVIDIA 显卡（llama_cpp_python 官方预编译 wheel 仅提供 CUDA 版本）：
  * 用 nvidia-smi 扫描（纯标准库，无 N 卡时该命令直接不存在）；
  * 从 nvidia-smi 头部输出解析驱动版本与 CUDA 版本（不依赖 --query-gpu 的
    version 字段——该字段在部分旧驱动上不存在）；
  * CUDA 大版本 >= 12 才允许开启 GPU；
  * 四种状态：available / cuda_too_old / no_nvidia_gpu / detect_failed；
  * 检测只跑一次并缓存（force=True 可重扫）；
  * GPU 开关本质是 n_gpu_layers：0=纯 CPU，-1=全部层 offload 到 GPU；
  * 即使勾选 GPU，若 llama_cpp 初始化 CUDA 失败，llm_server 会自动回退 CPU。

红线：本模块只做只读检测，不联网、不写注册表、不修改任何系统设置。
"""
from __future__ import annotations

import os
import re
import subprocess

MIN_CUDA_MAJOR = 12

# 状态码 -> 中英双语文案（UI 直接展示）
_MESSAGES = {
    "available": {
        "zh": "✅ 检测到 NVIDIA GPU：{name}（CUDA {cuda}，驱动 {driver}），可勾选 GPU 加速。",
        "en": "✅ NVIDIA GPU detected: {name} (CUDA {cuda}, driver {driver}). GPU acceleration is available.",
    },
    "cuda_too_old": {
        "zh": "⚠️ 检测到 NVIDIA GPU，但 CUDA 版本过低（{cuda}，需 ≥ {major}.0），GPU 加速已锁定为 CPU。",
        "en": "⚠️ NVIDIA GPU detected, but CUDA is too old ({cuda}, need >={major}.0). GPU acceleration is locked to CPU.",
    },
    "no_nvidia_gpu": {
        "zh": "ℹ️ 未检测到 NVIDIA 显卡（nvidia-smi 不存在），GPU 加速不可用，将使用 CPU 运行。",
        "en": "ℹ️ No NVIDIA GPU detected (nvidia-smi not found). GPU acceleration is unavailable; CPU will be used.",
    },
    "detect_failed": {
        "zh": "⚠️ nvidia-smi 检测失败（{detail}），GPU 加速已锁定为 CPU。",
        "en": "⚠️ GPU detection failed ({detail}); GPU acceleration is locked to CPU.",
    },
    "no_cuda_wheel": {
        "zh": ("✅ 已检测到 NVIDIA GPU（{name}，CUDA {cuda}），但当前 Python 环境（{env_label}）"
               "没有可在本机运行的 CUDA 版 llama_cpp 变体，GPU 加速已锁定为 CPU。"
               "{reason}可在「Wheel 自动交换器」中一键补齐 GPU 加速变体"
               "（官方 cu124 wheel + cuBLAS/cudart 运行库；CUDA 变体的 CPU 后端会自动"
               "替换为 AVX2 安全版本，无需本机 CPU 支持 AVX-512）。"),
        "en": ("✅ NVIDIA GPU detected ({name}, CUDA {cuda}), but the active Python environment "
               "({env_label}) has no runnable CUDA llama_cpp variant; GPU acceleration is locked to CPU. "
               "{reason}Use the Wheel Auto-Switcher to fetch the GPU variant in one click "
               "(official cu124 wheel + cuBLAS/cudart runtimes; its CPU backend is automatically "
               "replaced with an AVX2-safe build, so AVX-512 is not required)."),
    },
}


class GpuDetector:
    """一次性扫描、缓存结果的 NVIDIA GPU 检测器。"""

    def __init__(self):
        self._cached = None

    # ------------------------------------------------------------------
    # 对外接口
    # ------------------------------------------------------------------
    def detect(self, force=False):
        """执行（或返回缓存的）GPU 检测结果。

        返回字典：
          status            : available / cuda_too_old / no_nvidia_gpu / detect_failed
          available         : bool，是否允许开启 GPU 开关
          gpu_name          : 显卡名（未识别时为 ""）
          driver_version    : 驱动版本（未识别时为 ""）
          cuda_version      : CUDA 版本（未识别时为 ""）
          cuda_major        : int / None
          min_cuda_major    : 12
          message_zh/en     : 双语状态文案
        """
        if self._cached is not None and not force:
            return self._cached

        names, header, err = self._run_nvidia_smi()
        if err == "not_found":
            res = self._build("no_nvidia_gpu")
        elif err:
            res = self._build("detect_failed", detail=err)
        else:
            driver, cuda = self._parse_header(header)
            name = names[0] if names else "NVIDIA GPU"
            major = self._cuda_major(cuda)
            res = self._build(
                "available" if (major is not None and major >= MIN_CUDA_MAJOR) else "cuda_too_old",
                name=name, driver=driver or "", cuda=cuda or "", major=major,
            )
        self._cached = res
        return res

    def get_status(self):
        """与 detect() 相同，但保证永远不抛异常（供注册表直接调用）。"""
        try:
            return self.detect()
        except Exception as e:  # pragma: no cover - 兜底
            return self._build("detect_failed", detail=str(e))

    def is_available(self):
        return self.detect().get("available") is True

    def n_gpu_layers(self, gpu_enabled):
        """UI 开关 -> llama_cpp 参数：勾选且可用 = -1（全 offload），否则 0（纯 CPU）。"""
        return -1 if (gpu_enabled and self.is_available()) else 0

    def effective_status(self, env_result=None, hw_override=None):
        """硬件状态 × 当前 Python 环境的实际 GPU 能力（实证判定）。

        是否可开 GPU 不再由 system_info 里的 'AVX512 = 1' 字符串猜测（该字段对官方
        LLAMAFILE 构建不可靠，会误杀能在 AVX2 正常运行的 wheel），而以
        python_env_detector 的“子进程实证探测”为准：CUDA 变体真实 import +
        backend_init 成功、supports_gpu_offload 为真、且枚举到至少 1 个 CUDA 设备。
        CUDA 变体已做 hybrid 处理（CPU 后端替换为 AVX2 安全的 LLAMAFILE ggml-cpu），
        故 AVX2 机型不再需要 AVX-512 即可 GPU offload。
        返回结构与 detect() 一致，另含 hardware_status / env_label。
        hw_override 仅供验收脚本注入模拟硬件状态。
        """
        hw = hw_override or self.detect()
        env_result = env_result or {}
        sel = env_result.get("selected_candidate") or {}
        env_label = sel.get("label_zh") or env_result.get("label_zh") or "未选择"
        if not hw.get("available"):
            out = dict(hw)
            out["hardware_status"] = hw["status"]
            out["env_label"] = env_label
            return out
        if env_result.get("selected") and sel.get("gpu_capable"):
            out = dict(hw)
            out["hardware_status"] = "available"
            out["env_label"] = env_label
            out["gpu_devices"] = sel.get("cuda_devices", 0)
            # 实证成功：状态文案补充“当前环境可启用 GPU”
            out["status"] = "available"
            out["available"] = True
            return out
        # 硬件可用，但当前环境没有可运行的 CUDA 变体：给出精确原因
        reason = self._cuda_variant_reason(env_result)
        msg = _MESSAGES["no_cuda_wheel"]
        fmt = {"name": hw.get("gpu_name", ""), "cuda": hw.get("cuda_version", ""),
               "driver": hw.get("driver_version", ""), "major": MIN_CUDA_MAJOR,
               "detail": "", "env_label": env_label, "reason": reason}
        out = dict(hw)
        out.update({
            "status": "no_cuda_wheel",
            "available": False,
            "hardware_status": "available",
            "env_label": env_label,
            "message_zh": msg["zh"].format(**fmt),
            "message_en": msg["en"].format(**fmt),
        })
        return out

    @staticmethod
    def _cuda_variant_reason(env_result):
        """根据变体暂存状态，给出“为什么没有可运行 CUDA 变体”的精确双语句。"""
        variants = (env_result or {}).get("variants") or {}
        cu = variants.get("cuda12") if isinstance(variants, dict) else None
        if not cu:
            return ("未在 offline_pkgs/llama_variants/cuda12 找到 CUDA 变体。"
                    "No CUDA variant under offline_pkgs/llama_variants/cuda12. ")
        problems = []
        if not cu.get("redist_ok"):
            miss = cu.get("missing_redist") or []
            problems.append("缺少 cuBLAS/cudart 运行库（%s）" % "、".join(miss))
        if not cu.get("hybrid"):
            problems.append("未完成 CPU 后端 hybrid 替换（需要 CPU 变体的 ggml-cpu.dll）")
        sel = (env_result or {}).get("selected_candidate") or {}
        if not problems and not sel.get("gpu_capable"):
            err = sel.get("cuda_probe_error")
            if err:
                problems.append("实证探测失败：%s" % str(err)[:120])
            else:
                problems.append("实证探测未枚举到 CUDA 设备")
        zh = "；".join(problems) + "。" if problems else ""
        en = ""
        if problems:
            en = ("Missing: %s. "
                  % "; ".join("cuBLAS/cudart runtime" if "运行库" in p else
                              "hybrid CPU backend" if "hybrid" in p else
                              "CUDA probe failed" for p in problems))
        return zh + en

    def effective_n_gpu_layers(self, gpu_enabled, env_result=None, hw_override=None):
        """综合硬件与环境后的实际 n_gpu_layers：-1 或 0。"""
        eff = self.effective_status(env_result, hw_override=hw_override)
        return -1 if (gpu_enabled and eff.get("available")) else 0

    # ------------------------------------------------------------------
    # 内部实现
    # ------------------------------------------------------------------
    def _run_nvidia_smi(self):
        """运行 nvidia-smi。

        返回 (gpu_names, header_text, error)；
        error 为 None 表示成功，"not_found" 表示系统无该命令，其余为失败原因。
        """
        # 显式补上常见安装路径，避免个别机器 PATH 未包含
        candidates = ["nvidia-smi"]
        for extra in (r"C:\Windows\System32\nvidia-smi.exe",
                      r"C:\Program Files\NVIDIA Corporation\NVSMI\nvidia-smi.exe"):
            if os.path.isfile(extra):
                candidates.insert(0, extra)
                break
        for exe in candidates:
            try:
                head = subprocess.run(
                    [exe], capture_output=True, text=True, timeout=8,
                    creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                )
                if head.returncode != 0:
                    return [], "", (head.stderr or "nvidia-smi 返回非零状态").strip()[:120]
                name_proc = subprocess.run(
                    [exe, "--query-gpu=name", "--format=csv,noheader"],
                    capture_output=True, text=True, timeout=8,
                    creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                )
                names = []
                if name_proc.returncode == 0:
                    names = [ln.strip() for ln in name_proc.stdout.splitlines() if ln.strip()]
                return names, head.stdout, None
            except FileNotFoundError:
                if exe == candidates[-1]:
                    return [], "", "not_found"
                continue
            except subprocess.TimeoutExpired:
                return [], "", "nvidia-smi 超时"
            except Exception as e:  # pragma: no cover - 环境异常
                return [], "", str(e)[:120]
        return [], "", "not_found"

    @staticmethod
    def _parse_header(text):
        """从 nvidia-smi 默认输出的头部解析 (driver, cuda)。

        典型行：
            | NVIDIA-SMI 581.29    Driver Version: 581.29    CUDA Version: 13.0 |
        """
        driver = ""
        cuda = ""
        m = re.search(r"Driver Version:\s*([0-9][0-9.]*)", text)
        if m:
            driver = m.group(1).rstrip(".")
        m = re.search(r"CUDA Version:\s*([0-9][0-9.]*)", text)
        if m:
            cuda = m.group(1).rstrip(".")
        return driver, cuda

    @staticmethod
    def _cuda_major(cuda_version):
        try:
            return int(str(cuda_version).split(".")[0])
        except (ValueError, IndexError):
            return None

    def _build(self, status, name="", driver="", cuda="", major=None, detail=""):
        msg = _MESSAGES[status]
        fmt = {"name": name, "driver": driver, "cuda": cuda,
               "major": MIN_CUDA_MAJOR, "detail": detail}
        return {
            "status": status,
            "available": status == "available",
            "gpu_name": name,
            "driver_version": driver,
            "cuda_version": cuda,
            "cuda_major": major,
            "min_cuda_major": MIN_CUDA_MAJOR,
            "message_zh": msg["zh"].format(**fmt),
            "message_en": msg["en"].format(**fmt),
        }
