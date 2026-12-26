# PBP Python Module Addon · v0.0.2

> **Bilingual edition / 双语版本**：本文件英文译文在前、中文原文在后；译文为机器辅助参考译文，若与中文原文有歧义，以中文原文为准。
> The English translation appears first, followed by the original Chinese text. The translation is machine-assisted for reference; the Chinese original prevails.


> **v0.0.2 update (PBP open source plug-in standard communication protocol v2.1.0)**:
> - manifest.json normalized to plug-in standard format (added plugin_id / plugin_type / signature / dependencies / conflicts / permissions / files hash list)
> - Official signature: `PBP-OFFICIAL-PYTHON-ADDON` (pretest self-test identifies it as ⭐official)
> - File integrity check: 4 key file SHA256 hash lists (python.exe/python312.dll/python312._pth/verify_engine.py)
> - Backwards compatible with v0.0.1: old fields (module_name/module_version/python/wheels_dir/deps) are retained, missing new fields adopt the default policy
> - Compatible with main program: >= v2.1.0

---
# PBP_Python_Module_Addon - Official trusted Python computing environment (module description)

> **Module version (module_version)**: 0.0.2
> **Adapter program**: bkt_app_v201 (V2.0.1); compatible with v2.0.0 (the contract will be updated with the main program after the upgrade)
> **Purpose**: The only trusted environment for **benchmark regression/result comparison** on the Python side (BKT business reasoning is in the front-end algorithm engine, see "Responsibility Segregation" below)
> **Language**: Chinese and English bilingual

---

## 1. What is this module / What this is

This module is an **optional plug-in component** of PBP_BKT V2.0.0 (the first member of the `module-*` ecosystem). It has a built-in set of **completely solidified Python operating environment** (portable Python 3.12.0 amd64 + pre-compiled full set of dependency wheel), which solves the problems of users' local Python version being messy, dependencies not being installed, and experimental results being unreproducible.

- **Independent distribution**: independent zip (`PBP_Python_module_addon_v0.0.2.zip`), independent version number, **not included in the front-end main package** (keep the main application lightweight). **Official logo**: The manifest is built-in `"official": true`, and the program identifies it as **⭐official / ⭐Official**; third-party modules without official logo display **🌐unofficial / 🌐Unofficial**.
- **Baseline Lock**: The Python version, dependency version, and architecture (win_amd64) are all fixed to ensure that the regression results are globally reproducible.
- **Ready to use out of the box**: No installation required, no need to configure environment variables; process-level temporary environment, no system PATH modification, no registry writing, no residue left after use.

This module is an **optional add-on** for PBP_BKT V2.0.0: a fully pinned Python runtime (portable Python 3.12.0 amd64 + prebuilt wheels) for **baseline regression / result comparison**. It is distributed separately, never bundled into the main package, requires no installation and no environment-variable changes, and leaves no residue (no PATH or registry changes).

## 2. Content structure / Contents

```
module-addons\
├── manifest.json                   【模组清单·版本契约】module_version=2.0.0、python 基线、依赖清单
├── python-3.12.0-embed-amd64\      【便携 Python 3.12.0】官方 embed 版运行环境（38 文件）
├── offline_pkgs\                   【预编译 wheel 库】24 个 cp312 win_amd64 离线安装包
└── verify\
    ├── verify_engine.py            【基准回归引擎】用 payload 计算 bkt.stats + bkt.warn，输出 JSON
    └── run_verify.bat              【回归入口】优先系统 py -3.12，其次模组内便携 Python
```

| Path | Function | Remarks |
|---|---|---|
| `manifest.json` | Main program verifies version contract; updated modules must be upgraded `module_version` | Mixing of old and new modules is prohibited |
| `python-3.12.0-embed-amd64\` | Fixed baseline portable Python | Only used temporarily by the current process |
| `offline_pkgs\` | All precompiled wheels (numpy/pandas/scipy/sklearn/pyBKT/flask, etc.) | Must win_amd64, source code compilation is prohibited |
| `verify\verify_engine.py` | Baseline regression: read payload.json → calculate result+warn → write verify_out.json | Automatically search upward bkt_core.py |
| `verify\run_verify.bat` | Run baseline regression with one click | Automatically select environment |

## 2b. Folder naming (important/Folder name)

The program recognizes two directory names of the same level (choose one of the two, official naming is recommended):

| Directory name | Description |
|---|---|
| **`PBP_Python_module_addon`** | Official name (this is the name after decompressing the zip), priority recognition |
| `module-addons` | Compatible naming (early versions/manual placement) |

- The program will search for the above two names at the same level in the source code directory, identify and remove duplicates from both;
- If you put the module in another location (such as Downloads), it is **normal** that the program cannot find it - please put it in the same level as the program directory (see below).

Folder name: the program recognizes BOTH `PBP_Python_module_addon` (official, preferred) and `module-addons` (legacy) next to the program source. If the module sits elsewhere (e.g. Downloads), the probe cannot see it — move it next to the program folder.

## 3. How to add modules / How to add

### Method A: To the program being used (recommended)

```text
1. 解压 PBP_Python_module_addon.zip，得到 module-addons 文件夹
2. 把 module-addons 文件夹放到与程序目录同级的任意位置，例如：
      C:\my\bkt_app_v200\bkt_app\     ← 程序源码目录
      C:\my\bkt_app_v200\module-addons\  ← 模组放这里（平级即可）
3. 打开程序 → 「快照缓存」下方「算法引擎」区 → 点「🔍 环境自检」
4. 弹窗应显示「module-addons 模组可用」；若提示版本不匹配/文件损坏，请重新下载官方模组
```

### Method B: Verification Baseline Regression (optional)

```cmd
:: 1. 准备一份 payload.json（可从程序导出，或参考回归工具包 fixture）
:: 2. 进入模组 verify 目录：
cd module-addons\verify
:: 3. 运行（自动优先系统 py -3.12，其次便携 Python）：
run_verify.bat payload.json out.json
:: 4. 成功后输出 verify_out.json（含 result + warn，scores 数与 payload 学生×模块一致）
```

### How to add (English)

```text
1. Extract PBP_Python_module_addon.zip → a folder named module-addons
2. Place it next to (at the same level as) your program source folder:
      C:\my\bkt_app_v200\bkt_app\        ← program source
      C:\my\bkt_app_v200\module-addons\  ← module here
3. Open the app → "Algorithm Engine" panel → click "🔍 Check Environment"
4. The dialog should show "module-addons available"; on version mismatch/corruption, re-download the official module.
```

## Correspondence between fourth and third level environment self-test / 3-tier probe

When the program starts/clicks "Environment Self-Check", `/api/env_probe` is judged according to priority:

| Priority | Environment | Judgment | Result |
|---|---|---|---|
| 1 | Native system Python | 3.12.x + amd64 + flask/numpy (strict baseline) | Meet → Direct reuse |
| 2 | Local module-addons module | manifest `module_version`=0.0.2 + `official=true` + portable Python complete | Satisfied → Enable trusted environment (⭐Official) |
| 3 | No trusted environment | — | Pop-up boot: Plan A install baseline Python / Plan B download official module |

**Note**: Basic front-end functions (BKT calculation, chart, export) are **always available** and do not depend on this module; only Python-side benchmark regression/result comparison requires a trusted environment.

## 5. Segregation of duties and discipline / Isolation rules

- The portable Python of this module is only used for benchmark regression and result comparison**; BKT business reasoning is in the front-end algorithm engine (WebWorker sandbox/main thread), and the two sets of computing engines have isolated responsibilities and do not interfere with each other.
- Each time the module is updated, `manifest.json` and `module_version` must be upgraded, and the main program must be strictly verified.
- Always use precompiled **win_amd64 wheel** for dependencies (source code compilation is prohibited to prevent inconsistent results due to ABI differences).
- Portable Python is a process-level temporary environment: the system PATH is not modified, the registry is not written, and there is no residue after use.

## 6. Frequently Asked Questions/FAQ

| Problem | Solution |
|---|---|
| Environment self-check shows "module version mismatch" | The module is too old/too new: re-download the official `PBP_Python_module_addon.zip` overwrite |
| Display "Portable Python is missing/corrupted" | Incomplete decompression: Re-extract; confirm `python-3.12.0-embed-amd64\python.exe` exists |
| run_verify.bat reports "Trusted Python not found" | The system does not have py -3.12 and python.exe is missing in the module: follow the previous step |
| Want to install other libraries | Do not manually install non-baseline libraries into portable Python; please wait for official module updates |

© Polar Blue Panther · The auxiliary tool code of this module adopts the MIT license (can be freely used/modified/distributed, and the copyright statement is retained); the rest of the content is layered with the main program for open source authorization (see the user license agreement in the program for details).

---

<!-- ===== 中文原文 / Original Chinese Text ===== -->

# PBP Python Module Addon · v0.0.2

> **v0.0.2 更新（PBP 开源插件标准沟通协议 v2.1.0）**：
> - manifest.json 规范化为插件标准格式（新增 plugin_id / plugin_type / signature / dependencies / conflicts / permissions / files 哈希清单）
> - 官方签名：`PBP-OFFICIAL-PYTHON-ADDON`（pretest 自检识别为 ⭐官方）
> - 文件完整性校验：4 个关键文件 SHA256 哈希清单（python.exe / python312.dll / python312._pth / verify_engine.py）
> - 向下兼容 v0.0.1：旧字段（module_name / module_version / python / wheels_dir / deps）保留，缺失新字段采用兜底默认策略
> - 兼容主程序：>= v2.1.0

---
# PBP_Python_Module_Addon —— 官方可信 Python 计算环境（模组说明）

> **模组版本（module_version）**：0.0.2
> **适配程序**：bkt_app_v201（V2.0.1）；兼容 v2.0.0（升级后契约随主程序更新）
> **用途**：Python 侧**基准回归 / 结果比对**的唯一可信环境（BKT 业务推理在前端算法引擎，见下方"职责隔离"）
> **语言**：中英双语

---

## 一、这个模组是什么 / What this is

本模组是 PBP_BKT V2.0.0 的**可选外挂组件**（`module-*` 生态第一个成员）。它内置一套**完全固化的 Python 运行环境**（便携 Python 3.12.0 amd64 + 预编译全套依赖 wheel），解决用户本机 Python 版本杂乱、依赖装不上、实验结果不可复现的问题。

- **独立分发**：独立 zip（`PBP_Python_module_addon_v0.0.2.zip`）、独立版本号，**不打入前端主包**（保持主应用轻量）。**官方标识**：manifest 内置 `"official": true`，程序识别为 **⭐官方 / ⭐Official**；未带官方标识的第三方模组显示 **🌐非官方 / 🌐Unofficial**。
- **基线锁定**：Python 版本、依赖版本、架构（win_amd64）全部固定，保证回归结果全局可复现。
- **开箱即用**：无需安装、无需配置环境变量；进程级临时环境，不修改系统 PATH、不写注册表、用完无残留。

This module is an **optional add-on** for PBP_BKT V2.0.0: a fully pinned Python runtime (portable Python 3.12.0 amd64 + prebuilt wheels) for **baseline regression / result comparison**. It is distributed separately, never bundled into the main package, requires no installation and no environment-variable changes, and leaves no residue (no PATH or registry changes).

## 二、内容架构 / Contents

```
module-addons\
├── manifest.json                   【模组清单·版本契约】module_version=2.0.0、python 基线、依赖清单
├── python-3.12.0-embed-amd64\      【便携 Python 3.12.0】官方 embed 版运行环境（38 文件）
├── offline_pkgs\                   【预编译 wheel 库】24 个 cp312 win_amd64 离线安装包
└── verify\
    ├── verify_engine.py            【基准回归引擎】用 payload 计算 bkt.stats + bkt.warn，输出 JSON
    └── run_verify.bat              【回归入口】优先系统 py -3.12，其次模组内便携 Python
```

| 路径 | 作用 | 备注 |
|---|---|---|
| `manifest.json` | 主程序校验版本契约；更新模组必须升级 `module_version` | 禁止新旧模组混用 |
| `python-3.12.0-embed-amd64\` | 固定基线便携 Python | 仅当前进程临时使用 |
| `offline_pkgs\` | 全部预编译 wheel（numpy/pandas/scipy/sklearn/pyBKT/flask 等） | 必须 win_amd64，禁源码编译 |
| `verify\verify_engine.py` | 基准回归：读 payload.json → 算 result+warn → 写 verify_out.json | 自动向上搜索 bkt_core.py |
| `verify\run_verify.bat` | 一键跑基准回归 | 自动选环境 |

## 二b、文件夹命名（重要 / Folder name）

程序识别两种同级目录名（二选一即可，推荐官方命名）：

| 目录名 | 说明 |
|---|---|
| **`PBP_Python_module_addon`** | 官方命名（zip 解压后即此名），优先识别 |
| `module-addons` | 兼容命名（早期版本/手工放置） |

- 程序会在源码目录同级查找上述两种名字，两者都识别、去重；
- 如果你把模组放到了其他位置（如 Downloads），程序找不到是**正常现象**——请放到程序目录同级（见下）。

Folder name: the program recognizes BOTH `PBP_Python_module_addon` (official, preferred) and `module-addons` (legacy) next to the program source. If the module sits elsewhere (e.g. Downloads), the probe cannot see it — move it next to the program folder.

## 三、如何添加模组 / How to add

### 方法 A：给正在使用的程序（推荐）

```text
1. 解压 PBP_Python_module_addon.zip，得到 module-addons 文件夹
2. 把 module-addons 文件夹放到与程序目录同级的任意位置，例如：
      C:\my\bkt_app_v200\bkt_app\     ← 程序源码目录
      C:\my\bkt_app_v200\module-addons\  ← 模组放这里（平级即可）
3. 打开程序 → 「快照缓存」下方「算法引擎」区 → 点「🔍 环境自检」
4. 弹窗应显示「module-addons 模组可用」；若提示版本不匹配/文件损坏，请重新下载官方模组
```

### 方法 B：验证基准回归（可选）

```cmd
:: 1. 准备一份 payload.json（可从程序导出，或参考回归工具包 fixture）
:: 2. 进入模组 verify 目录：
cd module-addons\verify
:: 3. 运行（自动优先系统 py -3.12，其次便携 Python）：
run_verify.bat payload.json out.json
:: 4. 成功后输出 verify_out.json（含 result + warn，scores 数与 payload 学生×模块一致）
```

### How to add (English)

```text
1. Extract PBP_Python_module_addon.zip → a folder named module-addons
2. Place it next to (at the same level as) your program source folder:
      C:\my\bkt_app_v200\bkt_app\        ← program source
      C:\my\bkt_app_v200\module-addons\  ← module here
3. Open the app → "Algorithm Engine" panel → click "🔍 Check Environment"
4. The dialog should show "module-addons available"; on version mismatch/corruption, re-download the official module.
```

## 四、三级环境自检对应关系 / 3-tier probe

程序启动/点「环境自检」时，`/api/env_probe` 按优先级判定：

| 优先级 | 环境 | 判定 | 结果 |
|---|---|---|---|
| 1 | 本机系统 Python | 3.12.x + amd64 + flask/numpy（严格基线） | 满足 → 直接复用 |
| 2 | 本地 module-addons 模组 | manifest `module_version`=0.0.2 + `official=true` + 便携 Python 完整 | 满足 → 启用可信环境（⭐官方） |
| 3 | 无可信环境 | — | 弹引导：方案 A 装基线 Python / 方案 B 下载官方模组 |

**注意**：基础前端功能（BKT 计算、图表、导出）**始终可用**，不依赖本模组；只有 Python 侧基准回归/结果比对才需要可信环境。

## 五、职责隔离与纪律 / Isolation rules

- 本模组的便携 Python **仅用于基准回归、结果比对**；BKT 业务推理在前端算法引擎（WebWorker 沙箱 / 主线程），两套计算引擎职责隔离、互不干扰。
- 每次更新模组必须升级 `manifest.json` 的 `module_version`，主程序严格校验。
- 依赖一律使用预编译 **win_amd64 wheel**（禁源码编译，防 ABI 差异导致结果不一致）。
- 便携 Python 为进程级临时环境：不修改系统 PATH、不写注册表、用完无残留。

## 六、常见问题 / FAQ

| 问题 | 处理 |
|---|---|
| 环境自检显示"模组版本不匹配" | 模组过旧/过新：重新下载官方 `PBP_Python_module_addon.zip` 覆盖 |
| 显示"便携 Python 缺失/损坏" | 解压不完整：重新解压；确认 `python-3.12.0-embed-amd64\python.exe` 存在 |
| run_verify.bat 报"未找到可信 Python" | 系统无 py -3.12 且模组内 python.exe 缺失：按上一条处理 |
| 想装别的库 | 不要往便携 Python 里手动装非基线库；请等待官方模组更新 |

© Polar Blue Panther · 本模组辅助工具类代码采用 MIT 协议（可自由使用/修改/分发，保留版权声明）；其余内容随主程序分层开源授权（详见程序内用户许可协议）。
