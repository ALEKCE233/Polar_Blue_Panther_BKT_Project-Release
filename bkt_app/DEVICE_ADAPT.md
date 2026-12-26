# PBP_BKT High and low configuration device adaptation instructions (DEVICE_ADAPT.md, V2.4.1)

> **Bilingual edition / 双语版本**：本文件英文译文在前、中文原文在后；译文为机器辅助参考译文，若与中文原文有歧义，以中文原文为准。
> The English translation appears first, followed by the original Chinese text. The translation is machine-assisted for reference; the Chinese original prevails.


> **v2.4.2 Note**: The dual-mode (main thread/WebWorker) and three-level Python environment detection strategy remains unchanged in v2.4.2; portable Python has been solidified as the base Addon `pbp.python_runtime` (external parent directory, startup binding, non-hot-swappable), and Sofia inference automatically falls back to the base when the native Python is not satisfied.

> For maintainers and teachers: How does the dual-mode algorithm sandbox introduced in V2.0.0 work on low-configuration/high-configuration devices, and how to judge and switch (V2.1.0 synchronization: relaxed self-check countdown 300s, web page timeout 600s, crash safe mode; V2.2.0 synchronization: independent kernel processing, interface sandbox switch removal; V2.4.0 synchronization: Addon/Assembly-Plugin Dual-layer architecture reconstruction; V2.4.1 synchronization: kernel degradation repair + startup splash + plug-in UI dynamic injection).
> Bilingual in Chinese and English.

> ⚠️ **Important changes in v2.2.0 (must read first)**: Since v2.2.0, the BKT inference kernel is independently a resident Flask service (`bkt_core_server.py`, port 5001, **resident cannot be closed**), **the "Use WebWorker Sandbox" checkbox has been removed from the console interface** (the previous `useWorkerChk` control no longer exists). The default and only user-visible mode of the front end is the main thread JS engine; the WebWorker dual-mode code is still retained in `kt-scheduler.js`, but it can only be enabled programmatically by the maintainer, and there is no switch on the interface. Any mention of the old expression "manually turning on the sandbox" in this article refers to the historical behavior of v2.0.0–v2.1.0.

---

## 1. Why dual mode is needed (Why dual mode)

| Equipment | Issues | Current Countermeasures (v2.4.1) |
|---|---|---|
| Low configuration (old computer/whiteboard/prototype) | WebWorker serialization and memory overhead slow down; main thread calculation is more stable | **Default main thread JS engine** (no interface switch, `useWorker` is always false) |
| High-end configuration (new computer/development machine) | Large class + high-density computing possible UI | No switch in the interface; if necessary, the maintainer can programmatically enable the Worker in `kt-scheduler.js`; or an independent kernel process (5001) can undertake the benchmark calculation |
| Any device | Computing failures must be recoverable | Front-end JS engine failure automatically degrades to the back-end `/api/run` (5001 kernel service); Worker times out 30s, downgrades the main thread, and is idle for 60s and is destroyed |

**Core Guarantee**: The front-end main thread, Worker and Python kernel share the same set of algorithm contracts (v2.4.1 degradation repair has been synchronized on three ends), **the calculation results are completely consistent** (no differentiation bug; regression toolkit No. 19 dual-engine consistency test constraint).

## 2. Switch position and judgment (How to switch)

- **No switch in the interface since v2.2.0**: The main interface no longer provides the "Use WebWorker Sandbox" checkbox; users do not need and cannot switch in the interface, and the default main thread JS engine is used.
- The historical persistence key `localStorage.pbp_use_worker` has no interface entry (default `false`); if the maintainer wants to experimentally enable the Worker, he can call `bindSettings()` in `kt-scheduler.js` to inject a getter that returns `true`, or schedule it directly with `opts.useWorker=true`.
- Judgment suggestions:
- Low configuration (memory ≤ 8GB, few CPU cores, whiteboard computer): Keep the default, no operation is required.
- High configuration (memory ≥ 16GB, multi-core, often running 100+ students × multiple modules): the default main thread is enough; if obvious lag is found, run in batches first, and then the maintainer will evaluate the Worker method.
- Unsure: Use the default mode directly.

## 3. How to know the current mode (How to tell)

- Starting from v2.2.0, the "Inference Kernel Service" area of the main interface displays the online status of the kernel service (5001 independent process, PBP private closed source authorization type).
- The front-end calculation is scheduled by `KTS.dispatch("bkt.*")` (main thread JS). When it fails, the FakeShell output area will display a prompt to downgrade to the back-end `/api/run`; the results are not affected.

## 4. Environment baseline (Environment baseline)

The "🔍 Environment Self-Check" button calls `/api/env_probe` (connected to PBP open source plug-in standard communication protocol detection starting from v2.4.1): ① Native system Python (**relaxed mode starting from v2.0.1**: 3.12.x + amd64 is recommended, non-baseline version only warns, and continues to start after user confirmation); ② Official module (v2.4.1 is `pbp.python_runtime` 0.1.0, manifest version contract `>=2.4.0,<2.5.0` + official signature + portable Python integrity, marked on the pretest card after identification 🛡️ The base module is not hot-swappable (bilingual instructions); ③ No trusted environment → Boot copy (Plan A installs baseline Python / Plan B downloads the official module). Basic front-end functions (BKT calculation, charts, export) are always available** and are not affected by the environment detection results; only Python-specific functions (baseline regression, safe mode cover-up) require a trusted environment.

---

## 5. v2.4.1 kernel degradation fix has nothing to do with computing mode (Device-independent kernel fix)

The BKT all-right/all-wrong degradation protection of v2.4.1 (tightening the EM boundary + skipping fitting of degraded data) is also built into **Python kernel service (5001)**, **Front-end JS engine (main thread)** and Worker code: regardless of the low-configuration main thread or the worker enabled by the maintainer, all errors will be judged as "fail", and all pairs will be judged as "excellent", and the results are exactly the same. This fix does not change any device adaptation strategies and does not increase thread/memory overhead.

---

## 5. v2.4.1 Kernel Degeneracy Fix (English)

The v2.4.1 all-wrong/all-correct degeneracy guard (tighter EM bounds + fitting skipped on degenerate data) is built into the Python kernel service (5001), the frontend JS engine (main thread) and the Worker code. On both low-end and high-end setups all-wrong rates Fail and all-correct rates Excellent, with identical results; it does not change device-adaptation behavior or add threading/memory cost.

---

## 1. Why Dual Mode (English)

Low-end devices (old PCs / whiteboard boxes) find WebWorker serialization overhead slower — the main thread is steadier, so the **main-thread JS engine is the default** (and, since v2.2.0, there is no UI toggle: the console runs the main-thread engine). High-end machines still have the independent kernel service (port 5001, always-on) for baseline computation; maintainers may enable the Worker programmatically in `kt-scheduler.js` for experiments. If the frontend engine fails, computation degrades to the backend `/api/run` (5001); a Worker fault degrades to the main thread after a 30 s timeout and idle workers are destroyed after 60 s.

**Guarantee**: the main thread, Worker and Python kernel share the same contract — **results are identical** (enforced by regression test 19).

## 2. How to Switch (English)

Since v2.2.0 there is **no UI checkbox**: the WebWorker sandbox switch (`useWorkerChk`) was removed when the BKT kernel became an always-on independent process. The console uses the main-thread JS engine by default. The legacy `localStorage.pbp_use_worker` key has no UI entry (default `false`); maintainers can enable the Worker only programmatically via `bindSettings()` in `kt-scheduler.js` or `opts.useWorker=true`. Low-end (≤8 GB RAM / whiteboard): keep the default. High-end (≥16 GB RAM / frequent 100+ student runs): the default is still fine; run large classes in batches before considering the Worker.

## 3. Environment Baseline (English)

The "🔍 Check Environment" button calls `/api/env_probe` (in v2.4.1 routed through the PBP plugin protocol): ① system Python — **lenient mode since v2.0.1**: 3.12.x + amd64 is recommended; non-baseline versions only warn and continue after confirmation; ② official module (`pbp.python_runtime` 0.1.0 in v2.4.1; version contract `>=2.4.0,<2.5.0`, official signature, portable-Python integrity; pretest marks it as the 🛡️ foundation module that cannot be hot-swapped); ③ no trusted environment → guided options (A: install baseline Python / B: download the official module). Core frontend features always work regardless; only Python-side features (baseline regression, safe-mode fallback) require a trusted environment.

---

## 4. V2.0.1 / V2.2.0 adaptation update (Device adaptation update)

- **Relaxation of startup waiting (v2.0.1)**: Confirmation countdown is 300 seconds, and the first web page connection timeout is 600 seconds - low-configuration/no network machines start more easily, and no longer falsely report "failed to open the browser".
- **Crash Safe Mode (v2.0.1)**: Restart after abnormal exit, the program automatically detects the plug-in portable Python package (with → 🛡️ to enter safe mode; without → to enter normally after confirming the warning). This prompt has nothing to do with device performance and is just environmental information.
- **Occupancy detection (v2.0.1)**: H5 console (5000 port) and exe single instance detection are anti-accidental opening mechanisms, and the tasklist detection overhead on low-configuration machines can be ignored (only once at startup).
- **Kernel independent resident (v2.2.0)**: BKT kernel is independent as a 5001 port resident process, **interface sandbox switch removed**; the front-end defaults to the main thread JS engine, and the Worker only retains code capabilities and has no interface entry; front-end failure automatically degrades `/api/run`.

---

## 6. Device adaptation of new features in v2.4.1 (New features in v2.4.1)

### 6.1 Start Splash

- **Implementation**: pure `tkinter` + `winsound` (Windows standard library), zero third-party dependencies
- **Performance overhead**: About 6.5 seconds to play 98 frames of PNG (1280×720) + WAV audio. Frame decoding on low-end machines may be slightly slower but does not affect the function.
- **Silence on failure**: missing frame/missing wav/Tk initialization failed → return immediately, never block startup
- **ESC / Click to skip**: You can skip at any time, 12 seconds hard watchdog guarantees the bottom
- **Device-independent**: No matter low or high configuration, it will automatically enter the main program after the title is played, without increasing the memory usage for subsequent operations.

### 6.2 Plug-in UI dynamic injection

- **Implementation method**: The main program loads panel.html + panel.js of Addon/Plugin through `/addon_asset/<addon_id>/<path:filename>`, and embeds it into the ModuleAddons tab page
- **Performance overhead**: The corresponding UI file is only loaded when the user switches to an Addon panel, and all panels are not preloaded; static resources are served through Flask static file, with no additional computing overhead.
- **Low-configuration devices**: There may be a short loading delay when switching panels (depending on disk speed), but it does not affect BKT computing performance
- **High-end equipment**: no perception, instant panel switching
- **Offline without network**: All UI resources are local files and do not rely on CDN or external network

### 6.3 Addon/Assembly-Plugin Two-tier architecture

- **Scanning overhead**: Scan the `addons/` directory at startup, usually 5~10 Addons, scan time < 100ms, can be ignored
- **Memory usage**: Each Addon's Python module is loaded when it is instantiated. Unenabled Addons do not occupy memory.
- **Low configuration devices**: It is recommended to enable only necessary Addons (such as primary school bridge + gray box), and disable unnecessary Addons to reduce memory usage
- **Dock Addon** (portable Python operating environment): forced loading at startup, taking up about 200~300MB of memory (including portable Python interpreter), which is the minimum requirement for system operation

---

## 6. Device Adaptation for v2.4.1 New Features (English)

### 6.1 Startup Splash

- **Implementation**: pure `tkinter` + `winsound` (Windows stdlib), zero third-party dependencies
- **Performance**: ~6.5s playing 98 PNG frames (1280×720) + WAV audio; frame decoding may be slightly slower on low-end machines but does not affect functionality
- **Silent failure**: missing frames / wav / Tk init failure → immediate return, never blocks startup
- **ESC / click to skip**: skippable at any time, 12s hard watchdog fallback
- **Device-independent**: plays then auto-enters main program; no persistent memory overhead

### 6.2 Plugin UI Dynamic Injection

- **Implementation**: main program loads Addon/Plugin panel.html + panel.js via `/addon_asset/<addon_id>/<path:filename>`, embedded into the ModuleAddons tab
- **Performance**: UI files are loaded only when the user switches to that Addon's panel; static resources served by Flask, no extra computation overhead
- **Low-end devices**: brief loading delay on panel switch (depends on disk speed), but does not affect BKT computation performance
- **High-end devices**: imperceptible, instant panel switching
- **Offline**: all UI resources are local files, no CDN or external network dependency

### 6.3 Addon/Assembly-Plugin Dual-Layer Architecture

- **Scan overhead**: scans `addons/` directory at startup, typically 5~10 Addons, scan time < 100ms, negligible
- **Memory usage**: each Addon's Python module is loaded only when instantiated; disabled Addons do not consume memory
- **Low-end devices**: recommend enabling only necessary Addons (e.g. primary school bridge + grey box); disabling unused Addons reduces memory footprint
- **Foundation Addon** (portable Python runtime): force-loaded at startup, ~200~300MB memory (including portable Python interpreter); this is the minimum requirement for system operation

---

<!-- ===== 中文原文 / Original Chinese Text ===== -->

# PBP_BKT 高低配设备适配说明（DEVICE_ADAPT.md，V2.4.1）

> **v2.4.2 备注**：双模式（主线程 / WebWorker）与三级 Python 环境探测策略在 v2.4.2 不变；便携 Python 已固化为底座 Addon `pbp.python_runtime`（外部父目录，启动绑定、不可热插拔），Sofia 推理在本机 Python 不满足时自动回退到底座。

> 面向维护者与教师：V2.0.0 引入的双模式算法沙箱如何在低配/高配设备上工作，以及如何判断和切换（V2.1.0 同步：宽松自检倒计时 300s、网页超时 600s、崩溃安全模式；V2.2.0 同步：内核独立进程化、界面沙箱开关移除；V2.4.0 同步：Addon/Assembly-Plugin 双层架构重构；V2.4.1 同步：内核退化修复 + 启动片头 Splash + 插件 UI 动态注入）。
> 中英双语。

> ⚠️ **v2.2.0 重要变更（务必先读）**：自 v2.2.0 起，BKT 推理内核独立为常驻 Flask 服务（`bkt_core_server.py`，端口 5001，**常驻不可关闭**），**控制台界面已移除「使用 WebWorker 沙箱」复选框**（此前的 `useWorkerChk` 控件已不存在）。前端默认且唯一的用户可见模式是**主线程 JS 引擎**；`kt-scheduler.js` 中仍保留 WebWorker 双模式代码，但仅供维护者以程序方式启用，界面上没有开关。本文凡提到“手动开启沙箱”的旧表述，均指 v2.0.0–v2.1.0 的历史行为。

---

## 一、为什么需要双模式（Why dual mode）

| 设备 | 问题 | 现行对策（v2.4.1） |
|---|---|---|
| 低配（老电脑/白板机/样机） | WebWorker 序列化与内存开销反而拖慢；主线程计算更稳 | **默认主线程 JS 引擎**（无界面开关，`useWorker` 恒为 false） |
| 高配（新电脑/开发机） | 大班级 + 高密度计算可能卡 UI | 界面无开关；如确需，维护者可在 `kt-scheduler.js` 以程序方式启用 Worker；或由独立内核进程（5001）承担基准计算 |
| 任何设备 | 计算故障必须可恢复 | 前端 JS 引擎故障自动降级到后端 `/api/run`（5001 内核服务）；Worker 超时 30s 降级主线程、闲置 60s 销毁 |

**核心保证**：前端主线程、Worker 与 Python 内核共用同一套算法契约（v2.4.1 退化修复已三端同步），**计算结果完全一致**（无差异化 Bug；回归工具包 19 号双引擎一致性测试约束）。

## 二、开关位置与判定（How to switch）

- **v2.2.0 起界面无开关**：主界面不再提供「使用 WebWorker 沙箱」复选框；用户无需也无法在界面切换，默认主线程 JS 引擎。
- 历史持久化键 `localStorage.pbp_use_worker` 已无界面入口（默认 `false`）；维护者若要实验性启用 Worker，可在 `kt-scheduler.js` 调用 `bindSettings()` 注入返回 `true` 的 getter，或直接以 `opts.useWorker=true` 调度。
- 判定建议：
  - 低配（内存 ≤ 8GB、CPU 核心少、白板机）：保持默认，无需任何操作。
  - 高配（内存 ≥ 16GB、多核、经常跑 100+ 学生 × 多模块）：默认主线程即可；若发现明显卡顿，优先分批运行，其次由维护者评估 Worker 方式。
  - 不确定：直接使用默认模式。

## 三、怎么知道当前模式（How to tell）

- v2.2.0 起主界面“推理内核服务”区域显示内核服务在线状态（5001 独立进程、PBP 私有闭源授权类型）。
- 前端计算经 `KTS.dispatch("bkt.*")` 调度（主线程 JS），失败时 FakeShell 输出区会显示降级到后端 `/api/run` 的提示；结果不受影响。

## 四、环境基线（Environment baseline）

「🔍 环境自检」按钮调用 `/api/env_probe`（v2.4.1 起接入 PBP 开源插件标准沟通协议检测）：① 本机系统 Python（**v2.0.1 起为宽松模式**：推荐 3.12.x + amd64，非基线版本仅警告、用户确认后继续启动）；② 官方模组（v2.4.1 为 `pbp.python_runtime` 0.1.0，manifest 版本契约 `>=2.4.0,<2.5.0` + 官方签名 + 便携 Python 完整性，识别后在 pretest 卡片标注 🛡️ 底座模组不可热插拔双语说明）；③ 无可信环境 → 引导文案（方案 A 装基线 Python / 方案 B 下载官方模组）。基础前端功能（BKT 计算、图表、导出）**始终可用**，不受环境探测结果影响；Python 专属功能（基准回归、安全模式兜底）才需要可信环境。

---

## 五、v2.4.1 内核退化修复与计算模式无关（Device-independent kernel fix）

v2.4.1 的 BKT 全对/全错退化保护（收紧 EM 边界 + 退化数据跳过拟合）同时内置在 **Python 内核服务（5001）**、**前端 JS 引擎（主线程）** 与 Worker 代码中：无论低配主线程还是维护者启用的 Worker，全错都判“不及格”、全对判“优秀”，结果完全一致。该修复不改变任何设备适配策略，也不增加线程/内存开销。

---

## 五、v2.4.1 Kernel Degeneracy Fix (English)

The v2.4.1 all-wrong/all-correct degeneracy guard (tighter EM bounds + fitting skipped on degenerate data) is built into the Python kernel service (5001), the frontend JS engine (main thread) and the Worker code. On both low-end and high-end setups all-wrong rates Fail and all-correct rates Excellent, with identical results; it does not change device-adaptation behavior or add threading/memory cost.

---

## 一、Why Dual Mode (English)

Low-end devices (old PCs / whiteboard boxes) find WebWorker serialization overhead slower — the main thread is steadier, so the **main-thread JS engine is the default** (and, since v2.2.0, there is no UI toggle: the console runs the main-thread engine). High-end machines still have the independent kernel service (port 5001, always-on) for baseline computation; maintainers may enable the Worker programmatically in `kt-scheduler.js` for experiments. If the frontend engine fails, computation degrades to the backend `/api/run` (5001); a Worker fault degrades to the main thread after a 30 s timeout and idle workers are destroyed after 60 s.

**Guarantee**: the main thread, Worker and Python kernel share the same contract — **results are identical** (enforced by regression test 19).

## 二、How to Switch (English)

Since v2.2.0 there is **no UI checkbox**: the WebWorker sandbox switch (`useWorkerChk`) was removed when the BKT kernel became an always-on independent process. The console uses the main-thread JS engine by default. The legacy `localStorage.pbp_use_worker` key has no UI entry (default `false`); maintainers can enable the Worker only programmatically via `bindSettings()` in `kt-scheduler.js` or `opts.useWorker=true`. Low-end (≤8 GB RAM / whiteboard): keep the default. High-end (≥16 GB RAM / frequent 100+ student runs): the default is still fine; run large classes in batches before considering the Worker.

## 三、Environment Baseline (English)

The "🔍 Check Environment" button calls `/api/env_probe` (in v2.4.1 routed through the PBP plugin protocol): ① system Python — **lenient mode since v2.0.1**: 3.12.x + amd64 is recommended; non-baseline versions only warn and continue after confirmation; ② official module (`pbp.python_runtime` 0.1.0 in v2.4.1; version contract `>=2.4.0,<2.5.0`, official signature, portable-Python integrity; pretest marks it as the 🛡️ foundation module that cannot be hot-swapped); ③ no trusted environment → guided options (A: install baseline Python / B: download the official module). Core frontend features always work regardless; only Python-side features (baseline regression, safe-mode fallback) require a trusted environment.

---

## 四、V2.0.1 / V2.2.0 适配更新（Device adaptation update）

- **启动等待放宽（v2.0.1）**：确认倒计时 300 秒、网页首次连接超时 600 秒——低配/无网机器启动更从容，不再误报“浏览器打开失败”。
- **崩溃安全模式（v2.0.1）**：异常退出后重启，程序自动探测外挂便携 Python 套件（有 → 🛡️ 安全模式进入；无 → 警告确认后正常进入）。该提示与设备性能无关，只是环境兜底信息。
- **占用检测（v2.0.1）**：H5 控制台（5000 端口）与 exe 单实例检测均属防误开机制，低配机器上 tasklist 探测开销可忽略（仅启动时一次）。
- **内核独立常驻（v2.2.0）**：BKT 内核独立为 5001 端口常驻进程，**界面沙箱开关移除**；前端默认主线程 JS 引擎，Worker 仅保留代码能力、无界面入口；前端故障自动降级 `/api/run`。

---

## 六、v2.4.1 新增功能的设备适配（New features in v2.4.1）

### 6.1 启动片头 Splash

- **实现方式**：纯 `tkinter` + `winsound`（Windows 标准库），零第三方依赖
- **性能开销**：约 6.5 秒播放 98 帧 PNG（1280×720）+ WAV 音频，低配机器上帧解码可能略慢但不影响功能
- **失败静默**：缺帧 / 缺 wav / Tk 初始化失败 → 立即 return，绝不阻断启动
- **ESC / 点击跳过**：任何时候都可以跳过，12 秒硬看门狗兜底
- **设备无关**：无论低配高配，片头播放完后自动进入主程序，不增加后续运行内存占用

### 6.2 插件 UI 动态注入

- **实现方式**：主程序通过 `/addon_asset/<addon_id>/<path:filename>` 加载 Addon/Plugin 的 panel.html + panel.js，嵌入到 ModuleAddons 标签页
- **性能开销**：仅在用户切换到某 Addon 面板时才加载对应 UI 文件，不预加载所有面板；静态资源走 Flask 静态文件服务，无额外计算开销
- **低配设备**：面板切换时可能有短暂加载延迟（取决于磁盘速度），但不影响 BKT 计算性能
- **高配设备**：无感知，面板即时切换
- **离线无网络**：所有 UI 资源都是本地文件，不依赖 CDN 或外部网络

### 6.3 Addon/Assembly-Plugin 双层架构

- **扫描开销**：启动时扫描 `addons/` 目录，通常 5~10 个 Addon，扫描时间 < 100ms，可忽略
- **内存占用**：每个 Addon 实例化时才加载其 Python 模块，未启用的 Addon 不占内存
- **低配设备**：建议只启用必要的 Addon（如小学桥接 + 灰箱），禁用不需要的 Addon 可减少内存占用
- **底座 Addon**（便携 Python 运行环境）：启动时强制加载，约占用 200~300MB 内存（含便携 Python 解释器），这是系统运行的最低要求

---

## 六、Device Adaptation for v2.4.1 New Features (English)

### 6.1 Startup Splash

- **Implementation**: pure `tkinter` + `winsound` (Windows stdlib), zero third-party dependencies
- **Performance**: ~6.5s playing 98 PNG frames (1280×720) + WAV audio; frame decoding may be slightly slower on low-end machines but does not affect functionality
- **Silent failure**: missing frames / wav / Tk init failure → immediate return, never blocks startup
- **ESC / click to skip**: skippable at any time, 12s hard watchdog fallback
- **Device-independent**: plays then auto-enters main program; no persistent memory overhead

### 6.2 Plugin UI Dynamic Injection

- **Implementation**: main program loads Addon/Plugin panel.html + panel.js via `/addon_asset/<addon_id>/<path:filename>`, embedded into the ModuleAddons tab
- **Performance**: UI files are loaded only when the user switches to that Addon's panel; static resources served by Flask, no extra computation overhead
- **Low-end devices**: brief loading delay on panel switch (depends on disk speed), but does not affect BKT computation performance
- **High-end devices**: imperceptible, instant panel switching
- **Offline**: all UI resources are local files, no CDN or external network dependency

### 6.3 Addon/Assembly-Plugin Dual-Layer Architecture

- **Scan overhead**: scans `addons/` directory at startup, typically 5~10 Addons, scan time < 100ms, negligible
- **Memory usage**: each Addon's Python module is loaded only when instantiated; disabled Addons do not consume memory
- **Low-end devices**: recommend enabling only necessary Addons (e.g. primary school bridge + grey box); disabling unused Addons reduces memory footprint
- **Foundation Addon** (portable Python runtime): force-loaded at startup, ~200~300MB memory (including portable Python interpreter); this is the minimum requirement for system operation
