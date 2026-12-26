# -*- coding: utf-8 -*-
"""
wheel_matrix.py
================
按模型能力（text / vision）声明 Eternal-Sofia 推理所需的 wheel 集合。

关键事实（避免误导维护者）：
  * llama_cpp_python 是**同一个 wheel**，同时承担纯文本与视觉（mmproj）推理；
    无 N 卡时自动降为 CPU，CUDA 版 wheel 也能在没有 N 卡的机器上跑。
  * 视觉模型相对纯文本模型，**额外依赖只有 Pillow（PIL）**；GGUF 与 mmproj
    是模型文件差异，不是 wheel 差异。
  * 文档解析 / 导出（reader / office 插件）使用的是另一组 office 依赖，
    与模型推理无关，按需勾选。

每个条目：
  import_name  : Python 里 import 的模块名（用于真实 import 探测）
  project      : pip 项目名（用于 pip download / install）
  wheel_prefix : wheel 文件名前缀（用于离线 offline_pkgs 匹配）
  name_zh/en   : 中文名 / 英文名
  capability   : text（所有模型必备）/ vision（视觉额外）/ office（文档解析）
  purpose      : 用途说明
"""
from __future__ import annotations

# import 模块名 -> 描述
WHEELS = {
    "llama_cpp": {
        "project": "llama-cpp-python",
        "wheel_prefix": "llama_cpp_python-",
        "name_zh": "LLM 推理核心",
        "name_en": "LLM inference core",
        "capability": "text",
        "purpose": "加载 GGUF 模型并推理（同一 wheel 支持文本与视觉，无 N 卡自动降 CPU）",
    },
    "numpy": {
        "project": "numpy",
        "wheel_prefix": "numpy-",
        "name_zh": "数值计算",
        "name_en": "Numerical computing",
        "capability": "text",
        "purpose": "张量 / 数值计算",
    },
    "diskcache": {
        "project": "diskcache",
        "wheel_prefix": "diskcache-",
        "name_zh": "磁盘缓存",
        "name_en": "Disk cache",
        "capability": "text",
        "purpose": "llama_cpp 磁盘缓存",
    },
    "jinja2": {
        "project": "jinja2",
        "wheel_prefix": "jinja2-",
        "name_zh": "模板引擎",
        "name_en": "Templating",
        "capability": "text",
        "purpose": "聊天模板渲染",
    },
    "markupsafe": {
        "project": "markupsafe",
        "wheel_prefix": "markupsafe-",
        "name_zh": "模板依赖",
        "name_en": "MarkupSafe",
        "capability": "text",
        "purpose": "jinja2 的转义依赖",
    },
    "typing_extensions": {
        "project": "typing-extensions",
        "wheel_prefix": "typing_extensions-",
        "name_zh": "类型扩展",
        "name_en": "typing_extensions",
        "capability": "text",
        "purpose": "pydantic / llama_cpp 类型扩展",
    },
    "PIL": {
        "project": "pillow",
        "wheel_prefix": "pillow-",
        "name_zh": "图像处理",
        "name_en": "Image processing",
        "capability": "vision",
        "purpose": "视觉模型（mmproj）图像编解码；同时供文档解析",
    },
    "docx": {
        "project": "python-docx",
        "wheel_prefix": "python_docx-",
        "name_zh": "Word 解析",
        "name_en": "Word parser",
        "capability": "office",
        "purpose": "reader / office 插件读写 Word",
    },
    "openpyxl": {
        "project": "openpyxl",
        "wheel_prefix": "openpyxl-",
        "name_zh": "Excel 解析",
        "name_en": "Excel parser",
        "capability": "office",
        "purpose": "reader / office 插件读写 Excel",
    },
    "pptx": {
        "project": "python-pptx",
        "wheel_prefix": "python_pptx-",
        "name_zh": "PPT 解析",
        "name_en": "PPT parser",
        "capability": "office",
        "purpose": "reader / office 插件读写 PPT",
    },
    "lxml": {
        "project": "lxml",
        "wheel_prefix": "lxml-",
        "name_zh": "XML 解析",
        "name_en": "XML toolkit",
        "capability": "office",
        "purpose": "docx / xlsx / pptx 底层 XML 解析",
    },
}

# 所有模型（纯文本）必备的核心依赖
TEXT_MODULES = [
    "llama_cpp", "numpy", "diskcache", "jinja2", "markupsafe",
    "typing_extensions",
]

# 视觉模型在核心依赖之外额外需要
VISION_EXTRA = ["PIL"]

# 文档解析 / 导出（reader、office 插件）所需
OFFICE_MODULES = ["docx", "openpyxl", "pptx", "lxml", "PIL"]


def required_modules(supports_vision, include_office=False):
    """按模型能力返回需要 import 探测的模块顺序。"""
    mods = list(TEXT_MODULES)
    if supports_vision:
        mods = mods + [m for m in VISION_EXTRA if m not in mods]
    if include_office:
        mods = mods + [m for m in OFFICE_MODULES if m not in mods]
    return mods


def capability_of(module):
    return WHEELS.get(module, {}).get("capability", "text")


# ---------------------------------------------------------------------------
# GPU 加速变体（v0.2.0 动态选择）：与上面的“文本/视觉 import 依赖”是两套东西
# ---------------------------------------------------------------------------
# 关键事实（本机实测，避免维护者踩坑）：
#   * 纯 CPU wheel 与 CUDA wheel 是两份不同的 llama_cpp，**不能解压到同一目录**，
#     否则同名 DLL 互相覆盖；它们分别落盘到
#     offline_pkgs/llama_variants/cpu 与 .../cuda12，由检测器解压到 work/variants。
#   * 官方 CUDA wheel（cu124/cu125/cu130）**不自带 cuBLAS/cudart**，必须额外
#     随附 nvidia-cublas-cu12 / nvidia-cuda-runtime-cu12 里的 cublas64_12.dll、
#     cublasLt64_12.dll、cudart64_12.dll（放 cuda12/redist/）。
#   * 官方 CUDA wheel 自带的 CPU 后端 ggml-cpu.dll 是 AVX-512 硬编码，在不支持
#     AVX-512 的 AVX2 机型上“能导入、能枚举 GPU，一推理就 0xc000001d”；
#     检测器会用纯 CPU wheel 的 LLAMAFILE 运行时调度版 ggml-cpu.dll 覆盖它，
#     得到 hybrid（CPU 版负责 CPU 回退路径，GPU 仍 25/25 层 offload）。
#   * llama wheel 是 py3-none（ctypes 绑定加载 DLL），同一份 wheel 可被
#     py3.10/3.11/3.12 使用；CPU 指令集 AVX/AVX2/AVX-512 由单一 wheel 内的
#     LLAMAFILE 运行时在加载时自动选择，不需要为三种指令集各打一个包。
LLAMA_VERSION = "0.3.35"
LLAMA_WHEEL_NAME = "llama_cpp_python-%s-py3-none-win_amd64.whl" % LLAMA_VERSION

# 官方 GitHub Release 预编译 wheel（最确定，避免 pip 索引里 CPU/CUDA 同名混淆）
LLAMA_VARIANT_URLS = {
    "cpu": ("https://github.com/abetlen/llama-cpp-python/releases/download/"
            "v%s/%s" % (LLAMA_VERSION, LLAMA_WHEEL_NAME)),
    "cuda12": ("https://github.com/abetlen/llama-cpp-python/releases/download/"
               "v%s-cu124/%s" % (LLAMA_VERSION, LLAMA_WHEEL_NAME)),
}
# pip extra-index（备用，也可直接 pip 下载）
LLAMA_CUDA12_EXTRA_INDEX = "https://abetlen.github.io/llama-cpp-python/whl/cu124"

# CUDA 运行库（PyPI 包名 -> 该 wheel 内需要提取的 DLL（py3-none 数据 wheel））
CUDA_REDIST_PACKAGES = {
    "nvidia-cublas-cu12": {
        "zip_prefix": "nvidia/cublas/bin/",
        "dlls": ["cublas64_12.dll", "cublasLt64_12.dll"],
    },
    "nvidia-cuda-runtime-cu12": {
        "zip_prefix": "nvidia/cuda_runtime/bin/",
        "dlls": ["cudart64_12.dll"],
    },
}

