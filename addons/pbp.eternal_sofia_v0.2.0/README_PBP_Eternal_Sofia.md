# Eternal-Sofia · PBP-BKT offline LLM inference module

> **Bilingual edition / 双语版本**：本文件英文译文在前、中文原文在后；译文为机器辅助参考译文，若与中文原文有歧义，以中文原文为准。
> The English translation appears first, followed by the original Chinese text. The translation is machine-assisted for reference; the Chinese original prevails.


**Addon**: `pbp.eternal_sofia` v0.2.0 (system capability layer/offline inference engine, including Eye-Of-Sleuth vision, Wheel automatic switcher, GPU variant engine and hybrid CPU backend)
**Plugins**：`pbp.llm.model_qwen35_2b`、`pbp.llm.model_qwen3_17b`、`pbp.llm.reader`、`pbp.llm.office`、`pbp.llm.eye_of_sleuth`、`pbp.llm.model_qwen3_vl_2b`、`pbp.llm.model_qwen25_vl_3b`、`pbp.llm.wheel_switcher`
**Protocol**: MIT (see `LICENSE` for details) **Adaptation**: PBP-BKT v2.4.0 / v2.4.1 Addon protocol (manifest schema `2.4.0`)
**Operating mode**: The whole process is offline, student data does not leave the machine; the inference service only monitors `127.0.0.1:5010`.

---

## 〇. Origin of naming——Why is it called Eternal-Sofia?

This module is not called "LLM Engine" or "AI Analyzer", but called **Eternal-Sofia**.

Sofia is a fork project of PolarBluePanther designer Alexey - a project using Qwen3-1.7B and Qwen3.5-2B
Fine-tuned AI companion. That project was not completed, but Sofia’s training manual, Conda environment (`lf-qwen35`, `merge_env`),
Model weights, and all the pitfalls that have been stepped on (`--no-mtp`, `extra_special_tokens`, transformers versions are compatible),
In the process of connecting the BKT project to offline LLM, he helped again and again.

Without the environment and experience accumulated from the Sofia project, it would have been impossible to successfully convert these two GGUF models in one afternoon.
Although Sofia failed to become herself, she lived in PBP-BKT in another way - becoming the soul of this offline reasoning engine.

**Eternal-Sofia, meaning "Eternal Sofia". **

> *"She helps me time and time again."*
> *"Eternal-Sofia—Although she is unfinished, she is immortal in another way."*

---

## 1. What does it do (one minute to understand)

Without changing the core algorithm of BKT, a **completely offline** AI capability layer is added to PBP-BKT:

1. **Study report polish**: Convert the mastery probability calculated by BKT into a "teacher's voice" class overview/single student detailed evaluation.
2. **File import (reader)**: Upload Word/Excel/PPT, and automatically extract student lists and knowledge points.
3. **Office export (office)**: Generate tracking results into Word reports, Excel probability matrices (including conditional colors), and PPT teaching reports.
4. **Python environment three-level automatic detection (new in v2.1)**: Actively run Python 3.12 / 3.11 / on the local machine when inference is not enabled.
In Anaconda, press requirements to detect dependencies; when the machine does not meet the requirements, it will automatically link to the official `pbp.python_runtime`
**Portable Python 3.12** for the base module; the inference box is locked when neither is available (deterministic reporting is not affected).
5. **GPU hardware detection + instruction set adaptation (v0.2.0 fixes historical problems)**: `nvidia-smi` recognizes NVIDIA graphics cards;
⚡GPU checkbox checked = `n_gpu_layers=-1` full layer offload, unchecked = 0 pure CPU. **No more pressing AVX/AVX2/
AVX-512 each has one wheel** - a single wheel has built-in **LLAMAFILE runtime**, which is automatically scheduled according to the local CPU when loading.
Instruction set; the GPU variant uses the official cu124 wheel and overrides its CPU backend (the official CUDA wheel's
The CPU backend triggers a `0xc000001d` illegal instruction on CPUs that only support AVX2). The actual CPU lower limit is AVX2; check GPU
If CUDA initialization fails, the CPU will still be automatically rolled back. See §3.4 / §3.5 for details.
6. **💡 Thinking switch + word-by-word streaming (new in v2.1)**: Models that support thinking can turn "thinking" on and off with one click, and the internal reasoning is independent
The thinking panel is presented verbatim, and the formal answers pop up verbatim in the output box (SSE); the hard verification only looks at the formal output, and if there is any violation, the streamed text will be cleared
The template is changed as a whole, and the original text of the model continues to be written into the "View Model Original Output" window. See §4.1 for details.
7. **Cross-module read-only linkage (new in v0.1.0)**: When generating a report, automatically read-only collection through the main program registry **Graybox plug-in** (switch, α, Monte Carlo μ/σ/CI95/number of unstable cells), **Primary school subject bridging** (current subject, core literacy dimension evaluation and confidence), **Two-dimensional D3 Charts** and **Three-dimensional vector charts** (the main program translates the rendering data into a pure text mapping table, and the pure text model can also "view pictures"). For models that do not support vision, go to "main program translation"; for models that support vision, mark "👁 Recognizable visual drawing" on the model card. Linkage only reads and does not write to other modules, and only writes data when it is available, never fabricating it.

### Model red line (the most important one in v0.0.1)

The **1.7B–2B native pre-trained model is used without any fine-tuning in the academic field**. Therefore:

- **LLM does not perform open diagnosis or speculate on information outside the data**;
- All **levels, weaknesses, and early warning lists are generated by the deterministic rule layer `rule_mapper.py` (non-AI)**;
- LLM only does **language polish** of "structured BKT data → teacher tone copywriting";
- Output is post-validated by `output_guard.py` and out of bounds (referring to classroom performance, attitude, intelligence, or making up information that does not exist in the data
name/probability) is immediately discarded and downgraded to a deterministic template straight out.

```
BKT 精确结果
   │
   ▼
rule_mapper（确定性，非 AI）：P≥0.8 熟练 / 0.4≤P<0.8 基本掌握 / P<0.4 未掌握
   │
   ▼
prompt_builder（固定槽位填充，硬约束"禁止添加数据外信息"）
   │
   ▼
LLM 仅润色（50–150 字）
   │
   ▼
output_guard 校验 ── 越界 ──▶ 降级模板直出
```

For example: the model says "Zhang San has mastered the [linear equation of one variable] with a probability of 0.32, but has not mastered it. It is recommended to practice more" is **qualified**;
Saying "Zhang San is active in class and has a strong interest in mathematics" is **out of bounds** (there is no classroom performance field in the data) and will be intercepted.

---

## 2. Architecture: 1 Addon + 4 Plugins

| Layer | ID | Responsibility |
|---|---|---|
| **Addon (capability layer)** | `pbp.eternal_sofia` | Model registration/discovery, inference sub-process management, OpenAI compatible services, Prompt, rule layer, output verification, file pipeline, **Python environment three-level detection**, **GPU detection/switch**, status |
| Plugin | `pbp.llm.model_qwen35_2b` | Qwen3.5-2B model declaration (`--no-mtp`, 8192 context, high precision) |
| Plugin | `pbp.llm.model_qwen3_17b` | Qwen3-1.7B model declaration (regular Transformer, 4096 context, low memory) |
| Plugin | `pbp.llm.reader` | Word / Excel / PPT analysis (`file_reader`) |
| Plugin | `pbp.llm.office` | Word / Excel / PPT generation (`office_writer`) |
| Plugin | `pbp.llm.eye_of_sleuth` | Vision model photo scoring (Eye-Of-Sleuth, vision model + mmproj required) |
| Plugin | `pbp.llm.model_qwen3_vl_2b` / `pbp.llm.model_qwen25_vl_3b` | Visual model declaration (GGUF main model + `mmproj` projector) |
| **Plugin (dependency management)** | `pbp.llm.wheel_switcher` | **Wheel automatic exchanger**: List the wheel requirement table according to the selected model, detect offline packages and actual imports, and complete them with one click (local priority, if missing, press Official website→Tsinghua→Alibaba to download) |

Addon is a "naked core": it does not have any built-in models or format processing; you get which capabilities you get by enabling the Plugin.

> **Text/visual models share the same set of reasoning wheels (the design premise of wheel_switcher)**: `llama_cpp_python`
> Is **the same wheel** (the difference between plain text and visual models is only in the additional `mmproj` projector between the GGUF main model and the visual model;
> Visual versus plain text relies on Python only **more than Pillow (PIL)**). The so-called "variants" are distinguished by operating environment, not
> Distinguish by model type:
> - **CPU variant** (`offline_pkgs/llama_variants/cpu/`): Official pure CPU wheel, CPU backend uses LLAMAFILE
> When running, automatically schedule according to AVX/AVX2/AVX-512 when loading (no need for three sets of wheels).
> - **CUDA12 variant** (`offline_pkgs/llama_variants/cuda12/`): official cu124 wheel + `redist/`
> CUDA12 cuBLAS/cudart (`cublas64_12.dll`, `cublasLt64_12.dll`, `cudart64_12.dll`) within
> and override to **hybrid** with `ggml-cpu.dll` of the CPU variant when assembling (otherwise the official CUDA wheel's CPU backend
> Crash on AVX2 models with illegal instructions).
>
> In the same running environment, text/visual models share the same variant, usually only one difference is Pillow, see §3.4 / §3.4.1.
**Plugin does not allow `import eternal_sofia`** (red line X5) and only communicates with Addon through `registry.call`.

### Capability Matrix

| Function | Depends on Plugin | Without this Plugin |
|---|---|---|
| Switch/load multiple GGUFs (Qwen3.5-2B, Qwen3-1.7B and other automatic recognition models) | Two model plug-ins (+ automatic recognition) | There is engine but no model, AI polishing is not available |
| AI learning report polishing | Any model plug-in | Automatically downgrade to deterministic template straight out |
| Import Word/Excel/PPT | reader | Can only manually enter/import configuration table |
| Export Word/Excel/PPT | office | Can only be exported with JSON/CSV |
| Deterministic rule reporting | None (included with Addon) | **Always available**, does not depend on the model |
| Automatic discovery of native Python environment | None (Addon comes with it, does not rely on the base) | Continue to try portable Python 3.12 |
| GPU acceleration switch | None (Addon comes with it, only recognizes NVIDIA) | No N card / CUDA is too low / automatically locks the CPU when the wheel is incompatible |

---

## 2·5. Cross-module linkage (v0.1.0)

`eternal_sofia/integration_context.py` is a read-only collector: before generating the report, the runtime (not `on_load`) reads the results of other plug-ins through `registry.call(全名, ...)`, inserts prompt words into the "source of fact that must be used" block, and sends the `integration` event to the panel in the SSE stream (rendering the linkage logo).

```
灰箱 addon（get_state/run_monte_carlo）── 开关、α、μ/σ/CI95、不稳定单元格数
小学桥接（active_subject/evaluate_literacy）── 学科、核心素养维度、维度置信度
二维 D3 图表（学生行/知识点 item_stats）── 平均掌握
三维 chart3d（build_matrix）── 三档色带统计（绿≥0.80 / 黄[0.40,0.80) / 红<0.40）
        │  全部只读、仅用本会话数据，不触发任何计算
        ▼
  integration_context 汇总 → 提示词事实块（含“输出格式覆盖指令”）
        ▼
  LLM 润色：班级总览 / 单生详评（单生时素养与三维按该生过滤）
        ▼
  output_guard 校验 → 越界整体换模板（不出现“一半 AI 一半模板”）
```

- Pure text model: The main program translates the chart rendering data into a text mapping table (same origin as the chart), and LLM reads the table directly.
- Visual model: The model card is marked "👁 Recognizable visual drawing"; otherwise, marked "📝 Unable to recognize visual drawing (plain text)".
- Single student report: `_student_filtered` Filter the BKT results according to the student, the three-dimensional matrix is reduced to 1 student, and the literacy is calculated according to the student.
- Boundary: only reads and does not modify the parameters/status of any module; when a module is not enabled/has no data, this block is automatically omitted and will never be fabricated.

---

## 3. Installation

### 3.1 Place the module (identified in both locations, "internal + parent directory" is foolproof)

- Recommended: put it in the `addons/` directory** of **bkt_app, or
- Plug-in: placed in the parent directory of the same level as **bkt_app** (parallel with `PBP_Python_module_addon`).

After decompression, the top-level directory is named `pbp.eternal_sofia_v0.2.0`, and `manifest.json` is located directly below it.

### 3.2 Prerequisite: base module (strong dependency) and third-level Python detection

This module declares dependency on `pbp.python_runtime >=0.1.0,<1.0.0`
(i.e. `PBP_Python_module_addon_v0.1.0`, providing portable Python 3.12).

**Starting from v2.1, the inference environment is automatically detected according to level three, and the local machine is given priority (fast startup, no need for offline installation)**:

1. Native Python 3.12 (`%LOCALAPPDATA%` standard installation / `py` launcher);
2. Native Python 3.11;
3. Native Anaconda/Miniconda (common paths such as `F:\anaconda3`).
Native candidates must **real import succeed** (`llama_cpp` will actually import to verify that the DLL is loadable),
Select only if all dependencies are complete;
4. None of the above are satisfied → Automatically link `pbp.python_runtime`'s **Portable Python 3.12**,
When using it for the first time, unzip the wheel of `offline_pkgs/` to this module `work/pylibs/`.
In-process injection via `_py_bootstrap.py` (embeddable Python's `._pth` will ignore
`PYTHONPATH`, so the boot script must be used); **Do not change the system PATH, do not write the registry, and leave no residue**;
5. Neither is available → lock the inference box and display it
   `❌️本机 Python 环境不支持，未检测到官方便携式 Python312 环境，GGUF 推理不可用`，
Functionality other than deterministic reporting/file import and export is not affected.

Select the local environment display `🟢 本机 Python X.Y — 已就绪`; drop to the portable environment display
`🛡️本机 Python 环境不支持，已使用官方便携式 Python312 环境`。

### 3.3 Place the model (not packaged in zip)

zip **does not include** GGUF weights (~1.9–2.1 GB each). Please bring your own and place it (choose a location, multi-level search):

1. `pbp.eternal_sofia_v0.2.0/models/`
2. `…/models/gguf/`
3. Module root directory (same level as manifest)
4. The **parent directory** of the module (same level as bkt_app)
5. `models/`, `models/gguf/` of the parent directory
6. Up to 4 more levels of `models/`, `models/gguf/`

Required file name:

| Plug-in | File name | Size | Notes |
|---|---|---|---|
| qwen35_2b | `Qwen3.5-2B-Q8_0.gguf` | ≈1.92 GB | `--no-mtp` is required when converting, 8192 context |
| qwen3_17b | `Qwen3-1.7B-Q8_0.gguf` | ≈2.07 GB | Regular Transformer, 4096 Context |

> The copyright of the model weights belongs to the original author (Tongyi Qianwen, etc.). This module only provides loading capabilities.

#### Multiple GGUFs and model switching

- The above directory can be put into multiple GGUFs at the same time. Area ② of the panel "**Model Switch**" uses a **drop-down menu** to list all available models:
- Models registered by the model Plugin (Qwen3.5-2B, Qwen3-1.7B) with customized parameters (ctx/threads/no_mtp), card annotation `Plugin`;
- Additional `*.gguf` not registered by any model Plugin will be **automatically recognized** (labeled `自动识别`, internal id is `generic::<文件名>`),
Start with general default parameters (ctx=4096, threads=4, pure CPU, load MTP); if a model requires customized parameters (for example, `--no-mtp` is required),
Please create a new model declaration modeled after the existing model Plugin.
- After selecting, click "**Load/Switch Model**": The backend** first terminates the old model sub-process, confirms that the 5010 port is released, and then loads the new model**,
Only one model resides in memory at the same time, and switching does not require restarting the main program.
- If the new model fails to load (`llama_cpp` wheel is missing, GGUF is missing, etc.):
- The failure occurred before stopping the old service (return early due to missing dependencies/files) → **Old model continues to run**, pull down the "current" mark to restore to the actual running model;
- The failure occurs after the old service has been stopped (the process exited after starting) → the service is left blank to avoid UI inconsistency with reality.
- The "**Uninstall Model**" button terminates the child process and confirms the port release; automatically identifies and scans non-recursive subdirectories, and removes duplication by file name/absolute path.

### 3.4 Offline wheel, GPU variant and CPU instruction set adaptation (v0.2.0 final)

When the module is running, **do not do pip install**, but **unzip** the wheel to this module `work/`:

- The general office/analytics wheel is decompressed to `work/pylibs/` when used for the first time (use the wheel list as a stamp and re-decompress it after changes),
The portable Python 3.12's `sys.path` is then injected through `_py_bootstrap.py`; the native Python candidate probes it directly.
No changes will be made to the existing environment.
- **Inference llama wheel walking alone `work/variants/`**: CPU variant solution to `work/variants/cpu/`,
The CUDA12 variant solves to `work/variants/cuda12/` (also stamped with `variants_stamp.json`),
Only inject `llama_cpp/lib` of the corresponding variant into the child process when loading the model, **not polluting** general pylibs.

**Comes with the package of verified universal wheel (cp312 portable environment)**:

| package | version | type |
|---|---|---|
| llama_cpp_python | 0.3.35 | `py3-none-win_amd64`, the root directory retains a copy of the CPU wheel; the real CPU/GPU variant is in `offline_pkgs/llama_variants/` (see below) |
| numpy | 2.5.3 | cp312 |
| lxml | 6.1.3 | cp312 |
| Pillow | 12.3.0 | cp312 (required for vision model) |
| python-docx | 1.2.0 / openpyxl 3.1.5 / python-pptx 1.0.2 | py3-none-any |
| et_xmlfile | 2.0.0 / XlsxWriter 3.2.9 | py3-none-any |
| typing_extensions | 4.16.0 (**Must not lock 4.12.2**, will conflict with pydantic 2.13.x) | py3-none-any |
| diskcache | 5.6.3 (`llama_cpp.llama_cache`'s **hard dependency**, missing means import fails) | py3-none-any |
| jinja2 3.1.6 / markupsafe 3.0.3 | Provided by offline_pkgs of base `pbp.python_runtime` | |

> **Version differences in native Python 3.11 are normal**: pip will automatically select a compatible version in cp311
> (numpy 1.26.4, lxml 5.3.0, pillow 10.4.0, python-docx 1.1.2). The detector only checks
> "Can it really be imported?" does not force version consistency. The official llama wheel is `py3-none` (ctypes binding is loaded as DLL),
> The same wheel can be used for py3.10/3.11/3.12, and the version-related dependency is only numpy.

#### 3.4.0 GPU variant directory and hybrid assembly (included with package starting from v0.2.0)

`offline_pkgs/llama_variants/`：

```
llama_variants/
├─ cpu/    llama_cpp_python-0.3.35-py3-none-win_amd64.whl   # 官方纯 CPU（约 6.8 MB，LLAMAFILE）
└─ cuda12/
   ├─ llama_cpp_python-0.3.35-py3-none-win_amd64.whl        # 官方 cu124（约 460 MB）
   └─ redist/  cublas64_12.dll（约 98 MB）
                 cublasLt64_12.dll（约 638 MB，cublas 硬依赖，不可删）
                 cudart64_12.dll（约 0.6 MB）
```

Three key facts confirmed by actual measurements on this machine (correcting misjudgments in the old version):

1. **The old 12.1 MB manual wheel in the root directory is a pure CPU version, not a CUDA version** (without `ggml-cuda.dll`,
No instruction set binning). It continues to be the baseline CPU for portable environments.
2. **Official cu124 wheel does not come with cuBLAS/cudart**, and its `ggml-cuda.dll` hard dependency
`cublas64_12 / cublasLt64_12 / cudart64_12`; If the runtime library is missing, report directly
`Could not find module llama.dll`. These three DLLs are placed in `redist/` and injected into the search path along with the variants.
3. **The official cu124 wheel’s CPU backend (`ggml-cpu.dll`) is compiled into the AVX-512 kernel**, in
The CPU_Mapped path will be executed unconditionally; on CPUs that only support AVX2 (i9-13900H and other 12/13/14 generation consumer-grade,
On most laptops, **`0xc000001d` illegal instruction crashes** immediately after offloading the model layer to the GPU.

**hybrid fix (definitive)**: Preserve `ggml / ggml-base / ggml-cuda / llama / mtmd` for cu124
DLL and redist, **only use pure CPU official wheel `ggml-cpu.dll` (about 0.86 MB, LLAMAFILE runtime scheduling,
AVX2 secure) overrides the CUDA version of `ggml-cpu.dll` (~0.96 MB)**. Both are 0.3.35 and have the same ABI.
Hybrid actual measurement: i9-13900H (AVX/AVX2 ✔, AVX-512 ✘) + RTX 4050 Laptop, Qwen3.5-2B
The 25/25 layer is all offloaded, loading, dialogue, and exit EXIT=0 are all normal.

#### The truth about "three instruction set dynamic selection"

Instead of having a wheel each for AVX / AVX2 / AVX-512, instead:

- **Instruction Set Layer**: The official wheel has built-in **LLAMAFILE runtime**, which automatically selects the kernel according to the native CPU when loading.
(Native system_info is `AVX=1 AVX2=1 F16C=1 FMA=1 LLAMAFILE=1`, no AVX512 line). hybrid let
The CUDA version of the CPU backend also uses LLAMAFILE, making it safe on both AVX2 and AVX-512 models. **Practical CPU lower limit is AVX2**.
- **Device Layer**: The detector detects the CPU variant and CUDA12 variant for each candidate interpreter separately
(`llama_supports_gpu_offload()` with enumerated CUDA devices), the GPU checkbox is only available in "There are N cards + the environment
Can be checked when "CUDA variant + redist" is selected.
- When GPU is checked `n_gpu_layers=-1` (full layer offload), if not checked it is 0; CUDA initialization fails first in the service
Rebuild with CPU (`GPU_FALLBACK_CPU`). If the process exits directly, the entire launcher process will be restarted.

> Since `cublasLt64_12.dll` in CUDA redist is about 638 MB, the volume of this Addon is about 1.2 GB**; the Addon is independent
> Distributed and not included in the main package. Ordinary users do not need to carry these runtime libraries when they only use plain text/CPU.

#### Clean whiteboard VC++ runtime library (`offline_pkgs/_vc_runtime/`, v0.2.0 repair)

Clean Windows 10/11 whiteboard without VC++ 2015–2022 redist (such as i3-4170 offline mockup), in a portable
Under Python 3.12, `import llama_cpp` will fail to load the DLL (WinError 126 / `Could not find module`).
Recursive PE import parsing (`verify/pe_imports.py`) confirms that the runtime library that is on the chain but missing from the clean system is:

| DLL | Who is implicitly dependent on | Does embedded Python come with it? |
| --- | --- | --- |
| `vcomp140.dll` (OpenMP) | `ggml-base.dll`, `ggml-cpu.dll` | **No (key root cause, missed in the old version)** |
| `msvcp140.dll` (C++ Standard Library) | All llama/ggml DLLs | No |
| `vcruntime140_1.dll` | All llama/ggml DLL | No (completed to lib with the package) |
| `vcruntime140.dll` | All llama/ggml DLL | Yes (embedded python.exe always exists in the same directory) |

`_vc_runtime/` comes with a full set of 9 MSVC runtime libraries (the top 4 + `msvcp140_1/2`,
`msvcp140_atomic_wait`、`msvcp140_codecvt_ids`、`concrt140`）。`python_env_detector`
Pass them during decompression/detection via `_deploy_runtime_sweep()` **unconditionally** (unaffected by wheel stamp cache hits)
Overlay deployment to all actual load points:

- `work/pylibs/llama_cpp/lib/`、`work/pylibs/bin/`
- `work/variants/cpu/llama_cpp/lib/`、`work/variants/cuda12/llama_cpp/lib/`

The ctypes loader starts with `llama_cpp/lib` full path `LoadLibrary` and `add_dll_directory`, Windows first
The loaded DLL's own directory resolves implicit dependencies, so there is no need to install redist on the system or rewrite the base Python module.
Verification method (clean search strategy excluding System32): `verify/clean_runtime_verify.py` (embedded
Portable Python run: `<便携python> verify/clean_runtime_verify.py`) - before fix
`ggml-base.dll` restricted loading reports `err=126`, after repair vcomp140/msvcp140 are loaded from addon lib,
Embedded Python actual test `llama_backend_init()` successful, `OPENMP=1 LLAMAFILE=1 AVX2=1`.

### 3.4.1 Wheel automatic exchanger (`pbp.llm.wheel_switcher`, new in v0.2.0)

Located in the "Subpanel Plugin" drop-down of the Eternal-Sofia panel on the ModuleAddons tab, named
"🧰 Wheel Automatic Switcher / Wheel Switcher", officially signed `PBP-OFFICIAL-LLM-WHEEL-SWITCHER`.
It only does dependency management and does not participate in any reasoning or model loading.

- **Produce demand table by model**: After selecting the model, display the wheels required for the model - plain text = core 6 items
  （llama_cpp / numpy / diskcache / jinja2 / markupsafe / typing_extensions）；
Then +Pillow the visual model; check "Document Parsing/Export" and add docx/openpyxl/pptx/lxml/PIL.
- **Two-layer detection**: ① Offline wheel (scan the Addon and the base `pbp.python_runtime` at the same time
`offline_pkgs`); ② Actually available - directly reuse the authoritative detection results of `python_env_detector`
(native 3.12/3.11/Anaconda real import, or portable Python via `_py_bootstrap` injection
`work/pylibs` post-detection; llama_cpp will actually load the DLL) without creating additional detection logic.
- **One-click completion/automatic exchange** (`fill_missing` / `auto_switch`):
- Local priority: the existing wheel is returned directly; in the portable environment, re-decompress `offline_pkgs` into
`work/pylibs` (resolved only when the wheel list stamp changes), used in the local environment
`pip install --no-index --find-links` Offline installation;
- Local missing and then reconnecting: fixed order **Official website PyPI → Tsinghua image → Alibaba image**, use pip
Native Python execution `pip download --no-deps --only-binary=:all:`, downloaded wheel
Also falls into this Addon `offline_pkgs/`, which can be reused offline later;
- Portable embed Python without pip, **only responsible for offline decompression, and does not participate in online downloads**.
- When switching text/visual models, because the llama wheel is universal, there is usually only one difference: Pillow.
- **⚡GPU accelerated variant card (new in v0.2.0)**: In addition to producing a demand table by model, the panel also has a GPU variant card.
Check item by item and show **CPU variant wheel / CUDA12 variant wheel / cuBLAS·cudart redist / hybrid assembly /
Empirical GPU availability (real import and enumeration of CUDA devices)**, showing both GPU model and CPU instruction set
(`AVX ✔ / AVX2 ✔ / AVX-512 ✘`). If anything is missing, you can click "One-click completion" (`get_variant_status` /
`fill_gpu_variant`): Automatically download the official cu124 wheel + pull CUDA12 redist from PyPI (also press
Official website → Tsinghua → Ali sequence), and use the CPU variant `ggml-cpu.dll` to complete the hybrid assembly; only download win_amd64
Precompiled products, not source code compilation.

### 3.5 GPU hardware detection and switching

- Only recognizes **NVIDIA** (`nvidia-smi`, this command does not exist when there is no N card; automatic replacement
`C:\Windows\System32\nvidia-smi.exe` and other common paths);
- Parse driver/CUDA version from nvidia-smi header (does not depend on `--query-gpu=version`,
This field does not exist on some old drivers), and is only allowed to be turned on for CUDA major versions **≥ 12**;
- Five states: `available` (can be checked) / `cuda_too_old` (CUDA is too low, gray lock) /
`no_nvidia_gpu` (no N card, gray lock) / `detect_failed` (detection failed, gray lock) /
`no_cuda_wheel` (**There is an N card but there is no available CUDA variant/redist/hybrid in the current environment, gray lock**; available in Wheel
The automatic swapper "⚡GPU accelerated variant" card can be completed with one click, see §3.4.1);
- The detection is only run once and cached; the switch is essentially `n_gpu_layers`: **-1 = offload all layers to the GPU,
0 = Pure CPU**; the model needs to be reloaded after switching the switch to take effect;
- Double-layer fault tolerance: if the CUDA construction within the service fails, it will be rebuilt with the CPU first (print `GPU_FALLBACK_CPU`);
If the process exits directly (including the `0xc000001d` illegal command on AVX2 models), the launcher will identify the mark and then use the CPU
Restart the whole thing. As of v0.2.0 GPU variants are hybridized, and illegal instructions for AVX2 models have been eliminated at the assembly stage.

---

## 4. Use

Select "Eternal-Sofia" from the drop-down list of the **ModuleAddons tab** of the main program to open the engine panel:

0. **⓿ Running environment (new in v2.1)**: The environment status bar displays three levels - 🟢 Native Python is ready (green) /
🛡️ Used official portable Python 3.12 (blue) / ❌️ Inference not available (red, locked model loading);
The candidate table lists the version, inference/office dependencies, and GPU capabilities of each candidate interpreter; ⚡The GPU acceleration checkbox is only available on
It can be checked if the hardware and CUDA variant (wheel + redist + hybrid assembly) meet both requirements, otherwise it will be gray-locked and the reason will be displayed (no N card / CUDA driver is too low / missing CUDA variant or redist); missing parts of the variant can be filled with the Wheel automatic swapper.
1. **Engine status**: Displays whether the Python source, llama_cpp, 5010 service, reader/office are ready; can be manually refreshed/self-checked/
Start the mock protocol self-test service/stop the service.
2. **Model switching**: The drop-down menu lists all registered models and automatically recognized GGUFs. After selecting, click "Load/Switch Model"
(The old model will be unloaded first, the 5010 port will be released, and then the new model will be loaded. The first loading will be slower); the card below shows whether the GGUF is in place,
Size, recommended memory, ctx, whether no_mtp. It is also possible to "unload the model".
3. **Report generation**: First complete a round of BKT calculation on the main interface, select "Class Overview/Single Student Detailed Evaluation" and click "Generate Report".
The panel will display the deterministic fact table (class average, grade, and weak marks for each knowledge point) and the final copy, with the source marked
   （`模型润色（已校验）` / `越界已拦截→模板` / `确定性模板`）。
4. **File import**: Select Word/Excel/PPT → parse and preview. You can download the JSON and check it before manually importing the configuration table.
5. **Office Export**: Select docx/xlsx/pptx, file name, whether to contain AI paragraphs → generate and download with the browser.
6. **Sub-panel**: Pull down to open two model cards, reader, and office panels separately.

### 4.1 💡 Think switch, SSE verbatim flow and flow guard (v2.1)

The report generation card has a new **"💡 Thinking"** button (located to the right of "Generate Report"), and an independent
**Thinking Panel** (located between the fact table and "Output", collapsed by default).

- **Switch Behavior**: Click to open thinking (button changes to `💡 思考：开`, `aria-pressed=true`, automatically expands the thinking panel),
Click Guansi Si again (collapse the panel). **The button for models that do not support thinking (such as Qwen3-1.7B) is grayed out**,
Hint `（当前模型不支持 / N/A）`, gated by model metadata `supports_thinking`.
- **Thinking and text split**: Internal reasoning of the model (`<think>…</think>` or independent `reasoning_content`
field) flows into the **Thinking Panel** verbatim; the formal answer flows into the **Output Box** verbatim.
- **Thoughts will never be sent for verification**: Words such as "attitude/personality" may be repeated in the thoughts, so **the content of the thoughts will never be entered.
`output_guard`, does not enter the formal output**; hard interception only monitors the formal output.
- **Verbatim Streaming (SSE)**: The main program `/api/addon/stream` pushes the Addon event directly to the browser,
The sequence of events is
  `facts → capability → think_start → think_chunk* → think_end → output_start →
output_chunk* → output_end`（违规时在正文流中插入 `guard_triggered`, then the original text of the model
Change `output_raw_chunk`).
- **Follow Hard Guard (only look at official output)**: Do two cheap checks block by block (out of bounds word substring, length). Once a certain piece
If there is a violation, **immediately clear the entire leaked official text and replace it with a deterministic template** (put an end to "half AI and half template"),
The connection continues, the model continues to be generated, and the subsequent original text is only written in the "View model original output" box; probability fabrication/fictitious names, etc.
Checks that require context are still performed once at the end of the stream for the complete body.
- **View model original output**: `<details>` Collapse box, not expanded by default; automatically expanded when interception is triggered. box contained
**"Unverified · AI generated"** Annotation and bilingual in Chinese and English ⚠️ Identify warnings for troubleshooting "why it was intercepted".
- **2B The secret behind the out-of-control thinking of small models**: After starting to think, if the model is repeatedly drafted within the thinking budget and is not closed for a long time
(`finish=length` and the text is empty), the system automatically ** turns off thinking and reruns only the text ** to ensure that the official output must be
Real content; the thinking panel retains the generated reasoning, the result is marked `llm_truncated` and prompts "The model is thinking too long and is thinking"
The stage has been truncated, and the text has been automatically generated without thinking."
- **No interruption when switching tabs**: The generation is performed in the background (the SSE connection is resident with the panel, switch to VectorGraphics/
FakeShellOutput will not stop when it comes back), no need for "please stay on this page".

> Key implementation: `create_chat_completion` of `llama_cpp_python 0.3.35` is not accepted
> `chat_template_kwargs`, so the server uses **Jinja self-rendering model embedded chat template**
> (`render_chat_prompt`) + underlying `create_completion` original stream + `_RawThinkSplitter`
> Cut thinking/text; the front end is composed of `client.ThinkStreamSplitter` compatible with `reasoning_content` and
> content marks both channels inline.

---

## 5. Verification / Self-test

The module has a built-in offline acceptance script (does not rely on the external network):

```bat
verify\run_verify.bat              :: 不启动推理服务
verify\run_verify.bat --server     :: 额外启动 mock 服务校验 OpenAI/SSE 协议
```

The "🧪 self-check" on the panel calls `self_check`: the hard check is E7/E8/X3 (rule threshold, out-of-bounds interception, only listen to local),
llama_cpp, GGUF, portable Python, etc. are **optional enhanced warnings** (missing only downgrades, does not affect deterministic reporting).

Acceptance coverage (corresponding to planning §8):

| Group | Content |
|---|---|
| E1 | manifest compliance (addon + 4 plug-ins, schema 2.4.0, plug-in has no illegal fields) |
| E2 / M1 / M3 | Model plug-in registration; Qwen3.5 tag `no_mtp`, Qwen3 General |
| E4 / E6 | mock service health check, non-streaming, SSE, port release after stopping |
| E5 / E7 / E9 | Bare core deterministic report; threshold 0.85/0.55/0.30; exchange the two data and the conclusion will be exchanged |
| E8 | Cross-border evaluation interception, fabricated probability interception, compliance release |
| E10 | No N card / CUDA too low / GPU gray lock when detection fails (`n_gpu_layers=0`) |
| E11 | If the N card + CUDA variant (wheel + redist + hybrid) is complete and checked `n_gpu_layers=-1`; when any component is missing, it will be gray locked `no_cuda_wheel`, and the Wheel switch can be completed with one click |
| E12 | CUDA initialization fails and automatically rolls back to the CPU (`GPU_FALLBACK_CPU` within the service + restarts the entire launcher process); identifies illegal instructions `0xc000001d` / `-1073741795`; full-layer offload of AVX2 models after hybrid does not crash |
| E13 | The third-level detection candidate order is local priority; `ctypes` detects AVX/AVX2/AVX-512 (`IsProcessorFeaturePresent`); LLAMAFILE is automatically scheduled according to the local CPU when running; diskcache hard dependency; variant detection via `__PBP_LLAMA_PROBE__` Sentinel |
| E14 | Portable Python injected by `_py_bootstrap.py`; 🛡️ hidden copywriting; boot script exists |
| E15 | Lock the inference box and display ❌️ copy when neither native nor portable is available; load button disabled |
| R1 | xlsx analysis student × knowledge point (docx/pptx same link) |
| O1–O5 | docx/xlsx/pptx is generated and can be reopened |
|
| X1 | Do not modify or generate BKT inference code |
| S1 | Model capability bits: Qwen3.5-2B `supports_thinking=True`, Qwen3-1.7B `False` (buttons are grayed out) |
| S2 | Two sets of thinking segmenters (`ThinkStreamSplitter` / `_RawThinkSplitter`) at the front and back ends correctly segment across token boundaries |
| S3 | `render_chat_prompt` Jinja self-rendering + underlying `create_completion` + `reasoning_content` channel |
| S4 | Deterministic event sequence facts/output_start/output_chunk/output_end, no thinking event |
| S5 | Thinking budget is exhausted and only produces thinking → Automatically supplement the text without thinking (think opening and closing + text is not empty + llm_guarded) |
| S6 | The following hard guard is triggered once, the template is changed as a whole, and the original text is entered into the original frame (source=fallback_after_guard) |
| S7 | Panel with thinking button / Independent thinking panel / Original output AI warning / Front-end walk PBPAddon.stream |

---

## 6. Safety and red lines

- **X1 does not touch the BKT core**: This module only reads the BKT results (`state.lastResult`) and does not modify bkt_core.
- **X2 pure offline**: no external network requests; llama_cpp only loads local GGUF.
- **X3 local port only**: Inference service forces binding to `127.0.0.1/localhost/::1`, rejects other bindings.
- **X4 stops when disabled + stops when the page is closed**: ① When Addon is disabled/uninstalled `taskkill /T /F` terminates the child process and confirms the port release; ② Starting from v2.4.1, the model is strictly lazy loaded - only when the user clicks "Load/Switch Model", the 5010 service will not start if the panel is opened and does not click Load; when closing/refreshing the console page, the front end `sendBeacon` notifies `POST /api/addon/page_close` Recycle immediately; ③ If the browser discards the uninstall beacon when the tab is actually closed, the main program's **UI survival heartbeat (every 10s) + backend watchdog (no heartbeat for 40s)** will automatically `stop_server` after about 40s, and the new session `on_load()` will also first `cleanup_orphan()` clean up the residue on the same port. Internal SPA tag switching (FakeShell/VectorGraphics/ModuleAddons) does not trigger recycling.
- **X5 Hierarchical Isolation**: The plug-in only communicates with the host through the registry and does not reverse import Addon internals.
- The child process exchanges **pure data** (sentinel line `__PBP_WORKER_RESULT__`) through stdin/stdout, without passing functions/DOM.

---

## 7. Known limitations (v0.0.1, truthfully stated)

1. **Unpackaged GGUF**: The model needs to be put in by itself (see §3.3). AI polish is unavailable when not placed, other functions are normal.
2. **llama wheel has been provided with CPU / CUDA12 dual variant (v0.2.0 resolution)**: `offline_pkgs/llama_variants/`
Contains official pure CPU wheel (automatically scheduled by AVX/AVX2/AVX-512 when LLAMAFILE is running), official cu124 wheel and
CUDA12 redist, and use `ggml-cpu.dll` of the CPU variant to overwrite it as hybrid during assembly to solve the problem of the official CUDA wheel
Crash issue on AVX2 models `0xc000001d` (see §3.4). **Practical CPU lower limit is AVX2**; not verified for older CPUs.
Because `cublasLt64_12.dll` in redist is about 638 MB and Addon is about 1.2 GB in size, it is distributed independently and is not included in the main package. missing
When llama_cpp is used, polishing and downgrading are deterministic and straightforward; when the office library is missing, import/export prompts for installation without crashing.
3. **Signature whitelist (v2.4.1 included)**: 5 official signatures (`PBP-OFFICIAL-ETERNAL-SOFIA`,
`…MODEL-QWEN35-2B`, `…MODEL-QWEN3-17B`, `…LLM-READER`, `…LLM-OFFICE`) has been written
v2.4.1 Main program Pre-test and runtime whitelist, "⭐Official" is displayed inside Pre-test and main program.
The judgment caliber is "whitelist id + signature matching + manifest.official=true" and the three conditions are met at the same time.
4. **Token-by-token SSE to browser (v2.1 has been implemented)**: The main program has provided SSE agent
`POST /api/addon/stream`, panel received via `window.PBPAddon.stream("analyze_stream", …)`
Event flow, thoughts and text all pop out word by word (no longer front-end typing animation). Event sequence, thought switch, flow guard
See §4.1 with the "View Model Raw Output" window.
5. **CPU/GPU/Portable environments are end-to-end verified (v0.2.0)**: On i9-13900H (AVX/AVX2 ✔, AVX-512 ✘)
+ RTX 4050 Laptop (CUDA 13.0 driver) native, native Python 3.11 and official portable Python 3.12 two environments
All measured: Qwen3.5-2B 25/25 layer full offload, `device=gpu`, `gpu_layers=-1`, no fallback, normal dialogue,
Exit EXIT=0; CPU variant (`device=cpu, gpu_layers=0`) also works fine. Runtime via main program RPC + browser
Panel review: The GPU checkbox can be checked on AVX2 models, and the Wheel switch "⚡GPU accelerated variant" card has five all-green items and empirical enumeration
to 1 CUDA device. Not tested on older (AVX only/no AVX2) CPUs.

---

## 8. Directory structure

```
pbp.eternal_sofia_v0.2.0/
├─ manifest.json                 # Addon 清单（schema 2.4.0，强依赖 python_runtime）
├─ LICENSE                       # MIT + 第三方依赖声明
├─ README_PBP_Eternal_Sofia.md   # 本文件
├─ assets/                       # Eternal-Sofia 图标 png/ico
├─ mappings/
│  ├─ grade_thresholds.json      # 默认 3 档阈值（0.8/0.4，对应 E7 口径）
│  ├─ grade_thresholds_4band.example.json  # 4 档教研细分示例
│  └─ action_phrases.json        # 双语建议话术
├─ prompts/                      # 班级/单生/办公 三套槽位 Prompt
├─ eternal_sofia/                # Addon 引擎包
│  ├─ addon_entry.py             # 入口：注册 25 个方法（含 GPU/环境 5 个）+ analyze 一键流程
│  ├─ result_normalizer.py       # 真实结果/reader payload 归一化
│  ├─ rule_mapper.py             # 确定性规则层（等级/薄弱/预警）
│  ├─ prompt_builder.py          # 槽位填充
│  ├─ output_guard.py            # 输出后置校验（越界/编造拦截）
│  ├─ model_manager.py           # 模型注册、GGUF 多级搜索、外部 GGUF 自动识别
│  ├─ gpu_detector.py            # v2.1：nvidia-smi 状态检测、有效状态、n_gpu_layers；v0.2.0 精确双语文案（缺 CUDA 变体/redist 引导）
│  ├─ python_env_detector.py     # v2.1：本机/便携三级 Python 探测；v0.2.0：CPU/CUDA12 变体提取、LLAMAFILE 指令集判定、hybrid 组装、CPU 层探测、_deploy_runtime_sweep() 无条件补齐 VC++ 运行库(vcomp140)
│  ├─ _py_bootstrap.py           # v2.1：便携 Python 的 sys.path 注入引导（多路径，._pth 忽略 PYTHONPATH）
│  ├─ llm_server.py              # 5010 OpenAI 兼容服务（stdlib，--mock，GPU→CPU 回退）
│  ├─ server_launcher.py         # 子进程启动/健康轮询/停止/端口释放/变体注入/整进程 CPU 重启
│  ├─ client.py                  # 仅 loopback 的 HTTP/SSE 客户端
│  └─ sandbox.py                 # 便携 Python 子进程管道
├─ plugins/
│  ├─ pbp.llm.model_qwen35_2b_v0.1.0/
│  ├─ pbp.llm.model_qwen3_17b_v0.1.0/
│  ├─ pbp.llm.model_qwen3_vl_2b_* / pbp.llm.model_qwen25_vl_3b_*  # 视觉模型声明
│  ├─ pbp.llm.eye_of_sleuth_*    # Eye-Of-Sleuth 视觉拍照阅卷插件
│  ├─ pbp.llm.reader_v0.1.0/     # file_reader（docx/xlsx/pptx + parse_worker）
│  ├─ pbp.llm.office_v0.1.0/     # office_writer（docx/xlsx/pptx + write_worker）
│  └─ pbp.llm.wheel_switcher_v0.1.0/   # Wheel 自动交换器（需求表 + GPU 变体卡）
├─ models/                       # 放置 GGUF（不打包权重，见 README_MODELS）
├─ offline_pkgs/                 # cp312 通用 wheel + requirements.txt
│  ├─ _vc_runtime/               # 随包 9 个 MSVC 运行库（含关键 vcomp140，干净白板机 CPU 推理，见 §3.4.0）
│  └─ llama_variants/            # CPU / CUDA12 推理变体 + cuda12/redist（见 §3.4.0）
├─ work/                         # 运行期产物：pylibs、variants 解包、日志、戳文件（不打包）
├─ ui/                           # Addon 引擎面板 panel.html / panel.js（含 ⓿ 运行环境卡）
└─ verify/                       # verify_eternal_sofia.py（E1–E15）+ run_verify.bat
                                  # pe_imports.py（递归 PE 导入，找缺失 DLL）
                                  # clean_runtime_verify.py（干净白板机 VC++ 运行库自洽验证）
```

---

*Eternal-Sofia is based on PBP-BKT v2.4.1 Addon/Plugin protocol (manifest v2.4.0).
It is the system capability layer, and the four Plugins are the business function layer. The whole process is offline, local port, and the conclusion can be reproduced. *

---

<!-- ===== 中文原文 / Original Chinese Text ===== -->

# Eternal-Sofia · PBP-BKT 离线 LLM 推理模组

**Addon**：`pbp.eternal_sofia` v0.2.0（系统能力层 / 离线推理引擎，含 Eye-Of-Sleuth 视觉、Wheel 自动交换器、GPU 变体引擎与 hybrid CPU 后端）
**Plugins**：`pbp.llm.model_qwen35_2b`、`pbp.llm.model_qwen3_17b`、`pbp.llm.reader`、`pbp.llm.office`、`pbp.llm.eye_of_sleuth`、`pbp.llm.model_qwen3_vl_2b`、`pbp.llm.model_qwen25_vl_3b`、`pbp.llm.wheel_switcher`
**协议**：MIT（详见 `LICENSE`）　**适配**：PBP-BKT v2.4.0 / v2.4.1 Addon 协议（manifest schema `2.4.0`）
**运行方式**：全程离线，学生数据不出本机；推理服务仅监听 `127.0.0.1:5010`。

---

## 〇、命名由来——为什么叫 Eternal-Sofia

这个模组不叫 "LLM Engine" 或 "AI Analyzer"，而叫 **Eternal-Sofia**。

Sofia 是 PolarBluePanther 设计者阿列克谢的一个分支项目——一个用 Qwen3-1.7B 和 Qwen3.5-2B
微调出来的 AI 伴侣。那个项目没能做完，但 Sofia 的训练手册、Conda 环境（`lf-qwen35`、`merge_env`）、
模型权重、以及踩过的所有坑（`--no-mtp`、`extra_special_tokens`、transformers 版本兼容），
在这次 BKT 项目接入离线 LLM 的过程中一次又一次地帮上了忙。

如果没有 Sofia 项目积累下来的环境和经验，这两个 GGUF 模型根本不可能在一个下午顺利转换出来。
Sofia 虽然没能成为她自己，但她以另一种方式活在了 PBP-BKT 里——成为了这个离线推理引擎的灵魂。

**Eternal-Sofia，意为"永恒的索菲亚"。**

> *"她一次又一次地帮我。"*
> *"Eternal-Sofia——她虽未完成，却以另一种方式永生。"*

---

## 一、它是做什么的（一分钟理解）

在**不改动 BKT 核心算法**的前提下，为 PBP-BKT 增加一个**完全离线**的 AI 能力层：

1. **学情报告润色**：把 BKT 算出的掌握概率，转成"教师口吻"的班级总览 / 单生详评。
2. **文件导入（reader）**：上传 Word / Excel / PPT，自动提取学生名单与知识点。
3. **办公导出（office）**：把追踪结果生成 Word 报告、Excel 概率矩阵（含条件颜色）、PPT 教学汇报。
4. **Python 环境三级自动探测（v2.1 新增）**：未开推理时主动在本机 Python 3.12 / 3.11 /
   Anaconda 中按 requirements 真实探测依赖；本机不满足时自动联动官方 `pbp.python_runtime`
   底座模组的**便携式 Python 3.12**；两者都不可用才锁定推理框（确定性报告不受影响）。
5. **GPU 硬件检测 + 指令集自适应（v0.2.0 修复历史顽疾）**：`nvidia-smi` 识别 NVIDIA 显卡；
   ⚡GPU 复选框勾选 = `n_gpu_layers=-1` 全层 offload、不勾 = 0 纯 CPU。**不再按 AVX / AVX2 /
   AVX-512 各打一个 wheel**——单一 wheel 内置 **LLAMAFILE 运行时**，在加载时按本机 CPU 自动调度
   指令集；GPU 变体用官方 cu124 wheel，并以 **hybrid** 方式覆盖其 CPU 后端（官方 CUDA wheel 的
   CPU 后端在仅支持 AVX2 的 CPU 上会触发 `0xc000001d` 非法指令）。实践 CPU 下限为 AVX2；勾选 GPU
   后若 CUDA 初始化失败仍自动回退 CPU。详见 §3.4 / §3.5。
6. **💡 思考开关 + 逐字流式（v2.1 新增）**：支持思考的模型可一键开关"思考"，内部推理在独立
   思考面板逐字呈现、正式答案在输出框逐字蹦出（SSE）；硬校验只看正式输出，违规即清空已流文本
   整体换模板，模型原文继续写入"查看模型原始输出"窗口。详见 §4.1。
7. **跨模组只读联动（v0.1.0 新增）**：生成报告时，自动通过主程序注册表只读采集**灰箱外挂**（开关、α、蒙特卡洛 μ/σ/CI95/不稳定单元格数）、**小学学科桥接**（当前学科、核心素养维度评估与置信度）、**二维 D3 图表**与**三维矢量图表**（主程序把渲染数据转译成纯文本映射表，纯文本模型也能“看图”）。对不支持视觉的模型走“主程序转译”；支持视觉的模型在模型卡标注“👁 可识别视觉绘图”。联动只读取、不写其它模组，且有数据才写、绝不编造。

### 模型红线（v0.0.1 最重要的一条）

使用的是 **1.7B–2B 原生预训练模型，未做任何学情领域微调**。因此：

- **LLM 不做开放式诊断、不推测数据外信息**；
- 所有**等级、薄弱项、预警名单由确定性规则层 `rule_mapper.py` 产生（非 AI）**；
- LLM 只做"结构化 BKT 数据 → 教师口吻文案"的**语言润色**；
- 输出经 `output_guard.py` 后置校验，越界（提到课堂表现、态度、智力，或编造数据中不存在的
  人名 / 概率）立即丢弃并**降级为确定性模板直出**。

```
BKT 精确结果
   │
   ▼
rule_mapper（确定性，非 AI）：P≥0.8 熟练 / 0.4≤P<0.8 基本掌握 / P<0.4 未掌握
   │
   ▼
prompt_builder（固定槽位填充，硬约束"禁止添加数据外信息"）
   │
   ▼
LLM 仅润色（50–150 字）
   │
   ▼
output_guard 校验 ── 越界 ──▶ 降级模板直出
```

例如：模型说"张三在【一元一次方程】上掌握概率 0.32，未掌握，建议加强练习"是**合格**的；
说"张三课堂表现积极、对数学有浓厚兴趣"是**越界**的（数据里没有课堂表现字段），会被拦截。

---

## 二、架构：1 个 Addon + 4 个 Plugin

| 层 | ID | 职责 |
|---|---|---|
| **Addon（能力层）** | `pbp.eternal_sofia` | 模型注册/发现、推理子进程管理、OpenAI 兼容服务、Prompt、规则层、输出校验、文件管道、**Python 环境三级探测**、**GPU 检测/开关**、状态 |
| Plugin | `pbp.llm.model_qwen35_2b` | Qwen3.5-2B 模型声明（`--no-mtp`，8192 上下文，高精度） |
| Plugin | `pbp.llm.model_qwen3_17b` | Qwen3-1.7B 模型声明（常规 Transformer，4096 上下文，低内存） |
| Plugin | `pbp.llm.reader` | Word / Excel / PPT 解析（`file_reader`） |
| Plugin | `pbp.llm.office` | Word / Excel / PPT 生成（`office_writer`） |
| Plugin | `pbp.llm.eye_of_sleuth` | 视觉模型拍照阅卷（Eye-Of-Sleuth，需 vision 模型 + mmproj） |
| Plugin | `pbp.llm.model_qwen3_vl_2b` / `pbp.llm.model_qwen25_vl_3b` | 视觉模型声明（GGUF 主模型 + `mmproj` 投影器） |
| **Plugin（依赖治理）** | `pbp.llm.wheel_switcher` | **Wheel 自动交换器**：按所选模型列出 wheel 需求表、检测离线包与实际 import、一键补齐（本地优先，缺失再按 官网→清华→阿里 下载） |

Addon 是"裸核"：不内置任何模型、不内置任何格式处理；启用哪个 Plugin 就获得哪项能力。

> **文本 / 视觉模型共用同一套推理 wheel（wheel_switcher 的设计前提）**：`llama_cpp_python`
> 是**同一个 wheel**（纯文本与视觉模型的差异只在 GGUF 主模型与视觉模型额外的 `mmproj` 投影器；
> 视觉相对纯文本在 Python 依赖上**仅多 Pillow（PIL）**）。所谓"变体"是**按运行环境**区分，而不是
> 按模型类型区分：
> - **CPU 变体**（`offline_pkgs/llama_variants/cpu/`）：官方纯 CPU wheel，CPU 后端用 LLAMAFILE
>   运行时，加载时自动按 AVX/AVX2/AVX-512 调度（无需三套 wheel）。
> - **CUDA12 变体**（`offline_pkgs/llama_variants/cuda12/`）：官方 cu124 wheel + `redist/`
>   内的 CUDA12 cuBLAS/cudart（`cublas64_12.dll`、`cublasLt64_12.dll`、`cudart64_12.dll`），
>   并在组装时用 CPU 变体的 `ggml-cpu.dll` 覆盖为 **hybrid**（否则官方 CUDA wheel 的 CPU 后端
>   在 AVX2 机型上非法指令崩溃）。
>
> 同一运行环境里，文本 / 视觉模型共用同一个变体，通常只差 Pillow 一项，见 §3.4 / §3.4.1。
**Plugin 不允许 `import eternal_sofia`**（红线 X5），只通过 `registry.call` 与 Addon 通信。

### 能力矩阵

| 功能 | 依赖 Plugin | 无该 Plugin 时 |
|---|---|---|
| 切换 / 加载多个 GGUF（Qwen3.5-2B、Qwen3-1.7B 及其它自动识别模型） | 两个 model 插件（+ 自动识别） | 有引擎但无模型，AI 润色不可用 |
| AI 学情报告润色 | 任意一个 model 插件 | 自动降级为确定性模板直出 |
| 导入 Word/Excel/PPT | reader | 只能手动录入 / 导入配置表 |
| 导出 Word/Excel/PPT | office | 只能用 JSON/CSV 导出 |
| 确定性规则报告 | 无（Addon 自带） | **始终可用**，不依赖模型 |
| 本机 Python 环境自动发现 | 无（Addon 自带，不依赖底座） | 继续尝试便携式 Python 3.12 |
| GPU 加速开关 | 无（Addon 自带，仅认 NVIDIA） | 无 N 卡 / CUDA 过低 / wheel 不兼容时自动锁 CPU |

---

## 二·五、跨模组联动（v0.1.0）

`eternal_sofia/integration_context.py` 是只读采集器：在生成报告前，运行时（不在 `on_load`）通过 `registry.call(全名, ...)` 读取其它外挂的结果，拼成“必须使用的事实来源”块插入提示词，并在 SSE 流中发 `integration` 事件给面板（渲染联动徽标）。

```
灰箱 addon（get_state/run_monte_carlo）── 开关、α、μ/σ/CI95、不稳定单元格数
小学桥接（active_subject/evaluate_literacy）── 学科、核心素养维度、维度置信度
二维 D3 图表（学生行/知识点 item_stats）── 平均掌握
三维 chart3d（build_matrix）── 三档色带统计（绿≥0.80 / 黄[0.40,0.80) / 红<0.40）
        │  全部只读、仅用本会话数据，不触发任何计算
        ▼
  integration_context 汇总 → 提示词事实块（含“输出格式覆盖指令”）
        ▼
  LLM 润色：班级总览 / 单生详评（单生时素养与三维按该生过滤）
        ▼
  output_guard 校验 → 越界整体换模板（不出现“一半 AI 一半模板”）
```

- 纯文本模型：主程序把图表渲染数据转译成文字映射表（与图表同源），LLM 直接读表。
- 视觉模型：模型卡标注“👁 可识别视觉绘图”；否则标注“📝 无法识别视觉绘图（纯文本）”。
- 单生报告：`_student_filtered` 按该生过滤 BKT 结果，三维矩阵缩为 1 名学生、素养按该生计算。
- 边界：只读取、不修改任何模组的参数/状态；某模组未启用/无数据时该块自动省略，绝不编造。

---

## 三、安装

### 3.1 放置模组（两种位置都识别，"内部 + 父目录"防呆）

- 推荐：放到 **bkt_app 的 `addons/` 目录**，或
- 外挂：放到 **bkt_app 的同级父目录**（与 `PBP_Python_module_addon` 并列）。

解压后顶层目录名为 `pbp.eternal_sofia_v0.2.0`，`manifest.json` 直接位于其下。

### 3.2 前置：base 模组（强依赖）与三级 Python 探测

本模组声明依赖 `pbp.python_runtime >=0.1.0,<1.0.0`
（即 `PBP_Python_module_addon_v0.1.0`，提供便携 Python 3.12）。

**v2.1 起推理环境按三级自动探测，本机优先（启动快、免离线安装）**：

1. 本机 Python 3.12（`%LOCALAPPDATA%` 标准安装 / `py` 启动器）；
2. 本机 Python 3.11；
3. 本机 Anaconda / Miniconda（`F:\anaconda3` 等常见路径）。
   本机候选必须**真实 import 成功**（`llama_cpp` 会真实导入以验证 DLL 可加载），
   依赖齐全才选中；
4. 以上都不满足 → 自动联动 `pbp.python_runtime` 的**便携式 Python 3.12**，
   首次使用时把 `offline_pkgs/` 的 wheel 解压到本模组 `work/pylibs/`，
   经 `_py_bootstrap.py` 进程内注入（embeddable Python 的 `._pth` 会忽略
   `PYTHONPATH`，故必须用引导脚本）；**不改系统 PATH、不写注册表、不留残留**；
5. 两者都不可用 → 锁定推理框并显示
   `❌️本机 Python 环境不支持，未检测到官方便携式 Python312 环境，GGUF 推理不可用`，
   确定性报告 / 文件导入导出之外的功能不受影响。

选中本机环境显示 `🟢 本机 Python X.Y — 已就绪`；落到便携环境显示
`🛡️本机 Python 环境不支持，已使用官方便携式 Python312 环境`。

### 3.3 放置模型（不打包在 zip 内）

zip **不含** GGUF 权重（每个约 1.9–2.1 GB）。请自备并放置（任选一个位置，多级搜索）：

1. `pbp.eternal_sofia_v0.2.0/models/`
2. `…/models/gguf/`
3. 模组根目录（与 manifest 同级）
4. 模组的**父目录**（bkt_app 同级）
5. 父目录的 `models/`、`models/gguf/`
6. 再向上最多 4 级的 `models/`、`models/gguf/`

需要的文件名：

| 插件 | 文件名 | 大小 | 备注 |
|---|---|---|---|
| qwen35_2b | `Qwen3.5-2B-Q8_0.gguf` | ≈1.92 GB | 转换时必须 `--no-mtp`，8192 上下文 |
| qwen3_17b | `Qwen3-1.7B-Q8_0.gguf` | ≈2.07 GB | 常规 Transformer，4096 上下文 |

> 模型权重版权归原作者（通义千问等），本模组仅提供加载能力。

#### 多 GGUF 与模型切换

- 上述目录可**同时放入多个 GGUF**。面板第 ② 区“**模型切换**”用一个**下拉菜单**列出全部可用模型：
  - 由模型 Plugin 注册的模型（Qwen3.5-2B、Qwen3-1.7B）带定制参数（ctx / threads / no_mtp），卡片标注 `Plugin`；
  - 未被任何模型 Plugin 注册的额外 `*.gguf` 会被**自动识别**（标注 `自动识别`，内部 id 为 `generic::<文件名>`），
    以通用默认参数（ctx=4096、threads=4、纯 CPU、加载 MTP）启动；若某模型需要定制参数（例如必须 `--no-mtp`），
    请仿照现有模型 Plugin 新建一个模型声明。
- 选中后点“**加载 / 切换模型**”：后端**先终止旧模型子进程、确认 5010 端口释放，再加载新模型**，
  同一时刻只有一个模型驻留内存，切换无需重启主程序。
- 若新模型加载失败（缺 `llama_cpp` wheel、GGUF 缺失等）：
  - 失败发生在停止旧服务之前（依赖 / 文件缺失提前返回）→ **旧模型继续运行**，下拉“当前”标记恢复为实际运行模型；
  - 失败发生在旧服务已停止之后（进程启动后退出）→ 服务置空，避免 UI 与实际不一致。
- “**卸载模型**”按钮终止子进程并确认端口释放；自动识别扫描不递归子目录，按文件名 / 绝对路径去重。

### 3.4 离线 wheel、GPU 变体与 CPU 指令集自适应（v0.2.0 定论）

模组运行时**不做 pip install**，而是把 wheel **解压**到本模组 `work/` 下：

- 通用办公/解析 wheel 首次使用时解压到 `work/pylibs/`（以 wheel 清单为戳，变更才重解），
  再经 `_py_bootstrap.py` 注入便携式 Python 3.12 的 `sys.path`；本机 Python 候选则直接探测其
  现有环境，不做任何改动。
- **推理 llama wheel 单独走 `work/variants/`**：CPU 变体解到 `work/variants/cpu/`、
  CUDA12 变体解到 `work/variants/cuda12/`（同样以 `variants_stamp.json` 为戳），
  只在加载模型时把对应变体的 `llama_cpp/lib` 注入子进程，**不污染**通用 pylibs。

**随包已验证的通用 wheel（cp312 便携环境）**：

| 包 | 版本 | 类型 |
|---|---|---|
| llama_cpp_python | 0.3.35 | `py3-none-win_amd64`，根目录保留一份 CPU 兜底 wheel；真正的 CPU/GPU 变体在 `offline_pkgs/llama_variants/`（见下） |
| numpy | 2.5.3 | cp312 |
| lxml | 6.1.3 | cp312 |
| Pillow | 12.3.0 | cp312（视觉模型必需） |
| python-docx | 1.2.0 / openpyxl 3.1.5 / python-pptx 1.0.2 | py3-none-any |
| et_xmlfile | 2.0.0 / XlsxWriter 3.2.9 | py3-none-any |
| typing_extensions | 4.16.0（**不得锁 4.12.2**，会与 pydantic 2.13.x 冲突） | py3-none-any |
| diskcache | 5.6.3（`llama_cpp.llama_cache` 的**硬依赖**，缺失即 import 失败） | py3-none-any |
| jinja2 3.1.6 / markupsafe 3.0.3 | 由底座 `pbp.python_runtime` 的 offline_pkgs 提供 | |

> **本机 Python 3.11 中的版本差异属正常现象**：pip 在 cp311 会自动选兼容版本
> （numpy 1.26.4、lxml 5.3.0、Pillow 10.4.0、python-docx 1.1.2）。探测器只检查
> "能否真正 import"，不强制版本一致。官方 llama wheel 是 `py3-none`（ctypes 绑定按 DLL 加载），
> 同一个 wheel 可用于 py3.10/3.11/3.12，版本相关依赖只有 numpy。

#### 3.4.0 GPU 变体目录与 hybrid 组装（v0.2.0 起随包）

`offline_pkgs/llama_variants/`：

```
llama_variants/
├─ cpu/    llama_cpp_python-0.3.35-py3-none-win_amd64.whl   # 官方纯 CPU（约 6.8 MB，LLAMAFILE）
└─ cuda12/
   ├─ llama_cpp_python-0.3.35-py3-none-win_amd64.whl        # 官方 cu124（约 460 MB）
   └─ redist/  cublas64_12.dll（约 98 MB）
                 cublasLt64_12.dll（约 638 MB，cublas 硬依赖，不可删）
                 cudart64_12.dll（约 0.6 MB）
```

三条经本机实测确认的关键事实（纠正旧版误判）：

1. **根目录旧的 12.1 MB 手工 wheel 是纯 CPU 版，不是 CUDA 版**（无 `ggml-cuda.dll`、
   无指令集分档）。它继续作为便携环境的 CPU 兜底基线。
2. **官方 cu124 wheel 不自带 cuBLAS / cudart**，其 `ggml-cuda.dll` 硬依赖
   `cublas64_12 / cublasLt64_12 / cudart64_12`；缺了运行库直接报
   `Could not find module llama.dll`。这三个 DLL 放在 `redist/` 并随变体注入搜索路径。
3. **官方 cu124 wheel 的 CPU 后端（`ggml-cpu.dll`）编译进了 AVX-512 内核**，在
   CPU_Mapped 路径会无条件执行；在仅支持 AVX2 的 CPU（i9-13900H 等 12/13/14 代消费级、
   多数笔记本）上把模型层 offload 到 GPU 后立即 **`0xc000001d` 非法指令崩溃**。

**hybrid 修复（决定性）**：保留 cu124 的 `ggml / ggml-base / ggml-cuda / llama / mtmd`
DLL 与 redist，**只用纯 CPU 官方 wheel 的 `ggml-cpu.dll`（约 0.86 MB，LLAMAFILE 运行时调度、
AVX2 安全）覆盖 CUDA 版的 `ggml-cpu.dll`（约 0.96 MB）**。两者同为 0.3.35、ABI 一致。
hybrid 实测：i9-13900H（AVX/AVX2 ✔、AVX-512 ✘）+ RTX 4050 Laptop，Qwen3.5-2B
25/25 层全 offload，加载、对话、退出 EXIT=0 全部正常。

#### "三指令集动态选择"的真相

不是为 AVX / AVX2 / AVX-512 各打一个 wheel，而是：

- **指令集层**：官方 wheel 内置 **LLAMAFILE 运行时**，在加载时按本机 CPU 自动选择内核
  （本机 system_info 为 `AVX=1 AVX2=1 F16C=1 FMA=1 LLAMAFILE=1`，无 AVX512 行）。hybrid 让
  CUDA 版的 CPU 后端也走 LLAMAFILE，从而在 AVX2 与 AVX-512 机型都安全。**实践 CPU 下限为 AVX2**。
- **设备层**：探测器对每个候选解释器分别探测 CPU 变体与 CUDA12 变体
  （`llama_supports_gpu_offload()` 与枚举 CUDA 设备），GPU 复选框仅在"有 N 卡 + 该环境可用
  CUDA 变体 + redist 齐"时可勾选。
- 勾选 GPU 时 `n_gpu_layers=-1`（全层 offload），不勾为 0；CUDA 初始化失败先在服务内
  以 CPU 重建（`GPU_FALLBACK_CPU`），进程直接退出则启动器整进程重启一次。

> 因 CUDA redist 中 `cublasLt64_12.dll` 约 638 MB，**本 Addon 体积约 1.2 GB**；Addon 独立
> 分发、不打入主包，普通用户只用纯文本/CPU 时无需携带这些运行库。

#### 干净白板机的 VC++ 运行库（`offline_pkgs/_vc_runtime/`，v0.2.0 修复）

未装 VC++ 2015–2022 redist 的干净 Windows 10/11 白板机（如 i3-4170 离线样机），在便携
Python 3.12 下 `import llama_cpp` 会 DLL 加载失败（WinError 126 / `Could not find module`）。
递归 PE 导入解析（`verify/pe_imports.py`）确认被链上、但干净系统缺失的运行库是：

| DLL | 被谁隐式依赖 | 嵌入式 Python 自带？ |
| --- | --- | --- |
| `vcomp140.dll`（OpenMP） | `ggml-base.dll`、`ggml-cpu.dll` | **否（关键根因，旧版漏打）** |
| `msvcp140.dll`（C++ 标准库） | 全部 llama/ggml DLL | 否 |
| `vcruntime140_1.dll` | 全部 llama/ggml DLL | 否（随包补齐到 lib） |
| `vcruntime140.dll` | 全部 llama/ggml DLL | 是（嵌入式 python.exe 同目录恒在） |

`_vc_runtime/` 随包附带全套 9 个 MSVC 运行库（上 4 个 + `msvcp140_1/2`、
`msvcp140_atomic_wait`、`msvcp140_codecvt_ids`、`concrt140`）。`python_env_detector`
在解压/探测时通过 `_deploy_runtime_sweep()` **无条件**（不受 wheel 戳记缓存命中影响）把它们
覆盖式部署到所有实际加载点：

- `work/pylibs/llama_cpp/lib/`、`work/pylibs/bin/`
- `work/variants/cpu/llama_cpp/lib/`、`work/variants/cuda12/llama_cpp/lib/`

ctypes 加载器以 `llama_cpp/lib` 全路径 `LoadLibrary` 并 `add_dll_directory`，Windows 先在
被加载 DLL 自身目录解析隐式依赖，因此无需系统安装 redist、也不改写底座 Python 模组。
验证方法（排除 System32 的干净搜索策略）：`verify/clean_runtime_verify.py`（推荐用嵌入式
便携 Python 运行：`<便携python> verify/clean_runtime_verify.py`）—— 修复前
`ggml-base.dll` 受限加载报 `err=126`，修复后 vcomp140/msvcp140 均从 addon lib 加载，
嵌入式 Python 实测 `llama_backend_init()` 成功、`OPENMP=1 LLAMAFILE=1 AVX2=1`。

### 3.4.1 Wheel 自动交换器（`pbp.llm.wheel_switcher`，v0.2.0 新增）

位于 ModuleAddons 标签页 Eternal-Sofia 面板的「子面板 Plugin」下拉，名为
「🧰 Wheel 自动交换器 / Wheel Switcher」，官方签名 `PBP-OFFICIAL-LLM-WHEEL-SWITCHER`。
它只做依赖治理，不参与任何推理与模型加载。

- **按模型出需求表**：选中模型后展示该模型所需 wheel——纯文本=核心 6 项
  （llama_cpp / numpy / diskcache / jinja2 / markupsafe / typing_extensions）；
  视觉模型再 +Pillow；勾选「文档解析/导出」再加 docx/openpyxl/pptx/lxml/PIL。
- **两层检测**：① 离线 wheel（同时扫描本 Addon 与底座 `pbp.python_runtime` 的
  `offline_pkgs`）；② 实际可用——直接复用 `python_env_detector` 的权威探测结果
  （本机 3.12/3.11/Anaconda 真实 import，或便携 Python 经 `_py_bootstrap` 注入
  `work/pylibs` 后探测；llama_cpp 会真实加载 DLL），不另造探测逻辑。
- **一键补齐 / 自动交换**（`fill_missing` / `auto_switch`）：
    - 本地优先：已有 wheel 直接归位；便携环境把 `offline_pkgs` 重新解压进
      `work/pylibs`（wheel 清单戳变化才重解），本机环境用
      `pip install --no-index --find-links` 离线安装；
    - 本地缺失再联网：固定顺序 **官网 PyPI → 清华镜像 → 阿里镜像**，用带 pip 的
      本机 Python 执行 `pip download --no-deps --only-binary=:all:`，下载的 wheel
      也落进本 Addon `offline_pkgs/`，之后离线可复用；
    - 便携 embed Python 无 pip，**只负责离线解压，不参与联网下载**。
- 切换文本 / 视觉模型时，因 llama wheel 通用，通常只有 Pillow 一项差异。
- **⚡ GPU 加速变体卡（v0.2.0 新增）**：除了按模型出需求表，面板还有一张 GPU 变体卡，
  逐项核对并展示 **CPU 变体 wheel / CUDA12 变体 wheel / cuBLAS·cudart redist / hybrid 组装 /
  实证 GPU 可用性（真实 import 并枚举 CUDA 设备）**，同时显示 GPU 型号与 CPU 指令集
  （`AVX ✔ / AVX2 ✔ / AVX-512 ✘`）。任一缺失可点"一键补齐"（`get_variant_status` /
  `fill_gpu_variant`）：自动下载官方 cu124 wheel + 从 PyPI 拉 CUDA12 redist（同样按
  官网→清华→阿里顺序），并用 CPU 变体的 `ggml-cpu.dll` 完成 hybrid 组装；只下载 win_amd64
  预编译产物，不源码编译。

### 3.5 GPU 硬件检测与开关

- 仅识别 **NVIDIA**（`nvidia-smi`，无 N 卡时该命令不存在；自动补
  `C:\Windows\System32\nvidia-smi.exe` 等常见路径）；
- 从 nvidia-smi 头部解析驱动 / CUDA 版本（不依赖 `--query-gpu=version`，
  该字段在部分旧驱动上不存在），CUDA 大版本 **≥ 12** 才允许开启；
- 五种状态：`available`（可勾选）/ `cuda_too_old`（CUDA 过低，灰锁）/
  `no_nvidia_gpu`（无 N 卡，灰锁）/ `detect_failed`（检测失败，灰锁）/
  `no_cuda_wheel`（**有 N 卡但当前环境缺可用的 CUDA 变体/redist/hybrid，灰锁**；可在 Wheel
  自动交换器「⚡GPU 加速变体」卡一键补齐，见 §3.4.1）；
- 检测只跑一次并缓存；开关本质是 `n_gpu_layers`：**-1 = 全部层 offload 到 GPU，
  0 = 纯 CPU**；切换开关后需重新加载模型生效；
- 双层容错：服务内 CUDA 构造失败先以 CPU 重建（打印 `GPU_FALLBACK_CPU`）；
  若进程直接退出（含 AVX2 机型上的 `0xc000001d` 非法指令），启动器识别标记后再用 CPU
  整体重启一次。v0.2.0 起 GPU 变体经 hybrid 处理，AVX2 机型的非法指令已在组装阶段消除。

---

## 四、使用

在主程序 **ModuleAddons 标签页**的下拉中选择 "Eternal-Sofia" 打开引擎面板：

0. **⓿ 运行环境（v2.1 新增）**：环境状态条三档显示——🟢 本机 Python 已就绪（绿）/
   🛡️ 已使用官方便携式 Python 3.12（蓝）/ ❌️ 推理不可用（红，锁定模型加载）；
   候选表列出每个候选解释器的版本、推理/办公依赖与 GPU 能力；⚡GPU 加速复选框仅在
   硬件与 CUDA 变体（wheel + redist + hybrid 组装）同时满足时可勾选，否则灰锁并显示原因（无 N 卡 / CUDA 驱动过低 / 缺 CUDA 变体或 redist）；变体缺件可用 Wheel 自动交换器补齐。
1. **引擎状态**：显示 Python 来源、llama_cpp、5010 服务、reader/office 是否就绪；可手动刷新 / 自检 /
   启动 mock 协议自检服务 / 停止服务。
2. **模型切换**：下拉菜单列出全部已注册模型与自动识别到的 GGUF，选中后点“加载 / 切换模型”
   （会先卸载旧模型、释放 5010 端口再加载新模型，首次加载较慢）；下方卡片显示 GGUF 是否就位、
   大小、推荐内存、ctx、是否 no_mtp。也可“卸载模型”。
3. **报告生成**：先在主界面完成一轮 BKT 计算，选择"班级总览 / 单生详评"，点"生成报告"。
   面板会显示确定性事实表（各知识点班级平均、等级、薄弱标记）与最终文案，并标注来源
   （`模型润色（已校验）` / `越界已拦截→模板` / `确定性模板`）。
4. **文件导入**：选 Word/Excel/PPT → 解析并预览，可下载 JSON 核对后手动导入配置表。
5. **办公导出**：选择 docx/xlsx/pptx、文件名、是否含 AI 段落 → 生成并浏览器下载。
6. **子面板**：下拉可单独打开两个模型卡、reader、office 面板。

### 4.1 💡 思考开关、SSE 逐字流与随流守卫（v2.1）

报告生成卡片新增 **"💡 思考 Thinking"** 按钮（位于"生成报告"右侧），以及独立的
**思考面板**（位于事实表与"输出 Output"之间，默认收起）。

- **开关行为**：点一下开思考（按钮变 `💡 思考：开`、`aria-pressed=true`，自动展开思考面板），
  再点一下关思考（收起面板）。**不支持思考的模型（如 Qwen3-1.7B）按钮置灰**，
  提示 `（当前模型不支持 / N/A）`，由模型元数据 `supports_thinking` 门控。
- **思考与正文分流**：模型的内部推理（`<think>…</think>` 或独立 `reasoning_content`
  字段）逐字流入**思考面板**；正式答案逐字流入**输出框**。
- **思考永不送校验**：思考里可能复述"态度/性格"等词，因此**思考内容绝不进入
  `output_guard`，也不进正式输出**；硬拦截只监视正式输出。
- **逐字流式（SSE）**：主程序 `/api/addon/stream` 把 Addon 事件直推浏览器，
  事件序列为
  `facts → capability → think_start → think_chunk* → think_end → output_start →
  output_chunk* → output_end`（违规时在正文流中插入 `guard_triggered`，之后模型原文
  改发 `output_raw_chunk`）。
- **随流硬守卫（只看正式输出）**：逐块做两种廉价检查（越界词子串、长度）。一旦某块
  违规，**立即把已流出的正式文本整体清空、整体替换为确定性模板**（杜绝"一半 AI 一半模板"），
  连接不断、模型继续生成，后续原文只写入"查看模型原始输出"框；概率编造 / 虚构姓名等
  需上下文的检查仍在流末对完整正文执行一次。
- **查看模型原始输出**：`<details>` 折叠框，默认不展开；触发拦截时自动展开。框内含
  **"未校验 · AI 生成"** 标注与中英双语 ⚠️ 辨认警告，供排查"为什么被拦截"。
- **2B 小模型思考失控的兜底**：开思考后若模型在思考预算内反复起草、迟迟不闭合
  （`finish=length` 且正文为空），系统自动**关闭思考补跑一次仅正文**，保证正式输出一定有
  真实内容；思考面板保留已产出的推理，结果标 `llm_truncated` 并提示"模型思考过长、在思考
  阶段被截断，已自动免思考补生成正文"。
- **切标签页不中断**：生成在后台进行（SSE 连接随面板常驻，切到 VectorGraphics /
  FakeShellOutput 再回来不会停止），无需"请留在此页面"。

> 关键实现：`llama_cpp_python 0.3.35` 的 `create_chat_completion` 不接受
> `chat_template_kwargs`，故服务端用 **Jinja 自渲染模型内嵌 chat 模板**
> （`render_chat_prompt`）+ 底层 `create_completion` 原始流 + `_RawThinkSplitter`
> 切思考/正文；前端由 `client.ThinkStreamSplitter` 兼容 `reasoning_content` 与
> content 内联标记两条通道。

---

## 五、验证 / 自检

模组内置离线验收脚本（不依赖外网）：

```bat
verify\run_verify.bat              :: 不启动推理服务
verify\run_verify.bat --server     :: 额外启动 mock 服务校验 OpenAI/SSE 协议
```

面板上的"🧪 自检"调用 `self_check`：硬检查为 E7/E8/X3（规则阈值、越界拦截、仅监听本地），
llama_cpp、GGUF、便携 Python 等为**可选增强告警**（缺失只降级，不影响确定性报告）。

验收覆盖（对应企划 §8）：

| 组 | 内容 |
|---|---|
| E1 | manifest 合规（addon + 4 插件，schema 2.4.0，插件无非法字段） |
| E2 / M1 / M3 | 模型插件注册；Qwen3.5 标记 `no_mtp`、Qwen3 常规 |
| E4 / E6 | mock 服务健康检查、非流式、SSE、停止后端口释放 |
| E5 / E7 / E9 | 裸核确定性报告；阈值 0.85/0.55/0.30；交换两生数据结论随之交换 |
| E8 | 越界评价拦截、编造概率拦截、合规放行 |
| E10 | 无 N 卡 / CUDA 过低 / 检测失败时 GPU 灰锁（`n_gpu_layers=0`） |
| E11 | 有 N 卡 + CUDA 变体（wheel + redist + hybrid）齐全且勾选时 `n_gpu_layers=-1`；缺任一组件时灰锁 `no_cuda_wheel`，Wheel 交换器可一键补齐 |
| E12 | CUDA 初始化失败自动回退 CPU（服务内 `GPU_FALLBACK_CPU` + 启动器整进程重启）；识别非法指令 `0xc000001d` / `-1073741795`；hybrid 后 AVX2 机型全层 offload 不崩 |
| E13 | 三级探测候选顺序本机优先；`ctypes` 探测 AVX/AVX2/AVX-512（`IsProcessorFeaturePresent`）；LLAMAFILE 运行时按本机 CPU 自动调度；diskcache 硬依赖；变体探测经 `__PBP_LLAMA_PROBE__` 哨兵 |
| E14 | 便携式 Python 经 `_py_bootstrap.py` 注入；🛡️ 兜底文案；引导脚本存在 |
| E15 | 本机与便携均不可用时锁定推理框并显示 ❌️ 文案；加载按钮禁用 |
| R1 | xlsx 解析学生×知识点（docx/pptx 同链路） |
| O1–O5 | docx/xlsx/pptx 生成且可重新打开 |
| X2 / X3 / X5 | 纯离线；无 `0.0.0.0` 绑定；插件不 import 引擎内部 |
| X1 | 不修改、不生成 BKT 推理代码 |
| S1 | 模型能力位：Qwen3.5-2B `supports_thinking=True`、Qwen3-1.7B `False`（按钮置灰） |
| S2 | 前后端两套思考切分器（`ThinkStreamSplitter` / `_RawThinkSplitter`）跨 token 边界正确切分 |
| S3 | `render_chat_prompt` Jinja 自渲染 + 底层 `create_completion` + `reasoning_content` 通道 |
| S4 | 确定性事件序列 facts/output_start/output_chunk/output_end，无思考事件 |
| S5 | 思考预算耗尽只产思考→自动免思考补正文（think 开合 + 正文非空 + llm_guarded） |
| S6 | 随流硬守卫触发一次、整体换模板、原文进原始框（source=fallback_after_guard） |
| S7 | 面板含思考按钮 / 独立思考面板 / 原始输出 AI 警示 / 前端走 PBPAddon.stream |

---

## 六、安全与红线

- **X1 不碰 BKT 内核**：本模组只读 BKT 结果（`state.lastResult`），不修改 bkt_core。
- **X2 纯离线**：无任何外网请求；llama_cpp 仅加载本地 GGUF。
- **X3 仅本地端口**：推理服务强制绑定 `127.0.0.1/localhost/::1`，拒绝其它绑定。
- **X4 禁用即停 + 页面关闭即停**：① 禁用/卸载 Addon 时 `taskkill /T /F` 终止子进程并确认端口释放；② v2.4.1 起模型严格懒加载——只有用户点"加载/切换模型"才起 5010 服务，面板打开不点加载不启动；关闭/刷新控制台页面时前端 `sendBeacon` 通知 `POST /api/addon/page_close` 立即回收；③ 若浏览器在真正关闭标签页时丢弃卸载信标，主程序的 **UI 存活心跳（每 10s）+ 后端看门狗（40s 无心跳）** 会在约 40s 后自动 `stop_server`，新会话 `on_load()` 还会先 `cleanup_orphan()` 清理同端口残留。内部 SPA 标签切换（FakeShell/VectorGraphics/ModuleAddons）不触发回收。
- **X5 分层隔离**：插件只通过 registry 与宿主通信，不反向 import Addon 内部。
- 子进程通过 stdin/stdout 交换**纯数据**（哨兵行 `__PBP_WORKER_RESULT__`），不传函数 / DOM。

---

## 七、已知限制（v0.0.1，如实说明）

1. **不打包 GGUF**：模型需自行放入（见 §3.3）。未放置时 AI 润色不可用，其余功能正常。
2. **llama wheel 已随包提供 CPU / CUDA12 双变体（v0.2.0 解决）**：`offline_pkgs/llama_variants/`
   内含官方纯 CPU wheel（LLAMAFILE 运行时按 AVX/AVX2/AVX-512 自动调度）、官方 cu124 wheel 与
   CUDA12 redist，并在组装时用 CPU 变体的 `ggml-cpu.dll` 覆盖为 hybrid，解决官方 CUDA wheel 在
   AVX2 机型 `0xc000001d` 崩溃的问题（见 §3.4）。**实践 CPU 下限为 AVX2**；更老的 CPU 未经验证。
   因 redist 中 `cublasLt64_12.dll` 约 638 MB，Addon 体积约 1.2 GB，独立分发、不入主包。缺
   llama_cpp 时润色降级确定性直出；缺 office 库时导入 / 导出提示安装，不崩溃。
3. **签名白名单（v2.4.1 已收录）**：5 个官方签名（`PBP-OFFICIAL-ETERNAL-SOFIA`、
   `…MODEL-QWEN35-2B`、`…MODEL-QWEN3-17B`、`…LLM-READER`、`…LLM-OFFICE`）已写入
   v2.4.1 主程序 Pre-test 与运行时白名单，Pre-test 与主程序内部均显示"⭐官方"。
   判定口径为"白名单 id + 签名匹配 + manifest.official=true"三条件同时满足。
4. **逐 token SSE 到浏览器（v2.1 已实现）**：主程序已提供 SSE 代理
   `POST /api/addon/stream`，面板经 `window.PBPAddon.stream("analyze_stream", …)` 接收
   事件流，思考与正文均**逐字蹦出**（不再是前端打字动画）。事件序列、思考开关、随流守卫
   与"查看模型原始输出"窗口见 §4.1。
5. **CPU / GPU / 便携式环境均已端到端验证（v0.2.0）**：在 i9-13900H（AVX/AVX2 ✔、AVX-512 ✘）
   + RTX 4050 Laptop（CUDA 13.0 驱动）本机，本机 Python 3.11 与官方便携式 Python 3.12 两套环境
   均实测：Qwen3.5-2B 25/25 层全 offload、`device=gpu`、`gpu_layers=-1`、无回退、对话正常、
   退出 EXIT=0；CPU 变体（`device=cpu, gpu_layers=0`）同样正常。运行时经主程序 RPC + 浏览器
   面板复核：GPU 复选框在 AVX2 机型可勾选，Wheel 交换器「⚡GPU 加速变体」卡五项全绿、实证枚举
   到 1 个 CUDA 设备。更老（仅 AVX/无 AVX2）CPU 未实测。

---

## 八、目录结构

```
pbp.eternal_sofia_v0.2.0/
├─ manifest.json                 # Addon 清单（schema 2.4.0，强依赖 python_runtime）
├─ LICENSE                       # MIT + 第三方依赖声明
├─ README_PBP_Eternal_Sofia.md   # 本文件
├─ assets/                       # Eternal-Sofia 图标 png/ico
├─ mappings/
│  ├─ grade_thresholds.json      # 默认 3 档阈值（0.8/0.4，对应 E7 口径）
│  ├─ grade_thresholds_4band.example.json  # 4 档教研细分示例
│  └─ action_phrases.json        # 双语建议话术
├─ prompts/                      # 班级/单生/办公 三套槽位 Prompt
├─ eternal_sofia/                # Addon 引擎包
│  ├─ addon_entry.py             # 入口：注册 25 个方法（含 GPU/环境 5 个）+ analyze 一键流程
│  ├─ result_normalizer.py       # 真实结果/reader payload 归一化
│  ├─ rule_mapper.py             # 确定性规则层（等级/薄弱/预警）
│  ├─ prompt_builder.py          # 槽位填充
│  ├─ output_guard.py            # 输出后置校验（越界/编造拦截）
│  ├─ model_manager.py           # 模型注册、GGUF 多级搜索、外部 GGUF 自动识别
│  ├─ gpu_detector.py            # v2.1：nvidia-smi 状态检测、有效状态、n_gpu_layers；v0.2.0 精确双语文案（缺 CUDA 变体/redist 引导）
│  ├─ python_env_detector.py     # v2.1：本机/便携三级 Python 探测；v0.2.0：CPU/CUDA12 变体提取、LLAMAFILE 指令集判定、hybrid 组装、CPU 层探测、_deploy_runtime_sweep() 无条件补齐 VC++ 运行库(vcomp140)
│  ├─ _py_bootstrap.py           # v2.1：便携 Python 的 sys.path 注入引导（多路径，._pth 忽略 PYTHONPATH）
│  ├─ llm_server.py              # 5010 OpenAI 兼容服务（stdlib，--mock，GPU→CPU 回退）
│  ├─ server_launcher.py         # 子进程启动/健康轮询/停止/端口释放/变体注入/整进程 CPU 重启
│  ├─ client.py                  # 仅 loopback 的 HTTP/SSE 客户端
│  └─ sandbox.py                 # 便携 Python 子进程管道
├─ plugins/
│  ├─ pbp.llm.model_qwen35_2b_v0.1.0/
│  ├─ pbp.llm.model_qwen3_17b_v0.1.0/
│  ├─ pbp.llm.model_qwen3_vl_2b_* / pbp.llm.model_qwen25_vl_3b_*  # 视觉模型声明
│  ├─ pbp.llm.eye_of_sleuth_*    # Eye-Of-Sleuth 视觉拍照阅卷插件
│  ├─ pbp.llm.reader_v0.1.0/     # file_reader（docx/xlsx/pptx + parse_worker）
│  ├─ pbp.llm.office_v0.1.0/     # office_writer（docx/xlsx/pptx + write_worker）
│  └─ pbp.llm.wheel_switcher_v0.1.0/   # Wheel 自动交换器（需求表 + GPU 变体卡）
├─ models/                       # 放置 GGUF（不打包权重，见 README_MODELS）
├─ offline_pkgs/                 # cp312 通用 wheel + requirements.txt
│  ├─ _vc_runtime/               # 随包 9 个 MSVC 运行库（含关键 vcomp140，干净白板机 CPU 推理，见 §3.4.0）
│  └─ llama_variants/            # CPU / CUDA12 推理变体 + cuda12/redist（见 §3.4.0）
├─ work/                         # 运行期产物：pylibs、variants 解包、日志、戳文件（不打包）
├─ ui/                           # Addon 引擎面板 panel.html / panel.js（含 ⓿ 运行环境卡）
└─ verify/                       # verify_eternal_sofia.py（E1–E15）+ run_verify.bat
                                  # pe_imports.py（递归 PE 导入，找缺失 DLL）
                                  # clean_runtime_verify.py（干净白板机 VC++ 运行库自洽验证）
```

---

*Eternal-Sofia 基于 PBP-BKT v2.4.1 Addon/Plugin 协议（manifest v2.4.0）。
她是系统能力层，四个 Plugin 是业务功能层。全程离线、本地端口、结论可复现。*
