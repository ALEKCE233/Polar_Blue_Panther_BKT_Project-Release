# PolarBluePanther_BKT project top-level architecture document (project_arch.md)

> **Bilingual edition / 双语版本**：本文件英文译文在前、中文原文在后；译文为机器辅助参考译文，若与中文原文有歧义，以中文原文为准。
> The English translation appears first, followed by the original Chinese text. The translation is machine-assisted for reference; the Chinese original prevails.


> **Applicable version**: v1.2.3 (`bkt_app_v123\bkt_app\`, semantic version v1.2.3, finalized project) - **v1.3.3 Synchronization Note**: The main body of this document architecture is based on the finalized version of v100/v1.2.3 (the core architecture remains unchanged). **v1.3.0 Supplement**: Cache layer `cache.py` (9 interfaces, see 4.3.7) and `cache/`, `exports/` runtime directories, required interfaces 14 → 19, Flask routing 12 → 20. **v1.3.1 additions (four bug fixes, all in the front end)**: ① `saveSnapshotDebounced` added return; ② Export configuration table priority **system save dialog** (json/csv restrictions, cancellation does not count as failure, downgrade download when not supported); ③ Confirmation pop-up window `onCancel` callback ("Real execution after confirmation"); ④ Snapshot entry expand/collapse button. **v1.3.2 additions (two items from iteration v1.3.1, both on the front end)**: ① Delete the "Export file" button, export file list and rename control (`toggleExports`/`refreshExportsList`/`renameExport` have been removed, and the backend `cache.exports_list`/`cache.exports_rename` interface is retained); ② The snapshot list is changed to **Unified" Expand all / "Collapse all" button ** (`expandAllSnapshots`/`collapseAllSnapshots`, delete item by item `toggleCacheItem`/`.cache-toggle`, expand all by default). **v1.3.3 addition (semantic correction, front end)**: "Collapse all" is changed to **Collapse to hide the entire snapshot** (including name/label/icon/operation button, `.cache-item-btns` → `.cache-item`, style `.cache-item.collapsed{display:none}`); "Expand all" restores all entries. For the content of the user license agreement (license.js 10-second countdown, bilingual license pop-up window on the same screen), see Chapter 1 of the "User Use and Maintenance Manual" (v1.2.5 finalized). **v2.0.0 (v2.0.0 front-end core architecture innovation) additions**: ① Added `envprobe.py` (environment baseline three-level self-test: system Python strict baseline 3.12.x + amd64 → module-addons official module → guided installation, reject non-standard versions); ② Added front-end algorithm base `static/kt\` (7 files: KTR registry / KTV Pre-verification / bkt-core.js JS algorithm transplantation / kt-algorithms.js registration statement / kt-log.js report generation / KTS dual-mode scheduler / kt-worker.js sandbox entry); ③ All front-end algorithm calls converge to `KTS.dispatch("bkt.*")` (registry → verification → main thread or WebWorker sandbox), unregistered algorithms are prohibited from scheduling; ④ Dual-engine consistency: front-end JS engine and Python benchmark engine calculation results diff=0 (tolerance 1e-6); ⑤ Flask routing 20 → 22 (new `/api/env_probe` and `/api/engine_verify`); ⑥ module-addons plug-in module ecology (portable Python 3.12 + precompiled wheel, independent distribution without entering the main package, manifest version contract); ⑦ selftest Extensions (PY_CORE plus envprobe, STATIC_FILES plus 6 kt files, FRONTEND_MARKERS plus KTS.dispatch/initEngine/checkEngineEnv). **v2.1.0 supplement (PBP open source plug-in standard communication protocol)**: ㉑ Added `plugin_scanner.py` (plug-in scanning/version coverage/dependency topology/cyclic dependency/conflict/integrity/signature verification full set of self-checks, 9 checks); ㉒ pretest Integrated plug-in self-check card (official ⭐/community🌐/unsigned🔖/signature exception⚠️, integrity orange alarm card, unknown file prompt, circular dependency/conflict alarm); ㉓ official plug-in whitelist (`pbp.python_module_addon` signature `PBP-OFFICIAL-PYTHON-ADDON`); ㉔ plug-in dependency system (version range/multi-layer nesting/circular dependency entire chain disabled); ㉕ Plug-in conflict detection (all conflicts with each other are disabled); ㉖ Unknown file detection (pop-up prompts to check the protocol format); ㉗ Official module upgrade v0.0.2 (standardized manifest + file hash list, backward compatible with v0.0.1); ㉘ Cleaning up envprobe.py residual dead code.
**v2.3.0 supplement (dual-layer plug-in system + module dual-role classification)**: ① Plug-in components are officially divided into two layers: **module-addon (plug-in module, with registry, visible to users)** and **plug-in (small component library, no registry, invisible to users)**, both of which are one-way dependent (module-addon → plug-in, reverse references are prohibited); ② module-addon is further divided into two parts according to roles. **🟩Basic base module (foundation, bound at startup, forever forced to enable, non-disableable/non-hot-swappable)** and **🟢Optional extension module (extension, hot-swappable start and stop, state persistence)**; ③ Added `plugin_loader.py` dual-layer plug-in loader (upgraded above v2.1.0 `plugin_scanner.py`, including ModuleAddonLoader/PluginLibraryLoader/DependencyResolver/RegistryIsolator/StatePersistence); ④ New `plugin-libraries/` Plug-in library directory and runtime status file `module_states.json` (only persistent extension module start and stop Boolean state); ⑤ Chapter 8 adds "plug-in dependency direction red line/base module forced activation red line/status persistence red line". The dual-layer plug-in system loading occurs on the **main client side**, and the kernel/client dual-process architecture isolation established in v2.2.0 remains unchanged (see 4.7 and Chapter 8 8.6c for details).
**v2.0.1 additions (revised/fixed)**: ⑭ pretest returns to relaxed mode (only warns if the Python version does not comply, and continues to start after user confirmation); ⑮ pretest confirmation countdown 60→**300 seconds**, web page timeout 25→**600 seconds**; ⑯ pretest adds plug-in module identification card (⭐official/🌐unofficial bilingual mark); ⑰ pretest H5 Run occupancy detection (detect another console is open → prompt and end); ⑱ launcher/exe run occupancy detection (detect another PolarBluePanther_BKT.exe → prompt and exit); ⑲ Restart safe mode after crash (automatically try to enable plug-in portable Python suite; if not found, a warning will be issued, and the user will enter normally after confirmation); ⑳ **envprobe module directory name compatibility fix** (identify PBP_Python_module_addon and PBP_Python_module_addon at the same time) module-addons; official/unofficial identification; module contract upgraded to 0.0.1).
**v2.4.0–v2.4.2 supplement (Addon/Plugin dual-layer architecture + kernel independence)**: **v2.4.0 (Addon/Plugin architecture innovation)**: ① All forward-compatible logic of v2.x is abolished, and plug-ins are officially divided into **Addon (system-level large module, put `addons/`)** and **Plugin (hanging in an Addon Subject/model/channel plug-in under `plugins/`**, add `addon_loader.py` (double-layer loading at runtime, official three conditions: whitelist + signature + official=true) and `version_guard.py` (four-level two-way version constraints, support ==/interval/multi-interval); ② Added **ModuleAddons tab** on the right side of the main interface: Addon with panel is rendered here via the host bridge `window.PBPAddon` Except for UI and skin classes, the rest shall not occupy space outside the main interface; ③ The base `pbp.python_runtime` (portable Python 3.12) starts binding, cannot be hot-swapped, and does not enter the ModuleAddons drop-down; ④ The status file `addon_states.json`/`plugin_states.json` (start-stop Boolean state), the old `module_states.json` is only a compatibility residue. **v2.4.1 (UI bridging and the first batch of official modules)**: ① Fixed the degradation of BKT's all-right/all-wrong data "Parameters cannot be recognized and still give a pass" (skip EM and notice a significant alarm, see §4.4b); ② All module management cards are retracted/opened, the base is on top, and the refresh is not automatically expanded; ③ Official modules included with the package: `pbp.chart3d` (pure front-end 3D graphics), `pbp.eternal_sofia` (offline LLM/vision, including eye_of_sleuth, reader, office, wheel_switcher, model declaration), `pbp.grey_box_addon`, `pbp.primary_school_bridge` (7 disciplines include STEAM/STEM). **v2.4.2 (kernel independence + adaptation slot + expansion)**: ① BKT kernel independence is `panther-bkt-core/` (`bkt_core.py` freezing algorithm zero change + `bkt_core_server.py` port 5001 independent process + `core_cli.py` command line + `manifest.json` at the same level as exe kind=`pbp.kernel_core`), **It is not an addon, does not enter module management, and does not support hot plugging**; the client only calls through local HTTP, does not import/copy/different processes (process isolation; starting from v2.4.3, the kernel is changed to PBP private closed source license); ② Added official adaptation slot (Panther-Paw) Three channels, Eye-Of-Sleuth, visual model, etc.), no error will be reported when idle, and unknown files will not be entered; ③ Student ID can be edited (`state.stuIds`, regular `^[A-Za-z]*[0-9]+$`, ≤16 characters, unique roster, new automatic renewal); ④ Expansion MAX_STUDENTS=1024, MAX_MODULES/ITEMS/GROUPS=2048, seed overflow goes to EXT Zero collision in the namespace; ⑤ Anti-slip and stuck gate (single change Δ>200 bilingual second confirmation); ⑥ Added `pbp.panther_paw` (OMR/Excel marking/anonymous marking) and `pbp.merit_funnel` (big question → dimension → block, one question can have up to 256 dimensions, one-click import BKT). Newly added main program files have been registered in `plugin_scanner.APP_CORE_FILES/APP_CORE_DIRS`, build/dist/*.spec/*.bak/*.log and are automatically exempted from unknown file detection. For the specific usage of each module, please refer to Chapter 7·Supplement C of the "User Operation and Maintenance Manual".
**v2.4.3 supplement (kernel protocol privatization)**: The BKT inference kernel has been changed from the original "AGPLv3 + commercial authorization dual license" to the author's own **PBP private closed source license** (see `LICENSE-CORE.md`). It is only distributed in compiled binary, does not disclose the kernel source code, and prohibits reverse engineering/commercial use/secondary distribution; the client private license, module MIT, and material CC-BY-NC-SA three-tier license remain unchanged. The process isolation architecture continues to be established in v2.4.3, which is the basis for the kernel's closed-source post-protection algorithm and prevention of reverse engineering.
> **Document Nature**: Top-level architecture description, not line-by-line code comments. Only describe module responsibilities, data flow, constraints and evolution.
> **For readers**: project maintainer (some knowledge of Python, zero basic knowledge of JS/H5).
> **Evidence Principle**: All descriptions are based on v1.2.3 source code, "BKT Version Evolution Pattern Analysis Report" (early/late/v120-v122 increment), and regression tool kit actual measurements; it is not possible to mark [to be verified] from the source code or report confirmation, and no speculation is made.
> **Document Verification**: Each section of this document can be checked one by one against the independently generated "project_arch verification list" (this list contains two parts: automated regression and manual acceptance).

---

## 1. Project Overview

### 1.1 Project purpose

**Polar Blue Panther BKT** (hereinafter referred to as PBP_BKT) is a **locally running educational research tool**: taking a group of students' 0/1 response data (such as "Can they do a certain type of question"), use the **Bayesian Knowledge Tracing (BKT)** algorithm to calculate the knowledge mastery probability of each student, and then present the results in two ways: text (FakeShell simulation terminal) and charts, and supports exporting charts as **PNG / SVG/PDF** Illustrations (can be used in papers).

In one sentence: **Input 0/1 answer sheet → Output each student's mastery probability, grade, early warning list and editable vector chart**.

Running form: After the teacher starts the machine, the browser opens `http://127.0.0.1:5000`, and the left side uses modular controls to input/adjust **student response data, block division, BKT initial parameters, statistics and warning settings**, and the right side switches between **FakeShellOutput (text output)** and **VectorGraphics (true vector graphics + resource monitoring)** to view the results; all changeable parameters can be exported as a JSON configuration table, and the scene will be restored the next time it is imported. **Purely offline**, does not rely on any external cloud services (D3, fonts, and icons are all built-in locally).

### 1.2 Target users

- **Primary School Teachers**: Enter the response data of class students, check which students/modules are in the warning range, and provide differentiated guidance (v1.2.2 adds a touch-screen friendly interaction of "click the chart to view single column/single file student details" for teachers to check item by item).
- **Education Researcher**: Use BKT to conduct knowledge tracking experiments and export **real vector illustrations** (SVG/PDF, Illustrator editable) and data tables.

### 1.3 Core design philosophy (throughout all versions)

1. **Core algorithm frozen**: BKT four-parameter model, EM fitting, and recursive reasoning have had **zero changes** to the function body since v1 was finalized (proven by hashing in 17+ consecutive versions, still the same in v1.2.3), and all iterations focus on peripheral engineering, front-end visualization, and export capabilities.
2. **Decoupling core computing and front-end display**: The back-end Python is responsible for calculation, and the front-end browser is only responsible for collecting input and rendering results. The two communicate through JSON API.
3. **"The algorithm is written right once, and the peripherals are continuously engineered"**: The essence of the project is a **teaching tool** rather than an algorithm research project (based on: version evolution analysis report rule 1 + v120-v123 incremental analysis).
4. **Export serves academic illustrations**: Starting from v1.2.0, the chart engine is changed to D3.js true vector scheme, and SVG/PDF is exported as editable vector instead of bitmap encapsulation (v120-v122 incremental analysis §3).

---

## 2. Technology stack list

| Technology | Purpose | Version Requirements | Evidence (Source Code Location) |
|---|---|---|---|
| Python | Main running language | **3.12.x** (pretest will detect, non-3.12 will give a warning) | `pretest.py` `probe_py312`; `run.bat` takes priority `py -3.12` |
| Flask | Web backend framework (local HTTP service) | Already installed | `app.py` `from flask import Flask...` |
| NumPy | BKT numerical calculation (forward/backward/statistical) | ≥1.26.0 | `bkt_core.py` `import numpy as np`; `pretest.py` CHECKS |
| **D3.js v7** | **Front-end charting engine (true vector SVG, replaces Chart.js since v1.2.0)** | Embedded `static/d3.min.js` (279KB) | `index.html` reference; `d3charts.js` header "based on D3.js v7" |
| Browser HTML5 | Front-end runtime environment (SVG / canvas / localStorage / fetch) | Modern browser | `pretest.py` HTML5 capability detection |
| tkinter | Graphical launcher window | Python comes with | `launcher.pyw` |
| PyInstaller | Package launcher as exe | Install when building | `build.bat` |
| psutil (optional) | Resource monitoring priority collection mode | Missing automatic downgrade | `resmon.py` `try: import psutil` |
| scipy / pandas / scikit-learn / pyBKT | **Cosmetic check**: pretest checks, but the main program **does not actually import the libraries** | See pretest CHECKS | `pretest.py` CHECKS list; `app.py`/`bkt_core.py` does not import these libraries |
| **JS (front-end algorithm engine, v2.0.0)** | **JS porting of BKT algorithm** (bkt-core.js), corresponding to Python line by line; unified call through registry/verification/scheduler | Embedded `static/kt/` (7 files) | `static/kt/bkt-core.js`, etc.; dual engine consistency diff=0 actual measurement |
| **module-addons official module (v2.0.0)** | Portable Python 3.12 + precompiled wheel, the only trusted environment for Python-side benchmark regression/result comparison | manifest `module_version`=2.1.0 contract | `envprobe.py` `_probe_addons`; `verify/verify_engine.py` |
| node + jsdom (test) | Regression toolkit Tier B page-level UI test (toolkit comes with vendor) | node ≥ 16 | `PolarBluePanther_BKT_RegressionKit` |

> ⚠️ **Maintainer Note**: Only **flask + numpy** is needed to actually run. pretest lists scipy/pandas/sklearn/pyBKT as a check item, which is a "declarative check" left over from history. Its absence will cause the startup to be blocked (a known defect, see Chapter 9 9.4).
> ⚠️ **Chart engine has been changed**: v1.1.2 and previous Chart.js (`chart.umd.js`) have been removed in v1.2.0, and currently there is only D3.js. Stop looking for or citing `chart.umd.js`.

---

## 3. Overview of directory structure

The following is the complete directory tree of v1.2.3 version (`bkt_app_v123\bkt_app\`). Packaged products (`build/`, `dist/`, `*.spec`, `__pycache__/`) do not participate in the running logic. **v1.3.0 Supplement**: Added `cache.py` (core·snapshot cache/export archive, about 300 lines) and runtime directories `cache\`, `exports\`.

```
bkt_app_v123\bkt_app\（v1.3.0 增补以 → 标注）
│
├── run.bat                      【启动脚本】双击入口：先跑 pretest.py，通过后才启动 app.py（纯 ASCII）
├── build.bat                    【构建脚本】用 PyInstaller 把启动器打包成 exe
├── launcher.pyw                 【外围】图形化启动器：无黑窗后台起服务 + 小控制窗
├── pretest.py                   【测试工具·启动前自检】检查 Python/依赖/HTML5，用退出码放行或拦截（约 722 行）
├── pretest_nopython.html        【静态提示页】系统无 Python 时由 run.bat 打开
├── selftest.py                  【测试工具·结构自检】AST 检查源码结构、注册表接口（19 项）、分层纯度、前端标记（v2.0.0 加 envprobe/kt 文件/前端引擎标记）
├── app.py                       【核心·后端服务】Flask 路由（v2.0.0：22 个，新增 /api/env_probe 与 /api/engine_verify）+ FakeShell 文本生成（唯一 HTTP 入口）
├── bkt_core.py                  【核心·算法层·禁止修改】BKT 计算纯函数（EM/推理/统计/预警，约 421 行）
├── config_io.py                 【核心·配置 IO】配置表 JSON/CSV 生成与解析校验 + 隐私闸门（约 1357 行）
├── cache.py                     → 【核心·快照缓存/导出归档】save/list/preview/clear/status/标记 + exports 管理（9 接口，v1.3.0 新增）
├── envprobe.py                  → 【核心·环境基线探测（v2.0.0）】三级自检：系统 Python 严格基线 / module-addons 模组 / 引导文案（拒绝非标版本）
├── i18n.py                      【外围·后端词典】中英文文案（ZH/EN 两套，约 115 行）
├── registry.py                  【核心·注册表】函数注册与唯一调用入口（REG.call，约 111 行）
├── state.py                     【核心·状态层】默认数据 + 运行期只读状态（唯一状态归属地，约 141 行）
├── resmon.py                    【外围·资源监视】采集 CPU/内存/GPU 等硬件与占用（降级容错，约 451 行）
├── polar_blue_panther.ico       【资源】图标文件
├── splash\                      → 【外围·启动片头（v2.4.1）】桌面品牌动画（零第三方依赖，仅 tkinter+winsound）
│   ├── splash_player.py         → 【外围】片头播放器（无边框/居中/15fps/音画同步/ESC跳过/静默兜底，S1–S9）
│   ├── Activate_Animation.wav   → 【资源】启动音（44.1kHz 立体声，winsound 异步播放）
│   └── frames\                  → 【资源】98 帧 PNG（frame_001–098，15fps，1280×720）
├── README.md                    【文档】版本更新速览 + 使用说明（v1.2.4 起随版本同步，见 9.1）
├── plugin_scanner.py            【核心·插件扫描】v2.1.0 插件自检（9 项检查；v2.3.0 部分职责移交 plugin_loader.py）
├── plugin_loader.py             → 【核心·双层插件加载器（v2.3.0）】module-addon/plug-in 双层加载、依赖解析、注册表隔离、状态持久化
├── module_states.json           → 【运行期生成（v2.3.0）】🟢扩展模组启用/禁用状态持久化（仅存 plugin_id↔布尔，首次启动自动生成；损坏自动回退默认并备份 .bak）
├── cache\                       → 【运行期生成】自动快照：latest_snapshot.json（覆写）+ backup_时间戳.json（滚动 15 份）+ clean.flag
├── exports\                     → 【运行期生成】用户导出正式文件（json/csv；v1.3.2 起 UI 不再列表管理，归档保留）
├── module-addons\               → 【外挂模组目录（v2.3.0）】用户安装的 module-addon（🟩底座/🟢扩展）放这里，可位于 bkt_app 内部或同级
└── plugin-libraries\            → 【插件库目录（v2.3.0 新增）】plug-in 小型组件库放这里（无注册表、用户不可见、随上层模组按需加载/卸载）
│
└── static\                      【前端静态资源目录】
    ├── index.html               【前端·页面骨架】左侧控制面板 + 右侧双标签页 + 各弹窗（v1.3.0 配置区含导出/导入配置表 + 快照缓存，虚线分隔；v1.3.2 起无导出文件列表控件）
    ├── app.js                   【前端 JS·高风险】前端交互主逻辑（91KB，约 2450 行，见 4.3.6）
    ├── d3.min.js                【第三方库】D3.js v7 UMD 构建（279KB，勿动）
    ├── d3charts.js              【前端 JS·高风险】D3 真矢量图表引擎（spec 中间层 + SVG 渲染，41KB，约 1086 行）
    ├── vexport.js               【前端 JS·高风险】真矢量导出模块（SVG/PDF/PNG，20KB，约 470 行）
    ├── i18n.js                  【前端词典】中英文文案（33KB，约 640 行，键数随版本增长）
    ├── style.css                【前端样式】全部外观样式（36KB，约 1000 行，v1.3.0 含 cache 样式）
    ├── license.js               【前端逻辑】用户许可弹窗（10 秒倒计时 + 本地/服务端双记录，约 121 行）
    └── avatar.png               【资源】头像图片
```

> Description: The v120 directory adopts the `v120\` subdirectory structure (like earlier versions), v121/v122/v123 restores the `bkt_app\` subdirectory; `chart.umd.js` (Chart.js) has been removed from static since v1.2.0. Row numbers are approximations (±1 difference in row counting conventions).

### File risk flags

| tag | file | description |
|---|---|---|
| 🔒[The core cannot be modified at will] | `bkt_core.py` | Algorithm freeze area, changes will destroy the foundation of the project (see Chapter 8 for red lines) |
| 🔒[The core cannot be modified at will] | `registry.py`, `state.py` | The architecture is layered core, modification will cause selftest to fail |
| ⚠️[Front-end JS, high risk] | `static/app.js` | Single file 91KB, no module splitting, the maintainer is not familiar with JS, **Minimize changes** |
| ⚠️[Front-end JS, high risk] | `static/d3charts.js`, `static/vexport.js` | The new chart engine and export module in v1.2.0 are strongly coupled with app.js. Changes require simultaneous verification of drawing and export |
| ⚠️[Front-end JS, high risk] | `static/index.html`, `i18n.js`, `license.js`, `style.css` | Strong coupling with app.js/d3charts/vexport, changes need to be tested synchronously |
| ✅[Modifiable configuration·Peripheral] | `splash/splash_player.py`, `splash/frames/`, `splash/*.wav` | The startup title is a pure display layer (v2.4.1), and frames/sounds can be replaced, but the player only allows import `os/sys/tkinter/winsound`, any missing material must be silently skipped |
| ✅【Modifiable configuration】 | `state.py`’s `DEFAULT_SEQS` / `DEFAULT_PARAMS` | The default student sequence and default parameters can be changed (you need to evaluate the impact by yourself after the change) |
| ✅【Modifiable configuration】 | Static resources other than `static/d3.min.js`, `README.md` | Documents and icons can be updated at will |

---

## 4. Module division and dependencies

### 4.1 Overview of layered architecture (established in v1.0.0, inherited in v1.2.3; the front end adds chart/export submodules since v1.2.0)

```
┌─────────────────────────────────────────────────────────────┐
│  上层 UI：app.py（后端路由） + static/（前端页面）             │
│    ↓ 只允许 REG.call("接口名", ...) 调用                      │
│  注册表 registry.py（唯一调用入口，禁止裸调底层函数）           │
│    ↓ 分发                                                    │
│  ├─ 计算层 bkt_core.py   纯函数，不持有全局可变状态            │
│  ├─ 状态层 state.py      唯一状态归属地，对外返回深拷贝         │
│  ├─ IO 层 config_io.py   配置读写 + 校验 + 隐私闸门            │
│  └─ 监视层 resmon.py     硬件/资源采集（仅本机显示）            │
└─────────────────────────────────────────────────────────────┘
前端内部（v1.2.0 起）：
  app.js（交互主逻辑） → d3charts.js（D3Charts.buildSpec/render 绘 SVG）
                        → vexport.js（VExport.serialize/svgToPdfBlob/svgToPngBlob 导出）
插件层（v2.3.0 起拆分为两层，加载在主客户端侧，内核侧不变）：
  ┌──────────────────────────────────────────────────────────────┐
  │ 模组层 module-addon（有独立注册表命名空间，控制台·模组管理面板可见）│
  │   ├─ 🟩 基础底座 foundation（启动时一次性绑定，永远强制启用，不可热插拔）│
  │   └─ 🟢 可选扩展 extension（运行时可热插拔启停，状态写入 module_states.json）│
  └───────────────┬──────────────────────────────────────────────┘
                  │ 单向引用（module-addon → plug-in，禁止反向）
                  ▼
  ┌──────────────────────────────────────────────────────────────┐
  │ 插件库层 plug-in（无注册表，用户不可见，随上层引用计数载入/卸载）   │
  │   被依赖终点：禁止嵌套依赖、禁止 import/引用任何 module-addon       │
  └──────────────────────────────────────────────────────────────┘
```

(Based on: `registry.py` header document string hierarchical convention diagram; `d3charts.js`/`vexport.js` header responsibility notes.)

**Three iron rules** (`registry.py` file header annotation original text):

1. The external interface must be registered in the registry, and naked calls from the upper layer to the underlying global functions are prohibited;
2. The calculation function registered into the table must be a **pure function** - input all parameters, output all depends on `return`, and never read or write global status (`selftest.py` will scan for violations at startup and locate the row);
3. Global variable state** only exists in `state.py`**, and **deep copy** will always be returned to the outside world (`_ReadOnlyView` prevents reverse writing).

### 4.2 Registry interface list (v1.2.3 actually registers 14; **v1.3.0 is 19**, 9 new cache.* see 4.4)

| Interface name | Layer | Corresponding function | Responsibilities |
|---|---|---|---|
| `bkt.gen_seq` | core | `gen_seq` | Use seeds to deterministically generate simulated answer sequences |
| `bkt.fit` | core | `fit_skill` | Single module BKT four-parameter EM fitting |
| `bkt.predict` | core | `predict_skill` | Master probabilistic recursion (predict first → learn → observe and update) |
| `bkt.grade` | core | `prob_to_grade` | Mastery probability → four levels (0.80/0.60/0.40) |
| `bkt.run` | core | `run_bkt` | BKT fitting main process (multi-module loop) |
| `bkt.stats` | core | `compute_stats` | BKT + individual/group statistics (`/api/run` actually calls it) |
| `bkt.warn_level` | core | `warn_level_of` | probability → warning level 0/1/2/3 |
| `bkt.warn` | core | `compute_warnings` | Three-level early warning list (0.75/0.65/0.55, anti-interval reversal) |
| `state.defaults` | state | `get_defaults` | Take default sequence/parameters (deep copy) |
| `state.snapshot` | state | `get_snapshot` | state read-only snapshot |
| `io.build_config` | io | `build_config_text` | Generate configuration table text (json default/csv compatible) |
| `io.parse_config` | io | `parse_config_text` | Parse and verify the configuration table (field path level error reporting) |
| `res.snapshot` | monitor | `get_snapshot` | Resource monitoring snapshot |
| `res.static` | monitor | `get_static` | Static hardware information (cached after first collection) |

(Based on: `@register(...)` decorator in four Python layer files, measured count 14.)

### 4.3 Responsibilities of each module

#### 4.3.1 BKT core computing module (bkt_core.py) - 🔒 Algorithm freezing area

- **Positioning**: Pure function layer. Does not hold any module-level mutable state (file header comment [Pure Function Layer]).
- **Algorithm parameters**: Default four parameters `PL0=0.30, Pt=0.15, Pg=0.20, Ps=0.10` (defined in `state.py` and `DEFAULT_PARAMS`, passed in via `state.defaults`).
- **Core algorithm** (see Chapter 5 for details):
- `fit_skill`: Standard forward-backward EM (forward `_forward`, backward `_backward`, M-step revaluation four parameters), clip interval `PL0∈[0.01,0.99]`, `Pt∈[0.005,0.60]`, `Pg∈[0.005,0.30]`, `Ps∈[0.005,0.10]` (**v2.4.1 tightening**, see §5.3b), convergence threshold `tol=1e-5`, maximum iteration 100 times; skip EM when all-right/all-wrong data hits degradation detection.
- `predict_skill`: The recursion order is fixed as **Predict the correct answer rate first → then "learn" (pL_after = pL + (1−pL)·Pt) → then perform Bayesian update based on observations**.
- `prob_to_grade`: ≥0.80 excellent / ≥0.60 good / ≥0.40 pass / the rest fail.
- `compute_stats`: Individual (common/weighted average) + group (weighted average/variance/standard deviation).
- `compute_warnings`: The yellow/orange/red three-level threshold defaults to 0.75/0.65/0.55; **Secure logic**: If the configuration uses `黄≤橙`, it will force `橙=黄−0.10`, `红=橙−0.10` to prevent manual configuration changes from causing interval reversal.
- **Evolution Facts**: From v1 to v1.2.3, there are 17+ versions of the function body with zero changes (v112→v123 hash SAME); the increase in v6 is a new warning layer, and the decrease in v100 is just the default data migration to `state.py`. **v2.4.1 modified with authorization `fit_skill` (tightening EM boundaries + all-right/all-wrong degeneracy, see §5.3b), is a rare exception to the frozen kernel. **

#### 4.3.2 Python backend service module (app.py)

- **Position**: The only HTTP entry. At startup, `REG.autoload()` loads the modules of each layer to complete the registration, and then all the bottom layers are loaded through `REG.call(...)`.
- **Route list (20 in total in v1.2.3, the same as v1.1.2)**:

| Method | Path | Function |
|---|---|---|
| GET | `/` | Return `static/index.html` |
| GET | `/api/license_status` | Query whether the server records "agreed permission" (`.license_accepted` file) |
| POST | `/api/license_accept` | Write consent token |
| POST | `/api/license_reset` | Clear consent flag |
| GET | `/api/defaults` | Return default data (80 student sequence + default parameters), internal `REG.call("state.defaults")` |
| POST | `/api/gen` | Generate extended answer sequence by seed (for expansion of student/number of items) |
| POST | `/api/run` | **Main calculation entry**: `REG.call("bkt.stats")` + `REG.call("bkt.warn")`, return log/log_cls/result/warn |
| GET | `/api/resources` | Resource monitoring snapshot (`REG.call("res.snapshot")`) |
| GET | `/api/version` | Program version number + registry interface list (for self-test) |
| POST | `/api/export` | Export score table CSV (UTF-8 BOM, Excel can be opened directly) |
| POST | `/api/export_config` | Export the complete configuration table (json/csv, `json.loads` self-check before exporting) |
| POST | `/api/import_config` | Import configuration table (return errors/warnings, field path positioning) |

- **FakeShell text generation**: `/api/run` internally uses `add(text, cls)` to assemble the output text and line styles line by line (`log_cls`), and warn students of the line color (`WCLS={1:"wy",2:"wo",3:"wr"}`); all copywriting is checked by `i18n.get_strings(lang)`, and supports switching between Chinese and English.
- **Permission Difficulty**: `LIC_FLAG = .license_accepted` file, the server still remembers consent when the browser's localStorage is cleared.
- **Startup behavior**: Automatically open the browser after 1 second after `__main__` (unless the environment variable `PBP_NO_AUTOBROWSE=1` is set by the launcher to avoid repeated page opening), and the service monitors `127.0.0.1:5000`.

#### 4.3.3 Status / Registry / Resource Monitoring Module (new in v1.0.0)

- **registry.py (registry)**:
- `@register(name, layer, desc)` Decorator registration function; ** Repeatedly registering an interface with the same name directly throws ValueError** (anti-silent override).
- `REG.call(name, *args)` is the only recommended calling method; when `get()` is not registered, `RegistryError` will be thrown and a similar interface will be prompted.
- `autoload()` Automatically loads `state / bkt_core / config_io / resmon` four-layer trigger registration at startup.
- **state.py (status layer)**:
- **Unique state ownership**: Built-in `DEFAULT_SEQS` (80 students, 8-item 0/1 sequence) and `DEFAULT_PARAMS` (four parameters), v1.0.0 is imported from bkt_core in its entirety.
- `AppState.default_seqs()/default_params()` returns **deep copy**; `_ReadOnlyView` disables reverse modification through snapshot.
- Iron rule: The read-only status of the computing layer and IO layer will never be written back; any module other than this module may no longer hold module-level variable data.
- **resmon.py (Resource Monitoring)**:
- Static information (CPU model/memory brand/GPU/system version) **only cached once** permanently.
- Dynamic information (CPU/memory usage) **Find the difference between two samples**; priority will be given if psutil is available, otherwise it will fall back to Win32 API / /proc.
- **Full-process downgrade fault tolerance**: None will be returned if any item fails, and "—" will be displayed on the front end, which will never bring down the main program.
- **Privacy Agreement**: The collected data is only used for local display, the status layer is not written, and the configuration table is not entered (config_io is removed before being placed on the disk).

#### 4.3.4 Self-test test module (selftest.py + pretest.py)

- **selftest.py (code structure self-check, AST static check)**: `run_structure_check()` does 5 checks:
1. The required files are complete (`PY_CORE` 7 py files + `STATIC_FILES` 9 front-end files - v1.2.3 is `index.html/app.js/i18n.js/style.css/license.js/d3.min.js/d3charts.js/vexport.js/avatar.png`);
2. AST syntax check of all Python files;
3. **Hierarchical Purity `_check_purity()`**: Scan `bkt_core` module-level variables, and prohibit the occurrence of **uppercase named variable globals that are list/dict/set and have names containing `SEQ/DATA/STATE/PARAM/GLOBAL`**;
4. Whether the required interfaces (`REQUIRED_INTERFACES` 10 items) in the registry are fully registered, and layers with broken syntax are skipped in a chain to avoid false positives;
5. Front-end key nodes (`FRONTEND_MARKERS`: index.html 6 tags + app.js 8 tags including `D3Charts.buildSpec`/`VExport` + i18n.js 1 tag).
- The error reporting format imitates the `^^^` pointer style of cmd/IDLE, bilingual in Chinese and English.
- **pretest.py (running environment self-test, before the main program)**:
- Checked Python 3.12, 6 dependencies (flask/numpy/scipy/pandas/sklearn/pyBKT), browser HTML5 capabilities.
- The self-built temporary HTTP service (find an opening starting from port 5055) displays a bilingual self-check page, with a 60-second countdown or click "OK" to release.
- **Heartbeat mechanism (v1.1.1 reinforcement)**: The page will hit `/ping` every 1s, and the closed page will send `/abort`; only `/confirm?by=user` and not aborted will be released; the heartbeat will be interrupted for 4s or never connected (25s) → exit code 2/3, and the main program will not be started.
- Exit code: `0=放行 1=致命错误 2=用户取消 3=浏览器未打开`.
- When starting, **`structure_check()` is executed first (calling selftest). If the code structure is defective, it will be intercepted directly.

#### 4.3.5 Data IO and configuration module (config_io.py)

- **Configuration format evolution**: CSV v1 (keyword line, introduced in v3) → JSON v2 (self-describing, introduced in v5) → now `CONFIG_VERSION_JSON=3` (unchanged from v1.1.2, unchanged from v1.2.3), CSV remains as a compatible path (dispatched by extension/content sniffing).
- **JSON configuration structure**: `_说明/app/app_version/version/saved_at/student_count/lang/freeze/stats/skill_weights/modules/groups/warn/grades/charts`. Among them `warn` (0.75/0.65/0.55), `grades` (0.80/0.60/0.40, support chart-by-chart coverage), `charts[]` (including `type/module/source/students/group/pass_line/sort/follow_warn/grades`).
- **Validation philosophy** (consistent): report all errors at once, accurate to **line number (CSV) or field path (JSON)**, provide executable remediation guidance for illegal values, backward compatibility (default fields fall back to default and give warning). Type 5 error code `E_FILETYPE/E_FORMAT/E_DATATYPE/E_RANGE/E_CONSIST`.
- **Privacy Gate** (new in v1.0.0): `sanitize_snapshot()` recursively removes fields whose key names contain substrings such as `cpu/gpu/vram/memory/platform/serial` before exporting; `assert_no_hardware()` scans everything before placing the order, and throws a ValueError when it hits, refusing to export.

#### 4.3.6 Front-end H5 module (static/)

> Description from the maintainer's perspective (JS zero-based friendly version): The front end is equivalent to "an independent small program running in the browser". `index.html` is its **interface skeleton**, `app.js` is its **main program** (equivalent to app.py + part of the interface logic on the Python side), `d3charts.js` is **chart drawing engine** (turns data into pictures), `vexport.js` is **export printer** (save pictures into files), `style.css` is **appearance skin**, `i18n.js` It is **front-end dictionary**, `license.js` is **door-inspection**.

- **index.html**: Left control panel (number of students, tracking module, personal statistics, group statistics, vector charts, warning settings, run button, configuration import and export), double tab page on the right (FakeShellOutput/VectorGraphics, resource monitoring is embedded at the top of the chart page), left and right column drag bars, and four pop-up windows for permission/secondary confirmation/chart export/import results. All static copy has the `data-i18n` attribute.
- **app.js (⚠️ High-risk single file, 91KB)**: Maintain a front-end own `state` object (module/group/chart/weight, etc.), responsible for:
- Collect user input → `buildPayload()` Package → fetch backend API;
- Rendering module 0/1 grid, group, and chart configuration cards;
- `drawCharts()` calls `D3Charts.buildSpec(c, ctx)` to generate chart spec → `D3Charts.render(host, spec, ...)` renders SVG (four types of charts: polyline/column/sector/ranking);
- Resource monitoring polling (every 500ms `GET /api/resources` when switching to the chart page, data** only enters the DOM and does not write state**);
- Level/early warning linkage (`gradeThresholds(cid)`, `toggleGradeFollow`, etc.);
- Chart export entry (`exportChartImages`/`openChartExport`, actual export adjustment `VExport`).
- **d3charts.js (⚠️ High risk, 41KB, new in v1.2.0)**: True vector SVG chart engine, the core is the **spec middle layer** - first use `buildSpec()` to calculate "what to draw" into a pure data spec (coordinates/series/scale/color/reference line), and then use `render()` to determine "how to draw"; screen display, SVG export, PDF The exports share the same spec, so the three must be consistent. All graphics elements are native SVG elements (path/rect/circle/text), no bitmaps are embedded, styles are written as element attributes and do not rely on external CSS; the font is Times New Roman (academic graphics standard). v1.2.2 adds **click interaction** (point columns/sectors display permanent detail floating layer, highlight to enlarge, point blank to collapse) and `prepareForExport()` export purification.
- **vexport.js (⚠️ High risk, 20KB, new in v1.2.0)**: True vector export module: `serialize()` (SVG serialization as it is), `svgToPdfBlob()` (translate SVG primitives into PDF native drawing operators, use /Times-Roman for text, **both graphics and text are vectors**), `svgToPngBlob()` (2x resolution bitmap, used for pasting) Word/PPT).
- **i18n.js**: The front-end dictionary (zh/en) and the back-end `i18n.py` manage their own copywriting fields.
- **license.js**: Permission pop-up logic (**10 second countdown** can be checked (extended from 5 seconds starting from v1.2.5); localStorage + server-side dual records; if rejected, `window.close()` + full page prompt).
- **app.js (new responsibilities in v1.3.0)**: snapshot cache and export management - `markDirty()` (change capture delegation + 0/1 explicit trigger after grid/add/delete/run BKT, 300ms anti-shake) → `saveSnapshotInner()` POST `/api/cache_save`; 60s idle timer (subject to `idleGuardChk` control); `sendBeacon("/api/cache_save?clean=1")` anti-crash save when `pagehide`; start `initCacheSystem()` read `cache_status` (`has_snapshot && !clean_exit` → Crash recovery prompt); `refreshCacheList`/`previewSnapshot`/`restoreSnapshot`/`clearCache` (snapshot list/preview/restore/clear); `toggleExports`/`refreshExportsList`/`renameExport` (export file list/rename, **v1.3.2 deleted**); `exportConfig()` Read the format drop-down (json/csv) and refresh the archive list.
- **app.js (v1.3.1 fixes and additions)**: ① `saveSnapshotDebounced()` adds `return await saveSnapshotInner(false)` - the previous missing return causes manual saving to always get undefined and falsely reports "unknown error" (actually saved); ② `exportConfig()` takes precedence over `_saveViaPicker()` (`window.showSaveFilePicker` system save dialog box: suggestedName automatic naming, type restrictions json/csv, `AbortError` are regarded as cancellations and are not considered failures; downgrade `a[download]` when the browser does not support it); ③ Confirmation pop-up window mechanism - `showConfirm()` adds a fifth parameter `onCancel`, adds `cancelConfirm()` (cancel button and point mask use the same cancellation path), `clearCache()`/`restoreSnapshot()` is passed to onCancel, and is completely removed `setTimeout(res(false),0)` Answering defects; ④ `refreshCacheList()` Each snapshot adds `.cache-toggle` expand/collapse button + `toggleCacheItem()` (default latest expansion, backup collapse).
- **app.js (v1.3.2 simplification and changes)**: ① Delete `toggleExports()`/`refreshExportsList()`/`renameExport()` and two `refreshExportsList()` calls (export the exited system save dialog box, export file list/rename control is no longer needed; `exportConfig()` no longer refreshes the list after archiving prompts); ② Delete item-by-item `.cache-toggle` Rendering and `toggleCacheItem()` (all snapshots are expanded by default); ③ Added `expandAllSnapshots()`/`collapseAllSnapshots()` - traverse `#cacheList .cache-item-btns` to add and delete `collapsed` classes to achieve **unified collapse/expand all snapshots with one click**.
- **app.js (v1.3.3 semantic correction)**: `expandAllSnapshots()`/`collapseAllSnapshots()` operation object is changed from `.cache-item-btns` to **`#cacheList .cache-item` (entire snapshot)** - "Collapse all" collapses and hides the entire snapshot (name/label/icon/operation button), "Expand all" restores all entries; corresponding style `.cache-item-btns.collapsed` → **`.cache-item.collapsed{display:none}`**.

#### 4.3.6b Front-end algorithm base static/kt/ (new in v2.0.0 · Three layers of algorithm governance + sandbox)

| Documentation | Role | Description |
|---|---|---|
| `kt-registry.js` | **KTR Registry** | The only algorithm registration center; unregistered algorithms are prohibited from scheduling; only core metadata (ID/version/input and output infrastructure) is verified, and extended fields are reserved |
| `kt-validator.js` | **KTV pre-verification** | Call legality/core input parameter integrity/result legality (∈[0,1], NaN/null value/overflow interception); failure to throw standardized error code `KT_VALIDATION_*` |
| `bkt-core.js` | **Algorithm pure function (JS transplantation)** | Line by line correspondence with bkt_core.py (fit/predict/run/stats/warn/grade/warn_level); **Dual engine diff=0 actual measurement** |
| `kt-algorithms.js` | **Registration Statement** | 7 `bkt.*` algorithm metadata registrations (shared by page/WebWorker/regression testing) |
| `kt-log.js` | **Report Generation** | FakeShell bilingual output (aligned with i18n.py) |
| `kt-scheduler.js` | **KTS scheduler** | The only scheduling entry; dual mode (main thread default/WebWorker lazy loading); idle for 60s and destroyed; timeout of 30s to demote the main thread |
| `kt-worker.js` | **Sandbox Entry** | importScripts assembles autonomous algorithm units (independent chunks, does not pollute the global scope) |

**Dual-mode device adaptation**: `localStorage pbp_use_worker` (default false = low configuration main thread priority fluency; high configuration can open sandbox = calculation isolation UI zero blocking). The two modes share the same registry/verification rules/access parameter contract, and the **calculation results are completely consistent**.

#### 4.3.7 cache.py (new in v1.3.0 · Snapshot cache/export archive)

- **Location**: Peripheral service module with layer="cache". **Separation of responsibilities for the two data streams**: `cache/` = Temporary automatic snapshot for the program background (crash/power outage recovery, not for user editing); `exports/` = Formal file manually exported by the user (for paper/data analysis; starting from v1.3.1, the system save dialog box will be exported, and starting from v1.3.2, the front end will no longer browse/rename, and the archive will be retained).
- **9 interfaces**: `cache.save` (latest overwrite + millisecond timestamp rolling backup MAX_BACKUPS=15 + **Save before round-trip self-verification through io.build_config→io.parse_config, bad data will not be written to disk**), `cache.list`, `cache.preview` (compatible with old configuration + summary), `cache.clear`, `cache.status` (has_snapshot + clean_exit), `cache.mark_clean` (clean.flag), `cache.export_save` (archive exports/), `cache.exports_list`, `cache.exports_rename` (whitelist regular + path traversal protection + same-name coverage protection).
- **Security Constraints**: The file name is `_safe_name()` basename + regular whitelist; atomic write (`.tmp` + `os.replace`); `_BASE_DIR` is injected by `cac.init(BASE_DIR)` when `app.py` is started (no module-level global mutable state).
- **Front-end cooperation** (see 4.3.6): event-driven anti-shake 300ms; `pagehide` sendBeacon; starts the crash detection pop-up window.

### 4.4 Module dependencies (Python perspective)

```
app.py ──import──> registry / bkt_core(仅触发注册) / config_io(仅触发注册)
       │            resmon / cache / i18n
       │
       ├─REG.call("state.defaults") ──> state.py ──> registry.register
       ├─REG.call("bkt.stats"/"bkt.warn") ──> bkt_core.py ──> registry.register
       ├─REG.call("io.build_config"/"io.parse_config") ──> config_io.py ──> registry.register
       ├─REG.call("res.snapshot") ──> resmon.py ──> registry.register
       └─REG.call("cache.save"/"cache.list"/...) ──> cache.py ──> registry.register
              （cache 内部再经 REG.call("io.build_config"/"io.parse_config") 做快照自校验）

selftest.py ──import──> ast / bkt_core / registry（结构/纯度/接口检查）
pretest.py  ──import──> selftest（结构检查，最先执行）
launcher.pyw ──subprocess──> pretest.py → app.py（顺序执行）
run.bat      ──调用──> pretest.py（退出码 0 才启动 app.py）

前端内部（浏览器侧，非 Python import）：
  index.html ──script 顺序加载──> i18n.js → d3.min.js → d3charts.js → vexport.js → app.js → license.js
  app.js ──调用──> D3Charts.buildSpec/render（d3charts.js）＋ VExport.serialize/svgToPdfBlob/svgToPngBlob（vexport.js）
                ＋ 快照/导出管理（fetch /api/cache_* 与 /api/exports_*）
```

- **Non-existent** dependencies: `bkt_core.py` does not depend on app/flask; `config_io.py` does not depend on flask; `cache.py` does not directly read and write state (snapshot content is packaged and passed in by the front-end, and is self-verified by io.* before being placed on the disk); the front-end does not directly access the back-end Python internal state, only through the HTTP API; the front-end chart no longer relies on Chart.js.
- **Dependency direction discipline**: upper layer (app.py/front-end) → registry → bottom layer; the underlying modules are not dependent on each other (bkt_core does not import state, the state is passed in by the caller).

### 4.5 Text version of data flow diagram (core link)

```
┌──────────────┐   用户在左侧编辑：学生数 / 模块 0-1 数据 / 参数 / 权重 / 编组 / 图表 / 预警 / 等级
│  用户操作     │
└──────┬───────┘
       │ 点击「▶ 运行 BKT」
       ▼
┌──────────────┐   app.js buildPayload()：把前端 state 打包成 JSON payload
│  前端打包     │   （modules 数组含每模块 name/items/params/data；另含 stats/warn/groups 等开关）
└──────┬───────┘
       │ POST /api/run（fetch）
       ▼
┌──────────────┐   app.py 收包 → REG.call("bkt.stats", payload)
│  Flask 后端   │   → bkt_core.compute_stats → run_bkt → 每个模块：
│  接收与分发   │       fit_skill（EM 拟合）→ predict_skill（递推）→ prob_to_grade（分档）
└──────┬───────┘       → compute_stats（个人/编组统计）
       │               → REG.call("bkt.warn", payload, result)（三档预警名单）
       ▼
┌──────────────┐   app.py 用 i18n 查表组装 FakeShell 文本（log）与行样式（log_cls），
│  返回 JSON    │   返回 {ok, log, log_cls, result, warn}
└──────┬───────┘
       │ 前端拿到响应
       ▼
┌──────────────┐   shellLogLines() 渲染 FakeShell 输出（含整行标色）；
│  前端渲染     │   drawCharts()：D3Charts.buildSpec(c, ctx) 生成 spec →
│               │   D3Charts.render() 用 D3.js 渲染 SVG（折线/柱状/扇形/排行）
└──────┬───────┘
       │ 用户点「⤒ 导出图表」（格式 PNG / SVG / PDF）或「⤓ 导出 CSV」
       ▼
┌──────────────┐   导出图表：app.js 先 D3Charts.prepareForExport(svgEl) 净化，
│  导出模块     │   再 VExport.serialize（SVG）/ svgToPdfBlob（PDF）/ svgToPngBlob（PNG 2x）下载
└──────────────┘   导出 CSV：POST /api/export → 后端生成 UTF-8 BOM CSV 下载
```

(Bypass: When configuring import and export, go through `POST /api/export_config` / `POST /api/import_config`, the data will not be calculated by BKT; when resource monitoring goes through `GET /api/resources`, the data will only be displayed and not saved to the disk; starting from v1.2.2, clicking on the chart column/sector will pop up a resident detail floating layer. The floating layer is a DOM element, does not enter SVG, and does not affect the export.)

**v1.3.0 snapshot cache bypass** (event-driven, does not block the main link):
```
编辑配置 / 跑 BKT / 增删学生数据
  → app.js markDirty()（防抖 300ms）→ POST /api/cache_save
  → cache.py：io.build_config → io.parse_config 往返自校验 → 原子写 latest + 毫秒时间戳滚动备份（15 份）
闲置 60s（可关）→ 兜底补写；pagehide 卸载 → sendBeacon("/api/cache_save?clean=1") 防崩溃保存
启动时 GET /api/cache_status：has_snapshot && !clean_exit → 弹崩溃恢复提示
用户手动：GET /api/cache_list → GET /api/cache_preview?file=（预览）→ POST /api/cache_clear（清除）
导出正式文件：POST /api/export_config?fmt=json|csv → 自动归档 exports/ → GET /api/exports_list → POST /api/exports_rename
```

### 4.5b V2.1.0 dual-engine data flow (front-end algorithm engine vs. Python benchmark engine)

```
前端主线程：用户输入 → app.js runBKT → KTS.dispatch("bkt.stats", [payload], payload)
  → KTR 查注册表（未注册 → 标准化错误） → KTV 前置校验（入参/结果合法性）
  → 低配：主线程直接调 bkt-core.js；高配：WebWorker 沙箱懒加载计算
  → 结果（result + warn）回主线程 → d3charts.js 绘图 → vexport.js 导出
Python 基准：/api/engine_verify → envprobe 环境探测 → REG.call("bkt.stats"/"bkt.warn")
  → bkt_core.py（冻结算法） → 纯数值 JSON 返回（与前端 diff=0 比对，容差 1e-6）
环境探测：/api/env_probe → ①系统 Python 3.12.x+amd64 基线 → ②module-addons 模组（manifest 契约）
  → ③无可信环境：返回引导文案（方案 A 装基线 Python / 方案 B 下载官方模组），基础前端功能不受影响
```

**Separation of responsibilities**: BKT business reasoning is in the front-end algorithm engine (the page can be run offline); the Python benchmark engine is only used for benchmark regression and result comparison (module-addons portable Python is a process-level temporary environment, and does not change PATH or write the registry).

### 4.6 Export module description (true vector output since v1.2.0)

| Format | Implementation location | Implementation method | Introduction version |
|---|---|---|---|
| SVG | `static/vexport.js` `serialize()` | **SVG DOM serialization as it is**: lines/cylinders/sectors/text are all native primitives, Illustrator/Inkscape can be edited directly | v1.2.0 (v1.1.2 is a bitmap encapsulation, which has been abandoned) |
| PDF | `static/vexport.js` `svgToPdfBlob()` | **PDF native drawing operator** (re/m/l/c/f/S/BT...), use /Times-Roman for text, **both graphics and text are vectors**, no third-party library | v1.2.0 |
| PNG | `static/vexport.js` `svgToPngBlob()` | **2x resolution bitmap** (canvas redraw), for pasting Word/PPT | v1.2.0 (2x upgraded from 1x in v1.1.0) |
| CSV | Backend `app.py` `/api/export` | Backend generates score table CSV (UTF-8 BOM) | v1 is available |

- Export entrance: `exportChartImages()` (one-click export) / `openChartExport()` (select pop-up window: check chart + format drop-down + select all/unselect all).
- **Export Cleansing** (v1.2.2): Before exporting `D3Charts.prepareForExport(svgEl)` remove the transparent hit area (`.pbp-hit`) and restore the highlighted magnified geometry (`data-g*`) - only the static graphics themselves are included in the delivery file.
- File name sanitization: `_safeFileName()` automatically sanitizes file names; `EXP_EXT` maps format suffix.
- **Known limitations (v1.2.3 final version statement)**: PDF export is **beta version**, display problems may occur, **PDF Chinese character export is not supported at the moment** - `vexport.js`'s `winansi()` only releases WinAnsi (≤0xFF), Chinese characters (chart title/axis title/legend) will be replaced with "·" (Original code comment: "Standard fonts only support WinAnsi; out of range (such as Chinese)) · Replacement, guaranteed not to blow up the structure"). This restriction is clearly stated in the front-end export pop-up window copy (bilingual in Chinese and English) since v1.2.3. When Chinese PDF illustrations are required, it is recommended to use SVG or PNG instead (see 9.6).

### 4.7 Two-tier plug-in system + module dual role classification (new in v2.3.0)

Based on the v2.1.0 plug-in standard (`plugin_scanner.py`), v2.3.0 completely splits all plug-in components into two layers + three roles at the four levels of concept, architecture, UI, and protocol. This section only talks about architectural facts. For development specifications, see DEV_GUIDE.md.

#### 4.7.1 module-addon vs plug-in (two-layer definition and difference)

| Dimension | **module-addon (plug-in module)** | **plug-in (small component library/plug-in library)** |
|---|---|---|
| Semantic positioning | A **functional unit** that can be used independently (such as a portable Python runtime environment, LLM analysis module) | A **small tool library** (such as a data cleaning library, parameter tool library, and color matching library) that module-addon relies on does not constitute an independent function by itself |
| Function registry | ✅ Yes, and **each module has an independent namespace** (`registry_namespace`, such as `pbp.grey_box`) | ❌ **No registry**, the function is only called by the upper module through Python normally `import`, and does not enter any registry |
| User Visibility | ✅ Appears in the console **Mod Management Panel** | ❌ **Invisible to users**, the panel will never be displayed |
| Enable/disable | 🟩The base lock is forced to be enabled / 🟢The extension can be checked to start and stop | ❌ **No switch**, automatically loaded/unloaded with the reference count of the upper module |
| Nested dependencies | Dependable plug-in; 🟢 Explicit interdependence between extensions (circular dependency detection) | ❌ **Disabled** (dependency endpoint/leaf node) |
| Back reference | You can reference the lower layer you depend on | ❌ **Absolutely prohibited** import/reference any module-addon |
| Volume/Structure | KB ~ GB (🟩The base often contains a portable operating environment, which is larger in size) | Usually < 100KB, single file or a small number of files pure function library |
| Directory | `module-addons/` | `plugin-libraries/` (new in v2.3.0) |

> In one sentence: **module-addon is "a function that users can see and switch on and off"; plug-in is "a small tool library secretly used behind the module that users will never perceive." **

#### 4.7.2 🟩Basic base vs 🟢Optional extension (dual role of module-addon)

module-addon is divided into two roles according to `manifest.module_category`:

- **🟩Basic base module (`foundation`)**: The **basic computing environment** on which the system depends. **One-time binding** at startup, **forcibly enabled, non-disableable, non-hot-swappable** during operation - disabling/replacing during operation will cause the executing child process to crash or the computing environment to be inconsistent. **Not controlled by `module_states.json`** (even if the flag in the configuration is false, it is forcibly enabled to prevent the configuration from being damaged and causing the program to fail to start). Judgment: `module_category="foundation"` and `can_disable=false` (loader forced override). Existing examples: `PBP_Python_module_addon` (portable Python 3.12 runtime environment).
- **🟢 Optional expansion module (`extension`, default role)**: **optional component** that provides additional functions, **clickable checkbox, hot-swappable start and stop during runtime, and persistent start and stop status**. When it is dependent on other enabled modules, disabling it will be intercepted by the loader and prompted. Judgment: `module_category="extension"`, `can_disable=true` (default). Planning examples: BKT gray box enhancement, 3D vector drawing, LLM offline analysis, iFlytek/Seewo equipment adaptation, etc.

#### 4.7.3 Dependency direction icon (module-addon → plug-in, reverse direction is prohibited)

```
控制台·模组管理面板（用户可见）
  🟩 底座模组 [☑锁灰]  永远强制启用，"系统基础运算底座，不可禁用"
  🟢 扩展模组 [☑/☐]   可点击勾选，运行时启停
  📦 plug-in         不显示（用户不可见）
            │ 启用/禁用（仅 🟢扩展）；🟩底座永远启用
            ▼
module-addon 层（有独立注册表命名空间）
  ┌──────────────────┐        ┌──────────────────┐
  │ 🟩 Python 运行环境 │        │ 🟢 LLM 分析模组    │  🟢 灰箱增强模组
  │ (启动时绑定·不可禁用)│        │ (运行时可启停)     │
  └────────┬─────────┘        └────────┬─────────┘
           │ 引用                       │ 引用
           ▼                          ▼
  ┌──────────────────────────────────────────────────┐
  │ 📦 plug-in 层（无注册表，用户不可见）               │
  │   数据清洗库 / 参数工具库 / 配色库                 │
  │   ↑ 禁止反向引用  ↑ 禁止嵌套依赖  ↑ 禁止引用模组    │
  └──────────────────────────────────────────────────┘
```

**Iron Law of Dependency**: ① Arrows can only go **module-addon → plug-in**, never in the reverse direction; ② Plug-ins cannot refer to each other (leaf nodes); ③ 🟢 Extensions can be interdependent but must be explicitly declared + circular dependency detection; ④ 🟩The base does not depend on any extension module; ⑤ Plug-in must not import/reference/call any module-addon code.

#### 4.7.4 Registry isolation (independent namespace)

The main program core registry `registry.py` remains unchanged (registration `bkt.*`/`state.*`/`io.*`/`res.*`/`cache.*`). Each module-addon registers the interface (such as `pbp.grey_box.run`, `pbp.llm.analyze`, `pbp.python_runtime.exec` under its own `registry_namespace`. **Not shared across modules by default** to avoid function name conflicts; cross-module calls must explicitly reference the target namespace. plug-in **does not enter any registry**.

#### 4.7.5 Version isolation (version mismatch refuses to load)

The loader (`plugin_loader.py`) performs version verification before loading: ① manifest `compat_app` is compatible with the main program version constraints; ② the plug-in/module dependency declared by the module **exists** in the plug-in directory; ③ the dependency **version range** satisfies (`>=, <=, >, <, ==`, comma separated); ④ role verification (the dependent module-addon must be `extension`, the base cannot be relied upon by other modules). **If any of them are not satisfied → Directly refuse to load the module** (does not affect other modules that do not depend on it). If the plug-in version does not match, the upper module will not be loaded.

#### 4.7.6 Hot plug constraints

- **🟩Dock: Does not support hot swapping**. It must be loaded once at **startup** and meet: no runtime state changes, no running state assumptions other than long connections/subprocesses/file locks; disabling it during operation will cause the subprocess to crash (see 8.6c red line for details).
- **🟢Extension: Support hot swapping**. It can be started and stopped at any time during operation. When uninstalling, first check "whether it is also dependent on other enabled modules", and intercept it if it is; if not, uninstall its registry, and check whether the reference count of the plug-in it depends on returns to zero - if it returns to zero, the plug-in will be automatically uninstalled.
- **plug-in: no start-stop concept**, the life cycle is completely determined by the reference count of the upper module (if there is no module dependency, it will not be loaded; if the last dependent module is disabled, it will be automatically uninstalled).

#### 4.7.7 State persistence (module_states.json)

Only the start and stop status of **🟢Extension module** needs to be persisted (🟩The base is always forced to be enabled, and the plug-in follows the upper layer, and neither is included in the persistence file).

- File: `bkt_app/module_states.json` (same directory as `app.py`, automatically generated when started for the first time).
- Content: `plugin_id ↔ 布尔` only, **does not contain any student data/answer records/hardware information** (not subject to privacy gates).
- Read and write: read at startup and restore the start and stop of each expansion module accordingly; the user writes atomically immediately after starting and stopping the panel (write the temporary file first and then rename it to prevent half-write damage).
- Fault tolerance: file corruption (JSON parsing failure) → fallback to default (all extension modules are enabled), bad files are backed up to `module_states.json.bak`, default configuration is regenerated, and startup will never fail due to this.
- Newly installed extension modules (no records in the configuration) are enabled by default and written to the configuration.

#### 4.7.8 Double-layer loader composition (plugin_loader.py)

Upgraded above v2.1.0 `plugin_scanner.py` (scanner’s signature/integrity/unknown files, etc. self-checks are retained, and some responsibilities are transferred to the loader): `ModuleAddonLoader` (including `FoundationLoader` forced loading of the base, `ExtensionLoader` start and stop extension) + `PluginLibraryLoader` (plug-in on-demand loading/reference counting unloading) + `DependencyResolver` (version verification/cyclic dependency/topological sorting/intercepted by dependency) + `RegistryIsolator` (independent namespace) + `StatePersistence` (read and write module_states.json) + `PluginManifestV220` (parse the `plugin_type`/`module_category` fields added in manifest v2.2.0). Loading location: Scan `module-addons/` and `plugin-libraries/` inside `bkt_app/` and the same directory at the same time; compatible with v2.2.0 old `module-addons/` directory name, and the plug-in will be correctly classified by `manifest.plugin_type` even if it is mistakenly placed in `module-addons/`.

---

## 5. Core algorithm

### 5.1 Chunk independent BKT

Each knowledge block (such as "Conductor Identification" and "Circuit Connectivity") has an independent set of parameters** `PL0` (initial mastery probability), `Pt` (learning transfer probability), `Pg` (guess correct rate), `Ps` (error rate), and are fitted separately by block to avoid mutual contamination of different knowledge points.

### 5.2 Master Probabilistic Recursion (`bkt_core.predict_skill`)

Perform the following steps for each student in order of answering questions:

```
① 预测：p_pred = p_known
② 学习：p_known = p_known + (1 − p_known) · Pt
③ 观测更新：
     答对：p_known = p_known·(1−Ps) / [p_known·(1−Ps) + (1−p_known)·Pg]
     答错：p_known = p_known·Ps    / [p_known·Ps      + (1−p_known)·(1−Pg)]
```

### 5.3 EM parameter fitting (`bkt_core.fit_skill`)

Standard **forward–backward EM**, non-identical fixed point:

- Step E: `_forward` / `_backward` Calculate the posterior mastery probability of each step;
- M step: update `PL0 / Pt / Pg / Ps` from posterior statistics, iterate to `tol=1e-5` or `max_iter=100`.

> **Historical pitfall**: In the updated formula `Σ(pL_t1−pL_t)/Σ(1−pL_t)` of `pT` implemented in the first version, the numerator is always equal to `(1−pL_t)·pT`, resulting in the new value being always equal to the old value - EM is just like unfitting. The current version has been replaced by standard forward-backward EM. Check "Freeze Parameters" to skip the fitting and directly use the input values ​​for inference, making it easier to compare "initial values ​​vs fitted values".

### 5.3b Kernel defect repair annotation (v2.4.1): all-right/all-wrong degradation (unrecognizable parameters)

> 🔴 **KERNEL DEFECT-FIX NOTICE — v2.4.1 (notice of significant defects, please do not delete)**
> This is one of the very few explicitly authorized modifications to the frozen kernel `bkt_core.py` / `bkt-core.js` since v1 was finalized, and any subsequent version must not be silently rolled back.

**① Phenomenon**: When all the answers to a certain block (knowledge point) are "wrong" (0), the old version's default (uncheck "Freeze Parameters", that is, do EM automatic fitting first) will misjudge the final mastery probability of the block as "mastered" - actual measurement** A single student got all 8 items wrong → P=0.7242 (72.4 points, grade "good")**, which is contrary to teaching intuition; this problem has nothing to do with the class size (1~80 Everyone makes mistakes again). All pairs of data can correctly approach 1.0.

**② Root cause (parameter identifiability)**: There is no "right/wrong" change in all-wrong (or all-right) data, and EM cannot distinguish between "students have not mastered" and "students have mastered but made mistakes every time (slip)". The old version of EM places the upper limits of `P(guess)` and `P(slip)` at `0.60` (too loose), so EM converges to a degenerate solution with higher likelihood but absurd teaching: `PL0≈0.01, Pt≈0.377, Pg≈0.005, Ps=0.60` ("Learn quickly + make mistakes every time afterward"), and the posterior mastery does not decrease but increases.

**③ Fix A - Kernel tightening boundaries + degradation (Python and JS dual engines synchronized)**:
1. Tighten the EM parameter boundaries (`bkt_core.py` adds `GUESS_HI=0.30 / SLIP_HI=0.10 / LEARN_HI=0.60`, JS mirror `bkt-core.js` is synchronized): the upper limit of guess rate is 0.30, the upper limit of error rate is 0.10 (standard constraints of BKT literature such as Baker / Corbett / Aleven), and the upper limit of learning rate remains at 0.60; `PL0` is still [0.01, 0.99].
2. Added all-right/all-error zero information degradation detection: `_degenerate_check()` (JS side `degenerateCheck()`) recognizes that a certain block is all 0/all 1. If it hits, **skip EM, directly use the initial parameters** (`iterations=0`), and write `degenerate: "all_wrong" | "all_correct"` in the result `params[组块]` (normally `null`).

**④ Fix B - client consumption tags and alarms**: `app.py`'s `/api/run` and front-end `kt-log.js`'s `build()` read the `degenerate` tag and print an **orange Chinese and English bilingual alarm** (`退化数据保护 / Degenerate-data guard`) in the FakeShell output area; at the same time, do another `Ps>0.30` for the non-baseline kernel A safety net (`内核拟合保护 / Core fit guard`) to prevent abnormally high error rates from reflowing. The copy key is consistent in Chinese and English in `i18n.py` and `kt-log.js`.

**⑤ Actual measurement after repair (dual engines are consistent, diff=0)**:

| Input data | Before fix (old boundaries) | After fix (v2.4.1) |
|---|---|---|
| 8 items all wrong (1 person / 80 people) | 0.7242 · Good ❌ | **0.0252 · 2.5 points · Failed** ✅ |
| 8 items all correct | 1.0000 · Excellent | 1.0000 · Excellent (maintained) ✅ |
| Mixed (right and wrong) 80 people | Normal EM | Normal EM (seed 7 mean ≈ 0.873, more rigorous fitting) |
| Check "Freeze Parameters" | 0.0252 · Failed (already correct) | 0.0252 · Failed (unchanged) |

**⑥ Impact and compatibility**:
- The default four parameters `PL0=0.30 / Pt=0.15 / Pg=0.20 / Ps=0.10` and the recursive formula (predict first → learn → observe and update) are **unchanged**.
- Only works on parameter boundaries and degenerate data of "Auto EM Fit"; mixed class data results may be slightly different from the old version, in the direction of being more rigorous and consistent with the BKT literature.
- When dealing with a single person, extreme samples, or if you do not want automatic fitting, it is recommended to check "**Freeze Parameters**" (`freeze=true`) to directly use the input values for inference.
- The Python baseline engine (`bkt_core.py`, port 5001) and the front-end JS engine (`bkt-core.js`, main thread/WebWorker) are both synchronized, and Regression Toolkit No. 19 "Dual Engine Consistency" constraint continues to hold.

> **English summary**: In v2.4.1 the BKT kernel was fixed for the parameter-identifiability degeneracy. All-wrong (or all-correct) data carries no information, and the old loose EM bounds (guess/slip ≤ 0.60) let EM explain all-wrong answers as “mastered but always slipping”, wrongly rating an all-wrong student 0.7242 (Good). Fix A tightens the EM bounds to guess ≤ 0.30 / slip ≤ 0.10 (Baker/Corbett/Aleven) and skips EM on all-same blocks, tagging the result with `degenerate`; Fix B emits a bilingual warning in the console and adds a Ps>0.30 safety net. After the fix all-wrong → 0.0252 (Fail), all-correct → 1.0 (Excellent), mixed data fits normally, and the Python and JS engines stay identical.

---

### 5.4 Statistics and early warning

- **Weighted average**: `Σ(wᵢ·pᵢ) / Σwᵢ`, the weight is adjustable according to the block, and when it is all 0, it degenerates into a normal average;
- **Group variance**: Calculate the overall variance `σ² = Σ(xⱼ−μ)²/N` after taking the weighted mean of each person in the group;
- **Three-level warning** (threshold adjustable, default): Normal ≥0.75 ＞ Yellow ≥0.65 ＞ Orange ≥0.55 ＞ Red;
- **Four levels of sector chart** (independent threshold, default 0.80 / 0.60 / 0.40), you can check "Follow warning settings" to automatically access the warning threshold and lock it in gray.

---

## 6. Data model

### 6.1 Run request `payload` (frontend → /api/run)

```json
{
  "nStudents": 80, "freeze": false,
  "modules": [{"name": "导体识别", "items": 8,
               "params": {"PL0":0.30,"Pt":0.15,"Pg":0.20,"Ps":0.10},
               "rows": {"S01": [0,1,null,1,0,1,1,1]}}],
  "skillWeights": {"导体识别": 1},
  "groups": [{"name":"G1","members":["S01","S02"],"weights":{}}],
  "charts": [{"name":"图1","type":"bar","module":"导体识别",
              "source":"group","group":"G1","passLine":0.6,
              "sort":"id","followWarn":false,
              "grades":{"excellent":0.80,"good":0.60,"pass":0.40}}],
  "warn": {"on": true, "yellow":0.75, "orange":0.65, "red":0.55},
  "lang": "zh"
}
```

> `null` represents the **erased** grid: 0 is used to participate in calculations during runtime, but the `.` code is retained in the configuration file, and is still in an erased state after import - it will not degenerate into a real 0.

### 6.2 Configuration table (JSON, format version 3 / CSV format version 1)

Recorded in order `student_count → modules(数量/名称/项数/参数) → rows → freeze`, including `skill_weights / groups / charts / warn / grades / lang`.

**Import verification**: Report all problems at one time, each given **field path + error type** (file type error/format error/data type error/numeric range error/consistency error), for example: `charts[0].type 格式错误`, `modules[0].rows.S02 数据类型错误`. Non-fatal problems serve as "consistency reminders" and do not block imports.

---

## 7. Summary of key nodes in version evolution

(Based on: Five-stage timeline of version evolution analysis report + v120-v123 incremental analysis. The directory version number v4/v12 does not exist.)

### 7.1 Iteration phase

| Stage | Version | Main Line | Key Outputs |
|---|---|---|---|
| ① Evaluation expansion | v2→v6 | From "can be calculated" to "can be evaluated" | Personal/group statistics (v2) → Configuration persistence (v3) → JSON configuration (v5) → Three-level warning + Chart.js Chart (v6) |
| ② Engineering | v7→v9 | From "can be used" to "can be released" | Front-end dangling reference repair (v7) → full stack Chinese and English i18n + license + launcher (v8) → pre-start self-test pretest (v9) |
| ③ Experience polishing | v10→v13 | Bug fixes + charts added | License acceptance mechanism (v10) → Click penetration/animation repair (v11) → rank student sorting bar chart (v13) |
| ④ **Architecture Infrastructure** | **v100 (v1.0.0)** | **Reconstruction Layering** | Registry + State Isolation + Resource Monitoring + Structural Self-Check + Privacy Gate |
| ⑤ Configuration refinement | v110→v112 | Threshold refinement + export enhancement | Global grades (v110) → chart-by-chart grades (v111) → follow_warn linkage (v112) |
| ⑥ **Vector graphics** | **v120→v123** | **Engine replacement + true vector + interaction + finalization** | Chart.js→D3 (v120), rendering layout and PDF accuracy (v121), click interaction and export purification (v122), PDF beta statement and finalization (v123) |
| ⑦ **License Agreement Update** | **v124 (v1.2.4)** | Compliance completion + version unification | Chinese and English bilingual hierarchical open source license agreement; six module version numbers are unified |
| ⑧ **License Agreement Revision** | **v125 (v1.2.5)** | Fixed 4 points of user feedback | Bilingual on the same screen, no duplication of numbers, 10 seconds countdown, links in two lines |
| ⑨ **Snapshot cache/export management** | **v130 (v1.3.0)** | New cache layer | `cache.py` 9 interface + `cache/`/`exports/` + crash recovery + export archive |
| ⑩ **Four bug fixes** | **v131 (v1.3.1)** | Fix v1.3.0 front-end four defects | Manually save return value, system save dialog box, confirmation pop-up window onCancel, snapshot expand and collapse |
| ⑪ **Iterative Simplification** | **v132 (v1.3.2)** | Simplify v1.3.1 two items | Delete the export file list/rename control (retained in the back-end archive), and unify the "Expand All/Collapse All" button for snapshots |
| ⑫ **Collapse semantic correction** | **v133 (v1.3.3)** | Correct v1.3.2 semantics | Collapse = the entire snapshot (including name/icon) is folded and hidden, not just the operation button |

### 7.2 v100 (v1.0.0) architecture reconstruction: purpose and impact of changes (key points)

The layered architecture established in v100 (registry/state/resources/introspection/privacy) remains unchanged in v120-v123: the Python backend has zero changes except for the version number. Therefore, the meaning of v100 is still an "architectural watershed", and the meaning of v120-v123 is the "second curve of front-end engineering".

| Changes | Content | Purpose |
|---|---|---|
| Added `registry.py` | Function registry; all upper layers are `REG.call` | Unified entrance, naked debugging is prohibited |
| Added `state.py` | Default data migration + deep copy read-only | Centralized status management |
| Added `resmon.py` | Hardware/resource collection layer | Resource monitoring independent layer |
| Newly added `selftest.py` | Structure self-check + AST purity check | Architectural constraints executable |
| `config_io.py` Privacy Gate | `sanitize_snapshot`/`assert_no_hardware` | Hardware data will not be lost |

### 7.3 v120-v123 (v1.2.x) vector graphics and finalization (the focus of this stage)

**v120 (v1.2.0)——Chart engine upgrade + true vector export**
- **Purpose**: The "SVG/PDF bitmap encapsulation" of v1.1.2 cannot meet the needs of academic illustrations (the text cannot be edited). Use the D3.js v7 native SVG solution instead.
- **Changes**: Delete Chart.js (chart.umd.js 205KB); add `d3.min.js` (279KB), `d3charts.js` (spec middle layer + native SVG rendering), `vexport.js` (SVG serialization + PDF native operator + PNG 2x); app.js -10.6KB (+159/-468 lines); selftest static manifest synchronized with frontend markup.
- **Impact**: The chart changes from bitmap (canvas) to real vector (SVG primitive), and the export can be edited directly in Illustrator; the spec middle layer ensures that "screen display = SVG export = PDF export" are consistent.

**v121 (v1.2.1) - Rendering layout and PDF accuracy fixes**
- Layered cropping and reconstruction (coordinate axes/scales/legends are not cropped), legends automatically wrap, X-axis scales are arranged diagonally, reference lines run through the drawing area + right end annotation;
- vexport adds `textWidth()` (CJK full-width 1.0em) to fix "Chinese chart name misalignment after export", `parseDy()` corrects PDF text y positioning.

**v122 (v1.2.2) - One-click interaction + export purification**
- The Y-axis scale is every 0.1 (eliminating the floating point mantissa); the reference line text is moved into the floating layer (keeping the vector primitives clean);
- **Click interaction system**: click column/sector → permanent floating layer to display student details (descending order) + highlight to enlarge; click blank/collapse other parts of the page; specially designed for teacher touch screen scenarios;
- `prepareForExport()` Export purification: remove transparent hit areas and restore highlighted geometry.

**v123 (v1.2.3)——PDF Beta Statement + Project Finalization**
- **Minimal changes**: Only 4 files are different from v122 - `app.py`/`config_io.py` version number 1.2.2→1.2.3; the export format prompt copy of `static/i18n.js` and `static/index.html` has been added **"PDF export is a beta version, display problems may occur, and PDF Chinese character export is not supported for the time being"** (Bilingual in Chinese and English).
- **Impact**: Change the "PDF Chinese is not supported" that has existed since v1.2.0 from an implicit restriction to an **explicit statement**; `bkt_core.py` hash is still SAME (the algorithm is frozen and continued); there are no new routes or new interfaces.

### 7.3b v2.0.0 (v2.0.0) front-end core architecture innovation: purpose and impact of changes (key points)

**Purpose of change**: To eradicate six major historical problems - serious front-end code coupling, no verification of algorithm calls, poor running fault tolerance, no support for multi-algorithm expansion, poor adaptation to low-profile equipment, and bloated main packages. **No UI reconstruction, no new business functions**.

| Ability | Placement | Impact |
|---|---|---|
| Algorithm metadata registry KTR | `kt-registry.js` | Completely abandon global naked calls; unregistered algorithms prohibit scheduling; support BKT/DKT multi-algorithm hot swapping |
| Algorithm call pre-verification KTV | `kt-validator.js` | Standardized interception of input parameters/result legality (error code `KT_VALIDATION_*`), no silent error reporting, no page crash |
| Modular independent sandbox KTS | `kt-scheduler.js` + `kt-worker.js` | WebWorker independent Chunk lazy loading → **Main package slimming**; dual-mode high and low configuration adaptive; timeout 30s downgrade, idle 60s destruction |
| module-addons ecology | `envprobe.py` + plug-in module | Python 3.12 strict baseline + official portable module, ending chaotic environment/varied versions/unreproducible results |
| Dual-engine consistency | bkt-core.js vs bkt_core.py | **diff=0** (tolerance 1e-6), front-end calculation results are exactly the same as the Python benchmark |

**Impact**: ① The main application no longer contains any heavy logic other than algorithm source code/verification/scheduling logic, and UI rendering, interaction, file IO, configuration storage, and log management responsibilities are clear; ② Subsequent addition/modification/deletion of algorithms only changes the sandbox module (`static/kt/`), with zero changes to the main application; ③ Non-standard Python versions are refused to participate in calculations (original loose compatibility → strict baseline).

### 7.4 Other evolutionary facts worth remembering

- **bkt_core has 17+ consecutive versions with zero changes** (v1→v1.2.3 hash-certified).
- **The long-term stability of the backend API**: There are no new routes after v1.0.0; v1.1.2→v1.2.3 is still 12 routes / 14 interfaces.
- **Front-end iteration focus shift**: v1-v1.1.2 front-end expanded in app.js single file (11.7KB → 89.2KB); v1.2.0 started to tear out d3charts.js/vexport.js, app.js fell back to 79KB; v1.3.0/v1.3.1 due to snapshot/export management logic increased to 94KB, v1.3.2 Back to 91KB after removing export file list/renaming - modularity eases chart/export bloat, but main interaction logic remains in single file.
- **README seriously lagging**: v1.1.2 to v1.2.3 are not updated at all (the hashes are the same), and all new features of v1.2.x are not documented.

---

## 8. Constraint rules (architectural red lines) - ⚠️ The most important chapter

The following rules are **hard agreements**. Violation of them will cause the program to fail self-inspection or damage the foundation of the project. All have source code/report evidence.

### 8.1 Three iron rules (`registry.py` file header)

1. The external interface must be registered in the registry, and naked calls from the upper layer to the underlying global functions are prohibited;
2. The calculation function registered into the table must be a **pure function** - input all parameters, output all depends on `return`, and never read or write global status;
3. Global variable state** only exists in `state.py`**, and **deep copy** will always be returned to the outside world.

### 8.2 Algorithm Red Line (Highest Priority)

1. **It is prohibited to modify the algorithm logic of `bkt_core.py`** (`fit_skill`/`predict_skill`/`prob_to_grade`/`run_bkt` and four-parameter semantics). The algorithm has been frozen since v1 (version 16+ hash can be verified), and any "improved algorithm" should create a new module.
2. **It is prohibited to add module-level variable globals** in `bkt_core.py` (such as module-level `list/dict/set` and uppercase constants whose names contain `SEQ/DATA/STATE/PARAM/GLOBAL`). `selftest._check_purity()` will scan and intercept using AST.
3. **It is forbidden to directly import or read and write the global of `state.py` within `bkt_core.py`: the default data required for calculation must be taken out by the **caller and passed in as a parameter** (`state.py` document string original text).

### 8.3 Call red line

4. **It is prohibited to adjust the underlying function naked in `app.py` (and any upper layer)** (such as `bkt_core.compute_stats(...)`, `config_io.build_config_text(...)`). The only legal way: `REG.call("接口名", ...)`. `app.py` in `import bkt_core as bc` are only used to trigger registration.
5. **Repeated registration of interfaces with the same name in the registry is prohibited**: `registry.register` will directly throw `ValueError` when encountering duplicate names.
6. **The front-end is prohibited from directly modifying the internal state of BKT**: The front-end can only submit the payload through the HTTP API to get the results; the resource monitoring data only enters the DOM, does not write the front-end state, and does not enter the configuration table.

### 8.4 Status red line

7. **Global state can only be held by `state.py`** (the only place where the state belongs). Always use `state.defaults` to get default data (return to deep copy).
8. **Reverse state modification through snapshot is prohibited**: `state.py`'s `_ReadOnlyView` will throw the write operation into `TypeError`.

### 8.5 Privacy Red Line

9. **It is prohibited to write hardware/resource monitoring data to the configuration table or export file**: `config_io` forces `sanitize_snapshot()` to remove keys such as `cpu/gpu/vram/memory/platform/serial` before placing the disk; `assert_no_hardware()` is forcible.

### 8.6 Start red line

10. **It is forbidden to start the main program when pretest is not released (exit code ≠ 0)**: `run.bat` and `launcher.pyw` both use the pretest exit code as the gate.
11. **It is forbidden to bypass the selftest structure self-test**: `pretest.run_checks()` executes `structure_check()` first. Missing files/syntax errors/unregistered interfaces/missing front-end key nodes will all be intercepted.

### 8.6b V2.1.0 algorithm engine red line (new)

1. **Scheduling of unregistered algorithms is prohibited**: All knowledge tracking algorithms (BKT and subsequent DKT, etc.) must be registered into KTR through `kt-algorithms.js` (or future expansion files) before being scheduled by `KTS.dispatch`; the upper-layer UI/business logic **is prohibited from directly calling** the bkt-core.js underlying original function (to prevent bypassing verification).
2. **The front-end is prohibited from directly modifying the internal state of BKT**: The internal state of the algorithm and iteration variables are completely privatized, and no globals are mounted or exposed; bkt-core.js is a pure function module (no module-level variable globals, no DOM touch).
3. **Validation failure must not be silent**: KTV will throw a standardized error code (`KT_VALIDATION_*`) when verification fails, and the front-end friendly pop-up window prompts; silent error reporting, pollution of calculation results, and page crashes are prohibited; exception logs are completely retained.
4. **Strict baseline for the Python environment**: All algorithm calculations only allow "official baseline native Python 3.12.x + amd64" or "module-addons trusted modules"; **No non-standard versions are allowed to participate in calculations** (rejecting loose compatibility). `/api/env_probe` Judgment, modularization.
5. **The sandbox does not touch the UI/files**: The WebWorker sandbox is only responsible for calculation, verification, and status iteration. It does not operate the DOM, process the UI, or read or write files; it only delivers standardized pure structured data (functions/DOM/cyclic references are prohibited).
6. **Module version contract**: Module-addons must upgrade manifest `module_version` for each update, and the main application is strictly verified to prevent the mixing of old and new modules; portable Python is only used for baseline regression, and does not modify the system PATH or write the registry.
7. **Dual-engine consistency red line**: bkt_core.py / bkt-core.js are both frozen algorithm areas (see 8.2); if any side is modified, the dual-engine consistency test No. 19 of the regression tool package must be rerun (diff=0).

### 8.6c V2.3.0 dual-layer plug-in system red line (new)

1. **Plug-in dependency direction red line (highest priority)**: The dependency direction can only be **module-addon → plug-in** (the upper layer refers to the lower layer). **plug-in absolutely prohibits importing/referencing/calling any module-addon** (the loader does manifest-level checking; AST-level back reference scanning is a v2.3.1 enhancement, and currently relies on developer self-discipline + code review). The `dependencies` field is prohibited from appearing in the manifest of the plug-in (if it appears, it will refuse to load). Mutual reference between plug-ins is prohibited. The plug-in is a leaf node of the dependency graph.
2. **Red line for forced enablement of the base module**: The base module of `module_category="foundation"` is **forcibly enabled forever** - the check box is gray and the prompt "System basic computing base cannot be disabled"; **is not controlled by `module_states.json`** (even if it is marked in the configuration false, it will still be forcibly enabled after startup and log "base module configuration ignored"); **One-time binding at startup, disabling/replacing/uninstalling is prohibited during operation** (otherwise the executing child process will crash and the computing environment will be inconsistent). `can_disable` Force to false for base (loader overrides manifest).
3. **State persistence red line**: **Only the start and stop states of `extension` class modules need to be persisted** (write `module_states.json`); base modules and plug-in do not enter persistence files. `module_states.json` **Only plugin_id↔Boolean** is prohibited from writing any sensitive information such as student data/answer records/hardware models; writing must be atomic (temporary file + rename); when the file is damaged, it must be fault-tolerant and fall back to the default (all extensions enabled) and back up `.bak`, and it will never crash or refuse to start.
4. **Red line invisible to plug-in users**: The module management panel** only displays module-addon** (🟩/🟢), never plug-in; plug-in **does not have an enable/disable switch**, and its life cycle is completely determined by the reference count of the upper module.
5. **Registry isolation red line**: Each module-addon must declare an independent `registry_namespace` (loading is refused if not declared), and cross-module calls must explicitly reference the target namespace; plug-in does not enter any registry.
6. **Does not destroy the red line of dual-process isolation**: Double-layer plug-in loading** only occurs on the main client side**; plug-in loaders, modules, plug-in **are not allowed** to import/call/copy BKT kernel (`bkt_core_server.py`/`bkt_core.py`) code, calculations can still only be done through the client HTTP API 5001 kernel - v2.2.0 Dual-process architecture isolation and client closed-source qualifications are not affected by this system (see "Architecture Isolation Compliance Confirmation Report" v2.3.0).

### 8.7 Maintenance discipline (new/enhanced since v1.2.0)

12. **Be extremely cautious when modifying the front end (especially `app.js` / `d3charts.js` / `vexport.js`): all three are JS single files, and the maintainers are not familiar with JS. After modification, you must manually verify: four pop-up windows, dual tab pages, chart rendering, single-click interactive overlay, and export in three formats; and confirm that the `D3Charts.buildSpec`, `VExport` and other marks in `selftest.FRONTEND_MARKERS` have not been changed.
13. **New chart types must go through the spec middle layer in d3charts.js**: first extend `buildSpec` to output spec (coordinates/series/scale), and then add the corresponding rendering branch in `render` - do not let app.js directly spell SVG.
14. **The export function must be purified by `VExport` and `prepareForExport`**: Do not bypass purification and serialize directly (transparent hit areas and highlighted geometry will be brought into the delivery file).
15. **New interfaces must be updated simultaneously `selftest.REQUIRED_INTERFACES`** (currently 10 items); new front-end files must be updated simultaneously `STATIC_FILES` and `FRONTEND_MARKERS`.
16. **When there is any inconsistency between the document and the code, the code shall prevail** (README has systematic lag and version number misalignment, see 9.1).

---

## 9. Known historical defects and technical debt

(Record truthfully, not beautify; each item has a source of evidence. The N prefix is new in v1.2.x.)

| # | Defect/Debt | Description | Evidence |
|---|---|---|---|
| 9.1 | **README seriously lagging**: v1.1.2 to v1.2.3 has not been updated at all | v1.2.x's engine replacement/true vector export/click interaction/PDF beta statement **all have not been written into the README** (the README hash is exactly the same as v1.1.2), and the historical version number misalignment still exists (v6 is marked v3/v4/v5; v13 is marked v12). **The documentation can only be used as an aid, and the code shall prevail**. | v120-v123 incremental analysis + early/post reporting |
| 9.2 | **v2 README has not been updated at all** | The README of v2 is the same size as v1 (2942B), and the code has changed but the documentation has not been changed. | Early Analysis Report §0 |
| 9.3 | **app.js The single file is still too large (91KB)** | v1.2.0 has dropped from 89KB after detaching the chart (d3charts.js) and exporting (vexport.js), v1.3.0/v1.3.1 due to the increase in snapshot/export management logic, v1.3.2 has dropped to 91KB after removing the export file list/renaming; relative to v1 11.7KB ~8x. | Volume table |
| 9.4 | **pretest decorative dependencies may accidentally block startup** | pretest checks scipy/pandas/sklearn/pyBKT, but the main program actually only imports flask+numpy. Users who do not have these libraries installed will be intercepted, although they are not required to run. | pretest.py CHECKS; app.py import list |
| 9.5 | **config_io.py The size is too large (57.6KB)** | The level threshold "global→chart by chart→follow_warn" three-level detailed serialization and verification logic are in one file. | Post-analysis report §b-3 |
| 9.6 | **PDF exported Chinese is replaced with "·"/not supported** (introduced in v1.2.0, explicitly declared in v1.2.3) | vexport.js `winansi()` Only WinAnsi (≤0xFF) is allowed, and all Chinese are replaced with midpoints. Starting from v1.2.3, the export pop-up window text clearly states that "PDF export is a beta version, and PDF Chinese character export is not currently supported." Please use SVG or PNG when you need Chinese PDF. | `vexport.js` L181-192; v123 copywriting |
| 9.7 | **Version number split** (intensified after v1.2.0) | `registry.py`/`state.py`/`resmon.py`/`selftest.py`'s `__version__` stops at **1.1.0**, while `app.py`/`config_io.py` is already **1.2.3**; v1.0.0 The "four-module synchronization" convention only synchronizes once. | Each file `__version__` Actual measurement |
| 9.8 | **Version numbers are not consecutive** | Directory version number v1→…→v13→v100→v110→v111→v112→v120→v121→v122→v123, missing v4/v12/v113-v119; starting from v1.0.0, the semantic version coexists with the directory number. | Directory Listing |
| 9.9 | **bkt_core.py header comment refers to non-existent history file** | The file header comment mentions "relative to bkt_first_run.py", but the file does not exist in the project directory. | bkt_core.py Header comments |
| 9.10 | **selftest only checks the structure and does not make functional assertions** | It can intercept "missing files/grammars/layers/marks", but it cannot detect logistic regressions such as "wrong calculation of algorithm results" or "wrong chart drawing". **MITIGATION**: The regression toolkit has been completed with behavioral level assertions (see Chapter 13). | selftest.py; Regression toolkit actual measurement |
| 9.11 | **Snapshot backup limit is 15 copies, cache/non-manual editing objects** | v1.3.0 design: rolling backup will automatically delete the oldest if it exceeds 15 copies (to prevent disk expansion); the files in `cache/` are automatically maintained by the program, and manual changes may cause recovery failure - the official archive is exported with `exports/`. | cache.py constant |
| 9.12 | **exports/ no longer has a UI entrance** (v1.3.2) | After removing the "Export File" list/rename control, users cannot browse archived files in the interface; archives are still automatically written to `exports/` (`bkt_config_时间戳.json/.csv`), and you need to go to the program directory to view it. It is intentionally streamlined in v1.3.2 (exporting the saved system dialog box), not a defect. | v1.3.2 Change Details |

**Quick Check on Key Constraints and Known Limitations** (v1.2.3):

| Item | Description |
|:---|:---|
| **PDF Chinese characters** | PDF has built-in Times standard fonts without Chinese fonts, and English labels will be automatically cut when exporting (beta version); if you need Chinese, please use **SVG** |
| **GPU Usage** | Core display (such as HD Graphics) does not have a general usage interface, and displays "Acquisition is not supported" instead of an error; independent graphics is normal |
| **psutil** | Optional dependency, if missing, it will fall back to the system's native interface, with consistent functions and slightly lower accuracy |
| **Privacy** | Hardware model/resource data **only enters the DOM**, is removed by `sanitize_snapshot()` before being placed, and is never written to the configuration |
| **.bat encoding** | All pure ASCII - Chinese will be torn under the GBK code page, causing command parsing to fail |
| **Offline** | D3, fonts, and icons are all built-in locally, and can still run even if the school is disconnected from the Internet/blocks the external network |

---

## 10. Environment deployment and startup process

### 10.1 Environmental requirements

| Item | Requirements |
|---|---|
| Operating system | Windows (resource monitoring relies heavily on registry/wmic; non-Windows will automatically downgrade, but is not fully tested) [To be checked: the project does not declare cross-platform support, the code contains posix fallback path, but is mainly developed on Windows] |
| Python | **3.12.x** (Other versions of pretest give warnings but do not hard intercept; `run.bat` takes precedence over `py -3.12`) |
| Dependencies (required) | `flask`, `numpy>=1.26` |
| Dependencies (decorative) | `scipy>=1.11`, `pandas>=2.0`, `scikit-learn>=1.3`, `pyBKT` (not used by the main program, but pretest checks, missing will intercept startup - see 9.4 for known defects) |
| Browser | Modern browser that supports HTML5 (SVG/canvas/localStorage/fetch) (Edge/Chrome takes precedence, pretest is opened in `--app` mode) |

### 10.2 Steps to build from scratch (cmd)

```cmd
:: 1. 安装 Python 3.12（安装时勾选 "Add Python to PATH"）

:: 2. 安装依赖（学校网络装不上时加清华源）
py -3.12 -m pip install flask numpy
::   备用：py -3.12 -m pip install flask numpy -i https://pypi.tuna.tsinghua.edu.cn/simple

:: 3. 若需通过 pretest 完整自检（含装饰性检查项），再装：
py -3.12 -m pip install scipy pandas scikit-learn pyBKT
```

### 10.3 Startup method

| Mode | Command | Description |
|---|---|---|
| Method 1 (recommended) | Double-click `run.bat` | Automatically run pretest self-test → Start after passing app.py → Open the browser `http://127.0.0.1:5000` |
| Method 2 | `py -3.12 app.py` | Skip pretest and start directly (automatically open the browser after 1 second) |
| Method 3 | Double-click `launcher.pyw` or packaged exe | Background startup without black window + small control window (open interface/stop service) |

- **Start the title (v2.4.1)**: All three entrances will play the borderless brand animation for about 6.5 seconds before the Pre-test self-test window (`splash/`, two scenes of BKT V2.0 + Eternal Sofia V1.0, 15fps + asynchronous startup sound), ESC/click to skip immediately, and automatically close after playing; in `start_all.py`, the title is parallel to the kernel sub-process initialization. Set `PBP_SPLASH_SHOWN=1` after the launcher finishes playing, and the pretest child process will not play again. If the title fails, it will be skipped silently and will not affect the startup.
- Stop the service: Close the black command line window (the run window of app.py) or click "Stop Service" in the launcher control window.
- **Port**: The main service is fixed `127.0.0.1:5000`; the pretest temporary service starts from `5055` to find an empty port.

### 10.4 Package exe (optional)

```cmd
:: 在 bkt_app 目录下
build.bat
:: 产物：dist\PolarBluePanther_BKT.exe
:: 使用：把 exe 复制到 app.py 同目录再双击
```

- Note: **Only package the launcher** (a few MB), Flask/NumPy still uses the native Python 3.12 environment, and the target machine also needs to have Python and dependencies installed (original README).
- **V2.4.1 and onwards, the title is embedded in the exe**: `build.bat` has been added `--hidden-import winsound --add-data splash;splash`, and the exe size increases by about 14MB (98 frames PNG). The title player is a dynamically loaded data file, and PyInstaller static analysis cannot scan its internal imports, so the player is only allowed to depend on `os/sys/tkinter/winsound` (it reported `ModuleNotFoundError` due to `import glob` in the frozen environment, and has been switched to `os.listdir`); any new dependencies must be synchronized with `--hidden-import` in `build.bat`.
- The disk `splash/` directory takes precedence over embedded materials. Both are in the `plugin_scanner.APP_CORE_DIRS` whitelist and will not be listed as unknown files by Pre-test.

---

## 11. Simple guide to fault location (simplified first aid)

> Principle: **Locate the module according to the phenomenon and do not mess with the files**. The "don't touch" files below are all high-risk areas with clear evidence.

### 11.1 Cheat Sheet by Phenomenon

| Phenomenon | High probability problem module | Suggested actions | Which files should not be touched |
|---|---|---|---|
| **Python backend error** (startup failure/interface 500) | `pretest.py` interception (missing library/Python version) → or `app.py` routing exception | Look at the error in the black window or self-test page; if there is a missing dependency, just `pip install flask numpy`; if the interface error is reported, look at the returned `trace` field | Do not move `bkt_core.py` (algorithm area) |
| **BKT calculation results are abnormal** (probability is outrageous/level disorder) | Input data or configuration import problem (`config_io.py` verification/`state.py` default value); **The algorithm itself is almost impossible to be wrong** (version 16+ frozen) | Check whether the front-end 0/1 data has been mistakenly modified and whether the imported configuration table conforms to the schema; use "Reset" to restore the default | Do not change `bkt_core.py` EM/Recursion |
| **Web page cannot be opened** | Port 5000 is occupied / Python is not installed / static files are missing | `tasklist` Check the occupied process; confirm that Python 3.12 is installed; `selftest` will prompt the missing `static/` file | Do not touch `static/d3.min.js` (third-party library) |
| **Chart drawing failed** (white screen/no picture/error report) | `static/d3charts.js` or `d3.min.js` is missing/corrupted; the chart configuration refers to a deleted module/group | Click "⟳ Force refresh" (`forceRefreshCharts`) first; check whether `D3Charts.buildSpec` and other marks in `selftest.FRONTEND_MARKERS` are still there | **`d3charts.js`/`app.js` Yes JS, the maintainer is not familiar with it, try to change it as little as possible** |
| **No detail floating layer/highlight exception when clicking on the chart** | `d3charts.js`'s click interaction (`addHitColumns`/`bindBackdropClear`/`_pin`) is changed; or the browser version is too old | Confirm that you are on the chart tab and the chart has been rendered; change to Edge/Chrome new version | Do not touch the `d3charts.js` interaction section |
| **Export PNG/SVG/PDF exception** | `static/vexport.js` (`serialize`/`svgToPdfBlob`/`svgToPngBlob`); Disable downloading in the browser | Try changing browsers; Make sure you are in the chart tab and the chart has been rendered; **The PDF Chinese characters displayed as "·" is a known limitation (WinAnsi/beta version), not a bug**, if you want Chinese, please use SVG/PNG | Don't move `vexport.js` |
| **Permission pop-up window pops up repeatedly** | The browser localStorage has been cleaned + the server `.license_accepted` file is missing | Click "Enter System" to agree again; or delete/rebuild `.license_accepted` (located in the same directory as app.py) [to be checked: the file is for hidden purposes, just click agree again after deletion] | Do not touch `license.js` Logic |
| **pretest countdown ends but does not start** | `pretest.py` heartbeat/abort mechanism (v1.1.1 reinforcement) | Confirm that the self-test page does not report a fatal error; if the page has been closed in advance, rerun `run.bat` | Do not change the release logic of `pretest.py` |

| Environment self-check prompts "Python version has not been officially baseline tested" | envprobe.py System detection | Install Python 3.12.x (amd64) or download the official module-addons module and put it next to the program directory; **Do not** change the envprobe relaxed version just to pass the check |
| The front-end calculation results are inconsistent with the back-end (theoretically this will not happen) | bkt-core.js / bkt_core.py are modified | Rerun the regression toolkit No. 19 dual-engine consistency test; both files belong to the frozen area, and changes on one side must be synchronized with the other side |
| The "Algorithm Engine" area shows that the sandbox is unavailable/downgraded | kt-worker.js loading or Worker timeout | It is a normal downgrade path: automatically returns to the main thread for calculation, and the results are consistent; check whether static/kt/ 6 files are complete |

### 11.2 Suggestions for troubleshooting order (from outside to inside)

1. **Look at the pretest self-test page first**: Missing files, syntax errors, missing interfaces, and missing front-end tags will all be listed - this is the first diagnosis.
2. **Look at the black window/browser console again**: Python side exceptions are returned as `{ok:false, trace:...}`; for front-end exceptions, check the browser F12 console (D3 errors usually come from `d3charts.js`).
3. **Minimal Reproduction**: Click "Reset" to restore the default data and run again; if the default data is normal, the problem lies in the configuration input/imported by the user.
4. **Consider moving files last**: Prioritize moving peripherals (configuration/front-end style/README), and read the red line in Chapter 8 before moving the core.

---

## 12. Extended development specifications

> Goal: **not destroy the red line**, **can be covered by self-test**, and **not change the algorithm** when adding new functions.

### 12.1 Principles for placement of new functions

1. **Prioritize peripheral modules**: New functions (such as new statistical dimensions, new export formats) are prioritized in `app.py` (backend routing/text), `config_io.py` (configuration fields), front-end or new independent peripheral modules; **Do not touch the existing algorithm functions of `bkt_core.py`**.
2. **If the computing power must be expanded**: **Add** a new `@register` pure function (such as `bkt.new_feature`) to `bkt_core.py`, which inputs all parameters, outputs by return, and does not maintain global status.
3. **Minimize front-end changes**: Prioritize the back-end to return structured JSON, and the front-end is only responsible for display; make sure that the function name in `selftest.FRONTEND_MARKERS` will not be affected before changing `app.js`.

### 12.2 Registration and self-test process for new codes

1. The new interface is registered with `@register("前缀.名字", layer="...", desc="...")` (layer reference: `core`/`state`/`io`/`monitor`).
2. **Synchronized update `selftest.py`**: `REQUIRED_INTERFACES` (required interface), `PY_CORE` (new py file), `STATIC_FILES` (new static file), `FRONTEND_MARKERS` (new front-end key functions/nodes).
3. Run the self-test verification: `py -3.12 selftest.py` (exit code 0 = passed), or double-click `run.bat` to see the pretest page; then run the regression toolkit (see Chapter 13).

### 12.2b V2.1.0 Algorithm Extension Specification

1. **New algorithm (such as DKT)**: Create a new algorithm pure function file in `static/kt/` (such as `dkt-core.js`, pure function, no DOM touch, no global variable state), register metadata (unique ID/version/input and output parameters infrastructure) in `kt-algorithms.js`, and add the new file to the index.html script area + selftest STATIC_FILES.
2. **Algorithm Logic Iteration**: Only the `static/kt/` sandbox module is changed, and the main application (index.html/app.js) has zero changes.
3. **Dual-end consistency**: The new algorithm on the Python side is also included in the registry management (reusing the unified access and output parameter contract), and a new regression test comparison is added (refer to the dual-engine consistency test mode No. 19).
4. **Self-test must be added**: New files/new functions must be synchronized with `STATIC_FILES` / `FRONTEND_MARKERS` / `REQUIRED_INTERFACES` of `selftest.py`, and the regression toolkit test cases must be supplemented.
5. **Environment-related functions**: If Python sub-processes are involved, envprobe three-level detection + module-addons must be used to avoid bypassing baseline verification.

### 12.3 Front-end chart extension specification (from v1.2.0)

- **New chart type**: First write the spec builder in `d3charts.js` (count "what to draw" as a pure data spec), and then add the rendering branch in `render`; **It is prohibited** to spell SVG directly in `app.js`.
- **New interaction**: reuse `addHitColumns` (column hit area) / `bindBackdropClear` (blank closed) / `_pin` (fixed state) and `data-g*` original geometric convention; the interactive state must be purified by `prepareForExport`.
- **New export format**: Add a conversion function in `vexport.js` and expose it to `app.js`; if text is involved, pay attention to WinAnsi restrictions (Chinese requires SVG/PNG).
- **New copy**: The front-end `i18n.js` and the back-end `i18n.py` are maintained separately, and the Chinese and English keys must be in pairs.

### 12.4 Configuration field extension specifications (if config_io is changed)

- Export (`build_config_json`) and parsing (`parse_config_json`) must be modified in pairs, following the existing verification philosophy: type verification (`E_DATATYPE`), interval verification (`E_RANGE`), missing fallback default value + warning, and backward compatibility with old configurations.
- New fields **must be given a default value**, and errors cannot be reported when importing old configurations (refer to `follow_warn` default false).
- **Added field names must not hit the privacy gate** (key names containing `cpu/gpu/memory/platform/serial`, etc. will be eliminated by `sanitize_snapshot`).

### 12.5 Version number and document discipline

- Changed version number position (v1.2.3 current situation): `APP_VERSION` of `app.py`, `__version__` of `config_io.py`; `__version__` of `registry.py`/`state.py`/`resmon.py`/`selftest.py` **Currently stopped at 1.1.0, should be synchronized with the version** (Known defects 9.7).
- Semantic version mapping: v100=v1.0.0, v110=v1.1.0, v111=v1.1.1, v112=v1.1.2, v120=v1.2.0, v121=v1.2.1, v122=v1.2.2, v123=v1.2.3; when adding chapters, do not attribute functions to non-existent version numbers.
- **When there is a conflict between the document and the code, the code shall prevail**.

### 12.6 Suggested next steps (from analysis report, not within the scope of this task)

- Algorithm layer: Incorporate EM hyperparameters (number of iterations/convergence threshold/clip interval) into the configuration schema; if you need BKT variants, use the registry to add interfaces such as `bkt_d.run`.
- Configuration layer: Introduce a unified "threshold policy object" to prevent grades from continuing to be tiled; split the verification and serialization of config_io.
- Front-end layer: app.js continues to split modules according to functions; PDF Chinese support (introducing a subset of Chinese fonts or prompting to use SVG/PNG instead).
- Test layer: selftest adds BKT numerical regression assertion + configure round-trip test + d3charts spec snapshot test; the regression toolkit has covered most of them (see Chapter 13).

---

## 13. Regression testing (supporting toolkit)

**Supporting toolkit**: `PolarBluePanther_BKT_RegressionKit` (delivered with the project, supporting version v1.2.3).

- **Tiering**: Tier A (zero dependencies) 205 items + Tier B (requires jsdom) 374 items = **579 assertions**; the baseline on v1.3.3 source code is **0 failed** (v1.2.3 baseline 448 items; v1.3.0 baseline 536 items; v1.3.1 baseline 567 items; v1.3.2 baseline 578 item).
- **Running mode**: `run_tests.bat` or `python run_tests.py --src <项目目录>`; **It is recommended to use `py -3.12` to run** (01 structure self-test will import the bkt_core of the project under test, relying on numpy).
- **Coverage**: Python side (structural self-check/grades roundtrip/privacy gate/follow_warn/pretest exit code) + JS side (chart interaction/grid hover/UI language/animation/sorting/export popup/true vector assertion/PDF font channel).
- **Design points**: Assert direct connection to the real module of the project (not mock); pretest behavioral end-to-end (real port test exit code); PDF test asserts "no /Image
- **Known toolkit defects (fixed, 2026-09-16)**: ① `vendor/minidom.js` is incompatible with Node ≥21 (`global.navigator` read-only assignment crash) has been changed to try/catch + `Object.defineProperty`; ② `run_tests.py` crash false positive (fail=0 when JS throws an exception) has been added to the `norm_fail()` count; ③ The README environment prerequisite has been clarified as py -3.12 + numpy.

---

*This architecture document is based on the v1.2.3 source code (`bkt_app_v123\bkt_app\`) and the "BKT Version Evolution Pattern Analysis Report"/early/late/v120-v122 incremental analysis/regression toolkit actual testing; all conclusions can be verified one by one against the independent verification checklist. *

---

## v2.4.2 architecture update

### Directory structure changes
```
bkt_app/
├── app.py                  # 客户端主程序（5000 端口）
├── pbp_bridge.py           # PBP-Bridge 1.0.0 命令桥接器
├── panther-bkt-core/       # 🆕 独立 BKT 内核目录（v2.4.2 W1）
│   ├── manifest.json
│   ├── bkt_core.py
│   ├── bkt_core_server.py   # 内核服务（5001 端口）
│   ├── registry.py
│   ├── core_cli.py          # 独立 CLI
│   └── LICENSE-CORE.md
├── addons/                 # 外挂模组目录
└── static/                 # 前端静态资源
```

### Communication architecture
- Client ← HTTP → Standalone Kernel (127.0.0.1:5001)
- The client no longer imports kernel code and is completely decoupled.
- Kernel supports standalone CLI calls (core_cli.py)

### Add official Addon
- `pbp.panther_paw`: Answer sheet and marking collection module
- `pbp.eternal_sofia`: Offline AI inference engine (multi-modal)

### Official Addon adapter slot (W2, can be installed or not, the adapter bit is permanent)
- The main program retains the ModuleAddons tab + `/api/addons/ui`, `/api/addon/invoke`, `/api/addon/stream`; Eternal-Sofia v0.2.0 (Eye-Of-Sleuth visual plug-in, thinking/streaming/GPU/multi-model switching), Panther-Paw v0.1.0 (OMR/grading platform Excel/anonymous electronic grading + configurable collection platform) are all pluggable official Addons.
- The base `pbp.python_runtime` (portable Python) has no UI and is not hot-swappable; Pre-test recognizes it and prompts bilingual "🛡️This official module provides reliable environmental protection for the main program and is not hot-swappable."

### Editable student number (W3)
- The student number in the first column of the main data grid can be directly edited, regular `^[A-Za-z]*[0-9]+$` (only numbers/letter prefixes + numbers are allowed, the last digit must be digits, ≤16 characters); illegal or repeated numbers will fall back to the original number, and new students will be postponed to `nextStuId()`.
- CSV/JSON Roster segment end-to-end round trip (`studentIds` / `student_ids`), import per-roster mapping DATA/MEMBER, fallback to S## only if there is no roster.

### Capacity and anti-stuck (W4/W5)
- Hard cap: students **1024**; chunk/item/group **2048** (frontend `static/app.js` and `config_io.py`, CSV/JSON are all clamped; `addModule/addGroup` has a hard cap).
- Large grid windowed rendering: `GRID_PAGE_ROWS=200 × GRID_PAGE_COLS=60`, `state.gridPage[m.id]` Independent paging by module id to prevent the pager from covering the header/data row.
- Stutter gate: `LAG_WARN_DELTA=200`, single scale change or manual import Δ>200, double confirmation; crash recovery path is not blocked (recovery must be smooth).
- Deterministic seeds (expansion without regression): `rowSeed=100000+mi*10000+si`; `cellSeed`: `ii<1000 → 200000+mi*100000+si*1000+ii`, `ii>=1000 → 900000000+((mi*1024+si)*2048+ii)`.

### Self-test (selftest.py)
- Added `_check_v242(base)`: static assertion upper and lower limit constants, gate Δ, seed formula, front-end and back-end student number regularity, kernel manifest exists and `core_version == APP_VERSION`; has been verified by positive examples (0 problems) and counterexamples (tampering upper limit/version must be reported).
- Missing kernel (`bktcommand.available=true` but no service) is fatally intercepted by Pre-test with "⛔No kernel loaded", and the root directory is no longer retained and the process is rolled back.
- The source code is unified to **UTF-8 without BOM** (Pre-test uses ast.parse to read utf-8, and the BOM will report U+FEFF).

---

<!-- ===== 中文原文 / Original Chinese Text ===== -->

# PolarBluePanther_BKT 项目顶层架构文档（project_arch.md）

> **适用版本**：v1.2.3（`bkt_app_v123\bkt_app\`，语义化版本 v1.2.3，项目定版）——**v1.3.3 同步注记**：本文档架构主体基于 v100/v1.2.3 定版（核心架构未变）。**v1.3.0 增补**：缓存层 `cache.py`（9 接口，见 4.3.7）与 `cache/`、`exports/` 运行期目录，必需接口 14 → 19，Flask 路由 12 → 20。**v1.3.1 增补（四 bug 修复，均在前端）**：① `saveSnapshotDebounced` 补 return；② 导出配置表优先**系统保存对话框**（json/csv 限制、取消不算失败、不支持时降级下载）；③ 确认弹窗 `onCancel` 回调（"确认后真正执行"）；④ 快照条目展开/收起按钮。**v1.3.2 增补（迭代 v1.3.1 两项，均在前端）**：① 删除「导出文件」按钮、导出文件列表与重命名控件（`toggleExports`/`refreshExportsList`/`renameExport` 已移除，后端 `cache.exports_list`/`cache.exports_rename` 接口保留）；② 快照列表改为**统一「全部展开 / 全部收起」按钮**（`expandAllSnapshots`/`collapseAllSnapshots`，删除逐条 `toggleCacheItem`/`.cache-toggle`，默认全部展开）。**v1.3.3 增补（语义修正，前端）**：「全部收起」改为**折叠隐藏整条快照**（含名称/标签/图标/操作按钮，`.cache-item-btns` → `.cache-item`，样式 `.cache-item.collapsed{display:none}`）；「全部展开」恢复全部条目。用户许可协议内容（license.js 倒计时 10 秒、许可弹窗双语同屏）见《用户使用与维护手册》第一章（v1.2.5 定稿）。**v2.0.0（v2.0.0 前端核心架构革新）增补**：① 新增 `envprobe.py`（环境基线三级自检：系统 Python 严格基线 3.12.x + amd64 → module-addons 官方模组 → 引导安装，拒绝非标版本）；② 新增前端算法底座 `static/kt\`（7 文件：KTR 注册表 / KTV 前置校验 / bkt-core.js JS 算法移植 / kt-algorithms.js 注册声明 / kt-log.js 报告生成 / KTS 双模式调度器 / kt-worker.js 沙箱入口）；③ 前端算法调用全部收敛到 `KTS.dispatch("bkt.*")`（注册表 → 校验 → 主线程或 WebWorker 沙箱），未注册算法禁止调度；④ 双引擎一致性：前端 JS 引擎与 Python 基准引擎计算结果 diff=0（容差 1e-6）；⑤ Flask 路由 20 → 22（新增 `/api/env_probe` 与 `/api/engine_verify`）；⑥ module-addons 外挂模组生态（便携 Python 3.12 + 预编译 wheel，独立分发不打入主包，manifest 版本契约）；⑦ selftest 扩展（PY_CORE 加 envprobe，STATIC_FILES 加 6 个 kt 文件，FRONTEND_MARKERS 加 KTS.dispatch/initEngine/checkEngineEnv）。**v2.1.0 增补（PBP 开源插件标准沟通协议）**：㉑ 新增 `plugin_scanner.py`（插件扫描/版本覆盖/依赖拓扑/循环依赖/冲突/完整性/签名校验全套自检，9 项检查）；㉒ pretest 集成插件自检卡片（官方⭐/社区🌐/未签名🔖/签名异常⚠️、完整性橙色告警卡、未知文件提示、循环依赖/冲突告警）；㉓ 官方插件白名单（`pbp.python_module_addon` 签名 `PBP-OFFICIAL-PYTHON-ADDON`）；㉔ 插件依赖系统（版本区间/多层嵌套/循环依赖整条链禁用）；㉕ 插件冲突检测（互相冲突全部禁用）；㉖ 未知文件检测（弹窗提示检查协议格式）；㉗ 官方模组升级 v0.0.2（规范化 manifest + 文件哈希清单，向下兼容 v0.0.1）；㉘ 清理 envprobe.py 残留死代码。
**v2.3.0 增补（双层插件体系 + 模组双角色分类）**：① 外挂组件正式分为 **module-addon（外挂模组，有注册表、用户可见）** 与 **plug-in（小型组件库，无注册表、用户不可见）** 两层，二者单向依赖（module-addon → plug-in，禁止反向引用）；② module-addon 再按角色二分为 **🟩基础底座模组（foundation，启动时绑定、永远强制启用、不可禁用/不可热插拔）** 与 **🟢可选扩展模组（extension，运行时可热插拔启停、状态持久化）**；③ 新增 `plugin_loader.py` 双层插件加载器（在 v2.1.0 `plugin_scanner.py` 之上升级，含 ModuleAddonLoader/PluginLibraryLoader/DependencyResolver/RegistryIsolator/StatePersistence）；④ 新增 `plugin-libraries/` 插件库目录与运行期状态文件 `module_states.json`（仅持久化扩展模组启停布尔态）；⑤ 第八章新增"插件依赖方向红线 / 底座模组强制启用红线 / 状态持久化红线"。双层插件体系加载发生在**主客户端侧**，v2.2.0 确立的内核/客户端双进程架构隔离不变（详见 4.7 与第八章 8.6c）。
**v2.0.1 增补（修订/修复）**：⑭ pretest 回归宽松模式（Python 版本不符合仅警告，用户确认后继续启动）；⑮ pretest 确认倒计时 60→**300 秒**、网页超时 25→**600 秒**；⑯ pretest 新增外挂模组识别卡片（⭐官方/🌐非官方 双语标记）；⑰ pretest H5 运行占用检测（检测到另一个控制台已开启 → 提示并结束）；⑱ launcher/exe 运行占用检测（检测到另一个 PolarBluePanther_BKT.exe → 提示并退出）；⑲ 崩溃后重启安全模式（自动尝试启用外挂便携 Python 套件；未发现则警告，用户确认后正常进入）；⑳ **envprobe 模组目录名兼容修复**（同时识别 PBP_Python_module_addon 与 module-addons；官方/非官方识别；模组契约升至 0.0.1）。
**v2.4.0–v2.4.2 增补（Addon/Plugin 双层架构 + 内核独立化）**：**v2.4.0（Addon/Plugin 架构革新）**：① 废除 v2.x 所有向前兼容逻辑，外挂正式分为 **Addon（系统级大模组，放 `addons/`）** 与 **Plugin（挂在某 Addon `plugins/` 下的学科/模型/通道小插件）**，新增 `addon_loader.py`（运行时双层加载，官方三条件：白名单+签名+official=true）与 `version_guard.py`（四级双向版本约束，支持 ==/区间/多区间）；② 主界面右侧新增 **ModuleAddons 标签页**：带面板的 Addon 经宿主桥 `window.PBPAddon` 在此渲染 UI，皮肤类除外，其余不得在主界面外占位；③ 底座 `pbp.python_runtime`（便携 Python 3.12）启动绑定、不可热插拔、不进 ModuleAddons 下拉；④ 状态文件 `addon_states.json`/`plugin_states.json`（启停布尔态），旧 `module_states.json` 仅作兼容残留。**v2.4.1（UI 桥接与首批官方模组）**：① 修复 BKT 全对/全错数据“参数不可辨识仍给及格”的退化（跳过 EM 并显著告警，见 §4.4b）；② 模组管理卡全部收起/打开、底座置顶、刷新不自动展开；③ 随包官方模组：`pbp.chart3d`（纯前端三维图）、`pbp.eternal_sofia`（离线 LLM/视觉，含 eye_of_sleuth、reader、office、wheel_switcher、模型声明）、`pbp.grey_box_addon`、`pbp.primary_school_bridge`（7 学科含 STEAM/STEM）。**v2.4.2（内核独立化 + 适配槽 + 扩容）**：① BKT 内核独立为与 exe 平级的 `panther-bkt-core/`（`bkt_core.py` 冻结算法零改动 + `bkt_core_server.py` 端口 5001 独立进程 + `core_cli.py` 命令行 + `manifest.json` kind=`pbp.kernel_core`），**它不是 addon、不进模组管理、不支持热插拔**；客户端只通过本地 HTTP 调用，不 import/不拷贝/不同进程（进程隔离；v2.4.3 起内核改为 PBP 私有闭源许可）；② 新增官方适配槽（Panther-Paw 三通道、Eye-Of-Sleuth、视觉模型等），空挂不报错、不进未知文件；③ 学号可编辑（`state.stuIds`，正则 `^[A-Za-z]*[0-9]+$`、≤16 字符、名册唯一、新增自动续号）；④ 扩容 MAX_STUDENTS=1024、MAX_MODULES/ITEMS/GROUPS=2048，seed 溢出走 EXT 命名空间零碰撞；⑤ 防手滑卡顿闸门（单次变更 Δ>200 双语二次确认）；⑥ 新增 `pbp.panther_paw`（OMR/校阅卷 Excel/匿名阅卷）与 `pbp.merit_funnel`（大题→维度→组块、一题最多 256 维、一键导入 BKT）。新增主程序文件均已登记进 `plugin_scanner.APP_CORE_FILES/APP_CORE_DIRS`，build/dist/*.spec/*.bak/*.log 自动豁免未知文件检测。各模组具体用法见《用户使用与维护手册》第七章·补C。
**v2.4.3 增补（内核协议私有化）**：BKT 推理内核由原「AGPLv3 + 商业授权双许可」改为作者自有 **PBP 私有闭源许可**（见 `LICENSE-CORE.md`），仅以编译后二进制分发、不公开内核源码，禁止逆向/商业使用/二次分发；客户端私有许可、模组 MIT、素材 CC-BY-NC-SA 三层许可不变。进程隔离架构在 v2.4.3 继续成立，是内核闭源后保护算法、防止逆向的基础。
> **文档性质**：顶层架构说明，非逐行代码注释。只描述模块职责、数据流、约束与演化。
> **面向读者**：项目维护者（Python 略懂，JS/H5 零基础）。
> **证据原则**：所有描述均基于 v1.2.3 源码、《BKT 版本演化规律分析报告》（早期/后期/v120-v122 增量）、回归工具包实测；无法从源码或报告确认处标注【待核对】，不做推测。
> **文档校验**：本文档每一节均可对照独立生成的《project_arch 校验清单》逐条核对（该清单含自动化回归与人工验收两部分）。

---

## 一、项目概述

### 1.1 项目用途

**Polar Blue Panther BKT**（下称 PBP_BKT）是一个**本地运行的教育研究工具**：把一组学生的 0/1 作答数据（如"会不会做某类题"），用**贝叶斯知识追踪（Bayesian Knowledge Tracing, BKT）**算法计算每个学生的知识掌握概率，然后以文本（FakeShell 模拟终端）与图表两种方式呈现结果，并支持把图表导出为 **PNG / SVG / PDF** 插图（可用于论文）。

一句话：**输入 0/1 作答表 → 输出每个学生的掌握概率、等级、预警名单与可编辑矢量图表**。

运行形态：教师在本机启动后，浏览器打开 `http://127.0.0.1:5000`，左侧以模块化控件录入/调整**学生作答数据、组块划分、BKT 初始参数、统计与预警设置**，右侧在 **FakeShellOutput（文本输出）** 与 **VectorGraphics（真矢量图表 + 资源监视）** 之间切换查看结果；所有可变更参数可导出为 JSON 配置表，下次导入即恢复现场。**纯离线**，不依赖任何外部云服务（D3、字体、图标全部本地内置）。

### 1.2 目标用户

- **小学教师**：录入班级学生作答数据，查看哪些学生/模块处于预警区间，做差异化辅导（v1.2.2 新增"单击图表查看单列/单档学生明细"的触摸屏友好交互，面向教师逐项核对场景）。
- **教育研究者**：用 BKT 做知识追踪实验，导出**真矢量插图**（SVG/PDF，Illustrator 可编辑）与数据表。

### 1.3 核心设计哲学（贯穿全部版本）

1. **核心算法冻结**：BKT 四参数模型、EM 拟合、递推推理自 v1 定型后**函数体零改动**（连续 17+ 个版本哈希可证，v1.2.3 依然如此），所有迭代集中在外围工程化、前端可视化、导出能力。
2. **核心计算与前端展示解耦**：后端 Python 负责计算，前端浏览器只负责收集输入与渲染结果，二者通过 JSON API 通信。
3. **"算法一次写对，外围持续工程化"**：项目本质是一个**教学工具**而非算法研究项目（依据：版本演化分析报告规律 1 + v120-v123 增量分析）。
4. **导出服务于学术插图**：v1.2.0 起把图表引擎换为 D3.js 真矢量方案，导出 SVG/PDF 为可编辑矢量而非位图封装（v120-v122 增量分析 §3）。

---

## 二、技术栈清单

| 技术 | 用途 | 版本要求 | 证据（源码位置） |
|---|---|---|---|
| Python | 主运行语言 | **3.12.x**（pretest 会检测，非 3.12 给警告） | `pretest.py` `probe_py312`；`run.bat` 优先 `py -3.12` |
| Flask | Web 后端框架（本地 HTTP 服务） | 已装即可 | `app.py` `from flask import Flask...` |
| NumPy | BKT 数值计算（前向/后向/统计） | ≥1.26.0 | `bkt_core.py` `import numpy as np`；`pretest.py` CHECKS |
| **D3.js v7** | **前端图表引擎（真矢量 SVG，v1.2.0 起取代 Chart.js）** | 内嵌 `static/d3.min.js`（279KB） | `index.html` 引用；`d3charts.js` 头部"基于 D3.js v7" |
| 浏览器 HTML5 | 前端运行环境（SVG / canvas / localStorage / fetch） | 现代浏览器 | `pretest.py` HTML5 能力探测 |
| tkinter | 图形化启动器窗口 | Python 自带 | `launcher.pyw` |
| PyInstaller | 打包启动器为 exe | 构建时安装 | `build.bat` |
| psutil（可选） | 资源监视优先采集方式 | 缺失自动降级 | `resmon.py` `try: import psutil` |
| scipy / pandas / scikit-learn / pyBKT | **装饰性检查项**：pretest 会检查，但主程序**实际未 import 使用** | 见 pretest CHECKS | `pretest.py` CHECKS 清单；`app.py`/`bkt_core.py` 未 import 这些库 |
| **JS（前端算法引擎，v2.0.0）** | **BKT 算法的 JS 移植**（bkt-core.js），与 Python 逐行对应；经注册表/校验/调度器统一调用 | 内嵌 `static/kt/`（7 文件） | `static/kt/bkt-core.js` 等；双引擎一致性 diff=0 实测 |
| **module-addons 官方模组（v2.0.0）** | 便携 Python 3.12 + 预编译 wheel，Python 侧基准回归/结果比对的唯一可信环境 | manifest `module_version`=2.1.0 契约 | `envprobe.py` `_probe_addons`；`verify/verify_engine.py` |
| node + jsdom（测试） | 回归工具包 Tier B 页面级 UI 测试（工具包自带 vendor） | node ≥ 16 | `PolarBluePanther_BKT_RegressionKit` |

> ⚠️ **维护者注意**：真正运行只需要 **flask + numpy**。pretest 把 scipy/pandas/sklearn/pyBKT 列为检查项属于历史遗留的"声明式检查"，缺失会导致启动被拦截（属已知缺陷，见第九章 9.4）。
> ⚠️ **图表引擎已换**：v1.1.2 及之前的 Chart.js（`chart.umd.js`）在 v1.2.0 已被移除，当前只有 D3.js。不要再去寻找或引用 `chart.umd.js`。

---

## 三、目录结构总览

以下为 v1.2.3 版本完整目录树（`bkt_app_v123\bkt_app\`）。打包产物（`build/`、`dist/`、`*.spec`、`__pycache__/`）不参与运行逻辑。**v1.3.0 增补**：新增 `cache.py`（核心·快照缓存/导出归档，约 300 行）与运行期目录 `cache\`、`exports\`。

```
bkt_app_v123\bkt_app\（v1.3.0 增补以 → 标注）
│
├── run.bat                      【启动脚本】双击入口：先跑 pretest.py，通过后才启动 app.py（纯 ASCII）
├── build.bat                    【构建脚本】用 PyInstaller 把启动器打包成 exe
├── launcher.pyw                 【外围】图形化启动器：无黑窗后台起服务 + 小控制窗
├── pretest.py                   【测试工具·启动前自检】检查 Python/依赖/HTML5，用退出码放行或拦截（约 722 行）
├── pretest_nopython.html        【静态提示页】系统无 Python 时由 run.bat 打开
├── selftest.py                  【测试工具·结构自检】AST 检查源码结构、注册表接口（19 项）、分层纯度、前端标记（v2.0.0 加 envprobe/kt 文件/前端引擎标记）
├── app.py                       【核心·后端服务】Flask 路由（v2.0.0：22 个，新增 /api/env_probe 与 /api/engine_verify）+ FakeShell 文本生成（唯一 HTTP 入口）
├── bkt_core.py                  【核心·算法层·禁止修改】BKT 计算纯函数（EM/推理/统计/预警，约 421 行）
├── config_io.py                 【核心·配置 IO】配置表 JSON/CSV 生成与解析校验 + 隐私闸门（约 1357 行）
├── cache.py                     → 【核心·快照缓存/导出归档】save/list/preview/clear/status/标记 + exports 管理（9 接口，v1.3.0 新增）
├── envprobe.py                  → 【核心·环境基线探测（v2.0.0）】三级自检：系统 Python 严格基线 / module-addons 模组 / 引导文案（拒绝非标版本）
├── i18n.py                      【外围·后端词典】中英文文案（ZH/EN 两套，约 115 行）
├── registry.py                  【核心·注册表】函数注册与唯一调用入口（REG.call，约 111 行）
├── state.py                     【核心·状态层】默认数据 + 运行期只读状态（唯一状态归属地，约 141 行）
├── resmon.py                    【外围·资源监视】采集 CPU/内存/GPU 等硬件与占用（降级容错，约 451 行）
├── polar_blue_panther.ico       【资源】图标文件
├── splash\                      → 【外围·启动片头（v2.4.1）】桌面品牌动画（零第三方依赖，仅 tkinter+winsound）
│   ├── splash_player.py         → 【外围】片头播放器（无边框/居中/15fps/音画同步/ESC跳过/静默兜底，S1–S9）
│   ├── Activate_Animation.wav   → 【资源】启动音（44.1kHz 立体声，winsound 异步播放）
│   └── frames\                  → 【资源】98 帧 PNG（frame_001–098，15fps，1280×720）
├── README.md                    【文档】版本更新速览 + 使用说明（v1.2.4 起随版本同步，见 9.1）
├── plugin_scanner.py            【核心·插件扫描】v2.1.0 插件自检（9 项检查；v2.3.0 部分职责移交 plugin_loader.py）
├── plugin_loader.py             → 【核心·双层插件加载器（v2.3.0）】module-addon/plug-in 双层加载、依赖解析、注册表隔离、状态持久化
├── module_states.json           → 【运行期生成（v2.3.0）】🟢扩展模组启用/禁用状态持久化（仅存 plugin_id↔布尔，首次启动自动生成；损坏自动回退默认并备份 .bak）
├── cache\                       → 【运行期生成】自动快照：latest_snapshot.json（覆写）+ backup_时间戳.json（滚动 15 份）+ clean.flag
├── exports\                     → 【运行期生成】用户导出正式文件（json/csv；v1.3.2 起 UI 不再列表管理，归档保留）
├── module-addons\               → 【外挂模组目录（v2.3.0）】用户安装的 module-addon（🟩底座/🟢扩展）放这里，可位于 bkt_app 内部或同级
└── plugin-libraries\            → 【插件库目录（v2.3.0 新增）】plug-in 小型组件库放这里（无注册表、用户不可见、随上层模组按需加载/卸载）
│
└── static\                      【前端静态资源目录】
    ├── index.html               【前端·页面骨架】左侧控制面板 + 右侧双标签页 + 各弹窗（v1.3.0 配置区含导出/导入配置表 + 快照缓存，虚线分隔；v1.3.2 起无导出文件列表控件）
    ├── app.js                   【前端 JS·高风险】前端交互主逻辑（91KB，约 2450 行，见 4.3.6）
    ├── d3.min.js                【第三方库】D3.js v7 UMD 构建（279KB，勿动）
    ├── d3charts.js              【前端 JS·高风险】D3 真矢量图表引擎（spec 中间层 + SVG 渲染，41KB，约 1086 行）
    ├── vexport.js               【前端 JS·高风险】真矢量导出模块（SVG/PDF/PNG，20KB，约 470 行）
    ├── i18n.js                  【前端词典】中英文文案（33KB，约 640 行，键数随版本增长）
    ├── style.css                【前端样式】全部外观样式（36KB，约 1000 行，v1.3.0 含 cache 样式）
    ├── license.js               【前端逻辑】用户许可弹窗（10 秒倒计时 + 本地/服务端双记录，约 121 行）
    └── avatar.png               【资源】头像图片
```

> 说明：v120 目录采用 `v120\` 子目录结构（如早期版本），v121/v122/v123 恢复 `bkt_app\` 子目录；`chart.umd.js`（Chart.js）自 v1.2.0 起已从 static 移除。行数为约数（±1 行计数惯例差异）。

### 文件风险标记

| 标记 | 文件 | 说明 |
|---|---|---|
| 🔒【核心不可随意修改】 | `bkt_core.py` | 算法冻结区，改动即破坏项目根基（红线见第八章） |
| 🔒【核心不可随意修改】 | `registry.py`、`state.py` | 架构分层核心，改坏会导致 selftest 自检失败 |
| ⚠️【前端 JS，高风险】 | `static/app.js` | 单文件 91KB、无模块拆分，维护者不熟悉 JS，**尽量少改动** |
| ⚠️【前端 JS，高风险】 | `static/d3charts.js`、`static/vexport.js` | v1.2.0 新增的图表引擎与导出模块，与 app.js 强耦合，改动需同步验证绘图与导出 |
| ⚠️【前端 JS，高风险】 | `static/index.html`、`i18n.js`、`license.js`、`style.css` | 与 app.js/d3charts/vexport 强耦合，改动需同步测试 |
| ✅【可修改配置·外围】 | `splash/splash_player.py`、`splash/frames/`、`splash/*.wav` | 启动片头为纯展示层（v2.4.1），可替换帧/音，但播放器只允许 import `os/sys/tkinter/winsound`，任何素材缺失必须静默跳过 |
| ✅【可修改配置】 | `state.py` 的 `DEFAULT_SEQS` / `DEFAULT_PARAMS` | 默认学生序列与默认参数可改（改后需自行评估影响） |
| ✅【可修改配置】 | `static/d3.min.js` 以外的静态资源、`README.md` | 文档与图标可随意更新 |

---

## 四、模块划分与依赖关系

### 4.1 分层架构总览（v1.0.0 确立，v1.2.3 沿用；前端自 v1.2.0 起增加图表/导出子模块）

```
┌─────────────────────────────────────────────────────────────┐
│  上层 UI：app.py（后端路由） + static/（前端页面）             │
│    ↓ 只允许 REG.call("接口名", ...) 调用                      │
│  注册表 registry.py（唯一调用入口，禁止裸调底层函数）           │
│    ↓ 分发                                                    │
│  ├─ 计算层 bkt_core.py   纯函数，不持有全局可变状态            │
│  ├─ 状态层 state.py      唯一状态归属地，对外返回深拷贝         │
│  ├─ IO 层 config_io.py   配置读写 + 校验 + 隐私闸门            │
│  └─ 监视层 resmon.py     硬件/资源采集（仅本机显示）            │
└─────────────────────────────────────────────────────────────┘
前端内部（v1.2.0 起）：
  app.js（交互主逻辑） → d3charts.js（D3Charts.buildSpec/render 绘 SVG）
                        → vexport.js（VExport.serialize/svgToPdfBlob/svgToPngBlob 导出）
插件层（v2.3.0 起拆分为两层，加载在主客户端侧，内核侧不变）：
  ┌──────────────────────────────────────────────────────────────┐
  │ 模组层 module-addon（有独立注册表命名空间，控制台·模组管理面板可见）│
  │   ├─ 🟩 基础底座 foundation（启动时一次性绑定，永远强制启用，不可热插拔）│
  │   └─ 🟢 可选扩展 extension（运行时可热插拔启停，状态写入 module_states.json）│
  └───────────────┬──────────────────────────────────────────────┘
                  │ 单向引用（module-addon → plug-in，禁止反向）
                  ▼
  ┌──────────────────────────────────────────────────────────────┐
  │ 插件库层 plug-in（无注册表，用户不可见，随上层引用计数载入/卸载）   │
  │   被依赖终点：禁止嵌套依赖、禁止 import/引用任何 module-addon       │
  └──────────────────────────────────────────────────────────────┘
```

（依据：`registry.py` 头部文档字符串分层约定图；`d3charts.js`/`vexport.js` 头部职责注释。）

**三条铁律**（`registry.py` 文件头注释原文）：

1. 对外接口必须注册进注册表，**禁止上层裸调用**底层全局函数；
2. 注册进表的计算函数必须是**纯函数**——输入全走参数、输出全靠 `return`、绝不读写全局状态（`selftest.py` 会在启动时扫描违规并定位到行）；
3. 全局可变状态**只存在于 `state.py`**，对外一律返回**深拷贝**（`_ReadOnlyView` 阻止反向写入）。

### 4.2 注册表接口清单（v1.2.3 实际注册 14 个；**v1.3.0 为 19 个**，新增 cache.* 9 个见 4.4）

| 接口名 | 层 | 对应函数 | 职责 |
|---|---|---|---|
| `bkt.gen_seq` | core | `gen_seq` | 用种子确定性生成模拟作答序列 |
| `bkt.fit` | core | `fit_skill` | 单模块 BKT 四参数 EM 拟合 |
| `bkt.predict` | core | `predict_skill` | 掌握概率递推（先预测→学习→观测更新） |
| `bkt.grade` | core | `prob_to_grade` | 掌握概率 → 四档等级（0.80/0.60/0.40） |
| `bkt.run` | core | `run_bkt` | BKT 拟合主流程（多模块循环） |
| `bkt.stats` | core | `compute_stats` | BKT + 个人/编组统计（`/api/run` 实际调用它） |
| `bkt.warn_level` | core | `warn_level_of` | 概率 → 预警等级 0/1/2/3 |
| `bkt.warn` | core | `compute_warnings` | 三档预警名单（0.75/0.65/0.55，兜底防区间反转） |
| `state.defaults` | state | `get_defaults` | 取默认序列/参数（深拷贝） |
| `state.snapshot` | state | `get_snapshot` | 状态只读快照 |
| `io.build_config` | io | `build_config_text` | 生成配置表文本（json 默认 / csv 兼容） |
| `io.parse_config` | io | `parse_config_text` | 解析并校验配置表（字段路径级报错） |
| `res.snapshot` | monitor | `get_snapshot` | 资源监视快照 |
| `res.static` | monitor | `get_static` | 静态硬件信息（首次采集后缓存） |

（依据：四个 Python 层文件中的 `@register(...)` 装饰器，实测计数 14。）

### 4.3 各模块职责

#### 4.3.1 BKT 核心计算模块（bkt_core.py）—— 🔒 算法冻结区

- **定位**：纯函数层。不持有任何模块级可变状态（文件头注释【纯函数层】）。
- **算法参数**：默认四参数 `PL0=0.30, Pt=0.15, Pg=0.20, Ps=0.10`（定义在 `state.py` 的 `DEFAULT_PARAMS`，经 `state.defaults` 传入）。
- **核心算法**（详见第五章）：
  - `fit_skill`：标准 forward-backward EM（前向 `_forward`、后向 `_backward`、M-step 重估四参数），clip 区间 `PL0∈[0.01,0.99]`、`Pt∈[0.005,0.60]`、`Pg∈[0.005,0.30]`、`Ps∈[0.005,0.10]`（**v2.4.1 收紧**，见 §5.3b），收敛阈值 `tol=1e-5`，最大迭代 100 次；全对/全错数据命中退化检测时跳过 EM。
  - `predict_skill`：递推顺序固定为 **先预测答对率 → 再"学习"（pL_after = pL + (1−pL)·Pt）→ 再按观测做贝叶斯更新**。
  - `prob_to_grade`：≥0.80 优秀 / ≥0.60 良好 / ≥0.40 及格 / 其余不及格。
  - `compute_stats`：个人（普通/加权平均）+ 编组（加权平均/方差/标准差）。
  - `compute_warnings`：黄/橙/红三档阈值默认 0.75/0.65/0.55；**兜底逻辑**：若配置使 `黄≤橙` 则强制 `橙=黄−0.10`，`红=橙−0.10`，防手工改配置导致区间反转。
- **演化事实**：v1 到 v1.2.3 共 17+ 个版本函数体零改动（v112→v123 哈希 SAME）；v6 变大是新增预警层、v100 变小只是默认数据迁往 `state.py`。 **v2.4.1 经授权修改 `fit_skill`（收紧 EM 边界 + 全对/全错退化兜底，见 §5.3b），属冻结内核的极少数例外。**

#### 4.3.2 Python 后端服务模块（app.py）

- **定位**：唯一的 HTTP 入口。启动时 `REG.autoload()` 装载各层模块完成注册，之后全部通过 `REG.call(...)` 调底层。
- **路由清单（v1.2.3 共 20 个，与 v1.1.2 相同）**：

| 方法 | 路径 | 作用 |
|---|---|---|
| GET | `/` | 返回 `static/index.html` |
| GET | `/api/license_status` | 查询服务端是否记录"已同意许可"（`.license_accepted` 文件） |
| POST | `/api/license_accept` | 写入同意标记 |
| POST | `/api/license_reset` | 清除同意标记 |
| GET | `/api/defaults` | 返回默认数据（80 名学生序列 + 默认参数），内部 `REG.call("state.defaults")` |
| POST | `/api/gen` | 按种子生成扩展作答序列（学生/项数扩容用） |
| POST | `/api/run` | **主计算入口**：`REG.call("bkt.stats")` + `REG.call("bkt.warn")`，返回 log/log_cls/result/warn |
| GET | `/api/resources` | 资源监视快照（`REG.call("res.snapshot")`） |
| GET | `/api/version` | 程序版本号 + 注册表接口清单（自检用） |
| POST | `/api/export` | 导出评分表 CSV（UTF-8 BOM，Excel 可直接打开） |
| POST | `/api/export_config` | 导出完整配置表（json/csv，导出前 `json.loads` 自校验） |
| POST | `/api/import_config` | 导入配置表（返回 errors/warnings，字段路径定位） |

- **FakeShell 文本生成**：`/api/run` 内部用 `add(text, cls)` 逐行组装输出文本与行样式（`log_cls`），预警学生的行会标色（`WCLS={1:"wy",2:"wo",3:"wr"}`）；所有文案经 `i18n.get_strings(lang)` 查表，支持中英切换。
- **许可兜底**：`LIC_FLAG = .license_accepted` 文件，浏览器 localStorage 被清理时服务端仍记得已同意。
- **启动行为**：`__main__` 下 1 秒后自动开浏览器（除非环境变量 `PBP_NO_AUTOBROWSE=1`，由 launcher 设置以避免重复开页），服务监听 `127.0.0.1:5000`。

#### 4.3.3 状态 / 注册表 / 资源监控模块（v1.0.0 新增）

- **registry.py（注册表）**：
  - `@register(name, layer, desc)` 装饰器注册函数；**重复注册同名接口直接抛 ValueError**（防静默覆盖）。
  - `REG.call(name, *args)` 是唯一推荐调用方式；`get()` 未注册时抛 `RegistryError` 并提示相似接口。
  - `autoload()` 启动时自动装载 `state / bkt_core / config_io / resmon` 四层触发注册。
- **state.py（状态层）**：
  - **唯一状态归属地**：内置 `DEFAULT_SEQS`（80 名学生 8 项 0/1 序列）与 `DEFAULT_PARAMS`（四参数），v1.0.0 从 bkt_core 整段迁入。
  - `AppState.default_seqs()/default_params()` 返回**深拷贝**；`_ReadOnlyView` 禁止通过快照反向修改。
  - 铁律：计算层与 IO 层只读本状态绝不写回；除本模块外任何模块不得再持有模块级可变数据。
- **resmon.py（资源监视）**：
  - 静态信息（CPU 型号/内存品牌/GPU/系统版本）**只采一次永久缓存**。
  - 动态信息（CPU/内存占用）**两次采样求差值**；psutil 可用则优先，否则回退 Win32 API / /proc。
  - **全程降级容错**：任何一项失败返回 None，前端显示"—"，绝不拖垮主程序。
  - **隐私约定**：采集数据仅用于本机显示，不写状态层、不进配置表（config_io 落盘前剔除）。

#### 4.3.4 自检测试模块（selftest.py + pretest.py）

- **selftest.py（代码结构自检，AST 静态检查）**：`run_structure_check()` 做 5 项检查：
  1. 必需文件齐全（`PY_CORE` 7 个 py 文件 + `STATIC_FILES` 9 个前端文件——v1.2.3 为 `index.html/app.js/i18n.js/style.css/license.js/d3.min.js/d3charts.js/vexport.js/avatar.png`）；
  2. 全部 Python 文件 AST 语法检查；
  3. **分层纯度 `_check_purity()`**：扫描 `bkt_core` 模块级变量，禁止出现**大写命名且为 list/dict/set 且名字含 `SEQ/DATA/STATE/PARAM/GLOBAL`** 的可变全局；
  4. 注册表必需接口（`REQUIRED_INTERFACES` 10 项）是否注册齐全，语法已坏的层做连锁跳过避免误报；
  5. 前端关键节点（`FRONTEND_MARKERS`：index.html 6 标记 + app.js 8 标记含 `D3Charts.buildSpec`/`VExport` + i18n.js 1 标记）。
  - 报错格式模仿 cmd/IDLE 的 `^^^` 指针样式，中英双语。
- **pretest.py（运行环境自检，先于主程序）**：
  - 检查 Python 3.12、6 项依赖（flask/numpy/scipy/pandas/sklearn/pyBKT）、浏览器 HTML5 能力。
  - 自建临时 HTTP 服务（端口 5055 起找空位）展示双语自检页，60 秒倒计时或点"确定"放行。
  - **心跳机制（v1.1.1 加固）**：页面每 1s 打 `/ping`，关闭页面发 `/abort`；只有 `/confirm?by=user` 且未 aborted 才放行；心跳断 4s 或从未连上（25s）→ 退出码 2/3，不拉起主程序。
  - 退出码：`0=放行 1=致命错误 2=用户取消 3=浏览器未打开`。
  - 启动时**最先执行** `structure_check()`（调用 selftest），代码结构有缺陷直接拦截。

#### 4.3.5 数据 IO 与配置模块（config_io.py）

- **配置格式演进**：CSV v1（关键字行，v3 引入）→ JSON v2（自描述，v5 引入）→ 现在 `CONFIG_VERSION_JSON=3`（v1.1.2 起，v1.2.3 未变），CSV 保留为兼容路径（按扩展名/内容嗅探分派）。
- **JSON 配置结构**：`_说明/app/app_version/version/saved_at/student_count/lang/freeze/stats/skill_weights/modules/groups/warn/grades/charts`。其中 `warn`（0.75/0.65/0.55）、`grades`（0.80/0.60/0.40，支持逐图表覆盖）、`charts[]`（含 `type/module/source/students/group/pass_line/sort/follow_warn/grades`）。
- **校验哲学**（一贯）：一次性报全部错、精确到**行号（CSV）或字段路径（JSON）**、非法值给可执行补救指引、向后兼容（缺省字段回落默认并给 warning）。5 类错误码 `E_FILETYPE/E_FORMAT/E_DATATYPE/E_RANGE/E_CONSIST`。
- **隐私闸门**（v1.0.0 新增）：`sanitize_snapshot()` 导出前递归剔除键名含 `cpu/gpu/vram/memory/platform/serial` 等子串的字段；`assert_no_hardware()` 落盘前兜底扫描，命中即抛 ValueError 拒绝导出。

#### 4.3.6 前端 H5 模块（static/）

> 维护者视角说明（JS 零基础友好版）：前端相当于"运行在浏览器里的一个独立小程序"。`index.html` 是它的**界面骨架**，`app.js` 是它的**主程序**（相当于 Python 侧的 app.py + 一部分界面逻辑），`d3charts.js` 是**图表绘制引擎**（把数据变成图），`vexport.js` 是**导出打印机**（把图存成文件），`style.css` 是**外观皮肤**，`i18n.js` 是**前端词典**，`license.js` 是**进门检查**。

- **index.html**：左侧控制面板（学生数量、追踪模块、个人统计、编组统计、矢量图表、预警设置、运行按钮、配置导入导出），右侧双标签页（FakeShellOutput / VectorGraphics，资源监视嵌入图表页顶部），左右分栏拖动条，以及许可/二次确认/图表导出/导入结果四个弹窗。所有静态文案带 `data-i18n` 属性。
- **app.js（⚠️ 高风险单文件，91KB）**：维护一个前端自己的 `state` 对象（模块/编组/图表/权重等），负责：
  - 收集用户输入 → `buildPayload()` 打包 → fetch 后端 API；
  - 渲染模块 0/1 网格、编组、图表配置卡片；
  - `drawCharts()` 调用 `D3Charts.buildSpec(c, ctx)` 生成图表 spec → `D3Charts.render(host, spec, ...)` 渲染 SVG（折线/柱状/扇形/排行四种图）；
  - 资源监视轮询（切到图表页时每 500ms `GET /api/resources`，数据**只进 DOM 不写 state**）；
  - 等级/预警联动（`gradeThresholds(cid)`、`toggleGradeFollow` 等）；
  - 图表导出入口（`exportChartImages`/`openChartExport`，实际导出调 `VExport`）。
- **d3charts.js（⚠️ 高风险，41KB，v1.2.0 新增）**：真矢量 SVG 图表引擎，核心是 **spec 中间层**——先用 `buildSpec()` 把"画什么"算成一份纯数据 spec（坐标/系列/刻度/颜色/参考线），再由 `render()` 决定"怎么画"；屏幕显示、SVG 导出、PDF 导出共用同一份 spec，三者必然一致。所有图元为原生 SVG 元素（path/rect/circle/text），不嵌位图，样式写成元素属性不依赖外部 CSS；字体 Times New Roman（学术图表标准）。v1.2.2 新增**单击交互**（点列/扇区显示常驻明细浮层、高亮放大、点空白收起）与 `prepareForExport()` 导出净化。
- **vexport.js（⚠️ 高风险，20KB，v1.2.0 新增）**：真矢量导出模块：`serialize()`（SVG 原样序列化）、`svgToPdfBlob()`（把 SVG 图元翻译成 PDF 原生绘图操作符，文字用 /Times-Roman，**图形与文字皆为矢量**）、`svgToPngBlob()`（2 倍分辨率位图兜底，用于贴 Word/PPT）。
- **i18n.js**：前端词典（zh/en），与后端 `i18n.py` 各管各的文案域。
- **license.js**：许可弹窗逻辑（**10 秒倒计时**才可勾选（v1.2.5 起由 5 秒延长）；localStorage + 服务端双记录；拒绝则 `window.close()` + 整页提示兜底）。
- **app.js（v1.3.0 新增职责）**：快照缓存与导出管理——`markDirty()`（change 捕获委托 + 0/1 格子/增删/跑 BKT 后显式触发，300ms 防抖）→ `saveSnapshotInner()` POST `/api/cache_save`；60s 闲置兜底定时器（受 `idleGuardChk` 控制）；`pagehide` 时 `sendBeacon("/api/cache_save?clean=1")` 防崩溃保存；启动 `initCacheSystem()` 读 `cache_status`（`has_snapshot && !clean_exit` → 弹崩溃恢复提示）；`refreshCacheList`/`previewSnapshot`/`restoreSnapshot`/`clearCache`（快照列表/预览/恢复/清除）；`toggleExports`/`refreshExportsList`/`renameExport`（导出文件列表/重命名，**v1.3.2 已删除**）；`exportConfig()` 读格式下拉（json/csv）并刷新归档列表。
- **app.js（v1.3.1 修复与增补）**：① `saveSnapshotDebounced()` 补 `return await saveSnapshotInner(false)`——此前缺 return 导致手动保存永远拿 undefined、误报"未知错误"（实际已保存）；② `exportConfig()` 优先 `_saveViaPicker()`（`window.showSaveFilePicker` 系统保存对话框：suggestedName 自动命名、types 限制 json/csv、`AbortError` 视为取消不算失败；浏览器不支持时降级 `a[download]`）；③ 确认弹窗机制——`showConfirm()` 增加第 5 参 `onCancel`，新增 `cancelConfirm()`（取消按钮与点遮罩统一走取消路径），`clearCache()`/`restoreSnapshot()` 传入 onCancel，彻底移除 `setTimeout(res(false),0)` 抢答缺陷；④ `refreshCacheList()` 每条快照新增 `.cache-toggle` 展开/收起按钮 + `toggleCacheItem()`（默认最新展开、备份折叠）。
- **app.js（v1.3.2 精简与变更）**：① 删除 `toggleExports()`/`refreshExportsList()`/`renameExport()` 及两处 `refreshExportsList()` 调用（导出已走系统保存对话框，导出文件列表/重命名控件不再需要；`exportConfig()` 归档提示后不再刷新列表）；② 删除逐条 `.cache-toggle` 渲染与 `toggleCacheItem()`（快照默认全部展开）；③ 新增 `expandAllSnapshots()`/`collapseAllSnapshots()`——遍历 `#cacheList .cache-item-btns` 增删 `collapsed` 类，实现**统一一键收起/展开全部快照**。
- **app.js（v1.3.3 语义修正）**：`expandAllSnapshots()`/`collapseAllSnapshots()` 操作对象由 `.cache-item-btns` 改为 **`#cacheList .cache-item`（整条快照）**——「全部收起」折叠隐藏整条快照（名称/标签/图标/操作按钮），「全部展开」恢复全部条目；对应样式 `.cache-item-btns.collapsed` → **`.cache-item.collapsed{display:none}`**。

#### 4.3.6b 前端算法底座 static/kt/（v2.0.0 新增 · 算法治理三层 + 沙箱）

| 文件 | 角色 | 说明 |
|---|---|---|
| `kt-registry.js` | **KTR 注册表** | 唯一算法注册中心；未注册算法禁止调度；仅校验核心元数据（ID/版本/入参出参基础结构），保留扩展字段 |
| `kt-validator.js` | **KTV 前置校验** | 调用合法性 / 核心入参完整性 / 结果合法性（∈[0,1]、NaN/空值/溢出拦截）；失败抛标准化错误码 `KT_VALIDATION_*` |
| `bkt-core.js` | **算法纯函数（JS 移植）** | 与 bkt_core.py 逐行对应（fit/predict/run/stats/warn/grade/warn_level）；**双引擎 diff=0 实测** |
| `kt-algorithms.js` | **注册声明** | 7 个 `bkt.*` 算法元数据注册（页面 / WebWorker / 回归测试三处共用） |
| `kt-log.js` | **报告生成** | FakeShell 双语输出（与 i18n.py 对齐） |
| `kt-scheduler.js` | **KTS 调度器** | 唯一调度入口；双模式（主线程默认 / WebWorker 懒加载）；闲置 60s 销毁；超时 30s 降级主线程 |
| `kt-worker.js` | **沙箱入口** | importScripts 组装自治算法单元（独立 Chunk，不污染全局作用域） |

**双模式设备自适应**：`localStorage pbp_use_worker`（默认 false = 低配主线程优先流畅度；高配可开沙箱 = 计算隔离 UI 零阻塞）。两模式共用同一注册表 / 校验规则 / 出入参契约，**计算结果完全一致**。

#### 4.3.7 cache.py（v1.3.0 新增 · 快照缓存 / 导出归档）

- **定位**：layer="cache" 的外围服务模块。**两条数据流职责分离**：`cache/` = 程序后台自用的临时自动快照（崩溃/断电恢复，不交用户编辑）；`exports/` = 用户手动导出的正式文件（论文/数据分析用；v1.3.1 起导出走系统保存对话框，v1.3.2 起前端不再浏览/重命名，归档保留）。
- **接口 9 个**：`cache.save`（latest 覆写 + 毫秒时间戳滚动备份 MAX_BACKUPS=15 + **保存前经 io.build_config→io.parse_config 往返自校验，坏数据不落盘**）、`cache.list`、`cache.preview`（兼容旧配置 + 摘要）、`cache.clear`、`cache.status`（has_snapshot + clean_exit）、`cache.mark_clean`（clean.flag）、`cache.export_save`（归档 exports/）、`cache.exports_list`、`cache.exports_rename`（白名单正则 + 路径穿越防护 + 同名覆盖保护）。
- **安全约束**：文件名经 `_safe_name()` basename + 正则白名单；原子写（`.tmp` + `os.replace`）；`_BASE_DIR` 由 `app.py` 启动时 `cac.init(BASE_DIR)` 注入（无模块级全局可变状态）。
- **前端配合**（见 4.3.6）：事件驱动防抖 300ms；`pagehide` sendBeacon；启动崩溃检测弹窗。

### 4.4 模块依赖关系（Python 视角）

```
app.py ──import──> registry / bkt_core(仅触发注册) / config_io(仅触发注册)
       │            resmon / cache / i18n
       │
       ├─REG.call("state.defaults") ──> state.py ──> registry.register
       ├─REG.call("bkt.stats"/"bkt.warn") ──> bkt_core.py ──> registry.register
       ├─REG.call("io.build_config"/"io.parse_config") ──> config_io.py ──> registry.register
       ├─REG.call("res.snapshot") ──> resmon.py ──> registry.register
       └─REG.call("cache.save"/"cache.list"/...) ──> cache.py ──> registry.register
              （cache 内部再经 REG.call("io.build_config"/"io.parse_config") 做快照自校验）

selftest.py ──import──> ast / bkt_core / registry（结构/纯度/接口检查）
pretest.py  ──import──> selftest（结构检查，最先执行）
launcher.pyw ──subprocess──> pretest.py → app.py（顺序执行）
run.bat      ──调用──> pretest.py（退出码 0 才启动 app.py）

前端内部（浏览器侧，非 Python import）：
  index.html ──script 顺序加载──> i18n.js → d3.min.js → d3charts.js → vexport.js → app.js → license.js
  app.js ──调用──> D3Charts.buildSpec/render（d3charts.js）＋ VExport.serialize/svgToPdfBlob/svgToPngBlob（vexport.js）
                ＋ 快照/导出管理（fetch /api/cache_* 与 /api/exports_*）
```

- **不存在**的依赖：`bkt_core.py` 不依赖 app/flask；`config_io.py` 不依赖 flask；`cache.py` 不直接读写 state（快照内容由前端打包传入，落盘前经 io.* 自校验）；前端不直接访问后端 Python 内部状态，只能通过 HTTP API；前端图表不再依赖 Chart.js。
- **依赖方向纪律**：上层（app.py/前端）→ 注册表 → 底层；底层模块互不依赖（bkt_core 不 import state，状态由调用方传入）。

### 4.5 文字版数据流图（核心链路）

```
┌──────────────┐   用户在左侧编辑：学生数 / 模块 0-1 数据 / 参数 / 权重 / 编组 / 图表 / 预警 / 等级
│  用户操作     │
└──────┬───────┘
       │ 点击「▶ 运行 BKT」
       ▼
┌──────────────┐   app.js buildPayload()：把前端 state 打包成 JSON payload
│  前端打包     │   （modules 数组含每模块 name/items/params/data；另含 stats/warn/groups 等开关）
└──────┬───────┘
       │ POST /api/run（fetch）
       ▼
┌──────────────┐   app.py 收包 → REG.call("bkt.stats", payload)
│  Flask 后端   │   → bkt_core.compute_stats → run_bkt → 每个模块：
│  接收与分发   │       fit_skill（EM 拟合）→ predict_skill（递推）→ prob_to_grade（分档）
└──────┬───────┘       → compute_stats（个人/编组统计）
       │               → REG.call("bkt.warn", payload, result)（三档预警名单）
       ▼
┌──────────────┐   app.py 用 i18n 查表组装 FakeShell 文本（log）与行样式（log_cls），
│  返回 JSON    │   返回 {ok, log, log_cls, result, warn}
└──────┬───────┘
       │ 前端拿到响应
       ▼
┌──────────────┐   shellLogLines() 渲染 FakeShell 输出（含整行标色）；
│  前端渲染     │   drawCharts()：D3Charts.buildSpec(c, ctx) 生成 spec →
│               │   D3Charts.render() 用 D3.js 渲染 SVG（折线/柱状/扇形/排行）
└──────┬───────┘
       │ 用户点「⤒ 导出图表」（格式 PNG / SVG / PDF）或「⤓ 导出 CSV」
       ▼
┌──────────────┐   导出图表：app.js 先 D3Charts.prepareForExport(svgEl) 净化，
│  导出模块     │   再 VExport.serialize（SVG）/ svgToPdfBlob（PDF）/ svgToPngBlob（PNG 2x）下载
└──────────────┘   导出 CSV：POST /api/export → 后端生成 UTF-8 BOM CSV 下载
```

（旁路：配置导入导出走 `POST /api/export_config` / `POST /api/import_config`，数据不经 BKT 计算；资源监视走 `GET /api/resources`，数据只显示不落盘；v1.2.2 起单击图表列/扇区会弹出常驻明细浮层，浮层是 DOM 元素、不进 SVG，不影响导出。）

**v1.3.0 快照缓存旁路**（事件驱动，不阻塞主链路）：
```
编辑配置 / 跑 BKT / 增删学生数据
  → app.js markDirty()（防抖 300ms）→ POST /api/cache_save
  → cache.py：io.build_config → io.parse_config 往返自校验 → 原子写 latest + 毫秒时间戳滚动备份（15 份）
闲置 60s（可关）→ 兜底补写；pagehide 卸载 → sendBeacon("/api/cache_save?clean=1") 防崩溃保存
启动时 GET /api/cache_status：has_snapshot && !clean_exit → 弹崩溃恢复提示
用户手动：GET /api/cache_list → GET /api/cache_preview?file=（预览）→ POST /api/cache_clear（清除）
导出正式文件：POST /api/export_config?fmt=json|csv → 自动归档 exports/ → GET /api/exports_list → POST /api/exports_rename
```

### 4.5b V2.1.0 双引擎数据流（前端算法引擎 vs Python 基准引擎）

```
前端主线程：用户输入 → app.js runBKT → KTS.dispatch("bkt.stats", [payload], payload)
  → KTR 查注册表（未注册 → 标准化错误） → KTV 前置校验（入参/结果合法性）
  → 低配：主线程直接调 bkt-core.js；高配：WebWorker 沙箱懒加载计算
  → 结果（result + warn）回主线程 → d3charts.js 绘图 → vexport.js 导出
Python 基准：/api/engine_verify → envprobe 环境探测 → REG.call("bkt.stats"/"bkt.warn")
  → bkt_core.py（冻结算法） → 纯数值 JSON 返回（与前端 diff=0 比对，容差 1e-6）
环境探测：/api/env_probe → ①系统 Python 3.12.x+amd64 基线 → ②module-addons 模组（manifest 契约）
  → ③无可信环境：返回引导文案（方案 A 装基线 Python / 方案 B 下载官方模组），基础前端功能不受影响
```

**职责隔离**：BKT 业务推理在前端算法引擎（页面可离线运行）；Python 基准引擎仅用于基准回归与结果比对（module-addons 便携 Python 为进程级临时环境，不改 PATH、不写注册表）。

### 4.6 导出模块说明（v1.2.0 起为真矢量输出）

| 格式 | 实现位置 | 实现方式 | 引入版本 |
|---|---|---|---|
| SVG | `static/vexport.js` `serialize()` | **SVG DOM 原样序列化**：线条/柱体/扇区/文字皆为原生图元，Illustrator/Inkscape 可直接编辑 | v1.2.0（v1.1.2 时为位图封装，已废弃） |
| PDF | `static/vexport.js` `svgToPdfBlob()` | **PDF 原生绘图操作符**（re/m/l/c/f/S/BT…），文字用 /Times-Roman，**图形与文字皆为矢量**，无第三方库 | v1.2.0 |
| PNG | `static/vexport.js` `svgToPngBlob()` | **2 倍分辨率位图兜底**（canvas 重绘），用于贴 Word/PPT | v1.2.0（2x 从 v1.1.0 的 1x 升级） |
| CSV | 后端 `app.py` `/api/export` | 后端生成评分表 CSV（UTF-8 BOM） | v1 即有 |

- 导出入口：`exportChartImages()`（一键导出）/ `openChartExport()`（选择弹窗：复选图表 + 格式下拉 + 全选/全不选）。
- **导出净化**（v1.2.2）：导出前 `D3Charts.prepareForExport(svgEl)` 移除透明命中区（`.pbp-hit`）、还原高亮放大几何（`data-g*`）——交付文件里只有静态图形本身。
- 文件名净化：`_safeFileName()` 自动净化文件名；`EXP_EXT` 映射格式后缀。
- **已知限制（v1.2.3 定版声明）**：PDF 导出为**测试版**，可能出现显示问题，**暂不支持 PDF 汉字导出**——`vexport.js` 的 `winansi()` 只放行 WinAnsi（≤0xFF），中文字符（图表标题/轴标题/图例）会被替换为「·」（代码注释原文："标准字体仅支持 WinAnsi；超出范围（如中文）以 · 替代，保证不炸结构"）。该限制自 v1.2.3 起在前端导出弹窗文案中明确声明（中英双语）。需要中文 PDF 插图时建议改用 SVG 或 PNG（见 9.6）。

### 4.7 双层插件体系 + 模组双角色分类（v2.3.0 新增）

v2.3.0 在 v2.1.0 插件标准（`plugin_scanner.py`）之上，把全部外挂组件**在概念、架构、UI、协议四个层面**彻底拆成两层 + 三种角色。本节只讲架构事实，开发规范见 DEV_GUIDE.md。

#### 4.7.1 module-addon vs plug-in（两层定义与区别）

| 维度 | **module-addon（外挂模组）** | **plug-in（小型组件库 / 插件库）** |
|---|---|---|
| 语义定位 | 一个**可独立使用的功能单元**（如便携 Python 运行环境、LLM 分析模组） | 被 module-addon 依赖的**小型工具库**（如数据清洗库、参数工具库、配色库），自身不构成独立功能 |
| 函数注册表 | ✅ 有，且**每个模组独立命名空间**（`registry_namespace`，如 `pbp.grey_box`） | ❌ **无注册表**，函数只通过 Python 正常 `import` 被上层模组调用，不进任何注册表 |
| 用户可见性 | ✅ 出现在控制台**模组管理面板** | ❌ **用户不可见**，面板绝不显示 |
| 启用/禁用 | 🟩底座锁灰强制启用 / 🟢扩展可勾选启停 | ❌ **无开关**，随上层模组引用计数自动载入/卸载 |
| 嵌套依赖 | 可依赖 plug-in；🟢扩展之间可显式互依（做循环依赖检测） | ❌ **禁止**（依赖终点 / 叶子节点） |
| 反向引用 | 可引用自己依赖的下层 | ❌ **绝对禁止** import/引用任何 module-addon |
| 体积/结构 | KB ~ GB（🟩底座常含便携运行环境，体积较大） | 通常 < 100KB，单文件或少量文件纯函数库 |
| 目录 | `module-addons/` | `plugin-libraries/`（v2.3.0 新增） |

> 一句话：**module-addon 是"用户能看到、能开关的功能"；plug-in 是"模组背后悄悄用的小工具库，用户永远感知不到"。**

#### 4.7.2 🟩基础底座 vs 🟢可选扩展（module-addon 的双角色）

module-addon 按 `manifest.module_category` 二分为两种角色：

- **🟩 基础底座模组（`foundation`）**：系统运行所依赖的**基础运算环境**。**启动时一次性绑定**，运行期间**永远强制启用、不可禁用、不可热插拔**——运行中禁用/替换会导致正在执行的子进程崩溃或运算环境不一致。**不受 `module_states.json` 控制**（即使配置里标 false 也强制启用，防配置损坏致程序起不来）。判定：`module_category="foundation"` 且 `can_disable=false`（加载器强制覆盖）。现有实例：`PBP_Python_module_addon`（便携 Python 3.12 运行环境）。
- **🟢 可选扩展模组（`extension`，默认角色）**：提供额外功能的**可选组件**，**勾选框可点击、运行时可热插拔启停、启停状态持久化**。被其他已启用模组依赖时，禁用会被加载器拦截并提示。判定：`module_category="extension"`、`can_disable=true`（默认）。规划实例：BKT 灰箱增强、三维矢量绘图、LLM 离线分析、讯飞/希沃设备适配等。

#### 4.7.3 依赖方向图示（module-addon → plug-in，禁止反向）

```
控制台·模组管理面板（用户可见）
  🟩 底座模组 [☑锁灰]  永远强制启用，"系统基础运算底座，不可禁用"
  🟢 扩展模组 [☑/☐]   可点击勾选，运行时启停
  📦 plug-in         不显示（用户不可见）
            │ 启用/禁用（仅 🟢扩展）；🟩底座永远启用
            ▼
module-addon 层（有独立注册表命名空间）
  ┌──────────────────┐        ┌──────────────────┐
  │ 🟩 Python 运行环境 │        │ 🟢 LLM 分析模组    │  🟢 灰箱增强模组
  │ (启动时绑定·不可禁用)│        │ (运行时可启停)     │
  └────────┬─────────┘        └────────┬─────────┘
           │ 引用                       │ 引用
           ▼                          ▼
  ┌──────────────────────────────────────────────────┐
  │ 📦 plug-in 层（无注册表，用户不可见）               │
  │   数据清洗库 / 参数工具库 / 配色库                 │
  │   ↑ 禁止反向引用  ↑ 禁止嵌套依赖  ↑ 禁止引用模组    │
  └──────────────────────────────────────────────────┘
```

**依赖铁律**：① 箭头只能 **module-addon → plug-in**，绝不反向；② plug-in 之间不能互相引用（叶子节点）；③ 🟢扩展之间可互依但必须显式声明 + 循环依赖检测；④ 🟩底座不依赖任何扩展模组；⑤ plug-in 绝对不能 import/引用/调用任何 module-addon 代码。

#### 4.7.4 注册表隔离（独立命名空间）

主程序核心注册表 `registry.py` 保持不变（注册 `bkt.*`/`state.*`/`io.*`/`res.*`/`cache.*`）。每个 module-addon 在自己的 `registry_namespace` 下注册接口（如 `pbp.grey_box.run`、`pbp.llm.analyze`、`pbp.python_runtime.exec`），**默认不跨模组共享**，避免函数名冲突；跨模组调用必须显式引用目标命名空间。plug-in **不进入任何注册表**。

#### 4.7.5 版本隔离（版本不匹配拒绝加载）

加载器（`plugin_loader.py`）在加载前做版本校验：① manifest `compat_app` 兼容主程序版本约束；② 模组声明的 plug-in/模组依赖在插件目录中**存在**；③ 依赖**版本区间**满足（`>=, <=, >, <, ==`，逗号分隔）；④ 角色校验（被依赖的 module-addon 必须是 `extension`，底座不能被其他模组依赖）。**任一不满足 → 直接拒绝加载该模组**（不影响其他不依赖它的模组），plug-in 版本不匹配则其上层模组也不加载。

#### 4.7.6 热插拔约束

- **🟩底座：不支持热插拔**。必须在**启动时一次性加载**，且满足：无运行期状态变更、不持有长连接/子进程/文件锁之外的运行态假设；运行中禁用会导致子进程崩溃（详见 8.6c 红线）。
- **🟢扩展：支持热插拔**。运行时可随时启停，卸载时先反查"是否还被其他已启用模组依赖"，有则拦截；无则卸载其注册表，并检查其依赖的 plug-in 引用计数是否归零——归零则自动卸载该 plug-in。
- **plug-in：无启停概念**，生命周期完全由上层模组的引用计数决定（无模组依赖则不加载；最后一个依赖模组禁用则自动卸载）。

#### 4.7.7 状态持久化（module_states.json）

仅 **🟢扩展模组** 的启停状态需要持久化（🟩底座永远强制启用、plug-in 随上层，均不入持久化文件）。

- 文件：`bkt_app/module_states.json`（与 `app.py` 同目录，首次启动自动生成）。
- 内容：仅 `plugin_id ↔ 布尔`，**不含任何学生数据/作答记录/硬件信息**（不受隐私闸门约束）。
- 读写：启动时读取并据此恢复各扩展模组启停；用户在面板启停后**立即原子写入**（先写临时文件再 rename，防写一半损坏）。
- 容错：文件损坏（JSON 解析失败）→ 回退默认（所有扩展模组启用）、坏文件备份为 `module_states.json.bak`、重新生成默认配置，绝不因此启动失败。
- 新安装的扩展模组（配置中无记录）默认启用并写入配置。

#### 4.7.8 双层加载器组成（plugin_loader.py）

在 v2.1.0 `plugin_scanner.py` 之上升级（scanner 的签名/完整性/未知文件等自检保留，部分职责移交 loader）：`ModuleAddonLoader`（含 `FoundationLoader` 强制加载底座、`ExtensionLoader` 启停扩展）+ `PluginLibraryLoader`（plug-in 按需加载/引用计数卸载）+ `DependencyResolver`（版本校验/循环依赖/拓扑排序/被依赖拦截）+ `RegistryIsolator`（独立命名空间）+ `StatePersistence`（读写 module_states.json）+ `PluginManifestV220`（解析 manifest v2.2.0 新增的 `plugin_type`/`module_category` 字段）。加载位置：同时扫描 `bkt_app/` 内部与同级目录的 `module-addons/` 与 `plugin-libraries/`；兼容 v2.2.0 旧 `module-addons/` 目录名，且 plug-in 即便误放进 `module-addons/` 也按 `manifest.plugin_type` 正确分类。

---

## 五、核心算法

### 5.1 组块独立 BKT

每个知识组块（如「导体识别」「电路连通」）**独立拥有一套参数** `PL0`（初始掌握概率）、`Pt`（学习转移概率）、`Pg`（猜对率）、`Ps`（失误率），按组块分别拟合，避免不同知识点互相污染。

### 5.2 掌握概率递推（`bkt_core.predict_skill`）

对每名学生按答题顺序依次执行：

```
① 预测：p_pred = p_known
② 学习：p_known = p_known + (1 − p_known) · Pt
③ 观测更新：
     答对：p_known = p_known·(1−Ps) / [p_known·(1−Ps) + (1−p_known)·Pg]
     答错：p_known = p_known·Ps    / [p_known·Ps      + (1−p_known)·(1−Pg)]
```

### 5.3 EM 参数拟合（`bkt_core.fit_skill`）

标准 **forward–backward EM**，非恒等不动点：

- E 步：`_forward` / `_backward` 计算每步的后验掌握概率；
- M 步：由后验统计更新 `PL0 / Pt / Pg / Ps`，迭代至 `tol=1e-5` 或 `max_iter=100`。

> **历史坑位**：初版实现的 `pT` 更新式 `Σ(pL_t1−pL_t)/Σ(1−pL_t)` 中，分子恒等于 `(1−pL_t)·pT`，导致新值恒等于旧值——EM 形同未拟合。现版本已替换为标准前向后向 EM。勾选「冻结参数」则跳过拟合，直接用输入值推理，便于对比"初始值 vs 拟合值"。

### 5.3b 内核缺陷修复标注（v2.4.1）：全对/全错退化（参数不可辨识）

> 🔴 **KERNEL DEFECT-FIX NOTICE — v2.4.1（显著缺陷告知，请勿删除）**
> 这是冻结内核 `bkt_core.py` / `bkt-core.js` 自 v1 定型以来**极少数经明确授权的修改之一**，任何后续版本不得静默回退。

**① 现象**：某组块（知识点）的全部作答都是“错”（0）时，旧版默认（不勾选「冻结参数」，即先做 EM 自动拟合）会把该组块最终掌握概率误判为“已掌握”——实测**单生 8 项全错 → P=0.7242（72.4 分，等级“良好”）**，与教学直觉相反；该问题与班级人数无关（1～80 人全错均复现）。全对数据则能正确趋近 1.0。

**② 根因（参数不可辨识 / parameter identifiability）**：全错（或全对）数据没有任何“对/错”变化，EM 无法区分“学生未掌握”与“学生已掌握但每次都失误（slip）”。旧版 EM 把 `P(guess)` 与 `P(slip)` 的上限都放到 `0.60`（过松），于是 EM 收敛到一个似然更高但教学荒谬的退化解：`PL0≈0.01, Pt≈0.377, Pg≈0.005, Ps=0.60`（“很快学会 + 之后每次都失误”），后验掌握度不降反升。

**③ 修复 A —— 内核收紧边界 + 退化兜底（Python 与 JS 双引擎同步）**：
1. 收紧 EM 参数边界（`bkt_core.py` 新增 `GUESS_HI=0.30 / SLIP_HI=0.10 / LEARN_HI=0.60`，JS 镜像 `bkt-core.js` 同步）：猜测率上限 0.30、失误率上限 0.10（Baker / Corbett / Aleven 等 BKT 文献的标准约束），学习率上限保持 0.60；`PL0` 仍 [0.01,0.99]。
2. 新增全对/全错零信息退化检测：`_degenerate_check()`（JS 端 `degenerateCheck()`）识别某组块全部为 0 / 全部为 1，命中则**跳过 EM、直接沿用初始参数**（`iterations=0`），并在结果 `params[组块]` 中写 `degenerate: "all_wrong" | "all_correct"`（正常为 `null`）。

**④ 修复 B —— 客户端消费标记与告警**：`app.py` 的 `/api/run` 与前端 `kt-log.js` 的 `build()` 读取 `degenerate` 标记，在 FakeShell 输出区打印**橙色中英双语告警**（`退化数据保护 / Degenerate-data guard`）；同时对非基线内核再做一道 `Ps>0.30` 的安全网（`内核拟合保护 / Core fit guard`），防止异常高失误率回流。文案键在 `i18n.py` 与 `kt-log.js` 中保持中英一致。

**⑤ 修复后实测（双引擎一致，diff=0）**：

| 输入数据 | 修复前（旧边界） | 修复后（v2.4.1） |
|---|---|---|
| 8 项全错（1 人 / 80 人） | 0.7242 · 良好 ❌ | **0.0252 · 2.5 分 · 不及格** ✅ |
| 8 项全对 | 1.0000 · 优秀 | 1.0000 · 优秀（保持） ✅ |
| 混合（有对有错）80 人 | 正常 EM | 正常 EM（种子 7 均值≈0.873，拟合更严谨） |
| 勾选「冻结参数」 | 0.0252 · 不及格（本就正确） | 0.0252 · 不及格（不变） |

**⑥ 影响面与兼容性**：
- 默认四参数 `PL0=0.30 / Pt=0.15 / Pg=0.20 / Ps=0.10` 与递推公式（先预测 → 学习 → 观测更新）**未改动**。
- 仅作用于“自动 EM 拟合”的参数边界与退化数据；混合班级数据结果可能与旧版有细微差异，方向是更严谨、更符合 BKT 文献。
- 单人、极端样本或不希望自动拟合时，建议勾选「**冻结参数**」（`freeze=true`）直接用输入值推理。
- Python 基准引擎（`bkt_core.py`，端口 5001）与前端 JS 引擎（`bkt-core.js`，主线程/WebWorker）均已同步，回归工具包 19 号“双引擎一致性”约束继续成立。

> **English summary**: In v2.4.1 the BKT kernel was fixed for the parameter-identifiability degeneracy. All-wrong (or all-correct) data carries no information, and the old loose EM bounds (guess/slip ≤ 0.60) let EM explain all-wrong answers as “mastered but always slipping”, wrongly rating an all-wrong student 0.7242 (Good). Fix A tightens the EM bounds to guess ≤ 0.30 / slip ≤ 0.10 (Baker/Corbett/Aleven) and skips EM on all-same blocks, tagging the result with `degenerate`; Fix B emits a bilingual warning in the console and adds a Ps>0.30 safety net. After the fix all-wrong → 0.0252 (Fail), all-correct → 1.0 (Excellent), mixed data fits normally, and the Python and JS engines stay identical.

---

### 5.4 统计与预警

- **加权平均数**：`Σ(wᵢ·pᵢ) / Σwᵢ`，权重按组块可调，全 0 时退化为普通平均；
- **编组方差**：组内每人加权均值后求总体方差 `σ² = Σ(xⱼ−μ)²/N`；
- **三档预警**（阈值可调，默认）：正常 ≥0.75 ＞ 黄色 ≥0.65 ＞ 橙色 ≥0.55 ＞ 红色；
- **扇形图四档等级**（独立阈值，默认 0.80 / 0.60 / 0.40），可勾选「跟随预警设置」自动取用预警阈值并置灰锁定。

---

## 六、数据模型

### 6.1 运行请求 `payload`（前端 → /api/run）

```json
{
  "nStudents": 80, "freeze": false,
  "modules": [{"name": "导体识别", "items": 8,
               "params": {"PL0":0.30,"Pt":0.15,"Pg":0.20,"Ps":0.10},
               "rows": {"S01": [0,1,null,1,0,1,1,1]}}],
  "skillWeights": {"导体识别": 1},
  "groups": [{"name":"G1","members":["S01","S02"],"weights":{}}],
  "charts": [{"name":"图1","type":"bar","module":"导体识别",
              "source":"group","group":"G1","passLine":0.6,
              "sort":"id","followWarn":false,
              "grades":{"excellent":0.80,"good":0.60,"pass":0.40}}],
  "warn": {"on": true, "yellow":0.75, "orange":0.65, "red":0.55},
  "lang": "zh"
}
```

> `null` 表示**已擦除**的格子：运行时按 0 参与计算，但配置文件中以 `.` 编码保留，导入后仍是擦除态——不会退化成真实的 0。

### 6.2 配置表（JSON，格式版本 3 / CSV 格式版本 1）

按 `student_count → modules(数量/名称/项数/参数) → rows → freeze` 顺序记录，另含 `skill_weights / groups / charts / warn / grades / lang`。

**导入校验**：一次报出全部问题，每条给出**字段路径 + 错误类型**（文件类型错误 / 格式错误 / 数据类型错误 / 数值范围错误 / 一致性错误），例：`charts[0].type 格式错误`、`modules[0].rows.S02 数据类型错误`。非致命问题作为「一致性提示」不阻断导入。

---

## 七、版本演化关键节点摘要

（依据：版本演化分析报告五阶段时间线 + v120-v123 增量分析。目录版本号 v4/v12 不存在。）

### 7.1 迭代阶段

| 阶段 | 版本 | 主线 | 关键产出 |
|---|---|---|---|
| ① 评价扩展 | v2→v6 | 从"能算"到"能评" | 个人/编组统计（v2）→ 配置持久化（v3）→ JSON 配置（v5）→ 三档预警 + Chart.js 图表（v6） |
| ② 工程化 | v7→v9 | 从"能用"到"能发布" | 前端悬空引用修复（v7）→ 全栈中英 i18n + 许可 + 启动器（v8）→ 启动前自检 pretest（v9） |
| ③ 体验打磨 | v10→v13 | 修 bug + 加图表 | 许可接受机制（v10）→ 点击穿透/动画修复（v11）→ rank 学生排序条形图（v13） |
| ④ **架构基建** | **v100（v1.0.0）** | **重构分层** | 注册表 + 状态隔离 + 资源监视 + 结构自检 + 隐私闸门 |
| ⑤ 配置细化 | v110→v112 | 阈值细化 + 导出增强 | 全局 grades（v110）→ 逐图表 grades（v111）→ follow_warn 联动（v112） |
| ⑥ **矢量图表化** | **v120→v123** | **引擎换代 + 真矢量 + 交互 + 定版** | Chart.js→D3（v120）、渲染布局与 PDF 精度（v121）、单击交互与导出净化（v122）、PDF 测试版声明与定版（v123） |
| ⑦ **许可协议更新** | **v124（v1.2.4）** | 合规补全 + 版本统一 | 中英双语分层开源授权协议；六模块版本号统一 |
| ⑧ **许可协议修订** | **v125（v1.2.5）** | 修复用户反馈 4 点 | 双语同屏、编号不重复、倒计时 10 秒、链接分两行 |
| ⑨ **快照缓存 / 导出管理** | **v130（v1.3.0）** | 新增缓存层 | `cache.py` 9 接口 + `cache/`/`exports/` + 崩溃恢复 + 导出归档 |
| ⑩ **四 bug 修复** | **v131（v1.3.1）** | 修复 v1.3.0 前端四缺陷 | 手动保存返回值、系统保存对话框、确认弹窗 onCancel、快照展开收起 |
| ⑪ **迭代精简** | **v132（v1.3.2）** | 精简 v1.3.1 两项 | 删除导出文件列表/重命名控件（后端归档保留）、快照统一「全部展开/全部收起」按钮 |
| ⑫ **收起语义修正** | **v133（v1.3.3）** | 修正 v1.3.2 语义 | 收起=整条快照（含名称/图标）折叠隐藏，非仅隐藏操作按钮 |

### 7.2 v100（v1.0.0）架构重构：改动目的与影响（重点）

v100 确立的分层架构（注册表/状态/资源/自检/隐私）在 v120-v123 中**保持原样**：Python 后端除版本号外零改动。因此 v100 的意义仍是"架构分水岭"，v120-v123 的意义是"前端工程化第二曲线"。

| 改动 | 内容 | 目的 |
|---|---|---|
| 新增 `registry.py` | 函数注册表；上层一律 `REG.call` | 统一入口，禁止裸调 |
| 新增 `state.py` | 默认数据迁入 + 深拷贝只读 | 状态集中管理 |
| 新增 `resmon.py` | 硬件/资源采集层 | 资源监视独立成层 |
| 新增 `selftest.py` | 结构自检 + AST 纯度检查 | 架构约束可执行化 |
| `config_io.py` 隐私闸门 | `sanitize_snapshot`/`assert_no_hardware` | 硬件数据不落盘 |

### 7.3 v120-v123（v1.2.x）矢量图表化与定版（本阶段重点）

**v120（v1.2.0）—— 图表引擎换代 + 真矢量导出**
- **目的**：v1.1.2 的"SVG/PDF 位图封装"不能满足学术插图需求（文字不可编辑），换用 D3.js v7 原生 SVG 方案。
- **改动**：删除 Chart.js（chart.umd.js 205KB）；新增 `d3.min.js`（279KB）、`d3charts.js`（spec 中间层 + 原生 SVG 渲染）、`vexport.js`（SVG 序列化 + PDF 原生操作符 + PNG 2x）；app.js -10.6KB（+159/-468 行）；selftest 静态清单与前端标记同步。
- **影响**：图表从位图（canvas）变为真矢量（SVG 图元），导出可直接在 Illustrator 编辑；spec 中间层保证"屏显 = SVG 导出 = PDF 导出"三者一致。

**v121（v1.2.1）—— 渲染布局与 PDF 精度修复**
- 分层裁剪重构（坐标轴/刻度/图例不受裁剪）、图例自动换行、X 轴刻度斜排、参考线贯穿绘图区 + 右端标注；
- vexport 增加 `textWidth()`（CJK 全角 1.0em）修复"导出后中文图表名称错位"、`parseDy()` 修正 PDF 文本 y 定位。

**v122（v1.2.2）—— 单击交互 + 导出净化**
- Y 轴刻度每 0.1 一条（消浮点尾数）；参考线文字移入浮层（保持矢量图元干净）；
- **单击交互体系**：点列/扇区 → 常驻浮层显示学生明细（降序）+ 高亮放大；点空白/页面其他处收起；专为教师触摸屏场景设计；
- `prepareForExport()` 导出净化：移除透明命中区、还原高亮几何。

**v123（v1.2.3）—— PDF 测试版声明 + 项目定版**
- **改动极小**：仅 4 个文件与 v122 不同——`app.py`/`config_io.py` 版本号 1.2.2→1.2.3；`static/i18n.js` 与 `static/index.html` 的导出格式提示文案新增 **"PDF导出为测试版，可能出现显示问题，暂不支持PDF汉字导出"**（中英双语）。
- **影响**：把 v1.2.0 以来一直存在的"PDF 中文不支持"从隐性限制变成**显式声明**；`bkt_core.py` 哈希仍 SAME（算法冻结延续）；无新路由、新接口。

### 7.3b v2.0.0（v2.0.0）前端核心架构革新：改动目的与影响（重点）

**改动目的**：根治六大历史顽疾——前端代码耦合严重、算法调用无校验、运行容错差、不支持多算法扩展、低配设备适配差、主包臃肿肥大。**不做 UI 重构、不新增业务功能**。

| 能力 | 落点 | 影响 |
|---|---|---|
| 算法元数据注册表 KTR | `kt-registry.js` | 彻底摒弃全局裸调用；未注册算法禁止调度；支持 BKT/DKT 多算法热插拔 |
| 算法调用前置校验 KTV | `kt-validator.js` | 入参/结果合法性标准化拦截（错误码 `KT_VALIDATION_*`），不静默报错、不崩页面 |
| 模块化独立沙箱 KTS | `kt-scheduler.js` + `kt-worker.js` | WebWorker 独立 Chunk 懒加载 → **主包瘦身**；双模式高低配自适应；超时 30s 降级、闲置 60s 销毁 |
| module-addons 生态 | `envprobe.py` + 外挂模组 | Python 3.12 严格基线 + 官方便携模组，终结环境杂乱/版本参差/结果不可复现 |
| 双引擎一致性 | bkt-core.js vs bkt_core.py | **diff=0**（容差 1e-6），前端计算结果与 Python 基准完全一致 |

**影响**：① 主应用不再包含任何算法源码/校验/调度逻辑以外的重型逻辑，UI 渲染、交互、文件 IO、配置存储、日志管理职责清晰；② 后续新增/修改/删除算法仅改动沙箱模块（`static/kt/`），主应用零变更；③ 非标 Python 版本被拒绝参与计算（原宽松兼容 → 严格基线）。

### 7.4 其他值得记住的演化事实

- **bkt_core 连续 17+ 个版本零改动**（v1→v1.2.3 哈希可证）。
- **后端 API 面长期稳定**：v1.0.0 后无新增路由；v1.1.2→v1.2.3 仍为 12 路由 / 14 接口。
- **前端迭代重心转移**：v1-v1.1.2 前端在 app.js 单文件内膨胀（11.7KB→89.2KB）；v1.2.0 起拆出 d3charts.js/vexport.js，app.js 回落至 79KB；v1.3.0/v1.3.1 因快照/导出管理逻辑再增至 94KB，v1.3.2 删除导出文件列表/重命名后回落至 91KB——模块化缓解了图表/导出膨胀，但交互主逻辑仍在单文件。
- **README 严重滞后**：v1.1.2 到 v1.2.3 完全未更新（哈希相同），v1.2.x 新功能全部未写入文档。

---

## 八、约束规则（架构红线）—— ⚠️ 最重要章节

以下规则是**硬性约定**，违反会让程序无法通过自检、或破坏项目根基。全部有源码/报告证据。

### 8.1 三条铁律（`registry.py` 文件头）

1. 对外接口必须注册进注册表，**禁止上层裸调用**底层全局函数；
2. 注册进表的计算函数必须是**纯函数**——输入全走参数、输出全靠 `return`、绝不读写全局状态；
3. 全局可变状态**只存在于 `state.py`**，对外一律返回**深拷贝**。

### 8.2 算法红线（最高优先级）

1. **禁止修改 `bkt_core.py` 的算法逻辑**（`fit_skill`/`predict_skill`/`prob_to_grade`/`run_bkt` 及四参数语义）。算法自 v1 冻结（16+ 版本哈希可证），任何"改进算法"都应另起新模块。
2. **禁止在 `bkt_core.py` 中新增模块级可变全局**（如模块级 `list/dict/set` 且名字含 `SEQ/DATA/STATE/PARAM/GLOBAL` 的大写常量）。`selftest._check_purity()` 会用 AST 扫描并拦截。
3. **禁止在 `bkt_core.py` 内直接 import 或读写 `state.py` 的全局**：计算所需默认数据必须由**调用方取出后作为参数传入**（`state.py` 文档字符串原文）。

### 8.3 调用红线

4. **禁止在 `app.py`（及任何上层）裸调底层函数**（如 `bkt_core.compute_stats(...)`、`config_io.build_config_text(...)`）。唯一合法方式：`REG.call("接口名", ...)`。`app.py` 中 `import bkt_core as bc` 仅用于触发注册。
5. **禁止在注册表中重复注册同名接口**：`registry.register` 遇到重名直接抛 `ValueError`。
6. **前端禁止直接修改 BKT 内部状态**：前端只能通过 HTTP API 提交 payload 拿结果；资源监视数据只进 DOM、不写前端 state、不进配置表。

### 8.4 状态红线

7. **全局状态只能由 `state.py` 持有**（唯一状态归属地）。取默认数据一律用 `state.defaults`（返回深拷贝）。
8. **禁止通过快照反向修改状态**：`state.py` 的 `_ReadOnlyView` 会把写入操作抛 `TypeError`。

### 8.5 隐私红线

9. **禁止把硬件/资源监视数据写入配置表或导出文件**：`config_io` 落盘前强制 `sanitize_snapshot()` 剔除 `cpu/gpu/vram/memory/platform/serial` 等键；`assert_no_hardware()` 兜底。

### 8.6 启动红线

10. **pretest 未放行（退出码 ≠ 0）时禁止启动主程序**：`run.bat` 与 `launcher.pyw` 都以 pretest 退出码为闸门。
11. **禁止绕过 selftest 结构自检**：`pretest.run_checks()` 最先执行 `structure_check()`，文件缺失/语法错误/接口未注册/前端关键节点缺失都会被拦截。

### 8.6b V2.1.0 算法引擎红线（新增）

1. **未注册算法禁止调度**：所有知识追踪算法（BKT 及后续 DKT 等）必须经 `kt-algorithms.js`（或未来扩展文件）注册进 KTR 后方可被 `KTS.dispatch` 调度；上层 UI / 业务逻辑**禁止直接调用** bkt-core.js 底层原始函数（防绕过校验）。
2. **前端禁止直接修改 BKT 内部状态**：算法内部状态、迭代变量完全私有化，不挂载全局、不对外暴露；bkt-core.js 为纯函数模块（无模块级可变全局、不碰 DOM）。
3. **校验失败不得静默**：KTV 校验失败统一抛标准化错误码（`KT_VALIDATION_*`），前端友好弹窗提示；禁止静默报错、禁止污染计算结果、禁止页面崩溃；异常日志完整留存。
4. **Python 环境严格基线**：所有算法计算仅允许「官方基线本机 Python 3.12.x + amd64」或「module-addons 可信模组」；**禁止非标版本参与计算**（拒绝宽松兼容）。`/api/env_probe` 判定，模块化兜底。
5. **沙箱不碰 UI/文件**：WebWorker 沙箱仅负责计算、校验、状态迭代，不操作 DOM、不处理 UI、不读写文件；仅传递标准化纯净结构化数据（禁止函数/DOM/循环引用）。
6. **模组版本契约**：module-addons 每次更新必须升级 manifest `module_version`，主应用严格校验，防新旧模组混用；便携 Python 仅用于基准回归，不修改系统 PATH、不写注册表。
7. **双引擎一致性红线**：bkt_core.py / bkt-core.js 均为冻结算法区（见 8.2）；若修改任一侧，必须重跑回归工具包 19 号双引擎一致性测试（diff=0）。

### 8.6c V2.3.0 双层插件体系红线（新增）

1. **插件依赖方向红线（最高优先级）**：依赖方向只能是 **module-addon → plug-in**（上层引用下层）。**plug-in 绝对禁止 import / 引用 / 调用任何 module-addon**（加载器做 manifest 级检查；AST 级反向引用扫描为 v2.3.1 增强项，当前靠开发者自律 + 代码审查兜底）。plug-in 的 manifest **禁止出现 `dependencies` 字段**（出现即拒绝加载），plug-in 之间禁止互相引用，plug-in 是依赖图叶子节点。
2. **底座模组强制启用红线**：`module_category="foundation"` 的底座模组**永远强制启用**——勾选框锁灰色勾选态、提示"系统基础运算底座，不可禁用"；**不受 `module_states.json` 控制**（即使配置中标记为 false，启动后仍强制启用并记日志"底座模组配置被忽略"）；**启动时一次性绑定，运行期间禁止禁用/替换/卸载**（否则正在执行的子进程会崩溃、运算环境不一致）。`can_disable` 对底座强制为 false（加载器覆盖 manifest）。
3. **状态持久化红线**：**只有 `extension` 类模组的启停状态需要持久化**（写入 `module_states.json`）；底座模组与 plug-in 不入持久化文件。`module_states.json` **仅存 plugin_id↔布尔**，禁止写入任何学生数据/作答记录/硬件型号等敏感信息；写入必须原子（临时文件 + rename）；文件损坏时必须容错回退默认（所有扩展启用）并备份 `.bak`，绝不因此崩溃或拒绝启动。
4. **plug-in 用户不可见红线**：模组管理面板**只显示 module-addon**（🟩/🟢），绝不显示 plug-in；plug-in **没有启用/禁用开关**，其生命周期完全由上层模组的引用计数决定。
5. **注册表隔离红线**：每个 module-addon 必须声明独立 `registry_namespace`（未声明拒绝加载），跨模组调用必须显式引用目标命名空间；plug-in 不进入任何注册表。
6. **不破坏双进程隔离红线**：双层插件加载**只发生在主客户端侧**；插件加载器、模组、plug-in **一律不得** import/调用/拷贝 BKT 内核（`bkt_core_server.py`/`bkt_core.py`）代码，计算仍只能经客户端 HTTP API 走 5001 内核——v2.2.0 双进程架构隔离与客户端闭源资格不受本体系影响（见《架构隔离合规性确认报告》v2.3.0）。

### 8.7 维护纪律（v1.2.0 起新增/强化）

12. **改前端（尤其是 `app.js` / `d3charts.js` / `vexport.js`）要极度谨慎**：三者均为 JS 单文件、维护者不熟悉 JS。改动后必须手动验证：四个弹窗、双标签页、图表渲染、单击交互浮层、三种格式导出；并确认 `selftest.FRONTEND_MARKERS` 中 `D3Charts.buildSpec`、`VExport` 等标记没有被改掉。
13. **新增图表类型必须在 d3charts.js 走 spec 中间层**：先扩展 `buildSpec` 产出 spec（坐标/系列/刻度），再在 `render` 增加对应渲染分支——不要让 app.js 直接拼 SVG。
14. **导出功能必须经 `VExport` 与 `prepareForExport` 净化**：不要绕过净化直接序列化（会把透明命中区和高亮几何带进交付文件）。
15. **新增接口必须同步更新 `selftest.REQUIRED_INTERFACES`**（目前 10 项）；新增前端文件必须同步更新 `STATIC_FILES` 与 `FRONTEND_MARKERS`。
16. **文档与代码不一致时，一律以代码为准**（README 存在系统性滞后与版本号错位，见 9.1）。

---

## 九、已知历史缺陷与技术债务

（如实记录，不美化；每条都有证据来源。N 前缀为 v1.2.x 新增。）

| # | 缺陷/债务 | 说明 | 证据 |
|---|---|---|---|
| 9.1 | **README 严重滞后**：v1.1.2 到 v1.2.3 完全未更新 | v1.2.x 的引擎换代/真矢量导出/单击交互/PDF 测试版声明**全部未写入 README**（README 哈希与 v1.1.2 完全相同），同时历史版本号错位仍存在（v6 标 v3/v4/v5；v13 标 v12）。**文档只能作辅助，以代码为准**。 | v120-v123 增量分析 + 早期/后期报告 |
| 9.2 | **v2 README 完全未更新** | v2 的 README 与 v1 同尺寸（2942B），代码变了文档没动。 | 早期分析报告 §0 |
| 9.3 | **app.js 单文件仍偏大（91KB）** | v1.2.0 拆出图表（d3charts.js）与导出（vexport.js）后已从 89KB 回落，v1.3.0/v1.3.1 因快照/导出管理逻辑再增长，v1.3.2 移除导出文件列表/重命名后回落至 91KB；相对 v1 的 11.7KB 约 8 倍。 | 体积表 |
| 9.4 | **pretest 装饰性依赖可能误阻断启动** | pretest 检查 scipy/pandas/sklearn/pyBKT，但主程序实际只 import flask+numpy。用户未装这些库时会被拦截，尽管它们不是运行必需。 | pretest.py CHECKS；app.py import 清单 |
| 9.5 | **config_io.py 体积偏大（57.6KB）** | 等级阈值"全局→逐图表→follow_warn"三级细化的序列化与校验逻辑共处一文件。 | 后期分析报告 §b-3 |
| 9.6 | **PDF 导出中文被替换为「·」/ 不支持**（v1.2.0 引入，v1.2.3 显式声明） | vexport.js `winansi()` 只放行 WinAnsi（≤0xFF），全部中文以中点替代。v1.2.3 起导出弹窗文案明确"PDF 导出为测试版，暂不支持 PDF 汉字导出"。需要中文 PDF 时请用 SVG 或 PNG。 | `vexport.js` L181-192；v123 文案 |
| 9.7 | **版本号分裂**（v1.2.0 后加剧） | `registry.py`/`state.py`/`resmon.py`/`selftest.py` 的 `__version__` 停在 **1.1.0**，而 `app.py`/`config_io.py` 已是 **1.2.3**；v1.0.0 的"四模块同步"约定只同步了一次。 | 各文件 `__version__` 实测 |
| 9.8 | **版本号不连续** | 目录版本号 v1→…→v13→v100→v110→v111→v112→v120→v121→v122→v123，缺 v4/v12/v113-v119；v1.0.0 起语义化版本与目录编号并存。 | 目录清单 |
| 9.9 | **bkt_core.py 头部注释引用不存在的历史文件** | 文件头注释提到"相对 bkt_first_run.py"，但项目目录中不存在该文件。 | bkt_core.py 头部注释 |
| 9.10 | **selftest 只查结构不做功能断言** | 能拦截"文件缺失/语法/分层/标记"，但无法发现"算法结果算错"或"图表画错"这类逻辑回归。**缓解**：回归工具包已补齐行为级断言（见第十三章）。 | selftest.py；回归工具包实测 |
| 9.11 | **快照备份上限 15 份、cache/ 非手工编辑对象** | v1.3.0 设计：滚动备份超 15 份自动删最旧（防磁盘膨胀）；`cache/` 内文件由程序自动维护，手工改动可能导致恢复失败——正式存档用 `exports/` 导出。 | cache.py 常量 |
| 9.12 | **exports/ 不再有 UI 入口**（v1.3.2） | 移除「导出文件」列表/重命名控件后，用户无法在界面内浏览归档文件；归档仍自动写入 `exports/`（`bkt_config_时间戳.json/.csv`），需自行到程序目录查看。属 v1.3.2 有意的精简（导出已走系统保存对话框），非缺陷。 | v1.3.2 变更明细 |

**关键约束与已知限制速查**（v1.2.3）：

| 项 | 说明 |
|:---|:---|
| **PDF 汉字** | PDF 内置 Times 标准字体无中文字形，导出时自动切英文标签（测试版）；需中文请用 **SVG** |
| **GPU 使用率** | 核显（如 HD Graphics）无通用占用率接口，显示「不支持获取」而非报错；独显正常 |
| **psutil** | 可选依赖，缺失时回退系统原生接口，功能一致、精度略差 |
| **隐私** | 硬件型号/资源数据**只进 DOM**，落盘前经 `sanitize_snapshot()` 剔除，永不写入配置 |
| **.bat 编码** | 全部纯 ASCII——中文在 GBK 代码页下会被撕碎导致命令解析失败 |
| **离线** | D3、字体、图标全部本地内置，学校断网/封锁外网亦可运行 |

---

## 十、环境部署与启动流程

### 10.1 环境要求

| 项 | 要求 |
|---|---|
| 操作系统 | Windows（资源监视深度依赖注册表/wmic；非 Windows 会自动降级，但未充分测试）【待核对：项目未声明跨平台支持，代码含 posix 回退路径，但主要在 Windows 开发】 |
| Python | **3.12.x**（其他版本 pretest 给警告但不硬拦截；`run.bat` 优先 `py -3.12`） |
| 依赖（必需） | `flask`、`numpy>=1.26` |
| 依赖（装饰性） | `scipy>=1.11`、`pandas>=2.0`、`scikit-learn>=1.3`、`pyBKT`（主程序不用，但 pretest 检查，缺失会拦截启动——已知缺陷见 9.4） |
| 浏览器 | 支持 HTML5（SVG/canvas/localStorage/fetch）的现代浏览器（Edge/Chrome 优先，pretest 用 `--app` 模式打开） |

### 10.2 从零搭建步骤（cmd）

```cmd
:: 1. 安装 Python 3.12（安装时勾选 "Add Python to PATH"）

:: 2. 安装依赖（学校网络装不上时加清华源）
py -3.12 -m pip install flask numpy
::   备用：py -3.12 -m pip install flask numpy -i https://pypi.tuna.tsinghua.edu.cn/simple

:: 3. 若需通过 pretest 完整自检（含装饰性检查项），再装：
py -3.12 -m pip install scipy pandas scikit-learn pyBKT
```

### 10.3 启动方式

| 方式 | 命令 | 说明 |
|---|---|---|
| 方式 1（推荐） | 双击 `run.bat` | 自动走 pretest 自检 → 通过后启动 app.py → 浏览器打开 `http://127.0.0.1:5000` |
| 方式 2 | `py -3.12 app.py` | 跳过 pretest，直接启动（1 秒后自动开浏览器） |
| 方式 3 | 双击 `launcher.pyw` 或打包后的 exe | 无黑窗后台启动 + 小控制窗（打开界面/停止服务） |

- **启动片头（v2.4.1）**：三种入口在 Pre-test 自检窗之前都先播放约 6.5 秒无边框品牌动画（`splash/`，BKT V2.0 + Eternal Sofia V1.0 两场景，15fps + 异步启动音），ESC/点击立即跳过、播完自动关闭；`start_all.py` 中片头与内核子进程初始化并行。启动器播完后设置 `PBP_SPLASH_SHOWN=1`，pretest 子进程不再重复播放。片头失败一律静默跳过，不影响启动。
- 停止服务：关闭黑色命令行窗口（app.py 的运行窗口）或点启动器控制窗的"停止服务"。
- **端口**：主服务固定 `127.0.0.1:5000`；pretest 临时服务从 `5055` 起找空端口。

### 10.4 打包 exe（可选）

```cmd
:: 在 bkt_app 目录下
build.bat
:: 产物：dist\PolarBluePanther_BKT.exe
:: 使用：把 exe 复制到 app.py 同目录再双击
```

- 注意：**只打包启动器**（几 MB），Flask/NumPy 仍用本机 Python 3.12 环境，目标机器也需装好 Python 与依赖（README 原文）。
- **v2.4.1 起片头随 exe 内嵌**：`build.bat` 已加 `--hidden-import winsound --add-data splash;splash`，exe 体积约增加 14MB（98 帧 PNG）。片头播放器是动态加载的 data 文件，PyInstaller 静态分析扫不到它内部的 import，故播放器只允许依赖 `os/sys/tkinter/winsound`（曾因 `import glob` 在冻结环境报 `ModuleNotFoundError`，已改用 `os.listdir`）；新增任何依赖必须在 `build.bat` 同步 `--hidden-import`。
- 磁盘 `splash/` 目录优先于内嵌素材，二者都在 `plugin_scanner.APP_CORE_DIRS` 白名单内，不会被 Pre-test 列为未知文件。

---

## 十一、故障定位简易指南（精简急救）

> 原则：**按现象定位模块，不要乱动文件**。下文"不要碰"的文件均为证据明确的高风险区。

### 11.1 按现象速查表

| 现象 | 大概率问题模块 | 建议动作 | 哪些文件不要碰 |
|---|---|---|---|
| **Python 后端报错**（启动失败/接口 500） | `pretest.py` 拦截（缺库/Python 版本）→ 或 `app.py` 路由异常 | 看黑窗或自检页的报错；缺依赖就 `pip install flask numpy`；接口报错看返回的 `trace` 字段 | 不要动 `bkt_core.py`（算法区） |
| **BKT 计算结果异常**（概率离谱/等级错乱） | 输入数据或配置导入问题（`config_io.py` 校验/`state.py` 默认值）；**算法本身几乎不可能错**（16+ 版冻结） | 检查前端 0/1 数据是否被误改、导入的配置表是否符合 schema；用"重置"恢复默认 | 不要改 `bkt_core.py` 的 EM/递推 |
| **网页打不开** | 端口 5000 被占用 / Python 未装 / 静态文件缺失 | `tasklist` 查占用进程；确认装了 Python 3.12；`selftest` 会提示缺失的 `static/` 文件 | 不要动 `static/d3.min.js`（第三方库） |
| **图表绘制失败**（白屏/无图/报错） | `static/d3charts.js` 或 `d3.min.js` 缺失/被改坏；图表配置引用已删模块/编组 | 先点"⟳ 强制刷新"（`forceRefreshCharts`）；检查 `selftest.FRONTEND_MARKERS` 中 `D3Charts.buildSpec` 等标记是否还在 | **`d3charts.js`/`app.js` 是 JS，维护者不熟悉，尽量少改动** |
| **单击图表无明细浮层 / 高亮异常** | `d3charts.js` 的单击交互（`addHitColumns`/`bindBackdropClear`/`_pin`）被改坏；或浏览器版本过旧 | 确认在图表标签页且图表已渲染；换 Edge/Chrome 新版 | 不要动 `d3charts.js` 交互段 |
| **导出 PNG/SVG/PDF 异常** | `static/vexport.js`（`serialize`/`svgToPdfBlob`/`svgToPngBlob`）；浏览器禁用下载 | 换浏览器试；确认处于图表标签页且图表已渲染；**PDF 中文字符显示为「·」是已知限制（WinAnsi/测试版），不是 bug**，要中文请用 SVG/PNG | 不要动 `vexport.js` |
| **许可弹窗反复弹出** | 浏览器 localStorage 被清理 + 服务端 `.license_accepted` 文件缺失 | 点"进入系统"重新同意；或删除/重建 `.license_accepted`（位于 app.py 同目录）【待核对：文件为隐藏用途，删除后仅需重新点同意】 | 不要动 `license.js` 逻辑 |
| **pretest 倒计时结束却不启动** | `pretest.py` 心跳/abort 机制（v1.1.1 加固） | 确认自检页没有报致命错误；若页面被提前关闭过，重跑 `run.bat` | 不要改 `pretest.py` 的放行逻辑 |

| 环境自检提示"Python 版本未经官方基线测试" | envprobe.py 系统探测 | 安装 Python 3.12.x（amd64）或下载官方 module-addons 模组放程序目录旁；**不要**为通过检查去改 envprobe 放宽版本 |
| 前端计算结果与后端不一致（理论不会发生） | bkt-core.js / bkt_core.py 被改动 | 重跑回归工具包 19 号双引擎一致性测试；两个文件均属冻结区，改一侧必须同步另一侧 |
| 「算法引擎」区显示沙箱不可用 / 降级 | kt-worker.js 加载或 Worker 超时 | 属正常降级路径：自动回主线程计算，结果一致；检查 static/kt/ 6 个文件是否齐全 |

### 11.2 排查顺序建议（从外到内）

1. **先看 pretest 自检页**：文件缺失、语法错误、接口缺失、前端标记缺失都会列出来——这是第一道诊断。
2. **再看黑窗/浏览器控制台**：Python 侧异常以 `{ok:false, trace:...}` 返回；前端异常看浏览器 F12 控制台（D3 报错通常来自 `d3charts.js`）。
3. **最小化复现**：点"重置"恢复默认数据再运行；若默认数据正常则问题在用户输入/导入的配置。
4. **最后才考虑动文件**：优先动外围（配置/前端样式/README），动核心前先读第八章红线。

---

## 十二、扩展开发规范

> 目标：新增功能时**不破坏红线**、**能被自检覆盖**、**不改算法**。

### 12.1 新增功能的放置原则

1. **优先放外围模块**：新功能（如新的统计维度、新的导出格式）优先放在 `app.py`（后端路由/文本）、`config_io.py`（配置字段）、前端或新增独立外围模块；**不要动 `bkt_core.py` 的既有算法函数**。
2. **若必须扩展计算能力**：在 `bkt_core.py` **追加**新的 `@register` 纯函数（如 `bkt.new_feature`），输入全走参数、输出靠 return、不持全局状态。
3. **前端改动最小化**：优先让后端返回结构化 JSON、前端只负责展示；改 `app.js` 前先确认 `selftest.FRONTEND_MARKERS` 中的函数名不受影响。

### 12.2 新增代码的注册与自检流程

1. 新接口用 `@register("前缀.名字", layer="...", desc="...")` 注册（layer 参考：`core`/`state`/`io`/`monitor`）。
2. **同步更新 `selftest.py`**：`REQUIRED_INTERFACES`（必需接口）、`PY_CORE`（新 py 文件）、`STATIC_FILES`（新静态文件）、`FRONTEND_MARKERS`（新前端关键函数/节点）。
3. 跑一遍自检验证：`py -3.12 selftest.py`（退出码 0=通过），或直接双击 `run.bat` 看 pretest 页；再跑回归工具包（见第十三章）。

### 12.2b V2.1.0 算法扩展规范

1. **新增算法（如 DKT）**：在 `static/kt/` 新建算法纯函数文件（如 `dkt-core.js`，纯函数、不碰 DOM、无全局可变状态），在 `kt-algorithms.js` 补注册元数据（唯一 ID/版本/入参出参基础结构），并把新文件加入 index.html 脚本区 + selftest STATIC_FILES。
2. **算法逻辑迭代**：只改 `static/kt/` 沙箱模块，主应用（index.html/app.js）零变更。
3. **双端一致性**：Python 侧新算法同样纳入注册表管理（复用统一出入参契约），并新增回归测试比对（参照 19 号双引擎一致性测试模式）。
4. **必须加入自检**：新文件/新函数须同步 `selftest.py` 的 `STATIC_FILES` / `FRONTEND_MARKERS` / `REQUIRED_INTERFACES`，并补回归工具包测试用例。
5. **环境相关功能**：若涉及 Python 子进程，必须走 envprobe 三级探测 + module-addons 兜底，禁止绕过基线校验。

### 12.3 前端图表扩展规范（v1.2.0 起）

- **新增图表类型**：在 `d3charts.js` 中先写 spec builder（把"画什么"算成纯数据 spec），再在 `render` 增加渲染分支；**禁止**在 `app.js` 直接拼 SVG。
- **新增交互**：复用 `addHitColumns`（列命中区）/ `bindBackdropClear`（空白收起）/ `_pin`（固定态）与 `data-g*` 原始几何约定；交互态必须能被 `prepareForExport` 净化掉。
- **新增导出格式**：在 `vexport.js` 增加转换函数并暴露给 `app.js`；若涉及文字，注意 WinAnsi 限制（中文需走 SVG/PNG）。
- **新增文案**：前端 `i18n.js` 与后端 `i18n.py` 各自维护，中英键必须成对。

### 12.4 配置字段扩展规范（若改 config_io）

- 导出（`build_config_json`）与解析（`parse_config_json`）**必须成对修改**，遵循既有校验哲学：类型校验（`E_DATATYPE`）、区间校验（`E_RANGE`）、缺失回落默认值 + warning、向后兼容旧配置。
- 新增字段**必须给出默认值**，旧配置导入时不能报错（参考 `follow_warn` 缺省 false）。
- **新增字段名不得命中隐私闸门**（键名含 `cpu/gpu/memory/platform/serial` 等会被 `sanitize_snapshot` 剔除）。

### 12.5 版本号与文档纪律

- 改版本号的位置（v1.2.3 现状）：`app.py` 的 `APP_VERSION`、`config_io.py` 的 `__version__`；`registry.py`/`state.py`/`resmon.py`/`selftest.py` 的 `__version__` **目前停在 1.1.0，应随版本同步**（已知缺陷 9.7）。
- 语义化版本映射：v100=v1.0.0，v110=v1.1.0，v111=v1.1.1，v112=v1.1.2，v120=v1.2.0，v121=v1.2.1，v122=v1.2.2，v123=v1.2.3；新增章节时不要把功能归给不存在的版本号。
- **文档与代码冲突时以代码为准**。

### 12.6 建议的下一步（来自分析报告，非本次任务范围）

- 算法层：把 EM 超参（迭代数/收敛阈值/clip 区间）纳入配置 schema；如需 BKT 变体，用注册表新增 `bkt_d.run` 等接口。
- 配置层：引入统一的"阈值策略对象"避免 grades 继续平铺；拆分 config_io 的校验与序列化。
- 前端层：app.js 继续按功能拆模块；PDF 中文支持（引入中文字体子集或提示改用 SVG/PNG）。
- 测试层：selftest 增加 BKT 数值回归断言 + 配置 round-trip 测试 + d3charts spec 快照测试；回归工具包已覆盖其中大部分（见第十三章）。

---

## 十三、回归测试（配套工具包）

**配套工具包**：`PolarBluePanther_BKT_RegressionKit`（随项目交付，配套版本 v1.2.3）。

- **分层**：Tier A（零依赖）205 项 + Tier B（需 jsdom）374 项 = **579 项断言**；在 v1.3.3 源码上基线为 **0 失败**（v1.2.3 基线 448 项；v1.3.0 基线 536 项；v1.3.1 基线 567 项；v1.3.2 基线 578 项）。
- **运行方式**：`run_tests.bat` 或 `python run_tests.py --src <项目目录>`；**建议用 `py -3.12` 运行**（01 结构自检会 import 被测项目的 bkt_core，依赖 numpy）。
- **覆盖**：Python 侧（结构自检/grades 往返/隐私闸门/follow_warn/pretest 退出码）+ JS 侧（图表交互/网格 hover/UI 语言/动画/排序/导出弹窗/真矢量断言/PDF 字体通道）。
- **设计要点**：断言直连项目真实模块（非 mock）；pretest 行为级端到端（真起端口测退出码）；PDF 测试断言"无 /Image XObject"防位图冒充；产物落 `_out/` 不污染源码；版本断言可用 `PBP_EXPECT_VER` 环境变量覆盖。
- **已知工具包缺陷（已修复，2026-09-16）**：① `vendor/minidom.js` 与 Node ≥21 不兼容（`global.navigator` 只读赋值崩溃）已改为 try/catch + `Object.defineProperty`；② `run_tests.py` 崩溃误报（JS 抛异常时 fail=0）已加 `norm_fail()` 计数；③ README 环境前提已明确为 py -3.12 + numpy。

---

*本架构文档基于 v1.2.3 源码（`bkt_app_v123\bkt_app\`）与《BKT 版本演化规律分析报告》/早期/后期/v120-v122 增量分析/回归工具包实测撰写；所有结论可对照独立校验清单逐条核实。*

---

## v2.4.2 架构更新

### 目录结构变更
```
bkt_app/
├── app.py                  # 客户端主程序（5000 端口）
├── pbp_bridge.py           # PBP-Bridge 1.0.0 命令桥接器
├── panther-bkt-core/       # 🆕 独立 BKT 内核目录（v2.4.2 W1）
│   ├── manifest.json
│   ├── bkt_core.py
│   ├── bkt_core_server.py   # 内核服务（5001 端口）
│   ├── registry.py
│   ├── core_cli.py          # 独立 CLI
│   └── LICENSE-CORE.md
├── addons/                 # 外挂模组目录
└── static/                 # 前端静态资源
```

### 通信架构
- 客户端 ← HTTP → 独立内核（127.0.0.1:5001）
- 客户端不再 import 内核代码，彻底解耦
- 内核支持独立 CLI 调用（core_cli.py）

### 新增官方 Addon
- `pbp.panther_paw`：答题卡与阅卷采集模组
- `pbp.eternal_sofia`：离线 AI 推理引擎（多模态）

### 官方 Addon 适配槽（W2，可装可不装，适配位常驻）
- 主程序保留 ModuleAddons 标签页 + `/api/addons/ui`、`/api/addon/invoke`、`/api/addon/stream`；Eternal-Sofia v0.2.0（Eye-Of-Sleuth 视觉插件、思考/流式/GPU/多模型切换）、Panther-Paw v0.1.0（OMR/阅卷平台 Excel/匿名电子阅卷 + 可配置采集台）均为可插拔官方 Addon。
- 底座 `pbp.python_runtime`（便携 Python）无 UI、禁热插拔；Pre-test 识别到后双语提示「🛡️该官方模组为主程序提供可靠的环境保障，不可热插拔」。

### 可编辑学号（W3）
- 主数据网格首列学号直接编辑，正则 `^[A-Za-z]*[0-9]+$`（允许纯数字/字母前缀+数字，末位必数字，≤16 字符）；非法或重复回退原号，新增学生 `nextStuId()` 顺延。
- CSV/JSON 名册段端到端往返（`studentIds` / `student_ids`），导入按名册映射 DATA/MEMBER，无名册才回退 S##。

### 容量与防卡顿（W4/W5）
- 硬上限：学生 **1024**；组块 / 每项数 / 编组 **2048**（前端 `static/app.js` 与 `config_io.py`、CSV/JSON 全部钳制；`addModule/addGroup` 有硬上限）。
- 大网格窗口化渲染：`GRID_PAGE_ROWS=200 × GRID_PAGE_COLS=60`，`state.gridPage[m.id]` 按模块 id 独立分页，避免分页器覆盖表头/数据行。
- 卡顿闸门：`LAG_WARN_DELTA=200`，单次规模变更或手动导入 Δ>200 弹二次确认；崩溃恢复路径不拦（恢复必须畅通）。
- 确定性种子（扩容不回归）：`rowSeed=100000+mi*10000+si`；`cellSeed`：`ii<1000 → 200000+mi*100000+si*1000+ii`，`ii>=1000 → 900000000+((mi*1024+si)*2048+ii)`。

### 自检（selftest.py）
- 新增 `_check_v242(base)`：静态断言上下限常量、闸门 Δ、种子公式、前后端学号正则、内核 manifest 存在且 `core_version == APP_VERSION`；已通过正例（0 问题）与反例（篡改上限/版本必报）验证。
- 内核缺失（`bktcommand.available=true` 但无服务）由 Pre-test 以「⛔未加载任何内核」致命拦截，不再保留根目录同进程回退。
- 源码统一为 **UTF-8 无 BOM**（Pre-test 用 ast.parse 读 utf-8，BOM 会报 U+FEFF）。
