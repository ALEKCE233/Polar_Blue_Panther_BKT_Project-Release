# Offline dependency package directory / offline_pkgs

> **Bilingual edition / 双语版本**：本文件英文译文在前、中文原文在后；译文为机器辅助参考译文，若与中文原文有歧义，以中文原文为准。
> The English translation appears first, followed by the original Chinese text. The translation is machine-assisted for reference; the Chinese original prevails.


This directory stores the **win_amd64 precompiled wheel** (and a small number of runtime libraries) required for Eternal-Sofia to run offline.
The zip distributed by the warehouse has these files built into the package and can be run without an Internet connection; this file explains how they are organized and completed.

## 1. Two types of dependencies, stored in two places

| Category | Location | Content |
|---|---|---|
| General office/parsing/reasoning dependencies | This directory root (`offline_pkgs/`) | numpy, lxml, Pillow, python-docx, openpyxl, python-pptx, et_xmlfile, XlsxWriter, diskcache, typing_extensions, and a copy of CPU llama wheel |
| **Inference llama variant** | `offline_pkgs/llama_variants/` | CPU variant, CUDA12 variant (including CUDA12 redist), choose one to inject according to the running environment |

## 2. llama_variants directory (v0.1.0 revision / v0.2.0 onwards)

```
llama_variants/
├─ cpu/    llama_cpp_python-0.3.35-py3-none-win_amd64.whl   # 官方纯 CPU（约 6.8 MB，LLAMAFILE）
└─ cuda12/
   ├─ llama_cpp_python-0.3.35-py3-none-win_amd64.whl        # 官方 cu124（约 460 MB）
   └─ redist/  cublas64_12.dll（约 98 MB）
                 cublasLt64_12.dll（约 638 MB，cublas 硬依赖，不可删）
                 cudart64_12.dll（约 0.6 MB）
```

Key facts (must be understood to avoid misjudgment):

1. **The 12.1 MB `llama_cpp_python-0.3.35-py3-none-win_amd64.whl` in the root directory is a pure CPU version.
Not the CUDA version** (no `ggml-cuda.dll`, no instruction set binning), as a baseline for CPUs in portable environments.
2. The official cu124 wheel **does not come with cuBLAS/cudart** and must be matched with the three DLLs in `redist/`, otherwise
Report `Could not find module llama.dll`.
3. The official cu124 wheel CPU backend is compiled into the AVX-512 kernel, which will cause problems on CPUs that only support AVX2.
`0xc000001d` Illegal command crash. This module uses the `ggml-cpu.dll` of the CPU variant when assembling the CUDA variant.
(LLAMAFILE runtime) overrides it to form a **hybrid**, safe for both AVX2 and AVX-512 models.
4. **Not one wheel each for AVX / AVX2 / AVX-512**: a single wheel built-in LLAMAFILE runtime,
Automatically schedule according to the local CPU when loading. The practical CPU lower limit is AVX2.
5. The official wheel is `py3-none` (ctypes binding is loaded as DLL), the same wheel can be used for
py3.10 / 3.11 / 3.12, the version-related dependency is only numpy.

Extract the runtime variant to this module `work/variants/{cpu,cuda12}/`, using `variants_stamp.json` as the stamp,
Re-unzip/assemble only after changes; the universal wheel is unzipped to `work/pylibs/`. These `work/` products are not packaged.

## 3. The root directory is packaged with a universal wheel (cp312 portable environment test)

| package | version | type |
|---|---|---|
| llama_cpp_python | 0.3.35 | `py3-none-win_amd64` (CPU cover; see `llama_variants/` for the true variant) |
| numpy | 2.5.3 | cp312 |
| lxml | 6.1.3 | cp312 |
| Pillow | 12.3.0 | cp312 (required for vision model) |
| python-docx | 1.2.0 | py3-none-any |
| openpyxl | 3.1.5 | py3-none-any |
| python-pptx | 1.0.2 | py3-none-any |
| et_xmlfile | 2.0.0 | py3-none-any |
| XlsxWriter | 3.2.9 | py3-none-any |
| diskcache | 5.6.3 | py3-none-any (`llama_cpp.llama_cache` hard dependency) |
| typing_extensions | 4.16.0 | py3-none-any (**Must not lock 4.12.2**, will conflict with pydantic 2.13.x) |

jinja2/markupsafe provided by offline_pkgs of base `pbp.python_runtime` (PBP_Python_module_addon).

> In native Python 3.11, pip will automatically select compatible versions (numpy 1.26.4, lxml 5.3.0, Pillow 10.4.0,
> python-docx 1.1.2), this is a normal phenomenon; the detector only checks "whether it can really be imported" and does not force version consistency.

## 4. How to fill in missing packages (only download win_amd64 pre-compiled, not source code compiled)

- **v0.2.0**: Click "One-click completion" in ModuleAddons → Eternal-Sofia → sub-panel "🧰 Wheel Automatic Exchanger",
Or use the "⚡GPU accelerated variant" card to complete the CUDA variant and redist. Download order fixed:
Official website PyPI/GitHub Release → Tsinghua Image → Alibaba Image.
- **v0.1.0**: This version does not contain the Wheel automatic swapper plug-in; if the variant is missing, please upgrade to v0.2.0, or place it manually:
  - CPU wheel：`https://github.com/abetlen/llama-cpp-python/releases/download/v0.3.35/llama_cpp_python-0.3.35-py3-none-win_amd64.whl`
  - cu124 wheel：`https://github.com/abetlen/llama-cpp-python/releases/download/v0.3.35-cu124/llama_cpp_python-0.3.35-py3-none-win_amd64.whl`
- CUDA12 redist: PyPI package `nvidia-cublas-cu12` (take `cublas64_12.dll`, `cublasLt64_12.dll`)
with `nvidia-cuda-runtime-cu12` (take `cudart64_12.dll`).

## 5. Important instructions

- Only take the **win_amd64** precompiled wheel/runtime library, **do not compile from source code** (differences in C libraries on different machines will lead to inconsistent results).
- Model weights (GGUF) are not placed in this directory. For the placement location, see the module root directory `README_MODELS.md` / main README §3.3.
- When no llama wheel is installed, this module's deterministic rule reporting and self_check still work normally:
The report conclusion does not rely on the model, the model is only responsible for language polishing.
- Because `cublasLt64_12.dll` in CUDA redist is about 638 MB, **Addon size is about 1.2 GB**, it is distributed independently and is not included in the main package.

---

<!-- ===== 中文原文 / Original Chinese Text ===== -->

# 离线依赖包目录 / offline_pkgs

本目录存放 Eternal-Sofia 离线运行所需的 **win_amd64 预编译 wheel**（与少量运行库）。
仓库对外分发的 zip 已随包内置这些文件，**无需联网即可运行**；本文件说明它们的组织方式与补齐方法。

## 1. 两类依赖，分两处存放

| 类别 | 位置 | 内容 |
|---|---|---|
| 通用办公/解析/推理依赖 | 本目录根（`offline_pkgs/`） | numpy、lxml、Pillow、python-docx、openpyxl、python-pptx、et_xmlfile、XlsxWriter、diskcache、typing_extensions，以及一份 CPU 兜底 llama wheel |
| **推理 llama 变体** | `offline_pkgs/llama_variants/` | CPU 变体、CUDA12 变体（含 CUDA12 redist），按运行环境择一注入 |

## 2. llama_variants 目录（v0.1.0 修订版 / v0.2.0 起）

```
llama_variants/
├─ cpu/    llama_cpp_python-0.3.35-py3-none-win_amd64.whl   # 官方纯 CPU（约 6.8 MB，LLAMAFILE）
└─ cuda12/
   ├─ llama_cpp_python-0.3.35-py3-none-win_amd64.whl        # 官方 cu124（约 460 MB）
   └─ redist/  cublas64_12.dll（约 98 MB）
                 cublasLt64_12.dll（约 638 MB，cublas 硬依赖，不可删）
                 cudart64_12.dll（约 0.6 MB）
```

关键事实（务必理解，避免误判）：

1. **根目录那份 12.1 MB 的 `llama_cpp_python-0.3.35-py3-none-win_amd64.whl` 是纯 CPU 版，
   不是 CUDA 版**（无 `ggml-cuda.dll`、无指令集分档），作为便携环境的 CPU 兜底基线。
2. 官方 cu124 wheel **不自带 cuBLAS / cudart**，必须搭配 `redist/` 内的三个 DLL，否则
   报 `Could not find module llama.dll`。
3. 官方 cu124 wheel 的 CPU 后端编译进了 AVX-512 内核，在仅支持 AVX2 的 CPU 上会
   `0xc000001d` 非法指令崩溃。本模组在组装 CUDA 变体时用 CPU 变体的 `ggml-cpu.dll`
   （LLAMAFILE 运行时）覆盖它，形成 **hybrid**，AVX2 与 AVX-512 机型都安全。
4. **不是为 AVX / AVX2 / AVX-512 各打一个 wheel**：单一 wheel 内置 LLAMAFILE 运行时，
   加载时按本机 CPU 自动调度。实践 CPU 下限为 AVX2。
5. 官方 wheel 是 `py3-none`（ctypes 绑定按 DLL 加载），同一 wheel 可用于
   py3.10 / 3.11 / 3.12，版本相关依赖只有 numpy。

运行期变体解压到本模组 `work/variants/{cpu,cuda12}/`，以 `variants_stamp.json` 为戳，
变更才重新解压/组装；通用 wheel 解压到 `work/pylibs/`。这些 `work/` 产物不打包。

## 3. 根目录随包通用 wheel（cp312 便携环境实测）

| 包 | 版本 | 类型 |
|---|---|---|
| llama_cpp_python | 0.3.35 | `py3-none-win_amd64`（CPU 兜底；真正变体见 `llama_variants/`） |
| numpy | 2.5.3 | cp312 |
| lxml | 6.1.3 | cp312 |
| Pillow | 12.3.0 | cp312（视觉模型必需） |
| python-docx | 1.2.0 | py3-none-any |
| openpyxl | 3.1.5 | py3-none-any |
| python-pptx | 1.0.2 | py3-none-any |
| et_xmlfile | 2.0.0 | py3-none-any |
| XlsxWriter | 3.2.9 | py3-none-any |
| diskcache | 5.6.3 | py3-none-any（`llama_cpp.llama_cache` 硬依赖） |
| typing_extensions | 4.16.0 | py3-none-any（**不得锁 4.12.2**，会与 pydantic 2.13.x 冲突） |

jinja2 / markupsafe 由底座 `pbp.python_runtime`（PBP_Python_module_addon）的 offline_pkgs 提供。

> 本机 Python 3.11 中 pip 会自动选兼容版本（numpy 1.26.4、lxml 5.3.0、Pillow 10.4.0、
> python-docx 1.1.2），属正常现象；探测器只检查"能否真正 import"，不强制版本一致。

## 4. 缺包时如何补齐（只下载 win_amd64 预编译，不源码编译）

- **v0.2.0**：在 ModuleAddons → Eternal-Sofia → 子面板「🧰 Wheel 自动交换器」点"一键补齐"，
  或用「⚡GPU 加速变体」卡补齐 CUDA 变体与 redist。下载顺序固定：
  官网 PyPI/GitHub Release → 清华镜像 → 阿里镜像。
- **v0.1.0**：本版本不含 Wheel 自动交换器插件；若变体缺失，请升级 v0.2.0，或手动放置：
  - CPU wheel：`https://github.com/abetlen/llama-cpp-python/releases/download/v0.3.35/llama_cpp_python-0.3.35-py3-none-win_amd64.whl`
  - cu124 wheel：`https://github.com/abetlen/llama-cpp-python/releases/download/v0.3.35-cu124/llama_cpp_python-0.3.35-py3-none-win_amd64.whl`
  - CUDA12 redist：PyPI 包 `nvidia-cublas-cu12`（取 `cublas64_12.dll`、`cublasLt64_12.dll`）
    与 `nvidia-cuda-runtime-cu12`（取 `cudart64_12.dll`）。

## 5. 重要说明

- 只取 **win_amd64** 预编译 wheel / 运行库，**不要源码编译**（不同机器 C 库差异会导致结果不一致）。
- 模型权重（GGUF）不放在本目录，放置位置见模组根目录 `README_MODELS.md` / 主 README §3.3。
- 未安装任何 llama wheel 时，本模组的确定性规则报告、self_check 仍正常工作：
  报告结论不依赖模型，模型只负责语言润色。
- 因 CUDA redist 中 `cublasLt64_12.dll` 约 638 MB，**Addon 体积约 1.2 GB**，独立分发、不入主包。
