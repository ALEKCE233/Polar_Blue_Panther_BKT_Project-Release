# Polar Blue Panther BKT Knowledge Tracking Console (native web version) · v2.4.4-E Public Release

> **Bilingual edition / 双语版本**：本文件英文译文在前、中文原文在后；译文为机器辅助参考译文，若与中文原文有歧义，以中文原文为准。
> The English translation appears first, followed by the original Chinese text. The translation is machine-assisted for reference; the Chinese original prevails.


> **Release Statement (v2.4.4-E Release)**: This public release **does not contain any AI large model weight files (.gguf)**. The local large model capabilities of modules such as Eternal-Sofia require users to obtain the weights themselves and place them according to the instructions of `addons\pbp.eternal_sofia_v0.2.0\models\README_MODELS.md` before enabling them; when the weights are not placed, all deterministic functions such as BKT calculation, rule reporting, file import and export, etc. are not affected, and AI polishing is automatically downgraded to template direct output.

> **Current version**: v2.4.4 (`bkt_app_v244\`, the official version was launched on 2026-11-23 NA repair and 2026-12-15 student number contract/verification patch; the version number of all modules is unified to 2.4.4)
> **v2.4.4 Fix**: Two fixes that were previously implemented in the form of "in-place patching without upgrading the version number" are officially included in the version baseline without changing any BKT mathematical caliber. ① **NA erasure status is no longer mistaken for 0** (2026-11-23): `static/app.js`'s buildPayload only includes 1/0 in the variable-length sequence (null skips, does not enter observation and EM), `config_io.py`'s CSV missing lines are filled with `None` and the prompt text is corrected; ② **Student number contract and verification fix** (2026-12-15): `static/kt/kt-validator.js` row length rule is changed from "must equal items" to accept `0..items` (compressed row contract: erasure/unobserved cells are removed, only overlong >items error is reported), and a new binary check of each cell 0/1 is added; `static/kt/bkt-core.js` and `panther-bkt-core/bkt_core.py` add `resolveUid()` / `_resolve_uid()`, give priority to `payload.studentIds` real student number roster, default fallback `S##`, no longer hard-coded `S01、S02…`; `static/app.js` buildPayload adds `studentIds` field and dynamically renders the left end of the student number range, `static/index.html` left `S01` is changed to `stuMin` Dynamic elements, `static/i18n.js` student number ascending order example removes hard coding, `config_io.py` group/chart member prompts are rendered according to the real roster. ③ **Unified version numbers**: `APP_VERSION`, `__version__`, `version_guard` / `addon_loader` / `envprobe` / `registry`, `panther-bkt-core`, `CORE_VERSION` and `manifest.core_version`, `pretest` of each module are unified into `2.4.4`.
> **Project Positioning**: Locally running educational research tool - Bayesian Knowledge Tracing (BKT) calculation + text report + true vector chart + paper illustration export.
> **v2.4.3 Repairs/Enhancements**: **Undo/Redo** (Ctrl+Z / Ctrl+Y, pure memory dual-stack multiplexing snapshot, no touching the kernel, no new IO); **Office shortcut keys** (Save Ctrl+S to pull up the download window, copy/cut/paste, etc., except browser reserved keys); **Excel-style grid editing** (movable grid/selection/internal clipboard, coordinates (x,y), keyboard input and mouse "click cycle 0/1/empty" coexist, selection limits the current page, paste exceeds the limit and does not automatically expand, only prompts); **ModuleAddons timing repair** (click immediately after startup will no longer display blanks - the module will automatically reload once the panel drop-down is ready after the module is scanned); **Pre-test/base recognition repair** (envprobe adapts the base directory name with version suffix `PBP_Python_module_addon_v0.1.0` and the new manifest field `addon_version` / `python.embed_dir`, version contract 0.0.3→0.1.0; pretest plug-in check `app_version` is changed to dynamic reading app.py; built-in kernel manifest/registry/server version number synchronization 2.4.3, eliminates selftest red line error).
> **v2.4.2 new capabilities**: **BKT kernel independence** (`panther-bkt-core/` independent process, the client only uses the local HTTP port and no longer imports the kernel); **Official Addon adaptation slot** (Sofia v0.2.0 "Eye-Of-Sleuth" vision, Panther-Paw Collection station); **Editable student ID** (allows letter prefixes + numbers, pure numbers, import and export round-trip); **Capacity expansion 1024 students / 2048 blocks·items·group**, large grid paging rendering; **Anti-slip and stuck gate** (single change Δ>200 double confirmation).
> **v2.4.1 new capabilities**: **BKT kernel parameter unrecognizable degradation repair** (all wrong/all correct data skips EM and causes significant alarm, see §9·Supplement for details).
> **v2.4.0 onwards**: addons/plugins architecture innovation (manifest v2.4.0 specification, four-level version verification `version_guard.py`, `addon_loader.py`, ModuleAddons tab UI bridging).
> **v2.3.0 onwards**: **Dual-layer plug-in system** (module-addon vs plug-in) + **Dual-role classification of modules** (🟩Basic base / 🟢Optional extension) + **Module management panel** + **Extended module status persistence** (`module_states.json`).
> **运行形态**：
> - **Method 1 (recommended)**: Double-click `PolarBluePanther_BKT.exe` in the `bkt_app` directory → launch the pretest self-test → start the BKT inference kernel service (port 5001, independent process sandbox) + main client (port 5000) at the same time → the browser will automatically open.
> - **Method 2**: Double-click `bkt_app\run.bat` → Same process as above (requires native Python 3.12 environment).
> - **Directory structure**: `bkt_app\` (main program source code + launcher exe) + `PBP_Python_module_addon_v0.1.0\` (official base plug-in module, built-in by default, at the same level as bkt_app; v2.2.0–v2.3.x is v0.0.2).
> - **Pure offline**, available when disconnected from the network.

---

## 1. Functional features

| Capabilities | Description |
|:---|:---|
| **BKT Core Calculation** | Block independent four-parameter model (PL0 / Pt / Pg / Ps, default 0.30 / 0.15 / 0.20 / 0.10), standard forward-backward EM fitting (tol=1e-5, max_iter=100), "predict first → then learn → then observe and update" recursive reasoning; you can check "Freeze Parameters" to skip fitting and use input values directly |
| **Text report** | FakeShellOutput imitation IDLE terminal output: parameters of each module (initial/fitted value/number of iterations), class statistics, individual statistics (normal/weighted average), group statistics (weighted average/variance/standard deviation), **early warning list** (red → orange → yellow, including "suggested priority intervention") |
| **Three levels of early warning** | The threshold is adjustable (default 0.75 / 0.65 / 0.55), the score sheet triggers an early warning for students **Full row color marking**; Configuration interval reversal automatic clamping |
| **Four levels** | Sector chart classification threshold (default 0.80 / 0.60 / 0.40), can be covered chart by chart, and supports "Follow Alert Settings" linkage |
| **True vector charts** | Four types of charts (line/column/student sorted bar/sector), D3.js v7 native SVG; **Click on the element to pop up the resident detail floating layer** (touch screen friendly), click on the blank to close |
| **Vector Export** | PNG (2x resolution bitmap) / **SVG** (True Vector, Illustrator editable) / **PDF** (True Vector, beta version); automatic cleanup before export (remove hit areas/restore highlights) |
| **Data Management** | Number of students 1~500 (default 80), number of module items 1~60 (default 8); 0/1 answers can be erased (calculated as 0 but retain the erasure mark); configuration table JSON (format v3, new version is more stable) / **CSV (format v1, old version compatible with read-only)** Dual format export (drop-down selection), field path level error reporting, old version CSV can still be imported |
| **Export configuration table** | Manually export JSON (new version v3) / CSV (old version v1) dual format; **v1.3.1 launches the system save dialog box** (custom location/rename, only json/csv, cancellation does not count as failure, download is downgraded when the browser does not support it); the server archives to `exports/` at the same time (formal file, long-term storage, separated from snapshot cache responsibilities). The "Export File" list/rename control is no longer provided starting from v1.3.2 (the system save window has been exported) |
| **Snapshot cache (crash recovery)** | **Automatic snapshot** after modifying configuration / completing BKT calculation / adding new student data (event-driven, anti-shake 300ms, no polling); `latest_snapshot.json` overwrite + `backup_时间戳.json` **rolling to retain the latest 15 copies**; idle for 60s Cover (can be turned off); **Prevent crash** (on by default): Try to save before closing/exiting abnormally. If abnormal exit is detected next time, the recovery prompt will automatically pop up; supports **preview/select recovery** of any snapshot, **manual clearing of cache** (actually executed after confirmation); the snapshot list has a **unified "expand all/collapse all" button** (replacing the item-by-item button since v1.3.2; v1.3.3 Start and collapse = the entire snapshot including the name/icon is hidden, and all are expanded by default); the snapshot is for recovery only, please do not edit it manually |
| **Resource Monitoring** | CPU/memory/GPU usage display (refreshed in 0.5 seconds), **Only displayed on the local machine, no disk export** (privacy gate forced elimination) |
| **Chinese and English bilingual** | Interface, FakeShell output, chart axis labels/legends, CSV header full bilingual switching (title bar Language drop-down) |
| **Start self-test** | pretest environment self-test (Python 3.12/Dependencies/HTML5, heartbeat release) + selftest structure self-test (AST checks layered purity/interface/front-end mark, v1.3.0 contains cache module 9 interfaces); **v2.1.0**: Python baseline **relaxed warning mode** (only warning confirmation will continue after non-compliance), confirmation countdown 300s, web page timeout 600s, **plug-in module identification card** (⭐official / 🌐unofficial), **H5 console occupancy detection** (5000 port is occupied → block and prompt); **exe running occupancy detection** (another exe with the same name → prompt and end); **v2.2.0**: Kernel service independent process (port 5001), remove the front-end sandbox mode switch (kernel resident cannot be turned off), dual-process startup script `start_all.py` |
| **Start Splash (v2.4.1)** | When double-clicking to start (exe / run.bat / start_all.py), **before the Pre-test self-test window** plays about 6.5 seconds, 15fps, 1280×720 frame-by-frame brand animation (BKT V2.0 + Eternal Sofia V1.0 two scenes), `winsound` Asynchronous playback of startup sound; **ESC/Mouse click to skip immediately**, automatically close after playing; **Zero third-party GUI dependency** (only `tkinter` + `winsound`, both Windows standard libraries); Missing frames/missing wav/Tk initialization failure will be silently skipped and will never block startup; when exe packaging `splash/` is embedded with `--add-data`, or it can be embedded from the disk `splash/` Directory playback (see §8) |
| **Inference kernel service (v2.2.0 architectural isolation)** | BKT inference kernel serves Flask independently (`bkt_core_server.py`, port 5001, only listens to 127.0.0.1, local isolation sandbox, **resident and cannot be closed**); the main client (port 5000) only calls the kernel through HTTP API, **not Import, do not copy, do not package any kernel code**; the client and the kernel are two completely independent programs, only communicating through the port network; **The kernel has been privately owned by the author since v2.4.3, and the client and the kernel are independently licensed**; The kernel is completely pluggable and can be seamlessly replaced with DKT or other private commercial kernels in the future, and the upper client/module/interface does not need to be changed; the front-end kt/JS engine is retained as a reference and fallback |
| **Environment baseline (v2.0.0)** | **Python 3.12.x + amd64 strict baseline** (rejecting non-standard versions to ensure reproducible results); optional **module-addons official module** (portable Python 3.12 + precompiled wheel, independent distribution without entering the main package); /api/env_probe three-level environment self-test (system Python → official module → boot installation) |
| **Dual-layer plug-in system (v2.3.0)** | Plug-in components are officially divided into two layers: **module-addon (plug-in module, with registry, visible to users)** and **plug-in (small component library, no registry, invisible to users)**; the dependency direction is strictly one-way **module-addon → plug-in** (reverse reference to modules and nested dependencies are prohibited in plug-in); `plugin_loader.py` Unified scanning of dual-layer loaders `module-addons/` 与 `plugin-libraries/`，按需加载/引用计数卸载 |
| **Dual-role classification of modules (v2.3.0)** | module-addon is divided into two parts according to roles: **🟩Basic base module (foundation, bound at startup, always forced to enable, non-disableable/non-hot-swappable)** and **🟢Optional expansion module (extension, hot-swappable to start and stop during runtime)**; 🟩 grey-checked on the panel, 🟢 can be checked, plug-in is not displayed |
| **Module Management Panel (v2.3.0)** | The original "Algorithm Engine" area has been upgraded to a module management panel: all module-addons are listed, 🟩base is grayed out, and 🟢extensions can be checked to start and stop; when disabling extensions that are "dependent on other modules", pop-up windows are intercepted and directed to close the relying party first; when dependencies are not met, enablement is rejected and the reasons are explained |
| **State Persistence (v2.3.0)** | Only the start and stop status of the 🟢 expansion module is written `bkt_app/module_states.json` (only plugin_id↔Boolean, excluding user data/hardware information); start automatic recovery, change atomic writing; file damage automatically falls back to default (all extensions enabled) and backup `.bak` |
| **User License** | First startup popup** Chinese and English bilingual on the same screen** Hierarchical open source licensing agreement (the terms are displayed side by side in Chinese and English, the numbers are not repeated, the agreement link is divided into two lines), **10 seconds** countdown and check to enter; localStorage + server `.license_accepted` dual record |

---

## 二、版权与授权说明（四层分层授权体系）

This system is an **education and scientific research prototype**, which adopts **process-level isolation architecture + four-layer hierarchical authorization system** starting from v2.2.0 (for the complete agreement, see the first startup pop-up window, or `EULA.md`, `LICENSE-*.md`):

### 2.1 Architectural isolation description

Starting from v2.2.0, the BKT inference kernel runs in an independent process (`bkt_core_server.py`, local isolation sandbox, port 5001), completely separated from the main client (`app.py`, port 5000). The client and the kernel only communicate over the network through the HTTP API. There is no code-level import, shared memory, same-process running, or kernel code copy.

> **Legal Qualification**: The client and the kernel are independently authorized (both are privately licensed by the author PBP), and pure network API calls are not infective to each other. For details, see the "Architectural Isolation Compliance Confirmation Report" (`ARCHITECTURE_COMPLIANCE_REPORT.md`).

### 2.2 Four-layer hierarchical authorization

| Levels | Modules | License Agreement | Description |
|:---|:---|:---|:---|
| **Layer 1** | BKT inference kernel (`bkt_core.py`, `bkt_core_server.py`) | **PBP private closed source license (from v2.4.3)** | Non-commercial education/scientific research/demonstration use; **Closed source distribution, non-disclosure of kernel source code**; Reverse/decompilation, commercial use, secondary distribution is prohibited; For commercial use, please contact the author via GitHub (https://github.com/ALEKCE233) or Bilibili (https://space.bilibili.com/393433555) for authorization. (Before v2.4.3, it was AGPLv3 + commercial license dual license) |
| **Tier 2** | PBP main client (`app.py`, `static/`, `cache.py`, `config_io.py`, `state.py`, `resmon.py`, `envprobe.py`, `plugin_scanner.py`, `pretest.py`, `selftest.py`, `launcher.pyw`, `start_all.py`, packaged build script) | **PBP Custom Private License (Closed Source)** | Completely closed-source binary distribution during the internal testing phase, no client source code will be disclosed; during the public testing phase, the author reserves the final decision on whether to disclose the source code; only for non-commercial academic/teaching use; reverse engineering, decompilation, tampering, commercial distribution, and secondary sales are prohibited; the original author's copyright signature must be retained |
| **Third layer** | All official/third-party plug-in modules (`module-addons`) | **MIT License (permanent)** | Official modules: portable compatible Python runtime environment, LLM data analysis and interpretation module (under planning), three-dimensional vector drawing and data export module (under planning), iFlytek cloud device adaptation API module (under planning), seewo teaching equipment cloud adaptation API module (under planning); third-party compliance access modules are unified MIT open source; **Note**: The module code is completely open to MIT, but the module's behavior of calling the bkt_core kernel service is still subject to the kernel's private license and cannot be bypassed for commercial use |
| **Level 4** | All static resources and brand materials (LOGO, brand vision, SVG charts, interface skins, project documents, user manuals, bilingual copywriting, supporting paper display materials) | **CC-BY-NC-SA 4.0** | Non-commercial, signed, share alike |

### 2.3 Kernel pluggable design

The core service adopts a standardized HTTP API contract, which can be seamlessly replaced by:
- DKT (Deep Knowledge Tracing) kernel
- Other private commercial kernels
- 自研算法内核

After replacing the kernel, the upper client, modules, and interfaces all do not need to be changed**. The replaced kernel is subject to its own license agreement and does not affect the license of other modules of this project.

### 2.4 Third-party dependency statement

This project only dynamically links third-party open source libraries. The warehouse does not contain any third-party source code. All dependent copyrights belong to the original authors. Including but not limited to:

| Dependency library | Protocol | Purpose |
|:---|:---|:---|
| pyBKT | MIT | BKT reference implementation |
| NumPy | BSD 3-Clause | Numerical Computation |
| Pandas | BSD 3-Clause | Data processing |
| Flask | BSD 3-Clause | Web Services Framework |
| Werkzeug | BSD 3-Clause | WSGI tool library |
| D3.js | ISC | Front-end vector visualization |

Users are responsible for complying with the original open source agreement of each dependency.

### 2.5 Protocol link

- **PBP kernel/client private license**: see `LICENSE-CORE.md` / `LICENSE-CLIENT.md` (closed source, not open to the public)
- **MIT License**：https://opensource.org/licenses/MIT
- **CC BY-NC-SA 4.0**：https://creativecommons.org/licenses/by-nc-sa/4.0/
- **Commercial Licensing Inquiries**: Contact the original author Polar Blue Panther via GitHub (https://github.com/ALEKCE233) or Bilibili (https://space.bilibili.com/393433555)

---

## 3. Environmental requirements and dependencies

| Item | Requirements |
|:---|:---|
| Operating System | Windows (resource monitoring relies heavily on registry/wmic; not fully tested on non-Windows) |
| Python | **3.12.x + amd64 (strict baseline since v2.0.0)**: Non-3.12 versions are prohibited from participating in algorithm calculations (`/api/env_probe` judgment, you can boot to install the official module) |
| Required for operation | `flask`, `numpy>=1.26` |
| Decorative check items | `scipy>=1.11`, `pandas>=2.0`, `scikit-learn>=1.3`, `pyBKT` (the main program does not actually import, but pretest will check and start interception if missing) |
| Optional | `psutil` (resource monitoring is collected first, if missing, it will be automatically downgraded) |
| Optional | **module-addons official module** (portable Python 3.12 + precompiled wheel, placed next to the program directory for offline baseline regression/safe mode). **The official release package from v2.2.0 comes with it by default**; v2.4.1 comes with the version `PBP_Python_module_addon_v0.1.0\` (plug-in id `pbp.python_runtime`, 🟩base module, the same level as `bkt_app\`, strict version binding `>=2.4.0,<2.5.0`), no deployment required for blank machines |
| Plug-in directory (v2.3.0) | **`module-addons/`** (🟩base/🟢expansion module) and **`plugin-libraries/`** (📦plug-in component library); can be placed inside `bkt_app/` or at the same level, `plugin_loader.py` is automatically scanned; `module_states.json` is automatically generated by the first startup of the program, no need to create it manually |
| Browser | HTML5 modern browser (Edge/Chrome preferred) |

> ⚠️ Note: **Only flask + numpy is needed to actually run**. The check of scipy/pandas/sklearn/pyBKT by pretest is a "declarative check" left over from history. If these libraries are not installed, they will be intercepted (for known defects, see Chapter 13).

---

## 4. Installation

```cmd
:: 1. 安装 Python 3.12（勾选 "Add Python to PATH"）

:: 2. 安装运行依赖
py -3.12 -m pip install flask numpy
::   学校网络装不上时加清华源：
::   py -3.12 -m pip install flask numpy -i https://pypi.tuna.tsinghua.edu.cn/simple

:: 3. 如需通过 pretest 完整自检（含装饰性检查项），再装：
py -3.12 -m pip install scipy pandas scikit-learn pyBKT
```

---

## 五、启动

Starting from v2.2.0, it adopts **dual-process architecture**: BKT inference kernel service (port 5001) + PBP main client (port 5000). The two processes run independently and communicate only through HTTP API.

**v2.2.0 起官方发布包默认自带**：
- `PolarBluePanther_BKT.exe` (bkt_app directory, launcher)
- `PBP_Python_module_addon_v0.1.0\` (Official base plug-in module, the same level as `bkt_app\`, including portable Python 3.12 + pre-compiled wheel dependency, no need to deploy on blank machines; v2.2.0–v2.3.x old package name is v0.0.2)

| 方式 | 操作 | 说明 |
|:---|:---|:---|
| Method 1 (recommended) | Double-click **`PolarBluePanther_BKT.exe`** in the `bkt_app` directory | Launch the pretest self-test → detect plug-in modules → start the kernel service (5001) + main client (5000) at the same time → the browser will automatically open `http://127.0.0.1:5000`. **Blank machine available** (plug-in module provides portable Python) |
| Method 2 | Double-click **`bkt_app\run.bat`** | pretest self-test → start the kernel service (5001) + main client (5000) at the same time → the browser will automatically open (requires native Python 3.12 environment) |
| Method 3 | `py -3.12 start_all.py` | Dual-process startup script: start the kernel service and the main client at the same time, wait for the port to be ready, automatically open the browser, and terminate the other process when any process exits |
| Method 4 | Start separately: `py -3.12 bkt_core_server.py` + `py -3.12 app.py` | Manually start two processes separately (for debugging) |
| Method 5 | Double-click `launcher.pyw` | Background startup without black window + small control window (open interface/stop service) |

- Stop the service: Close the black command line window, or click "Stop Service" in the launcher control window. Closing either process in dual-process mode will automatically terminate the other.
- Port: The kernel service is fixed `127.0.0.1:5001` (only local loopback, not exposed to the outside world); the main client is fixed `127.0.0.1:5000`; the pretest temporary service starts from `5055` to find empty ports.
- First startup process: **Start Splash (v2.4.1, about 6.5 seconds, can be skipped by ESC/click) → Environment self-check → User License Agreement (check the box to agree after a 10-second countdown) → Main interface**. The title is played uniformly by three entrances: `launcher.pyw` (exe) / `pretest.py` (run.bat) / `start_all.py` (dual process), and the environment variable `PBP_SPLASH_SHOWN=1` is used to ensure that it is played only once at the same startup.
- Kernel service status: The "Inference Kernel Service" area of the main interface displays the kernel service online status (online/not responding), isolation mode (independent process 5001), and authorization type (PBP private closed source).

---

## 六、快速使用

1. **Set the number of students** (1~500, default 80, starting from student number S01);
2. **New/edit module** (block): name, set the number of items (1~60), fill in 0/1 to answer (click the grid to switch; the eraser can erase), set four parameters (if you don’t understand, keep the default);
3. **Optional settings**: personal statistics (weighted average/weight), group statistics (add group, select members), vector chart (new, select type/data source/pass line/sort), early warning settings (enable + three-level threshold);
4. Click **▶ Run BKT** → FakeShellOutput on the right to see the text report (fitting parameters/statistics/alarm list);
5. Switch to the **VectorGraphics** tab to see the chart; click on the column/sector to see the student details, and click on the blank space to close it;
6. **Export**: `⤒ 导出图表` (PNG/SVG/PDF) or `⤓ 导出 CSV` (score table);
7. **Save the scene**: `⤒ 导出配置表` (drop down to select JSON new version / CSV old version) → pop up **system save dialog box** to choose the location/change the file name (only json/csv), the file will be archived to `exports/` at the same time; next time `⤓ 导入配置表` restore;
8. **Crash insurance (automatic)**: After editing data/running BKT, the program automatically writes a snapshot (300ms anti-shake). If you open it again after an abnormal exit, the "Restore the latest snapshot" prompt will pop up; you can also manually **Save/Preview/Select Restore/Clear Cache** in the "Snapshot Cache" area, and use "Expand All/Collapse All" to control the snapshot list display.

---

## 7. Export format

| Format | Description | Applicable scenarios |
|:---|:---|:---|
| **PNG** | 2x resolution bitmap | Paste Word / PPT |
| **SVG** | True vector: lines/cylinders/sectors/text can be edited independently | **Paper illustrations/Illustrator secondary editing** |
| **PDF** | True vector (native drawing operator) | Paper illustration; **Beta version, does not support Chinese** (Chinese characters are automatically replaced with "·", it is recommended to use SVG) |
| **CSV** | Score sheet (UTF-8 BOM, Excel opens directly) | Transcript/Statistical analysis |

---

## 8. Directory structure (v2.0.0)

```
bkt_app_v201\bkt_app\
├── run.bat                【启动脚本】pretest 自检通过后启动 app.py（纯 ASCII）
├── build.bat              【构建脚本】PyInstaller 打包启动器
├── launcher.pyw           【外围】无黑窗图形化启动器
├── pretest.py             【测试工具·启动前自检】环境/依赖/HTML5，心跳放行
├── pretest_nopython.html  【静态提示页】无 Python 时由 run.bat 打开
├── selftest.py            【测试工具·结构自检】AST 检查分层纯度/接口/前端标记（19 个必需接口）
├── app.py                 【核心·后端服务】Flask 路由（20 个）+ FakeShell 文本生成
├── bkt_core.py            【核心·算法层·禁止修改】BKT 纯函数（EM/推理/统计/预警）
├── config_io.py           【核心·配置 IO】JSON/CSV 生成解析校验 + 隐私闸门
├── cache.py               【核心·快照缓存/导出归档】save/list/preview/clear/status/标记 + exports 管理（9 接口）
├── i18n.py                【外围·后端词典】ZH/EN 文案\n├── envprobe.py            【核心·环境基线探测·v2.0.0】三级环境自检（系统 Python 基线 / module-addons 模组 / 引导文案），拒绝非标版本
├── registry.py            【核心·注册表】REG.call 唯一调用入口（必需接口 19 个）
├── state.py               【核心·状态层】默认数据 + 只读快照（唯一状态归属地）
├── resmon.py              【外围·资源监视】硬件/占用采集（仅本机显示）
├── plugin_scanner.py      【核心·插件扫描】v2.1.0 插件自检（v2.3.0 部分职责移交 plugin_loader.py）
├── plugin_loader.py       【核心·双层插件加载器（v2.3.0）】module-addon/plug-in 双层加载、依赖解析、注册表隔离、状态持久化
├── module_states.json      【运行期生成（v2.3.0）】🟢扩展模组启停状态持久化（首次启动自动生成；损坏自动回退默认并备份 .bak）
├── polar_blue_panther.ico 【资源】图标
├── splash\                【启动片头·v2.4.1】桌面品牌动画（零第三方依赖，仅 tkinter+winsound）
│   ├── splash_player.py   【外围】片头播放器（无边框/居中/15fps/音画同步/ESC跳过/静默兜底，S1–S9）
│   ├── Activate_Animation.wav  【资源】启动音（44.1kHz 立体声，异步播放）
│   └── frames\            【资源】98 帧 PNG（frame_001–098，15fps，1280×720）
├── README.md              【文档】本文件
├── cache\                 【运行期生成】自动快照：latest_snapshot.json + backup_时间戳.json（滚动 15 份）+ clean.flag
├── exports\               【运行期生成】用户导出正式文件（json/csv，长期存储）
├── module-addons\         【外挂模组目录（v2.3.0）】module-addon（🟩底座/🟢扩展）放这里
├── plugin-libraries\      【插件库目录（v2.3.0 新增）】plug-in 小型组件库放这里（无注册表、用户不可见、随上层模组自动加载/卸载）
└── static\
    ├── index.html         【前端·页面骨架】控制面板 + 双标签页 + 弹窗（配置区含导出/导入配置表 + 快照缓存，虚线分隔；v1.3.2 起无导出文件列表控件）
    ├── app.js             【前端 JS·高风险】交互主逻辑（91KB，含快照/崩溃恢复；导出走系统保存窗；v1.3.2 起快照列表用统一「全部展开/全部收起」按钮，已移除导出文件列表/重命名；v1.3.3 起收起=整条快照隐藏）
    ├── d3.min.js          【第三方库】D3.js v7（279KB，勿动）
    ├── d3charts.js        【前端 JS·高风险】D3 真矢量图表引擎（spec 中间层）
    ├── vexport.js         【前端 JS·高风险】矢量导出（SVG/PDF/PNG）
    ├── i18n.js            【前端词典】zh/en 文案\n    ├── kt\\                【前端算法底座·v2.0.0】注册表/校验/核心计算/日志/调度/沙箱 6 文件（见下文）
    ├── style.css          【前端样式】
    ├── license.js         【前端逻辑】许可弹窗（10 秒倒计时 + 双记录）
    └── avatar.png         【资源】头像\n\n`static/kt\\` 前端算法底座（v2.0.0，全部 2.1.0）：\n```\nkt-registry.js      【核心·注册表 KTR】唯一调度入口，未注册算法禁止运行\nkt-validator.js     【核心·前置校验 KTV】入参完整性/结果合法性，标准化错误码\nbkt-core.js         【核心·算法纯函数】BKT JS 移植（与 bkt_core.py 逐行对应，diff=0）\nkt-algorithms.js    【核心·注册声明】7 个 bkt.* 算法元数据注册（页面/沙箱/测试共用）\nkt-log.js           【外围·前端报告生成】FakeShell 双语输出（与 i18n.py 对齐）\nkt-scheduler.js     【核心·调度器 KTS】双模式 main/worker，懒加载/闲置销毁/超时降级\nkt-worker.js        【沙箱入口】importScripts 组装自治算法单元（独立 Chunk，懒加载）\n```
```

---

## 9. Architecture overview (must read for maintainers)

```
上层 UI（app.py + static/） → REG.call("接口名", ...) → 注册表 registry.py
  → 计算层 bkt_core.py（纯函数） / 状态层 state.py（唯一状态归属地）
  → IO 层 config_io.py（配置读写+隐私闸门） / 监视层 resmon.py
  → 缓存层 cache.py（快照缓存 + 导出归档，v1.3.0 新增）
前端：app.js → KTS.dispatch("bkt.*") → 注册表 KTR → 前置校验 KTV → bkt-core.js（主线程或 WebWorker 沙箱）→ 结果回传；图表：d3charts.js（buildSpec/render）→ vexport.js（导出）\nPython 基准：envprobe.py 三级探测 → REG.call（bkt_core.py 冻结算法）→ /api/engine_verify 结果与前端双引擎比对（diff=0）
```

**Three iron laws**: ① The external interface must be registered in the registry, and the upper layer is prohibited from calling the underlying function naked; ② The calculation function must be a pure function (does not read and write the global state); ③ The global variable state only exists in `state.py`, and a deep copy is returned to the outside world.

**Core Red Line**: Modification of `bkt_core.py` algorithm logic is prohibited (frozen since v1, zero changes to version 17+ hash); the front end can only access data through the HTTP API; new interfaces/files must be synchronized with `selftest.py`'s `REQUIRED_INTERFACES` / `STATIC_FILES` / `FRONTEND_MARKERS`; when the document is inconsistent with the code, the code shall prevail.

**Two data streams (v1.3.0)**: ① `cache/` = **temporary automatic snapshot** used by the program background (crash/power-off recovery, not left to the user to edit, can be cleared with one click); ② `exports/` = official file **manually exported** by the user (for paper/data analysis; starting from v1.3.1, the system save dialog box is exported, and the archive is still automatically written to exports/). The responsibilities of the two are separated and do not mix with each other. As of v1.3.2, the UI no longer provides export file listing/renaming (the backend archive interface is retained).

> For detailed red line list (16 items) and extended specifications, see Chapter 10 of the "User Operation and Maintenance Manual".

---

## Nine · Supplements, ⚠️ Kernel defect repair annotation area (v2.4.1, notice clearly, please do not delete)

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

## 10. Regression testing

Supporting toolkit **PolarBluePanther_BKT_RegressionKit** (delivered with the project):

```cmd
:: Tier A（零依赖）+ Tier B（需 jsdom）= 630 项断言（v2.0.0 实测）
cd PolarBluePanther_BKT_RegressionKit
py -3.12 run_tests.py --src C:\path\to\bkt_app_v201\bkt_app
:: 验证非 1.3.2 版本时用环境变量覆盖版本断言：
:: set PBP_EXPECT_VER=1.3.1
```

v2.0.0 source code actual measured baseline: **630 items with 0 failures** (579 items in v1.3.3 + 51 new items: 18 registry/verification 17 items, 19 dual-engine consistency 9 items, 20 environment baseline 14 items, 21 engine benchmark 11 items). Toolkit tests: `tests/js/18_kt_registry_validator.js`, `tests/js/19_kt_engine_consistency.js`, `tests/py/20_python_env_baseline.py`, `tests/py/21_engine_verify_route.py`; version assertion defaults increased to 2.1.0.

---

## 11. Version history

| Version | Mainline |
|:---|:---|
| v2→v6 | Evaluation extension: personal/group statistics → configuration persistence → JSON configuration → three-level warning + chart |
| v7→v9 | Engineering: front-end reference repair → full stack Chinese and English i18n + license + launcher → pre-start self-test pretest |
| v10→v13 | Experience polishing: permission acceptance mechanism → click penetration/animation repair → student sorting bar chart |
| **v100 (v1.0.0)** | Architecture infrastructure: registry + state isolation + resource monitoring + structural self-inspection + privacy gate |
| v110→v112 | Configuration refinement: global level → chart-by-chart level → linkage with warning; export format optional |
| v120→v123 | Vector graphics: Chart.js→D3 true vector, rendering layout and PDF accuracy, click interaction and export purification, PDF beta statement |
| **v124 (v1.2.4)** | **License Agreement Update**: Chinese and English bilingual hierarchical open source license (CC BY-NC-SA / MIT / Third Party Statement) + 4 terms of use + agreement link + bilingual check box; six module version numbers are unified 1.2.4 (fix version number split) |
| **v125 (v1.2.5)** | **License Agreement Revision**: ① The text of the terms **Chinese and English bilingual** is displayed on the same screen (no longer follows language switching); ② Repair `<ol>` automatic numbering and copywriting handwritten numbering are repeated ("1.1.CC BY-NC-SA" → "1. CC BY-NC-SA"); ③ Check the countdown **5 seconds → 10 seconds**; ④ Protocol link (CC BY-NC-SA / MIT) is displayed in two lines; dictionary cleaning (protocol text key is static, interface copy key is retained) |
| **v130 (v1.3.0)** | **Snapshot cache + crash recovery + export file management**: New `cache.py` (9 interfaces, snapshot save/list/preview/clear/status/mark + export archive/list/rename); event-driven anti-shake 300ms automatic snapshot + idle 60s backup (can be turned off); latest overwrite + millisecond timestamp rolling backup 15 Copies (self-verification of bad data will not be dropped to the disk, path traversal/illegal name interception); prevent crashes (default enabled, sendBeacon uninstall and save, second boot pop-up recovery prompt after abnormal exit); the exported configuration table supports JSON (new version v3) / CSV (old version v1) dual format and archived to `exports/` (list browsing/renaming); UI is placed under the configuration area separated by a dotted line, bilingual in Chinese and English + interactive animation; the regression toolkit adds a cache test (536 All items passed) |
| **v131 (v1.3.1)** | **Fixed four bugs** in v1.3.0: ① "Save Snapshot Now" reports "Unknown Error" - `saveSnapshotDebounced` is missing `return`, manual saving will never get the result (actually saved); ② The exported configuration table no longer directly falls into Downloads - firstly pulls up the **System Save Dialog** (File System Access API, optional location/rename, only json/csv, cancellation is not considered a failure; if the browser does not support it, downgrade the original download) and continue archiving `exports/`; ③ "Clear cache" is not actually cleared after the second confirmation - the confirmation pop-up window uses `setTimeout(0)` to answer, causing the Promise to be always false, use the `onCancel` callback instead (cancel button/click the mask to take the cancellation path), restore the snapshot with the same repair; ④ Snapshot backup entries are missing **collapse button** - add expand/collapse buttons (default is latest expansion, backup collapse). Regression Toolkit 536 → **567 items 0 failed** |
| **v132 (v1.3.2)** | **Iteration v1.3.1 Two items**: ① Export the system save dialog box, **Delete the "Export file" button, export file list and rename control** (retain the export configuration table/import configuration table next to it; the back-end archiving interface is retained, and the export is still automatically written to `exports/`); ② The snapshot list no longer has separate buttons for each item, but is changed to **Unify "Expand all / "Collapse all" button** (one click to collapse all, and then press to expand all, and all will be expanded by default). Regression Toolkit 567 → **578 items 0 failed** |
| **v200 (v2.0.0)** | **Big version of front-end core architecture innovation**: ① Algorithm metadata registry KTR (unregistered, scheduling is prohibited, and global naked calls are eliminated); ② Pre-verification KTV (parameter/result legality, standardized error codes, no silent error reporting); ③ Modular independent algorithm sandbox KTS (WebWorker independent Chunk) Lazy loading, slimming down the main package; dual-mode adaptation to high and low configurations: default main thread for low configurations, manual sandboxing for high configurations; 30s timeout for downgrade, and destruction after 60s of idleness; JS and Python dual engines diff=0); ④ **module-addons plug-in module ecology** (portable Python 3.12 + precompiled wheel, independent distribution without entering the main package, version contract verification); ⑤ `/api/env_probe` Three-level environment self-test (system Python strict baseline → official module → boot installation), rejecting non-standard versions; ⑥ selftest extension (kt file/front-end mark/envprobe). **No UI reconstruction, no new business functions**. Return 579 → **630 items 0 failed** |
| **v201（v2.0.1）** |
| **v210 (v2.1.0)** | **PBP open source plug-in standard communication protocol**: ① Added `plugin_scanner.py` (plug-in scanning/version coverage/dependency topology/cyclic dependency/conflict/integrity/signature verification full set of self-test); ② pretest Integrated plug-in self-check card (official ⭐/community🌐/unsigned🔖/signature exception⚠️, integrity orange alarm card, unknown file prompt, circular dependency/conflict alarm); ③ official plug-in whitelist (`pbp.python_module_addon` signature `PBP-OFFICIAL-PYTHON-ADDON`); ④ plug-in dependency system (version range/multi-layer nesting/circular dependency entire chain disabled); ⑤ plug-in conflict detection (all conflicts with each other are disabled); ⑥ Unknown file detection (neither the main program nor the identifiable plug-in → pop-up window prompts to check the protocol format); ⑦ Official module upgrade **v0.0.2** (standardized manifest: plugin_id/signature/dependencies/conflicts/permissions/files hash list, backward compatible with v0.0.1); ⑧ Clean up envprobe.py residual dead code. Regression 656 → **670+ items 0 failed** | **Revisions and robustness enhancements**: ① pretest **Python baseline self-check callback relaxed mode** (only a warning if the version does not match, continue to start after confirmation); ② **Restart automatic safe mode after crash** (front-end crash pop-up window linkage /api/env_probe: plug-in portable Python is recognized → prompt "🛡️ Safe mode is enabled" and enter; not found → Warning "⚠️ Plug-in package not found" will be entered normally after confirmation); ③ pretest confirmation countdown **60→300 seconds**, web page first connection timeout **25→600 seconds**; ④ pretest added **plug-in module identification card** (identify PBP_Python_module_addon / module-addons two directory names; official module label **⭐official / ⭐Official**, unofficial label **🌐Unofficial/🌐Unofficial**, displays module_version and available status); ⑤ **exe running occupancy detection** (the packaged exe detects another exe with the same name → a pop-up window "Error: Another PolarBluePanther_BKT.exe is running..." and ends the process); ⑥ **H5 console occupancy detection** (pretest detects that port 5000 is occupied → Pop-up window "Error: Another PolarBluePanther_BKT console is running..." and blocks startup); ⑦ **Fixed envprobe only recognizes `module-addons` directory name bug** (after decompression, the directory name `PBP_Python_module_addon` is not recognized → now compatible with both naming and correct official/unofficial recognition); ⑧ Official module upgrade **v0.0.1** (manifest adds `official:true`, can be recognized as ⭐Official). Return 630 → **638 items 0 failed** |
| **v133 (v1.3.3)** | **Iteration v1.3.2 An item**: "Collapse all" semantic correction - **Collapse = the entire snapshot (including name/label/icon) is collapsed and hidden**, no longer just hides the operation button (`.cache-item-btns` → `.cache-item`); "Expand all" restores the display of all entries. Regression Toolkit 578 → **579 items 0 failed** |
| **v241 (v2.4.1)** | **🔴 BKT kernel defect repair (unrecognizable parameter degradation; very few authorized modifications freeze the kernel)**: all errors/all zero information on data, the old version of EM puts the upper limit of P(guess)/P(slip) to 0.60, which is too loose, and all errors are misjudged as "mastered" (8 single all errors P=0.7242/good, regardless of the number of people). Fix A: Tighten the boundary to guess≤0.30, slip≤0.10 (Baker/Corbett/Aleven), add all-right/all-wrong degradation detection (hit skip EM, inherit initial parameters, result label `degenerate`), Python `bkt_core.py` and JS `bkt-core.js` dual-engine synchronization; Fix B: `app.py`/`kt-log.js` consumption degradation mark output orange bilingual warning + Non-baseline kernel Ps>0.30 safety net. After repair, all errors → 0.0252 (failure), all rights → 1.0 (excellent), mixed normal, dual-engine diff=0. For details, please refer to "project_arch.md" §5.3b and the "Kernel defect repair annotation area" of each document. |
| **v241 startup title (v2.4.1)** | Added desktop startup title `splash/`: After double-clicking exe / run.bat / start_all.py, play about 6.5 seconds of borderless brand animation before Pre-test (BKT V2.0 + Eternal Sofia V1.0 two scenes, 98 frames 15fps PNG + asynchronous wav), ESC/click to skip, automatically close after playing, 12-second hard watchdog; **Zero third-party GUI dependency** (tkinter+winsound), any missing material/initialization failure will be skipped silently; three startup entrances will be played together, `PBP_SPLASH_SHOWN=1` to prevent duplication; `build.bat` add `--add-data splash;splash` to embed the title; `plugin_scanner.py` put `splash/` Included in the main program core directory whitelist (not counted as unknown files). Fix the packaging pit: the header module is changed to only use `os.listdir` (do not import `glob`) to avoid missing `glob` when PyInstaller is dynamically loaded as data, resulting in `ModuleNotFoundError` |
| **v241 startup link repair (v2.4.1)** | Fixed three startup-related BUGs: ① **Title does not play**——`splash_player.py` After the upgrade, the pre-check function was renamed `_resolve_assets()`/`_resolve_frames()`, but `launcher.pyw` still calls the old name `_resolve_assets()`, AttributeError is swallowed silently by `play_splash`; the entry has been restored and added `_force_show()` Visibility insurance. ② **Pre-test flashes by** - when double-clicking the exe, the OS mistakenly delivers the startup connection point/window activation as a real mouse click on the "OK" button; it has been used in `pretest.py` front-end and back-end double insurance (`GRACE_SECONDS=6` startup grace, button countdown disabled, front-end finish guard, server `/confirm` are ignored within the first connection 6s, open the URL plus milliseconds nonce + `--new-window`, the focus moves to body at the end of loading). ③ **Model life cycle** - Eternal-Sofia is strictly lazy loaded (only click "Load/Switch Model" to start 5010, the panel will not load when it is opened, and it will be uninstalled when closing/refreshing the page), new orphan process cleaning `cleanup_orphan()` (`on_load` recycling), `POST /api/addon/page_close`, `atexit` closing; fix `is_port_in_use()` to non-block the idle port `WSAEWOULDBLOCK(10035)` Misjudged as occupied (**Only trust netstat LISTENING**). To address the residual vulnerability of "`sendBeacon` being discarded by the browser when the tab is actually closed", a new **UI survival heartbeat (every 10s `POST /api/addon/heartbeat`) + backend watchdog (40s automatic without heartbeat `stop_server`)** is added; internal SPA tab switching is not triggered. See "DEV_GUIDE.md" §10.4 for details. |
| **v241 Ending fine-tuning (v2.4.1)** | ① **Pre-test anti-missing grace period 6 seconds → 1 second** (`pretest.py GRACE_SECONDS=1`, the front-end first tick is about 1s to enable the button, the server `/confirm` is still ignored within 1s after the first connection; an additional `GRACE<=0` has been added to enable the defense when the button is enabled). ② **Build products are included in the whitelist**: `plugin_scanner.py` adds `BUILD_ARTIFACT_DIRS={build,dist}` and `.spec` / `.bak` / `*.old_*bak` suffix/regular recognition. PyInstaller's `build/`, `dist/`, `PolarBluePanther_BKT.spec`, and old exe backup `PolarBluePanther_BKT.exe.old_*bak` will no longer be falsely reported as "unknown files". ③ **"H5 is temporarily out of service" after cold start testing, it is confirmed to be a short-term phenomenon during the repair period, not a real bug**: 5000 is ready in 3.33s, 5001 is ready in 3.37s at the same time (`ensure_core_server()` blocks until the kernel is healthy before releasing the client), the first HTTP 200 is about 3.4s, and the first request after the raw socket of the replica launcher is connected is 74ms. That is, 200, 10 consecutive `/api/defaults` full 200 (15–17ms), clean double-clicking the exe without readiness competition; the previous no service was caused by repeated restarts app.py and disconnection of open tabs. ④ Regression suite alignment v2.4.1 (version contract constants, envprobe contract dynamic reading, pretest use case continuous heartbeat with 1s grace), **322 items in total 0 failed**. The exe has been rebuilt with the latest pretest (`dist/PolarBluePanther_BKT.exe` overwrites the root directory). |

| **v242 (v2.4.2)** | **BKT kernel independence + official Addon adaptation + editable student ID + capacity expansion**: **W1 kernel independence**: BKT inference kernel is split into `panther-bkt-core/` independent Flask service (port 5001, local isolation, API only), comes with `manifest.json` (kind=pbp.kernel_core, core_version=2.4.2, bktcommand.available=true) and `core_cli.py` (`--version`/`info`/`run` (mini-io-schema-v1 batch, compatible with BOM)/`serve`); the client no longer imports/same process/shared memory, Pre-test The kernel is listed as a mandatory item (no kernel reports and exits), the scanner is classified separately as kernel_core and does not enter the plug-in list, and the root directory is removed and the process dies and rolls back. **W2 official Addon adapter slot**: The official whitelist/adapter slot is in place, adding Eternal-Sofia v0.2.0 (Eye-Of-Sleuth visual plug-in, thinking/streaming/GPU/multi-model switching) and Panther-Paw v0.1.0 (OMR/grading platform Excel/anonymous electronic grading three channels + configurable collection platform). **W3 student number is editable**: The student number in the first column of the main data grid can be directly edited, regular `^[A-Za-z]*[0-9]+$` (allowing pure numbers, required last digits, ≤16 characters), illegal/repeated fallback to the original number, and automatic extension for new students; CSV/JSON end-to-end round-trip of the roster segment (the custom number is not correct). **W4 Capacity Expansion**: The upper limit of students is 1024, the upper limit of blocks/items/groups is 2048 (front and rear ends, CSV/JSON are all clamped), the large grid is changed to 200 rows × 60 columns window paging (the paging status is independent by module, without losing headers/data rows). **W5 stuck gate**: single size change Δ>200 double confirmation (students/items/chunks/manual imports are all blocked, crash recovery is not blocked), bilingual copywriting. Also: `selftest.py` Added v2.4.2 consistency check (upper limit/gate/seed non-regression/student number regular/kernel version, including positive/negative examples); fixed `setStuId` calling non-existent `renderAll`, several file BOM causing Pre-test to report U+FEFF and other defects. |
| **v243 (v2.4.3)** | **Undo/Redo + Office shortcut keys + Excel-style grid editing + Pre-test/base recognition repair**: **① Undo/Redo**: Ctrl+Z / Ctrl+Y (and toolbar undoBtn/redoBtn), pure memory dual-stack reuse ready-made buildSnapshot/applySnapshot, no touching the kernel, no new IO; **② Office Shortcut keys**: Ctrl+S to pull up the configuration table download window, Ctrl+C/X/V, Ctrl+A (current page), Ctrl+D down, Ctrl+Alt+R right (avoid browser reserved Ctrl+R), Ctrl+G jump, Ctrl+F search, Alt+= statistics, etc. (browser reserved keys Ctrl+W/N/T/R, F5/F12, etc. except 0/1/Empty" coexists with keyboard input. The first version of the selection is limited to the current page. Pasting exceeds the limit and does not automatically expand. It only prompts and pastes the part that can be put down; **④ ModuleAddons timing repair**: Click ModuleAddons immediately after startup and it is no longer blank - loadModules automatically reloads once the panel is pulled down after success; **⑤ Pre-test/base recognition repair**: envprobe adapts the version suffix directory name `PBP_Python_module_addon_v0.1.0` (prefix matching + manifest foolproof) and new manifest field `addon_version` / `python.embed_dir`, version contract 0.0.3→0.1.0, the base is correctly recognized as ⭐official; pretest plug-in check `app_version` is changed to dynamic reading app.py (no longer hard-coded 2.4.2); built-in kernel manifest/registry/bkt_core_server version number synchronization 2.4.3, eliminate selftest "kernel version inconsistent" fatal error. The measured structure self-test passed, the base official=true, and the plug-in overall_ok=true. |
> Version number rules: v100=1.0.0, v110=1.1.0,…, v120=1.2.0, v121=1.2.1, v122=1.2.2, v123=1.2.3, v124=1. 2.4, v125=1.2.5, v130=1.3.0, v131=1.3.1, v132=1.3.2, v133=1.3.3, v200=2.0.0, v201=2.1.0. Directory version numbers are not consecutive (missing v4/v12/v113-v119/v126-v129/v134-v199).

---

## 12. Known limitations

| Item | Description |
|:---|:---|
| **PDF Chinese characters** | PDF has built-in Times standard fonts without Chinese glyphs, and the export will automatically cut English tags (beta version); Chinese is required **SVG** |
| **GPU Usage** | There is no general usage interface for core display, and "Acquisition is not supported" is displayed instead of an error |
| **psutil** | Optional dependency, missing automatic fallback system native interface |
| **pretest decorative dependency** | If scipy/pandas/sklearn/pyBKT is not installed, it will be intercepted by pretest (although it is not used by the main program) |
| **.bat encoding** | All scripts are pure ASCII (Chinese will be torn into pieces in the GBK code page) |
| **Snapshot backup upper limit** | A maximum of 15 rolling backups can be retained, and the oldest ones will be automatically deleted (to prevent disk expansion); please use `exports/` to export the official archive |
| **Snapshots are not objects for manual editing** | `cache/` The files in `cache/` are automatically maintained by the program. Manual changes may cause recovery failure; please use the preview/restore/clear function in the "Snapshot Cache" area |
| **Offline** | D3, fonts, and icons are all built-in locally and can be run when disconnected from the Internet |

---

## 13. Supporting documents

| Documentation | Content |
|:---|:---|
| "PBP_BKT User Use and Maintenance Manual" | Full text of the license agreement, module details, data flow, deployment, fault location, regression, red lines and expansion specifications (bilingual in Chinese and English) |
| "PBP_BKT Teacher's Manual" | An easy-to-use guide for teachers (bilingual in Chinese and English) |
| project_arch.md | Top-level architecture document + independent verification checklist |
| DEV_GUIDE.md | Development specifications (from V2.0.0, V2.0.1 synchronization: relaxed self-test/module identification/occupancy detection/safety mode; V2.1.0 new: PBP open source plug-in standard communication protocol, registry/verification/sandbox red line, Chinese and English bilingual) |
| DEVICE_ADAPT.md | High and low configuration device adaptation instructions (from V2.0.0, V2.0.1 synchronization: loose self-test countdown 300s/timeout 600s/safe mode; V2.1.0 new: plug-in system does not affect device adaptation, low configuration ensures smoothness/high configuration ensures stability, bilingual in Chinese and English) |

---

## 14. V2.0.0 architecture core (must read for maintainers)

### 1. Three layers of algorithm management: registry → pre-verification → sandbox

- **KTR (kt-registry.js)**: Global unified algorithm registration center. All algorithms (BKT, subsequent DKT, etc.) must be registered before they can be scheduled; unregistered algorithms are prohibited from running. Only verify core metadata that affects operation and calculation accuracy (unique ID/version/input and output infrastructure), retain extended fields, be moderately rigorous, and reject over-engineering.
- **KTV (kt-validator.js)**: Minimum necessary pre-verification before scheduling - call legality, core input parameter integrity (student sequence/answer data/knowledge point dimension), calculation result legality (mastery probability ∈[0,1], interception of NaN/null value/overflow). If verification fails, a **standardized error code** (KT_VALIDATION_*) will be thrown. The front-end friendly pop-up window will prohibit silent error reporting and page crash.
- **KTS (kt-scheduler.js)**: The only scheduling entry. Dual mode: Low configuration defaults to the main thread (`localStorage pbp_use_worker=false`), high configuration can manually open the WebWorker sandbox (independent Chunk lazy loading). The two modes share the same registry/verification/access parameter contract, and the **calculation results are exactly the same**. Sandbox exceptions will not blow up the main application (the main thread will be downgraded after a timeout of 30s), and resources will be automatically destroyed and released after being idle for 60s.

### 2. module-addons Plug-in module ecology (environmental baseline)

| Priority | Environment | Determination |
|:---|:---|:---|
| 1 | Native system Python | Recommended baseline 3.12.x + amd64 + flask/numpy; **Change back to relaxed mode starting from v2.0.1**: Non-baseline versions (such as 3.11/3.13) only warn, and continue to start after user confirmation |
| 2 | Local module-addons module | manifest version contract (v2.4.1 base module is `pbp.python_runtime` 0.1.0, compatible with the main program `>=2.4.0,<2.5.0`) + official signature + portable Python integrity; version mismatch/corruption → judged to be invalid boot update; safe mode that restarts after a crash automatically enables the module |
| 3 | No trusted environment | No crash or exit: the basic front-end engine is fully available; the function that relies on Python is fool-proof boot (Plan A installs baseline Python / Plan B downloads the official module) |

- The module is distributed independently (v2.4.1 is `PBP_Python_module_addon_v0.1.0`, plug-in id `pbp.python_runtime`, v2.4.1 official release package comes with it by default), independent version, **not included in the front-end main package**.
- **Installation method**: After unzipping, place the module folder in the same level directory** of **`bkt_app/` (recommended, that is, in the general directory and at the same level as bkt_app), or place it inside the `bkt_app/` directory - both locations can be recognized by the program.
- Portable Python is used for **baseline regression/result comparison and safe mode security**; starting from v2.2.0, BKT business inference is undertaken by an independent kernel process (5001), and the front-end JS engine (main thread) is used as a reference and fallback to isolate responsibilities.
- Portable Python is a **process-level temporary environment**: the system PATH is not modified, the registry is not written, and there is no residue after use.
- Each time the module is updated, the manifest `module_version` must be upgraded, and the main application is strictly verified to prevent the mixing of old and new.

### 3. Common version issues for users

| Phenomenon | Cause | Treatment |
|:---|:---|:---|
| Environment self-check shows "The current Python version has not been officially baseline tested" | This machine is a non-3.12 version such as 3.13/3.11 | Install Python 3.12.x (amd64), or download the official module-addons module and put it next to the program directory |
| Clicking "Environment Self-Check" shows "No trusted Python environment found" | No system 3.12 + no module | Just click on the pop-up window Plan A / Plan B (basic functions are not affected) |
| The browser is very stuck / high-density computing UI is blocked | The front-end JS engine runs on the main thread by default; the sandbox switch has been removed from the interface since v2.2.0 (the resident and non-closable 5001 kernel independent process) | Large classes run in batches; if necessary, the maintainer can programmatically enable the Worker in `kt-scheduler.js` (no interface switch, see DEVICE_ADAPT.md) |
| JS engine and backend results are inconsistent (theoretically this will not happen) | Version/environment has been changed | Run regression toolkit No. 19 dual-engine consistency test; confirm that bkt_core.py / bkt-core.js has not been modified |

---

## 15. Copyright

© Polar Blue Panther. This system is an educational and scientific research prototype, and the core part adopts the **CC BY-NC-SA 4.0** protocol (see Chapter 2 and the first startup protocol pop-up window for details).

---

# English Version

# Polar Blue Panther BKT Knowledge Tracing Console (Local Web Edition)

> **Current version**: v2.4.1 (`bkt_app_v241\bkt_app\`)
> **What it is**: A local educational research tool — Bayesian Knowledge Tracing (BKT) computation, text reports, true-vector charts and paper-ready figure export.
> **v2.4.1**: BKT kernel parameter-identifiability degeneracy fix (all-wrong/all-correct data skips EM with a prominent warning, see §9b). **v2.4.0**: addons/plugins architecture overhaul (manifest v2.4.0, 4-level version guard, ModuleAddons UI bridge). **v2.3.0**: two-layer plugin system (module-addon vs plug-in), foundation/extension addon roles, module management panel.
> **How to run**: Double-click the launcher or `run.bat` → browser opens `http://127.0.0.1:5000` → edit data/params on the left, view results on the right. **Fully offline.**

## 1. Features

- **BKT core**: per-module 4-parameter model (PL0/Pt/Pg/Ps, defaults 0.30/0.15/0.20/0.10), standard forward-backward EM fitting (tol=1e-5, max_iter=100), recursion "predict → learn → observe-update"; "freeze parameters" option to skip fitting.
- **Text report** (FakeShellOutput): fitted parameters per module, class stats, per-student averages, group stats (weighted mean / variance / stddev), **warning list** (red → orange → yellow, with "suggested priority intervention").
- **3-tier warnings**: adjustable thresholds (default 0.75 / 0.65 / 0.55); triggered students are highlighted row-wise; interval inversion auto-clamped.
- **4-tier grades**: pie-chart classification (default 0.80 / 0.60 / 0.40), per-chart override, optional "follow warning settings".
- **True-vector charts**: 4 types (line / bar / student-rank bar / pie) via D3.js v7 native SVG; **click a bar/slice to pin a student detail popup** (touch-friendly), click blank area to close.
- **Vector export**: PNG (2× bitmap) / **SVG** (true vector, Illustrator-editable) / **PDF** (true vector, beta); export purification (hit-areas removed, highlights restored).
- **Data management**: 1–500 students (default 80), 1–60 items per module (default 8); 0/1 answers with erasing (counted as 0 but the erase mark is kept); config export in **JSON (new v3, more stable)** or **CSV (old v1, read-only compatibility)** — pick via dropdown; **v1.3.1: export opens the system Save dialog** (choose location / rename freely; json/csv only; cancel is not an error; falls back to direct download when unsupported) and is still archived into `exports/`; field-path errors; legacy CSV still importable.
- **Export file manager (v1.3.2: removed from UI)**: every export is still archived into `exports/` (official, long-term storage; whitelist-validated names); since v1.3.2 the **「Export files」list and rename controls are removed** — export now goes through the system Save dialog (v1.3.1), so the list UI is no longer needed. Backend archiving stays intact.
- **Snapshot cache (crash recovery)**: automatic snapshots (event-driven, 300 ms debounce — no polling) after config edits, a BKT run or new student data; `latest_snapshot.json` overwritten + `backup_timestamp.json` **rolling keep last 15**; 60 s idle fallback (switchable); **crash guard** (default on): save before exit/abnormal termination, and after an abnormal exit the next launch offers restore; **preview / pick any snapshot to restore**, **clear cache** button (v1.3.1: confirm dialog now really executes on OK, cancel really cancels); snapshot list is controlled by a pair of **unified "Expand all / Collapse all" buttons** (v1.3.2, replaces the per-item toggle; v1.3.3: collapse hides the **whole snapshot item** including name/icon, not just the action buttons; all items shown by default); snapshots are for recovery only — do not hand-edit.
- **Resource monitor**: CPU/memory/GPU usage (0.5s refresh); **display-only, never persisted or exported** (privacy gate).
- **Bilingual**: full zh/en UI, console output, chart axes/legends and CSV headers (Language dropdown).
- **Startup checks**: pretest environment check (Python 3.12 / deps / HTML5, heartbeat release) + selftest structure check (AST: layer purity / interfaces / frontend markers; v1.3.0 includes 9 `cache.*` interfaces).
- **Startup splash (v2.4.1)**: on launch (exe / run.bat / start_all.py), a borderless ~6.5 s, 15 fps, 1280x720 frame-by-frame brand animation (BKT V2.0 + Eternal Sofia V1.0 scenes) plays **before** the Pre-test window, with an async winsound jingle; **ESC / click skips immediately**, it auto-closes when finished; **zero third-party GUI dependency** (tkinter + winsound only, both Windows stdlib); missing frames/wav or a Tk failure are silently skipped and never block launch; bundled into the exe via `--add-data splash;splash` and also playable from the on-disk `splash/` folder.
- **Algorithm engine (v2.0.0)**: frontend algorithm foundation `static/kt/`: **registry KTR** (unregistered algorithms are refused), **pre-validation KTV** (core-argument completeness, result legality 0–1, NaN interception, standardized error codes), **modular algorithm sandbox KTS** (dual mode: main-thread by default for low-end devices, WebWorker lazy-loaded independent chunk for high-end; 60 s idle destroy, 30 s timeout fallback; **JS engine ≡ Python baseline, diff=0**).
- **Environment baseline (v2.0.0)**: **strict Python 3.12.x + amd64 baseline** (non-baseline versions refused for computation); optional **module-addons official module** (portable Python 3.12 + prebuilt wheels, distributed separately, not bundled into the main package); `/api/env_probe` 3-tier environment probe (system Python → official module → guided install).
- **License**: bilingual same-screen multi-license EULA on first launch (zh/en side by side, non-duplicated numbering, license links on separate lines), 10s countdown, localStorage + server-side `.license_accepted` dual record.

## 2. License (summary)

Educational research prototype, **multi-license**:

1. **CC BY-NC-SA 4.0** (Attribution-NonCommercial-ShareAlike): core modules, visual assets and brand materials — **strictly non-commercial**; derivatives must be shared under the same license.
2. **MIT**: auxiliary utilities (resource monitor, self-check, pre-check, headless launcher, build scripts, offline fallback page) — free to use/modify/distribute (incl. non-malicious commercial use) with copyright notice retained.
3. **Third-party dependencies**: pyBKT (MIT), Werkzeug (BSD-3-Clause), D3.js (ISC) — API calls only, no embedding or modification.

- CC BY-NC-SA 4.0: https://creativecommons.org/licenses/by-nc-sa/4.0/
- MIT License: https://opensource.org/licenses/MIT

## 3. Requirements & Dependencies

| Item | Requirement |
|:---|:---|
| OS | Windows (resource monitor relies on registry/wmic; non-Windows insufficiently tested) |
| Python | **3.12.x + amd64 (strict baseline since v2.0.0)**: non-3.12 refused for algorithm computation (`/api/env_probe`; official module install guided) |
| Required | `flask`, `numpy>=1.26` |
| Declarative checks | `scipy`, `pandas`, `scikit-learn`, `pyBKT` (not imported by the app, but pre-checked; missing blocks startup) |
| Optional | `psutil` (auto fallback) |
| Optional | **module-addons official module** (portable Python 3.12 + prebuilt wheels; drop next to the program folder for offline baseline regression) |
| Browser | Modern HTML5 (Edge / Chrome) |

## 4. Install & Run

```cmd
py -3.12 -m pip install flask numpy
py -3.12 -m pip install flask numpy -i https://pypi.tuna.tsinghua.edu.cn/simple   :: mirror for CN networks
:: optional full pre-check deps:
py -3.12 -m pip install scipy pandas scikit-learn pyBKT
```

Run: double-click `run.bat` (recommended), or `py -3.12 app.py`, or `launcher.pyw` / packaged exe. Port `127.0.0.1:5000`. Stop: close the console window / click "Stop" in the launcher.

## 5. Quick Use

1. Set student count (1–500) → 2. Add/edit modules (name, items 1–60, fill 0/1 answers, keep default params if unsure) → 3. Optional: stats / groups / charts / warnings → 4. Click **▶ Run BKT** → 5. Read FakeShellOutput, view charts in VectorGraphics tab (click bars/slices for details) → 6. Export charts (PNG/SVG/PDF) or CSV → 7. **Export Config** (pick JSON new / CSV old) — file is archived into `exports/` and listed (rename allowed); **Import Config** to restore → 8. **Crash insurance (automatic)**: edits / BKT runs trigger snapshots (300 ms debounce); after an abnormal exit the next launch offers "Restore latest snapshot"; the "Snapshot cache" area also has **save now / preview / restore / clear**.

## 6. Export Formats

| Format | Notes | Use for |
|:---|:---|:---|
| PNG | 2× bitmap | Word / PPT |
| **SVG** | true vector, fully editable | **papers / Illustrator** |
| PDF | true vector (beta); **no Chinese** (replaced by "·") | papers — use SVG for Chinese |
| CSV | score table (UTF-8 BOM) | Excel / statistics |

## 7. Directory (v2.0.0)

Core (do not modify casually): `bkt_core.py` (frozen algorithm), `registry.py`, `state.py`, `config_io.py`, `app.py`, `cache.py` (snapshot cache + export archive, 9 interfaces), `envprobe.py` (3-tier environment probe, v2.0.0). Peripheral: `pretest.py`, `selftest.py`, `resmon.py`, `i18n.py`, `launcher.pyw`, `run.bat`, `build.bat`. Runtime dirs: `cache/` (auto snapshots: latest + rolling 15 backups + clean.flag), `exports/` (user-exported official files; UI list removed in v1.3.2). Frontend (`static/`): `index.html`, `app.js` (HIGH RISK), `d3charts.js` (chart engine), `vexport.js` (vector export), `i18n.js` (dictionary), `license.js` (license dialog, 10s countdown), `d3.min.js` (D3 v7), `style.css`, `avatar.png`. Algorithm foundation (`static/kt/`, v2.0.0): `kt-registry.js` (KTR), `kt-validator.js` (KTV), `bkt-core.js` (JS port of frozen BKT, diff=0 vs Python), `kt-algorithms.js` (registration declarations), `kt-log.js` (bilingual report), `kt-scheduler.js` (KTS dual-mode), `kt-worker.js` (sandbox entry).

## 8. Architecture & Red Lines

Layered: UI (`app.py` + `static/`) → registry `REG.call(...)` → core (`bkt_core.py`) / state (`state.py`) / IO (`config_io.py`) / monitor (`resmon.py`) / cache (`cache.py`, new in v1.3.0). Three rules: interfaces must be registered; compute functions must be pure; global mutable state lives only in `state.py` (deep-copied out).

**Never modify `bkt_core.py` / `bkt-core.js` algorithms** (frozen since v1, hash-identical across versions; JS port mirrors Python line-by-line). In v2.0.0 the frontend calls algorithms ONLY through `KTS.dispatch("bkt.*")` (registry → validation → sandbox); unregistered algorithms are refused, illegal calls raise standardized errors, no silent failures, no page crashes. Frontend talks to backend only via HTTP APIs. New interfaces/files must update `selftest.py` constants. When docs and code conflict, **code wins**.

**Two data streams (v1.3.0)**: ① `cache/` = program-internal **temporary snapshots** (crash/power-loss recovery, not for hand-editing, one-click clear); ② `exports/` = user **manual exports** (official files for papers/analysis; v1.3.1+ exports go through the system Save dialog and are still archived to `exports/`; the UI list/rename controls were removed in v1.3.2). They are strictly separated.

## 9b. Kernel Defect-Fix Notice (v2.4.1)

> 🔴 KERNEL DEFECT-FIX NOTICE — v2.4.1. One of the very few explicitly authorized changes to the frozen kernel.

Previously, when every response in a skill block was WRONG (or all CORRECT), the default EM fitting (Freeze parameters off) could mis-rate an all-wrong student as mastered (single student, 8 all-wrong → P=0.7242, “Good”), regardless of class size. Root cause: parameter identifiability — all-same data carries no information, and the old loose bounds (guess/slip ≤ 0.60) let EM explain all-wrong answers as “mastered but always slipping”. Fix A tightens EM bounds to guess ≤ 0.30 / slip ≤ 0.10 (Baker/Corbett/Aleven) and skips EM on all-same blocks (`degenerate` tag) in both `bkt_core.py` (Python) and `bkt-core.js` (JS); Fix B emits a bilingual console warning and adds a Ps>0.30 safety net. After the fix all-wrong → 0.0252 (Fail), all-correct → 1.0 (Excellent), mixed data fits normally, and the two engines remain identical.

---

## 9. Regression

`PolarBluePanther_BKT_RegressionKit`: **638 assertions, 0 failures on v2.1.0** (v2.0.0 630 + new 8) (v1.3.0's 536 → v1.3.1's 567 → v1.3.2's 578 → v1.3.3: 16_cache_ui extended with whole-item-collapse assertions, 17_cache_fix_behavior updated to whole-item behavior). New/updated files: `tests/py/05_cache_interfaces.py`, `tests/js/16_cache_ui.js` (v1.3.3: collapse hides whole item, not just action buttons), `tests/js/17_cache_fix_behavior.js` (v1.3.1/v1.3.2/v1.3.3 fix behavior regression). Run: `py -3.12 run_tests.py --src <dir>`; override version assertion with `PBP_EXPECT_VER=2.1.0`. New tests: `tests/js/18_kt_registry_validator.js` (17), `tests/js/19_kt_engine_consistency.js` (9), `tests/py/20_python_env_baseline.py` (14), `tests/py/21_engine_verify_route.py` (11).

## 10. Version History

**v201 (v2.1.0) revision & robustness: ① pretest Python baseline back to lenient warning mode (version mismatch only warns; confirm to continue); ② safe mode after crash (front-end crash dialog calls /api/env_probe: portable Python found → "🛡️ safe mode enabled", otherwise warning → confirm to enter normally); ③ countdown 60→300 s, first page ping timeout 25→600 s; ④ add-on detection cards in pretest (recognizes PBP_Python_module_addon and module-addons folder names; official module tagged ⭐Official/⭐official, unofficial tagged 🌐Unofficial/🌐unofficial, shows module_version and availability); ⑤ exe single-instance guard (another same-name exe → alert "Error: another PolarBluePanther_BKT.exe is running…" and exit); ⑥ H5 console occupancy guard (port 5000 in use → alert "Error: another Polar Blue Panther BKT console is running…" and block start); ⑦ bug fix: envprobe only recognized `module-addons` folder name (extracted `PBP_Python_module_addon` was missed) — now both names are recognized with correct official/unofficial detection; ⑧ official add-on upgraded to v0.0.1 (manifest adds `official:true`, recognized as ⭐Official). Regression 630 → **638 assertions, 0 failures**.

**v200 (v2.0.0) frontend core-architecture major version: ① KTR algorithm metadata registry (unregistered = refused; kills global bare calls); ② KTV pre-validation (argument/result legality, standardized error codes); ③ KTS modular independent algorithm sandbox (WebWorker independent lazy chunk → main-bundle slimming; dual mode: low-end main-thread default, high-end worker on demand; 30 s timeout fallback, 60 s idle destroy; **JS ≡ Python dual-engine diff=0**); ④ **module-addons ecosystem** (portable Python 3.12 + prebuilt wheels, separately distributed, version-contract checked); ⑤ `/api/env_probe` 3-tier environment probe (strict system baseline → official module → guided install), non-baseline versions refused; ⑥ selftest extended (kt files / frontend markers / envprobe). No UI redesign, no new business features. Regression 579 → **630, 0 failures**.** → v2–v6 evaluation extension → v7–v9 engineering (i18n, license, pretest) → v10–v13 UX polish → **v100 (v1.0.0) architecture** (registry/state/resmon/selftest/privacy) → v110–v112 config refinement → v120–v123 vector charting (D3, true-vector export, click interaction, PDF beta declaration) → **v124 (v1.2.4) bilingual multi-license EULA + unified version numbers** → **v125 (v1.2.5) EULA fixes: same-screen bilingual terms, non-duplicated numbering, 10s countdown, license links on separate lines** → **v130 (v1.3.0) snapshot cache + crash recovery + export file management: new `cache.py` (9 interfaces), event-driven 300 ms debounced snapshots + 60 s idle fallback (switchable), latest overwrite + millisecond-timestamp rolling 15 backups (self-validated, traversal/illegal names rejected), crash guard default-on (sendBeacon save + abnormal-exit recovery prompt), config export in JSON (new v3) / CSV (old v1) archived into `exports/` (list/rename), UI below config area with dashed separator, bilingual + animations, regression kit extended to 536 assertions** → **v131 (v1.3.1) four bug fixes: ① "Save snapshot now" falsely reported "unknown error" — `saveSnapshotDebounced` lacked `return`, manual save never saw the real result; ② config export no longer dumps straight to Downloads — opens the **system Save dialog** (File System Access API: free location/rename, json/csv only, cancel ≠ failure; falls back to direct download when unsupported), still archived into `exports/`; ③ "Clear cache" confirm dialog actually did nothing — `setTimeout(0)` raced the Promise to `false`; replaced with an `onCancel` callback (cancel button / mask click), same fix for restore; ④ snapshot backup items had no **collapse** control — added an expand/collapse toggle (latest expanded, backups collapsed by default). Regression kit 536 → **567 assertions, 0 failures**.** → **v132 (v1.3.2) two items: ① since export now uses the system Save dialog, the **「Export files」button, export list and rename controls are removed** (the neighboring Export/Import config buttons stay; backend archiving stays — exports are still written into `exports/`); ② snapshot items no longer have per-item buttons — replaced with a pair of **unified "Expand all / Collapse all" buttons** (one click collapses all rows, another expands all; all rows expanded by default). Regression kit 567 → **578 assertions, 0 failures**.** → **v133 (v1.3.3) one item: the **"Collapse all" semantics are fixed** — collapsing now hides the **whole snapshot item (name/tag/icon/buttons)**, not just the action buttons (`.cache-item-btns` → `.cache-item`); "Expand all" restores every item. Regression kit 578 → **579 assertions, 0 failures**.**

## 10b. V2.0.0 Architecture Core

1. **Algorithm governance (3 layers)**: KTR registry — every algorithm must register before dispatch, unregistered = refused; only core metadata validated (ID/version/IO skeleton), extension fields kept, moderately rigorous. KTV pre-validation — legality, core-argument completeness, result legality (∈[0,1], NaN/empty/overflow intercepted); failures throw standardized `KT_VALIDATION_*` codes; no silent errors, no page crashes, logs retained. KTS scheduler — sole dispatch entry; dual mode (main-thread default for low-end, WebWorker lazy chunk for high-end); identical registry/validation/contract in both modes ⇒ identical results; sandbox never crashes the app (30 s timeout fallback), idle 60 s auto-destroy.
2. **module-addons ecosystem**: 3-tier environment probe — ① system Python strict baseline 3.12.x + amd64 + flask/numpy (non-baseline refused); ② local module-addons (manifest `module_version` contract 2.1.0 + portable Python integrity; mismatch/corruption → guided update); ③ no trusted environment → no crash, frontend sandbox fully usable, guided dialog (Option A install baseline Python / Option B download official module). Module is distributed separately (`PBP_Python_module_addon.zip`), never bundled into the main package; portable Python is process-scoped only (no PATH/registry changes), used solely for baseline regression; every module update must bump `module_version`.
3. **Common version questions** — see Chinese section 14.3 for the symptom table (non-3.12 detected, no trusted env, low-end lag, engine inconsistency).

## 10c. V2.4.0 Addon architecture innovation

**v2.4.0 core changes**: ① Create a new `addon_loader.py` (dual-layer loader: Addon + Plugin, replaces the old plugin_loader.py); ② Create a new `version_guard.py` (four-level bidirectional version verification: ==/>=, interval/||); ③ manifest v2.4.0 specification (`schema_version:"2.4.0"` is required, `addon_type:"module_addon"` / `plugin_type:"assembly_plugin"` Choose one of the two); ④ Primary school bridging Addon `pbp.primary_school_bridge_v1.0.0` (6 modules + five subject curriculum standards JSON) + five subject Plugin (English and Mathematics); ⑤ Gray box addon upgrade v0.1.0 (v2.4.0 specification + bridge linkage); ⑥ **Python portable environment addon upgrade v0.1.0** (`pbp.python_runtime`, base underlying module, can_disable=false, not hot-swappable, runtime daemon keeps file occupied, strict version binding `>=2.4.0,<2.5.0`). Permanently deprecates forward compatibility (reject directly without schema_version).
## 11. Known Limits

PDF has no Chinese glyphs (use SVG); iGPU GPU usage shows "not supported"; psutil optional; pretest declarative deps may block startup if missing; `.bat` files are pure ASCII; snapshot rolling backups capped at 15 (oldest auto-deleted; use `exports/` for archiving); `cache/` files are auto-maintained — do not hand-edit; fully offline.

## 12. Companion Docs (updated for v2.0.0: README / project_arch / CHECKLIST / maintenance manual / teacher manual / DEV_GUIDE / DEVICE_ADAPT)

- "PBP_BKT User & Maintenance Manual, bilingual"
- "PBP_BKT Teacher's Quick Guide, bilingual" (Teacher's Quick Guide, bilingual)
- project_arch.md + verification checklist

## 13. Copyright

© Polar Blue Panther. Educational research prototype; core parts licensed under **CC BY-NC-SA 4.0** (see §2 and the first-launch EULA dialog).

---

## v2.4.2 update (2026-09-20)

### Core changes
- **W1 kernel independence**: BKT inference kernel has been split into `panther-bkt-core/` independent directory, and the client calls port 5001 through HTTP
- **W4 capacity expansion**: maximum students 1024 / chunk 2048 / number of items 2048, supports large grid paging rendering
- **W3 student ID is editable**: Student ID supports custom prefixes (such as A01), pure numbers, and leading zeros
- **W5 stuck gate**: Second confirmation of large-scale capacity expansion, anti-slip
- **W2 official Addon slot**: Reserved for installation of Panther-Paw acquisition module and Eternal-Sofia AI inference engine

### Add official Addon
- **Panther-Paw v0.1.0**: Answer sheet OMR recognition + Vendor Excel adaptation + electronic marking desk
- **Eternal-Sofia v0.2.0**: Offline LLM inference engine + Eye-Of-Sleuth visual marking

### Technical architecture
- Dual-process architecture: client (5000) + independent core (5001)
- PBP-Bridge 1.0.0: Standalone command line bridge
- Complete v2.4.0 module protocol support

See `v2.4.2_更新说明.md` for details

---

<!-- ===== 中文原文 / Original Chinese Text ===== -->

# Polar Blue Panther BKT 知识追踪控制台（本地 Web 版）· v2.4.4-E 公开发布版

> **发布版声明（v2.4.4-E Release）**：本公开发布版**不包含任何 AI 大模型权重文件（.gguf）**。Eternal-Sofia 等模组的本地大模型能力需用户自行获取权重，并按 `addons\pbp.eternal_sofia_v0.2.0\models\README_MODELS.md` 的说明放置后启用；未放置权重时，BKT 计算、规则报告、文件导入导出等全部确定性功能不受影响，AI 润色自动降级为模板直出。

> **当前版本**：v2.4.4（`bkt_app_v244\`，正式版本化落地 2026-11-23 NA 修复与 2026-12-15 学号契约/校验补丁；版本号全模块统一为 2.4.4）
> **v2.4.4 修复**：将两项此前以「就地补丁、不升版本号」方式落地的修复正式纳入版本基线，不改任何 BKT 数学口径。① **NA 擦除态不再误当 0**（2026-11-23）：`static/app.js` 的 buildPayload 仅把 1/0 收入变长序列（null 跳过、不进入观测与 EM），`config_io.py` 的 CSV 缺行补 `None` 并更正提示文字；② **学号契约与校验修复**（2026-12-15）：`static/kt/kt-validator.js` 行长度规则由「必须等于 items」改为接受 `0..items`（压缩行契约：擦除/无观测格被剔除，仅超长 >items 报错），并新增每格 0/1 二元校验；`static/kt/bkt-core.js` 与 `panther-bkt-core/bkt_core.py` 新增 `resolveUid()` / `_resolve_uid()`，优先取 `payload.studentIds` 真实学号名册、缺省回退 `S##`，不再硬编码 `S01、S02…`；`static/app.js` 的 buildPayload 增加 `studentIds` 字段并动态渲染学号范围左端，`static/index.html` 左侧 `S01` 改为 `stuMin` 动态元素，`static/i18n.js` 学号升序示例去除硬编码，`config_io.py` 的编组/图表成员提示按真实名册渲染。③ **版本号统一**：`APP_VERSION`、各模块 `__version__`、`version_guard` / `addon_loader` / `envprobe` / `registry`、`panther-bkt-core` 的 `CORE_VERSION` 与 `manifest.core_version`、`pretest` 兜底版本统一为 `2.4.4`。
> **项目定位**：本地运行的教育研究工具 —— 贝叶斯知识追踪（BKT）计算 + 文本报告 + 真矢量图表 + 论文插图导出。
> **v2.4.3 修复/增强**：**撤销/重做**（Ctrl+Z / Ctrl+Y，纯内存双栈复用快照，不碰内核、不新增 IO）；**Office 快捷键**（保存 Ctrl+S 拉起下载窗、复制/剪切/粘贴等，浏览器保留键除外）；**Excel 式网格编辑**（活动格/选区/内部剪贴板、坐标 (x,y)、键盘录入与鼠标「单击循环 0/1/空」并存、选区限当前页、粘贴超出不自动扩容只提示）；**ModuleAddons 时序修复**（启动后立即点不再显示空白——模组扫描就绪后自动补载一次面板下拉）；**Pre-test/底座识别修复**（envprobe 适配带版本后缀的底座目录名 `PBP_Python_module_addon_v0.1.0` 与新 manifest 字段 `addon_version` / `python.embed_dir`，版本契约 0.0.3→0.1.0；pretest 插件检查 `app_version` 改为动态读取 app.py；自带内核 manifest/registry/server 版本号同步 2.4.3，消除 selftest 红线报错）。
> **v2.4.2 新能力**：**BKT 内核独立化**（`panther-bkt-core/` 独立进程，客户端只走本地 HTTP 端口，不再 import 内核）；**官方 Addon 适配槽**（Sofia v0.2.0「Eye-Of-Sleuth」视觉、Panther-Paw 采集台）；**学号可编辑**（允许字母前缀+数字、纯数字，导入导出往返）；**容量扩容 1024 学生 / 2048 组块·项·编组**，大网格分页渲染；**防手滑卡顿闸门**（单次变更 Δ>200 二次确认）。
> **v2.4.1 新能力**：**BKT 内核参数不可辨识退化修复**（全错/全对数据跳过 EM 并显著告警，详见 §九·补）。
> **v2.4.0 起**：addons/plugins 架构革新（manifest v2.4.0 规范、四级版本校验 `version_guard.py`、`addon_loader.py`、ModuleAddons 标签页 UI 桥接）。
> **v2.3.0 起**：**双层插件体系**（module-addon vs plug-in）+ **模组双角色分类**（🟩基础底座 / 🟢可选扩展）+ **模组管理面板** + **扩展模组状态持久化**（`module_states.json`）。
> **运行形态**：
> - **方式一（推荐）**：双击 `bkt_app` 目录下的 `PolarBluePanther_BKT.exe` → 启动器拉起 pretest 自检 → 同时启动 BKT 推理内核服务（端口 5001，独立进程沙箱）+ 主客户端（端口 5000）→ 浏览器自动打开。
> - **方式二**：双击 `bkt_app\run.bat` → 同上流程（需本机 Python 3.12 环境）。
> - **目录结构**：`bkt_app\`（主程序源码 + 启动器 exe）+ `PBP_Python_module_addon_v0.1.0\`（官方底座外挂模组，默认自带，与 bkt_app 同级；v2.2.0–v2.3.x 为 v0.0.2）。
> - **纯离线**，断网可用。

---

## 一、功能特性

| 能力 | 说明 |
|:---|:---|
| **BKT 核心计算** | 组块独立四参数模型（PL0 / Pt / Pg / Ps，默认 0.30 / 0.15 / 0.20 / 0.10），标准 forward-backward EM 拟合（tol=1e-5，max_iter=100），"先预测→再学习→再观测更新"递推推理；可勾选「冻结参数」跳过拟合直接用输入值 |
| **文本报告** | FakeShellOutput 仿 IDLE 终端输出：各模块参数（初始/拟合值/迭代次数）、全班统计、个人统计（普通/加权平均）、编组统计（加权平均/方差/标准差）、**预警名单**（红→橙→黄，含"建议优先干预"） |
| **三档预警** | 阈值可调（默认 0.75 / 0.65 / 0.55），评分表触发预警学生**整行标色**；配置区间反转自动钳制 |
| **四档等级** | 扇形图分类阈值（默认 0.80 / 0.60 / 0.40），可逐图表覆盖，支持「跟随预警设置」联动 |
| **真矢量图表** | 四类图表（折线 / 柱状 / 学生排序条形 / 扇形），D3.js v7 原生 SVG；**单击图元弹出常驻明细浮层**（触摸屏友好），点空白收起 |
| **矢量导出** | PNG（2 倍分辨率位图）/ **SVG**（真矢量，Illustrator 可编辑）/ **PDF**（真矢量，测试版）；导出前自动净化（移除命中区/还原高亮） |
| **数据管理** | 学生数 1~500（默认 80）、模块项数 1~60（默认 8）；0/1 作答可擦除（按 0 计算但保留擦除标记）；配置表 JSON（格式 v3，新版更稳定）/ **CSV（格式 v1，旧版兼容只读）** 双格式导出（下拉选择），字段路径级报错，旧版 CSV 仍可导入 |
| **导出配置表** | 手动导出 JSON（新版 v3）/ CSV（旧版 v1）双格式；**v1.3.1 起拉起系统保存对话框**（自选位置/重命名，仅限 json/csv，取消不算失败，浏览器不支持时降级下载）；服务端同时归档到 `exports/`（正式文件，长期存储，与快照缓存职责分离）。v1.3.2 起不再提供「导出文件」列表/重命名控件（导出已走系统保存窗） |
| **快照缓存（崩溃恢复）** | 修改配置 / 完成 BKT 计算 / 新增学生数据后**自动快照**（事件驱动，防抖 300ms，不轮询）；`latest_snapshot.json` 覆写 + `backup_时间戳.json` **滚动保留最近 15 份**；闲置 60s 兜底（可关）；**防止崩溃**（默认开）：关闭/异常退出前尽力保存，下次启动检测到异常退出自动弹恢复提示；支持**预览 / 挑选恢复**任一快照、**手动清除缓存**（确认后真正执行）；快照列表带**统一「全部展开 / 全部收起」按钮**（v1.3.2 起替代逐条按钮；v1.3.3 起收起=整条快照含名称/图标全部隐藏，默认全部展开）；快照仅供恢复，请勿手工编辑 |
| **资源监视** | CPU / 内存 / GPU 等占用展示（0.5 秒刷新），**仅本机显示，不落盘不导出**（隐私闸门强制剔除） |
| **中英双语** | 界面、FakeShell 输出、图表轴标签/图例、CSV 表头全量双语切换（标题栏 Language 下拉） |
| **启动自检** | pretest 环境自检（Python 3.12 / 依赖 / HTML5，心跳放行）+ selftest 结构自检（AST 检查分层纯度/接口/前端标记，v1.3.0 起含 cache 模块 9 个接口）；**v2.1.0**：Python 基线**宽松警告模式**（不符仅警告确认后继续）、确认倒计时 300s、网页超时 600s、**外挂模组识别卡片**（⭐官方 / 🌐非官方）、**H5 控制台占用检测**（5000 端口被占 → 阻断并提示）；**exe 运行占用检测**（另一同名 exe → 提示并结束）；**v2.2.0**：内核服务独立进程（端口 5001），去除前端沙箱模式开关（内核常驻不可关闭），双进程启动脚本 `start_all.py` |
| **启动片头 Splash（v2.4.1）** | 双击启动（exe / run.bat / start_all.py）时，**在 Pre-test 自检窗之前**播放约 6.5 秒、15fps、1280×720 的无边框逐帧品牌动画（BKT V2.0 + Eternal Sofia V1.0 两个场景），`winsound` 异步播放启动音；**ESC / 鼠标点击立即跳过**，播完自动关闭；**零第三方 GUI 依赖**（仅 `tkinter` + `winsound`，均为 Windows 标准库）；缺帧/缺 wav/Tk 初始化失败一律静默跳过，绝不阻断启动；exe 打包时 `splash/` 随 `--add-data` 内嵌，也可由磁盘 `splash/` 目录播放（见 §八） |
| **推理内核服务（v2.2.0 架构隔离）** | BKT 推理内核独立为 Flask 服务（`bkt_core_server.py`，端口 5001，仅监听 127.0.0.1，本地隔离沙箱，**常驻不可关闭**）；主客户端（端口 5000）仅通过 HTTP API 调用内核，**不 import、不拷贝、不打包任何内核代码**；客户端与内核为完全独立的两个程序，仅通过端口网络通信；**内核自 v2.4.3 起为作者私有闭源许可，客户端与内核各自独立授权**；内核完全可插拔，未来可无缝替换为 DKT 或其他私有商用内核，上层客户端/模组/界面全部无需改动；前端 kt/ JS 引擎保留作为参考与 fallback |
| **环境基线（v2.0.0）** | **Python 3.12.x + amd64 严格基线**（拒绝非标版本，保证结果可复现）；可选 **module-addons 官方模组**（便携 Python 3.12 + 预编译 wheel，独立分发不打入主包）；/api/env_probe 三级环境自检（系统 Python → 官方模组 → 引导安装） |
| **双层插件体系（v2.3.0）** | 外挂组件正式分两层：**module-addon（外挂模组，有注册表、用户可见）** 与 **plug-in（小型组件库，无注册表、用户不可见）**；依赖方向严格单向 **module-addon → plug-in**（plug-in 禁止反向引用模组、禁止嵌套依赖）；`plugin_loader.py` 双层加载器统一扫描 `module-addons/` 与 `plugin-libraries/`，按需加载/引用计数卸载 |
| **模组双角色分类（v2.3.0）** | module-addon 再按角色二分为 **🟩基础底座模组（foundation，启动时绑定、永远强制启用、不可禁用/不可热插拔）** 与 **🟢可选扩展模组（extension，运行时可热插拔启停）**；面板上 🟩 锁灰勾选、🟢 可勾选，plug-in 不显示 |
| **模组管理面板（v2.3.0）** | 原"算法引擎"区升级为模组管理面板：列出所有 module-addon，🟩底座锁灰、🟢扩展可勾选启停；禁用"正被其他模组依赖"的扩展时弹窗拦截并引导先关闭依赖方；依赖不满足时启用被拒并说明原因 |
| **状态持久化（v2.3.0）** | 仅 🟢扩展模组的启停状态写入 `bkt_app/module_states.json`（仅存 plugin_id↔布尔，不含用户数据/硬件信息）；启动自动恢复、改动原子写入；文件损坏自动回退默认（全部扩展启用）并备份 `.bak` |
| **用户许可** | 首次启动弹**中英双语同屏**分层开源授权协议（条款中英并排显示，编号不重复，协议链接分两行），**10 秒**倒计时后勾选进入；localStorage + 服务端 `.license_accepted` 双记录 |

---

## 二、版权与授权说明（四层分层授权体系）

本系统为**教育科研原型**，v2.2.0 起采用**进程级隔离架构 + 四层分层授权体系**（完整协议见首次启动弹窗，或 `EULA.md`、`LICENSE-*.md`）：

### 2.1 架构隔离说明

v2.2.0 起，BKT 推理内核运行在**独立进程**（`bkt_core_server.py`，本地隔离沙箱，端口 5001），与主客户端（`app.py`，端口 5000）完全分离。客户端与内核**仅通过 HTTP API 进行网络通信**，不存在代码级 import、共享内存、同进程运行、内核代码拷贝。

> **法律定性**：客户端与内核为各自独立授权（均为作者 PBP 私有许可），纯网络 API 调用互不传染。详见《架构隔离合规性确认报告》（`ARCHITECTURE_COMPLIANCE_REPORT.md`）。

### 2.2 四层分层授权

| 层级 | 模块 | 许可协议 | 说明 |
|:---|:---|:---|:---|
| **第一层** | BKT 推理内核（`bkt_core.py`、`bkt_core_server.py`） | **PBP 私有闭源许可（v2.4.3 起）** | 非商业教育/科研/演示使用；**闭源分发、不公开内核源码**；禁止逆向/反编译、商业使用、二次分发；商业用途请通过 GitHub（https://github.com/ALEKCE233）或哔哩哔哩（https://space.bilibili.com/393433555）联系作者授权。（v2.4.3 前为 AGPLv3 + 商业授权双许可） |
| **第二层** | PBP 主客户端（`app.py`、`static/`、`cache.py`、`config_io.py`、`state.py`、`resmon.py`、`envprobe.py`、`plugin_scanner.py`、`pretest.py`、`selftest.py`、`launcher.pyw`、`start_all.py`、打包构建脚本） | **PBP 自定义私有许可（闭源）** | 内测阶段完全闭源二进制分发，不公开任何客户端源码；公测阶段作者保留是否公开源码的最终决定权；仅限非商业学术/教学使用；禁止逆向、反编译、篡改、商用分发、二次售卖；必须保留原作者版权署名 |
| **第三层** | 全部官方/第三方外挂模组（`module-addons`） | **MIT License（永久不变）** | 官方模组：便携式兼容 Python 运行环境、LLM 数据分析解读模组（规划中）、三维矢量绘图与数据导出模组（规划中）、科大讯飞云设备适配 API 模组（规划中）、希沃教学设备云适配 API 模组（规划中）；第三方合规接入模组统一 MIT 开源；**注意**：模组代码为 MIT 完全开放，但模组调用 bkt_core 内核服务的行为仍受内核私有许可约束，不可绕过内核授权进行商用 |
| **第四层** | 全部静态资源与品牌素材（LOGO、品牌视觉、SVG 图表、界面皮肤、项目文档、使用手册、双语文案、论文配套展示素材） | **CC-BY-NC-SA 4.0** | 非商用、署名、相同方式共享 |

### 2.3 内核可插拔设计

内核服务采用标准化 HTTP API 契约，未来可无缝替换为：
- DKT（深度知识追踪）内核
- 其他私有商用内核
- 自研算法内核

替换内核后，上层客户端、模组、界面**全部无需改动**。替换后的内核适用其自身的许可协议，不影响本项目其他模块的许可。

### 2.4 第三方依赖声明

本项目仅动态链接第三方开源库，**仓库不包含任何第三方源码**，所有依赖版权归原作者所有。包括但不限于：

| 依赖库 | 协议 | 用途 |
|:---|:---|:---|
| pyBKT | MIT | BKT 参考实现 |
| NumPy | BSD 3-Clause | 数值计算 |
| Pandas | BSD 3-Clause | 数据处理 |
| Flask | BSD 3-Clause | Web 服务框架 |
| Werkzeug | BSD 3-Clause | WSGI 工具库 |
| D3.js | ISC | 前端矢量可视化 |

使用者需自行遵守各依赖原始开源协议。

### 2.5 协议链接

- **PBP 内核/客户端私有许可**：见 `LICENSE-CORE.md` / `LICENSE-CLIENT.md`（闭源，不公开源码）
- **MIT License**：https://opensource.org/licenses/MIT
- **CC BY-NC-SA 4.0**：https://creativecommons.org/licenses/by-nc-sa/4.0/
- **商业授权咨询**：通过 GitHub（https://github.com/ALEKCE233）或哔哩哔哩（https://space.bilibili.com/393433555）联系原作者 Polar Blue Panther

---

## 三、环境要求与依赖

| 项 | 要求 |
|:---|:---|
| 操作系统 | Windows（资源监视深度依赖注册表/wmic；非 Windows 未充分测试） |
| Python | **3.12.x + amd64（v2.0.0 起为严格基线）**：非 3.12 版本禁止参与算法计算（`/api/env_probe` 判定，可引导安装官方模组） |
| 运行必需 | `flask`、`numpy>=1.26` |
| 装饰性检查项 | `scipy>=1.11`、`pandas>=2.0`、`scikit-learn>=1.3`、`pyBKT`（主程序实际不 import，但 pretest 会检查，缺失拦截启动） |
| 可选 | `psutil`（资源监视优先采集，缺失自动降级） |
| 可选 | **module-addons 官方模组**（便携 Python 3.12 + 预编译 wheel，放程序目录旁即可离线基准回归/安全模式兜底）。**v2.2.0 起官方发布包默认自带**；v2.4.1 自带版本为 `PBP_Python_module_addon_v0.1.0\`（插件 id `pbp.python_runtime`，🟩底座模组，与 `bkt_app\` 同级，严格版本绑定 `>=2.4.0,<2.5.0`），空白机器免部署 |
| 插件目录（v2.3.0） | **`module-addons/`**（🟩底座/🟢扩展模组）与 **`plugin-libraries/`**（📦plug-in 组件库）；可放 `bkt_app/` 内部或同级，`plugin_loader.py` 自动扫描；`module_states.json` 由程序首次启动自动生成，无需手工创建 |
| 浏览器 | HTML5 现代浏览器（Edge / Chrome 优先） |

> ⚠️ 注意：**实际运行只需 flask + numpy**。pretest 对 scipy/pandas/sklearn/pyBKT 的检查属历史遗留的"声明式检查"，未装这些库会被拦截（已知缺陷，见第十三章）。

---

## 四、安装

```cmd
:: 1. 安装 Python 3.12（勾选 "Add Python to PATH"）

:: 2. 安装运行依赖
py -3.12 -m pip install flask numpy
::   学校网络装不上时加清华源：
::   py -3.12 -m pip install flask numpy -i https://pypi.tuna.tsinghua.edu.cn/simple

:: 3. 如需通过 pretest 完整自检（含装饰性检查项），再装：
py -3.12 -m pip install scipy pandas scikit-learn pyBKT
```

---

## 五、启动

v2.2.0 起采用**双进程架构**：BKT 推理内核服务（端口 5001）+ PBP 主客户端（端口 5000），两个进程独立运行，仅通过 HTTP API 通信。

**v2.2.0 起官方发布包默认自带**：
- `PolarBluePanther_BKT.exe`（bkt_app 目录下，启动器）
- `PBP_Python_module_addon_v0.1.0\`（官方底座外挂模组，与 `bkt_app\` 同级，含便携 Python 3.12 + 预编译 wheel 依赖，空白机器免部署；v2.2.0–v2.3.x 旧包名为 v0.0.2）

| 方式 | 操作 | 说明 |
|:---|:---|:---|
| 方式 1（推荐） | 双击 `bkt_app` 目录下的 **`PolarBluePanther_BKT.exe`** | 启动器拉起 pretest 自检 → 检测外挂模组 → 同时启动内核服务（5001）+ 主客户端（5000）→ 浏览器自动打开 `http://127.0.0.1:5000`。**空白机器可用**（外挂模组提供便携 Python） |
| 方式 2 | 双击 **`bkt_app\run.bat`** | pretest 自检 → 同时启动内核服务（5001）+ 主客户端（5000）→ 浏览器自动打开（需本机 Python 3.12 环境） |
| 方式 3 | `py -3.12 start_all.py` | 双进程启动脚本：同时启动内核服务和主客户端，等待端口就绪，自动打开浏览器，任一进程退出则终止另一个 |
| 方式 4 | 分别启动：`py -3.12 bkt_core_server.py` + `py -3.12 app.py` | 手动分别启动两个进程（调试用） |
| 方式 5 | 双击 `launcher.pyw` | 无黑窗后台启动 + 小控制窗（打开界面 / 停止服务） |

- 停止服务：关闭黑色命令行窗口，或点启动器控制窗"停止服务"。双进程模式下关闭任一进程会自动终止另一个。
- 端口：内核服务固定 `127.0.0.1:5001`（仅本地回环，不对外暴露）；主客户端固定 `127.0.0.1:5000`；pretest 临时服务从 `5055` 起找空端口。
- 首次启动流程：**启动片头 Splash（v2.4.1，约 6.5 秒，可 ESC/点击跳过）→ 环境自检 → 用户许可协议（10 秒倒计时后勾选同意）→ 主界面**。片头由 `launcher.pyw`（exe）/ `pretest.py`（run.bat）/ `start_all.py`（双进程）三入口统一播放，且通过环境变量 `PBP_SPLASH_SHOWN=1` 保证同一次启动只播一次。
- 内核服务状态：主界面"推理内核服务"区域显示内核服务在线状态（在线/未响应）、隔离模式（独立进程 5001）、授权类型（PBP 私有闭源）。

---

## 六、快速使用

1. **设置学生数量**（1~500，默认 80，学号 S01 起）；
2. **新增/编辑模块**（组块）：命名、设项数（1~60）、填 0/1 作答（点格子切换；橡皮擦可擦除）、设四参数（不懂保持默认）；
3. **可选设置**：个人统计（加权平均/权重）、编组统计（添加编组、选成员）、矢量图表（新建，选类型/数据源/及格线/排序）、预警设置（启用 + 三档阈值）；
4. 点 **▶ 运行 BKT** → 右侧 FakeShellOutput 看文字报告（拟合参数 / 统计 / 预警名单）；
5. 切到 **VectorGraphics** 标签看图表；单击柱子/扇区看学生明细，点空白收起；
6. **导出**：`⤒ 导出图表`（PNG/SVG/PDF）或 `⤓ 导出 CSV`（评分表）；
7. **保存现场**：`⤒ 导出配置表`（下拉选 JSON 新版 / CSV 旧版）→ 弹**系统保存对话框**自选位置/改文件名（仅限 json/csv），文件同时归档到 `exports/`；下次 `⤓ 导入配置表` 恢复；
8. **崩溃保险（自动）**：编辑数据 / 跑 BKT 后程序自动写快照（300ms 防抖），异常退出后再次打开会弹「恢复最近快照」提示；也可在「快照缓存」区域手动 **立即保存 / 预览 / 挑选恢复 / 清除缓存**，用「全部展开 / 全部收起」控制快照列表显示。

---

## 七、导出格式

| 格式 | 说明 | 适用场景 |
|:---|:---|:---|
| **PNG** | 2 倍分辨率位图 | 贴 Word / PPT |
| **SVG** | 真矢量：线条/柱体/扇区/文字均可独立编辑 | **论文插图 / Illustrator 二次编辑** |
| **PDF** | 真矢量（原生绘图操作符） | 论文插图；**测试版，不支持中文**（中文自动替换为「·」，建议用 SVG） |
| **CSV** | 评分表（UTF-8 BOM，Excel 直接打开） | 成绩单 / 统计分析 |

---

## 八、目录结构（v2.0.0）

```
bkt_app_v201\bkt_app\
├── run.bat                【启动脚本】pretest 自检通过后启动 app.py（纯 ASCII）
├── build.bat              【构建脚本】PyInstaller 打包启动器
├── launcher.pyw           【外围】无黑窗图形化启动器
├── pretest.py             【测试工具·启动前自检】环境/依赖/HTML5，心跳放行
├── pretest_nopython.html  【静态提示页】无 Python 时由 run.bat 打开
├── selftest.py            【测试工具·结构自检】AST 检查分层纯度/接口/前端标记（19 个必需接口）
├── app.py                 【核心·后端服务】Flask 路由（20 个）+ FakeShell 文本生成
├── bkt_core.py            【核心·算法层·禁止修改】BKT 纯函数（EM/推理/统计/预警）
├── config_io.py           【核心·配置 IO】JSON/CSV 生成解析校验 + 隐私闸门
├── cache.py               【核心·快照缓存/导出归档】save/list/preview/clear/status/标记 + exports 管理（9 接口）
├── i18n.py                【外围·后端词典】ZH/EN 文案\n├── envprobe.py            【核心·环境基线探测·v2.0.0】三级环境自检（系统 Python 基线 / module-addons 模组 / 引导文案），拒绝非标版本
├── registry.py            【核心·注册表】REG.call 唯一调用入口（必需接口 19 个）
├── state.py               【核心·状态层】默认数据 + 只读快照（唯一状态归属地）
├── resmon.py              【外围·资源监视】硬件/占用采集（仅本机显示）
├── plugin_scanner.py      【核心·插件扫描】v2.1.0 插件自检（v2.3.0 部分职责移交 plugin_loader.py）
├── plugin_loader.py       【核心·双层插件加载器（v2.3.0）】module-addon/plug-in 双层加载、依赖解析、注册表隔离、状态持久化
├── module_states.json      【运行期生成（v2.3.0）】🟢扩展模组启停状态持久化（首次启动自动生成；损坏自动回退默认并备份 .bak）
├── polar_blue_panther.ico 【资源】图标
├── splash\                【启动片头·v2.4.1】桌面品牌动画（零第三方依赖，仅 tkinter+winsound）
│   ├── splash_player.py   【外围】片头播放器（无边框/居中/15fps/音画同步/ESC跳过/静默兜底，S1–S9）
│   ├── Activate_Animation.wav  【资源】启动音（44.1kHz 立体声，异步播放）
│   └── frames\            【资源】98 帧 PNG（frame_001–098，15fps，1280×720）
├── README.md              【文档】本文件
├── cache\                 【运行期生成】自动快照：latest_snapshot.json + backup_时间戳.json（滚动 15 份）+ clean.flag
├── exports\               【运行期生成】用户导出正式文件（json/csv，长期存储）
├── module-addons\         【外挂模组目录（v2.3.0）】module-addon（🟩底座/🟢扩展）放这里
├── plugin-libraries\      【插件库目录（v2.3.0 新增）】plug-in 小型组件库放这里（无注册表、用户不可见、随上层模组自动加载/卸载）
└── static\
    ├── index.html         【前端·页面骨架】控制面板 + 双标签页 + 弹窗（配置区含导出/导入配置表 + 快照缓存，虚线分隔；v1.3.2 起无导出文件列表控件）
    ├── app.js             【前端 JS·高风险】交互主逻辑（91KB，含快照/崩溃恢复；导出走系统保存窗；v1.3.2 起快照列表用统一「全部展开/全部收起」按钮，已移除导出文件列表/重命名；v1.3.3 起收起=整条快照隐藏）
    ├── d3.min.js          【第三方库】D3.js v7（279KB，勿动）
    ├── d3charts.js        【前端 JS·高风险】D3 真矢量图表引擎（spec 中间层）
    ├── vexport.js         【前端 JS·高风险】矢量导出（SVG/PDF/PNG）
    ├── i18n.js            【前端词典】zh/en 文案\n    ├── kt\\                【前端算法底座·v2.0.0】注册表/校验/核心计算/日志/调度/沙箱 6 文件（见下文）
    ├── style.css          【前端样式】
    ├── license.js         【前端逻辑】许可弹窗（10 秒倒计时 + 双记录）
    └── avatar.png         【资源】头像\n\n`static/kt\\` 前端算法底座（v2.0.0，全部 2.1.0）：\n```\nkt-registry.js      【核心·注册表 KTR】唯一调度入口，未注册算法禁止运行\nkt-validator.js     【核心·前置校验 KTV】入参完整性/结果合法性，标准化错误码\nbkt-core.js         【核心·算法纯函数】BKT JS 移植（与 bkt_core.py 逐行对应，diff=0）\nkt-algorithms.js    【核心·注册声明】7 个 bkt.* 算法元数据注册（页面/沙箱/测试共用）\nkt-log.js           【外围·前端报告生成】FakeShell 双语输出（与 i18n.py 对齐）\nkt-scheduler.js     【核心·调度器 KTS】双模式 main/worker，懒加载/闲置销毁/超时降级\nkt-worker.js        【沙箱入口】importScripts 组装自治算法单元（独立 Chunk，懒加载）\n```
```

---

## 九、架构简览（维护者必读）

```
上层 UI（app.py + static/） → REG.call("接口名", ...) → 注册表 registry.py
  → 计算层 bkt_core.py（纯函数） / 状态层 state.py（唯一状态归属地）
  → IO 层 config_io.py（配置读写+隐私闸门） / 监视层 resmon.py
  → 缓存层 cache.py（快照缓存 + 导出归档，v1.3.0 新增）
前端：app.js → KTS.dispatch("bkt.*") → 注册表 KTR → 前置校验 KTV → bkt-core.js（主线程或 WebWorker 沙箱）→ 结果回传；图表：d3charts.js（buildSpec/render）→ vexport.js（导出）\nPython 基准：envprobe.py 三级探测 → REG.call（bkt_core.py 冻结算法）→ /api/engine_verify 结果与前端双引擎比对（diff=0）
```

**三条铁律**：① 对外接口必须注册进注册表，禁止上层裸调用底层函数；② 计算函数必须纯函数（不读写全局状态）；③ 全局可变状态只存在于 `state.py`，对外返回深拷贝。

**核心红线**：禁止修改 `bkt_core.py` 算法逻辑（自 v1 冻结，17+ 版本哈希零改动）；前端只能经 HTTP API 访问数据；新增接口/文件须同步 `selftest.py` 的 `REQUIRED_INTERFACES` / `STATIC_FILES` / `FRONTEND_MARKERS`；文档与代码不一致时以代码为准。

**两条数据流（v1.3.0）**：① `cache/` = 程序后台自用的**临时自动快照**（崩溃/断电恢复，不交给用户编辑，可一键清除）；② `exports/` = 用户**手动导出**的正式文件（论文/数据分析用；v1.3.1 起导出走系统保存对话框，归档仍自动写入 exports/）。二者职责分离，互不混用。v1.3.2 起 UI 不再提供导出文件列表/重命名（后端归档接口保留）。

> 详细红线清单（16 条）与扩展规范见《用户使用与维护手册》第十章。

---

## 九·补、⚠️ 内核缺陷修复标注区（v2.4.1，显著告知，请勿删除）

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

## 十、回归测试

配套工具包 **PolarBluePanther_BKT_RegressionKit**（随项目交付）：

```cmd
:: Tier A（零依赖）+ Tier B（需 jsdom）= 630 项断言（v2.0.0 实测）
cd PolarBluePanther_BKT_RegressionKit
py -3.12 run_tests.py --src C:\path\to\bkt_app_v201\bkt_app
:: 验证非 1.3.2 版本时用环境变量覆盖版本断言：
:: set PBP_EXPECT_VER=1.3.1
```

v2.0.0 源码实测基线：**630 项 0 失败**（v1.3.3 的 579 项 + 新增 51 项：18 注册表/校验 17 项、19 双引擎一致性 9 项、20 环境基线 14 项、21 引擎基准 11 项）。工具包测试：`tests/js/18_kt_registry_validator.js`、`tests/js/19_kt_engine_consistency.js`、`tests/py/20_python_env_baseline.py`、`tests/py/21_engine_verify_route.py`；版本断言默认值已升至 2.1.0。

---

## 十一、版本历史

| 版本 | 主线 |
|:---|:---|
| v2→v6 | 评价扩展：个人/编组统计 → 配置持久化 → JSON 配置 → 三档预警 + 图表 |
| v7→v9 | 工程化：前端引用修复 → 全栈中英 i18n + 许可 + 启动器 → 启动前自检 pretest |
| v10→v13 | 体验打磨：许可接受机制 → 点击穿透/动画修复 → 学生排序条形图 |
| **v100（v1.0.0）** | 架构基建：注册表 + 状态隔离 + 资源监视 + 结构自检 + 隐私闸门 |
| v110→v112 | 配置细化：全局等级 → 逐图表等级 → 跟随预警联动；导出格式可选 |
| v120→v123 | 矢量图表化：Chart.js→D3 真矢量、渲染布局与 PDF 精度、单击交互与导出净化、PDF 测试版声明 |
| **v124（v1.2.4）** | **许可协议更新**：中英双语分层开源授权（CC BY-NC-SA / MIT / 第三方声明）+ 4 条使用条款 + 协议链接 + 双语勾选框；六模块版本号统一 1.2.4（修复版本号分裂） |
| **v125（v1.2.5）** | **许可协议修订**：① 条款正文**中英双语同屏**显示（不再跟随语言切换）；② 修复 `<ol>` 自动编号与文案手写编号重复（"1.1.CC BY-NC-SA"→"1. CC BY-NC-SA"）；③ 勾选倒计时 **5 秒 → 10 秒**；④ 协议链接（CC BY-NC-SA / MIT）**分两行**显示；字典清理（协议正文键静态化，界面文案键保留） |
| **v130（v1.3.0）** | **快照缓存 + 崩溃恢复 + 导出文件管理**：新增 `cache.py`（9 接口，快照保存/列表/预览/清除/状态/标记 + 导出归档/列表/重命名）；事件驱动防抖 300ms 自动快照 + 闲置 60s 兜底（可关）；latest 覆写 + 毫秒时间戳滚动备份 15 份（自校验坏数据不落盘，路径穿越/非法名拦截）；防止崩溃（默认开，sendBeacon 卸载保存，异常退出后二次启动弹恢复提示）；导出配置表支持 JSON（新版 v3）/ CSV（旧版 v1）双格式并归档到 `exports/`（列表浏览/重命名）；UI 置于配置区下方虚线分隔，中英双语 + 交互动画；回归工具包新增 cache 测试（536 项全过） |
| **v131（v1.3.1）** | **修复 v1.3.0 四个 bug**：①「立即保存快照」报"未知错误"——`saveSnapshotDebounced` 缺 `return`，手动保存永远拿不到结果（实际已保存）；② 导出配置表不再直接落 Downloads——优先拉起**系统保存对话框**（File System Access API，可自选位置/重命名，仅限 json/csv，取消不算失败；浏览器不支持时降级原下载）并继续归档 `exports/`；③ 「清除缓存」二次确认后实际没清——确认弹窗用 `setTimeout(0)` 抢答导致 Promise 恒 false，改用 `onCancel` 回调（取消按钮/点击遮罩均走取消路径），恢复快照同款修复；④ 快照备份条目缺**收起按钮**——新增展开/收起按钮（默认最新展开、备份折叠）。回归工具包 536 → **567 项 0 失败** |
| **v132（v1.3.2）** | **迭代 v1.3.1 两项**：① 导出已走系统保存对话框，**删除「导出文件」按钮、导出文件列表与重命名控件**（保留旁边的导出配置表/导入配置表；后端归档接口保留，导出仍自动写入 `exports/`）；② 快照列表不再每条单独按钮，改为**统一「全部展开 / 全部收起」按钮**（一键收起全部、再按展开全部，默认全部展开）。回归工具包 567 → **578 项 0 失败** |
| **v200（v2.0.0）** | **前端核心架构革新大版本**：① 算法元数据注册表 KTR（未注册禁止调度，杜绝全局裸调用）；② 前置校验 KTV（入参/结果合法性，标准化错误码，不静默报错）；③ 模块化独立算法沙箱 KTS（WebWorker 独立 Chunk 懒加载，主包瘦身；双模式高低配自适应：低配默认主线程、高配手动开沙箱；超时 30s 降级、闲置 60s 销毁；JS 与 Python 双引擎 diff=0）；④ **module-addons 外挂模组生态**（便携 Python 3.12 + 预编译 wheel，独立分发不打入主包，版本契约校验）；⑤ `/api/env_probe` 三级环境自检（系统 Python 严格基线 → 官方模组 → 引导安装），拒绝非标版本；⑥ selftest 扩展（kt 文件/前端标记/envprobe）。**不做 UI 重构、不新增业务功能**。回归 579 → **630 项 0 失败** |
| **v201（v2.0.1）** |
| **v210（v2.1.0）** | **PBP 开源插件标准沟通协议**：① 新增 `plugin_scanner.py`（插件扫描/版本覆盖/依赖拓扑/循环依赖/冲突/完整性/签名校验全套自检）；② pretest 集成插件自检卡片（官方⭐/社区🌐/未签名🔖/签名异常⚠️、完整性橙色告警卡、未知文件提示、循环依赖/冲突告警）；③ 官方插件白名单（`pbp.python_module_addon` 签名 `PBP-OFFICIAL-PYTHON-ADDON`）；④ 插件依赖系统（版本区间/多层嵌套/循环依赖整条链禁用）；⑤ 插件冲突检测（互相冲突全部禁用）；⑥ 未知文件检测（既不属于主程序也不属于可识别插件 → 弹窗提示检查协议格式）；⑦ 官方模组升级 **v0.0.2**（规范化 manifest：plugin_id/signature/dependencies/conflicts/permissions/files 哈希清单，向下兼容 v0.0.1）；⑧ 清理 envprobe.py 残留死代码。回归 656 → **670+ 项 0 失败** | **修订与健壮性增强**：① pretest **Python 基线自检回调宽松模式**（版本不符仅警告，确认后继续启动）；② **崩溃后重启自动安全模式**（前端崩溃弹窗联动 /api/env_probe：识别到外挂便携 Python → 提示「🛡️ 已启用安全模式」并进入；未发现 → 警告「⚠️ 未发现外挂套件」确认后正常进入）；③ pretest 确认倒计时 **60→300 秒**、网页首次连接超时 **25→600 秒**；④ pretest 新增**外挂模组识别卡片**（识别 PBP_Python_module_addon / module-addons 两种目录名；官方模组标 **⭐官方 / ⭐Official**，非官方标 **🌐非官方 / 🌐Unofficial**，显示 module_version 与可用状态）；⑤ **exe 运行占用检测**（打包 exe 检测到另一同名 exe → 弹窗「错误：另一个PolarBluePanther_BKT.exe正在运行…」并结束进程）；⑥ **H5 控制台占用检测**（pretest 检测 5000 端口被占用 → 弹窗「错误：另一个PolarBluePanther_BKT控制台正在运行…」并阻断启动）；⑦ **修复 envprobe 只认 `module-addons` 目录名 bug**（解压后目录名 `PBP_Python_module_addon` 不被识别 → 现兼容两种命名并正确官方/非官方识别）；⑧ 官方模组升级 **v0.0.1**（manifest 增 `official:true`，可被识别为 ⭐官方）。回归 630 → **638 项 0 失败** |
| **v133（v1.3.3）** | **迭代 v1.3.2 一项**：「全部收起」语义修正——**收起 = 整条快照（含名称/标签/图标）全部折叠隐藏**，不再只是隐藏操作按钮（`.cache-item-btns` → `.cache-item`）；「全部展开」恢复显示全部条目。回归工具包 578 → **579 项 0 失败** |
| **v241（v2.4.1）** | **🔴 BKT 内核缺陷修复（参数不可辨识退化；极少数经授权修改冻结内核）**：全错/全对数据零信息、旧版 EM 把 P(guess)/P(slip) 上限放到 0.60 过松，全错被误判“掌握”（单生 8 项全错 P=0.7242/良好，与人数无关）。修复 A：边界收紧为 guess≤0.30、slip≤0.10（Baker/Corbett/Aleven），新增全对/全错退化检测（命中跳过 EM、沿用初始参数、结果标 `degenerate`），Python `bkt_core.py` 与 JS `bkt-core.js` 双引擎同步；修复 B：`app.py`/`kt-log.js` 消费退化标记输出橙色双语告警 + 非基线内核 Ps>0.30 安全网。修复后全错→0.0252（不及格）、全对→1.0（优秀）、混合正常、双引擎 diff=0。详见《project_arch.md》§5.3b 与各文档“内核缺陷修复标注区”。 |
| **v241 启动片头（v2.4.1）** | 新增桌面启动片头 `splash/`：双击 exe / run.bat / start_all.py 后，先于 Pre-test 播放约 6.5 秒无边框品牌动画（BKT V2.0 + Eternal Sofia V1.0 两场景，98 帧 15fps PNG + 异步 wav），ESC/点击跳过、播完自动关闭、12 秒硬看门狗；**零第三方 GUI 依赖**（tkinter+winsound），任何素材缺失/初始化失败静默跳过；三个启动入口统一播放，`PBP_SPLASH_SHOWN=1` 防重复；`build.bat` 加 `--add-data splash;splash` 内嵌片头；`plugin_scanner.py` 把 `splash/` 列入主程序核心目录白名单（不计为未知文件）。修复打包坑：片头模块改为只用 `os.listdir`（不 import `glob`），避免 PyInstaller 动态加载为 data 时漏掉 `glob` 导致 `ModuleNotFoundError` |
| **v241 启动链路修复（v2.4.1）** | 修复三个启动相关 BUG：① **片头不播放**——`splash_player.py` 升级后预检函数改名 `_resolve_assets()`/`_resolve_frames()`，但 `launcher.pyw` 仍调用旧名 `_resolve_assets()`，AttributeError 被 `play_splash` 静默吞掉；已补回入口并加 `_force_show()` 可见性保险。② **Pre-test 一闪而过**——双击 exe 时 OS 把启动连点/窗口激活误投递为落在"确定"按钮上的真实鼠标点击；已在 `pretest.py` 前后端双保险（`GRACE_SECONDS=6` 启动宽限，按钮倒计时禁用、前端 finish 守卫、服务端 `/confirm` 在首连 6s 内一律忽略，打开 URL 加毫秒 nonce + `--new-window`，加载末尾焦点移到 body）。③ **模型生命周期**——Eternal-Sofia 严格懒加载（仅点"加载/切换模型"才起 5010，面板打开不加载，关闭/刷新页面即卸载），新增孤儿进程清理 `cleanup_orphan()`（`on_load` 回收）、`POST /api/addon/page_close`、`atexit` 关闭；修正 `is_port_in_use()` 把空闲端口的非阻塞 `WSAEWOULDBLOCK(10035)` 误判为占用（**只信 netstat LISTENING**）。针对"真正关闭标签页时 `sendBeacon` 被浏览器丢弃"的残余漏洞，新增 **UI 存活心跳（每 10s `POST /api/addon/heartbeat`）+ 后端看门狗（40s 无心跳自动 `stop_server`）**；内部 SPA 标签切换不触发。详见《DEV_GUIDE.md》§10.4。 |
| **v241 收尾微调（v2.4.1）** | ① **Pre-test 防误点宽限 6 秒 → 1 秒**（`pretest.py GRACE_SECONDS=1`，前端首拍 tick 约 1s 启用按钮，服务端 `/confirm` 仍在首连后 1s 内忽略；已额外补 `GRACE<=0` 时按钮也能启用的防御）。② **构建产物纳入白名单**：`plugin_scanner.py` 新增 `BUILD_ARTIFACT_DIRS={build,dist}` 与 `.spec` / `.bak` / `*.old_*bak` 后缀/正则识别，PyInstaller 的 `build/`、`dist/`、`PolarBluePanther_BKT.spec`、旧 exe 备份 `PolarBluePanther_BKT.exe.old_*bak` 不再误报为「未知文件」。③ **「拉起 H5 短暂无服务」经冷启动实测确认为修复期间的短期现象，非真 bug**：5000 于 3.33s、5001 于 3.37s 同时就绪（`ensure_core_server()` 先阻塞到内核健康才放行客户端），首个 HTTP 200 约 3.4s，复刻 launcher 的 raw socket 连通后首个请求 74ms 即 200、连续 10 次 `/api/defaults` 全 200（15–17ms），干净双击 exe 无就绪竞争；之前的无服务是反复重启 app.py 而已开标签页断连所致。④ 回归套件对齐 v2.4.1（版本契约常量、envprobe 契约动态读取、pretest 用例按 1s 宽限持续心跳），全量 **322 项 0 失败**。exe 已用最新 pretest 重建（`dist/PolarBluePanther_BKT.exe` 覆盖根目录）。 |

| **v242（v2.4.2）** | **BKT 内核独立化 + 官方 Addon 适配 + 可编辑学号 + 容量扩容**：**W1 内核独立**：BKT 推理内核拆为 `panther-bkt-core/` 独立 Flask 服务（端口 5001，本地隔离、仅 API），自带 `manifest.json`（kind=pbp.kernel_core、core_version=2.4.2、bktcommand.available=true）与 `core_cli.py`（`--version`/`info`/`run`（mini-io-schema-v1 批量，兼容 BOM）/`serve`）；客户端不再 import/同进程/共享内存，Pre-test 把内核列为强制项（无内核报⛔并退出），扫描器单独归类 kernel_core 不进插件列表，移除根目录同进程死回退。**W2 官方 Addon 适配槽**：官方白名单/适配槽就位，新增 Eternal-Sofia v0.2.0（Eye-Of-Sleuth 视觉插件、思考/流式/GPU/多模型切换）与 Panther-Paw v0.1.0（OMR/阅卷平台 Excel/匿名电子阅卷三通道 + 可配置采集台）。**W3 学号可编辑**：主数据网格首列学号直接编辑，正则 `^[A-Za-z]*[0-9]+$`（允许纯数字、末位必数字、≤16 字符），非法/重复回退原号，新增学生自动顺延；CSV/JSON 名册段端到端往返（自定义号不错位）。**W4 容量扩容**：学生上限 1024、组块/项/编组上限 2048（前后端、CSV/JSON 全部钳制），大网格改 200 行×60 列窗口分页（分页状态按模块独立，不丢表头/数据行）。**W5 卡顿闸门**：单次规模变更 Δ>200 弹二次确认（学生/项/组块/手动导入均拦，崩溃恢复不拦），双语文案。另：`selftest.py` 新增 v2.4.2 一致性检查（上限/闸门/种子非回归/学号正则/内核版本，含正/反例）；修复 `setStuId` 调用不存在的 `renderAll`、若干文件 BOM 导致 Pre-test 报 U+FEFF 等缺陷。 |
| **v243（v2.4.3）** | **撤销/重做 + Office 快捷键 + Excel 式网格编辑 + Pre-test/底座识别修复**：**① 撤销/重做**：Ctrl+Z / Ctrl+Y（及工具栏 undoBtn/redoBtn），纯内存双栈复用现成 buildSnapshot/applySnapshot，不碰内核、不新增 IO；**② Office 快捷键**：Ctrl+S 拉起配置表下载窗、Ctrl+C/X/V、Ctrl+A（当前页）、Ctrl+D 向下、Ctrl+Alt+R 向右（避开浏览器保留 Ctrl+R）、Ctrl+G 跳转、Ctrl+F 查找、Alt+= 统计等（浏览器保留键 Ctrl+W/N/T/R、F5/F12 等除外）；**③ Excel 式网格**：活动格/选区/内部剪贴板，坐标 (x,y)（x=项/列、y=学生行，内部 0-based、界面 1-based、附学号），鼠标「单击循环 0/1/空」与键盘录入并存，选区第一版限当前页，粘贴超出不自动扩容、只提示并贴能放下部分；**④ ModuleAddons 时序修复**：启动后立即点 ModuleAddons 不再空白——loadModules 成功后自动补载一次面板下拉；**⑤ Pre-test/底座识别修复**：envprobe 适配带版本后缀目录名 `PBP_Python_module_addon_v0.1.0`（前缀匹配 + manifest 防呆）与新 manifest 字段 `addon_version` / `python.embed_dir`，版本契约 0.0.3→0.1.0，底座正确识别为 ⭐官方；pretest 插件检查 `app_version` 改为动态读取 app.py（不再硬编码 2.4.2）；自带内核 manifest/registry/bkt_core_server 版本号同步 2.4.3，消除 selftest「内核版本不一致」致命报错。实测结构自检通过、底座 official=true、插件 overall_ok=true。 |
> 版本号规则：v100=1.0.0，v110=1.1.0，…，v120=1.2.0，v121=1.2.1，v122=1.2.2，v123=1.2.3，v124=1.2.4，v125=1.2.5，v130=1.3.0，v131=1.3.1，v132=1.3.2，v133=1.3.3，v200=2.0.0，v201=2.1.0。目录版本号不连续（缺 v4/v12/v113-v119/v126-v129/v134-v199）。

---

## 十二、已知限制

| 项 | 说明 |
|:---|:---|
| **PDF 汉字** | PDF 内置 Times 标准字体无中文字形，导出自动切英文标签（测试版）；需中文用 **SVG** |
| **GPU 使用率** | 核显无通用占用率接口，显示「不支持获取」而非报错 |
| **psutil** | 可选依赖，缺失自动回退系统原生接口 |
| **pretest 装饰性依赖** | 未装 scipy/pandas/sklearn/pyBKT 会被 pretest 拦截（尽管主程序不用） |
| **.bat 编码** | 脚本全部纯 ASCII（中文在 GBK 代码页会被撕碎） |
| **快照备份上限** | 滚动备份最多保留 15 份，超出自动删除最旧（防磁盘膨胀）；正式存档请用 `exports/` 导出 |
| **快照非手动编辑对象** | `cache/` 内文件由程序自动维护，手工改动可能导致恢复失败；请用「快照缓存」区域的预览/恢复/清除功能操作 |
| **离线** | D3、字体、图标全部本地内置，断网可运行 |

---

## 十三、配套文档

| 文档 | 内容 |
|:---|:---|
| 《PBP_BKT 用户使用与维护手册》 | 许可协议全文、模块详解、数据流、部署、故障定位、回归、红线与扩展规范（中英双语） |
| 《PBP_BKT 教师使用手册》 | 面向教师的通俗上手指南（中英双语） |
| project_arch.md | 顶层架构文档 + 独立校验清单 |
| DEV_GUIDE.md | 开发规范（V2.0.0 起，V2.0.1 同步：宽松自检/模组识别/占用检测/安全模式；V2.1.0 新增：PBP 开源插件标准沟通协议，注册表/校验/沙箱红线，中英双语） |
| DEVICE_ADAPT.md | 高低配设备适配说明（V2.0.0 起，V2.0.1 同步：宽松自检倒计时300s/超时600s/安全模式；V2.1.0 新增：插件系统不影响设备适配、低配保流畅/高配保稳定，中英双语） |

---

## 十四、V2.0.0 架构核心（维护者必读）

### 1. 算法治理三层：注册表 → 前置校验 → 沙箱

- **KTR（kt-registry.js）**：全局统一算法注册中心。所有算法（BKT，后续 DKT 等）必须完成注册方可调度；未注册算法禁止运行。仅校验影响运行与计算精度的核心元数据（唯一 ID / 版本 / 入参出参基础结构），保留扩展字段，适度严谨、拒绝过度工程。
- **KTV（kt-validator.js）**：调度前最小必要前置校验——调用合法性、核心入参完整性（学生序列/答题数据/知识点维度）、计算结果合法性（掌握概率 ∈[0,1]、拦截 NaN/空值/溢出）。校验失败抛**标准化错误码**（KT_VALIDATION_*），前端友好弹窗，禁止静默报错、禁止页面崩溃。
- **KTS（kt-scheduler.js）**：唯一调度入口。双模式：低配默认主线程（`localStorage pbp_use_worker=false`）、高配可手动开 WebWorker 沙箱（独立 Chunk 懒加载）。两模式共用同一注册表/校验/出入参契约，**计算结果完全一致**。沙箱异常不炸主应用（超时 30s 降级主线程），闲置 60s 自动销毁释放资源。

### 2. module-addons 外挂模组生态（环境基线）

| 优先级 | 环境 | 判定 |
|:---|:---|:---|
| 1 | 本机系统 Python | 推荐基线 3.12.x + amd64 + flask/numpy；**v2.0.1 起改回宽松模式**：非基线版本（如 3.11/3.13）仅警告，用户确认后继续启动 |
| 2 | 本地 module-addons 模组 | manifest 版本契约（v2.4.1 底座模组为 `pbp.python_runtime` 0.1.0，兼容主程序 `>=2.4.0,<2.5.0`）+ 官方签名 + 便携 Python 完整性；版本不匹配/损坏 → 判定失效引导更新；崩溃后重启的安全模式自动启用该模组 |
| 3 | 无可信环境 | 不崩溃不退出：基础前端引擎完全可用；依赖 Python 的功能弹防呆引导（方案 A 装基线 Python / 方案 B 下载官方模组） |

- 模组独立分发（v2.4.1 为 `PBP_Python_module_addon_v0.1.0`，插件 id `pbp.python_runtime`，v2.4.1 官方发布包默认自带）、独立版本、**不打入前端主包**。
- **安装方式**：解压后将模组文件夹放在 **`bkt_app/` 的同级目录**（推荐，即总目录下与 bkt_app 平级），或放在 `bkt_app/` 目录内部——两种位置程序都能识别。
- 便携 Python 用于**基准回归/结果比对与安全模式兜底**；v2.2.0 起 BKT 业务推理由独立内核进程（5001）承担，前端 JS 引擎（主线程）作为参考与 fallback，职责隔离。
- 便携 Python 为**进程级临时环境**：不修改系统 PATH、不写注册表，用完无残留。
- 每次更新模组必须升级 manifest `module_version`，主应用严格校验，防新旧混用。

### 3. 用户常见版本问题

| 现象 | 原因 | 处理 |
|:---|:---|:---|
| 环境自检显示"当前 Python 版本未经官方基线测试" | 本机是 3.13/3.11 等非 3.12 版本 | 安装 Python 3.12.x（amd64），或下载官方 module-addons 模组放程序目录旁 |
| 点了「环境自检」显示"未找到可信 Python 环境" | 无系统 3.12 + 无模组 | 按弹窗方案 A / 方案 B 操作即可（基础功能不受影响） |
| 浏览器很卡 / 高密度计算 UI 阻塞 | 前端 JS 引擎默认主线程运行；v2.2.0 起界面已移除沙箱开关（常驻不可关闭的是 5001 内核独立进程） | 大班级分批运行；必要时由维护者在 `kt-scheduler.js` 中以程序方式启用 Worker（无界面开关，见 DEVICE_ADAPT.md） |
| JS 引擎与后端结果不一致（理论不会发生） | 版本/环境被改动 | 跑回归工具包 19 号双引擎一致性测试；确认 bkt_core.py / bkt-core.js 未被修改 |

---

## 十五、版权

© Polar Blue Panther。本系统为教育科研原型，核心部分采用 **CC BY-NC-SA 4.0** 协议（详见第二章与首次启动协议弹窗）。

---

# English Version

# Polar Blue Panther BKT Knowledge Tracing Console (Local Web Edition)

> **Current version**: v2.4.1 (`bkt_app_v241\bkt_app\`)
> **What it is**: A local educational research tool — Bayesian Knowledge Tracing (BKT) computation, text reports, true-vector charts and paper-ready figure export.
> **v2.4.1**: BKT kernel parameter-identifiability degeneracy fix (all-wrong/all-correct data skips EM with a prominent warning, see §9b). **v2.4.0**: addons/plugins architecture overhaul (manifest v2.4.0, 4-level version guard, ModuleAddons UI bridge). **v2.3.0**: two-layer plugin system (module-addon vs plug-in), foundation/extension addon roles, module management panel.
> **How to run**: Double-click the launcher or `run.bat` → browser opens `http://127.0.0.1:5000` → edit data/params on the left, view results on the right. **Fully offline.**

## 1. Features

- **BKT core**: per-module 4-parameter model (PL0/Pt/Pg/Ps, defaults 0.30/0.15/0.20/0.10), standard forward-backward EM fitting (tol=1e-5, max_iter=100), recursion "predict → learn → observe-update"; "freeze parameters" option to skip fitting.
- **Text report** (FakeShellOutput): fitted parameters per module, class stats, per-student averages, group stats (weighted mean / variance / stddev), **warning list** (red → orange → yellow, with "suggested priority intervention").
- **3-tier warnings**: adjustable thresholds (default 0.75 / 0.65 / 0.55); triggered students are highlighted row-wise; interval inversion auto-clamped.
- **4-tier grades**: pie-chart classification (default 0.80 / 0.60 / 0.40), per-chart override, optional "follow warning settings".
- **True-vector charts**: 4 types (line / bar / student-rank bar / pie) via D3.js v7 native SVG; **click a bar/slice to pin a student detail popup** (touch-friendly), click blank area to close.
- **Vector export**: PNG (2× bitmap) / **SVG** (true vector, Illustrator-editable) / **PDF** (true vector, beta); export purification (hit-areas removed, highlights restored).
- **Data management**: 1–500 students (default 80), 1–60 items per module (default 8); 0/1 answers with erasing (counted as 0 but the erase mark is kept); config export in **JSON (new v3, more stable)** or **CSV (old v1, read-only compatibility)** — pick via dropdown; **v1.3.1: export opens the system Save dialog** (choose location / rename freely; json/csv only; cancel is not an error; falls back to direct download when unsupported) and is still archived into `exports/`; field-path errors; legacy CSV still importable.
- **Export file manager (v1.3.2: removed from UI)**: every export is still archived into `exports/` (official, long-term storage; whitelist-validated names); since v1.3.2 the **「Export files」list and rename controls are removed** — export now goes through the system Save dialog (v1.3.1), so the list UI is no longer needed. Backend archiving stays intact.
- **Snapshot cache (crash recovery)**: automatic snapshots (event-driven, 300 ms debounce — no polling) after config edits, a BKT run or new student data; `latest_snapshot.json` overwritten + `backup_timestamp.json` **rolling keep last 15**; 60 s idle fallback (switchable); **crash guard** (default on): save before exit/abnormal termination, and after an abnormal exit the next launch offers restore; **preview / pick any snapshot to restore**, **clear cache** button (v1.3.1: confirm dialog now really executes on OK, cancel really cancels); snapshot list is controlled by a pair of **unified "Expand all / Collapse all" buttons** (v1.3.2, replaces the per-item toggle; v1.3.3: collapse hides the **whole snapshot item** including name/icon, not just the action buttons; all items shown by default); snapshots are for recovery only — do not hand-edit.
- **Resource monitor**: CPU/memory/GPU usage (0.5s refresh); **display-only, never persisted or exported** (privacy gate).
- **Bilingual**: full zh/en UI, console output, chart axes/legends and CSV headers (Language dropdown).
- **Startup checks**: pretest environment check (Python 3.12 / deps / HTML5, heartbeat release) + selftest structure check (AST: layer purity / interfaces / frontend markers; v1.3.0 includes 9 `cache.*` interfaces).
- **Startup splash (v2.4.1)**: on launch (exe / run.bat / start_all.py), a borderless ~6.5 s, 15 fps, 1280x720 frame-by-frame brand animation (BKT V2.0 + Eternal Sofia V1.0 scenes) plays **before** the Pre-test window, with an async winsound jingle; **ESC / click skips immediately**, it auto-closes when finished; **zero third-party GUI dependency** (tkinter + winsound only, both Windows stdlib); missing frames/wav or a Tk failure are silently skipped and never block launch; bundled into the exe via `--add-data splash;splash` and also playable from the on-disk `splash/` folder.
- **Algorithm engine (v2.0.0)**: frontend algorithm foundation `static/kt/`: **registry KTR** (unregistered algorithms are refused), **pre-validation KTV** (core-argument completeness, result legality 0–1, NaN interception, standardized error codes), **modular algorithm sandbox KTS** (dual mode: main-thread by default for low-end devices, WebWorker lazy-loaded independent chunk for high-end; 60 s idle destroy, 30 s timeout fallback; **JS engine ≡ Python baseline, diff=0**).
- **Environment baseline (v2.0.0)**: **strict Python 3.12.x + amd64 baseline** (non-baseline versions refused for computation); optional **module-addons official module** (portable Python 3.12 + prebuilt wheels, distributed separately, not bundled into the main package); `/api/env_probe` 3-tier environment probe (system Python → official module → guided install).
- **License**: bilingual same-screen multi-license EULA on first launch (zh/en side by side, non-duplicated numbering, license links on separate lines), 10s countdown, localStorage + server-side `.license_accepted` dual record.

## 2. License (summary)

Educational research prototype, **multi-license**:

1. **CC BY-NC-SA 4.0** (Attribution-NonCommercial-ShareAlike): core modules, visual assets and brand materials — **strictly non-commercial**; derivatives must be shared under the same license.
2. **MIT**: auxiliary utilities (resource monitor, self-check, pre-check, headless launcher, build scripts, offline fallback page) — free to use/modify/distribute (incl. non-malicious commercial use) with copyright notice retained.
3. **Third-party dependencies**: pyBKT (MIT), Werkzeug (BSD-3-Clause), D3.js (ISC) — API calls only, no embedding or modification.

- CC BY-NC-SA 4.0: https://creativecommons.org/licenses/by-nc-sa/4.0/
- MIT License: https://opensource.org/licenses/MIT

## 3. Requirements & Dependencies

| Item | Requirement |
|:---|:---|
| OS | Windows (resource monitor relies on registry/wmic; non-Windows insufficiently tested) |
| Python | **3.12.x + amd64 (strict baseline since v2.0.0)**: non-3.12 refused for algorithm computation (`/api/env_probe`; official module install guided) |
| Required | `flask`, `numpy>=1.26` |
| Declarative checks | `scipy`, `pandas`, `scikit-learn`, `pyBKT` (not imported by the app, but pre-checked; missing blocks startup) |
| Optional | `psutil` (auto fallback) |
| Optional | **module-addons official module** (portable Python 3.12 + prebuilt wheels; drop next to the program folder for offline baseline regression) |
| Browser | Modern HTML5 (Edge / Chrome) |

## 4. Install & Run

```cmd
py -3.12 -m pip install flask numpy
py -3.12 -m pip install flask numpy -i https://pypi.tuna.tsinghua.edu.cn/simple   :: mirror for CN networks
:: optional full pre-check deps:
py -3.12 -m pip install scipy pandas scikit-learn pyBKT
```

Run: double-click `run.bat` (recommended), or `py -3.12 app.py`, or `launcher.pyw` / packaged exe. Port `127.0.0.1:5000`. Stop: close the console window / click "Stop" in the launcher.

## 5. Quick Use

1. Set student count (1–500) → 2. Add/edit modules (name, items 1–60, fill 0/1 answers, keep default params if unsure) → 3. Optional: stats / groups / charts / warnings → 4. Click **▶ Run BKT** → 5. Read FakeShellOutput, view charts in VectorGraphics tab (click bars/slices for details) → 6. Export charts (PNG/SVG/PDF) or CSV → 7. **Export Config** (pick JSON new / CSV old) — file is archived into `exports/` and listed (rename allowed); **Import Config** to restore → 8. **Crash insurance (automatic)**: edits / BKT runs trigger snapshots (300 ms debounce); after an abnormal exit the next launch offers "Restore latest snapshot"; the "Snapshot cache" area also has **save now / preview / restore / clear**.

## 6. Export Formats

| Format | Notes | Use for |
|:---|:---|:---|
| PNG | 2× bitmap | Word / PPT |
| **SVG** | true vector, fully editable | **papers / Illustrator** |
| PDF | true vector (beta); **no Chinese** (replaced by "·") | papers — use SVG for Chinese |
| CSV | score table (UTF-8 BOM) | Excel / statistics |

## 7. Directory (v2.0.0)

Core (do not modify casually): `bkt_core.py` (frozen algorithm), `registry.py`, `state.py`, `config_io.py`, `app.py`, `cache.py` (snapshot cache + export archive, 9 interfaces), `envprobe.py` (3-tier environment probe, v2.0.0). Peripheral: `pretest.py`, `selftest.py`, `resmon.py`, `i18n.py`, `launcher.pyw`, `run.bat`, `build.bat`. Runtime dirs: `cache/` (auto snapshots: latest + rolling 15 backups + clean.flag), `exports/` (user-exported official files; UI list removed in v1.3.2). Frontend (`static/`): `index.html`, `app.js` (HIGH RISK), `d3charts.js` (chart engine), `vexport.js` (vector export), `i18n.js` (dictionary), `license.js` (license dialog, 10s countdown), `d3.min.js` (D3 v7), `style.css`, `avatar.png`. Algorithm foundation (`static/kt/`, v2.0.0): `kt-registry.js` (KTR), `kt-validator.js` (KTV), `bkt-core.js` (JS port of frozen BKT, diff=0 vs Python), `kt-algorithms.js` (registration declarations), `kt-log.js` (bilingual report), `kt-scheduler.js` (KTS dual-mode), `kt-worker.js` (sandbox entry).

## 8. Architecture & Red Lines

Layered: UI (`app.py` + `static/`) → registry `REG.call(...)` → core (`bkt_core.py`) / state (`state.py`) / IO (`config_io.py`) / monitor (`resmon.py`) / cache (`cache.py`, new in v1.3.0). Three rules: interfaces must be registered; compute functions must be pure; global mutable state lives only in `state.py` (deep-copied out).

**Never modify `bkt_core.py` / `bkt-core.js` algorithms** (frozen since v1, hash-identical across versions; JS port mirrors Python line-by-line). In v2.0.0 the frontend calls algorithms ONLY through `KTS.dispatch("bkt.*")` (registry → validation → sandbox); unregistered algorithms are refused, illegal calls raise standardized errors, no silent failures, no page crashes. Frontend talks to backend only via HTTP APIs. New interfaces/files must update `selftest.py` constants. When docs and code conflict, **code wins**.

**Two data streams (v1.3.0)**: ① `cache/` = program-internal **temporary snapshots** (crash/power-loss recovery, not for hand-editing, one-click clear); ② `exports/` = user **manual exports** (official files for papers/analysis; v1.3.1+ exports go through the system Save dialog and are still archived to `exports/`; the UI list/rename controls were removed in v1.3.2). They are strictly separated.

## 9b. Kernel Defect-Fix Notice (v2.4.1)

> 🔴 KERNEL DEFECT-FIX NOTICE — v2.4.1. One of the very few explicitly authorized changes to the frozen kernel.

Previously, when every response in a skill block was WRONG (or all CORRECT), the default EM fitting (Freeze parameters off) could mis-rate an all-wrong student as mastered (single student, 8 all-wrong → P=0.7242, “Good”), regardless of class size. Root cause: parameter identifiability — all-same data carries no information, and the old loose bounds (guess/slip ≤ 0.60) let EM explain all-wrong answers as “mastered but always slipping”. Fix A tightens EM bounds to guess ≤ 0.30 / slip ≤ 0.10 (Baker/Corbett/Aleven) and skips EM on all-same blocks (`degenerate` tag) in both `bkt_core.py` (Python) and `bkt-core.js` (JS); Fix B emits a bilingual console warning and adds a Ps>0.30 safety net. After the fix all-wrong → 0.0252 (Fail), all-correct → 1.0 (Excellent), mixed data fits normally, and the two engines remain identical.

---

## 9. Regression

`PolarBluePanther_BKT_RegressionKit`: **638 assertions, 0 failures on v2.1.0** (v2.0.0 630 + new 8) (v1.3.0's 536 → v1.3.1's 567 → v1.3.2's 578 → v1.3.3: 16_cache_ui extended with whole-item-collapse assertions, 17_cache_fix_behavior updated to whole-item behavior). New/updated files: `tests/py/05_cache_interfaces.py`, `tests/js/16_cache_ui.js` (v1.3.3: collapse hides whole item, not just action buttons), `tests/js/17_cache_fix_behavior.js` (v1.3.1/v1.3.2/v1.3.3 fix behavior regression). Run: `py -3.12 run_tests.py --src <dir>`; override version assertion with `PBP_EXPECT_VER=2.1.0`. New tests: `tests/js/18_kt_registry_validator.js` (17), `tests/js/19_kt_engine_consistency.js` (9), `tests/py/20_python_env_baseline.py` (14), `tests/py/21_engine_verify_route.py` (11).

## 10. Version History

**v201 (v2.1.0) revision & robustness: ① pretest Python baseline back to lenient warning mode (version mismatch only warns; confirm to continue); ② safe mode after crash (front-end crash dialog calls /api/env_probe: portable Python found → "🛡️ safe mode enabled", otherwise warning → confirm to enter normally); ③ countdown 60→300 s, first page ping timeout 25→600 s; ④ add-on detection cards in pretest (recognizes PBP_Python_module_addon and module-addons folder names; official module tagged ⭐Official/⭐官方, unofficial tagged 🌐Unofficial/🌐非官方, shows module_version and availability); ⑤ exe single-instance guard (another same-name exe → alert "Error: another PolarBluePanther_BKT.exe is running…" and exit); ⑥ H5 console occupancy guard (port 5000 in use → alert "Error: another Polar Blue Panther BKT console is running…" and block start); ⑦ bug fix: envprobe only recognized `module-addons` folder name (extracted `PBP_Python_module_addon` was missed) — now both names are recognized with correct official/unofficial detection; ⑧ official add-on upgraded to v0.0.1 (manifest adds `official:true`, recognized as ⭐Official). Regression 630 → **638 assertions, 0 failures**.

**v200 (v2.0.0) frontend core-architecture major version: ① KTR algorithm metadata registry (unregistered = refused; kills global bare calls); ② KTV pre-validation (argument/result legality, standardized error codes); ③ KTS modular independent algorithm sandbox (WebWorker independent lazy chunk → main-bundle slimming; dual mode: low-end main-thread default, high-end worker on demand; 30 s timeout fallback, 60 s idle destroy; **JS ≡ Python dual-engine diff=0**); ④ **module-addons ecosystem** (portable Python 3.12 + prebuilt wheels, separately distributed, version-contract checked); ⑤ `/api/env_probe` 3-tier environment probe (strict system baseline → official module → guided install), non-baseline versions refused; ⑥ selftest extended (kt files / frontend markers / envprobe). No UI redesign, no new business features. Regression 579 → **630, 0 failures**.** → v2–v6 evaluation extension → v7–v9 engineering (i18n, license, pretest) → v10–v13 UX polish → **v100 (v1.0.0) architecture** (registry/state/resmon/selftest/privacy) → v110–v112 config refinement → v120–v123 vector charting (D3, true-vector export, click interaction, PDF beta declaration) → **v124 (v1.2.4) bilingual multi-license EULA + unified version numbers** → **v125 (v1.2.5) EULA fixes: same-screen bilingual terms, non-duplicated numbering, 10s countdown, license links on separate lines** → **v130 (v1.3.0) snapshot cache + crash recovery + export file management: new `cache.py` (9 interfaces), event-driven 300 ms debounced snapshots + 60 s idle fallback (switchable), latest overwrite + millisecond-timestamp rolling 15 backups (self-validated, traversal/illegal names rejected), crash guard default-on (sendBeacon save + abnormal-exit recovery prompt), config export in JSON (new v3) / CSV (old v1) archived into `exports/` (list/rename), UI below config area with dashed separator, bilingual + animations, regression kit extended to 536 assertions** → **v131 (v1.3.1) four bug fixes: ① "Save snapshot now" falsely reported "unknown error" — `saveSnapshotDebounced` lacked `return`, manual save never saw the real result; ② config export no longer dumps straight to Downloads — opens the **system Save dialog** (File System Access API: free location/rename, json/csv only, cancel ≠ failure; falls back to direct download when unsupported), still archived into `exports/`; ③ "Clear cache" confirm dialog actually did nothing — `setTimeout(0)` raced the Promise to `false`; replaced with an `onCancel` callback (cancel button / mask click), same fix for restore; ④ snapshot backup items had no **collapse** control — added an expand/collapse toggle (latest expanded, backups collapsed by default). Regression kit 536 → **567 assertions, 0 failures**.** → **v132 (v1.3.2) two items: ① since export now uses the system Save dialog, the **「Export files」button, export list and rename controls are removed** (the neighboring Export/Import config buttons stay; backend archiving stays — exports are still written into `exports/`); ② snapshot items no longer have per-item buttons — replaced with a pair of **unified "Expand all / Collapse all" buttons** (one click collapses all rows, another expands all; all rows expanded by default). Regression kit 567 → **578 assertions, 0 failures**.** → **v133 (v1.3.3) one item: the **"Collapse all" semantics are fixed** — collapsing now hides the **whole snapshot item (name/tag/icon/buttons)**, not just the action buttons (`.cache-item-btns` → `.cache-item`); "Expand all" restores every item. Regression kit 578 → **579 assertions, 0 failures**.**

## 10b. V2.0.0 Architecture Core

1. **Algorithm governance (3 layers)**: KTR registry — every algorithm must register before dispatch, unregistered = refused; only core metadata validated (ID/version/IO skeleton), extension fields kept, moderately rigorous. KTV pre-validation — legality, core-argument completeness, result legality (∈[0,1], NaN/empty/overflow intercepted); failures throw standardized `KT_VALIDATION_*` codes; no silent errors, no page crashes, logs retained. KTS scheduler — sole dispatch entry; dual mode (main-thread default for low-end, WebWorker lazy chunk for high-end); identical registry/validation/contract in both modes ⇒ identical results; sandbox never crashes the app (30 s timeout fallback), idle 60 s auto-destroy.
2. **module-addons ecosystem**: 3-tier environment probe — ① system Python strict baseline 3.12.x + amd64 + flask/numpy (non-baseline refused); ② local module-addons (manifest `module_version` contract 2.1.0 + portable Python integrity; mismatch/corruption → guided update); ③ no trusted environment → no crash, frontend sandbox fully usable, guided dialog (Option A install baseline Python / Option B download official module). Module is distributed separately (`PBP_Python_module_addon.zip`), never bundled into the main package; portable Python is process-scoped only (no PATH/registry changes), used solely for baseline regression; every module update must bump `module_version`.
3. **Common version questions** — see Chinese section 十四.3 for the symptom table (non-3.12 detected, no trusted env, low-end lag, engine inconsistency).

## 10c. V2.4.0 Addon 架构革新

**v2.4.0 核心变更**：① 新建 `addon_loader.py`（双层加载器：Addon + Plugin，替代旧 plugin_loader.py）；② 新建 `version_guard.py`（四级双向版本校验：==/>=,区间/||）；③ manifest v2.4.0 规范（`schema_version:"2.4.0"` 为必填，`addon_type:"module_addon"` / `plugin_type:"assembly_plugin"` 二选一）；④ 小学桥接 Addon `pbp.primary_school_bridge_v1.0.0`（6 模块 + 五学科课标 JSON）+ 五学科 Plugin（语数英科美）；⑤ 灰箱 addon 升级 v0.1.0（v2.4.0 规范 + 桥接联动）；⑥ **Python 便携环境 addon 升级 v0.1.0**（`pbp.python_runtime`，base 底层模组，can_disable=false，不可热插拔，运行时守护子程序保持文件占用，严格版本绑定 `>=2.4.0,<2.5.0`）。永久废除向前兼容（无 schema_version 直接拒绝）。
## 11. Known Limits

PDF has no Chinese glyphs (use SVG); iGPU GPU usage shows "not supported"; psutil optional; pretest declarative deps may block startup if missing; `.bat` files are pure ASCII; snapshot rolling backups capped at 15 (oldest auto-deleted; use `exports/` for archiving); `cache/` files are auto-maintained — do not hand-edit; fully offline.

## 12. Companion Docs (updated for v2.0.0: README / project_arch / CHECKLIST / maintenance manual / teacher manual / DEV_GUIDE / DEVICE_ADAPT)

- 《PBP_BKT 用户使用与维护手册》(User & Maintenance Manual, bilingual)
- 《PBP_BKT 教师使用手册》(Teacher's Quick Guide, bilingual)
- project_arch.md + verification checklist

## 13. Copyright

© Polar Blue Panther. Educational research prototype; core parts licensed under **CC BY-NC-SA 4.0** (see §2 and the first-launch EULA dialog).

---

## v2.4.2 更新（2026-09-20）

### 核心变更
- **W1 内核独立化**：BKT 推理内核已拆分为 `panther-bkt-core/` 独立目录，客户端通过 HTTP 调用 5001 端口
- **W4 容量扩容**：最大学生 1024 / 组块 2048 / 项数 2048，支持大网格分页渲染
- **W3 学号可编辑**：学生学号支持自定义前缀（如 A01）、纯数字、前导零
- **W5 卡顿闸门**：大规模扩容二次确认，防手滑
- **W2 官方 Addon 槽位**：预留 Panther-Paw 采集模组、Eternal-Sofia AI 推理引擎安装位

### 新增官方 Addon
- **Panther-Paw v0.1.0**：答题卡 OMR 识别 + Vendor Excel 适配 + 电子阅卷台
- **Eternal-Sofia v0.2.0**：离线 LLM 推理引擎 + Eye-Of-Sleuth 视觉阅卷

### 技术架构
- 双进程架构：客户端（5000）+ 独立内核（5001）
- PBP-Bridge 1.0.0：独立命令行桥接器
- 完整 v2.4.0 模组协议支持

详见 `v2.4.2_更新说明.md`
