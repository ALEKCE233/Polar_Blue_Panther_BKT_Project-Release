# PBP_BKT development specification (DEV_GUIDE.md, V2.4.2)

> **Bilingual edition / 双语版本**：本文件英文译文在前、中文原文在后；译文为机器辅助参考译文，若与中文原文有歧义，以中文原文为准。
> The English translation appears first, followed by the original Chinese text. The translation is machine-assisted for reference; the Chinese original prevails.


> Development discipline for maintainers. Starting from V2.0.0, new algorithm engine layer specifications are added above the original architecture redline (see project_arch.md Chapter 8); V2.0.1 is updated simultaneously (relaxed self-test, module identification, occupancy detection, safe mode); **V2.2.0 major architectural changes**: BKT inference kernel independently serves Flask (bkt_core_server.py, port 5001, local isolation sandbox), and the main client only passes HTTP API Calling the kernel, dual-process architecture, the client is permanently closed source. **V2.3.0 architecture changes**: Establish a two-layer plug-in system (module-addon vs plug-in) + dual role classification of modules (🟩Basic base / 🟢Optional extension). **V2.4.0 architecture destructive reconstruction**: Abolish all forward compatibility logic of v2. **V2.4.1**: Kernel degradation fix + start Splash.
> Language: Chinese and English. Principle: **New functions converge to peripheral modules; do not change bkt_core.py; new code must be included in the selftest self-test and regression toolkit. **

---

## 1. Top-level rules

1. **Algorithm freezing**: `bkt_core.py` (Python) and `bkt-core.js` (JS transplant) are **frozen algorithm areas**, and modification of the function body is prohibited. If the changes are really needed, you must: synchronize modifications on both ends → rerun the No. 19 dual-engine consistency test (diff=0) → full regression.
2. **Register to schedule**: Front-end algorithm calls can only go through `KTS.dispatch("算法ID", ...)`; the algorithm ID must first be registered in KTR (`kt-algorithms.js`). UI/business code is prohibited from directly calling bkt-core.js underlying functions.
3. **Peripheral priority**: New functions (export, UI, caching, monitoring, configuration) are placed in the corresponding peripheral modules; only pure calculations are retained in the algorithm layer.
4. **Self-test synchronization**: To add/delete/rename any files or front-end functions, `PY_CORE` / `STATIC_FILES` / `FRONTEND_MARKERS` / `REQUIRED_INTERFACES` of `selftest.py` must be synchronized, and selftest must be PASS.
5. **Test first**: New functions must have regression tests (Python side entry `tests/py/`, front-end entry `tests/js/`), and all 630+ items must have 0 failures.
6. **Environment baseline**: Functions involving Python subprocess/environment detection must go through `envprobe.py` level three detection (system 3.12 baseline → module-addons → boot), **it is prohibited to bypass baseline verification and to relax the version**.
7. **Document synchronization**: Update README + project_arch + verification list + two manuals (bilingual in Chinese and English) for each release, and keep them in the version directory; version number discipline (see project_arch 12.5).

## 2. V2.2.0 architecture change specifications (major; Architecture isolation)

### 2.1 Red lines of dual-process architecture

Starting from V2.2.0, the system is divided into two completely independent processes:

| Process | File | Port | License |
|:---|:---|:---|:---|
| BKT Inference Kernel | `bkt_core_server.py` | 5001 (127.0.0.1 only) | PBP Private Closed Source |
| PBP Master Client | `app.py` | 5000 (127.0.0.1 only) | PBP Private License (Closed Source) |

**Hard Red Line**:
1. Client ** prohibits ** `import bkt_core`, prohibits copying kernel code, prohibits running in the same process, prohibits sharing memory
2. Client and kernel communicate **only** through HTTP API (JSON)
3. The kernel service only listens to `127.0.0.1` and is prohibited from being exposed to the outside world.
4. New computing functions must be added through the kernel service API, and rewriting algorithms on the client is prohibited.
5. The front-end `static/kt/` JS engine** is only for reference and fallback**, the actual calculation path is through the Python kernel service

### 2.2 Release package specifications

Starting from V2.2.0, the official release package (zip) contains by default:

```
bkt_app_v220/
│   ├── PolarBluePanther_BKT.exe  # 启动器 exe（bkt_app 目录下，双击运行）
├── bkt_app/                       # 主程序源码
│   ├── app.py                     # 主客户端 Flask 服务（端口 5000）
│   ├── bkt_core_server.py         # BKT 推理内核 Flask 服务（端口 5001）
│   ├── start_all.py               # 双进程启动脚本
│   ├── static/                    # H5 前端
│   ├── EULA.md                    # 最终用户使用协议
│   ├── LICENSE-CORE.md            # 内核许可（PBP 私有闭源）
│   ├── LICENSE-CLIENT.md          # 客户端许可（PBP 私有）
│   ├── LICENSE-MODULE.md          # 模组许可（MIT）
│   ├── LICENSE-ASSET.md           # 素材许可（CC-BY-NC-SA 4.0）
│   ├── ARCHITECTURE_COMPLIANCE_REPORT.md  # 架构隔离合规性确认报告
│   └── ...
└── PBP_Python_module_addon_v0.0.2/  # 官方外挂模组（与 bkt_app 同级）
    ├── python-3.12.0-embed-amd64/    # 便携 Python 3.12
    ├── offline_pkgs/                  # 预编译 wheel 依赖
    └── manifest.json
```

**Packaging process**:
1. After the source code modification is completed, run `bkt_app\build.bat` to generate exe (PyInstaller package launcher.pyw)
2. Move `dist\PolarBluePanther_BKT.exe` to the `bkt_app_v220\bkt_app\` directory
3. Clean up `build/`, `dist/`, `.spec` temporary files
4. Confirm that `PBP_Python_module_addon_v0.0.2\` is in the root directory (same level as `bkt_app\`)
5. The entire `bkt_app_v220\` directory is packaged as zip and released

### 2.3 Kernel API Contract

Kernel services expose the following standardized HTTP APIs (all listening on 127.0.0.1:5001):

| API | Method | Function |
|:---|:---|:---|
| `/api/health` | GET | Health Check |
| `/api/version` | GET | Kernel version information |
| `/api/gen` | POST | Generate default student sequence |
| `/api/run` | POST | Perform BKT complete calculation |
| `/api/stats` | POST | Calculate statistical indicators |
| `/api/warn` | POST | Calculate warning level |
| `/api/fit` | POST | EM fitting parameters |
| `/api/predict` | POST | Predict mastery probability |
| `/api/grade` | POST | Level conversion |

**When adding a new kernel API**: `bkt_core_server.py`, the `core_call()` agent of the client `app.py`, the selftest checklist, and the README API document must be updated simultaneously.

### 2.4 Start the title Splash specification (new in v2.4.1)

The desktop startup title is a **pure presentation layer** located at `splash/`, which plays before the Pre-test browser window. During maintenance, observe:

| Rules | Description |
|:---|:---|
| **Zero third-party GUI dependencies** | Only Windows standard library `tkinter` + `winsound` + `ctypes` (winmm playback/gdi32·user32 black screen detection) + `time` is allowed. **Introduction of PIL/Pillow/OpenCV/PyQt is prohibited. Starting from v2.4.2, black screen detection uses pure GDI sampling (the old version of PIL.ImageGrab cannot be imported in portable Python and frozen exe, which will cause the MCI black frame on the 4th generation i3/old core display to never fall back). |
| **Failure must be silent** | Missing frame/missing wav/no display/Tk initialization failed → return immediately, never pop-up window, never block startup (acceptance S7). All player exceptions are swallowed in `play_splash()`. |
| **No business** | `splash_player.py` only reads its own materials, does not import any app/bkt_core/registry/plug-ins, does not write status, and does not connect to the Internet. |
| **Material specifications** | `splash/frames/frame_001..frame_098.png` (15fps, 1280×720, PNG), `splash/Activate_Animation.wav` (44.1kHz stereo); automatically shut down after about 6.5 seconds; ESC / click to skip immediately; 12 seconds hard watchdog to ensure the bottom. |
| **Three entries are played together** | exe is played by `launcher.pyw` after single instance detection and before port check; `run.bat` is played by `pretest.py` at the beginning; `start_all.py` is played after kernel Popen and before `wait_for_port` (in parallel with kernel initialization). |
| **Play only once upon startup** | Set the environment variable `PBP_SPLASH_SHOWN=1` after the launcher plays. The subsequent pretest sub-process inherits this variable and skips it directly; be sure to retain this deduplication logic when changing the entry. |
| **Whitelist** | `splash/` `APP_CORE_DIRS` that has been added to `plugin_scanner.py`, Pre-test will not regard 98 frames as unknown files; this whitelist will be maintained simultaneously when adding a new material directory. |

**Key points of packaging (PyInstaller)**:
- `build.bat` already contains `--hidden-import winsound --add-data splash;splash`; change the frame/voice and then re-`build.bat` to embed it.
- Key pitfall: `splash_player.py` is a **data file** packaged with `--add-data`, which is dynamically loaded by `importlib` in the frozen exe. **PyInstaller static analysis cannot scan its internal `import` module**. Therefore, the player** is only allowed to rely on `os/sys/time/tkinter/winsound/ctypes`** (both are Windows standard libraries, PyInstaller/Nuitka are built-in, no additional hidden-import is needed; `ctypes` is used for winmm video playback and gdi32/user32 black screen detection). Because `import glob` reported `ModuleNotFoundError: No module named 'glob'` in a frozen environment, we have switched to `os.listdir` to enumerate frames; we used `from PIL import ImageGrab` for black screen detection, but it could not be imported in portable Python or frozen exe (the MCI black box of the old machine never goes back, v2.4.2 has been changed to pure GDI sampling + two reviews). Any new import that is not the above **standard library** must also add `--hidden-import` to `build.bat`, otherwise it will fail silently in the exe.
- Material parsing order: Disk `<app>/splash/` first, followed by `sys._MEIPASS/splash/` (embedded pocket).
- Freeze the exe's title sequence: `launcher.pyw` Play the title first (the kernel/client may not have started yet, so it does not depend on the 5000 port), then enter Pre-test and start the service; do not move the title after the port check, otherwise the "Connect to running service" path will skip the title.

---

## 4. Algorithm engine specifications (from V2.0.0 onwards, V2.2.0 synchronization; Algorithm engine)

### 2.1 New algorithms (such as DKT)

```text
1. 在 static/kt/ 新建纯函数文件 dkt-core.js（不碰 DOM、无模块级可变全局，参照 bkt-core.js）
2. 在 kt-algorithms.js 注册元数据：{ id, version, name, engine:"js", inputs, outputs, desc, fn }
3. index.html 脚本区按顺序加入新文件；selftest STATIC_FILES 同步
4. 如 Python 侧有对应实现：复用注册表统一出入参契约，新增双引擎一致性测试（参照 19 号）
5. 回归工具包新增用例后全量跑通
```

### 2.2 Modify algorithm logic

Only changes to the `static/kt/` (frontend) or module-addons side (Python baseline); **zero changes** to the main application (index.html / app.js / app.py).

### 2.3 Sandbox discipline

- The Worker sandbox only calculates, verifies, and status iterates; it does not operate the DOM or read or write files.
- Main thread ↔ The sandbox only transmits standardized pure JSON (functions/DOM/circular references are prohibited).
- Sandbox exceptions must be downgradeable (timeout → main thread) and never crash the main application.

### 2.4 module-addons discipline

- Portable Python is only used for **benchmark regression/result comparison**; business reasoning is in the front-end sandbox, and responsibilities are isolated.
- Every time the module is updated, `module_version` of `manifest.json` must be upgraded (strict verification by the main application).
- Portable Python process-level temporary environment: no changes to PATH, no registry writing, and no residue after use.
- All dependencies must be precompiled with **win_amd64 wheel** (source code compilation is prohibited to prevent inconsistent results due to ABI differences).

---

### 2.5 Kernel defect repair annotation (v2.4.1): BKT all-right/all-wrong degradation (unrecognizable parameters)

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

## 1. Top-level Rules (English)

1. **Frozen algorithms**: `bkt_core.py` and `bkt-core.js` are frozen. Any change must touch BOTH sides, re-run the dual-engine consistency test (19, diff=0) and the full regression.
2. **Register before dispatch**: frontend algorithm calls go ONLY through `KTS.dispatch("id", ...)`; the id must be registered in KTR (`kt-algorithms.js`). Never call bkt-core.js internals from UI/business code.
3. **Peripheral first**: new features (export, UI, cache, monitoring, config) belong to their peripheral module; the algorithm layer stays pure computation.
4. **Self-check in sync**: any added/removed/renamed file or frontend function must update `selftest.py` (`PY_CORE`/`STATIC_FILES`/`FRONTEND_MARKERS`/`REQUIRED_INTERFACES`); selftest must PASS.
5. **Tests first**: every feature needs regression tests (`tests/py/` or `tests/js/`); the full suite (630+) must be 0-failure.
6. **Environment baseline**: Python subprocess/environment features must use the `envprobe.py` 3-tier probe (system 3.12 baseline → module-addons → guided install). Never bypass or relax the baseline.
7. **Docs in sync**: every release updates README + project_arch + checklist + both manuals (bilingual), kept in the version directory; version-number discipline (see project_arch 12.5).

## 2. Algorithm Engine Rules (English)

- **New algorithm (e.g. DKT)**: create a pure-function file in `static/kt/` (no DOM, no module-level mutable globals, mirror bkt-core.js); register metadata in `kt-algorithms.js`; add the file to index.html and selftest `STATIC_FILES`; add a dual-engine consistency test if a Python twin exists; run the full regression.
- **Algorithm change**: modify only `static/kt/` (frontend) or the module-addons side (Python baseline); the main app (index.html/app.js/app.py) stays untouched.
- **Sandbox discipline**: worker sandbox computes only; standardized pure JSON between threads (no functions/DOM/cyclic refs); sandbox failures must degrade (timeout → main thread), never crash the app.
- **module-addons discipline**: portable Python is for baseline regression only; bump `module_version` in manifest.json on every module update; portable Python never touches PATH/registry; use only prebuilt **win_amd64** wheels (no source builds).

---

## 8. V2.0.1 Supplementary disciplines (revised/repaired constraints)

1. **Loose self-test only relaxes "prompts", not "calculations"**: The Python version check of pretest can be reduced to warning release, but the **strict baseline determination** of `envprobe` (envprobe.py and BASELINE_PY/BASELINE_ARCH/BASELINE_DEPS) cannot be relaxed - the baseline regression only recognizes 3.12.x + amd64.
2. **Dual-track occupancy detection**: `pretest.py`'s H5 occupancy detection (5000 port) and `launcher.pyw`'s exe occupancy detection (process snapshot API excludes itself and the onefile parent process) are independent; when adding other ports/processes, maintain the same "detection → pop-up standard copy → end process/block startup" mode, and the copy is bilingual in Chinese and English.
3. **Module Identification Contract**: The new module directory must contain `manifest.json`; the official module must be `"official": true` and `module_version` must be consistent with `envprobe.ADDONS_MODULE_VERSION`, otherwise it will be treated as unofficial/invalid. Directory name extension changed to `envprobe.ADDONS_DIR_NAMES` (currently compatible with `PBP_Python_module_addon` and `module-addons`).
- **Module installation location (both supported)**: ① Place it inside the `bkt_app/` directory; ② Place it in the same level directory of `bkt_app/` (that is, the same level as bkt_app in the general directory). `envprobe._find_addons_dirs` will be searched both inside base_dir and in the parent directory.
4. **Safe mode only does "prompt + confirmation"**: The safe mode information of the crash pop-up window (/api/env_probe linkage) does not change the calculation engine selection; do not use safe mode to introduce new business functions.
5. **Front-end app.js is still a high-risk module**: In safe mode, only the crash branch and i18n key of `initCacheSystem` will be changed; run special test No. 22 before major changes.
## 9. PBP plug-in module standard (Addon/Assembly-Plugin, **schema 2.4.0**)

> **v2.4.0 architecture destructive refactoring**: abolish all forward compatibility logic of v2.x. The old version `plugin_loader.py` (module-addon / plugin-library two-tier system) has been deprecated and replaced by the new `addon_loader.py`. The old version of the module (schema_version != "2.4.0", addon_type != "module_addon") **directly refuses to load, does not pop up, and does not silently reveal**.
>
> Two-tier system:
> - **Addons (plug-in module)**: system-level capability provider, scans the `addons/` directory, has an independent registry namespace, can be interdependent and version interlocked
> - **Assembly-Plugins (Module Plugins)**: Business scenario functions are placed in the `plugins/` subdirectory of the host Addon and must rely on the specified Addon to take effect.

### 9.1 Addon directory structure (standard)

```
addons/
├── pbp.python_runtime_v0.1.0/          # 官方底座 Addon
│   ├── manifest.json
│   └── ...
├── pbp.primary_school_bridge_v1.1.0/  # 官方桥接 Addon（五学科统一 UI：知识组块/五档分布/素养雷达/灰箱置信）
│   ├── manifest.json
│   ├── bridge_engine/
│   └── plugins/                        # 下属 Assembly-Plugins
│       ├── pbp.primary_school.chinese_v1.1.0/
│       │   ├── manifest.json
│       │   └── ...
│       └── pbp.primary_school.math_v1.1.0/
│           ├── manifest.json
│           └── ...
├── pbp.chart3d_v0.1.0/                 # 官方三维矢量图表 Addon
└── pbp.eternal_sofia_v0.1.0/           # 官方 AI Addon（v0.1.0 跨模组只读联动：灰箱/学科/2D/3D）
    ├── manifest.json
    └── ...
```

Scan location: `bkt_app/addons/`, parent directory `addons/`, module folder placed directly in the parent directory (fool-proof and compatible).

### 9.2 Addon manifest.json standard field

| Field | Required | Description |
|---|---|---|
| `schema_version` | **Yes** | Must be equal to `"2.4.0"`, otherwise the loading will be directly refused |
| `addon_type` | **Yes** | Must be equal to `"module_addon"`, otherwise it will be rejected directly |
| `addon_id` | Yes | Globally unique ID, `pbp.` prefix namespace |
| `addon_name` | Yes | Display name |
| `addon_version` | Yes | Semantic version (such as `1.0.0`) |
| `compat_app` | No | Compatible with main program version constraints (such as `>=2.4.0,<2.5.0`) |
| `entry_point` | No | Module entry, such as `"bridge_engine.runner:PrimarySchoolBridge"` (`模块:类名`) |
| `registry_namespace` | No | Independent registry namespace (such as `pbp.primary_school_bridge`) |
| `dependencies` | No | **Hard dependency** list `[{"addon_id": "...", "version": ">=1.0.0"}]`; missing or version unsatisfied, this Addon is disabled (passive failure) |
| `linkages` | No | **Soft linkage (Addon↔Addon)** list `[{"addon_id": "...", "capability": "能力说明"}]`; **Never block loading**, gracefully degrade when the partner is missing. See Section 9.8 for details |
| `supported_plugins` | No | Supported Assembly-Plugin version range, `{plugin_id: ">=1.0.0,<2.0.0"}` |
| `can_disable` | No | Whether to allow users to disable (base set to `false`) |
| `official` | No | Is it official (Boolean) |
| `signature` | No | Official signature (only official if it matches the whitelist) |
| `publisher` | No | Publisher ID |
| `ui` | No | UI panel configuration (see Section 9.5) |

### 9.3 Assembly-Plugin manifest.json Standard fields

| Field | Required | Description |
|---|---|---|
| `schema_version` | **is** | Must equal `"2.4.0"` |
| `plugin_type` | **is** | Must equal `"assembly_plugin"` |
| `plugin_id` | Yes | Globally unique ID |
| `plugin_name` | Yes | Display name |
| `plugin_version` | Yes | Semantic version |
| `host_addon` | **YES** | Host Addon ID (must exist and be loaded) |
| `entry_point` | No | Plug-in entry (`模块:类名`), the host Addon instance is passed in during instantiation |
| `registry_namespace` | No | Plug-in independent registry namespace |
| `official` / `signature` / `publisher` | No | Same as Addon |
| `ui` | No | UI panel configuration (see Section 9.5) |

**Plugin prohibited fields**: `dependencies` / `compat_app` / `supported_plugins` appear in the Plugin manifest and directly refuse to load.

### 9.4 Version verification and dependency closure

1. **Main program compatibility check**: `VersionGuard.check_app_compat(app_version, compat_app)`, if not satisfied, reject directly
2. **Dependency Closure Verification**: Iteratively eliminate Addons with missing dependencies/unsatisfied versions until the set is stable (transitive failure: A depends on B, and after B is eliminated, A is also eliminated)
3. **Topological Sorting**: Perform DFS topological sorting on valid Addons to detect circular dependencies (nodes on the circular chain are disabled)
4. **Plugin version range verification**: `supported_plugins` of the host Addon limits the plug-in version. If it is not satisfied, it will be ignored directly.

### 9.5 UI panel configuration (v2.4.1 already supported)

Both Addon and Plugin can declare the `ui` field in the manifest, and the main program automatically loads its UI panel:

```json
"ui": {
  "panel": "ui/panel.html",
  "scripts": ["ui/panel.js"],
  "kind": "panel",
  "name": "小学课标总览"
}
```

| Field | Description |
|---|---|
| `panel` | Panel HTML fragment path (relative to Addon/Plugin root directory) |
| `scripts` | List of JS files loaded together |
| `kind` | `"panel"` (default, shown in ModuleAddons tab) or `"skin"` (skin, exception) |
| `name` | Drop-down menu display name (addon_name/plugin_name is used by default) |

**Resource Service**: `/addon_asset/<addon_id>/<path:filename>` routing provides UI static resources with path traversal protection (`resolve_asset()` / `resolve_plugin_asset()`).

### 9.6 Calling API at runtime

The main program provides four Addon/Plugin bridge routes to the outside world:

| Route | Method | Function |
|---|---|---|
| `/api/modules/list` | GET | List all Addon + Plugin (for panel) |
| `/api/modules/enable` | POST | Enable Addon or Plugin |
| `/api/modules/disable` | POST | Disable Addon or Plugin |
| `/api/modules/refresh` | POST | Rescan load |
| `/api/addons/ui` | GET | List enabled Addons with UI (including subordinate Plugins with UI) |
| `/addon_asset/<addon_id>/<path:filename>` | GET | Provide UI static resources |
| `/api/addon/invoke` | POST | Call a registered method under the Addon/Plugin namespace |
| `/api/addon/stream` | POST | Streaming call (SSE) target method must be a generator function |

`/api/addon/invoke` and `/api/addon/stream` request body:
```json
{
  "addon_id": "pbp.primary_school_bridge",
  "plugin_id": "pbp.primary_school.math",
  "method": "evaluate",
  "args": [],
  "kwargs": {}
}
```
- When `plugin_id` is not empty, call the namespace method of the host Addon plug-in (`invoke_plugin`)
- Call Addon's own namespace method (`invoke`) when `plugin_id` is empty
- Only alphanumeric underscores are allowed in method names (regular whitelist) to prevent unauthorized calls

### 9.7 State persistence

| Documentation | Content |
|---|---|
| `addon_states.json` | Addon enable/disable status (`{addon_id: bool}`) |
| `plugin_states.json` | Assembly-Plugin enable/disable status (`{plugin_id: bool}`) |

The disabled state of the base Addon (`can_disable=false`) is ignored and always forced enabled.

### 9.8 Three communication protocols (v2.4.2 clearly documented; Three communication protocols)

The system has three sets of non-overlapping communication protocols. Any cross-layer/cross-module calls must be in the correct place, and mixing is prohibited.

| Agreement | Parties | Communication carrier | Nature of relationship | Consequences of absence |
|---|---|---|---|---|
| **P1 main program ↔ Addon** | Client ↔ Plug-in module | manifest + registry namespace + `/api/addon/*` routing; all computing classes go through the kernel HTTP | Addon is pluggable; `dependencies` is a **hard dependency** | Hard dependency is missing → Addon is disabled (passive failure); Addon itself is missing → the main program bare core runs normally |
| **P2 Addon ↔ Plugin** | Host Addon ↔ Its Assembly-Plugin | Host `plugins/` slot + each independent namespace + instantiation parameters `(registry_bridge, host_instance)` | **Plugin is removable, the host must not rely on any Plugin to survive** | Single Plugin is missing/initialization failed → only mark the Plugin, **host is enabled as usual** |
| **P3 Addon ↔ Addon** | Two parallel Addons | Registry namespace + `linkages` Soft linkage + three bridge methods `link_has/link_call/link_get` | **Soft linkage (linkage), always optional, can be cut off** | Missing linkage partner → detection returns `False` / `default`, the caller takes the downgrade branch, **never throws an error, does not affect loading** |

**P2 Key Rules (Host must be able to survive unplugging any Plugin)**
1. The `on_load()` and self-registration methods of the host Addon are prohibited from importing any sub-plugins under `plugins/`; the host can only use `registry.has("<plugin_ns>.method")` to detect whether the plug-in is present at runtime.
2. Plug-in discovery must be "**appears only if it exists**": For example, subject bridging only issues cards (`_is_installed()`) for subject plug-ins that are actually registered `get_knowledge_blocks`, and does not allow keyword guessing or built-in plug-in logic.
3. The loader uses **independent try/except** instantiation (`_instantiate_plugin`) for each Plugin. If a plug-in fails to initialize, it only writes `entry_error`, without dragging down the host and other plug-ins.
4. Reverse: Plugin is the business plug-in of the host. The plug-in is not loaded when the host is not loaded (`enabled = plugin_enabled and host_enabled`).
5. **Addons without plug-in slots (only linkage pipelines) are exceptions**: For example, `grey_box` and `python_runtime` do not have a `plugins/` directory and do not require "plug-in removal", but if they call other Addons, they still need to use P3 soft linkage.

**P3 key rules (linkage ≠ dependency, must be cut off)**
1. **Hard dependency** writes `manifest.dependencies`, without this Addon is disabled; **soft linkage** writes `manifest.linkages`, **never blocks loading** (forces `optional=True` during parsing). The two semantics cannot be mixed.
2. All linkage calls must use the three bridge methods, and all guarantee that exceptions will never be thrown:
- `link_has("namespace.method") -> bool`: Detect whether the partner interface exists;
- `link_call("namespace.method", *args) -> (ok, result)`: `ok=False` indicates that the partner is missing/not enabled/called abnormally;
- `link_get("namespace.method", default=...) -> result|default`: If the partner is missing, the default value will be returned directly.
3. Addon can also bring its own equivalent read-only `_has()/_call()` (such as `integration_context.py`), but it must be silently degraded internally `try/except`, and the missing linkage partner must not be allowed to turn into a loading failure.
4. Judgment criteria: **A must be able to use normally if it has B or not** (the function of A calling B only lacks linkage enhancement); if A `entry_error` or the core function is unavailable due to the absence of B, this is an unqualified implementation, and the relationship should be changed back to a hard dependency `dependencies` (provided that it is really necessary), otherwise it will be repaired according to soft linkage.

**Passed non-destructive testing (v2.4.2, `test_protocol_audit.py`, all 23 items passed)**
- Unplug **all** Plugins of `panther_paw` / `eternal_sofia` / `primary_school_bridge`: the host is still `enabled`, `entry_error` are empty, and the host's own methods can be called normally; subject bridging has all subjects `installed=false` and prompt word portraits `active=false` without plug-ins.
- Unplug Sofia's three soft linkage partners (grey box/subject bridge/3D diagram) at the same time: Sofia still `enabled`, `entry_error` are empty, `integration_context.gather()` safely returns to the downgrade context, `get_status()` is normal.

---

## 9. Supplement, Addon/Plugin Field Cheat Sheet (v2.4.0)

### Addon required fields
- `schema_version = "2.4.0"`
- `addon_type = "module_addon"`
- `addon_id` (`pbp.` prefix is globally unique)
- `addon_name`
- `addon_version`

### Addon recommended fields
- `compat_app`
- `entry_point`（`模块:类名`）
- `registry_namespace` (`pbp.xxx` is globally unique)
- `dependencies`
- `supported_plugins`
- `can_disable`
- `ui` (if panel provided)

### Assembly-Plugin required fields
- `schema_version = "2.4.0"`
- `plugin_type = "assembly_plugin"`
- `plugin_id`
- `plugin_name`
- `plugin_version`
- `host_addon`

### Assembly-Plugin recommended fields
- `entry_point`
- `registry_namespace`
- `ui` (if panel provided)

### Assembly-Plugin prohibited fields
- `dependencies`
- `compat_app`
- `supported_plugins`

---

## 10. Addon/Assembly-Plugin Development specifications (v2.4.0 architecture reconstruction)

> Goal: When adding Addon/Assembly-Plugin, it does not violate the algorithm freezing red line and can be correctly classified and loaded by `addon_loader.py`.

### 10.1 Addon Development Guide

1. **Determine the role first**:
- Provide "the basic computing environment that the system relies on" (such as portable Python) → `can_disable=false` (base, forced loading at startup)
- Provide "extra functions that can be turned on and off by the user" → `can_disable=true` (extended, can be started and stopped during runtime)
2. **Manifest required fields**: `schema_version="2.4.0"`, `addon_type="module_addon"`, `addon_id` (`pbp.` prefix is globally unique), `addon_name`, `addon_version`
3. **Registry isolation**: All external interfaces are only registered in their own `registry_namespace` (such as `pbp.primary_school_bridge.evaluate`), and do not enter the main program core registry `bkt.*`/`state.*`; cross-module calls must explicitly reference the other party's namespace.
4. **Dependency Statement**: Write `{"addon_id": "...", "version": ">=1.0.0"}` in `dependencies`, and the loader will automatically perform dependency closure verification and topological sorting
5. **Don’t import the kernel**: Addon can only use computing power indirectly through the main client HTTP API. **It is prohibited to import/copy `bkt_core` kernel code** (keep the dual-process isolation red line)
6. **UI Panel**: If you need to customize the panel, add the `ui` field in the manifest (see Section 9.5)
7. **Only soft linkage across modules**: When you want to use the ability of another Addon of the same level, declare `linkages` and use `link_has/link_call/link_get` (see 9.8 P3); the missing partner must be downgraded and will not affect this Addon. Only write `dependencies` if "you can't run without it".
8. **Host with plug-in slot**: The host `on_load()` and its own methods are prohibited from importing their own `plugins/`, and only `registry.has()` detection is allowed; unplugging any plug-in, the host must run as usual (see 9.8 P2).

### 10.2 Assembly-Plugin Development Guide

1. **Positioning**: business scenario level functions, placed in the `plugins/` subdirectory of the host Addon
2. **manifest required fields**: `schema_version="2.4.0"`, `plugin_type="assembly_plugin"`, `plugin_id`, `plugin_name`, `plugin_version`, `host_addon`
3. **Forbidden fields**: cannot have `dependencies` / `compat_app` / `supported_plugins` (if present, loading will be refused)
4. **Host relationship**: `host_addon` must be declared. When the host Addon is not loaded, the plug-in will not be loaded either.
5. **UI Panel**: If you need to customize the panel, add the `ui` field in the manifest, and the panel will be rendered in the unified panel of the host Addon.
6. **Instantiation Convention**: `entry_point` is `模块:类名`, and two parameters are passed in during instantiation: `(registry_bridge, host_addon_instance)`, which can access the instance of the host Addon.
7. **Unpluggable (P2 protocol)**: If a single Plugin is missing/removed/failed to initialize, **only affects this Plugin**, the host Addon and other Plugins must be loaded and run as usual. Therefore Plugin must not be hard-imported in the host `on_load()`; the host can only detect it at runtime. The Plugin itself needs to register itself in `on_load()` and unregister its own namespace in `on_unload()`.

### 10.3 Hot plug constraints

- **Base Addon** (`can_disable=false`): Forced loading at startup, cannot be disabled/replaced/uninstalled during operation
- **Extended Addon** (`can_disable=true`): Clean start and stop during runtime - instantiate + register namespace + adjust `on_load()` when enabled; when disabled, first confirm that no other Addon depends on it, then unregister the namespace + adjust `on_unload()`
- **Assembly-Plugin**: Follow the host Addon to start and stop; when the host is disabled, the plug-in is automatically disabled; when the host is enabled, press `plugin_states.json` to decide whether to enable the plug-in

### 10.4 Plug-in local service life cycle and heartbeat watchdog (v2.4.1 repair)

> Applicable to Addons that will pull up **sub-process services** (such as Eternal-Sofia's `127.0.0.1:5010` inference service) on the local machine. The purpose is to eradicate the orphan process problem of "the child process remains occupying the port after closing the page/forcibly killing it and will not be recognized at the next startup".

**Loading strategy (lazy loading, mandatory)**
- Model/heavy services are **disabled** from automatically starting when the Addon panel loads; only allowed if the user clicks an explicit button such as "load model" `start_server`.
- Provide an independent "Stop/Uninstall (stop/unload)" button; terminate the old child process and confirm port release before switching models.

**Triple uninstall guarantee (implemented on the host side, Addon does not need to be written by yourself)**
1. The front-end `index.html` life cycle script uses `navigator.sendBeacon` to send `POST /api/addon/page_close` in `pagehide` / `beforeunload`, and the host traverses Addon to adjust it `stop_server` (the reload scenario is reliable).
2. **UI Survival Heartbeat**: `POST /api/addon/heartbeat` is sent every 10 seconds while the page is open (`sendBeacon`, `pageshow` are reissued immediately).
3. **Backend watchdog** (`PBP_UI_WATCHDOG` block in `app.py`): The daemon thread scans every 5s; if `get_status()` of an Addon shows that its local service is still running (`running/process_alive/server_running/port_in_use` is true), and the heartbeat has been missing for **40s** continuously (about 3 times), it is determined that the page has been truly closed, and the child process is automatically `stop_server` recycled and printed. `[watchdog] 控制台页面已离开…自动卸载外挂服务`.

**Why a heartbeat is needed**: Controlled tests have proven that `sendBeacon` is reliable when reloading a full page, but the browser **will discard the uninstall beacon** when the tab is actually closed, resulting in an orphan process. The heartbeat watchdog is complementary to `sendBeacon`: even if the page is open and the tag (FakeShell/VectorGraphics/ModuleAddons is switched to the background SPA), it will not be triggered (the page is not hidden and the heartbeat will not be interrupted); the page will only be recycled when you leave/close the console.

**Port occupancy determination (the only authoritative)**: To determine whether a port is occupied, you can only use the `LISTENING` line of `netstat`; the old non-blocking socket `connect_ex` will return `WSAEWOULDBLOCK(10035)` for an idle port, and it must not be judged as "occupied" based on this. The `is_port_in_use()` of `server_launcher.py` has been corrected accordingly, and `cleanup_orphan()` will recycle the last remaining co-port child process at `on_load()`.

**Addon access contract**: Addons that need to be automatically uninstalled by the host/managed by the watchdog must provide `start_server` / `stop_server` / `get_status` on the host instance (return `server` dictionary, including `running/process_alive/server_running/port_in_use` and other keys); the host only calls through the `invoke` whitelist method name and does not directly import Addon internals.

---

## 11. Module management panel front-end development specifications (v2.4.1 synchronization)

> The console "Mod Management" panel lists all Addons and Assembly-Plugins. The panel only displays the start and stop status of Addon and Assembly-Plugin, and the UI panel content is provided by Addon/Plugin itself (through the `ui.panel` field).

### 11.1 Check box status specification

| Role | Checkbox performance | Interaction |
|---|---|---|
| 🟩 Base Addon (`can_disable=false`) | **Lock gray check state** (always checked, grayed out and cannot be clicked) | Side note "System basic computing base, cannot be disabled" |
| 🟢 Extended Addon (`can_disable=true`) | Can be checked/cancel (follows the current state of `addon_states.json`) | Click to trigger the enable/disable process |
| Assembly-Plugin | Can be checked / can be canceled (follows `plugin_states.json` current state) | Automatically grayed out when the host Addon is disabled |

### 11.2 Dependence on pop-up interception specifications

When a user attempts to disable an extension that is dependent on another enabled Addon:
1. The loader **intercepts the disabled operation** (the status remains unchanged and does not uninstall)
2. A standardized prompt box pops up: **"Module [XXX] is dependent on [YY Extension Module] and cannot be disabled. Please close the plug-in that depends on it first"** (bilingual in Chinese and English)
3. Make a list of "modules that depend on it" and guide users to close the modules that depend on it first.

If the dependencies are not met when enabling Addon (the host is not loaded, the version does not match) → the activation is also refused and the reason is explicitly stated on the panel.

### 11.3 State persistence

1. After the user successfully starts and stops the panel, the status is immediately written to `addon_states.json` / `plugin_states.json`
2. Read these two files before initial rendering of the panel, and restore each Addon/Plugin check state accordingly.
3. Base Addon ignores the disabled mark in persistence and is always forced to enable
4. When the status file is damaged, fall back to the default (all extensions enabled), no white screen and no error.

### 11.4 UI panel loading mechanism

1. The main program obtains the list of enabled Addons with UI through `/api/addons/ui` (including subordinate Plugins with UI)
2. The user selects an Addon in the "ModuleAddons tab" drop-down menu → loads its `ui.panel` HTML fragment to the panel area
3. The Addon's UI panel can further display the entrance to the subordinate Plugin (for example, the bridge Addon's overview panel has a "Select Subject" card)
4. The Plugin’s UI panel loads static resources through `/addon_asset/<addon_id>/<path:filename>`
5. The front end interacts with the back end through `/api/addon/invoke` and `/api/addon/stream`

---

## 12. Addon/Assembly-Plugin Development Specification (English, v2.4.0)

- **Addon** = a system-level extension provider. Declare `schema_version="2.4.0"`, `addon_type="module_addon"`, `addon_id` (globally unique, `pbp.` prefix), `addon_name`, `addon_version`. Register interfaces only inside your own `registry_namespace`; declare deps via `dependencies`; never import the BKT kernel (talk via the client HTTP API only).
- **Assembly-Plugin** = a business-scoped feature that lives inside a host Addon's `plugins/` subdirectory. Declare `schema_version="2.4.0"`, `plugin_type="assembly_plugin"`, `plugin_id`, `plugin_name`, `plugin_version`, `host_addon`. **Never** declare `dependencies` / `compat_app` / `supported_plugins`. Its `entry_point` class receives `(registry_bridge, host_addon_instance)` at instantiation.
- **Hot-swap**: foundation Addons (`can_disable=false`) load once at startup, are always force-enabled, and ignore persisted states. Extension Addons are hot-swappable: disabling is blocked when another enabled Addon depends on it. Assembly-Plugins follow their host Addon's lifecycle.
- **Three protocols (§9.8)**: P1 host↔Addon via manifest + registry namespaces + `/api/addon/*` (hard `dependencies` disable the Addon when missing); P2 Addon↔Plugin via the host `plugins/` slot — a host Addon MUST stay enabled and functional when any/all of its plugins are removed or fail, and must never import its plugins at load time (probe with `registry.has`); P3 Addon↔Addon optional linkage via `linkages` and the never-throwing bridge methods `link_has / link_call / link_get` — a missing partner degrades gracefully (returns False / default) and must never break loading. Linkage (optional) is not dependency (required): with or without partner B, Addon A must still work.
- **Panel UI**: the module-management panel lists all Addons and Assembly-Plugins. Addons/Plugins with a `ui` field provide their own panel HTML/JS, loaded dynamically via `/addon_asset/<addon_id>/<path:filename>`. Frontend talks to the backend via `/api/addon/invoke` and `/api/addon/stream` (SSE).

---

## 13. Plug-in UI dynamic injection (v2.4.1 already supported)

> **v2.4.1 has implemented plug-in UI dynamic injection. ** Both Addon and Assembly-Plugin can declare the `ui` field in the manifest, and the main program automatically loads its custom panel.

### Current capabilities

- ✅ Module management panel: display Addon + Assembly-Plugin start and stop status, dependency interception, and status persistence
- ✅ Addon UI panel: Addon with `ui` field, whose `panel.html` + `panel.js` is loaded into ModuleAddons tab
- ✅ Assembly-Plugin UI panel: Plugin with `ui` field, its panel is rendered within the unified panel of the host Addon
- ✅ UI static resource service: `/addon_asset/<addon_id>/<path:filename>` with path crossing protection
- ✅ Backend method call: `/api/addon/invoke` synchronous call + `/api/addon/stream` streaming call (SSE)
- ✅ Sandbox isolation: The plug-in panel is rendered in the panel area of the host Addon and does not pollute the main program style.

### Development method

1. Create a `ui/` subdirectory under the Addon/Plugin root directory and put `panel.html` + `panel.js`
2. Add the `ui` field to the manifest (see Section 9.5)
3. Panel JS communicates with the backend through `fetch('/api/addon/invoke', {method:'POST', body: JSON.stringify({...})})`
4. Use `/api/addon/stream` for streaming generation (such as LLM report generation), and the target method must be a Python generator function

### Design Constraints

- Panel HTML is a **fragment** (not a complete page), and the main program will embed it into the existing DOM structure
- Panel JS does not directly operate the main program DOM, only operates the elements in its own panel
- All backend calls must go through `/api/addon/invoke` or `/api/addon/stream`, do not call other APIs directly
- The panel style should be as self-contained as possible to avoid contaminating the global style of the main program.


---

## 14. v2.4.2 Supplement: Kernel independence and capacity/student number rules (Kernel independence & limits)

> This section is a new development discipline for v2.4.2; if there is any conflict with the previous article, this section shall prevail.

### 14.1 The kernel is an independent program, not the main program module (architectural red line)

- The BKT inference kernel is located at **`panther-bkt-core/`** (`bkt_core.py` / `bkt_core_server.py` / `core_cli.py` / `registry.py` / `manifest.json`), which is at the same level as the main program exe and an independent process. **Only listens to 127.0.0.1:5001 to provide HTTP API**.
- The main program (`app.py` and front-end) **only allows calling the kernel using HTTP (fetch/urllib)**. Strictly prohibited: `import bkt_core`, copying kernel files, running in the same process, sharing memory, and entering the kernel into the main program logic.
- The `app.py` top only adds `panther-bkt-core/` to `sys.path` when needed to parse registry metadata; real calculation requests always go to 5001.
- During startup, `ensure_core_server()` only pulls up the kernel from `panther-bkt-core/`; when this directory is missing, Pre-test has fatally intercepted it with "⛔ No kernel loaded", and **no longer retains the root directory and rolls back with the process** (the old rollback is dead code and has been deleted).
- Kernel `manifest.json`: `kind=pbp.kernel_core`, `core_version` must be consistent with the main program `APP_VERSION` (`selftest._check_v242` will assert).
- Kernel CLI (`core_cli.py`): `--version` / `info` / `run --input X.json [--output Y.json]` (supports both `mini-io-schema-v1` and native `{modules}` input, use `utf-8-sig` to read compatible BOM) / `serve`.
- Authorization boundary: The kernel has a PBP private closed-source license since v2.4.3; the client and the kernel are independent processes and pure network API calls. They are independently authorized and do not infect each other.

### 14.2 Student ID Rules (W3, editable student ID)

- Front-end `state.stuIds` is decoupled from row subscripts; back-end `config_io.py` is regular `_SID_RE = ^[A-Za-z]*[0-9]+$` (front-end isoform `/^[A-Za-z]*[0-9]+$/`).
- Allowed: pure numbers (`502`, `001`), letter prefix + numbers (`A01`, `S27`); prohibited: pure letters, hyphens, numbers before letters, empty string; length ≤16; the last digit must be a number.
- Duplication must be removed; when it is illegal/duplicate, the input box **returns to the original number** (`onStuIdChange(idx,newVal,el)` uses the trigger element to revert, and does not rely on focus).
- The export/snapshot payload must contain `studentIds`; CSV writes `STUDENT,i,号` roster segment, JSON writes `student_ids`; import is mapped by roster DATA/MEMBER, and if there is no roster, it will fall back to the default S##.
- Added `nextStuId()` for new students will be postponed, and existing student numbers will not be rearranged.

### 14.3 Capacity and stuck gate (W4/W5)

- Hard upper limit constants (front-end `static/app.js`, back-end `config_io.py` must be consistent): **Student 1024**; **Block/Number of each item/Group 2048**.
- Large grid windowing: `GRID_PAGE_ROWS=200 × GRID_PAGE_COLS=60`, paging state `state.gridPage[m.id]={row,col}` **Independent by module id**, the page number is not used when cutting modules.
- Deterministic seeds (no regression for expansion, no changes allowed): `rowSeed=100000+mi*10000+si`; `cellSeed`: `ii<1000 → 200000+mi*100000+si*1000+ii`, `ii>=1000 → 900000000+((mi*1024+si)*2048+ii)`.
- Stutter gate: `LAG_WARN_DELTA=200`, single student/item/group change or manual import `Δ>200` pops up for secondary confirmation; **crash recovery path is not blocked** (recovery must be smooth).

### 14.4 Self-test (selftest.py)

- Added `_check_v242(base)`: static assertion of upper and lower limit constants, gates, seed formulas, front-end and back-end student ID rules, kernel manifest exists and `core_version==APP_VERSION`. If any changes are made, a "v2.4.2 consistency error" will be reported in Pre-test.
- When adding/modifying the main program capability, update `selftest.py` and `project_arch_校验清单.md` simultaneously; the source code file must be **UTF-8 without BOM** (Pre-test uses `ast.parse` to read utf-8, and the BOM will report U+FEFF fatal).

### 14.5 Official Addon Adapter Slot

- Addon can be installed or not, but the main program must retain its adaptation bit (ModuleAddons tab + `/api/addons/ui`, `/api/addon/invoke`, `/api/addon/stream`).
- Official Addons (Sofia v0.2.0, Panther-Paw v0.1.0, python_runtime v0.1.0, gray_box, chart3d, primary_school_bridge) are in the official whitelist; new official Addons must update the `plugin_scanner.py` whitelist and signature simultaneously, otherwise they will be marked as 🌐community.

---

<!-- ===== 中文原文 / Original Chinese Text ===== -->

# PBP_BKT 开发规范（DEV_GUIDE.md，V2.4.2）

> 面向维护者的开发纪律。V2.0.0 起在原有架构红线（见 project_arch.md 第八章）之上新增算法引擎层规范；V2.0.1 同步更新（宽松自检、模组识别、占用检测、安全模式）；**V2.2.0 重大架构变更**：BKT 推理内核独立为 Flask 服务（bkt_core_server.py，端口 5001，本地隔离沙箱），主客户端仅通过 HTTP API 调用内核，双进程架构，客户端永久闭源资格。**V2.3.0 架构变更**：建立双层插件体系（module-addon vs plug-in）+ 模组双角色分类（🟩基础底座 / 🟢可选扩展）。**V2.4.0 架构破坏性重构**：废除 v2.x 所有向前兼容逻辑，建立 Addon（外挂模组）/ Assembly-Plugin（模组插件）双层体系，废除旧 plugin_loader.py，启用新 addon_loader.py，新增插件 UI 动态注入能力。**V2.4.1**：内核退化修复 + 启动片头 Splash。
> 语言：中英双语。原则：**新增功能收敛于外围模块；不改 bkt_core.py；新代码必须纳入 selftest 自检与回归工具包。**

---

## 一、总则（Top-level rules）

1. **算法冻结**：`bkt_core.py`（Python）与 `bkt-core.js`（JS 移植）为**冻结算法区**，函数体禁止修改。确需改动必须：双端同步修改 → 重跑 19 号双引擎一致性测试（diff=0）→ 全量回归。
2. **注册才能调度**：前端算法调用只能走 `KTS.dispatch("算法ID", ...)`；算法 ID 必须先注册进 KTR（`kt-algorithms.js`）。禁止 UI/业务代码直接调 bkt-core.js 底层函数。
3. **外围优先**：新功能（导出、UI、缓存、监视、配置）放在对应外围模块；算法层只保留纯计算。
4. **自检同步**：新增/删除/重命名任何文件或前端函数，必须同步 `selftest.py` 的 `PY_CORE` / `STATIC_FILES` / `FRONTEND_MARKERS` / `REQUIRED_INTERFACES`，selftest 必须 PASS。
5. **测试先行**：新功能必须有回归测试（Python 侧进 `tests/py/`，前端进 `tests/js/`），全量 630+ 项必须 0 失败。
6. **环境基线**：涉及 Python 子进程/环境探测的功能必须走 `envprobe.py` 三级探测（系统 3.12 基线 → module-addons → 引导），**禁止绕过基线校验、禁止放宽版本**。
7. **文档同步**：每次发版更新 README + project_arch + 校验清单 + 两手册（中英双语），留在版本目录内；版本号纪律（见 project_arch 12.5）。

## 二、V2.2.0 架构变更规范（重大；Architecture isolation）

### 2.1 双进程架构红线

V2.2.0 起，系统分为两个完全独立的进程：

| 进程 | 文件 | 端口 | 许可 |
|:---|:---|:---|:---|
| BKT 推理内核 | `bkt_core_server.py` | 5001（仅 127.0.0.1） | PBP 私有闭源 |
| PBP 主客户端 | `app.py` | 5000（仅 127.0.0.1） | PBP 私有许可（闭源） |

**硬性红线**：
1. 客户端**禁止** `import bkt_core`、禁止拷贝内核代码、禁止同进程运行、禁止共享内存
2. 客户端与内核**仅**通过 HTTP API（JSON）通信
3. 内核服务**仅**监听 `127.0.0.1`，禁止对外暴露
4. 新增计算功能**必须**走内核服务 API，禁止在客户端重写算法
5. 前端 `static/kt/` JS 引擎**仅作参考与 fallback**，实际计算路径走 Python 内核服务

### 2.2 发布包规范

V2.2.0 起官方发布包（zip）默认包含：

```
bkt_app_v220/
│   ├── PolarBluePanther_BKT.exe  # 启动器 exe（bkt_app 目录下，双击运行）
├── bkt_app/                       # 主程序源码
│   ├── app.py                     # 主客户端 Flask 服务（端口 5000）
│   ├── bkt_core_server.py         # BKT 推理内核 Flask 服务（端口 5001）
│   ├── start_all.py               # 双进程启动脚本
│   ├── static/                    # H5 前端
│   ├── EULA.md                    # 最终用户使用协议
│   ├── LICENSE-CORE.md            # 内核许可（PBP 私有闭源）
│   ├── LICENSE-CLIENT.md          # 客户端许可（PBP 私有）
│   ├── LICENSE-MODULE.md          # 模组许可（MIT）
│   ├── LICENSE-ASSET.md           # 素材许可（CC-BY-NC-SA 4.0）
│   ├── ARCHITECTURE_COMPLIANCE_REPORT.md  # 架构隔离合规性确认报告
│   └── ...
└── PBP_Python_module_addon_v0.0.2/  # 官方外挂模组（与 bkt_app 同级）
    ├── python-3.12.0-embed-amd64/    # 便携 Python 3.12
    ├── offline_pkgs/                  # 预编译 wheel 依赖
    └── manifest.json
```

**打包流程**：
1. 源码修改完成后，运行 `bkt_app\build.bat` 生成 exe（PyInstaller 打包 launcher.pyw）
2. 将 `dist\PolarBluePanther_BKT.exe` 移动到 `bkt_app_v220\bkt_app\` 目录下
3. 清理 `build/`、`dist/`、`.spec` 临时文件
4. 确认 `PBP_Python_module_addon_v0.0.2\` 在根目录（与 `bkt_app\` 同级）
5. 整个 `bkt_app_v220\` 目录打包为 zip 发布

### 2.3 内核 API 契约

内核服务开放以下标准化 HTTP API（全部监听 127.0.0.1:5001）：

| API | 方法 | 功能 |
|:---|:---|:---|
| `/api/health` | GET | 健康检查 |
| `/api/version` | GET | 内核版本信息 |
| `/api/gen` | POST | 生成默认学生序列 |
| `/api/run` | POST | 执行 BKT 完整计算 |
| `/api/stats` | POST | 计算统计指标 |
| `/api/warn` | POST | 计算预警等级 |
| `/api/fit` | POST | EM 拟合参数 |
| `/api/predict` | POST | 预测掌握概率 |
| `/api/grade` | POST | 等级转换 |

**新增内核 API 时**：必须同步更新 `bkt_core_server.py`、客户端 `app.py` 的 `core_call()` 代理、selftest 检查清单、README API 文档。

### 2.4 启动片头 Splash 规范（v2.4.1 新增）

桌面启动片头是**纯展示层**，位于 `splash/`，先于 Pre-test 浏览器窗口播放。维护时遵守：

| 规则 | 说明 |
|:---|:---|
| **零第三方 GUI 依赖** | 只允许 Windows 标准库 `tkinter` + `winsound` + `ctypes`（winmm 播片 / gdi32·user32 黑屏检测）+ `time`。**禁止引入 PIL/Pillow/OpenCV/PyQt**。v2.4.2 起黑屏检测改用纯 GDI 采样（旧版 PIL.ImageGrab 在便携 Python 与冻结 exe 里都 import 不到，会导致 4 代 i3 / 老核显上 MCI 黑框永不回退）。 |
| **失败必须静默** | 缺帧 / 缺 wav / 无显示 / Tk 初始化失败 → 立即 return，绝不能弹窗、绝不能阻断启动（验收 S7）。播放器所有异常都在 `play_splash()` 内吞掉。 |
| **不碰业务** | `splash_player.py` 只读自己的素材，不 import 任何 app/bkt_core/registry/插件，不写状态、不联网。 |
| **素材规格** | `splash/frames/frame_001..frame_098.png`（15fps、1280×720、PNG），`splash/Activate_Animation.wav`（44.1kHz 立体声）；约 6.5 秒播完自动关闭；ESC / 点击立即跳过；12 秒硬看门狗兜底。 |
| **三个入口统一播放** | exe 由 `launcher.pyw` 在单实例检测之后、端口检查之前播放；`run.bat` 由 `pretest.py` 开头播放；`start_all.py` 在内核 Popen 之后、`wait_for_port` 之前播放（与内核初始化并行）。 |
| **一次启动只播一次** | 启动器播放后设置环境变量 `PBP_SPLASH_SHOWN=1`，随后的 pretest 子进程继承该变量并直接跳过；改入口时务必保留这个去重逻辑。 |
| **白名单** | `splash/` 已加入 `plugin_scanner.py` 的 `APP_CORE_DIRS`，Pre-test 不会把 98 帧当未知文件；新增素材目录时同步维护此白名单。 |

**打包（PyInstaller）要点**：
- `build.bat` 已含 `--hidden-import winsound --add-data splash;splash`；改帧/换音后重新 `build.bat` 即可内嵌。
- 关键坑：`splash_player.py` 是以 `--add-data` 打包的**数据文件**，在冻结 exe 里由 `importlib` 动态加载，**PyInstaller 静态分析扫不到它内部 `import` 的模块**。因此播放器**只允许依赖 `os/sys/time/tkinter/winsound/ctypes`**（均为 Windows 标准库，PyInstaller/Nuitka 内置，无需额外 hidden-import；`ctypes` 用于 winmm 播片与 gdi32/user32 黑屏检测）。曾因 `import glob` 在冻结环境报 `ModuleNotFoundError: No module named 'glob'`，已改用 `os.listdir` 枚举帧；曾用 `from PIL import ImageGrab` 做黑屏检测，在便携 Python 与冻结 exe 里都 import 不到（老机器 MCI 黑框永不回退，v2.4.2 已改纯 GDI 采样 + 两次复核）。新增任何非上述**标准库**的 import 都必须同时在 `build.bat` 加 `--hidden-import`，否则会在 exe 里静默失败。
- 素材解析顺序：磁盘 `<app>/splash/` 优先，其次 `sys._MEIPASS/splash/`（内嵌兜底）。
- 冻结 exe 的片头时序：`launcher.pyw` 先播片头（此时内核/客户端可能尚未起，故不依赖 5000 端口），再进入 Pre-test 与服务拉起；不要把片头移到端口检查之后，否则"连接到已运行服务"路径会跳过片头。

---

## 四、算法引擎规范（V2.0.0 起，V2.2.0 同步；Algorithm engine）

### 2.1 新增算法（如 DKT）

```text
1. 在 static/kt/ 新建纯函数文件 dkt-core.js（不碰 DOM、无模块级可变全局，参照 bkt-core.js）
2. 在 kt-algorithms.js 注册元数据：{ id, version, name, engine:"js", inputs, outputs, desc, fn }
3. index.html 脚本区按顺序加入新文件；selftest STATIC_FILES 同步
4. 如 Python 侧有对应实现：复用注册表统一出入参契约，新增双引擎一致性测试（参照 19 号）
5. 回归工具包新增用例后全量跑通
```

### 2.2 修改算法逻辑

只改 `static/kt/`（前端）或 module-addons 侧（Python 基准）；**主应用（index.html / app.js / app.py）零变更**。

### 2.3 沙箱纪律

- Worker 沙箱只计算、校验、状态迭代；不操作 DOM、不读写文件。
- 主线程 ↔ 沙箱只传标准化纯净 JSON（禁止函数 / DOM / 循环引用）。
- 沙箱异常必须可降级（超时 → 主线程），绝不炸主应用。

### 2.4 module-addons 纪律

- 便携 Python 仅用于**基准回归 / 结果比对**；业务推理在前端沙箱，职责隔离。
- 每次更新模组必须升级 `manifest.json` 的 `module_version`（主应用严格校验）。
- 便携 Python 进程级临时环境：不改 PATH、不写注册表、用完无残留。
- 依赖必须全部用 **win_amd64 预编译 wheel**（禁源码编译，防 ABI 差异导致结果不一致）。

---

### 2.5 内核缺陷修复标注（v2.4.1）：BKT 全对/全错退化（参数不可辨识）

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

## 一、Top-level Rules (English)

1. **Frozen algorithms**: `bkt_core.py` and `bkt-core.js` are frozen. Any change must touch BOTH sides, re-run the dual-engine consistency test (19, diff=0) and the full regression.
2. **Register before dispatch**: frontend algorithm calls go ONLY through `KTS.dispatch("id", ...)`; the id must be registered in KTR (`kt-algorithms.js`). Never call bkt-core.js internals from UI/business code.
3. **Peripheral first**: new features (export, UI, cache, monitoring, config) belong to their peripheral module; the algorithm layer stays pure computation.
4. **Self-check in sync**: any added/removed/renamed file or frontend function must update `selftest.py` (`PY_CORE`/`STATIC_FILES`/`FRONTEND_MARKERS`/`REQUIRED_INTERFACES`); selftest must PASS.
5. **Tests first**: every feature needs regression tests (`tests/py/` or `tests/js/`); the full suite (630+) must be 0-failure.
6. **Environment baseline**: Python subprocess/environment features must use the `envprobe.py` 3-tier probe (system 3.12 baseline → module-addons → guided install). Never bypass or relax the baseline.
7. **Docs in sync**: every release updates README + project_arch + checklist + both manuals (bilingual), kept in the version directory; version-number discipline (see project_arch 12.5).

## 二、Algorithm Engine Rules (English)

- **New algorithm (e.g. DKT)**: create a pure-function file in `static/kt/` (no DOM, no module-level mutable globals, mirror bkt-core.js); register metadata in `kt-algorithms.js`; add the file to index.html and selftest `STATIC_FILES`; add a dual-engine consistency test if a Python twin exists; run the full regression.
- **Algorithm change**: modify only `static/kt/` (frontend) or the module-addons side (Python baseline); the main app (index.html/app.js/app.py) stays untouched.
- **Sandbox discipline**: worker sandbox computes only; standardized pure JSON between threads (no functions/DOM/cyclic refs); sandbox failures must degrade (timeout → main thread), never crash the app.
- **module-addons discipline**: portable Python is for baseline regression only; bump `module_version` in manifest.json on every module update; portable Python never touches PATH/registry; use only prebuilt **win_amd64** wheels (no source builds).

---

## 八、V2.0.1 增补纪律（修订/修复约束）

1. **宽松自检只放宽"提示"，不放宽"计算"**：pretest 的 Python 版本检查可降为警告放行，但 `envprobe` 的**严格基线判定**（envprobe.py 的 BASELINE_PY/BASELINE_ARCH/BASELINE_DEPS）不得放宽——基准回归只认 3.12.x + amd64。
2. **占用检测双轨**：`pretest.py` 的 H5 占用检测（5000 端口）与 `launcher.pyw` 的 exe 占用检测（进程快照 API 排除自身与 onefile 父进程）各自独立；新增其他端口/进程时保持同样"检测 → 弹标准文案 → 结束进程/阻断启动"模式，文案中英双语。
3. **模组识别契约**：新增模组目录必须含 `manifest.json`；官方模组必须 `"official": true` 且 `module_version` 与 `envprobe.ADDONS_MODULE_VERSION` 一致，否则按非官方/失效处理。目录名扩展改 `envprobe.ADDONS_DIR_NAMES`（目前兼容 `PBP_Python_module_addon` 与 `module-addons`）。
   - **模组安装位置（两种都支持）**：① 放在 `bkt_app/` 目录内部；② 放在 `bkt_app/` 的同级目录（即总目录下与 bkt_app 平级）。`envprobe._find_addons_dirs` 会同时在 base_dir 内部和父目录下查找。
4. **安全模式只做"提示 + 确认"**：崩溃弹窗的安全模式信息（/api/env_probe 联动）不改变计算引擎选择；不要借安全模式引入新业务功能。
5. **前端 app.js 仍为高风险模块**：安全模式仅改动 `initCacheSystem` 崩溃分支与 i18n 键；大改动前先跑 22 号专项测试。
## 九、PBP 外挂模组标准（Addon/Assembly-Plugin，**schema 2.4.0**）

> **v2.4.0 架构破坏性重构**：废除 v2.x 所有向前兼容逻辑。旧版 `plugin_loader.py`（module-addon / plugin-library 双层体系）已废弃，由新 `addon_loader.py` 取代。旧版模组（schema_version != "2.4.0"、addon_type != "module_addon"）**直接拒绝加载、不弹窗、不静默兜底**。
>
> 两层体系：
> - **Addons（外挂模组）**：系统级能力提供者，扫描 `addons/` 目录，有独立注册表命名空间，可互相依赖、版本互锁
> - **Assembly-Plugins（模组插件）**：业务场景功能，放在宿主 Addon 的 `plugins/` 子目录下，必须依赖指定 Addon 才能生效

### 9.1 Addon 目录结构（标准）

```
addons/
├── pbp.python_runtime_v0.1.0/          # 官方底座 Addon
│   ├── manifest.json
│   └── ...
├── pbp.primary_school_bridge_v1.1.0/  # 官方桥接 Addon（五学科统一 UI：知识组块/五档分布/素养雷达/灰箱置信）
│   ├── manifest.json
│   ├── bridge_engine/
│   └── plugins/                        # 下属 Assembly-Plugins
│       ├── pbp.primary_school.chinese_v1.1.0/
│       │   ├── manifest.json
│       │   └── ...
│       └── pbp.primary_school.math_v1.1.0/
│           ├── manifest.json
│           └── ...
├── pbp.chart3d_v0.1.0/                 # 官方三维矢量图表 Addon
└── pbp.eternal_sofia_v0.1.0/           # 官方 AI Addon（v0.1.0 跨模组只读联动：灰箱/学科/2D/3D）
    ├── manifest.json
    └── ...
```

扫描位置：`bkt_app/addons/`、父目录 `addons/`、父目录直接放的模组文件夹（防呆兼容）。

### 9.2 Addon manifest.json 标准字段

| 字段 | 必需 | 说明 |
|---|---|---|
| `schema_version` | **是** | 必须等于 `"2.4.0"`，否则直接拒绝加载 |
| `addon_type` | **是** | 必须等于 `"module_addon"`，否则直接拒绝 |
| `addon_id` | 是 | 全局唯一 ID，`pbp.` 前缀命名空间 |
| `addon_name` | 是 | 显示名称 |
| `addon_version` | 是 | 语义化版本（如 `1.0.0`） |
| `compat_app` | 否 | 兼容主程序版本约束（如 `>=2.4.0,<2.5.0`） |
| `entry_point` | 否 | 模组入口，如 `"bridge_engine.runner:PrimarySchoolBridge"`（`模块:类名`） |
| `registry_namespace` | 否 | 独立注册表命名空间（如 `pbp.primary_school_bridge`） |
| `dependencies` | 否 | **硬依赖**列表 `[{"addon_id": "...", "version": ">=1.0.0"}]`；缺失或版本不满足，本 Addon 被禁用（传递失效） |
| `linkages` | 否 | **软联动（Addon↔Addon）**列表 `[{"addon_id": "...", "capability": "能力说明"}]`；**永不阻断加载**，伙伴缺失时优雅降级。详见 9.8 节 |
| `supported_plugins` | 否 | 支持的 Assembly-Plugin 版本范围，`{plugin_id: ">=1.0.0,<2.0.0"}` |
| `can_disable` | 否 | 是否允许用户禁用（底座设为 `false`） |
| `official` | 否 | 是否官方（布尔） |
| `signature` | 否 | 官方签名（与白名单匹配才算官方） |
| `publisher` | 否 | 发布者标识 |
| `ui` | 否 | UI 面板配置（见 9.5 节） |

### 9.3 Assembly-Plugin manifest.json 标准字段

| 字段 | 必需 | 说明 |
|---|---|---|
| `schema_version` | **是** | 必须等于 `"2.4.0"` |
| `plugin_type` | **是** | 必须等于 `"assembly_plugin"` |
| `plugin_id` | 是 | 全局唯一 ID |
| `plugin_name` | 是 | 显示名称 |
| `plugin_version` | 是 | 语义化版本 |
| `host_addon` | **是** | 宿主 Addon ID（必须存在且已加载） |
| `entry_point` | 否 | 插件入口（`模块:类名`），实例化时传入宿主 Addon 实例 |
| `registry_namespace` | 否 | 插件独立注册表命名空间 |
| `official` / `signature` / `publisher` | 否 | 同 Addon |
| `ui` | 否 | UI 面板配置（见 9.5 节） |

**Plugin 禁止字段**：`dependencies` / `compat_app` / `supported_plugins` 出现在 Plugin manifest 中直接拒绝加载。

### 9.4 版本校验与依赖闭包

1. **主程序兼容校验**：`VersionGuard.check_app_compat(app_version, compat_app)`，不满足直接拒绝
2. **依赖闭包校验**：迭代剔除依赖缺失 / 版本不满足的 Addon，直至集合稳定（传递失效：A 依赖 B，B 被剔除后 A 也剔除）
3. **拓扑排序**：对有效 Addon 做 DFS 拓扑排序，检测循环依赖（循环链上的节点禁用）
4. **Plugin 版本范围校验**：宿主 Addon 的 `supported_plugins` 限定插件版本，不满足直接忽略

### 9.5 UI 面板配置（v2.4.1 已支持）

Addon 和 Plugin 都可以在 manifest 里声明 `ui` 字段，主程序自动加载其 UI 面板：

```json
"ui": {
  "panel": "ui/panel.html",
  "scripts": ["ui/panel.js"],
  "kind": "panel",
  "name": "小学课标总览"
}
```

| 字段 | 说明 |
|---|---|
| `panel` | 面板 HTML 片段路径（相对于 Addon/Plugin 根目录） |
| `scripts` | 一并加载的 JS 文件列表 |
| `kind` | `"panel"`（默认，显示在 ModuleAddons 标签页内）或 `"skin"`（皮肤，例外） |
| `name` | 下拉菜单显示名（缺省用 addon_name/plugin_name） |

**资源服务**：`/addon_asset/<addon_id>/<path:filename>` 路由提供 UI 静态资源，带路径穿越防护（`resolve_asset()` / `resolve_plugin_asset()`）。

### 9.6 运行时调用 API

主程序对外提供四个 Addon/Plugin 桥接路由：

| 路由 | 方法 | 功能 |
|---|---|---|
| `/api/modules/list` | GET | 列出所有 Addon + Plugin（面板用） |
| `/api/modules/enable` | POST | 启用 Addon 或 Plugin |
| `/api/modules/disable` | POST | 禁用 Addon 或 Plugin |
| `/api/modules/refresh` | POST | 重新扫描加载 |
| `/api/addons/ui` | GET | 列出已启用且带 UI 的 Addon（含下属带 UI 的 Plugin） |
| `/addon_asset/<addon_id>/<path:filename>` | GET | 提供 UI 静态资源 |
| `/api/addon/invoke` | POST | 调用 Addon/Plugin 命名空间下的已注册方法 |
| `/api/addon/stream` | POST | 流式调用（SSE）目标方法必须是生成器函数 |

`/api/addon/invoke` 和 `/api/addon/stream` 请求体：
```json
{
  "addon_id": "pbp.primary_school_bridge",
  "plugin_id": "pbp.primary_school.math",
  "method": "evaluate",
  "args": [],
  "kwargs": {}
}
```
- `plugin_id` 非空时调用宿主 Addon 内插件的命名空间方法（`invoke_plugin`）
- `plugin_id` 为空时调用 Addon 自身的命名空间方法（`invoke`）
- 方法名只允许字母数字下划线（正则白名单），防止越权调用

### 9.7 状态持久化

| 文件 | 内容 |
|---|---|
| `addon_states.json` | Addon 启用/禁用状态（`{addon_id: bool}`） |
| `plugin_states.json` | Assembly-Plugin 启用/禁用状态（`{plugin_id: bool}`） |

底座 Addon（`can_disable=false`）的禁用状态被忽略，始终强制启用。

### 9.8 三级沟通协议（v2.4.2 明确成文；Three communication protocols）

系统存在**三套互不重叠**的沟通协议。任何跨层 / 跨模组调用都必须对号入座，禁止混用。

| 协议 | 双方 | 通信载体 | 关系性质 | 缺失后果 |
|---|---|---|---|---|
| **P1 主程序 ↔ Addon** | 客户端 ↔ 外挂模组 | manifest + 注册表命名空间 + `/api/addon/*` 路由；计算类一律经内核 HTTP | Addon 可插拔；`dependencies` 为**硬依赖** | 硬依赖缺失 → Addon 被禁用（传递失效）；Addon 自身缺失 → 主程序裸核照常运行 |
| **P2 Addon ↔ Plugin** | 宿主 Addon ↔ 它的 Assembly-Plugin | 宿主 `plugins/` 槽 + 各自独立命名空间 + 实例化参数 `(registry_bridge, host_instance)` | **Plugin 可拔，宿主不得依赖任一 Plugin 存活** | 单个 Plugin 缺失/初始化失败 → 只标记该 Plugin，**宿主照常 enabled** |
| **P3 Addon ↔ Addon** | 两个平级 Addon | 注册表命名空间 + `linkages` 软联动 + 桥接三方法 `link_has/link_call/link_get` | **软联动（linkage），恒可选、可切断** | 联动伙伴缺失 → 探测返回 `False` / `default`，调用方走降级分支，**绝不抛错、不影响加载** |

**P2 关键规则（宿主必须能在拔掉任意 Plugin 后存活）**
1. 宿主 Addon 的 `on_load()` 与自身注册方法**禁止 import 任何 `plugins/` 下的子插件**；宿主只能在运行时用 `registry.has("<plugin_ns>.method")` 探测插件是否在场。
2. 插件发现必须是“**存在才出现**”：如学科桥接只对真实注册了 `get_knowledge_blocks` 的学科插件出卡片（`_is_installed()`），不允许靠关键词猜测、不允许内置一份插件逻辑兜底。
3. 加载器对每个 Plugin 用**独立 try/except** 实例化（`_instantiate_plugin`），一个插件初始化失败只写 `entry_error`，不拖累宿主与其它插件。
4. 反向：Plugin 是宿主的业务插件，宿主未加载时插件不加载（`enabled = plugin_enabled and host_enabled`）。
5. **无插件槽的 Addon（只有联动管线）属例外**：如 `grey_box`、`python_runtime` 没有 `plugins/` 目录，不要求“拔插件”，但它们若调用别的 Addon，仍须走 P3 软联动。

**P3 关键规则（联动 ≠ 依赖，必须可切断）**
1. **硬依赖**写 `manifest.dependencies`，缺了本 Addon 被禁用；**软联动**写 `manifest.linkages`，**永远不阻断加载**（解析时强制 `optional=True`）。两者语义不可混用。
2. 联动调用一律走桥接三方法，且都保证**永不抛异常**：
   - `link_has("namespace.method") -> bool`：探测伙伴接口是否存在；
   - `link_call("namespace.method", *args) -> (ok, result)`：`ok=False` 表示伙伴缺失/未启用/调用异常；
   - `link_get("namespace.method", default=...) -> result|default`：缺伙伴直接返回默认值。
3. Addon 也可自带等价的只读 `_has()/_call()`（如 `integration_context.py`），但内部必须 `try/except` 静默降级，不得让联动伙伴缺失演变成加载失败。
4. 判定标准：**A 有 B 没 B，A 都要能正常使用**（A 调用 B 的功能只是少了联动增强）；若 A 因 B 缺失而 `entry_error` 或核心功能不可用，这是不合格实现，应把该关系改回硬依赖 `dependencies`（前提是确实必需），否则按软联动修。

**已通过的非破坏性实测（v2.4.2，`test_protocol_audit.py`，23 项全过）**
- 拔掉 `panther_paw` / `eternal_sofia` / `primary_school_bridge` 的**全部** Plugin：宿主仍 `enabled`、`entry_error` 为空、宿主自身方法可正常调用；学科桥接在无插件时所有学科 `installed=false`、提示词画像 `active=false`。
- 同时拔掉 Sofia 的三个软联动伙伴（灰箱 / 学科桥接 / 三维图）：Sofia 仍 `enabled`、`entry_error` 为空，`integration_context.gather()` 安全返回降级上下文、`get_status()` 正常。

---

## 九·补、Addon/Plugin 字段速查表（v2.4.0）

### Addon 必填字段
- `schema_version = "2.4.0"`
- `addon_type = "module_addon"`
- `addon_id`（`pbp.` 前缀全局唯一）
- `addon_name`
- `addon_version`

### Addon 推荐字段
- `compat_app`
- `entry_point`（`模块:类名`）
- `registry_namespace`（`pbp.xxx` 全局唯一）
- `dependencies`
- `supported_plugins`
- `can_disable`
- `ui`（如提供面板）

### Assembly-Plugin 必填字段
- `schema_version = "2.4.0"`
- `plugin_type = "assembly_plugin"`
- `plugin_id`
- `plugin_name`
- `plugin_version`
- `host_addon`

### Assembly-Plugin 推荐字段
- `entry_point`
- `registry_namespace`
- `ui`（如提供面板）

### Assembly-Plugin 禁止字段
- `dependencies`
- `compat_app`
- `supported_plugins`

---

## 十、Addon/Assembly-Plugin 开发规范（v2.4.0 架构重构）

> 目标：新增 Addon / Assembly-Plugin 时不违反算法冻结红线、能被 `addon_loader.py` 正确分类与加载。

### 10.1 Addon 开发指南

1. **先定角色**：
   - 提供"系统运行所依赖的基础运算环境"（如便携 Python）→ `can_disable=false`（底座，启动时强制加载）
   - 提供"用户可开关的额外功能"→ `can_disable=true`（扩展，运行时可启停）
2. **manifest 必备字段**：`schema_version="2.4.0"`、`addon_type="module_addon"`、`addon_id`（`pbp.` 前缀全局唯一）、`addon_name`、`addon_version`
3. **注册表隔离**：所有对外接口只注册进自己的 `registry_namespace`（如 `pbp.primary_school_bridge.evaluate`），不要往主程序核心注册表 `bkt.*`/`state.*` 里塞；跨模组调用必须显式引用对方命名空间
4. **依赖声明**：`dependencies` 里写 `{"addon_id": "...", "version": ">=1.0.0"}`，加载器自动做依赖闭包校验和拓扑排序
5. **不要 import 内核**：Addon 只能经主客户端 HTTP API 间接用计算能力，**禁止 import / 拷贝 `bkt_core` 内核代码**（守住双进程隔离红线）
6. **UI 面板**：如需自定义面板，在 manifest 里加 `ui` 字段（见 9.5 节）
7. **跨模组只走软联动**：要用另一个平级 Addon 的能力时，声明 `linkages` 并用 `link_has/link_call/link_get`（见 9.8 P3）；伙伴缺失必须降级、不影响本 Addon。只有“没它就跑不起来”才写 `dependencies`。
8. **带插件槽的宿主**：宿主 `on_load()` 与自身方法禁止 import 自己的 `plugins/`，只允许 `registry.has()` 探测；拔掉任一插件宿主必须照常运行（见 9.8 P2）。

### 10.2 Assembly-Plugin 开发指南

1. **定位**：业务场景级功能，放在宿主 Addon 的 `plugins/` 子目录下
2. **manifest 必备字段**：`schema_version="2.4.0"`、`plugin_type="assembly_plugin"`、`plugin_id`、`plugin_name`、`plugin_version`、`host_addon`
3. **禁止字段**：不能有 `dependencies` / `compat_app` / `supported_plugins`（出现即拒绝加载）
4. **宿主关系**：必须声明 `host_addon`，宿主 Addon 未加载时插件也不加载
5. **UI 面板**：如需自定义面板，在 manifest 里加 `ui` 字段，面板渲染在宿主 Addon 的统一面板内
6. **实例化约定**：`entry_point` 为 `模块:类名`，实例化时传入两个参数：`(registry_bridge, host_addon_instance)`，可访问宿主 Addon 的实例
7. **可拔（P2 协议）**：单个 Plugin 缺失/被移除/初始化失败，**只影响该 Plugin**，宿主 Addon 与其它 Plugin 必须照常加载运行。因此 Plugin 不得在宿主 `on_load()` 里被硬 import；宿主只能运行时探测。Plugin 自身要在 `on_load()` 里自注册、在 `on_unload()` 里注销自己的命名空间。

### 10.3 热插拔约束

- **底座 Addon**（`can_disable=false`）：启动时强制加载，运行期间不可禁用 / 替换 / 卸载
- **扩展 Addon**（`can_disable=true`）：运行时可干净启停——启用时实例化 + 注册命名空间 + 调 `on_load()`；禁用时先确认无其他 Addon 依赖它，再注销命名空间 + 调 `on_unload()`
- **Assembly-Plugin**：跟随宿主 Addon 启停；宿主禁用时插件自动禁用；宿主启用时按 `plugin_states.json` 决定是否启用插件

### 10.4 外挂本地服务生命周期与心跳看门狗（v2.4.1 修复）

> 适用于会在本机拉起**子进程服务**（如 Eternal-Sofia 的 `127.0.0.1:5010` 推理服务）的 Addon。目的是根治"关闭页面/强杀后子进程残留占用端口、下次启动不识别"的孤儿进程问题。

**加载策略（懒加载，强制）**
- 模型/重服务**禁止**在 Addon 面板加载时自动启动；只有用户点击"加载/切换模型（load model）"等显式按钮才允许 `start_server`。
- 提供独立"停止/卸载（stop/unload）"按钮；切换模型前先终止旧子进程并确认端口释放。

**三重卸载保障（宿主侧实现，Addon 无需自己写）**
1. 前端 `index.html` 生命周期脚本在 `pagehide` / `beforeunload` 用 `navigator.sendBeacon` 发 `POST /api/addon/page_close`，宿主遍历 Addon 调其 `stop_server`（reload 场景可靠）。
2. **UI 存活心跳**：页面打开期间每 10s 发一次 `POST /api/addon/heartbeat`（`sendBeacon`，`pageshow` 立即补发）。
3. **后端看门狗**（`app.py` 中 `PBP_UI_WATCHDOG` 块）：守护线程每 5s 扫描；若某 Addon 的 `get_status()` 显示其本地服务仍在运行（`running/process_alive/server_running/port_in_use` 为真）、而心跳已连续 **40s** 缺失（约 3 次），判定页面已真正关闭，自动 `stop_server` 回收子进程，并打印 `[watchdog] 控制台页面已离开…自动卸载外挂服务`。

**为什么需要心跳兜底**：受控测试证明，整页 reload 时 `sendBeacon` 可靠，但浏览器**真正关闭标签页时会丢弃卸载信标**，导致孤儿进程。心跳看门狗与 `sendBeacon` 互补：页面开着、即使切到后台 SPA 内标签（FakeShell/VectorGraphics/ModuleAddons）也不触发（页面未隐藏、心跳不中断）；只有离开/关闭控制台页面才回收。

**端口占用判定（唯一权威）**：判断端口是否被占用只能用 `netstat` 的 `LISTENING` 行；旧的非阻塞 socket `connect_ex` 对空闲端口会返回 `WSAEWOULDBLOCK(10035)`，绝不能据此判为"占用"。`server_launcher.py` 的 `is_port_in_use()` 已据此修正，`cleanup_orphan()` 在 `on_load()` 时回收上次残留的同口子进程。

**Addon 接入契约**：需要被宿主自动卸载/看门狗托管的 Addon，须在宿主实例上提供 `start_server` / `stop_server` / `get_status`（返回 `server` 字典，含 `running/process_alive/server_running/port_in_use` 等键）；宿主仅通过 `invoke` 白名单方法名调用，不直接 import Addon 内部。

---

## 十一、模组管理面板前端开发规范（v2.4.1 同步）

> 控制台"模组管理"面板列出所有 Addon 和 Assembly-Plugin。面板只显示 Addon 和 Assembly-Plugin 的启停状态，**UI 面板内容由 Addon/Plugin 自己提供**（通过 `ui.panel` 字段）。

### 11.1 勾选框状态规范

| 角色 | 勾选框表现 | 交互 |
|---|---|---|
| 🟩 底座 Addon（`can_disable=false`） | **锁灰色勾选态**（恒勾选、置灰不可点） | 旁注"系统基础运算底座，不可禁用" |
| 🟢 扩展 Addon（`can_disable=true`） | 可勾选 / 可取消（跟随 `addon_states.json` 当前态） | 点击即触发启用/禁用流程 |
| Assembly-Plugin | 可勾选 / 可取消（跟随 `plugin_states.json` 当前态） | 宿主 Addon 禁用时自动置灰 |

### 11.2 依赖拦截弹窗规范

用户尝试禁用一个正被其他已启用 Addon 依赖的扩展模组时：
1. 加载器**拦截禁用操作**（状态不变、不卸载）
2. 弹标准化提示框：**"模组【XXX】正在被【YY扩展模组】依赖，无法禁用，请先关闭依赖它的插件"**（中英双语）
3. 列出"依赖它的模组"清单，引导用户先关闭依赖它的模组

启用 Addon 时若依赖不满足（宿主未加载、版本不匹配）→ 同样拒绝启用并在面板显式说明原因。

### 11.3 状态持久化

1. 用户在面板启停成功后，状态立即写入 `addon_states.json` / `plugin_states.json`
2. 面板初始渲染前先读取这两个文件，据此还原各 Addon/Plugin 勾选态
3. 底座 Addon 忽略持久化中的禁用标记，始终强制启用
4. 状态文件损坏时回退默认（所有扩展启用），不白屏不报错

### 11.4 UI 面板加载机制

1. 主程序通过 `/api/addons/ui` 获取已启用且带 UI 的 Addon 列表（含下属带 UI 的 Plugin）
2. 用户在"ModuleAddons 标签页"下拉菜单选择某个 Addon → 加载其 `ui.panel` HTML 片段到面板区域
3. Addon 的 UI 面板可以进一步展示下属 Plugin 的入口（如桥接 Addon 的总览面板有"选择学科"卡片）
4. Plugin 的 UI 面板通过 `/addon_asset/<addon_id>/<path:filename>` 加载静态资源
5. 前端通过 `/api/addon/invoke` 和 `/api/addon/stream` 与后端交互

---

## 十二、Addon/Assembly-Plugin 开发规范（English, v2.4.0）

- **Addon** = a system-level extension provider. Declare `schema_version="2.4.0"`, `addon_type="module_addon"`, `addon_id` (globally unique, `pbp.` prefix), `addon_name`, `addon_version`. Register interfaces only inside your own `registry_namespace`; declare deps via `dependencies`; never import the BKT kernel (talk via the client HTTP API only).
- **Assembly-Plugin** = a business-scoped feature that lives inside a host Addon's `plugins/` subdirectory. Declare `schema_version="2.4.0"`, `plugin_type="assembly_plugin"`, `plugin_id`, `plugin_name`, `plugin_version`, `host_addon`. **Never** declare `dependencies` / `compat_app` / `supported_plugins`. Its `entry_point` class receives `(registry_bridge, host_addon_instance)` at instantiation.
- **Hot-swap**: foundation Addons (`can_disable=false`) load once at startup, are always force-enabled, and ignore persisted states. Extension Addons are hot-swappable: disabling is blocked when another enabled Addon depends on it. Assembly-Plugins follow their host Addon's lifecycle.
- **Three protocols (§9.8)**: P1 host↔Addon via manifest + registry namespaces + `/api/addon/*` (hard `dependencies` disable the Addon when missing); P2 Addon↔Plugin via the host `plugins/` slot — a host Addon MUST stay enabled and functional when any/all of its plugins are removed or fail, and must never import its plugins at load time (probe with `registry.has`); P3 Addon↔Addon optional linkage via `linkages` and the never-throwing bridge methods `link_has / link_call / link_get` — a missing partner degrades gracefully (returns False / default) and must never break loading. Linkage (optional) is not dependency (required): with or without partner B, Addon A must still work.
- **Panel UI**: the module-management panel lists all Addons and Assembly-Plugins. Addons/Plugins with a `ui` field provide their own panel HTML/JS, loaded dynamically via `/addon_asset/<addon_id>/<path:filename>`. Frontend talks to the backend via `/api/addon/invoke` and `/api/addon/stream` (SSE).

---

## 十三、插件 UI 动态注入（v2.4.1 已支持）

> **v2.4.1 已实现插件 UI 动态注入。** Addon 和 Assembly-Plugin 均可在 manifest 中声明 `ui` 字段，主程序自动加载其自定义面板。

### 当前能力

- ✅ 模组管理面板：显示 Addon + Assembly-Plugin 启停状态、依赖拦截、状态持久化
- ✅ Addon UI 面板：带 `ui` 字段的 Addon，其 `panel.html` + `panel.js` 被加载到 ModuleAddons 标签页
- ✅ Assembly-Plugin UI 面板：带 `ui` 字段的 Plugin，其面板渲染在宿主 Addon 的统一面板内
- ✅ UI 静态资源服务：`/addon_asset/<addon_id>/<path:filename>` 带路径穿越防护
- ✅ 后端方法调用：`/api/addon/invoke` 同步调用 + `/api/addon/stream` 流式调用（SSE）
- ✅ 沙箱隔离：插件面板渲染在宿主 Addon 的面板区域，不污染主程序样式

### 开发方式

1. 在 Addon/Plugin 根目录下建 `ui/` 子目录，放 `panel.html` + `panel.js`
2. 在 manifest 里加 `ui` 字段（见 9.5 节）
3. 面板 JS 通过 `fetch('/api/addon/invoke', {method:'POST', body: JSON.stringify({...})})` 与后端通信
4. 流式生成（如 LLM 报告生成）用 `/api/addon/stream`，目标方法必须是 Python 生成器函数

### 设计约束

- 面板 HTML 是**片段**（不是完整页面），主程序会把它嵌入到现有 DOM 结构里
- 面板 JS 不要直接操作主程序 DOM，只操作自己面板内的元素
- 所有后端调用必须走 `/api/addon/invoke` 或 `/api/addon/stream`，不要直接调其他 API
- 面板样式尽量自包含，避免污染主程序全局样式


---

## 十四、v2.4.2 增补：内核独立化与容量/学号规则（Kernel independence & limits）

> 本节为 v2.4.2 新增开发纪律；与前文冲突时以本节为准。

### 14.1 内核是独立程序，不是主程序模块（架构红线）

- BKT 推理内核位于 **`panther-bkt-core/`**（`bkt_core.py` / `bkt_core_server.py` / `core_cli.py` / `registry.py` / `manifest.json`），与主程序 exe 同级、独立进程，**只监听 127.0.0.1:5001 提供 HTTP API**。
- 主程序（`app.py` 及前端）**只允许用 HTTP（fetch / urllib）调用内核**。严禁：`import bkt_core`、拷贝内核文件、同进程运行、共享内存、把内核打进主程序逻辑。
- `app.py` 顶部仅在需要时把 `panther-bkt-core/` 加入 `sys.path` 以解析注册表元数据；真正的计算请求一律走 5001。
- 启动时 `ensure_core_server()` 只从 `panther-bkt-core/` 拉起内核；该目录缺失时 Pre-test 已先以「⛔ 未加载任何内核」致命拦截，**不再保留根目录同进程回退**（旧回退为死代码，已删）。
- 内核 `manifest.json`：`kind=pbp.kernel_core`、`core_version` 必须与主程序 `APP_VERSION` 一致（`selftest._check_v242` 会断言）。
- 内核 CLI（`core_cli.py`）：`--version` / `info` / `run --input X.json [--output Y.json]`（支持 `mini-io-schema-v1` 与原生 `{modules}` 两种输入，读取用 `utf-8-sig` 兼容 BOM）/ `serve`。
- 授权边界：内核自 v2.4.3 起为 PBP 私有闭源许可；客户端与内核为独立进程、纯网络 API 调用，各自独立授权、互不传染。

### 14.2 学号规则（W3，可编辑学号）

- 前端 `state.stuIds` 与行下标解耦；后端 `config_io.py` 正则 `_SID_RE = ^[A-Za-z]*[0-9]+$`（前端同形 `/^[A-Za-z]*[0-9]+$/`）。
- 允许：纯数字（`502`、`001`）、字母前缀+数字（`A01`、`S27`）；禁止：纯字母、含连字符、数字在字母前、空串；长度 ≤16；末位必须是数字。
- 必须去重；非法/重复时输入框**回退原号**（`onStuIdChange(idx,newVal,el)` 用触发元素回退，不依赖焦点）。
- 导出/快照 payload 必须带 `studentIds`；CSV 写 `STUDENT,i,号` 名册段、JSON 写 `student_ids`；导入按名册映射 DATA/MEMBER，无名册才回退默认 S##。
- 新增学生用 `nextStuId()` 顺延，禁止重排已有学号。

### 14.3 容量与卡顿闸门（W4/W5）

- 硬上限常量（前端 `static/app.js`，后端 `config_io.py` 必须一致）：**学生 1024**；**组块 / 每项数 / 编组 2048**。
- 大网格窗口化：`GRID_PAGE_ROWS=200 × GRID_PAGE_COLS=60`，分页状态 `state.gridPage[m.id]={row,col}` **按模块 id 独立**，切模块不沿用页码。
- 确定性种子（扩容不回归，禁止改动）：`rowSeed=100000+mi*10000+si`；`cellSeed`：`ii<1000 → 200000+mi*100000+si*1000+ii`，`ii>=1000 → 900000000+((mi*1024+si)*2048+ii)`。
- 卡顿闸门：`LAG_WARN_DELTA=200`，单次学生/项/组块变更或手动导入 `Δ>200` 弹二次确认；**崩溃恢复路径不拦**（恢复必须畅通）。

### 14.4 自检（selftest.py）

- 新增 `_check_v242(base)`：静态断言上下限常量、闸门、种子公式、前后端学号正则、内核 manifest 存在且 `core_version==APP_VERSION`。任何一处被改都会在 Pre-test 报「v2.4.2 一致性错误」。
- 新增/修改主程序能力时，同步更新 `selftest.py` 与 `project_arch_校验清单.md`；源码文件必须为 **UTF-8 无 BOM**（Pre-test 用 `ast.parse` 读 utf-8，BOM 会报 U+FEFF 致命）。

### 14.5 官方 Addon 适配槽

- Addon 可装、也可不装，但主程序必须保留其适配位（ModuleAddons 标签页 + `/api/addons/ui`、`/api/addon/invoke`、`/api/addon/stream`）。
- 官方 Addon（Sofia v0.2.0、Panther-Paw v0.1.0、python_runtime v0.1.0、grey_box、chart3d、primary_school_bridge）在官方白名单内；新增官方 Addon 必须同步更新 `plugin_scanner.py` 白名单与签名，否则会被标为 🌐社区。
