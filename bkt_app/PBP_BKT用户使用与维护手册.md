# PolarBluePanther_BKT User Manual

> **Bilingual edition / 双语版本**：本文件英文译文在前、中文原文在后；译文为机器辅助参考译文，若与中文原文有歧义，以中文原文为准。
> The English translation appears first, followed by the original Chinese text. The translation is machine-assisted for reference; the Chinese original prevails.


> **Applicable version**: v2.4.3 (`bkt_app_v243\bkt_app\`, undo/redo + Office shortcut keys + Excel-style grid editing + Pre-test/base recognition fix)
> **Reader target**: Project maintainers/operation and maintenance personnel (some knowledge of Python, zero basic knowledge of JS/H5)
> **Document Location**: Maintenance and Structure Manual. Covers user license agreement, dependent libraries, BKT algorithm principles, structural responsibilities of each module, data flow, deployment startup, **module management (new in v2.3.0)**, fault location, regression verification and expansion red lines.
> **v2.4.3 additions**: ① **Undo/Redo** (Ctrl+Z / Ctrl+Y, pure memory dual-stack multiplexing snapshot, no kernel touch, no new IO); ② **Office shortcut keys + Excel-style grid editing** (Ctrl+S brings up the configuration table download window, active grid/selection/internal clipboard, coordinates (x, y), keyboard and mouse cycle coexist); ③ **ModuleAddons timing repair** (the click is no longer blank immediately after startup, and the panel is automatically reloaded after the module scan is ready); ④ **Pre-test/base recognition repair** (envprobe adapts the base directory with version suffix `PBP_Python_module_addon_v0.1.0` and the new manifest field `addon_version`/`python.embed_dir`, version contract 0.0.3→0.1.0; pretest plug-in check app_version Dynamic reading; comes with kernel version number synchronization 2.4.3, eliminating selftest red line). See Chapter 5·Supplement D for the above operations.
> **v2.4.2 Supplement**: Kernel independence is `panther-bkt-core/` (independent process, port 5001, CLI callable); **Chapter 7·Supplement C gives the "how to use/how to arrange" manual for each official module** (Addon/Plugin double layer).
> **Evidence Principle**: All descriptions are based on v2.3.0 source code, top-level architecture documents (project_arch.md), independent verification checklists, version evolution analysis reports, architecture isolation compliance confirmation reports and regression toolkit actual measurements; unverified areas are marked [to be verified].
> **v2.3.0 Important changes**: Establish a **dual-layer plug-in system (module-addon vs plug-in) + module dual-role classification (🟩Basic base / 🟢Optional extension)**, add `plugin_loader.py`, `plugin-libraries/`, `module_states.json`; the original "Algorithm Engine" area of the console is upgraded to **Module Management Panel** (see Chapter 7·Supplement for details).
> **Supporting Document**: "PBP_BKT Teacher User Manual" (Getting Started Guide for Teachers).

---

## v2.2.0 Important Change Description

Since v2.2.0, the PBP official release package includes the following components by default (no additional downloads required):

| Component | Location | Description |
|:---|:---|:---|
| `PolarBluePanther_BKT.exe` | bkt_app directory | Launcher exe, double-click to run (pretest self-test + dual-process startup) |
| `bkt_app\` | Root directory | Main program source code (Python backend + H5 frontend) |
| `PBP_Python_module_addon_v0.0.2\` | Root directory (same level as `bkt_app\`) | Official plug-in module: Portable Python 3.12 + precompiled wheel dependency, **No deployment required for blank machines** |

**Architecture changes**: Starting from v2.2.0, the BKT inference kernel serves Flask independently (`bkt_core_server.py`, port 5001, local isolation sandbox), and the main client (port 5000) only calls the kernel through the HTTP API. The client and the kernel are two completely independent programs; the kernel has been privately licensed by the author PBP since v2.4.3, and the client and the kernel are independently licensed. For details, see the "Architectural Isolation Compliance Confirmation Report" (`ARCHITECTURE_COMPLIANCE_REPORT.md`).

**Authorization system**: Four layers of hierarchical authorization are adopted starting from v2.2.0 - ① Kernel PBP private closed source license (from v2.4.3; previously AGPLv3+Commercial dual license) ② Client PBP custom private license (closed source) ③ Module MIT ④ Material CC-BY-NC-SA 4.0. See `EULA.md` and four copies `LICENSE-*.md` for details.

---

## Chapter 1 User License Agreement (v2.2.0 four-layer hierarchical authorization system)

When this system is started for the first time, the following agreement will be displayed in a pop-up window. You can only enter by checking "I have fully read and agree to all the above terms". **As of v1.2.5, the text of the agreement pop-up window is static bilingual display in Chinese and English on the same screen** (Chinese and English for each clause are displayed on two lines side by side, and do not switch with the interface language); the text of the agreement is written directly in the permission pop-up area of ​​`static/index.html`, and the front-end dictionary `static/i18n.js` only retains the interface copy keys (`lic_wait`/`lic_enter`/`lic_refuse`/`lic_refused_*`). Clause numbers are automatically generated from the HTML list (only once at the beginning of each paragraph), and agreement links are displayed on two lines. The following is divided into sections according to language for easy reading (the two languages ​​​​are placed side by side on the same screen in the program pop-up window).

### 1.1 Chinese version

**User License Agreement**
**Polar Blue Panther BKT Knowledge Tracking Console**
This system is an educational and scientific research prototype system.

**Layered open source licensing instructions**

1. **CC BY-NC-SA 4.0 (Attribution - Non-Commercial - Share Alike)** The following core modules, visual resources and brand materials adopt the CC BY-NC-SA 4.0 agreement: BKT core computing logic, state management, configuration IO verification, Flask main scheduling, front-end page skeleton, front-end interaction logic, D3 vector visualization engine, vector export module, bilingual copywriting, project LOGO, icons and document illustrations.
2. **MIT Protocol** The following auxiliary tool codes adopt the MIT protocol: system resource monitoring, code self-inspection module, startup pre-inspection service, interfaceless launcher, packaged build script, and offline static bottom page. This part can be freely used, modified, and distributed (including for non-malicious commercial purposes), provided that the original copyright notice is retained.
3. **Third Party Dependency Statement** This system relies on open source libraries to run: pyBKT (MIT), Werkzeug (BSD-3-Clause), D3.js (ISC). This project only calls third-party libraries through API, and does not embed or tamper with third-party source code. The copyright of third-party components belongs to their original authors.

**Terms of Use**

1. **Scope of use** All core modules under the CC BY-NC-SA 4.0 agreement are strictly prohibited for commercial use and can only be used for non-commercial education and teaching, academic research and project demonstrations. Paid services, commercial deployment, commercial course sales, and profitable secondary distribution are prohibited. For commercial authorization, please contact the original author via GitHub (https://github.com/ALEKCE233) or Bilibili (https://space.bilibili.com/393433555).
2. **Obligation to retain signature** Any secondary use, modification, or distribution (source code or compiled EXE) shall not remove, obscure, or tamper with the signature and copyright mark of the original author of this project. Derivative works must be prominently credited as originating from this Project.
3. **Share Alike Terms** If you modify, reconstruct, re-develop and distribute derivative works based on the core modules of the CC BY-NC-SA agreement, the derivative works must be released under the CC BY-NC-SA 4.0 agreement and comply with the same non-commercial, signature, and sharing restrictions.
4. **Disclaimer** This system is a scientific research prototype and does not guarantee stability, versatility and business reliability. Users bear all risks of use and the author is not responsible for any direct or indirect losses.

**Agreement Link**

- CC BY-NC-SA 4.0：https://creativecommons.org/licenses/by-nc-sa/4.0/
- MIT License：https://opensource.org/licenses/MIT

**Statement of Consent (tick box, bilingual side by side)**

> I have fully read and agree to all terms above.
> I have fully read and agree to all the above terms.

### 1.2 English Version

**End User License Agreement**
**Polar Blue Panther BKT Knowledge Tracing Console**
This system is an educational research prototype.

**Multi-License Declaration**

1. **CC BY-NC-SA 4.0**　The following core modules, visual assets and brand materials are licensed under CC BY-NC-SA 4.0: BKT core calculation logic, state management, configuration I/O validation, Flask main dispatcher, frontend page skeleton, frontend interaction logic, D3 vector visualization engine, vector export module, bilingual text, project logo, icons and documentation illustrations.
2. **MIT License**　The following auxiliary utility code is licensed under MIT License: system resource monitor, code self-check module, startup pre-check service, headless launcher, build scripts and offline fallback static page. This part may be freely used, modified and distributed (including non-malicious commercial use), provided that original copyright notice is retained.
3. **Third-Party Dependencies**　This system runs based on open-source libraries: pyBKT (MIT), Werkzeug (BSD-3-Clause), D3.js (ISC). This project calls third-party libraries via API only. No third-party source code is embedded or modified. Copyright of third-party components belongs to their respective authors.

**Terms of Use**

1. **Scope of Use**　All core modules under CC BY-NC-SA 4.0 are strictly non-commercial. They are free only for non-commercial education, academic research and research demonstration. Any paid service, commercial deployment, commercial course sale or profitable redistribution is prohibited. Commercial license can be obtained by contacting the original author via GitHub (https://github.com/ALEKCE233) or Bilibili (https://space.bilibili.com/393433555).
2. **Attribution Requirement**　For any reuse, modification or redistribution (source code or compiled EXE), the original project author attribution and copyright marks must not be removed, obscured or altered. Derivative works must clearly state the origin from this project.
3. **ShareAlike Clause**　If you modify, refactor or further develop and distribute derivative works based on the CC BY-NC-SA licensed core modules, such derivative works must be released under CC BY-NC-SA 4.0, subject to the same non-commercial, attribution and share-alike obligations.
4. **Disclaimer**　This system is a research prototype. No warranty for stability, generality or operational reliability is provided. The user bears all risks arising from use. The author shall not be liable for any direct or indirect losses.

**License Links**

- CC BY-NC-SA 4.0: https://creativecommons.org/licenses/by-nc-sa/4.0/
- MIT License: https://opensource.org/licenses/MIT

**Consent Checkbox (bilingual, stacked)**

> I have fully read and agree to all terms above.
> I have fully read and agree to all the above terms.

### 1.3 Implementation description of licensing mechanism (maintainer’s perspective)

| item | implementation | location |
|---|---|---|
| Agreement copy | **v1.2.5 onwards, the agreement text is statically bilingual in Chinese and English on the same screen** (each clause has two lines of Chinese and English side by side, and does not switch with the language), written directly in the pop-up HTML; `i18n.js` only retains the interface copy key | `static/index.html`, `static/i18n.js` |
| Clause number | Automatically generated from the HTML `<ol>` list, appearing only once at the beginning of each paragraph (v1.2.5 fixes the duplication of "1.1." caused by the superposition of handwritten numbers and automatic numbers) | `static/index.html` |
| Protocol link | CC BY-NC-SA and MIT occupy one line each (displayed in two lines starting from v1.2.5) | `static/index.html` |
| 10 seconds countdown | `COUNTDOWN = 10`, the checkbox is disabled before the countdown ends (v1.2.5 extended from 5 seconds to 10 seconds) | `static/license.js` |
| Local records | `localStorage["pbp_license_accepted"]="1"` | `static/license.js` |
| Server-side divulge | `.license_accepted` file (same directory as app.py), the browser will still remember to agree after clearing the storage; query `/api/license_status`, confirm `/api/license_accept` | `app.py` routing + `static/license.js` |
| Refusal to process | `window.close()` + full page reminder | `static/license.js` `refuseLicense()` |

> v1.2.4 change record: The old version of the agreement v1.2.3 and before ("source code adopts the MIT Open Source License" + 4 simplified terms) is completely replaced in v1.2.4 with the above-mentioned layered open source licensing description (CC BY-NC-SA / MIT / third-party statement) + 4 terms of use + agreement link + bilingual check box.
>
> **v1.2.5 Change Record**: ① The text of the agreement is changed from "Switch display according to interface language" to **Chinese and English bilingual on the same screen** (users reported that only Chinese can be seen when opening for the first time); ② Fixed repeated clause numbers (`<ol>` automatic number + copywriting handwritten number superimposed and rendered as "1.1.CC BY-NC-SA..."); ③ Check countdown extended from 5 seconds to **10 Seconds**; ④ The protocol link (CC BY-NC-SA / MIT) is changed from one line to displayed in two lines**; the protocol text key is removed from `i18n.js` with the staticization (the interface copy key is retained).

---

## Chapter 2 System Overview

### 2.1 Purpose

Polar Blue Panther BKT (PBP_BKT) is a **locally running educational research tool**: input a group of students' 0/1 response data, use **Bayesian Knowledge Tracing (BKT)** to calculate the knowledge mastery probability of each student, output text reports (FakeShell simulation terminal) and **true vector charts** (D3.js SVG), support the export of PNG / SVG / PDF illustrations and CSV Data table (can be used as a paper illustration).

Running form: The teacher starts the service locally → opens the browser `http://127.0.0.1:5000` → enters/adjusts data and parameters on the left → views the results on the right. **Purely offline**, does not rely on any external cloud services.

### 2.2 Core design philosophy (through v1→v2.0.0)

1. **Core algorithm frozen**: `bkt_core.py`’s BKT four-parameter model, EM fitting, and recursive reasoning have had **zero changes** to the function body since v1 was finalized (proven by hashing for 19+ consecutive versions, and this is still the case in v1.3.3).
2. **Core calculation and front-end display decoupling**: back-end Python calculation, front-end browser display, communication through JSON API.
3. **"The algorithm is written right once, and the peripherals are continuously engineered"**: All iterations focus on evaluation expansion, engineering, experience polishing, architecture infrastructure, configuration refinement, and vector graphics.
4. **Export service academic illustrations**: Starting from v1.2.0, the chart engine is changed to D3.js true vector scheme, and SVG/PDF is exported as editable vector.

### 2.3 Overview of layered architecture

```
┌──────────────────────────────────────────────────────────────┐
│  上层 UI：app.py（Flask 路由） + static/（前端页面）         │
│    │ 只允许 REG.call("接口名", ...)                          │
│  注册表 registry.py（唯一调用入口，禁止裸调底层函数）        │
│    │ 分发                                                    │
│  ├─ 计算层 bkt_core.py   纯函数，不持有全局可变状态（算法冻结区）│
│  ├─ 状态层 state.py      唯一状态归属地，对外返回深拷贝      │
│  ├─ IO 层 config_io.py   配置读写 + 校验 + 隐私闸门          │
│  └─ 监视层 resmon.py     硬件/资源采集（仅本机显示）         │
└──────────────────────────────────────────────────────────────┘
前端内部（浏览器侧）：
  index.html（骨架） → i18n.js（词典） → d3.min.js（D3 v7）
  → d3charts.js（图表引擎，spec 中间层） → vexport.js（矢量导出）
  → app.js（交互主逻辑） → license.js（许可弹窗）
```

**Three iron rules** (`registry.py` file header):

1. The external interface must be registered in the registry, and naked calls from the upper layer to the underlying global functions are prohibited;
2. The calculation function registered into the table must be a **pure function** - input all parameters, output all depends on `return`, and never read or write global status;
3. Global variable state** only exists in `state.py`**, and **deep copy** will always be returned to the outside world (`_ReadOnlyView` prevents reverse writing).

---

### 2.4 V2.0.0 front-end algorithm base (new at the architecture level)

v2.0.0 adds **algorithm governance three layers + sandbox** in the front end (`static/kt/`, pure front-end, can run offline):

```
app.js runBKT → KTS.dispatch("bkt.stats", [payload], payload)
   → KTR 注册表（未注册算法 → 标准化错误）
   → KTV 前置校验（入参完整性 / 结果合法性 0~1 / NaN 拦截，错误码 KT_VALIDATION_*）
   → 计算：低配主线程（默认） 或 高配 WebWorker 沙箱（懒加载独立 Chunk）
   → 结果回主线程 → 图表 / 导出
```

- **Registry KTR**: All algorithms must be registered before they can be scheduled (BKT, subsequent DKT universal base), to prevent global naked calls.
- **Pre-verification KTV**: only intercepts dirty data and illegal calls, without introducing redundant overhead; unified standardized errors on failure, no silence, no page crash.
- **Modular sandbox KTS**: independent chunk lazy loading → main package slimming; dual-mode device adaptation (low configuration default main thread, high configuration can open sandbox); idle 60s destruction, timeout 30s downgrade main thread.
- **Dual-engine consistency**: The front-end JS engine and the Python benchmark engine (bkt_core.py freeze algorithm) calculate the result **diff=0** (tolerance 1e-6, regression toolkit test no. 19).
- **Python environment baseline**: `/api/env_probe` Level 3 self-test (system Python 3.12.x+amd64 strict baseline → module-addons official module → boot installation); non-standard versions refuse to participate in the calculation.


### 2.5 V2.0.1 revision and robustness enhancement (new in v2.0.1)

v2.0.1 has made 8 revisions/fixes based on the v2.0.0 architecture, all of which do not touch the bkt_core.py algorithm freeze area and are peripheral engineering and operational robustness enhancements:

| # | Changes | Module | Description |
|---|---|---|---|
| ① | **pretest Python baseline callback relaxed mode** | `pretest.py` | Version inconsistencies will no longer be intercepted directly, only a warning will be issued. The user will continue to try to start after confirmation |
| 2
| ③ | **Confirmation countdown and webpage timeout extension** | `pretest.py` | Confirmation countdown 60 → **300 seconds**; webpage first connection timeout 25 → **600 seconds** (low configuration/no network environment friendly) |
| ④ | **Plug-in module identification card** | `pretest.py` + `envprobe.py` | A new "plug-in module identification" card area is added to the self-test page: identify `PBP_Python_module_addon` / `module-addons` two directory names at the same level as the program directory; official modules (manifest `official:true` and version contracts match) are marked **⭐Official/⭐Official**, and the rest are marked **🌐Unofficial**; shows `module_version` and available status |
| 5
| ⑥ | **H5 console occupancy detection** | `pretest.py` | Self-check phase detection 127.0.0.1:5000 port: occupied (another console is running) → error level prompts "Error: Another PolarBluePanther_BKT console is running..." and blocks startup |
| 7
| ⑧ | **Official module upgrade v0.0.1** | `module-addons/manifest.json` | Added `official: true` field and `module_version: 0.0.1` contract, which can be recognized as ⭐official by pretest/environment self-test |

**Key points on behavioral changes (note to maintainers)**:
- The Python version check of pretest is **warn and does not block**; but missing dependencies (such as pandas/sklearn not installed) are still error level and will block startup - if you want "all only warnings", change the `n_err` judgment at the end of `run_checks()` (known limitations, see 9.x).
- Occupancy detection only takes effect at **running time**: source code running (`run.bat`) only performs H5 port detection; packaged exe additionally performs process name detection (`sys.frozen` is enabled).
- Safe mode semantics: **Prompt + Confirm to enter**, do not change the calculation engine selection (calculation still uses front-end KTS; portable Python is still only used for benchmark regression/comparison).

---
## Chapter 3 Technology Stack and Dependent Library List

### 3.1 Running dependencies

| Dependencies | Purpose | Properties | Remarks |
|---|---|---|---|
| Python **3.12.x** | Main running language | **Required** | pretest detection, non-3.12 will give a warning; `run.bat` takes precedence `py -3.12` |
| Flask | Local HTTP Service | **Required** | `app.py` Unique Web Entry |
| NumPy (≥1.26) | BKT numerical calculations (forward/backward/statistics) | **Required** | `bkt_core.py` Core computing dependencies |
| scipy / pandas / scikit-learn / pyBKT | **Decorative check items** | Not required | pretest will check, but the main program does not actually import; missing will intercept startup (known defect 9.4) |
| psutil | Prioritize collection of resource monitoring | Optional | Automatically downgrade to the system's native interface if missing, with consistent functions and slightly worse accuracy |

### 3.2 Front-end and construction

| Item | Purpose | Description |
|---|---|---|
| D3.js **v7** | Front-end charting engine (true vector SVG) | Embedded `static/d3.min.js` (279KB), no CDN |
| HTML5 browser | Front-end operating environment | SVG / canvas / localStorage / fetch; Edge/Chrome priority |
| tkinter | Graphical launcher window | Python comes with |
| PyInstaller | Package launcher as exe | Install only at build time |

> ⚠️ Note to maintainers: **Only flask + numpy** is needed to actually run. pretest lists scipy/pandas/sklearn/pyBKT as a check item, which is a "declarative check" left over from history (see Chapter 9, 9.4). **Don't look for or reference `chart.umd.js`** - Chart.js has been removed since v1.2.0, currently only D3.js.

---

## Chapter 4 BKT Algorithm Principle

### 4.1 Chunk independent BKT

Each knowledge block (such as "Conductor Identification" and "Circuit Connectivity") has an independent set of parameters, which are fitted separately according to the block to avoid mutual contamination of different knowledge points.

### 4.2 Four-parameter model

| Parameter | Meaning | Default value | Fit clip interval |
|---|---|---|---|
| `PL0` | Initial mastery probability | 0.30 | [0.01, 0.99] |
| `Pt` | Learning transfer probability (probability of learning after answering) | 0.15 | [0.005, 0.60] |
| `Pg` | Correct guess rate (not mastered but correct answer) | 0.20 | [0.005, 0.60] |
| `Ps` | Error rate (mastered but answered incorrectly) | 0.10 | [0.005, 0.60] |

### 4.3 Master probabilistic recursion (`predict_skill`)

Perform the following steps for each student in order of answering questions:

```
① 预测：p_pred = p_known
② 学习：p_known = p_known + (1 − p_known) · Pt
③ 观测更新：
     答对：p_known = p_known·(1−Ps) / [p_known·(1−Ps) + (1−p_known)·Pg]
     答错：p_known = p_known·Ps    / [p_known·Ps      + (1−p_known)·(1−Pg)]
```

### 4.4 EM parameter fitting (`fit_skill`)

Standard **forward–backward EM**, non-identical fixed point:

- Step E: `_forward` / `_backward` Calculate the posterior mastery probability of each step;
- M step: update `PL0 / Pt / Pg / Ps` from posterior statistics, iterate to `tol=1e-5` or `max_iter=100`.

> **Historical pitfall**: In the updated formula `Σ(pL_t1−pL_t)/Σ(1−pL_t)` of `pT` implemented in the first version, the numerator is always equal to `(1−pL_t)·pT`, resulting in the new value being always equal to the old value - EM is just like unfitting. The current version has been replaced by standard forward-backward EM. Check "Freeze Parameters" to skip the fitting and directly use the input values ​​for inference, making it easier to compare "initial values ​​vs fitted values".

### 4.4b Kernel defect repair annotation (v2.4.1): all-right/all-wrong degradation (unrecognizable parameters)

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

### 4.5 Statistics and Early Warning

- **Weighted average**: `Σ(wᵢ·pᵢ) / Σwᵢ`, the weight is adjustable according to the block, and when it is all 0, it degenerates into a normal average;
- **Group variance**: Calculate the overall variance `σ² = Σ(xⱼ−μ)²/N` after taking the weighted mean of each person in the group;
- **Three levels of early warning** (threshold adjustable, default): Normal ≥0.75 ＞ Yellow ≥0.65 ＞ Orange ≥0.55 ＞ Red; **Backup logic**: If the configuration is `黄≤橙`, then `橙=黄−0.10`, `红=橙−0.10` will be forced, and the defense interval will be reversed;
- **Four levels of sector chart** (independent threshold, default 0.80 / 0.60 / 0.40), you can check "Follow warning settings" to automatically access the warning threshold and lock it in gray.

---

## Chapter 5 Detailed explanation of modules (file by file)

### 5.1 File risk mark

| tag | file | description |
|---|---|---|
| 🔒[The core cannot be modified at will] | `bkt_core.py` | Algorithm freeze area, changes will destroy the foundation of the project |
| 🔒[The core cannot be modified at will] | `registry.py`, `state.py` | The architecture is layered core, modification will cause selftest to fail |
| ⚠️[Front-end JS, high risk] | `static/app.js` | Single file 91KB, no module splitting, the maintainer is not familiar with JS, **Minimize changes** |
| ⚠️[Front-end JS, high risk] | `static/d3charts.js`, `static/vexport.js` | Chart engine and export module, strongly coupled with app.js |
| ⚠️【Front-end JS, high risk】 | `static/index.html`, `i18n.js`, `license.js`, `style.css` | Strong coupling with app.js/d3charts/vexport |
| ✅【Modifiable configuration】 | `state.py`’s `DEFAULT_SEQS` / `DEFAULT_PARAMS` | Default student sequence and default parameters |
| ✅[Configuration can be modified] | Static resources, `README.md` | Documents and icons can be updated |

### 5.2 Python side (directory tree + one sentence responsibility)

```
bkt_app_v133\bkt_app\
├── run.bat            【启动脚本】双击入口：先跑 pretest.py，通过后才启动 app.py（纯 ASCII）
├── build.bat          【构建脚本】PyInstaller 打包启动器为 exe
├── launcher.pyw       【外围】图形化启动器：无黑窗后台起服务 + 小控制窗
├── pretest.py         【测试工具·启动前自检】检查 Python/依赖/HTML5，退出码放行或拦截
├── pretest_nopython.html  【静态提示页】系统无 Python 时由 run.bat 打开
├── selftest.py        【测试工具·结构自检】AST 检查源码结构、注册表接口（19 项）、分层纯度、前端标记
├── app.py             【核心·后端服务】Flask 路由（20 个）+ FakeShell 文本生成（唯一 HTTP 入口）
├── bkt_core.py        【核心·算法层·禁止修改】BKT 计算纯函数（EM/推理/统计/预警）
├── config_io.py       【核心·配置 IO】配置表 JSON/CSV 生成与解析校验 + 隐私闸门
├── cache.py           【核心·快照缓存/导出归档】save/list/preview/clear/status/标记 + exports 管理（9 接口）
├── i18n.py            【外围·后端词典】中英文文案（ZH/EN 两套）
├── registry.py        【核心·注册表】函数注册与唯一调用入口（REG.call）
├── state.py           【核心·状态层】默认数据 + 运行期只读状态（唯一状态归属地）
├── resmon.py          【外围·资源监视】采集 CPU/内存/GPU 等硬件与占用（降级容错）
├── polar_blue_panther.ico 【资源】图标文件
├── README.md          【文档】中英双语版本速览（v1.2.4 起随版本同步，缺陷 9.1 已修复）
├── cache\             【运行期生成】自动快照：latest_snapshot.json（覆写）+ backup_时间戳.json（滚动 15 份）+ clean.flag（防崩溃标记）
├── exports\           【运行期生成】用户导出正式文件（json/csv；v1.3.2 起 UI 不再列表管理，导出经系统保存窗并自动归档）
└── static\            【前端静态资源目录】
    ├── index.html     【前端·页面骨架】左侧控制面板 + 右侧双标签页 + 弹窗（配置区含导出/导入配置表 + 快照缓存，虚线分隔；v1.3.2 起无导出文件列表控件）
    ├── app.js         【前端 JS·高风险】前端交互主逻辑（91KB，含快照/崩溃恢复/导出管理）
    ├── d3.min.js      【第三方库】D3.js v7 UMD 构建（279KB，勿动）
    ├── d3charts.js    【前端 JS·高风险】D3 真矢量图表引擎（spec 中间层 + SVG 渲染）
    ├── vexport.js     【前端 JS·高风险】真矢量导出模块（SVG/PDF/PNG）
    ├── i18n.js        【前端词典】中英文文案（zh/en）
    ├── style.css      【前端样式】全部外观样式
    ├── license.js     【前端逻辑】用户许可弹窗（10 秒倒计时 + 双记录）
    └── avatar.png     【资源】头像图片
```

### 5.3 Detailed description of the responsibilities of each module

#### 5.3.1 bkt_core.py (🔒 Algorithm Freeze Area)

- **Positioning**: Pure function layer. Does not hold any module-level mutable state.
- **8 registration interfaces**: `bkt.gen_seq` (seed generation simulation sequence), `bkt.fit` (EM fitting), `bkt.predict` (recursion), `bkt.grade` (binning), `bkt.run` (multi-module main process), `bkt.stats` (BKT+ individual/group statistics, `/api/run` actual call), `bkt.warn_level` (early warning level 0/1/2/3), `bkt.warn` (three levels of early warning list).
- **Evolution Facts**: v1→v1.3.3, a total of 20+ versions with zero changes in function body (v112→v133 hash SAME). **v2.4.1 is authorized to make a defect fix for `fit_skill` (EM boundary tightening + all-right/all-wrong degradation cover, see §4.4b), which is a rare exception to the frozen kernel. **

#### 5.3.2 app.py (Core·Backend Service)

- **Position**: The only HTTP entry. At startup, `REG.autoload()` loads the modules of each layer to complete the registration, and then all the bottom layers are loaded through `REG.call(...)`.
- **Route list (20, v1.3.0 adds 8 new cache/export routes)**:

| Method | Path | Function |
|---|---|---|
| GET | `/` | Return `static/index.html` |
| GET | `/api/license_status` | Query whether the server has agreed to the license |
| POST | `/api/license_accept` | Write consent token (`.license_accepted`) |
| POST | `/api/license_reset` | Clear consent flag |
| GET | `/api/defaults` | Return default data (80 student sequence + default parameters) |
| POST | `/api/gen` | Generate extended answer sequence by seed |
| POST | `/api/run` | **Main calculation entry**: `bkt.stats` + `bkt.warn`, return log/log_cls/result/warn |
| GET | `/api/resources` | Resource monitoring snapshot |
| GET | `/api/version` | Version number + registry interface list |
| POST | `/api/export` | Export score table CSV (UTF-8 BOM) |
| POST | `/api/export_config` | Export the complete configuration table (`?fmt=json\|csv`, automatically archived to exports/ since v1.3.0) |
| POST | `/api/import_config` | Import configuration table (field path level error) |
| POST | `/api/cache_save` | Save automatic snapshot (`?clean=1` and mark normal exit; v1.3.0) |
| GET | `/api/cache_list` | List all snapshots (latest + backup; v1.3.0) |
| GET | `/api/cache_preview` | Read and verify a snapshot (preview/restore data source; v1.3.0) |
| POST | `/api/cache_clear` | Manually clear the cache directory (v1.3.0) |
| GET | `/api/cache_status` | Snapshot status: whether it exists + whether it exited normally last time (v1.3.0) |
| POST | `/api/cache_mark_clean` | Mark normal exit (v1.3.0) |
| GET | `/api/exports_list` | List user export files (v1.3.0; **v1.3.2 front end is no longer called, the interface remains**) |
| POST | `/api/exports_rename` | Rename the export file (whitelist verification, v1.3.0; **v1.3.2 front end is no longer called, the interface is retained**) |

- **FakeShell text generation**: `/api/run` internally uses `add(text, cls)` to assemble the output text and line styles line by line (`log_cls`), and alert students to line colors (`WCLS={1:"wy",2:"wo",3:"wr"}`); the copywriting is checked by `i18n.get_strings(lang)`, and supports switching between Chinese and English.
- **Startup behavior**: Automatically open the browser after 1 second after `__main__` (unless `PBP_NO_AUTOBROWSE=1`), listen for `127.0.0.1:5000`.

#### 5.3.3 registry.py / state.py / resmon.py (v1.0.0 architecture infrastructure)

- **registry.py (registry)**: `@register(name, layer, desc)` decorator registration; **Repeated registration throws ValueError**; `REG.call(name, *args)` is the only recommended calling method; `get()` unregistered throws `RegistryError` and prompts similar interfaces; `autoload()` loads state/bkt_core/config_io/resmon/cache five layers. **A total of 19 required interfaces (including 9 caches)**.
- **state.py (status layer)**: The only place where the status belongs. `DEFAULT_SEQS` (80 students, 8-item 0/1 sequence) + `DEFAULT_PARAMS` (four parameters); `default_seqs()/default_params()` returns a deep copy; `_ReadOnlyView` prohibits reverse modification. 2 interfaces: `state.defaults`, `state.snapshot`.
- **resmon.py (Resource Monitoring)**: static information (CPU model/memory/GPU/system version) is only permanently cached once; dynamic information (CPU/memory usage) is sampled twice to find the difference; psutil is available first, otherwise it falls back to Win32 API; full degradation fault tolerance (failure returns None, the front end displays "—"); **Privacy Agreement**: Data is only displayed on the local machine, no status layer is written, and no configuration table is entered. 2 interfaces: `res.snapshot`, `res.static`.

#### 5.3.4 selftest.py + pretest.py (self-test)

- **selftest.py (AST structure self-check)**: `run_structure_check()` 5 checks - required files are complete (`PY_CORE` 8 py + `STATIC_FILES` 9 front-end files), all Python AST syntax, **layered purity `_check_purity()`** (scan bkt_core module-level variables, uppercase names are prohibited and list/dict/set and names contain `SEQ/DATA/STATE/PARAM/GLOBAL`'s variable global), registry required interface (`REQUIRED_INTERFACES` 19 items, v1.3.0 includes cache.* 9 items), front-end key nodes (`FRONTEND_MARKERS`: index.html 6 tags + app.js 12 tags included `D3Charts.buildSpec`/`VExport`/`markDirty`/`restoreSnapshot`/`refreshCacheList`/`expandAllSnapshots`/`collapseAllSnapshots` + i18n.js 1 tag). The error reporting format imitates the `^^^` pointer style of cmd/IDLE, bilingual in Chinese and English.
- **pretest.py (running environment self-test, before the main program)**: Check Python 3.12, 6 dependencies, and browser HTML5 capabilities; self-built temporary HTTP service (find an opening starting from port 5055) displays a bilingual self-test page, 60-second countdown or click "OK" to release; **Heartbeat mechanism** (v1.1.1 reinforcement): The page hits `/ping` every 1s, and the page is turned off. `/abort`; only `/confirm?by=user` and not aborted will be released; heartbeat interrupted for 4s or never connected (25s) → exit code 2/3, does not start the main program. Exit code: `0=放行 1=致命错误 2=用户取消 3=浏览器未打开`. When starting, **execute first** `structure_check()`.

#### 5.3.5 config_io.py (Configure IO + Privacy Gate)

- **Configuration Format**: `CONFIG_VERSION_JSON=3` (since v1.1.2), CSV remains as compatible path (dispatched by extension/content sniffing).
- **JSON structure**: `_说明/app/app_version/version/saved_at/student_count/lang/freeze/stats/skill_weights/modules/groups/warn/grades/charts`. `charts[]` contains `type/module/source/students/group/pass_line/sort/follow_warn/grades`.
- **Validation philosophy**: Report all errors at once, accurate to line number (CSV) or field path (JSON), provide executable remedial guidance for illegal values, backward compatibility (default fields fall back to default and give warning). Type 5 error code `E_FILETYPE/E_FORMAT/E_DATATYPE/E_RANGE/E_CONSIST`.
- **Privacy Gate**: `sanitize_snapshot()` recursively removes fields with key names containing `cpu/gpu/vram/memory/platform/serial` before exporting; `assert_no_hardware()` scans everything before placing the order, and throws a ValueError on hit and refuses to export.
- 2 interfaces: `io.build_config`, `io.parse_config`.

#### 5.3.6 cache.py (v1.3.0 · Snapshot cache / export archive)

- **Positioning**: The new **Peripheral Service Module** (layer="cache") added in v1.3.0 separates two data flows:
- `cache/` (temporary automatic snapshot, used by the program background for self-use, not handed over to the user for editing): `latest_snapshot.json` overwrite + `backup_YYYYMMDD_HHMMSSmmm.json` rolling retention **MAX_BACKUPS=15** copies (millisecond timestamp, 300ms anti-shake, multiple saves within 1 second without overwriting each other), automatically delete the oldest if exceeded; `clean.flag` records whether the last normal exit (anti-crash judgment).
- `exports/` (formal file manually exported by the user, long-term storage): automatically archived every time `export_config` (`bkt_config_时间戳.json/.csv`). **Export the system save dialog box** since v1.3.1; **Remove the front-end list browsing/renaming control** since v1.3.2 (interface and whitelist verification `^[A-Za-z0-9_\u4e00-\u9fff\u00e0-\u00ff .-]+\.(json|csv|txt)$` are retained).
- **9 interfaces**: `cache.save` (`io.build_config`→`io.parse_config` round-trip self-verification before saving, **bad data will not be written to disk**), `cache.list`, `cache.preview` (compatible with old configuration verification + Summary), `cache.clear`, `cache.status`, `cache.mark_clean`, `cache.export_save`, `cache.exports_list`, `cache.exports_rename` (rejection of path traversal/illegal characters/same name coverage).
- **Security constraints**: All file names are verified by `_safe_name()` basename + whitelist regularity; atomic writing (`.tmp` + `os.replace`) avoids half-write damage caused by power outage.
- **Runtime injection**: `app.py` creates a directory on startup `cac.init(BASE_DIR)` and injects the root path (no module-level global mutable state, consistent with state.py philosophy).
- Front-end cooperation: `app.js` event-driven anti-shake 300ms adjustment `saveSnapshotInner`; `pagehide` when `sendBeacon("/api/cache_save?clean=1")` try best to save; when starting `cache_status` judgment `has_snapshot && !clean_exit` → pop up crash recovery prompt.

#### 5.3.7 Front-end module (static/)

> Maintainer's perspective (JS zero-based friendly version): The front end is equivalent to "an independent small program running in the browser". `index.html` is the interface skeleton, `app.js` is the main program (equivalent to app.py on the Python side), `d3charts.js` is the chart drawing engine, `vexport.js` is the export printer, `style.css` is the appearance skin, `i18n.js` is the front-end dictionary, and `license.js` is the in-door inspection.

- **index.html**: Left control panel (number of students, tracking module, personal statistics, group statistics, vector charts, warning settings, run button, configuration import and export) + right double tab page (FakeShellOutput/VectorGraphics, resource monitoring is embedded at the top of the chart page) + left and right column drag bars + four pop-up windows for permission/secondary confirmation/chart export/import results. All static copy has the `data-i18n` attribute.
- **app.js (⚠️ 91KB high risk) **: Maintain front-end `state` objects (modules/groups/charts/weights), responsible for collecting input → `buildPayload()` packaging → fetch API; rendering module 0/1 grid, grouping, chart configuration card; `drawCharts()` tune `D3Charts.buildSpec/render`; resource monitoring polling (switch to chart page every time 500ms `GET /api/resources`, data** only enters DOM and does not write state**); level/alarm linkage; chart export entry (call `VExport`); v1.3.0 and later includes **snapshot cache/crash recovery** (`markDirty` anti-shake 300ms, `saveSnapshotInner`, `pagehide` sendBeacon, `refreshCacheList`/`previewSnapshot`/`restoreSnapshot`/`clearCache`); **Remove export file list/rename** since v1.3.2 (`toggleExports`/`refreshExportsList`/`renameExport` has been deleted), the snapshot list is unified by ** `expandAllSnapshots`/`collapseAllSnapshots` Button ** control (shrink since v1.3.3 = hide the entire snapshot including name/icon, `.cache-item.collapsed`).
- **d3charts.js (⚠️ 41KB)**: True vector SVG chart engine, the core is the **spec middle layer** - `buildSpec()` counts "what to draw" as a pure data spec, `render()` determines "how to draw"; screen display / SVG export / PDF export share the same spec, and the three must be consistent. All graphics elements are native SVG (path/rect/circle/text), no bitmaps are embedded; the font is Times New Roman. v1.2.2 adds **click interaction** (point columns/sectors display permanent detail floating layer, highlight magnification, point blank collapse) and `prepareForExport()` export purification (remove transparent hit area, restore highlighted geometry).
- **vexport.js (⚠️ 20KB) **: True vector export: `serialize()` (SVG is serialized as it is), `svgToPdfBlob()` (SVG primitives are translated into PDF native drawing operators, text/Times-Roman, both graphics and text are vectors), `svgToPngBlob()` (2x resolution bitmap, used for pasting Word/PPT). `winansi()` Only WinAnsi (≤0xFF) is allowed, **Chinese characters are replaced with "·"** (known limitations, see 9.6).
- **i18n.js**: The front-end dictionary (zh/en) and the back-end `i18n.py` manage their own copywriting fields.
- **license.js**: Permission pop-up logic (see Chapter 1.3).

### 5.4 Module dependencies (Python perspective)

```
app.py ──import──> registry / bkt_core(仅触发注册) / config_io(仅触发注册)
       │            resmon / cache / i18n
       ├─REG.call("state.defaults") ──> state.py ──> registry.register
       ├─REG.call("bkt.stats"/"bkt.warn") ──> bkt_core.py ──> registry.register
       ├─REG.call("io.build_config"/"io.parse_config") ──> config_io.py ──> registry.register
       ├─REG.call("res.snapshot") ──> resmon.py ──> registry.register
       └─REG.call("cache.save"/"cache.list"/...) ──> cache.py ──> registry.register（内部再经 REG.call 调 io.* 自校验）

selftest.py ──import──> ast / bkt_core / registry
pretest.py  ──import──> selftest（结构检查，最先执行）
launcher.pyw ──subprocess──> pretest.py → app.py（顺序执行）
run.bat      ──调用──> pretest.py（退出码 0 才启动 app.py）

前端内部（浏览器侧，非 Python import）：
  index.html ──script 顺序加载──> i18n.js → d3.min.js → d3charts.js → vexport.js → app.js → license.js
```

**Non-existent dependencies**: bkt_core does not depend on app/flask; config_io does not depend on flask; cache does not directly read and write state (snapshot content is packaged and passed in by the front end, and is self-verified by io.* before being placed on the disk); the front end does not directly access the back-end Python internal state (only HTTP API); the front-end chart no longer relies on Chart.js.

---

## Chapter 6 Data Flow and Interface Contract

### 6.1 Core link data flow diagram

```mermaid
flowchart TD
    A[用户在左侧编辑：学生数/模块 0-1 数据/参数/权重/编组/图表/预警/等级] --> B[点击「运行 BKT」]
    B --> C[app.js buildPayload 打包前端 state 为 JSON]
    C --> D[POST /api/run]
    D --> E[app.py 收包 → REG.call bkt.stats]
    E --> F[bkt_core: 每模块 fit_skill EM 拟合 → predict_skill 递推 → prob_to_grade 分档]
    F --> G[bkt_core: compute_stats 个人/编组统计]
    G --> H[REG.call bkt.warn 三档预警名单]
    H --> I[app.py 用 i18n 查表组装 FakeShell 文本 log + 行样式 log_cls]
    I --> J[返回 JSON: ok/log/log_cls/result/warn]
    J --> K[前端 shellLogLines 渲染 FakeShell 输出 含整行标色]
    K --> L[drawCharts: D3Charts.buildSpec 生成 spec → render 用 D3 渲染 SVG]
    L --> M[用户点导出图表 PNG/SVG/PDF 或导出 CSV]
    M --> N[导出图表: prepareForExport 净化 → VExport.serialize/svgToPdfBlob/svgToPngBlob]
    M --> O[导出 CSV: POST /api/export 后端生成 UTF-8 BOM CSV]
```

Bypass: Configuration import and export go to `POST /api/export_config` / `POST /api/import_config` (without BKT calculation); resource monitoring goes to `GET /api/resources` (the data is only displayed but not written to the disk).

**v1.3.0 snapshot cache bypass** (event-driven, does not block the main link):
```
编辑配置 / 跑 BKT / 增删学生数据
  → app.js markDirty()（防抖 300ms）→ POST /api/cache_save
  → cache.py：io.build_config→io.parse_config 往返自校验 → 原子写 latest + 滚动备份
闲置 60s（可关）→ 兜底补写；pagehide 卸载 → sendBeacon("/api/cache_save?clean=1") 防崩溃保存
启动时 GET /api/cache_status：has_snapshot && !clean_exit → 弹崩溃恢复提示
用户手动：GET /api/cache_list（列表）→ GET /api/cache_preview?file=（预览）→ POST /api/cache_clear（清除）
导出正式文件：POST /api/export_config?fmt=json|csv → 前端拉起系统保存对话框（v1.3.1）→ 服务端自动归档 exports/（v1.3.2 起前端不再浏览/重命名导出文件）
```

### 6.2 Run request payload (front-end → /api/run)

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

### 6.3 Export module comparison

| Format | Implementation location | Implementation method | Introduction version |
|---|---|---|---|
| SVG | `vexport.js` `serialize()` | SVG DOM serialized as-is, Illustrator/Inkscape editable | v1.2.0 |
| PDF | `vexport.js` `svgToPdfBlob()` | PDF native drawing operator, text/Times-Roman, no third-party library | v1.2.0 |
| PNG | `vexport.js` `svgToPngBlob()` | 2x resolution bitmap (canvas redraw) | v1.2.0 (2x since v1.1.0) |
| CSV | Backend `/api/export` | UTF-8 BOM score table | Available in v1 |

---

## Chapter 7 Installation, deployment and startup process

### 7.1 Environmental requirements

| Item | Requirements |
|---|---|
| Operating system | Windows (resource monitoring relies heavily on registry/wmic; non-Windows is automatically downgraded but not fully tested) [to be checked: the project does not declare cross-platform support] |
| Python | **3.12.x** (Other versions of pretest give warnings but do not hard intercept) |
| Dependencies (required) | `flask`, `numpy>=1.26` |
| Dependencies (decorative) | `scipy>=1.11`, `pandas>=2.0`, `scikit-learn>=1.3`, `pyBKT` (not used in the main program, pretest check, missing interception startup) |
| Browser | HTML5 modern browser (Edge/Chrome preferred) |

### 7.2 Build from scratch (cmd)

```cmd
:: 1. 安装 Python 3.12（勾选 "Add Python to PATH"）

:: 2. 安装依赖（学校网络装不上时加清华源）
py -3.12 -m pip install flask numpy
::   备用：py -3.12 -m pip install flask numpy -i https://pypi.tuna.tsinghua.edu.cn/simple

:: 3. 若需通过 pretest 完整自检（含装饰性检查项），再装：
py -3.12 -m pip install scipy pandas scikit-learn pyBKT
```

**v2.0.0 Optional: module-addons official module (used when there is no system 3.12)**

```cmd
:: 1. 下载 PBP_Python_module_addon.zip（官方模组）
:: 2. 解压后把 module-addons 文件夹放到程序目录旁（与 bkt_app_v201 平级）
:: 3. 打开程序「算法引擎」区 → 点「🔍 环境自检」→ 应显示模组可用
:: 4. 基准回归（可选）：cd module-addons\verify && run_verify.bat payload.json
```

The module is a process-level temporary environment: it does not modify the system PATH and does not write the registry; it is only used for baseline regression and result comparison (BKT business inference is in the front-end sandbox).

### 7.3 Startup method

```mermaid
flowchart LR
    A[双击 run.bat] --> B[pretest.py 环境自检]
    B -->|退出码 0| C[启动 app.py]
    B -->|退出码≠0| D[自检页显示错误并拦截]
    C --> E[浏览器打开 127.0.0.1:5000]
    E --> F[首次进入弹用户许可协议]
    F -->|同意| G[主界面]
    F -->|拒绝| H[页面提示已拒绝并退出]
```

| Mode | Command | Description |
|---|---|---|
| Method 1 (recommended) | Double-click `PolarBluePanther_BKT.exe` in the `bkt_app` directory (recommended, blank machine is available) or `bkt_app\run.bat` | pretest self-test → start app.py → open the browser |
| Method 2 | `py -3.12 app.py` | Skip pretest and start directly |
| Method 3 | Double-click `launcher.pyw` or package exe | No black window background startup + small control window |

- Stop the service: Close the black command line window or click "Stop Service" in the launcher control window.
- **Port**: The main service is fixed `127.0.0.1:5000`; the pretest temporary service starts from `5055` to find an empty port.

### 7.4 Package exe (optional)

```cmd
:: 在 bkt_app 目录下
build.bat
:: 产物：dist\PolarBluePanther_BKT.exe
:: 注意：只打包启动器（几 MB），目标机器仍需装 Python 3.12 与依赖
```

---

## Chapter 7·Supplement, Module Management (new in v2.3.0)

> This chapter is for maintainers/operations and maintenance, explaining "how to install modules, how to switch them on and off, and how to troubleshoot problems" under the v2.3.0 dual-layer plug-in system. For pure concepts, see project_arch.md 4.7, and for development specifications, see DEV_GUIDE.md Chapters 10 to 11.

### 7B.1 How to understand 🟩Base / 🟢Extension classification

v2.3.0 divides all plug-in modules (module-addon) into two categories according to their roles, which can be identified at a glance on the panel:

| Role | Panel Marker | Checkbox | Meaning |
|---|---|---|---|
| **🟩Basic base module** | 🟩 | **Locked gray check state (constantly checked, unclickable)** | The basic computing environment that the system depends on (now referred to as the portable Python operating environment). **Bind at startup, forced to be enabled forever, cannot be disabled** |
| **🟢 Optional expansion modules** | 🟢 | **Checkable/Cancelable** | Additional functional components (grey box enhancement, LLM analysis, device adaptation, etc.). **You can start and stop freely during operation, and the status is automatically remembered** |

> There is also a **📦 plug-in (small component library)**, which is a small tool library (data cleaning library, etc.) used behind the module. It is not displayed at all on the panel** and is automatically loaded/unloaded with the upper module, so the maintainer does not need to worry about it on a daily basis.

### 7B.2 How to install/enable/disable expansion modules

- **Installation**: Put the module folder into the `module-addons/` directory (it can be placed inside `bkt_app/`, or at the same level as `bkt_app/`). The folder must contain `manifest.json` (v2.2.0, `plugin_type`/`module_category` and other fields are complete). plug-in puts `plugin-libraries/`. `plugin_loader.py` automatically scans and identifies after restarting the program.
- **Enable extension module**: Click the empty check box in the **Module Management Panel** → The loader first checks the dependencies (whether the plug-in exists and the version matches, and whether the dependent extension module is enabled) → If satisfied, load and automatically load the plug-in it depends on → Write the status to `module_states.json`.
- **Disable Extension Modules**: Just click on the checked box. Will be intercepted when dependent on other enabled modules (see 7B.5).

### 7B.3 Why the base module cannot be disabled

🟩The base (portable Python runtime environment) is bound once when the program is started - it has already launched the subprocess/runtime environment required for the calculation. **If you disable it during running, the running child process will crash directly and the entire computing environment will become inconsistent**. So:

- The base check box is **locked and cannot be clicked**, with the side note "System basic computing base, cannot be disabled";
- It is neither readable nor controlled by `module_states.json` - even if you mark it as false in the configuration file, the loader will be forcibly enabled and logged after startup (to prevent the program from being unable to start due to configuration damage).

### 7B.4 Hot swapping instructions

| | 🟩 Base | 🟢 Extension |
|---|---|---|
| Bind on startup | Yes (one-time load) | No |
| Disabled at runtime | ❌ Not supported (will crash the child process) | ✅ Supported |
| Runtime replacement | ❌ Not supported | ✅ Supported |
| Whether to remember the status | Not applicable (enabled forever) | ✅ Save `module_states.json` |

**Reason for selection**: The base contains a portable operating environment, is large in size, and is strongly bound to the child process. Hot swapping is expensive and dangerous; the extension is purely functional code and can be started and stopped cleanly. Hot swapping does not affect the main program and the base. The plug-in has no concept of independent start and stop, and follows the reference count of the upper-layer extension (it will be automatically uninstalled when no one is using it, saving memory).

### 7B.5 How to resolve dependency conflicts / What to do when disabled is intercepted

- **Disabled Intercepted**: When the 🟢Extension Module** that you want to disable is dependent on another enabled module**, the loader will **prevent disabling** and pop up a window: "Module [XXX] is being relied upon by [YY Extension Module] and cannot be disabled. Please close the plug-in that depends on it first."
- **Processing**: First follow the prompts to turn off the module that **depends on it (there may be multiple), and then come back to disable this module.
- **Enablement failed**: The panel will explicitly state the reason (missing plug-in / version mismatch / dependent extension not enabled). Follow the prompts to complete the plug-in or enable the dependent extension first.
- **Version mismatch**: The version range of the plug-in that the module declares to depend on does not match → the module is refused to load (does not affect other modules that do not depend on it); just upgrade/downgrade the corresponding plug-in to a compatible version.
- **Multiple module versions of the same plug-in fight** (A requires ^1.0.0, B requires ^2.0.0): The loaders are not forced to be mixed, and are handled according to topology and compatibility; if necessary, the two modules are unified to compatible versions.

### 7B.6 State persistence instructions (module_states.json)

- **Location**: `bkt_app/module_states.json` (same directory as `app.py`), **automatically generated on first startup**.
- **Content**: Only saves the Boolean table of `扩展模组 plugin_id ↔ true/false`, **does not contain any student data/answers/hardware information**.
- **How it works**: It is read at startup to determine the start and stop of each expansion module; if you change the check box on the panel, it will **immediately write atomically** (write the temporary file first and then change the name to prevent damage caused by power outage during writing).
- **The base and plug-in are not in this file**: The base is always enabled and the plug-in comes with the upper layer. Neither is needed nor should appear here.
- **What to do if the file is damaged**: If `module_states.json` is damaged (JSON parsing fails), the program **will not crash** - automatically fall back to "Enable all extension modules", rename the bad file and back it up to `module_states.json.bak`, and then regenerate a default configuration. You can rest assured.
- **Manual Editing**: Generally not required. To reset all extension switches, delete `module_states.json` directly (rebuild according to the default "all extensions enabled" after restarting).

---

## Chapter 7·Supplement C, official module one-by-one manual (v2.4.2: how to use / how to arrange)

> This chapter is the official module operation manual released with the v2.4.2 package. Starting from v2.4.0, the system is officially divided into two layers: **Addon (plug-in module, system capability/large module)** and **Plugin (module plug-in, subject/model/channel plug-in hung under a certain Addon)**. All official modules are **MIT licensed** (excluding brand materials), and are recognized by `addon_loader.py` / `plugin_scanner.py` through `manifest.json`.

### 7C.0 General entrance (read this paragraph first)

- **Installation location (scan both places to prevent fools)**: ① The `addons/` directory at the same level as `bkt_app/` (the standard location of the v2.4.2 release package); ② The **external directory** at the same level as the `bkt_app/` folder (such as `PBP_Python_module_addon_v0.1.0`). The scanner scans these two places at the same time and can identify it wherever it is placed.
- **"📦 Module Management" card on the left**: responsible for switches and status.
- **🟩 Dock**: Start binding, always checked, not hot-swappable (now refers to `pbp.python_runtime` portable Python runtime environment).
- **🟢Extension**: can be started and stopped at any time. The card is marked **⭐Official/🌐Unofficial**, version, enabled/abnormal status; the base entry is **top**; there is a "Collapse All/Open All" button on the upper right; clicking "🔄Environment Self-Check" will only refresh and briefly prompt "Refreshed Module List", and will not automatically expand all cards.
- **"ModuleAddons" tab on the right**: This is where the module UI is actually used. The drop-down menu only lists modules that are enabled and have an operation panel (kind=panel); select who will display whose workbench. **Exception for skins**, skins directly affect the interface; other modules with their own UI can only be displayed in the ModuleAddons tab.
- **Three conditions to determine official**: id is in the whitelist (`addon_loader.OFFICIAL_ADDONS` / `plugin_scanner.OFFICIAL_PLUGINS`) ** and ** signature matches ** and ** `manifest.official=true`, if one is missing, the community will be judged. Pre-test startup self-test uses the same standard as the self-test in the main program.

### 7C.1 v2.4.2 comes with the official module list

| Package folder | addon_id | Version | License | Comes with UI | Depends on Python base |
|---|---|---|---|---|---|
| PBP_Python_module_addon_v0.1.0 (external parent directory) | `pbp.python_runtime` | 0.1.0 | MIT | None (base) | Itself |
| PBP_bkt_grey_box_addon_v0.1.0 | `pbp.grey_box_addon` | 0.1.0 | MIT | Graybox parameter console | No (frontend/controlled) |
| pbp.primary_school_bridge_v1.1.0 | `pbp.primary_school_bridge` | 1.1.0 | MIT | Primary school curriculum standards·subject configuration | No |
| pbp.chart3d_v0.1.0 | `pbp.chart3d` | 0.1.0 | MIT | 3D chart table | **No (pure front-end)** |
| pbp.merit_funnel_v0.1.0 | `pbp.merit_funnel` | 0.1.0 | MIT | Merit Funnel | No (Controlled Write) |
| pbp.panther_paw_v0.1.0 | `pbp.panther_paw` | 0.1.0 | MIT | Panther-Paw acquisition station | Yes (OMR uses cv2) |
| pbp.eternal_sofia_v0.2.0 | `pbp.eternal_sofia` | 0.2.0 | MIT | Eternal-Sofia AI Assistant | Yes (local llama.cpp) |

> 8 Plugins under Sofia: `model_qwen35_2b`, `model_qwen3_17b`, `model_qwen3_vl_2b`, `model_qwen25_vl_3b`, `reader`, `office`, `eye_of_sleuth`, `wheel_switcher`. Plugin for bridging 7 subjects in primary schools: Chinese/Mathematics/English/Science/Art/STEAM/STEM. There are 3 channel Plugins under Panther-Paw: `omr_reader`, `vendor_excel`, `blind_grading`.

### 7C.2 🟩 Base: Portable Python runtime environment `pbp.python_runtime`

- **Function**: Offline back-up environment for blank machines (no Python, no network, whiteboard), built-in fixed baseline **Python 3.12.0 (amd64)** and precompiled wheel; Python sub-processes of Sofia/Panther-Paw can reuse it.
- **Safe Mode**: When the local Python is missing or not up to standard, it will automatically use the portable Python of this base to start. When the main program is running, there will be a subroutine that keeps communicating with it to **prevent it from being deleted during operation**.
- **Pre-test recognition**: After recognition, a bilingual note will be written on the card "🛡️ This official module provides reliable environmental protection for the main program. It is not hot-swappable. If you want to uninstall, please close the program completely first."
- **Operation and Maintenance Discipline**: Upgrade and copy together with the main program version; it is a **base not an addon**, does not appear in the ModuleAddons drop-down list, and cannot be checked/disabled. It is separate from the BKT kernel: the base provides the "Python interpreter" and the kernel (see 7C.10) provides the "BKT computation".

### 7C.3 Gray box enhancement `pbp.grey_box_addon` (for scientific research)

- **Entrance**: ModuleAddons Select "Grey-Box Console".
- **Usage**: Set a random seed (integer or "random") → drag the "Noise intensity α" slider → select `white_box` (white box, α=0, consistent with the freezing algorithm bit by bit) or `grey_box` → "Application parameters" → "Read current status" → "Run gray box calculation".
- **Three layers of controlled noise**: data layer (response flip ≤10%, missing manufacturing ≤5%), parameter layer (individual P(T) disturbance ≤±5%), output layer (probability noise σ≤0.08, level boundary blur ≤±3%), all scaled by α; Monte Carlo can be run (default 20 times) to give μ/σ/95% confidence intervals and stability conclusions.
- **Boundary**: Only inject noise at the periphery, without changing or including the BKT algorithm; **The same seed+input results can be reproduced**. Please keep your daily academic analysis in a white box.

### 7C.4 Primary school curriculum standard subject bridging `pbp.primary_school_bridge`

- **Entrance**: ModuleAddons Select "Primary School Curriculum Standards·Subject Configuration Subject Console".
- **Usage**: Use **Check Card** to check the subject (only subjects with the subject plug-in installed are displayed); the selected state will have a blue highlight box and refresh with the check; check the "five-level academic level distribution", "core literacy dimension", "snake-shaped mixed grouping (default 4 people)", etc. of the subject.
- **Fifth gear mapping**: P≥0.90 Firmly mastered / 0.75–0.90 Basic mastery / 0.50–0.75 Forming / 0.25–0.50 Initial contact / <0.25 Not established.
- **Linkage**: It does not recalculate BKT, but only performs "primary school context translation" after the BKT results are released; which subject is checked, Sofia will read the subject when generating the report and give subject/literacy targeted suggestions.

### 7C.5 3D chart table `pbp.chart3d` (pure front-end, does not rely on Python)

- **Entrance**: Select "3D Chart Studio" in ModuleAddons.
- **Usage**: Run BKT once on the main interface; select the graph type - **Scatter3D Scatter** (students × knowledge points × probability), **Bar3D Column** (knowledge points × students × probability, the upper limit of students can be set for more people), **Surface3D evolving surface** (knowledge points × time step × probability); drag the mouse to rotate, scroll wheel zoom, hover to see the value, and "reset perspective".
- **Four kinds of export**: **HTML (interactive vector, single file, offline double-click to open, rotatable/zoomable)**, **SVG (true vector, unlimited scaling of the paper)**, **PNG (1440×920 HD)**, **JSON (data matrix)**. The binning color matching is consistent with the main program (P≥0.80 green / 0.40–0.80 yellow / <0.40 red).

### 7C.6 Excellent Funnel `pbp.merit_funnel` (used when the questions and blocks do not completely correspond)

- **Entrance**: ModuleAddons Select "Merit-Funnel".
- **Core concept**: When a question does not test all blocks, it can be broken down according to **question → dimension**; (1) and (2) of subjective short-answer questions are called "dimensions"; **Only one block is attached to one dimension, and a big question can have up to 256 dimensions**; the dimension is an observation item in its block. Zero-modification kernel: Questions that have not been tested in a certain block will not enter the block sequence, neither filling in 0 by mistake nor relying on blanks.
- **Usage**: "⤓ Import master script" to read the current structure → "Add big topic / add dimension" and specify the blocks for each dimension → Generate two projections (teacher view vertically aligned / BKT view horizontally coherent) → Select mode:
- **Append**: retain existing chunks and recorded data, and append new dimensions as new items;
- **Overwrite Replace**: Clear the existing chunks and rebuild according to this volume (it will be confirmed twice and cannot be restored).
- Click "⤒ One-click import BKT", through controlled writing `window.PBPAddon.importToBkt`, do the capacity gate (1024/2048/2048) in the main program and then fall into the main control, and then record 0/1 normally.

### 7C.7 Panther-Paw Collection Station `pbp.panther_paw` (Answer Sheet/Grading)

- **Entrance**: Select "Panther-Paw Collection Station" in ModuleAddons; the "🔌 Collection Channel Sub-Panel" at the top can switch to OMR/Grading Excel/Electronic Grading Station.
- **Workflow (four blocks)**:
1. **① Student Roster**: Freely edit the student ID (letters + numbers, required last digits, or pure numbers). "Add student row" will automatically renew the number, or you can "Generate by quantity" → "Verify student ID".
2. **② Answer sheet template**: Click "Edit answer sheet template (independent window)" to configure five types of questions in the **independent window**: selection (single/multiple/indefinite items, the number of options is adjustable), fill in the blanks (the length of the horizontal line is adjustable), judgment (√/×, horizontal lines can be added), short answer (whole rectangle, illustrations can be dragged in the frame, no writing lines), writing (Chinese graph paper / English lined paper); each question has an adjustable score and **specifies the knowledge block it tests**; the subject name is in large letters at the top and can be edited. → "Generate/Print Answer Sheet".
3. **③ Manual input grid**: Click on the grid for objective questions and cycle through empty → 1 → 0; the grid for subjective questions (including judgment questions with horizontal lines) cannot be clicked and will be transferred to the teacher for marking.
4. **④ Normalized preview and export**: Export for use by the main program "Import Configuration Table".
- **QR code**: The **square student number QR code** (including student number + subject + time) is affixed to a fixed position on the answer sheet; OMR will automatically synchronize after scanning and accordingly find the questions and corresponding blocks in the snapshot to complete an effective judgment.
- **Division of grading work**: Objective questions are automatically judged by OMR; **Controversial selected questions are handed over to teachers for review**; screenshots of subjective questions (including judgment questions with horizontal lines) are sent to teachers for anonymous marking; you can also access the Excel exported by the school marking system (`vendor_excel` channel).
- **Depends**: OMR uses Python's cv2 (opencv) base, A3 and other large formats can be scanned in frames or with a supported soft-bottom scanner.

### 7C.8 Eternal-Sofia AI Assistant `pbp.eternal_sofia` v0.2.0 (offline reasoning)

- **Entrance**: Select "Eternal-Sofia AI Assistant" in ModuleAddons. The whole process is offline, the service only monitors `127.0.0.1:5010`, and student data does not leave the machine.
- **⓿ Running environment (Python three-level detection + GPU)**: When inference is not enabled, the real detection dependencies are automatically detected in the local Python 3.12 / 3.11 / Anaconda according to the requirements; the local machine does not meet the requirements → automatically links the portable Python 3.12 base and prompts "🛡️ Official portable Python 3.12 has been used"; inference is locked when both are unavailable (deterministic reports are not affected). In the GPU area, use `nvidia-smi` to detect the N card, check ⚡ = full-layer GPU offload, uncheck = CPU; if there is no N card, it will be gray-locked and CUDA initialization fails and it will automatically fall back to the CPU.
- **① Engine status / ② Model switching**: Each time **only the user clicks "Load Model" to load**; closing the H5 page will unload the model; you can click "■ Stop Service"/"Unload Model" in the engine status to release the port and video memory.
- **Report generation**: The level/weak list is generated by the deterministic rule layer (non-AI), and LLM only polishes the structured data into the teacher's tone; out-of-bounds output (evaluation of attitude/intelligence, fabricated data) is intercepted by `output_guard` and downgraded to a template as a whole.
- **💡 Thinking switch + verbatim flow**: Models that support thinking can be turned on and off with one click, internal reasoning is presented verbatim in the independent thinking panel, and formal answers pop up verbatim in the output box; the buttons of models that do not support thinking are grayed out. Hard verification only looks at the official output. If there is any violation, the streamed text will be cleared and replaced with a template. The original text will be entered into "View model original output".
- **Cross-module read-only linkage**: Read-only acquisition gray box (switch/α/MC conclusion), subject bridging (current subject/literacy), 2D/3D vector drawing results when generating reports (the main program translates graphics into plain text mapping tables, and plain text models can also "see pictures"; model cards that support vision are marked "👁 Recognizable visual drawing").
- **Other Plugins**: `reader` (import Word/Excel/PPT to extract the list and knowledge points), `office` (export Word/Excel/PPT), `wheel_switcher` (press the LLM/visual model to switch the required wheel, view the demand list, and complete it with one click, download order: official website → Tsinghua → Ali mirror).

### 7C.9 Detective Eye `pbp.llm.eye_of_sleuth` (Visual Grading Plugin under Sofia)

- **Entry**: Select `pbp.llm.eye_of_sleuth` from the Plugin drop-down menu at the top of the Sofia panel.
- **Complete steps**: ① Drop down and select the visual model (Qwen3-VL / Qwen2.5-VL, GGUF + mmproj is required, missing files are disabled) → "Load visual model" (about 1 minute for the first time); ② Fill in the expected question number (can be blank); ③ Upload **corrected paper** photos (multiple selections, automatic compression; **Upper right corner of thumbnail ✕ Single image can be deleted, and "Clear All" will prompt a second confirmation in Chinese and English**; deletion/clearing is disabled during recognition operation); ④ "Start recognition" background batch, you can switch tabs, pause/continue/stop/rerun only low confidence; ⑤ Preview error correction (low confidence mark red, dot grid cycle 0/1/empty); ⑥ ④Task output indicates the error of each picture; ⑦ ⑤The original output of the model can be expanded (including AI Generate warnings in Chinese and English for reference only).
- **Anti-fabrication**: The model first determines "whether the paper has been corrected" (must have an answer area + red check/red cross), and the teaching materials/PPT/question screenshots will **clearly return empty and prompt "No answer sheet/marks of correction detected"**, and will not give random scores; the question numbers (1/2 vs Q1/Q2) will be automatically normalized and aligned according to position, and questions will no longer be lost silently.
- **End**: "Confirm and export BKT record" generates JSON/CSV; you can click "Uninstall Model" to release resources (5010 port measured release).
- **Applicable boundaries**: daily classes, lower grades, subjective questions; **Formal exams, objective questions are given priority Panther-Paw OMR**.

### 7C.10 Independent BKT kernel `panther-bkt-core/` (v2.4.2 kernel independent, non-addon)

- **Position**: An independent kernel folder at the same level as exe, **not an addon, does not enter module management, and does not support hot swapping**; contains `bkt_core.py` (frozen algorithm, zero changes), `bkt_core_server.py` (HTTP service, port 5001), `core_cli.py` (CLI Entry), `registry.py`, `manifest.json` (`kind=pbp.kernel_core`), `LICENSE-CORE.md`.
- **Relationship with the client**: The client only adjusts the kernel through local HTTP, without import, copying, or different processes; Pre-test identifies the kernel type and version in a single column, **If there is no kernel, it will report "⛔ No kernel is loaded" and exit (open source version)**.
- **CLI (Open Source Edition)**: `pantherbktcore --version / info / run --input X.json --output Y.json / serve`. Closed source - E version kernel is merged into exe, `bktcommand.available` returns False, does not expose the location/does not accept commands to start.

### 7C.11 Module Troubleshooting Quick Check

| Phenomenon | Most likely causes | Treatment |
|---|---|---|
| Pre-test mark the module as 🌐 Community | One of the three conditions is missing (not whitelisted / signature does not match / official≠true) | Check the manifest's id, official signature, official=true; subject to `plugin_scanner.run_full_check` |
| Environment self-inspection/Pre-test cannot see the module | The folder is missing manifest.json, at the wrong level, and the version is incompatible | Place it at the same level as `addons/` or `bkt_app/`; confirm that it contains manifest; see Pre-test unknown file prompts |
| There is no module in the ModuleAddons drop-down | The module is not enabled, or there is no panel UI (such as base/model declaration/pure library plug-in) | Enable it in the module management first; the base/model class does not have an independent panel |
| Clicked to load but no response/cannot get up | Missing GGUF/mmproj, Python dependency, wheel instruction set does not match | Check the engine status log; use wheel_switcher to complete; no N card, do not check GPU |
| After adding the module, other modules will not be recognized | Plug-in topology/cyclic dependency, manifest resolution failure | Pre-test will list the circular dependency chain and disable the entire chain; remove the problematic module first |
| There is no content in linkage | The linked function is not running/has no data (such as BKT is not running, subjects are not selected, and gray boxes are not opened) | Linkage "write only when data is available, never make it up", run the corresponding function first and then generate the report |
| Unknown file warning | The new file is not registered in the whitelist, or the build product is misplaced | The main program file in `plugin_scanner.APP_CORE_FILES/APP_CORE_DIRS`; build/dist/*.spec/*.bak/*.log has been automatically exempted |

---

## Chapter 7·Supplement D, v2.4.3 Interaction Enhancement Manual (Undo/Redo · Office Shortcut Keys · Excel-style Grid)

> Applicable: v2.4.3 onwards. All are enhanced for the front-end interaction layer, **the BKT kernel will not be changed, and no new file IO will be added**; if there is a problem, check this layer first, and do not touch `bkt_core.py`.

### Supplement D.1 Undo / Redo (Undo / Redo)

- **How to use**: `Ctrl+Z` undo the previous step, `Ctrl+Y` redo; the `undoBtn` (↶) / `redoBtn` (↷) buttons above the grid have the same effect; the button is grayed out = no undo/redo.
- **Principle (Python perspective)**: Memory maintenance undo / redo two stacks. Before executing the operation that will change the data, push the current complete data snapshot into the undo stack; undo = pop up the top snapshot of the stack and restore it as a whole (reuse the ready-made `buildSnapshot` / `applySnapshot`).
- **Boundary**: Pure memory, cleared when refreshing the page; **Does not write to disk, does not touch the kernel**; Actions such as running calculations and rendering charts that do not change data are not pushed onto the stack.

### Supplement D.2 Office style shortcut keys

| Shortcut keys | Function | Remarks |
|---|---|---|
| `Ctrl+S` | Pull up the configuration table "System Save Window" (json/csv, you can change the location/file name) | Do not drop directly Downloads |
| `Ctrl+C` / `Ctrl+X` / `Ctrl+V` | Copy/cut/paste selection | Access internal clipboard |
| `Ctrl+A` | Select all cells on the current page | The first edition is limited to the current page |
| `Ctrl+D` | Fill down | |
| `Ctrl+Alt+R` | Fill to the right | The browser occupies `Ctrl+R`, so add Alt |
| `Ctrl+G` | Jump specification (x,y) | |
| `Ctrl+F` | Search | |
| `Alt+=` | Statistics for the constituency | |
| Arrow keys / `Enter` / `Tab` | Move the active frame (Shift=box selection, Ctrl=jump edge) | |
| `0` / `1` / `空格` | Write value; `Delete`/`Backspace` Clear | |
| `Esc` | Cancel selection and return to single cell | |

> **Unblockable browser/system reserved keys (non-bug)**: `Ctrl+W/N/T`, `Ctrl+Shift+N/T`, `Alt+F4`, `F5`/`Ctrl+R`, `F12`, `Ctrl+J`, `Ctrl+1~8`, web pages have no right to intercept.

### Supplement D.3 Excel-style grid editing

- **Active grid + selection**: A highlighted active grid (keyboard focus), which can be dragged out or expanded into a rectangular selection using Shift+arrow keys.
- **Coordinate diameter (x,y)**: `x`=item/column, `y`=student row; **internal 0-based, interface 1-based**, with student number.
- **Two kinds of input coexist**: The mouse "click cycle 0→1→empty" is retained; the keyboard can input directly.
- **Paste-proof**: The first version of the selection is **limited to the current page**; when the pasting capacity exceeds **it will not be automatically expanded**, only the part that can be put down will be prompted and pasted to avoid bursting the page.
- **Internal Clipboard**: Copy/cut is only temporarily stored as structured data within the page, the system clipboard is not read, and the file is not touched.

### Add D.4 ModuleAddons timing fix

- **Phenomena (before repair)**: Clicking ModuleAddons immediately after startup displays "—No available module panel—", and it will be normal if you switch it out and then switch it back.
- **Root cause**: The panel pull-down is only pulled once during initialization. At that time, the backend addon scan was not completed and returned empty.
- **Fix**: After the module list is loaded successfully (the back-end scan must be ready), the panel drop-down will be automatically reloaded again without interrupting the open panel.

### Supplement D.5 Pre-test / Base recognition repair

- **Base directory name compatibility**: `envprobe` In addition to the exact name, a new **prefix matching** is added, which can identify `PBP_Python_module_addon_v0.1.0` with version suffix; and **only the directory** containing `manifest.json` is judged as a candidate (foolproof), and the internal directory and the parent directory are double searched.
- **New manifest field adaptation**: Version reads `addon_version` (the old `module_version` is the bottom), the portable Python directory reads `python.embed_dir` (the old `python_dir` is the bottom); version contract `0.0.3`→`0.1.0`.
- **Official Identification**: Base `official:true` and contract match → Pre-test card correctly labeled ⭐Official / ⭐Official.
- **Dynamic plug-in check version**: `app_version` of pretest plug-in self-check is changed to **dynamically read `APP_VERSION`** from app.py text, no longer hard-coded.
- **Kernel version synchronization**: The built-in kernel `manifest.json` / `registry.py` / `bkt_core_server.py` version number is unified to 2.4.3, eliminating selftest "kernel version inconsistent" fatal error.
- **Actual measurement**: The structure self-inspection passed, and the base `ok=true/official=true/ver=0.1.0` and plug-in `overall_ok=true` have no errors.

---

## Chapter 8 Operation, Maintenance and Fault Location

> Principle: **Locate the module according to the phenomenon and do not mess with the files**. The "don't touch" documents in the table below are all high-risk areas with clear evidence.

### 8.1 Cheat Sheet by Phenomenon

| Phenomenon | High probability problem module | Suggested actions | Which files should not be touched |
|---|---|---|---|
| **Python backend error** (startup failure/interface 500) | `pretest.py` interception (missing library/Python version) → or `app.py` routing exception | Look at the black window or self-check page to report an error; if there is a missing dependency, just `pip install flask numpy`; if the interface error is reported, check the returned `trace` field | Do not move `bkt_core.py` (algorithm area) |
| **BKT calculation results are abnormal** (probability is outrageous/level disorder) | Input data or configuration import problem (`config_io.py` verification / `state.py` default value); **The algorithm itself is almost impossible to be wrong** (version 16+ frozen) | Check whether the front-end 0/1 data has been mistakenly modified and whether the imported configuration conforms to the schema; use "Reset" to restore the default | Do not change the EM/recursion of `bkt_core.py` |
| **Web page cannot be opened** | Port 5000 is occupied / Python is not installed / static files are missing | `tasklist` Check the occupied process; confirm that Python 3.12 is installed; selftest will prompt for missing static files | Do not move `static/d3.min.js` (third-party library) |
| **Chart drawing failed** (white screen/no picture/error report) | `d3charts.js` or `d3.min.js` is missing/modified; the chart configuration refers to the deleted module/group | Click "⟳ Force refresh" first; check `D3Charts.buildSpec` and other marks in `FRONTEND_MARKERS` | **`d3charts.js`/`app.js` is JS, please change as little as possible** |
| **Click the chart to have no detailed floating layer** | `d3charts.js` Click interaction (`addHitColumns`/`bindBackdropClear`/`_pin`) is broken; the browser is too old | Make sure you are on the chart tab and the chart has been rendered; change to Edge/Chrome new version | Do not move the `d3charts.js` interaction section |
| **Export PNG/SVG/PDF exception** | `vexport.js` (`serialize`/`svgToPdfBlob`/`svgToPngBlob`); Disable downloading in the browser | Try changing browsers; Make sure you are in the chart tab and have been rendered; **The PDF Chinese character "·" is a known limitation, not a bug**, use Chinese SVG/PNG | Do not move `vexport.js` |
| **Permission pop-up window pops up repeatedly** | Browser localStorage is cleaned + server `.license_accepted` file is missing | Click "Enter System" again to agree; or delete/rebuild `.license_accepted` (app.py in the same directory) | Do not touch `license.js` logic |
| **pretest countdown ends but does not start** | `pretest.py` heartbeat/abort mechanism | Confirm that there are no fatal errors in the self-test page; if the page has been closed early, rerun `run.bat` | Do not change `pretest.py` release logic |

| Environment self-check prompts "Python version has not been officially baseline tested" | envprobe / base module detection | Install Python 3.12.x (amd64) or confirm 🟩The base module (portable Python) is in `module-addons/`; **Do not** change the envprobe relaxed version |
| The front-end calculation results are inconsistent with the back-end (theoretically this will not happen) | bkt-core.js / bkt_core.py have been modified | Rerun regression toolkit No. 19 dual-engine consistency test; both files belong to the frozen area |
| **An 🟢extension module in the module management panel is missing/loading failed** | `plugin_loader.py` dependency or version verification has not passed | Look at the startup log: mostly missing plug-in, version range mismatch, `manifest.plugin_type`/`module_category` missing or wrong; fill in `plugin-libraries/` according to the log or repair the manifest; **Do not** relax the loader verification for this purpose |
| **I want to disable an extension module but am blocked by a pop-up window** | The module is being depended on by other enabled extensions | Follow the pop-up window prompts, first close the "modules that depend on it", and then come back to disable this module (see 7B.5) |
| **🟩The base module check box is gray and cannot be clicked** | Normal phenomenon, not a fault | Forced binding when the base is started, always enabled, cannot be disabled/cannot be hot-swapped (see 7B.3) |
| **The expansion module switch status has changed after restarting** | `module_states.json` has not been read/damaged | Normally it should be "how to turn it off last time, how to turn it off this time"; if it is reset to fully enabled, check whether `module_states.json` is damaged (the damage will be automatically backed up to `.bak` and fall back to the default) |
| **The newly installed module panel does not appear** | Wrong directory / missing manifest | The module is placed in `module-addons/` (internal or at the same level), and the plug-in is placed in `plugin-libraries/`; confirm that it contains legal `manifest.json` (v2.2.0 requires `plugin_type`); restart the program to let the loader scan again |
| **plug-in loading error (the dependent module cannot be started)** | plug-in declares `dependencies` / back-references the module / version mismatch | plug-in is prohibited from having dependencies and importing any module-addon; check its manifest to remove `dependencies` and correct the version range |

### 8.2 Checking order (from outside to inside)

1. **Look at the pretest self-test page first**: Missing files, syntax errors, missing interfaces, and missing front-end tags will all be listed - the first diagnosis.
2. **Look at the black window/browser console again**: Python side exceptions are returned as `{ok:false, trace:...}`; for front-end exceptions, check the browser F12 console (D3 errors usually come from `d3charts.js`).
3. **Minimal Reproduction**: Click "Reset" to restore the default data and run again; if the default data is normal, the problem lies in the configuration input/imported by the user.
4. **Consider moving files last**: Prioritize moving peripherals (configuration/front-end style/README), and read the red line in Chapter 10 before moving the core.

### 8.3 Version and Backup Discipline

- The release follows the directory convention: `bkt_app_v<N>\bkt_app\` (v120 uses `v120\`, and v121 onwards restores the `bkt_app\` subdirectory).
- Changed version number position (v1.3.0 current situation): `app.py` `APP_VERSION`, `config_io.py` `__version__`, `registry.py`/`state.py`/`resmon.py`/`selftest.py`/`cache.py` `__version__` (all six places are synchronized since v1.2.4, new in v1.3.0 cache.py is the seventh, historical split defect has been fixed in 9.7).
- Semantic version mapping: v100=v1.0.0, v110=v1.1.0, v111=v1.1.1, v112=v1.1.2, v120=v1.2.0, v121=v1.2.1, v122=v1. 2.2, v123=v1.2.3, v124=v1.2.4, v125=v1.2.5, v130=v1.3.0, v131=v1.3.1, v132=v1.3.2, v133=v1.3.3.

---

## Chapter 9 Regression Verification System

### 9.1 Level 3 self-test

| Hierarchy | Tools | Timing | Coverage |
|---|---|---|---|
| Structural self-test | `selftest.py` (AST) | pretest is executed first at startup | Complete files/grammar/layered purity/interface registration/front-end tags |
| Environment self-check | `pretest.py` | Every startup | Python version/dependency/HTML5/heartbeat release |
| Behavioral Regression | Regression Toolkit (579 items) | Pre-release | Python assertions + jsdom page-level assertions |

### 9.2 Regression Tool Kit (PolarBluePanther_BKT_RegressionKit, v2.0.0 actual test **630 items, 0 failures**)

- **Layering**: Tier A (zero dependency) 205 items + Tier B (requires jsdom) 374 items = **579 assertions**; v1.3.3 source code measured baseline **0 failures**.
- **Run Mode**:

```cmd
:: Tier A（无 jsdom 依赖）
cd PolarBluePanther_BKT_RegressionKit
py -3.12 run_tests.py --src C:\path\to\bkt_app_v133\bkt_app

:: Tier B（需在工具包目录执行 npm install jsdom）
set PBP_EXPECT_VER=1.3.1
py -3.12 run_tests.py --src C:\path\to\bkt_app_v133\bkt_app
```

- **Version Assertion**: Toolkit expects 1.3.1 by default (02/03 test file defaults are synced), override with environment variable `PBP_EXPECT_VER=<旧版本>` when validating older versions.
- **Coverage**: Python side (structural self-check/grades round trip/privacy gate/follow_warn/pretest exit code/**cache interface 05_cache_interfaces.py: rolling backup/bad data interception/traversal denial/same name protection**) + JS side (chart interaction/grid hover/UI language/animation/sorting/export popup/true vector assertion/PDF font channel/**cache UI 16_cache_ui.js: Configuration area/pop-up window/function definition/i18n pair/style/v1.3.1 Fix assertion** + **17_cache_fix_behavior.js: v1.3.1/v1.3.2 Fix behavioral regression**).
- **Design points**: Assert the real module of the direct connection project (not mock); pretest behavioral level end-to-end (real port test exit code); PDF test asserts "no /Image XObject" to prevent bitmap impersonation; the product falls into `_out/` and does not pollute the source code.
- **Toolkit has fixed defects (2026-09-16)**: ① `vendor/minidom.js` is incompatible with Node≥21 and has been fixed; ② `run_tests.py` crash false alarms have been added to the count of `norm_fail()`; ③ README environment prerequisites have been clarified.
- **v1.3.0 toolkit synchronization**: `10_ui_shell_language.js`'s license countdown assertion has been synchronized to 10 seconds (v1.2.5 requirement change, not a bug); new `tests/py/05_cache_interfaces.py` and `tests/js/16_cache_ui.js` are added.
- **v1.3.1 toolkit synchronization**: `16_cache_ui.js` extended 10 fix assertions (60→70); added `tests/js/17_cache_fix_behavior.js` (21 items, covering four fixes: manual saving of real results/system save window json·csv limit and cancellation semantics/confirmation and cancellation of dual paths/expand and collapse bidirectional switching); default version assertion 1.3.0 → 1.3.1. \n- **v1.3.3 toolkit synchronization**: `16_cache_ui.js` extends 2 items (85 items: the collapsed object is `.cache-item` instead of `.cache-item-btns`, style assertion `.cache-item.collapsed`); `17_cache_fix_behavior.js` ④ section is changed to the entire hidden behavior (18 items); the default version asserts 1.3.2 → 1.3.3. \n- **v1.3.2 toolkit synchronization**: `16_cache_ui.js` rewritten to 83 items (remove export file list/item button assertion, add unified expand/collapse button assertion, export file related i18n key deleted assertion); `17_cache_fix_behavior.js` ④ section is changed to unified expand/collapse behavior verification (19 items); default version assertion 1.3.1 → 1.3.2.

---

## Chapter 10 Architecture Red Lines and Extension Specifications

### 10.0 V2.0.0 algorithm engine red line (must read for maintainers)

1. **Unregistered algorithms are prohibited from scheduling**: The algorithm must be registered in KTR through `kt-algorithms.js` before being scheduled by `KTS.dispatch`; the upper-layer UI/business logic is prohibited from directly calling the bkt-core.js underlying function.
2. **The front end is prohibited from directly modifying the internal state of BKT**: The internal state of the algorithm is completely privatized, and the global is not mounted; bkt-core.js is a pure function module (no global variable state, no DOM touch).
3. **Do not be silent if verification fails**: KTV will uniformly throw `KT_VALIDATION_*` standardized error code, front-end friendly pop-up window; silent error reporting and pollution of calculation results are prohibited.
4. **Python strict baseline**: Only 3.12.x+amd64 native Python or module-addons trusted modules are allowed to participate in calculations; **Non-standard versions are prohibited** (rejecting loose compatibility).
5. **Sandbox does not touch UI/files**: WebWorker sandbox only calculates; only transfers standardized pure data (forbidden functions/DOM/circular references).
6. **Module version contract**: module-addons must upgrade manifest `module_version` every time it is updated; portable Python does not change PATH or write the registry.
7. **Dual-engine consistency**: bkt_core.py / bkt-core.js are both frozen areas (8.2/10.1 red line); to change either side, you must rerun the No. 19 dual-engine consistency test (diff=0).

### 10.1 Three iron rules (registry.py file header)

1. The external interface must be registered in the registry, and naked calls from the upper layer to the underlying global functions are prohibited;
2. The calculation function registered into the table must be a **pure function** - input all parameters, output all depends on `return`, and never read or write global status;
3. Global variable state** only exists in `state.py`**, and **deep copy** will always be returned to the outside world.

### 10.2 Eighteen red lines (summary)

| # | red line |
|---|---|
| 1 | **Modification of `bkt_core.py` algorithm logic is prohibited** (fit_skill/predict_skill/prob_to_grade/run_bkt and four-parameter semantics) |
| 2 | Disable new module-level variable globals in bkt_core (selftest `_check_purity` AST interception) |
| 3 | Prohibit import/read and write state.py global in bkt_core (default data is passed in by the caller) |
| 4 | It is forbidden for the upper layer to adjust the underlying function naked, the only legal one is: `REG.call("接口名", ...)` |
| 5 | Repeated registration of interfaces with the same name is prohibited (registry throws ValueError) |
| 6 | The front end is prohibited from directly modifying the internal state of BKT (only HTTP API; resource data only enters DOM) |
| 7 | The global state can only be held by state.py (the default is always `state.defaults` deep copy) |
| 8 | Reverse state modification through snapshot is prohibited (`_ReadOnlyView` throws TypeError) |
| 9 | It is prohibited to write hardware/resource monitoring data to the configuration table or export file (privacy gate forces exclusion) |
| 10 | pretest is not allowed (exit code ≠0) prohibits starting the main program |
| 11 | Disable bypassing the selftest structure self-test |
| 12 | Change the front end (app.js/d3charts.js/vexport.js) with extreme caution. After the change, you must manually verify the four pop-up windows/dual labels/charts/click floating layer/three format export |
| 13 | The new chart type must be in the spec middle layer in d3charts.js, and app.js is prohibited from directly spelling SVG |
| 14 | The export function must be sanitized by VExport and prepareForExport |
| 15 | New interface/front-end files must be updated simultaneously with selftest's REQUIRED_INTERFACES/STATIC_FILES/FRONTEND_MARKERS |
| 16 | If there is any inconsistency between the document and the code, the code shall prevail |
| 17 | `cache/` Snapshots are only for crash/power outage recovery, **manual editing is prohibited**; all official archives will be taken `exports/` export |
| 18 | Added cache/exports, the relevant file name must pass the whitelist regularity (path traversal/illegal characters/coverage with the same name will be rejected) |

### 10.3 Extended development specifications

1. **New functions are given priority in peripheral modules** (app.py routing, config_io configuration fields, front-end or new independent peripheral modules). Do not touch the existing algorithm functions of bkt_core.
2. **If the computing power must be expanded**: **Add** a new `@register` pure function (such as `bkt.new_feature`) to bkt_core, which inputs all parameters, outputs by return, and does not hold global status.
3. **New interface** is registered with `@register("前缀.名字", layer=..., desc=...)` (layer reference core/state/io/monitor/cache), and selftest is updated synchronously.
4. **Configuration field expansion**: Export (build_config_json) and parsing (parse_config_json) must be modified in pairs; new fields must be given default values; field names must not hit the privacy gate (including cpu/gpu/memory/platform/serial).
5. **New copy**: The front-end i18n.js and the back-end i18n.py are maintained separately, and the Chinese and English keys must be paired.
6. Run verification: `py -3.12 selftest.py` (exit code 0 = passed) → Regression Toolkit item 579.

---

## Chapter 11 Version History and Evolution

### 11.1 Six-stage iteration main line

| Stage | Version | Main Line | Key Outputs |
|---|---|---|---|
| ① Evaluation expansion | v2→v6 | From "can count" to "can evaluate" | Personal/group statistics → Configuration persistence → JSON configuration → Three-level warning + chart |
| ② Engineering | v7→v9 | From "can be used" to "can be released" | Front-end reference repair → full stack Chinese and English i18n + license + launcher → pre-start self-test pretest |
| ③ Experience polishing | v10→v13 | Bug fixes + charts added | License acceptance mechanism → Click penetration/animation repair → rank student sorting bar chart |
| ④ **Architecture Infrastructure** | **v100 (v1.0.0)** | Reconstruction layering | Registry + State Isolation + Resource Monitoring + Structural Self-Check + Privacy Gate |
| ⑤ Configuration refinement | v110→v112 | Threshold refinement + export enhancement | Global grades → Chart-by-chart grades → follow_warn linkage |
| ⑥ Vector graphics | v120→v123 | Engine replacement + true vector + interaction + final version | Chart.js→D3, rendering layout/PDF accuracy, one-click interaction/export purification, PDF beta statement |
| ⑦ **License Agreement Update** | **v124 (v1.2.4)** | Compliance completion + version unification | Chinese and English bilingual hierarchical open source license agreement (CC BY-NC-SA/MIT/Third Party Statement + 4 terms + link + bilingual check box); six module version numbers are unified 1.2.4 |
| ⑧ **License Agreement Revision** | **v125 (v1.2.5)** | Fixed 4 points of user feedback | ① The agreement text is displayed in Chinese and English bilingual **on the same screen** (no longer follows language switching); ② Fixed number duplication ("1.1."→"1."); ③ Check countdown 5 seconds→**10 seconds**; ④ Agreement link is divided into two lines |
| ⑨ **Snapshot cache/crash recovery/export management** | **v130 (v1.3.0)** | Added `cache.py` (9 interfaces); event-driven anti-shake 300ms snapshot + idle 60s backup (can be turned off); latest overwrite + millisecond timestamp rolling backup 15 (self-verification of bad data not falling to disk, path traversal/illegal name interception); crash prevention is enabled by default (sendBeacon is uninstalled and saved, abnormal exit secondary boot pop-up recovery prompt); the exported configuration table supports JSON (new version v3) / CSV (old version v1) dual format and archived to `exports/` (list browsing/rename); the UI is separated by a dotted line below the configuration area; a new cache test is added to the regression toolkit (all 536 items passed) |
| ⑩ **v1.3.0 four bug fixes** | **v131 (v1.3.1)** | ① `saveSnapshotDebounced` is missing `return` → Manual saving will always report undefined as "unknown error" (actually saved), add `return await saveSnapshotInner(false)`; ② The exported configuration table will no longer directly drop into Downloads - Prioritize the **System Save Dialog** (File System Access) API: optional location/rename, only json/csv, cancellation does not count as failure, downgrade the original download when not supported), still archive `exports/`; ③ Confirmation pop-up window is answered by `setTimeout(0)`, resulting in Promise constant false → Clear cache/restore snapshot "Confirmed but not executed", changed to `showConfirm` Added `onCancel` callback (cancel button/point mask all take the cancellation path, new `cancelConfirm()`); ④ The snapshot backup entry lacks a collapse button → Add an expand/collapse button (default latest expansion, backup collapse). Regression Toolkit 536 → **567 items 0 failed** (new behavioral regression no. 17) |
| ⑪ **Iteration v1.3.1 two items** | **v132 (v1.3.2)** | ① Export the system save dialog box → **Delete the "Export file" button, export file list and rename control** (retain the export configuration table/import configuration table; the backend exports_list/exports_rename interface and archive are retained); ② The snapshot list no longer has separate buttons for each item → changed to **Unified" Expand all / "Collapse all" button ** (one click to collapse all, and then press to expand all, expand all by default), delete `toggleCacheItem`/`.cache-toggle`. Regression Toolkit 567 → **578 items 0 failed** |
| ⑫ **Collapse semantic correction** | **v133 (v1.3.3)** | "Collapse all" semantic correction: **Collapse = the entire snapshot (including name/label/icon/operation button) is all collapsed and hidden** (`.cache-item-btns` → `.cache-item`, style `.cache-item.collapsed{display:none}`); "Expand all" restores the display of all entries. Regression Toolkit 578 → **579 items 0 failed** |

### 11.2 v1.2.4 change details (compare to v1.2.3)

| Documentation | Changes |
|---|---|
| `static/index.html` | Rewrite the license pop-up window structure: title/subtitle/description/layered authorization 3 items/terms of use 4 items/agreement link/bilingual check box |
| `static/i18n.js` | zh/en Two dictionary permission keys are completely rewritten (20 keys aligned); the check box is static bilingual two lines |
| `static/style.css` | Added `.lic-agree-txt` two-line arrangement style |
| `app.py` / `config_io.py` | Version number 1.2.3 → 1.2.4 |
| `registry.py` / `state.py` / `resmon.py` / `selftest.py` | Version number 1.1.0 → 1.2.4 (**Fix historical version number split defect 9.7**) |

**Verification conclusion**: v1.2.4 full regression **448 items 0 failed**; `bkt_core.py` hash is exactly the same as v1.2.3 (algorithm freeze continuation); 25 items of selftest structure self-test passed; 26 items of permission pop-up jsdom rendering verification passed (Chinese-English switching/bilingual check box/no untranslated keys).

### 11.3 v1.2.5 change details (compare to v1.2.4)

| Documentation | Changes |
|---|---|
| `static/index.html` | Licensing pop-up text **Static bilingual Chinese and English on the same screen** (each clause has two lines of Chinese and English side by side, go to `data-i18n` to switch languages); remove the copywriting handwritten number (the number is only generated once by `<ol>`); split the agreement link into two lines (one line each for CC BY-NC-SA / MIT) |
| `static/i18n.js` | The protocol text keys (lic_title/lic_sub/lic_intro/lic_ml*/lic_c*/lic_link/lic_agree, etc. 20) are removed with the staticization; the interface copy keys (lic_wait/lic_enter/lic_refuse/lic_refused_*) are retained |
| `static/style.css` | Added `.lic-zh`/`.lic-en` Chinese and English line styles, title/subtitle bilingual subline style, `.lic-link` line break style; gradient style moved to `.lic-sub span` |
| `static/license.js` | `COUNTDOWN = 5` → `10` (10 seconds countdown from v1.2.5) |
| `app.py` / `config_io.py` / `registry.py` / `state.py` / `resmon.py` / `selftest.py` | Version number 1.2.4 → 1.2.5 (six synchronizations) |

**Verification conclusion**: v1.2.5 full regression **448 items 0 failed** (including license countdown assertion synchronized to 10 seconds); 25 items of selftest structure self-test passed; **22 items passed** of permission pop-up jsdom rendering verification** (bilingual same screen/unique number/link two lines/countdown 10/language switching/dictionary cleaning); `bkt_core.py` hash and v1.2.4 Completely consistent (algorithm freeze continuation).

### 11.4 v1.3.0 change details (compare to v1.2.5)

| Documentation | Changes |
|---|---|
| `cache.py` | **New module** (9 interfaces, layer="cache"): `cache.save` (latest overwrite + millisecond timestamp rolling backup 15 copies + self-verification bad data will not be dropped), `cache.list`, `cache.preview`, `cache.clear`, `cache.status`, `cache.mark_clean`, `cache.export_save` (archive exports/), `cache.exports_list`, `cache.exports_rename` (whitelist/traversal protection) |
| `app.py` | Version number 1.2.5 → 1.3.0; `REG.autoload` adds cache layer; `cac.init(BASE_DIR)`; `/api/export_config` supports `?fmt=json\|csv` + archive exports/; adds 8 routes (cache_save/cache_list/cache_preview/cache_clear/cache_status/cache_mark_clean/exports_list/exports_rename), total number of routes 12 → 20 |
| `selftest.py` | Version number 1.3.0; `PY_CORE` plus cache.py (8); `REQUIRED_INTERFACES` plus 9 cache.* (19 in total); app.js front-end mark plus `markDirty`/`restoreSnapshot`/`refreshCacheList`/`refreshExportsList` (total 12); `_check_registry` trigger module plus cache |
| `static/index.html` | Configuration area rewrite: export format drop-down (JSON new version v3 / CSV old version v1), export file list (`#exportsPanel`), dotted line separation `.cache-divider`, snapshot cache area (anti-crash/idle pocket switch, save now/clear/refresh button, `#cacheList`); add crash recovery pop-up window `#crashMask` and snapshot preview pop-up window `#cachePreviewMask` |
| `static/app.js` | Version 79KB→92KB: Added `markDirty` (change capture delegate + explicit triggering of key functions, anti-shake 300ms), `saveSnapshotInner` (POST /api/cache_save), 60s idle recovery, `pagehide` sendBeacon anti-crash, startup `initCacheSystem` Crash detection, `refreshCacheList`/`previewSnapshot`/`restoreSnapshot`/`clearCache`, `toggleExports`/`refreshExportsList`/`renameExport`; `exportConfig` supports format selection + archive refresh |
| `static/i18n.js` | zh/en Add ~38 new keys each (export format/export file management/snapshot cache/crash prompt/preview recovery, etc.) |
| `static/style.css` | New styles such as `.cfg-fmt`/`.cache-divider` (dashed line)/`.cache-panel`/`.cache-list`/`.cache-item`/`.cache-tag`/`.cache-preview-tbl` are added, and the interactive animation follows the cubic-bezier transition |
| `cache/`, `exports/` | Add a new runtime directory (start automatic creation) |
| Version number | `cache.py` `__version__` 1.3.0; six locations are simultaneously expanded to seven locations (app/config_io/registry/state/resmon/selftest/cache) |

**Verification conclusion**: v1.3.0 fully returned **536 items with 0 failures** (original 448 + new `tests/py/05_cache_interfaces.py` 28 items + `tests/js/16_cache_ui.js` 60 items); the cache interface Flask test client passed all actual tests (including rolling backup/bad data interception/path crossing rejection/same name coverage protection); selftest structure self-test passed; jsdom rendering verification 60 Entry passes; `bkt_core.py` hash is exactly the same as v1.2.5 (algorithm freeze continuation).

### 11.5 v1.3.1 change details (compare to v1.3.0)

| Documentation | Changes |
|---|---|
| `static/app.js` | **Four bug fixes**: ① `saveSnapshotDebounced` add `return await saveSnapshotInner(false)` (manual saving no longer reports "unknown error"); ② `exportConfig` takes precedence over `_saveViaPicker()` (`window.showSaveFilePicker` system save dialog box, suggestedName + type restriction json/csv, `AbortError` cancellation is considered processed, and downgraded when not supported `a[download]`); ③ Reconstruct the confirmation pop-up window mechanism - `showConfirm` adds a fifth parameter `onCancel`, adds `cancelConfirm()` (cancel button and point mask follow the same cancellation path), removes `setTimeout(res(false),0)` rush, `clearCache`/`restoreSnapshot` passes onCancel; ④ Adds expand/collapse button to snapshot list `.cache-toggle` (default latest expansion, backup collapse) + `toggleCacheItem()` |
| `static/index.html` | Secondary confirmation pop-up window: remove the mask inline `onclick="hideConfirm()"` (change to JS listening to trigger the cancellation path); change the cancel button `onclick` to `cancelConfirm()` |
| `static/style.css` | Added `.cache-toggle` (expand/collapse button style and hover) and `.cache-item-btns.collapsed` (hidden action button in collapsed state) |
| Version number | Seven places `__version__`/`APP_VERSION` 1.3.0 → 1.3.1 (app/config_io/registry/state/resmon/selftest/cache) |
| Regression toolkit | `tests/js/16_cache_ui.js` extends 10 items v1.3.1 to fix assertions (60→70); adds `tests/js/17_cache_fix_behavior.js` (21 behavioral regression items: save real results/system save window/confirm and cancel path/expand and collapse); default version assertions 1.3.0 → 1.3.1 |

**Verification conclusion**: v1.3.1 full regression **567 items 0 failed** (536 + No. 16 extension 10 + No. 17 new 21); selftest structure self-test passed; jsdom behavior verification 21/21 passed (① Manual saving to get the real results ② Exporting the system save window and canceling does not count as a failure ③ Real clearing after confirmation, canceling will not be executed ④ Expand/collapse bidirectional switching); `bkt_core.py` hash is exactly the same as v1.3.0 (algorithm freeze continuation).

### 11.6 v1.3.2 change details (compare to v1.3.1)

| Documentation | Changes |
|---|---|
| `static/index.html` | **Delete the "🗂 Export file" button and `#exportsPanel`/`#exportsList`** (the exported system save dialog box); **Add a unified button row in the snapshot area**: `⇅ 全部展开` (`expandAllSnapshots()`) + `⇵ 全部收起` (`collapseAllSnapshots()`) |
| `static/app.js` | **Delete** `toggleExports()`/`refreshExportsList()`/`renameExport()` and `refreshExportsList()` two calls (after exportConfig archiving prompt, when initCacheSystem starts); **Delete** `toggleCacheItem()` and item-by-item `.cache-toggle` rendering (snapshots are all expanded by default); **New** `expandAllSnapshots()`/`collapseAllSnapshots()` (traverse `#cacheList .cache-item-btns` to add and delete `collapsed` classes) |
| `static/i18n.js` | **Delete** 7 keys related to the export file (zh/en paired: cfg_exports_btn/cfg_exports_title/exports_empty/exports_rename/exports_rename_prompt/exports_renamed/exports_rename_fail); **New** cache_expand_all/cache_collapse_all (zh/en paired) |
| `static/style.css` | **Delete** `.cache-toggle` (item-by-item button style); **Retain** `.cache-item-btns.collapsed` (uniformly collapse and still use the folding class) |
| `selftest.py` | `FRONTEND_MARKERS["app.js"]`:`refreshExportsList` → `expandAllSnapshots`/`collapseAllSnapshots` (still 12 marks) |
| Version number | Seven places `__version__`/`APP_VERSION` 1.3.1 → 1.3.2 (app/config_io/registry/state/resmon/selftest/cache) |
| Regression toolkit | `tests/js/16_cache_ui.js` rewritten to 83 items (removed export file list/item-by-item button assertion, added unified button assertion, `!includes` deletion assertion, i18n key deletion assertion); `tests/js/17_cache_fix_behavior.js` ④ segment changed to unified expand/collapse behavior (19 items); default version assertion 1.3.1 → 1.3.2 |

**Verification conclusion**: v1.3.2 full regression **578 items 0 failed** (567 − No. 16 No. 70 + No. 16 rewrite 83 − No. 17 No. 21 + No. 17 update 19 = 578); selftest structure self-test passed; jsdom behavior verification passed (unified expand/collapse bidirectional, no item-by-item button, no export file list); `bkt_core.py` Hashes are exactly the same as v1.3.1 (algorithm freeze continuation). Backend `cache.exports_list`/`cache.exports_rename` interfaces preserved (registry/routing baselines not broken).

### 11.7 v1.3.3 change details (compare to v1.3.2)

| Documentation | Changes |
|---|---|
| `static/app.js` | `collapseAllSnapshots()`/`expandAllSnapshots()` The operation object is changed from `.cache-item-btns` to **`#cacheList .cache-item` (entire snapshot)** - Collapse = Name/label/icon/operation button are all folded and hidden, no longer just the operation button is hidden |
| `static/style.css` | `.cache-item-btns.collapsed{display:none}` changed to **`.cache-item.collapsed{display:none}`** (hide the entire line) |
| Version number | Seven places `__version__`/`APP_VERSION` 1.3.2 → 1.3.3 (app/config_io/registry/state/resmon/selftest/cache) |
| Regression toolkit | `tests/js/16_cache_ui.js` extends 2 items (85 items: collapse object `.cache-item`, style assertion `.cache-item.collapsed`, none `.cache-item-btns.collapsed`); `tests/js/17_cache_fix_behavior.js` ④ section is changed to the entire hidden behavior (18 items); default version assertion 1.3.2 → 1.3.3 |

**Verification conclusion**: v1.3.3 full regression **579 items 0 failed** (578 + No. 16 extension 2 − No. 17 adjustment 1 = 579); selftest structure self-test passed; jsdom behavior verification passed (default shows all → collapses the entire line to hide → expands and restores); `bkt_core.py` hash is exactly the same as v1.3.2 (algorithm freeze continuation).

---

## Chapter 12 Known Defects and Technical Debt (v1.3.3 Current Status)

| # | Defect/Debt | Description |
|---|---|---|
| 9.1 | **~~README is seriously lagging~~** | **v1.3.0 has been fixed**: README has been rewritten into a Chinese and English bilingual version and synchronized with the version (v1.2.4 will no longer lag, v1.3.0 already contains license revision instructions) |
| 9.2 | **v2 README not updated** | The v2 README is the same size as v1 |
| 9.3 | **app.js The single file is still too large (91KB)** | v1.2.0 dropped back after removing d3charts/vexport, v1.3.0/v1.3.1 due to the growth of snapshot/export management logic, v1.3.2 dropped to 91KB after removing the export file list/renaming, which is about 8 times larger than v1; maintainers are not familiar with JS, so be careful when making changes |
| 9.4 | **pretest Decorative dependencies may block startup by mistake** | Check scipy/pandas/sklearn/pyBKT but the main program only uses flask+numpy |
| 9.5 | **config_io.py is too large (57.6KB)** | Serialization and verification of three-level threshold refinement are in one file |
| 9.6 | **PDF export Chinese is replaced with "·"** | WinAnsi limitation; v1.2.3 onwards, explicitly declare "PDF beta version"; Chinese is required SVG/PNG |
| 9.7 | **~~Version number split~~** | **v1.2.4 fixed**: six modules `__version__` all 1.2.4 (v1.2.3 and before registry/state/resmon/selftest stopped at 1.1.0); v1.3.0 continues six synchronizations |
| 9.8 | **Inconsecutive version numbers** | Directory missing v4/v12/v113-v119 |
| 9.9 | **bkt_core.py header annotation refers to non-existent bkt_first_run.py** | Annotation legacy |
| 9.10 | **selftest only checks the structure and does not make functional assertions** | The regression toolkit has completed behavioral level assertions |
| 9.11 | **Snapshot backup limit is 15 copies, cache/non-manual editing objects** | v1.3.0 design: rolling backup will automatically delete the oldest if it exceeds 15 copies (to prevent disk expansion); the files in `cache/` are automatically maintained by the program, and manual changes may cause recovery failure - use `exports/` to export the official archive |
| 9.12 | **exports/ no longer has a UI entrance** | v1.3.2 After removing the "Export File" list/rename control, users cannot browse archived files in the interface; archives are still automatically written to `exports/` (`bkt_config_时间戳.json/.csv`), and you need to go to the program directory to view it. Attribute v1.3.2 Intentional simplification (export the exited system save dialog box), not a bug |

**Quick Check on Key Constraints**:

| Item | Description |
|---|---|
| **PDF Chinese characters** | PDF has built-in Times standard fonts without Chinese glyphs, and the export will automatically cut English tags (beta version); Chinese SVG is required |
| **GPU Usage** | There is no general usage interface for core display, and "Acquisition is not supported" is displayed instead of an error |
| **psutil** | Optional dependency, fallback to system native interface if missing |
| **Privacy** | Hardware data only enters the DOM, is removed by sanitize_snapshot before being placed on the disk, and is never written to the configuration |
| **.bat encoding** | All pure ASCII - Chinese will be torn under the GBK code page |
| **Offline** | D3, fonts, and icons are all built-in locally and can be run when disconnected from the Internet |

---

## Chapter 13 English Version

### 13.1 Overview

Polar Blue Panther BKT (PBP_BKT) is a **local educational research tool** (v1.3.3). It takes students' 0/1 response data, runs **Bayesian Knowledge Tracing (BKT)** to estimate each student's knowledge mastery probability, and presents results as a text console (FakeShellOutput) plus **true-vector charts** (D3.js v7 SVG). Charts can be exported as PNG / SVG / PDF (editable vectors for academic papers). Fully offline.

**Design philosophy**: the BKT algorithm core (`bkt_core.py`) has been **frozen since v1** (hash-identical across 19+ versions, still true in v1.3.3); all iteration happens in peripheral engineering, front-end visualization and export modules. Backend (Python) computes, frontend (browser) renders, communicating via JSON APIs.

### 13.2 License (v1.3.3 current)

Multi-license declaration: core modules/visual assets/brand materials → **CC BY-NC-SA 4.0** (non-commercial); auxiliary utilities (resource monitor, self-check, pre-check, launcher, build scripts, offline fallback page) → **MIT**; third-party libraries (pyBKT MIT, Werkzeug BSD-3-Clause, D3.js ISC) called via API only. Four terms of use: strict non-commercial scope, attribution retention, share-alike for derivatives, disclaimer (research prototype, no warranty). Links: creativecommons.org/licenses/by-nc-sa/4.0 and opensource.org/licenses/MIT. Since v1.2.5 the dialog shows zh/en terms **side by side on the same screen** (non-duplicated numbering, license links on separate lines) with a **10-second** countdown before the consent checkbox is enabled; the consent checkbox itself is bilingual and stacked.

### 13.3 Dependency Stack

| Item | Role | Required |
|---|---|---|
| Python 3.12.x | Runtime | Yes |
| Flask | Local HTTP server | Yes |
| NumPy ≥1.26 | BKT numerics | Yes |
| scipy/pandas/sklearn/pyBKT | Declarative pre-check only | No (but pre-check blocks if missing) |
| psutil | Resource monitor priority source | Optional (auto fallback) |
| D3.js v7 (embedded) | Frontend vector chart engine | Bundled |

### 13.4 Module Map

- **bkt_core.py** (FROZEN): pure BKT functions — EM fit (`fit_skill`), recursion (`predict_skill`), grading (`prob_to_grade`), stats (`compute_stats`), warnings (`compute_warnings`). 8 registered interfaces.
- **app.py**: sole HTTP entry; 20 routes (/, license_status/accept/reset, defaults, gen, run, resources, version, export, export_config, import_config + 8 cache/export routes). FakeShell text generation with i18n lookup.
- **registry.py**: registration table; `REG.call` is the only call path; duplicate registration raises ValueError; 19 interfaces total (incl. 9 `cache.*`).
- **state.py**: single state owner; `DEFAULT_SEQS` (80 students × 8 items) + `DEFAULT_PARAMS` (PL0=.30, Pt=.15, Pg=.20, Ps=.10); deep-copy read-only snapshots.
- **config_io.py**: JSON (v3) / CSV (v1) config build/parse with field-path validation; privacy gate strips cpu/gpu/vram/memory/platform/serial before export.
- **resmon.py**: static hardware info (cached once) + dynamic usage (differential sampling); graceful degradation; display-only, never persisted.
- **selftest.py**: AST structure check — files, syntax, layer purity, required interfaces (19), frontend markers (12).
- **pretest.py**: environment pre-check (Python 3.12, deps, HTML5) with heartbeat-based release; exit codes 0/1/2/3.
- **Frontend**: index.html (skeleton; license dialog body is static zh/en same-screen since v1.2.5; config area has export/import config + snapshot cache since v1.3.0; the export-file list/rename controls were **removed in v1.3.2**), app.js (91KB main logic + snapshot/crash-recovery, HIGH RISK; unified expand/collapse-all buttons since v1.3.2, whole-item collapse since v1.3.3), d3charts.js (spec middle-layer + SVG render), vexport.js (SVG/PDF/PNG export), i18n.js (zh/en dictionary, UI strings only), license.js (10s countdown + dual-record consent), style.css.

### 13.5 Data Flow

User edits left panel → click "Run BKT" → `buildPayload()` → `POST /api/run` → `REG.call("bkt.stats")` (EM fit per module → recursion → grading → stats) + `REG.call("bkt.warn")` → JSON {ok, log, log_cls, result, warn} → frontend renders FakeShell lines (warning rows colorized) and charts via `D3Charts.buildSpec/render` → export via `VExport` (SVG/PDF) or backend CSV.

### 13.6 Deployment

Windows, Python 3.12.x. `py -3.12 -m pip install flask numpy` (+ optional scipy pandas scikit-learn pyBKT for full pre-check). Launch: double-click `run.bat` (pre-check → app.py → browser at 127.0.0.1:5000), or `py -3.12 app.py`, or launcher.pyw / packaged exe. Optional packaging: `build.bat` → `dist\PolarBluePanther_BKT.exe` (launcher only; target machine still needs Python + deps).

### 13.7 Troubleshooting Quick Table

| Symptom | Likely module | Don't touch |
|---|---|---|
| Python backend error | pretest (deps) / app.py routes | bkt_core.py |
| Weird BKT results | input data / imported config (config_io) | bkt_core EM/recursion |
| Page won't open | port 5000 occupied / Python missing / static files missing | static/d3.min.js |
| Charts fail to draw | d3charts.js / d3.min.js | d3charts.js, app.js |
| Export PNG/SVG/PDF broken | vexport.js / browser download blocked | vexport.js |
| PDF Chinese shows "·" | known WinAnsi limitation (test build) — use SVG/PNG | — |

### 13.8 Regression

Three-level: selftest (AST structure) → pretest (environment) → RegressionKit (**579 assertions, 0 failures on v1.3.3**; run with `py -3.12`, version assertion overridable via `PBP_EXPECT_VER=1.3.1`; license countdown assertions synced to 10s; 16_cache_ui extended with whole-item collapse assertions + 17_cache_fix_behavior updated).

### 13.9 Red Lines (summary)

Never modify `bkt_core.py` algorithms; never bypass `REG.call`; no module-level mutable globals outside `state.py`; frontend never touches backend state directly; privacy gate must strip hardware data before any export; pre-check exit code 0 required to launch; document-vs-code conflicts always resolved in favor of code.

### 13.10 Known Defects (v1.3.2)

### 13.10 Known Defects (v1.3.3)

**README no longer outdated (9.1 FIXED in v1.2.4/v1.3.0)**; app.js still large at 91KB (9.3); pre-test declarative deps may block startup (9.4); config_io large (9.5); PDF Chinese unsupported (9.6); **version-number split FIXED in v1.2.4, carried into v1.3.0** (9.7); non-continuous version numbers (9.8); stale comment referencing bkt_first_run.py (9.9); selftest is structure-only (9.10, mitigated by RegressionKit); snapshot cache backups capped at 15 and not for hand-editing (9.11, new in v1.3.0); exports/ has no UI entry since v1.3.2 (9.12, intentional simplification — archiving still auto-writes into exports/).

---

*This manual is based on the v1.3.3 source code (`bkt_app_v133\bkt_app\`), top-level architecture documents, independent verification checklist, version evolution analysis report and regression toolkit actual testing; it can be verified item by item against the "project_arch verification checklist". *


---

## 11.4 v2.4.2 change details (compare to v2.4.1)

### 1. Kernel independence (architecture)
- The BKT inference kernel is independently located in the `panther-bkt-core/` directory, which is at the same level as the main program exe. It is an **independent Flask service (127.0.0.1:5001, local isolation)**. The main program only calls the kernel through the local HTTP port, no more `import`, no copying, and different processes. **The client and the kernel are two completely independent programs** (both are independently authorized; the kernel is PBP private closed source license since v2.4.3).
- The kernel can be used with a separate command line: `core_cli.py` supports `--version`, `info`, `run --input X.json` (compatible with mini-io and native `{modules}` JSON, and compatible with notepad files with BOM), `serve`.
- Pre-test lists the kernel as **mandatory**: if no kernel is loaded, it will report "⛔ Error! Your PBP program has not loaded any kernel!" and exit; the kernel is recognized as an independent `kernel_core` and will no longer be treated as a plug-in.

### 2. Editable student number (W3)
- The student number in the first column of the main data grid can be changed directly. Rules: **Letter prefix can be defaulted and must end with a number**, such as `A01`, `S27`, `502`, `001`; pure letters, `1A2`, `A-1` or empty strings are not accepted; the length is ≤16.
- Illegal or duplicate student numbers will automatically be returned to the original number and a prompt will be issued; new student numbers will be automatically extended. The exported JSON/CSV carries the roster, and the customized student number will not be misplaced when imported back.

### 3. Capacity expansion and anti-stuck (W4/W5)
- The upper limit of students is expanded to **1024**, and the upper limit of blocks/items/groups is expanded to **2048**.
- Large data grids with more than one page (200 rows × 60 columns) are displayed in paging. Page turning is memorized by module and no longer covers the header/data row.
- When the number of students/items/chunks is changed to a larger value than 200** (Δ>200, add an extra 0 to prevent hand slipping), a secondary confirmation will pop up. You can choose to cancel it on low-configuration machines; manual import of large configurations will also block it, and crash recovery will not block it.

### 4. Official Addon
- Eternal-Sofia upgrade v0.2.0: Added Eye-Of-Sleuth visual plug-in, thinking switch, streaming output, GPU detection and multi-model switching.
- Added Panther-Paw v0.1.0: OMR answer sheet / grading platform Excel / anonymous electronic grading three channels, the collection platform template can be configured (student number, questions, options, objective / subjective are all freely editable).

### 5. Self-checking and stability
- `selftest.py` Added v2.4.2 consistency check (upper limit/gate/seed/student ID rule/kernel version, including positive and negative examples).
- Fixed: Student ID modification incorrectly adjusted the non-existent `renderAll` (changed to `render()`), several source code file BOMs caused Pre-test to report U+FEFF, kernel same-process death rollback cleanup, grid paging status cut module string use.
- Kernel degradation protection (v2.4.1) maintained in v2.4.2: **All wrong → 0.0252 Fail, All true → 0.999997 Excellent** (see §4.4b).

---

<!-- ===== 中文原文 / Original Chinese Text ===== -->

# PolarBluePanther_BKT 用户使用与维护手册

> **适用版本**：v2.4.3（`bkt_app_v243\bkt_app\`，撤销/重做 + Office 快捷键 + Excel 式网格编辑 + Pre-test/底座识别修复）
> **读者对象**：项目维护者 / 运维人员（Python 略懂，JS/H5 零基础）
> **文档定位**：维保与结构手册。覆盖用户许可协议、依赖库、BKT 算法原理、各模块结构职责、数据流、部署启动、**模组管理（v2.3.0 新增）**、故障定位、回归验证与扩展红线。
> **v2.4.3 增补**：① **撤销/重做**（Ctrl+Z / Ctrl+Y，纯内存双栈复用快照，不碰内核、不新增 IO）；② **Office 快捷键 + Excel 式网格编辑**（Ctrl+S 拉起配置表下载窗、活动格/选区/内部剪贴板、坐标 (x,y)、键盘与鼠标循环并存）；③ **ModuleAddons 时序修复**（启动后立即点不再空白，模组扫描就绪后自动补载面板）；④ **Pre-test/底座识别修复**（envprobe 适配带版本后缀底座目录 `PBP_Python_module_addon_v0.1.0` 与新 manifest 字段 `addon_version`/`python.embed_dir`、版本契约 0.0.3→0.1.0；pretest 插件检查 app_version 动态读取；自带内核版本号同步 2.4.3，消除 selftest 红线）。以上操作见第五章·补D。
> **v2.4.2 增补**：内核独立为 `panther-bkt-core/`（独立进程、端口 5001、CLI 可调用）；**第七章·补C 给出每个官方模组的“怎么用/怎么排”手册**（Addon/Plugin 双层）。
> **证据原则**：全部描述基于 v2.3.0 源码、顶层架构文档（project_arch.md）、独立校验清单、版本演化分析报告、架构隔离合规性确认报告与回归工具包实测；未核实处标注【待核对】。
> **v2.3.0 重要变更**：建立**双层插件体系（module-addon vs plug-in）+ 模组双角色分类（🟩基础底座 / 🟢可选扩展）**，新增 `plugin_loader.py`、`plugin-libraries/`、`module_states.json`；控制台原"算法引擎"区升级为**模组管理面板**（详见第七章·补）。
> **配套文档**：《PBP_BKT 教师使用手册》（面向教师的上手指南）。

---

## v2.2.0 重要变更说明

自 v2.2.0 起，PBP 官方发布包默认包含以下组件（无需额外下载）：

| 组件 | 位置 | 说明 |
|:---|:---|:---|
| `PolarBluePanther_BKT.exe` | bkt_app 目录 | 启动器 exe，双击即可运行（pretest 自检 + 双进程拉起） |
| `bkt_app\` | 根目录 | 主程序源码（Python 后端 + H5 前端） |
| `PBP_Python_module_addon_v0.0.2\` | 根目录（与 `bkt_app\` 同级） | 官方外挂模组：便携 Python 3.12 + 预编译 wheel 依赖，**空白机器免部署** |

**架构变更**：v2.2.0 起 BKT 推理内核独立为 Flask 服务（`bkt_core_server.py`，端口 5001，本地隔离沙箱），主客户端（端口 5000）仅通过 HTTP API 调用内核。客户端与内核为完全独立的两个程序；内核自 v2.4.3 起为作者 PBP 私有闭源许可，客户端与内核各自独立授权。详见《架构隔离合规性确认报告》（`ARCHITECTURE_COMPLIANCE_REPORT.md`）。

**授权体系**：v2.2.0 起采用四层分层授权——①内核 PBP 私有闭源许可（v2.4.3 起；此前为 AGPLv3+Commercial 双许可）②客户端 PBP 自定义私有许可（闭源）③模组 MIT ④素材 CC-BY-NC-SA 4.0。详见 `EULA.md` 与四份 `LICENSE-*.md`。

---

## 第一章 用户许可协议（v2.2.0 四层分层授权体系）

本系统首次启动时以弹窗形式展示以下协议，勾选"我已完整阅读并同意以上全部条款"后方可进入。**v1.2.5 起协议弹窗正文为静态中英双语同屏显示**（每条条款中文与英文并排两行，不随界面语言切换）；协议正文直接书写于 `static/index.html` 的许可弹窗区，前端词典 `static/i18n.js` 仅保留界面文案键（`lic_wait`/`lic_enter`/`lic_refuse`/`lic_refused_*`）。条款编号由 HTML 列表自动生成（每段开头仅一次），协议链接分两行展示。以下按语言分节排版以便阅读（程序弹窗内两语言同屏并排）。

### 1.1 中文版

**用户使用许可协议**
**Polar Blue Panther BKT 知识追踪控制台**
本系统为教育科研原型系统。

**分层开源授权说明**

1. **CC BY-NC-SA 4.0（署名 - 非商业 - 相同方式共享）**　下述核心模块、可视化资源与品牌素材采用 CC BY-NC-SA 4.0 协议：BKT 核心计算逻辑、状态管理、配置 IO 校验、Flask 主调度、前端页面骨架、前端交互逻辑、D3 矢量可视化引擎、矢量导出模块、双语文案、项目 LOGO、图标以及文档插图。
2. **MIT 协议**　下述辅助工具类代码采用 MIT 协议：系统资源监控、代码自检模块、启动预检服务、无界面启动器、打包构建脚本、离线静态兜底页面。该部分可自由使用、修改、分发（包含非恶意商业用途），前提是保留原版权声明。
3. **第三方依赖声明**　本系统依托开源库运行：pyBKT（MIT）、Werkzeug（BSD-3-Clause）、D3.js（ISC）。本项目仅通过 API 调用第三方库，未嵌入、篡改第三方源码。第三方组件版权归其原作者所有。

**使用条款**

1. **使用范围**　所有 CC BY-NC-SA 4.0 协议下的核心模块严格禁止商用，仅可用于非商业性质的教育教学、学术研究与课题演示。禁止付费服务、商业部署、商业课程售卖、盈利性二次分发。如需商业授权，请通过 GitHub（https://github.com/ALEKCE233）或哔哩哔哩（https://space.bilibili.com/393433555）联系原作者。
2. **署名保留义务**　任何二次使用、修改、分发（源码或编译后的 EXE），不得移除、遮挡、篡改本项目原作者署名及版权标识。衍生作品必须显著标注源自本项目。
3. **相同方式共享条款**　如果你基于 CC BY-NC-SA 协议的核心模块进行修改、重构、二次开发并对外分发衍生作品，则衍生作品必须采用 CC BY-NC-SA 4.0 协议发布，遵守同等非商用、署名、同协议共享约束。
4. **免责声明**　本系统属于科研原型，不保证稳定性、通用性与业务可靠性。使用者自行承担全部使用风险，作者不对任何直接或间接损失承担责任。

**协议链接**

- CC BY-NC-SA 4.0：https://creativecommons.org/licenses/by-nc-sa/4.0/
- MIT License：https://opensource.org/licenses/MIT

**同意声明（勾选框，上下并排双语）**

> I have fully read and agree to all terms above.
> 我已完整阅读并同意以上全部条款。

### 1.2 English Version

**End User License Agreement**
**Polar Blue Panther BKT Knowledge Tracing Console**
This system is an educational research prototype.

**Multi-License Declaration**

1. **CC BY-NC-SA 4.0**　The following core modules, visual assets and brand materials are licensed under CC BY-NC-SA 4.0: BKT core calculation logic, state management, configuration I/O validation, Flask main dispatcher, frontend page skeleton, frontend interaction logic, D3 vector visualization engine, vector export module, bilingual text, project logo, icons and documentation illustrations.
2. **MIT License**　The following auxiliary utility code is licensed under MIT License: system resource monitor, code self-check module, startup pre-check service, headless launcher, build scripts and offline fallback static page. This part may be freely used, modified and distributed (including non-malicious commercial use), provided that original copyright notice is retained.
3. **Third-Party Dependencies**　This system runs based on open-source libraries: pyBKT (MIT), Werkzeug (BSD-3-Clause), D3.js (ISC). This project calls third-party libraries via API only. No third-party source code is embedded or modified. Copyright of third-party components belongs to their respective authors.

**Terms of Use**

1. **Scope of Use**　All core modules under CC BY-NC-SA 4.0 are strictly non-commercial. They are free only for non-commercial education, academic research and research demonstration. Any paid service, commercial deployment, commercial course sale or profitable redistribution is prohibited. Commercial license can be obtained by contacting the original author via GitHub (https://github.com/ALEKCE233) or Bilibili (https://space.bilibili.com/393433555).
2. **Attribution Requirement**　For any reuse, modification or redistribution (source code or compiled EXE), the original project author attribution and copyright marks must not be removed, obscured or altered. Derivative works must clearly state the origin from this project.
3. **ShareAlike Clause**　If you modify, refactor or further develop and distribute derivative works based on the CC BY-NC-SA licensed core modules, such derivative works must be released under CC BY-NC-SA 4.0, subject to the same non-commercial, attribution and share-alike obligations.
4. **Disclaimer**　This system is a research prototype. No warranty for stability, generality or operational reliability is provided. The user bears all risks arising from use. The author shall not be liable for any direct or indirect losses.

**License Links**

- CC BY-NC-SA 4.0: https://creativecommons.org/licenses/by-nc-sa/4.0/
- MIT License: https://opensource.org/licenses/MIT

**Consent Checkbox (bilingual, stacked)**

> I have fully read and agree to all terms above.
> 我已完整阅读并同意以上全部条款。

### 1.3 许可机制的实现说明（维护者视角）

| 项 | 实现 | 位置 |
|---|---|---|
| 协议文案 | **v1.2.5 起协议正文静态中英双语同屏**（每条条款中英两行并排，不随语言切换），直接书写于弹窗 HTML；`i18n.js` 仅保留界面文案键 | `static/index.html`、`static/i18n.js` |
| 条款编号 | 由 HTML `<ol>` 列表自动生成，每段开头仅出现一次（v1.2.5 修复了手写编号与自动编号叠加导致的"1.1."重复） | `static/index.html` |
| 协议链接 | CC BY-NC-SA 与 MIT 各占一行（v1.2.5 起分两行展示） | `static/index.html` |
| 10 秒倒计时 | `COUNTDOWN = 10`，倒计时结束前勾选框禁用（v1.2.5 由 5 秒延长至 10 秒） | `static/license.js` |
| 本地记录 | `localStorage["pbp_license_accepted"]="1"` | `static/license.js` |
| 服务端兜底 | `.license_accepted` 文件（app.py 同目录），浏览器清理存储后仍记得已同意；查询 `/api/license_status`，确认 `/api/license_accept` | `app.py` 路由 + `static/license.js` |
| 拒绝处理 | `window.close()` + 整页提示兜底 | `static/license.js` `refuseLicense()` |

> v1.2.4 变更记录：v1.2.3 及之前的旧版协议（"源代码采用 MIT 开源协议"+4 条简版条款）在 v1.2.4 整体替换为上述分层开源授权说明（CC BY-NC-SA / MIT / 第三方声明）+ 4 条使用条款 + 协议链接 + 双语勾选框。
>
> **v1.2.5 变更记录**：① 协议正文由"按界面语言切换显示"改为**中英双语同屏**（用户反馈首次打开只见中文）；② 修复条款编号重复（`<ol>` 自动编号 + 文案手写编号叠加渲染为"1.1.CC BY-NC-SA…"）；③ 勾选倒计时由 5 秒延长至 **10 秒**；④ 协议链接（CC BY-NC-SA / MIT）由一行改为**分两行**显示；协议正文键随静态化从 `i18n.js` 移除（界面文案键保留）。

---

## 第二章 系统概述

### 2.1 用途

Polar Blue Panther BKT（PBP_BKT）是一个**本地运行的教育研究工具**：输入一组学生的 0/1 作答数据，用**贝叶斯知识追踪（Bayesian Knowledge Tracing, BKT）**计算每个学生的知识掌握概率，输出文本报告（FakeShell 模拟终端）与**真矢量图表**（D3.js SVG），支持导出 PNG / SVG / PDF 插图与 CSV 数据表（可作论文插图）。

运行形态：教师本机启动服务 → 浏览器打开 `http://127.0.0.1:5000` → 左侧录入/调整数据与参数 → 右侧查看结果。**纯离线**，不依赖任何外部云服务。

### 2.2 核心设计哲学（贯穿 v1→v2.0.0）

1. **核心算法冻结**：`bkt_core.py` 的 BKT 四参数模型、EM 拟合、递推推理自 v1 定型后**函数体零改动**（连续 19+ 个版本哈希可证，v1.3.3 依然如此）。
2. **核心计算与前端展示解耦**：后端 Python 计算、前端浏览器展示，通过 JSON API 通信。
3. **"算法一次写对，外围持续工程化"**：全部迭代集中在评价扩展、工程化、体验打磨、架构基建、配置细化、矢量图表化。
4. **导出服务学术插图**：v1.2.0 起图表引擎换为 D3.js 真矢量方案，导出 SVG/PDF 为可编辑矢量。

### 2.3 分层架构总览

```
┌──────────────────────────────────────────────────────────────┐
│  上层 UI：app.py（Flask 路由） + static/（前端页面）         │
│    │ 只允许 REG.call("接口名", ...)                          │
│  注册表 registry.py（唯一调用入口，禁止裸调底层函数）        │
│    │ 分发                                                    │
│  ├─ 计算层 bkt_core.py   纯函数，不持有全局可变状态（算法冻结区）│
│  ├─ 状态层 state.py      唯一状态归属地，对外返回深拷贝      │
│  ├─ IO 层 config_io.py   配置读写 + 校验 + 隐私闸门          │
│  └─ 监视层 resmon.py     硬件/资源采集（仅本机显示）         │
└──────────────────────────────────────────────────────────────┘
前端内部（浏览器侧）：
  index.html（骨架） → i18n.js（词典） → d3.min.js（D3 v7）
  → d3charts.js（图表引擎，spec 中间层） → vexport.js（矢量导出）
  → app.js（交互主逻辑） → license.js（许可弹窗）
```

**三条铁律**（`registry.py` 文件头）：

1. 对外接口必须注册进注册表，**禁止上层裸调用**底层全局函数；
2. 注册进表的计算函数必须是**纯函数**——输入全走参数、输出全靠 `return`、绝不读写全局状态；
3. 全局可变状态**只存在于 `state.py`**，对外一律返回**深拷贝**（`_ReadOnlyView` 阻止反向写入）。

---

### 2.4 V2.0.0 前端算法底座（架构层面新增）

v2.0.0 在前端新增**算法治理三层 + 沙箱**（`static/kt/`，纯前端、可离线运行）：

```
app.js runBKT → KTS.dispatch("bkt.stats", [payload], payload)
   → KTR 注册表（未注册算法 → 标准化错误）
   → KTV 前置校验（入参完整性 / 结果合法性 0~1 / NaN 拦截，错误码 KT_VALIDATION_*）
   → 计算：低配主线程（默认） 或 高配 WebWorker 沙箱（懒加载独立 Chunk）
   → 结果回主线程 → 图表 / 导出
```

- **注册表 KTR**：所有算法必须注册方可调度（BKT、后续 DKT 通用底座），杜绝全局裸调用。
- **前置校验 KTV**：只拦截脏数据与非法调用，不引入冗余开销；失败统一标准化错误，不静默、不崩页面。
- **模块化沙箱 KTS**：独立 Chunk 懒加载 → 主包瘦身；双模式设备自适应（低配默认主线程、高配可开沙箱）；闲置 60s 销毁、超时 30s 降级主线程。
- **双引擎一致性**：前端 JS 引擎与 Python 基准引擎（bkt_core.py 冻结算法）计算结果 **diff=0**（容差 1e-6，回归工具包 19 号测试）。
- **Python 环境基线**：`/api/env_probe` 三级自检（系统 Python 3.12.x+amd64 严格基线 → module-addons 官方模组 → 引导安装）；非标版本拒绝参与计算。


### 2.5 V2.0.1 修订与健壮性增强（v2.0.1 新增）

v2.0.1 在 v2.0.0 架构之上做了 8 项修订/修复，全部**不触碰 bkt_core.py 算法冻结区**，属外围工程与运行健壮性增强：

| # | 改动 | 模块 | 说明 |
|---|---|---|---|
| ① | **pretest Python 基线回调宽松模式** | `pretest.py` | 版本不符不再直接拦截，仅警告（warn），用户确认后继续尝试启动 |
| ② | **崩溃后重启自动安全模式** | `static/app.js` + `static/index.html` + `static/i18n.js` | 检测到异常退出弹出恢复弹窗时，并行调用 `/api/env_probe`：识别到外挂便携 Python → 显示「🛡️ 已启用安全模式」并进入；未发现 → 显示「⚠️ 未发现外挂套件」警告，用户确认后正常进入 |
| ③ | **确认倒计时与网页超时延长** | `pretest.py` | 确认倒计时 60 → **300 秒**；网页首次连接超时 25 → **600 秒**（低配/无网环境友好） |
| ④ | **外挂模组识别卡片** | `pretest.py` + `envprobe.py` | 自检页新增「外挂模组识别」卡片区：识别程序目录同级的 `PBP_Python_module_addon` / `module-addons` 两种目录名；官方模组（manifest `official:true` 且版本契约匹配）标 **⭐官方 / ⭐Official**，其余标 **🌐非官方 / 🌐Unofficial**；显示 `module_version` 与可用状态 |
| ⑤ | **exe 运行占用检测** | `launcher.pyw` | 打包 exe 场景：检测到另一个同名 `PolarBluePanther_BKT.exe` 正在运行 → 弹「错误：另一个PolarBluePanther_BKT.exe正在运行…」并结束进程（`count_processes` + `exe_single_instance_guard`） |
| ⑥ | **H5 控制台占用检测** | `pretest.py` | 自检阶段探测 127.0.0.1:5000 端口：已被占用（另一控制台在跑）→ error 级提示「错误：另一个PolarBluePanther_BKT控制台正在运行…」并阻断启动 |
| ⑦ | **envprobe 目录名兼容 bug 修复** | `envprobe.py` | 原只识别 `module-addons` 一种目录名，官方 zip 解压后的 `PBP_Python_module_addon` 不被识别（用户安装后自检仍报"未找到 module-addons 目录"）；现两种命名兼容、去重，并输出官方/非官方判定 |
| ⑧ | **官方模组升级 v0.0.1** | `module-addons/manifest.json` | 新增 `official: true` 字段与 `module_version: 0.0.1` 契约，可被 pretest / 环境自检识别为 ⭐官方 |

**行为变化要点（维护者注意）**：
- pretest 的 Python 版本检查为 **warn 不阻断**；但依赖缺失（如 pandas/sklearn 未装）仍为 error 级会阻断启动——若需"全部仅警告"，改 `run_checks()` 末尾的 `n_err` 判定（已知限制，见 9.x）。
- 占用检测只在**运行时刻**生效：源码运行（`run.bat`）只走 H5 端口检测；打包 exe 额外走进程名检测（`sys.frozen` 才启用）。
- 安全模式语义：**提示 + 确认进入**，不改变计算引擎选择（计算仍走前端 KTS；便携 Python 仍只用于基准回归/比对）。

---
## 第三章 技术栈与依赖库清单

### 3.1 运行依赖

| 依赖 | 用途 | 性质 | 备注 |
|---|---|---|---|
| Python **3.12.x** | 主运行语言 | **必需** | pretest 检测，非 3.12 给出警告；`run.bat` 优先 `py -3.12` |
| Flask | 本地 HTTP 服务 | **必需** | `app.py` 唯一 Web 入口 |
| NumPy（≥1.26） | BKT 数值计算（前向/后向/统计） | **必需** | `bkt_core.py` 核心计算依赖 |
| scipy / pandas / scikit-learn / pyBKT | **装饰性检查项** | 非必需 | pretest 会检查，主程序实际未 import；缺失会拦截启动（已知缺陷 9.4） |
| psutil | 资源监视优先采集 | 可选 | 缺失自动降级到系统原生接口，功能一致、精度略差 |

### 3.2 前端与构建

| 项 | 用途 | 说明 |
|---|---|---|
| D3.js **v7** | 前端图表引擎（真矢量 SVG） | 内嵌 `static/d3.min.js`（279KB），无 CDN |
| HTML5 浏览器 | 前端运行环境 | SVG / canvas / localStorage / fetch；Edge/Chrome 优先 |
| tkinter | 图形化启动器窗口 | Python 自带 |
| PyInstaller | 打包启动器为 exe | 仅构建时安装 |

> ⚠️ 维护者注意：**实际运行只需 flask + numpy**。pretest 把 scipy/pandas/sklearn/pyBKT 列为检查项属历史遗留的"声明式检查"（见第九章 9.4）。**不要再去寻找或引用 `chart.umd.js`**——Chart.js 自 v1.2.0 起已移除，当前只有 D3.js。

---

## 第四章 BKT 算法原理

### 4.1 组块独立 BKT

每个知识组块（如「导体识别」「电路连通」）**独立拥有一套参数**，按组块分别拟合，避免不同知识点互相污染。

### 4.2 四参数模型

| 参数 | 含义 | 默认值 | 拟合 clip 区间 |
|---|---|---|---|
| `PL0` | 初始掌握概率 | 0.30 | [0.01, 0.99] |
| `Pt` | 学习转移概率（答后学会的概率） | 0.15 | [0.005, 0.60] |
| `Pg` | 猜对率（未掌握但答对） | 0.20 | [0.005, 0.60] |
| `Ps` | 失误率（已掌握但答错） | 0.10 | [0.005, 0.60] |

### 4.3 掌握概率递推（`predict_skill`）

对每名学生按答题顺序依次执行：

```
① 预测：p_pred = p_known
② 学习：p_known = p_known + (1 − p_known) · Pt
③ 观测更新：
     答对：p_known = p_known·(1−Ps) / [p_known·(1−Ps) + (1−p_known)·Pg]
     答错：p_known = p_known·Ps    / [p_known·Ps      + (1−p_known)·(1−Pg)]
```

### 4.4 EM 参数拟合（`fit_skill`）

标准 **forward–backward EM**，非恒等不动点：

- E 步：`_forward` / `_backward` 计算每步的后验掌握概率；
- M 步：由后验统计更新 `PL0 / Pt / Pg / Ps`，迭代至 `tol=1e-5` 或 `max_iter=100`。

> **历史坑位**：初版实现的 `pT` 更新式 `Σ(pL_t1−pL_t)/Σ(1−pL_t)` 中，分子恒等于 `(1−pL_t)·pT`，导致新值恒等于旧值——EM 形同未拟合。现版本已替换为标准前向后向 EM。勾选「冻结参数」则跳过拟合，直接用输入值推理，便于对比"初始值 vs 拟合值"。

### 4.4b 内核缺陷修复标注（v2.4.1）：全对/全错退化（参数不可辨识）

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

### 4.5 统计与预警

- **加权平均数**：`Σ(wᵢ·pᵢ) / Σwᵢ`，权重按组块可调，全 0 时退化为普通平均；
- **编组方差**：组内每人加权均值后求总体方差 `σ² = Σ(xⱼ−μ)²/N`；
- **三档预警**（阈值可调，默认）：正常 ≥0.75 ＞ 黄色 ≥0.65 ＞ 橙色 ≥0.55 ＞ 红色；**兜底逻辑**：若配置使 `黄≤橙` 则强制 `橙=黄−0.10`、`红=橙−0.10`，防区间反转；
- **扇形图四档等级**（独立阈值，默认 0.80 / 0.60 / 0.40），可勾选「跟随预警设置」自动取用预警阈值并置灰锁定。

---

## 第五章 模块详解（逐文件）

### 5.1 文件风险标记

| 标记 | 文件 | 说明 |
|---|---|---|
| 🔒【核心不可随意修改】 | `bkt_core.py` | 算法冻结区，改动即破坏项目根基 |
| 🔒【核心不可随意修改】 | `registry.py`、`state.py` | 架构分层核心，改坏会导致 selftest 自检失败 |
| ⚠️【前端 JS，高风险】 | `static/app.js` | 单文件 91KB、无模块拆分，维护者不熟悉 JS，**尽量少改动** |
| ⚠️【前端 JS，高风险】 | `static/d3charts.js`、`static/vexport.js` | 图表引擎与导出模块，与 app.js 强耦合 |
| ⚠️【前端 JS，高风险】 | `static/index.html`、`i18n.js`、`license.js`、`style.css` | 与 app.js/d3charts/vexport 强耦合 |
| ✅【可修改配置】 | `state.py` 的 `DEFAULT_SEQS` / `DEFAULT_PARAMS` | 默认学生序列与默认参数 |
| ✅【可修改配置】 | 静态资源、`README.md` | 文档与图标可更新 |

### 5.2 Python 侧（目录树 + 一句话职责）

```
bkt_app_v133\bkt_app\
├── run.bat            【启动脚本】双击入口：先跑 pretest.py，通过后才启动 app.py（纯 ASCII）
├── build.bat          【构建脚本】PyInstaller 打包启动器为 exe
├── launcher.pyw       【外围】图形化启动器：无黑窗后台起服务 + 小控制窗
├── pretest.py         【测试工具·启动前自检】检查 Python/依赖/HTML5，退出码放行或拦截
├── pretest_nopython.html  【静态提示页】系统无 Python 时由 run.bat 打开
├── selftest.py        【测试工具·结构自检】AST 检查源码结构、注册表接口（19 项）、分层纯度、前端标记
├── app.py             【核心·后端服务】Flask 路由（20 个）+ FakeShell 文本生成（唯一 HTTP 入口）
├── bkt_core.py        【核心·算法层·禁止修改】BKT 计算纯函数（EM/推理/统计/预警）
├── config_io.py       【核心·配置 IO】配置表 JSON/CSV 生成与解析校验 + 隐私闸门
├── cache.py           【核心·快照缓存/导出归档】save/list/preview/clear/status/标记 + exports 管理（9 接口）
├── i18n.py            【外围·后端词典】中英文文案（ZH/EN 两套）
├── registry.py        【核心·注册表】函数注册与唯一调用入口（REG.call）
├── state.py           【核心·状态层】默认数据 + 运行期只读状态（唯一状态归属地）
├── resmon.py          【外围·资源监视】采集 CPU/内存/GPU 等硬件与占用（降级容错）
├── polar_blue_panther.ico 【资源】图标文件
├── README.md          【文档】中英双语版本速览（v1.2.4 起随版本同步，缺陷 9.1 已修复）
├── cache\             【运行期生成】自动快照：latest_snapshot.json（覆写）+ backup_时间戳.json（滚动 15 份）+ clean.flag（防崩溃标记）
├── exports\           【运行期生成】用户导出正式文件（json/csv；v1.3.2 起 UI 不再列表管理，导出经系统保存窗并自动归档）
└── static\            【前端静态资源目录】
    ├── index.html     【前端·页面骨架】左侧控制面板 + 右侧双标签页 + 弹窗（配置区含导出/导入配置表 + 快照缓存，虚线分隔；v1.3.2 起无导出文件列表控件）
    ├── app.js         【前端 JS·高风险】前端交互主逻辑（91KB，含快照/崩溃恢复/导出管理）
    ├── d3.min.js      【第三方库】D3.js v7 UMD 构建（279KB，勿动）
    ├── d3charts.js    【前端 JS·高风险】D3 真矢量图表引擎（spec 中间层 + SVG 渲染）
    ├── vexport.js     【前端 JS·高风险】真矢量导出模块（SVG/PDF/PNG）
    ├── i18n.js        【前端词典】中英文文案（zh/en）
    ├── style.css      【前端样式】全部外观样式
    ├── license.js     【前端逻辑】用户许可弹窗（10 秒倒计时 + 双记录）
    └── avatar.png     【资源】头像图片
```

### 5.3 各模块职责详述

#### 5.3.1 bkt_core.py（🔒 算法冻结区）

- **定位**：纯函数层。不持有任何模块级可变状态。
- **注册接口 8 个**：`bkt.gen_seq`（种子生成模拟序列）、`bkt.fit`（EM 拟合）、`bkt.predict`（递推）、`bkt.grade`（分档）、`bkt.run`（多模块主流程）、`bkt.stats`（BKT+个人/编组统计，`/api/run` 实际调用）、`bkt.warn_level`（预警等级 0/1/2/3）、`bkt.warn`（三档预警名单）。
- **演化事实**：v1→v1.3.3 共 20+ 个版本函数体零改动（v112→v133 哈希 SAME）。 **v2.4.1 经授权对 `fit_skill` 做一次缺陷修复（EM 边界收紧 + 全对/全错退化兜底，见 §4.4b），属冻结内核的极少数例外。**

#### 5.3.2 app.py（核心·后端服务）

- **定位**：唯一 HTTP 入口。启动时 `REG.autoload()` 装载各层模块完成注册，之后全部通过 `REG.call(...)` 调底层。
- **路由清单（20 个，v1.3.0 新增 8 个 cache/export 路由）**：

| 方法 | 路径 | 作用 |
|---|---|---|
| GET | `/` | 返回 `static/index.html` |
| GET | `/api/license_status` | 查询服务端是否已同意许可 |
| POST | `/api/license_accept` | 写入同意标记（`.license_accepted`） |
| POST | `/api/license_reset` | 清除同意标记 |
| GET | `/api/defaults` | 返回默认数据（80 名学生序列 + 默认参数） |
| POST | `/api/gen` | 按种子生成扩展作答序列 |
| POST | `/api/run` | **主计算入口**：`bkt.stats` + `bkt.warn`，返回 log/log_cls/result/warn |
| GET | `/api/resources` | 资源监视快照 |
| GET | `/api/version` | 版本号 + 注册表接口清单 |
| POST | `/api/export` | 导出评分表 CSV（UTF-8 BOM） |
| POST | `/api/export_config` | 导出完整配置表（`?fmt=json\|csv`，v1.3.0 起自动归档到 exports/） |
| POST | `/api/import_config` | 导入配置表（字段路径级报错） |
| POST | `/api/cache_save` | 保存自动快照（`?clean=1` 时顺带标记正常退出；v1.3.0） |
| GET | `/api/cache_list` | 列出全部快照（latest + 备份；v1.3.0） |
| GET | `/api/cache_preview` | 读取并校验某个快照（预览/恢复数据源；v1.3.0） |
| POST | `/api/cache_clear` | 手动清空 cache 目录（v1.3.0） |
| GET | `/api/cache_status` | 快照状态：是否存在 + 上次是否正常退出（v1.3.0） |
| POST | `/api/cache_mark_clean` | 标记正常退出（v1.3.0） |
| GET | `/api/exports_list` | 列出用户导出文件（v1.3.0；**v1.3.2 前端不再调用，接口保留**） |
| POST | `/api/exports_rename` | 重命名导出文件（白名单校验，v1.3.0；**v1.3.2 前端不再调用，接口保留**） |

- **FakeShell 文本生成**：`/api/run` 内部用 `add(text, cls)` 逐行组装输出文本与行样式（`log_cls`），预警学生行标色（`WCLS={1:"wy",2:"wo",3:"wr"}`）；文案经 `i18n.get_strings(lang)` 查表，支持中英切换。
- **启动行为**：`__main__` 下 1 秒后自动开浏览器（除非 `PBP_NO_AUTOBROWSE=1`），监听 `127.0.0.1:5000`。

#### 5.3.3 registry.py / state.py / resmon.py（v1.0.0 架构基建）

- **registry.py（注册表）**：`@register(name, layer, desc)` 装饰器注册；**重复注册抛 ValueError**；`REG.call(name, *args)` 唯一推荐调用方式；`get()` 未注册抛 `RegistryError` 并提示相似接口；`autoload()` 装载 state/bkt_core/config_io/resmon/cache 五层。**必需接口共 19 个（含 cache 9 个）**。
- **state.py（状态层）**：唯一状态归属地。`DEFAULT_SEQS`（80 名学生 8 项 0/1 序列）+ `DEFAULT_PARAMS`（四参数）；`default_seqs()/default_params()` 返回深拷贝；`_ReadOnlyView` 禁止反向修改。接口 2 个：`state.defaults`、`state.snapshot`。
- **resmon.py（资源监视）**：静态信息（CPU 型号/内存/GPU/系统版本）只采一次永久缓存；动态信息（CPU/内存占用）两次采样求差值；psutil 可用优先，否则回退 Win32 API；全程降级容错（失败返回 None，前端显示"—"）；**隐私约定**：数据仅本机显示，不写状态层、不进配置表。接口 2 个：`res.snapshot`、`res.static`。

#### 5.3.4 selftest.py + pretest.py（自检测试）

- **selftest.py（AST 结构自检）**：`run_structure_check()` 5 项检查——必需文件齐全（`PY_CORE` 8 个 py + `STATIC_FILES` 9 个前端文件）、全部 Python AST 语法、**分层纯度 `_check_purity()`**（扫描 bkt_core 模块级变量，禁止大写命名且为 list/dict/set 且名字含 `SEQ/DATA/STATE/PARAM/GLOBAL` 的可变全局）、注册表必需接口（`REQUIRED_INTERFACES` 19 项，v1.3.0 含 cache.* 9 项）、前端关键节点（`FRONTEND_MARKERS`：index.html 6 标记 + app.js 12 标记含 `D3Charts.buildSpec`/`VExport`/`markDirty`/`restoreSnapshot`/`refreshCacheList`/`expandAllSnapshots`/`collapseAllSnapshots` + i18n.js 1 标记）。报错格式模仿 cmd/IDLE 的 `^^^` 指针样式，中英双语。
- **pretest.py（运行环境自检，先于主程序）**：检查 Python 3.12、6 项依赖、浏览器 HTML5 能力；自建临时 HTTP 服务（端口 5055 起找空位）展示双语自检页，60 秒倒计时或点"确定"放行；**心跳机制**（v1.1.1 加固）：页面每 1s 打 `/ping`，关闭页面发 `/abort`；只有 `/confirm?by=user` 且未 aborted 才放行；心跳断 4s 或从未连上（25s）→ 退出码 2/3，不拉起主程序。退出码：`0=放行 1=致命错误 2=用户取消 3=浏览器未打开`。启动时**最先执行** `structure_check()`。

#### 5.3.5 config_io.py（配置 IO + 隐私闸门）

- **配置格式**：`CONFIG_VERSION_JSON=3`（自 v1.1.2），CSV 保留为兼容路径（按扩展名/内容嗅探分派）。
- **JSON 结构**：`_说明/app/app_version/version/saved_at/student_count/lang/freeze/stats/skill_weights/modules/groups/warn/grades/charts`。`charts[]` 含 `type/module/source/students/group/pass_line/sort/follow_warn/grades`。
- **校验哲学**：一次性报全部错、精确到行号（CSV）或字段路径（JSON）、非法值给可执行补救指引、向后兼容（缺省字段回落默认并给 warning）。5 类错误码 `E_FILETYPE/E_FORMAT/E_DATATYPE/E_RANGE/E_CONSIST`。
- **隐私闸门**：`sanitize_snapshot()` 导出前递归剔除键名含 `cpu/gpu/vram/memory/platform/serial` 的字段；`assert_no_hardware()` 落盘前兜底扫描，命中抛 ValueError 拒绝导出。
- 接口 2 个：`io.build_config`、`io.parse_config`。

#### 5.3.6 cache.py（v1.3.0 · 快照缓存 / 导出归档）

- **定位**：v1.3.0 新增的**外围服务模块**（layer="cache"），职责分离两条数据流：
  - `cache/`（临时自动快照，程序后台自用，不交给用户编辑）：`latest_snapshot.json` 覆写 + `backup_YYYYMMDD_HHMMSSmmm.json` 滚动保留 **MAX_BACKUPS=15** 份（毫秒时间戳，300ms 防抖下 1 秒内多次保存也不互相覆盖），超出自动删最旧；`clean.flag` 记录上次是否正常退出（防崩溃判断）。
  - `exports/`（用户手动导出的正式文件，长期存储）：每次 `export_config` 自动归档（`bkt_config_时间戳.json/.csv`）。**v1.3.1 起导出经系统保存对话框**；**v1.3.2 起移除前端列表浏览/重命名控件**（接口与白名单校验 `^[A-Za-z0-9_\u4e00-\u9fff\u00e0-\u00ff .-]+\.(json|csv|txt)$` 保留）。
- **接口 9 个**：`cache.save`（保存前经 `io.build_config`→`io.parse_config` 往返自校验，**坏数据不落盘**）、`cache.list`、`cache.preview`（兼容旧配置校验 + 摘要）、`cache.clear`、`cache.status`、`cache.mark_clean`、`cache.export_save`、`cache.exports_list`、`cache.exports_rename`（拒绝路径穿越/非法字符/同名覆盖）。
- **安全约束**：所有文件名经 `_safe_name()` basename + 白名单正则校验；原子写（`.tmp` + `os.replace`）避免写一半断电损坏。
- **运行期注入**：`app.py` 启动时 `cac.init(BASE_DIR)` 创建目录并注入根路径（无模块级全局可变状态，与 state.py 哲学一致）。
- 前端配合：`app.js` 事件驱动防抖 300ms 调 `saveSnapshotInner`；`pagehide` 时 `sendBeacon("/api/cache_save?clean=1")` 尽力保存；启动时 `cache_status` 判断 `has_snapshot && !clean_exit` → 弹崩溃恢复提示。

#### 5.3.7 前端模块（static/）

> 维护者视角（JS 零基础友好版）：前端相当于"运行在浏览器里的独立小程序"。`index.html` 是界面骨架，`app.js` 是主程序（相当于 Python 侧的 app.py），`d3charts.js` 是图表绘制引擎，`vexport.js` 是导出打印机，`style.css` 是外观皮肤，`i18n.js` 是前端词典，`license.js` 是进门检查。

- **index.html**：左侧控制面板（学生数量、追踪模块、个人统计、编组统计、矢量图表、预警设置、运行按钮、配置导入导出）+ 右侧双标签页（FakeShellOutput / VectorGraphics，资源监视嵌入图表页顶部）+ 左右分栏拖动条 + 许可/二次确认/图表导出/导入结果四个弹窗。所有静态文案带 `data-i18n` 属性。
- **app.js（⚠️ 91KB 高风险）**：维护前端 `state` 对象（模块/编组/图表/权重），负责收集输入 → `buildPayload()` 打包 → fetch API；渲染模块 0/1 网格、编组、图表配置卡片；`drawCharts()` 调 `D3Charts.buildSpec/render`；资源监视轮询（切到图表页每 500ms `GET /api/resources`，数据**只进 DOM 不写 state**）；等级/预警联动；图表导出入口（调 `VExport`）；v1.3.0 起含**快照缓存/崩溃恢复**（`markDirty` 防抖 300ms、`saveSnapshotInner`、`pagehide` sendBeacon、`refreshCacheList`/`previewSnapshot`/`restoreSnapshot`/`clearCache`）；**v1.3.2 起移除导出文件列表/重命名**（`toggleExports`/`refreshExportsList`/`renameExport` 已删），快照列表由**统一 `expandAllSnapshots`/`collapseAllSnapshots` 按钮**控制（v1.3.3 起收起=整条快照含名称/图标全部隐藏，`.cache-item.collapsed`）。
- **d3charts.js（⚠️ 41KB）**：真矢量 SVG 图表引擎，核心是 **spec 中间层**——`buildSpec()` 把"画什么"算成纯数据 spec，`render()` 决定"怎么画"；屏显 / SVG 导出 / PDF 导出共用同一份 spec，三者必然一致。所有图元为原生 SVG（path/rect/circle/text），不嵌位图；字体 Times New Roman。v1.2.2 新增**单击交互**（点列/扇区显示常驻明细浮层、高亮放大、点空白收起）与 `prepareForExport()` 导出净化（移除透明命中区、还原高亮几何）。
- **vexport.js（⚠️ 20KB）**：真矢量导出：`serialize()`（SVG 原样序列化）、`svgToPdfBlob()`（SVG 图元翻译成 PDF 原生绘图操作符，文字 /Times-Roman，图形与文字皆为矢量）、`svgToPngBlob()`（2 倍分辨率位图兜底，用于贴 Word/PPT）。`winansi()` 只放行 WinAnsi（≤0xFF），**中文字符替换为「·」**（已知限制，见 9.6）。
- **i18n.js**：前端词典（zh/en），与后端 `i18n.py` 各管各的文案域。
- **license.js**：许可弹窗逻辑（见第一章 1.3）。

### 5.4 模块依赖关系（Python 视角）

```
app.py ──import──> registry / bkt_core(仅触发注册) / config_io(仅触发注册)
       │            resmon / cache / i18n
       ├─REG.call("state.defaults") ──> state.py ──> registry.register
       ├─REG.call("bkt.stats"/"bkt.warn") ──> bkt_core.py ──> registry.register
       ├─REG.call("io.build_config"/"io.parse_config") ──> config_io.py ──> registry.register
       ├─REG.call("res.snapshot") ──> resmon.py ──> registry.register
       └─REG.call("cache.save"/"cache.list"/...) ──> cache.py ──> registry.register（内部再经 REG.call 调 io.* 自校验）

selftest.py ──import──> ast / bkt_core / registry
pretest.py  ──import──> selftest（结构检查，最先执行）
launcher.pyw ──subprocess──> pretest.py → app.py（顺序执行）
run.bat      ──调用──> pretest.py（退出码 0 才启动 app.py）

前端内部（浏览器侧，非 Python import）：
  index.html ──script 顺序加载──> i18n.js → d3.min.js → d3charts.js → vexport.js → app.js → license.js
```

**不存在的依赖**：bkt_core 不依赖 app/flask；config_io 不依赖 flask；cache 不直接读写 state（快照内容由前端打包传入，落盘前经 io.* 自校验）；前端不直接访问后端 Python 内部状态（只能 HTTP API）；前端图表不再依赖 Chart.js。

---

## 第六章 数据流与接口契约

### 6.1 核心链路数据流图

```mermaid
flowchart TD
    A[用户在左侧编辑：学生数/模块 0-1 数据/参数/权重/编组/图表/预警/等级] --> B[点击「运行 BKT」]
    B --> C[app.js buildPayload 打包前端 state 为 JSON]
    C --> D[POST /api/run]
    D --> E[app.py 收包 → REG.call bkt.stats]
    E --> F[bkt_core: 每模块 fit_skill EM 拟合 → predict_skill 递推 → prob_to_grade 分档]
    F --> G[bkt_core: compute_stats 个人/编组统计]
    G --> H[REG.call bkt.warn 三档预警名单]
    H --> I[app.py 用 i18n 查表组装 FakeShell 文本 log + 行样式 log_cls]
    I --> J[返回 JSON: ok/log/log_cls/result/warn]
    J --> K[前端 shellLogLines 渲染 FakeShell 输出 含整行标色]
    K --> L[drawCharts: D3Charts.buildSpec 生成 spec → render 用 D3 渲染 SVG]
    L --> M[用户点导出图表 PNG/SVG/PDF 或导出 CSV]
    M --> N[导出图表: prepareForExport 净化 → VExport.serialize/svgToPdfBlob/svgToPngBlob]
    M --> O[导出 CSV: POST /api/export 后端生成 UTF-8 BOM CSV]
```

旁路：配置导入导出走 `POST /api/export_config` / `POST /api/import_config`（不经 BKT 计算）；资源监视走 `GET /api/resources`（数据只显示不落盘）。

**v1.3.0 快照缓存旁路**（事件驱动，不阻塞主链路）：
```
编辑配置 / 跑 BKT / 增删学生数据
  → app.js markDirty()（防抖 300ms）→ POST /api/cache_save
  → cache.py：io.build_config→io.parse_config 往返自校验 → 原子写 latest + 滚动备份
闲置 60s（可关）→ 兜底补写；pagehide 卸载 → sendBeacon("/api/cache_save?clean=1") 防崩溃保存
启动时 GET /api/cache_status：has_snapshot && !clean_exit → 弹崩溃恢复提示
用户手动：GET /api/cache_list（列表）→ GET /api/cache_preview?file=（预览）→ POST /api/cache_clear（清除）
导出正式文件：POST /api/export_config?fmt=json|csv → 前端拉起系统保存对话框（v1.3.1）→ 服务端自动归档 exports/（v1.3.2 起前端不再浏览/重命名导出文件）
```

### 6.2 运行请求 payload（前端 → /api/run）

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

### 6.3 导出模块对比

| 格式 | 实现位置 | 实现方式 | 引入版本 |
|---|---|---|---|
| SVG | `vexport.js` `serialize()` | SVG DOM 原样序列化，Illustrator/Inkscape 可编辑 | v1.2.0 |
| PDF | `vexport.js` `svgToPdfBlob()` | PDF 原生绘图操作符，文字 /Times-Roman，无第三方库 | v1.2.0 |
| PNG | `vexport.js` `svgToPngBlob()` | 2 倍分辨率位图兜底（canvas 重绘） | v1.2.0（2x 自 v1.1.0） |
| CSV | 后端 `/api/export` | UTF-8 BOM 评分表 | v1 即有 |

---

## 第七章 安装部署与启动流程

### 7.1 环境要求

| 项 | 要求 |
|---|---|
| 操作系统 | Windows（资源监视深度依赖注册表/wmic；非 Windows 自动降级但未充分测试）【待核对：项目未声明跨平台支持】 |
| Python | **3.12.x**（其他版本 pretest 给警告但不硬拦截） |
| 依赖（必需） | `flask`、`numpy>=1.26` |
| 依赖（装饰性） | `scipy>=1.11`、`pandas>=2.0`、`scikit-learn>=1.3`、`pyBKT`（主程序不用，pretest 检查，缺失拦截启动） |
| 浏览器 | HTML5 现代浏览器（Edge/Chrome 优先） |

### 7.2 从零搭建（cmd）

```cmd
:: 1. 安装 Python 3.12（勾选 "Add Python to PATH"）

:: 2. 安装依赖（学校网络装不上时加清华源）
py -3.12 -m pip install flask numpy
::   备用：py -3.12 -m pip install flask numpy -i https://pypi.tuna.tsinghua.edu.cn/simple

:: 3. 若需通过 pretest 完整自检（含装饰性检查项），再装：
py -3.12 -m pip install scipy pandas scikit-learn pyBKT
```

**v2.0.0 可选：module-addons 官方模组（无系统 3.12 时使用）**

```cmd
:: 1. 下载 PBP_Python_module_addon.zip（官方模组）
:: 2. 解压后把 module-addons 文件夹放到程序目录旁（与 bkt_app_v201 平级）
:: 3. 打开程序「算法引擎」区 → 点「🔍 环境自检」→ 应显示模组可用
:: 4. 基准回归（可选）：cd module-addons\verify && run_verify.bat payload.json
```

模组为进程级临时环境：不修改系统 PATH、不写注册表；仅用于基准回归与结果比对（BKT 业务推理在前端沙箱）。

### 7.3 启动方式

```mermaid
flowchart LR
    A[双击 run.bat] --> B[pretest.py 环境自检]
    B -->|退出码 0| C[启动 app.py]
    B -->|退出码≠0| D[自检页显示错误并拦截]
    C --> E[浏览器打开 127.0.0.1:5000]
    E --> F[首次进入弹用户许可协议]
    F -->|同意| G[主界面]
    F -->|拒绝| H[页面提示已拒绝并退出]
```

| 方式 | 命令 | 说明 |
|---|---|---|
| 方式 1（推荐） | 双击 `bkt_app` 目录下的 `PolarBluePanther_BKT.exe`（推荐，空白机器可用）或 `bkt_app\run.bat` | pretest 自检 → 启动 app.py → 浏览器打开 |
| 方式 2 | `py -3.12 app.py` | 跳过 pretest，直接启动 |
| 方式 3 | 双击 `launcher.pyw` 或打包 exe | 无黑窗后台启动 + 小控制窗 |

- 停止服务：关闭黑色命令行窗口或点启动器控制窗"停止服务"。
- **端口**：主服务固定 `127.0.0.1:5000`；pretest 临时服务从 `5055` 起找空端口。

### 7.4 打包 exe（可选）

```cmd
:: 在 bkt_app 目录下
build.bat
:: 产物：dist\PolarBluePanther_BKT.exe
:: 注意：只打包启动器（几 MB），目标机器仍需装 Python 3.12 与依赖
```

---

## 第七章·补、模组管理（v2.3.0 新增）

> 本章面向维护者/运维，讲清 v2.3.0 双层插件体系下"模组怎么装、怎么开关、出问题怎么排"。纯概念见 project_arch.md 4.7，开发规范见 DEV_GUIDE.md 第十~十一章。

### 7B.1 如何理解 🟩底座 / 🟢扩展 分类

v2.3.0 把所有外挂模组（module-addon）按角色分成两类，面板上一眼可辨：

| 角色 | 面板标记 | 勾选框 | 含义 |
|---|---|---|---|
| **🟩 基础底座模组** | 🟩 | **锁灰色勾选态（恒勾选、不可点）** | 系统运行依赖的基础运算环境（现指便携 Python 运行环境）。**启动时绑定、永远强制启用、不可禁用** |
| **🟢 可选扩展模组** | 🟢 | **可勾选/可取消** | 额外功能组件（灰箱增强、LLM 分析、设备适配等）。**运行时可自由启停、状态自动记住** |

> 还有一种 **📦 plug-in（小型组件库）**，它是模组背后用的小工具库（数据清洗库等），**面板上根本不显示**，随上层模组自动加载/卸载，维护者日常不用管。

### 7B.2 如何安装 / 启用 / 禁用扩展模组

- **安装**：把模组文件夹放进 `module-addons/` 目录（可放 `bkt_app/` 内部，或与 `bkt_app/` 同级），文件夹内需含 `manifest.json`（v2.2.0，`plugin_type`/`module_category` 等字段齐全）。plug-in 放 `plugin-libraries/`。重启程序后 `plugin_loader.py` 自动扫描识别。
- **启用扩展模组**：在**模组管理面板**点空勾选框 → 加载器先查依赖（plug-in 是否存在且版本匹配、依赖的扩展模组是否已启用）→ 满足则加载并自动加载其依赖的 plug-in → 状态写入 `module_states.json`。
- **禁用扩展模组**：点掉已勾选框即可。被其他已启用模组依赖时**会被拦截**（见 7B.5）。

### 7B.3 底座模组为何不可禁用

🟩底座（便携 Python 运行环境）在**程序启动时就一次性绑定**了——它已经拉起了运算所需的子进程/运行环境。**运行中去禁用它，正在跑的子进程会直接崩溃，整个运算环境也会变得不一致**。所以：

- 底座勾选框**锁灰不可点**，旁注"系统基础运算底座，不可禁用"；
- 它**不读也不受** `module_states.json` 控制——哪怕配置文件里手滑把它标成 false，启动后加载器也会**强制启用**并记日志（防配置损坏导致程序起不来）。

### 7B.4 热插拔取舍说明

| | 🟩 底座 | 🟢 扩展 |
|---|---|---|
| 启动时绑定 | 是（一次性加载） | 否 |
| 运行时禁用 | ❌ 不支持（会崩子进程） | ✅ 支持 |
| 运行时替换 | ❌ 不支持 | ✅ 支持 |
| 状态是否记住 | 不适用（永远启用） | ✅ 存 `module_states.json` |

**取舍原因**：底座含便携运行环境、体积大、与子进程强绑定，热插拔代价高且危险；扩展是纯功能代码、可干净启停，热插拔不影响主程序与底座。plug-in 无独立启停概念，跟随上层扩展的引用计数走（没人用就自动卸载，省内存）。

### 7B.5 如何解决依赖冲突 / 禁用被拦截时怎么办

- **禁用被拦截**：当你想禁用的 🟢扩展模组**正被另一个已启用模组依赖**时，加载器会**阻止禁用**并弹窗："模组【XXX】正在被【YY扩展模组】依赖，无法禁用，请先关闭依赖它的插件"。
  - **处理**：先按提示把**依赖它的那个模组**关掉（也可能有多个），再回来禁用本模组。
- **启用失败**：面板会显式说明原因（缺 plug-in / 版本不匹配 / 依赖的扩展未启用）。按提示补齐 plug-in 或先启用被依赖的扩展。
- **版本不匹配**：模组声明依赖的 plug-in 版本区间对不上 → 该模组被拒绝加载（不影响其他不依赖它的模组）；升级/降级对应 plug-in 到兼容版本即可。
- **同一 plug-in 多模组版本打架**（A 要 ^1.0.0、B 要 ^2.0.0）：加载器不强行混用，按拓扑与兼容性处理；必要时让两模组统一到兼容版本。

### 7B.6 状态持久化说明（module_states.json）

- **位置**：`bkt_app/module_states.json`（与 `app.py` 同目录），**首次启动自动生成**。
- **内容**：只存 `扩展模组 plugin_id ↔ true/false` 的布尔表，**不含任何学生数据/作答/硬件信息**。
- **怎么工作**：启动时读取它决定各扩展模组启停；你在面板改一次勾选，它就**立刻原子写入**（先写临时文件再改名，防写一半断电损坏）。
- **底座与 plug-in 不在此文件**：底座永远启用、plug-in 随上层，都不需要也不应该出现在这里。
- **文件坏了怎么办**：若 `module_states.json` 损坏（JSON 解析失败），程序**不会崩**——自动回退到"所有扩展模组启用"，把坏文件改名备份为 `module_states.json.bak`，再重新生成一份默认配置。可放心。
- **手动编辑**：一般不需要。要重置全部扩展开关，直接删掉 `module_states.json`（重启后按默认"全部扩展启用"重建）。

---

## 第七章·补C、官方模组逐一手册（v2.4.2：怎么用 / 怎么排）

> 本章是 v2.4.2 随包发布的官方模组操作手册。v2.4.0 起体系正式分为两层：**Addon（外挂模组，系统能力/大模组）** 与 **Plugin（模组插件，挂在某个 Addon 下的学科/模型/通道小插件）**。所有官方模组统一 **MIT 许可**（品牌素材另计），均通过 `manifest.json` 被 `addon_loader.py` / `plugin_scanner.py` 识别。

### 7C.0 通用入口（先看这一段）

- **安装位置（两处都扫，防呆）**：① 与 `bkt_app/` 同级的 `addons/` 目录（v2.4.2 发布包的标准位置）；② 与 `bkt_app/` 文件夹同级的**外部目录**（如 `PBP_Python_module_addon_v0.1.0`）。扫描器同时扫这两处，放哪都能识别。
- **左侧「📦 模组管理」卡片**：负责开关与状态。
  - **🟩 底座**：启动绑定、恒勾选、不可热插拔（现指 `pbp.python_runtime` 便携 Python 运行环境）。
  - **🟢 扩展**：可随时启停。卡片标注 **⭐官方 / 🌐非官方**、版本、启用/异常状态；底座条目**置顶**；右上有「全部收起 / 全部打开」按钮；点「🔄 环境自检」只刷新并短暂提示“已刷新模组列表”，不会自动展开全部卡片。
- **右侧「ModuleAddons」标签页**：是真正使用模组 UI 的地方。下拉菜单只列出**已启用且带操作面板（kind=panel）**的模组；选中谁显示谁的工作台。**皮肤类（skin）例外**，皮肤直接作用于界面；其他自带 UI 的模组只能在 ModuleAddons 标签页里显示。
- **判定官方的三条件**：id 在白名单（`addon_loader.OFFICIAL_ADDONS` / `plugin_scanner.OFFICIAL_PLUGINS`）**且** 签名匹配 **且** `manifest.official=true`，缺一即判 🌐社区。Pre-test 启动自检与主程序内自检使用同一标准。

### 7C.1 v2.4.2 随包官方模组清单

| 包文件夹 | addon_id | 版本 | 许可 | 自带 UI | 依赖 Python 底座 |
|---|---|---|---|---|---|
| PBP_Python_module_addon_v0.1.0（外部父目录） | `pbp.python_runtime` | 0.1.0 | MIT | 无（底座） | 它本身就是 |
| PBP_bkt_grey_box_addon_v0.1.0 | `pbp.grey_box_addon` | 0.1.0 | MIT | 灰箱参数控制台 | 否（前端/受控） |
| pbp.primary_school_bridge_v1.1.0 | `pbp.primary_school_bridge` | 1.1.0 | MIT | 小学课标·学科配置 | 否 |
| pbp.chart3d_v0.1.0 | `pbp.chart3d` | 0.1.0 | MIT | 三维图表台 | **否（纯前端）** |
| pbp.merit_funnel_v0.1.0 | `pbp.merit_funnel` | 0.1.0 | MIT | 卓越漏斗 | 否（受控写入） |
| pbp.panther_paw_v0.1.0 | `pbp.panther_paw` | 0.1.0 | MIT | Panther-Paw 采集台 | 是（OMR 用 cv2） |
| pbp.eternal_sofia_v0.2.0 | `pbp.eternal_sofia` | 0.2.0 | MIT | Eternal-Sofia AI 助手 | 是（本地 llama.cpp） |

> Sofia 下 8 个 Plugin：`model_qwen35_2b`、`model_qwen3_17b`、`model_qwen3_vl_2b`、`model_qwen25_vl_3b`、`reader`、`office`、`eye_of_sleuth`、`wheel_switcher`。小学桥接下 7 个学科 Plugin：语文/数学/英语/科学/美术/STEAM/STEM。Panther-Paw 下 3 个通道 Plugin：`omr_reader`、`vendor_excel`、`blind_grading`。

### 7C.2 🟩 底座：便携 Python 运行环境 `pbp.python_runtime`

- **作用**：空白机器（无 Python、无网、白板机）的离线兜底环境，内置固定基线 **Python 3.12.0 (amd64)** 与预编译 wheel；Sofia / Panther-Paw 的 Python 子进程都可复用它。
- **安全模式**：本机 Python 缺失或不达标时，自动改用本底座的便携 Python 启动；主程序运行时会有一个子程序保持与它的通讯占用，**防止运行中被删**。
- **Pre-test 识别**：识别到后在卡片双语注明“🛡️ 该官方模组为主程序提供可靠的环境保障，不可热插拔，若要卸载请先完全关闭程序。”
- **运维纪律**：随主程序版本一起升级、一起复制；它是**底座不是 addon**，不出现在 ModuleAddons 下拉里，不能勾选/禁用。它**与 BKT 内核是两回事**：底座提供“Python 解释器”，内核（见 7C.10）提供“BKT 计算”。

### 7C.3 灰箱增强 `pbp.grey_box_addon`（科研用）

- **入口**：ModuleAddons 选「灰箱参数控制台 Grey-Box Console」。
- **用法**：设随机种子（整数或“随机”）→ 拖「噪声强度 α」滑条 → 选 `white_box`（白箱，α=0，与冻结算法逐位一致）或 `grey_box` →「应用参数」→「读取当前状态」→「运行灰箱计算」。
- **三层受控噪声**：数据层（作答翻转 ≤10%、缺失制造 ≤5%）、参数层（个体 P(T) 扰动 ≤±5%）、输出层（概率噪声 σ≤0.08、等级边界模糊 ≤±3%），均按 α 缩放；可跑蒙特卡洛（默认 20 次）给 μ/σ/95% 置信区间与稳定性结论。
- **边界**：只在外围注入噪声，不改、不包含 BKT 算法；**相同 seed+输入结果可复现**。日常学情分析请保持白箱。

### 7C.4 小学课标学科桥接 `pbp.primary_school_bridge`

- **入口**：ModuleAddons 选「小学课标 · 学科配置 Subject Console」。
- **用法**：用**勾选卡片**勾选学科（只显示已安装学科 Plugin 的学科）；选中态会有蓝色高亮框并随勾选刷新；查看该学科的「五档学情等级分布」「核心素养维度」「蛇形混合分组（默认 4 人）」等。
- **五档映射**：P≥0.90 已稳固掌握 / 0.75–0.90 基本掌握 / 0.50–0.75 正在形成 / 0.25–0.50 初步接触 / <0.25 未建立。
- **联动**：它不重新算 BKT，只在 BKT 出结果后做“小学语境翻译”；勾选了哪个学科，Sofia 生成报告时会读到该学科并给出学科/素养针对性建议。

### 7C.5 三维图表台 `pbp.chart3d`（纯前端，不依赖 Python）

- **入口**：ModuleAddons 选「三维图表台 3D Chart Studio」。
- **用法**：先在主界面跑过一次 BKT；选图型——**Scatter3D 散点**（学生×知识点×概率）、**Bar3D 柱状**（知识点×学生×概率，人多可设学生上限）、**Surface3D 演化曲面**（知识点×时间步×概率）；鼠标拖拽旋转、滚轮缩放、悬停看数值、「重置视角」。
- **四种导出**：**HTML（可交互矢量，单文件、离线双击即开、可旋转/缩放）**、**SVG（真矢量，论文无限缩放）**、**PNG（1440×920 高清）**、**JSON（数据矩阵）**。分档配色与主程序一致（P≥0.80 绿 / 0.40–0.80 黄 / <0.40 红）。

### 7C.6 卓越漏斗 `pbp.merit_funnel`（题与组块不完全对应时用）

- **入口**：ModuleAddons 选「卓越漏斗 Merit-Funnel」。
- **核心概念**：一道题不考全部组块时，按 **大题（question）→ 维度（dimension）** 拆；主观简答题的 (1)、(2) 才叫“维度”；**一个维度只挂一个组块，一道大题最多 256 个维度**；维度在其组块里就是一个观测项。零改内核：未考某组块的题不进入该组块序列，既不误填 0 也不依赖空白。
- **用法**：「⤓ 导入主控底稿」读当前结构 →「添加大题 / 添加维度」并指定每个维度挂的组块 → 生成两份投影（教师视图纵向对齐 / BKT 视图横向连贯）→ 选模式：
  - **追加 Append**：保留现有组块与已录数据，新维度追加为新项；
  - **覆盖 Replace**：清空现有组块按本卷重建（会二次确认，不可恢复）。
  - 点「⤒ 一键导入 BKT」，经由受控写入 `window.PBPAddon.importToBkt`，在主程序做容量闸门（1024/2048/2048）后落入主控，之后正常录 0/1。

### 7C.7 Panther-Paw 采集台 `pbp.panther_paw`（答题卡/阅卷）

- **入口**：ModuleAddons 选「Panther-Paw 采集台」；顶部「🔌 采集通道子面板」可切 OMR / 校阅卷 Excel / 电子阅卷台。
- **工作流（四块）**：
  1. **① 学生名册**：自由编辑学号（字母+数字、末位必须数字、可纯数字），「新增学生行」自动续号，也可「按数量生成」→「校验学号」。
  2. **② 答题卡模板**：点「编辑答题卡模板（独立窗口）」在**独立窗口**中配置五类题型：选择（单/多/不定项、选项数可调）、填空（横线长度可调）、判断（√/×，可加横线）、简答（整块矩形、可插图且图在框内拖动、无书写横格）、写作（中文方格纸 / 英文横线纸）；每题可调分值并**指定其考查的知识组块**；学科名以大字在顶部、可编辑。→「生成/打印答题卡」。
  3. **③ 手动录入网格**：点客观题格子循环 空→1→0；主观题（含带横线的判断题）格子不可点，转教师阅卷。
  4. **④ 归一化预览与导出**：导出供主程序「导入配置表」使用。
- **二维码**：答题卡固定位置贴**方形学生学号二维码**（含学号 + 科目 + 时间）；OMR 扫描后自动同步并据此在快照里找到题目与对应组块，完成一次有效判卷。
- **判卷分工**：客观题 OMR 自动判；**有争议的选择题标黄交教师复核**；主观题（含带横线判断题）截图派给教师匿名阅卷；也可接入学校阅卷系统导出的 Excel（`vendor_excel` 通道）。
- **依赖**：OMR 走底座 Python 的 cv2（opencv），A3 等大幅面可分幅扫描或用支持的软底扫描仪。

### 7C.8 Eternal-Sofia AI 助手 `pbp.eternal_sofia` v0.2.0（离线推理）

- **入口**：ModuleAddons 选「Eternal-Sofia AI 助手」。全程离线，服务只监听 `127.0.0.1:5010`，学生数据不出本机。
- **⓿ 运行环境（Python 三级探测 + GPU）**：未开推理时，自动在本机 Python 3.12 / 3.11 / Anaconda 中按 requirements 真实探测依赖；本机不满足→自动联动便携 Python 3.12 底座并提示“🛡️ 已使用官方便携式 Python 3.12”；两者都不可用才锁定推理（确定性报告不受影响）。GPU 区用 `nvidia-smi` 检测 N 卡，勾选 ⚡=全层 GPU offload，不勾=CPU；无 N 卡灰锁、CUDA 初始化失败自动回退 CPU。
- **① 引擎状态 / ② 模型切换**：每次**只有用户点「加载模型」才加载**；关闭 H5 页面会卸载模型；可在引擎状态点「■ 停止服务」/「卸载模型」释放端口与显存。
- **报告生成**：等级/薄弱名单由确定性规则层（非 AI）产出，LLM 只把结构化数据润色成教师口吻；越界输出（评价态度/智力、编造数据）由 `output_guard` 拦截并整体降级为模板直出。
- **💡 思考开关 + 逐字流式**：支持思考的模型可一键开关，内部推理在独立思考面板逐字呈现、正式答案在输出框逐字蹦出；不支持思考的模型按钮置灰。硬校验只看正式输出，违规即清空已流文本换模板，原文进「查看模型原始输出」。
- **跨模组只读联动**：生成报告时只读采集灰箱（开关/α/MC 结论）、学科桥接（当前学科/素养）、2D/3D 矢量图结果（主程序把图形转译成纯文本映射表，纯文本模型也能“看图”；支持视觉的模型卡标注“👁 可识别视觉绘图”）。
- **其它 Plugin**：`reader`（导入 Word/Excel/PPT 提取名单与知识点）、`office`（导出 Word/Excel/PPT）、`wheel_switcher`（按 LLM/视觉模型切换所需 wheel、查看需求表、一键补齐，下载顺序：官网→清华→阿里镜像）。

### 7C.9 侦探之眼 `pbp.llm.eye_of_sleuth`（Sofia 下的视觉阅卷 Plugin）

- **入口**：Sofia 面板顶部的 Plugin 下拉选 `pbp.llm.eye_of_sleuth`。
- **完整步骤**：① 下拉选视觉模型（Qwen3-VL / Qwen2.5-VL，需 GGUF + mmproj，缺文件被禁用）→「加载视觉模型」（首次约 1 分钟）；② 填预期题号（可空）；③ 上传**已批改卷面**照片（可多选、自动压缩；**缩略图右上角 ✕ 可单张删除，「清空全部」会弹中英双语二次确认**；识别运行中删除/清空禁用）；④「开始识别」后台批量，可切走标签页，可暂停/继续/停止/只重跑低置信；⑤ 预览纠错（低置信标红，点格子循环 0/1/空）；⑥ ④任务输出写明每张图错误；⑦ ⑤模型原始输出可展开（含 AI 生成中英双语警示，仅供参考）。
- **防编造**：模型先判“是不是已批改卷面”（必须有作答区+红勾/红叉），传教材/PPT/题目截图会**明确返回空并提示“未检测到答题卡/批改痕迹”**，不会乱给成绩；题号（1/2 vs Q1/Q2）会自动归一化与按位置对齐，不再静默丢题。
- **结束**：「确认并导出 BKT 记录」生成 JSON/CSV；可点「卸载模型」释放资源（5010 端口实测释放）。
- **适用边界**：日常随堂、低年级、主观题痕迹；**正式大考客观题优先 Panther-Paw OMR**。

### 7C.10 独立 BKT 内核 `panther-bkt-core/`（v2.4.2 内核独立化，非 addon）

- **定位**：与 exe 平级的独立内核文件夹，**不是 addon、不进模组管理、不支持热插拔**；内含 `bkt_core.py`（冻结算法，零改动）、`bkt_core_server.py`（HTTP 服务，端口 5001）、`core_cli.py`（CLI 入口）、`registry.py`、`manifest.json`（`kind=pbp.kernel_core`）、`LICENSE-CORE.md`。
- **与客户端关系**：客户端只通过本地 HTTP 调内核，不 import、不拷贝、不同进程；Pre-test 单列识别内核类型与版本，**无内核报“⛔ 未加载任何内核”并退出（开源版）**。
- **CLI（开源版）**：`pantherbktcore --version / info / run --input X.json --output Y.json / serve`。闭源 -E 版内核并入 exe，`bktcommand.available` 返回 False，不暴露位置/不接受命令启动。

### 7C.11 模组排障速查

| 现象 | 多半原因 | 处理 |
|---|---|---|
| Pre-test 把模组标 🌐社区 | 三条件缺一（未进白名单 / 签名不符 / official≠true） | 核对 manifest 的 id、官方签名、official=true；以 `plugin_scanner.run_full_check` 为准 |
| 环境自检/Pre-test 看不到模组 | 文件夹缺 manifest.json、放错层级、版本不兼容 | 放到 `addons/` 或 `bkt_app/` 同级；确认含 manifest；看 Pre-test 未知文件提示 |
| ModuleAddons 下拉里没有它 | 该模组未启用，或无 panel UI（如底座/模型声明/纯库插件） | 先在模组管理启用；底座/模型类本来就无独立面板 |
| 点了加载没反应 / 起不来 | 缺 GGUF/mmproj、Python 依赖、wheel 指令集不符 | 看引擎状态日志；用 wheel_switcher 补齐；无 N 卡别勾 GPU |
| 加了模组后别的模组也不识别 | 插件拓扑/循环依赖、manifest 解析失败 | Pre-test 会列出循环依赖链并整条禁用；先移走问题模组 |
| 联动没内容 | 被联动的功能没运行/没数据（如没跑 BKT、没选学科、没开灰箱） | 联动“有数据才写、绝不编造”，先跑对应功能再生成报告 |
| 未知文件告警 | 新增文件未登记白名单，或误放了构建产物 | 主程序文件在 `plugin_scanner.APP_CORE_FILES/APP_CORE_DIRS`；build/dist/*.spec/*.bak/*.log 已自动豁免 |

---

## 第七章·补D、v2.4.3 交互增强手册（撤销/重做 · Office 快捷键 · Excel 式网格）

> 适用：v2.4.3 起。全部为前端交互层增强，**不改 BKT 内核、不新增文件 IO**；出问题先排查这一层，不要碰 `bkt_core.py`。

### 补D.1 撤销 / 重做（Undo / Redo）

- **怎么用**：`Ctrl+Z` 撤销上一步、`Ctrl+Y` 重做；网格上方 `undoBtn`（↶）/ `redoBtn`（↷）按钮作用相同；按钮变灰 = 无可撤销/重做。
- **原理（Python 视角）**：内存维护 undo / redo 两个栈。会改动数据的操作执行前，把当前完整数据快照压入 undo 栈；撤销 = 弹出栈顶快照整体还原（复用现成 `buildSnapshot` / `applySnapshot`）。
- **边界**：纯内存、刷新页面即清空；**不写磁盘、不碰内核**；运行计算、渲染图表这类不改数据的动作不入栈。

### 补D.2 Office 风格快捷键

| 快捷键 | 作用 | 备注 |
|---|---|---|
| `Ctrl+S` | 拉起配置表"系统保存窗"（json/csv，可改位置/文件名） | 不直接落 Downloads |
| `Ctrl+C` / `Ctrl+X` / `Ctrl+V` | 复制 / 剪切 / 粘贴选区 | 走内部剪贴板 |
| `Ctrl+A` | 选中当前页全部格子 | 第一版限当前页 |
| `Ctrl+D` | 向下填充 | |
| `Ctrl+Alt+R` | 向右填充 | 浏览器占用 `Ctrl+R`，故加 Alt |
| `Ctrl+G` | 跳转指定 (x,y) | |
| `Ctrl+F` | 查找 | |
| `Alt+=` | 对选区统计 | |
| 方向键 / `Enter` / `Tab` | 移动活动格（Shift=框选，Ctrl=跳边缘） | |
| `0` / `1` / `空格` | 写值；`Delete`/`Backspace` 清空 | |
| `Esc` | 取消选区、回到单格 | |

> **拦不住的浏览器/系统保留键（非 bug）**：`Ctrl+W/N/T`、`Ctrl+Shift+N/T`、`Alt+F4`、`F5`/`Ctrl+R`、`F12`、`Ctrl+J`、`Ctrl+1~8`，网页无权拦截。

### 补D.3 Excel 式网格编辑

- **活动格 + 选区**：一个高亮活动格（键盘焦点），可拖出或 Shift+方向键扩成矩形选区。
- **坐标口径 (x,y)**：`x`=项/列、`y`=学生行；**内部 0-based、界面 1-based**，并附学号。
- **两种录入并存**：鼠标「单击循环 0→1→空」保留；键盘可直接录入。
- **粘贴防呆**：选区第一版**限当前页**；粘贴超出容量时**不自动扩容**，只提示并贴入能放下的部分，避免撑爆页面。
- **内部剪贴板**：复制/剪切只在页面内以结构化数据暂存，不读系统剪贴板、不碰文件。

### 补D.4 ModuleAddons 时序修复

- **现象（修复前）**：启动后立刻点 ModuleAddons 显示"— 无可用模组面板 —"，切走再切回才正常。
- **根因**：面板下拉仅初始化时拉取一次，那时后端 addon 扫描未完成、返回空。
- **修复**：模组列表加载成功（后端扫描必然就绪）后自动再补载一次面板下拉，不打断已打开的面板。

### 补D.5 Pre-test / 底座识别修复

- **底座目录名兼容**：`envprobe` 除精确名外新增**前缀匹配**，可识别带版本后缀的 `PBP_Python_module_addon_v0.1.0`；且**只把含 `manifest.json` 的目录**判为候选（防呆），内部目录与父目录双搜。
- **新 manifest 字段适配**：版本读 `addon_version`（旧 `module_version` 兜底）、便携 Python 目录读 `python.embed_dir`（旧 `python_dir` 兜底）；版本契约 `0.0.3`→`0.1.0`。
- **官方识别**：底座 `official:true` 且契约匹配 → Pre-test 卡片正确标 ⭐官方 / ⭐Official。
- **插件检查版本动态化**：pretest 插件自检的 `app_version` 改为**从 app.py 文本动态读取 `APP_VERSION`**，不再硬编码。
- **内核版本同步**：自带内核 `manifest.json` / `registry.py` / `bkt_core_server.py` 版本号统一 2.4.3，消除 selftest「内核版本不一致」致命报错。
- **实测**：结构自检通过、底座 `ok=true/official=true/ver=0.1.0`、插件 `overall_ok=true` 无错误。

---

## 第八章 运维与故障定位

> 原则：**按现象定位模块，不要乱动文件**。下表"不要碰"的文件均为证据明确的高风险区。

### 8.1 按现象速查表

| 现象 | 大概率问题模块 | 建议动作 | 哪些文件不要碰 |
|---|---|---|---|
| **Python 后端报错**（启动失败/接口 500） | `pretest.py` 拦截（缺库/Python 版本）→ 或 `app.py` 路由异常 | 看黑窗或自检页报错；缺依赖就 `pip install flask numpy`；接口报错看返回的 `trace` 字段 | 不要动 `bkt_core.py`（算法区） |
| **BKT 计算结果异常**（概率离谱/等级错乱） | 输入数据或配置导入问题（`config_io.py` 校验 / `state.py` 默认值）；**算法本身几乎不可能错**（16+ 版冻结） | 检查前端 0/1 数据是否被误改、导入配置是否符合 schema；用"重置"恢复默认 | 不要改 `bkt_core.py` 的 EM/递推 |
| **网页打不开** | 端口 5000 被占用 / Python 未装 / 静态文件缺失 | `tasklist` 查占用进程；确认装了 Python 3.12；selftest 会提示缺失的 static 文件 | 不要动 `static/d3.min.js`（第三方库） |
| **图表绘制失败**（白屏/无图/报错） | `d3charts.js` 或 `d3.min.js` 缺失/被改坏；图表配置引用已删模块/编组 | 先点"⟳ 强制刷新"；检查 `FRONTEND_MARKERS` 中 `D3Charts.buildSpec` 等标记 | **`d3charts.js`/`app.js` 是 JS，尽量少改动** |
| **单击图表无明细浮层** | `d3charts.js` 单击交互（`addHitColumns`/`bindBackdropClear`/`_pin`）被改坏；浏览器过旧 | 确认在图表标签页且图表已渲染；换 Edge/Chrome 新版 | 不要动 `d3charts.js` 交互段 |
| **导出 PNG/SVG/PDF 异常** | `vexport.js`（`serialize`/`svgToPdfBlob`/`svgToPngBlob`）；浏览器禁用下载 | 换浏览器试；确认处于图表标签页且已渲染；**PDF 中文字符为「·」是已知限制，不是 bug**，要中文用 SVG/PNG | 不要动 `vexport.js` |
| **许可弹窗反复弹出** | 浏览器 localStorage 被清理 + 服务端 `.license_accepted` 文件缺失 | 重新点"进入系统"同意；或删除/重建 `.license_accepted`（app.py 同目录） | 不要动 `license.js` 逻辑 |
| **pretest 倒计时结束却不启动** | `pretest.py` 心跳/abort 机制 | 确认自检页无致命错误；若页面被提前关闭过，重跑 `run.bat` | 不要改 `pretest.py` 放行逻辑 |

| 环境自检提示"Python 版本未经官方基线测试" | envprobe / 底座模组探测 | 安装 Python 3.12.x（amd64）或确认 🟩底座模组（便携 Python）在 `module-addons/` 中；**不要**改 envprobe 放宽版本 |
| 前端计算结果与后端不一致（理论不会发生） | bkt-core.js / bkt_core.py 被改动 | 重跑回归工具包 19 号双引擎一致性测试；两文件均属冻结区 |
| **模组管理面板某 🟢扩展模组不见了 / 加载失败** | `plugin_loader.py` 依赖或版本校验未过 | 看启动日志：多为缺 plug-in、版本区间不匹配、`manifest.plugin_type`/`module_category` 缺失或写错；按日志补齐 `plugin-libraries/` 或修 manifest；**不要**为此改加载器放宽校验 |
| **想禁用某扩展模组却被弹窗拦住** | 该模组正被其他已启用扩展依赖 | 按弹窗提示，先关闭"依赖它的模组"，再回来禁用本模组（见 7B.5） |
| **🟩底座模组勾选框灰的、点不动** | 正常现象，非故障 | 底座启动时强制绑定、永远启用、不可禁用/不可热插拔（见 7B.3） |
| **重启后扩展模组开关状态变了** | `module_states.json` 未读到 / 损坏 | 正常应"上次怎么关、这次还怎么关"；若被重置为全启用，检查 `module_states.json` 是否损坏（损坏会自动备份为 `.bak` 并回退默认） |
| **新装的模组面板里没出现** | 目录放错 / manifest 缺失 | 模组放 `module-addons/`（内部或同级），plug-in 放 `plugin-libraries/`；确认含合法 `manifest.json`（v2.2.0 必需 `plugin_type`）；重启程序让加载器重扫 |
| **plug-in 加载报错（被依赖的模组跟着起不来）** | plug-in 声明了 `dependencies` / 反向引用了模组 / 版本不匹配 | plug-in 禁止有依赖、禁止 import 任何 module-addon；检查其 manifest 去掉 `dependencies`，修正版本区间 |

### 8.2 排查顺序（从外到内）

1. **先看 pretest 自检页**：文件缺失、语法错误、接口缺失、前端标记缺失都会列出——第一道诊断。
2. **再看黑窗/浏览器控制台**：Python 侧异常以 `{ok:false, trace:...}` 返回；前端异常看浏览器 F12 控制台（D3 报错通常来自 `d3charts.js`）。
3. **最小化复现**：点"重置"恢复默认数据再运行；若默认数据正常则问题在用户输入/导入的配置。
4. **最后才考虑动文件**：优先动外围（配置/前端样式/README），动核心前先读第十章红线。

### 8.3 版本与备份纪律

- 发版遵循目录惯例：`bkt_app_v<N>\bkt_app\`（v120 用 `v120\`，v121 起恢复 `bkt_app\` 子目录）。
- 改版本号位置（v1.3.0 现状）：`app.py` `APP_VERSION`、`config_io.py` `__version__`、`registry.py`/`state.py`/`resmon.py`/`selftest.py`/`cache.py` `__version__`（v1.2.4 起六处全部同步，v1.3.0 新增 cache.py 为第七处，历史分裂缺陷 9.7 已修复）。
- 语义化版本映射：v100=v1.0.0、v110=v1.1.0、v111=v1.1.1、v112=v1.1.2、v120=v1.2.0、v121=v1.2.1、v122=v1.2.2、v123=v1.2.3、v124=v1.2.4、v125=v1.2.5、v130=v1.3.0、v131=v1.3.1、v132=v1.3.2、v133=v1.3.3。

---

## 第九章 回归验证体系

### 9.1 三级自检

| 层级 | 工具 | 时机 | 覆盖 |
|---|---|---|---|
| 结构自检 | `selftest.py`（AST） | pretest 启动时最先执行 | 文件齐全/语法/分层纯度/接口注册/前端标记 |
| 环境自检 | `pretest.py` | 每次启动 | Python 版本/依赖/HTML5/心跳放行 |
| 行为回归 | 回归工具包（579 项） | 发版前 | Python 断言 + jsdom 页面级断言 |

### 9.2 回归工具包（PolarBluePanther_BKT_RegressionKit，v2.0.0 实测 **630 项 0 失败**）

- **分层**：Tier A（零依赖）205 项 + Tier B（需 jsdom）374 项 = **579 项断言**；v1.3.3 源码实测基线 **0 失败**。
- **运行方式**：

```cmd
:: Tier A（无 jsdom 依赖）
cd PolarBluePanther_BKT_RegressionKit
py -3.12 run_tests.py --src C:\path\to\bkt_app_v133\bkt_app

:: Tier B（需在工具包目录执行 npm install jsdom）
set PBP_EXPECT_VER=1.3.1
py -3.12 run_tests.py --src C:\path\to\bkt_app_v133\bkt_app
```

- **版本断言**：工具包默认期望 1.3.1（02/03 测试文件默认值已同步），验证旧版本时用环境变量 `PBP_EXPECT_VER=<旧版本>` 覆盖。
- **覆盖**：Python 侧（结构自检/grades 往返/隐私闸门/follow_warn/pretest 退出码/**cache 接口 05_cache_interfaces.py：滚动备份/坏数据拦截/穿越拒绝/同名保护**）+ JS 侧（图表交互/网格 hover/UI 语言/动画/排序/导出弹窗/真矢量断言/PDF 字体通道/**cache UI 16_cache_ui.js：配置区/弹窗/函数定义/i18n 成对/样式/v1.3.1 修复断言** + **17_cache_fix_behavior.js：v1.3.1/v1.3.2 修复行为级回归**）。
- **设计要点**：断言直连项目真实模块（非 mock）；pretest 行为级端到端（真起端口测退出码）；PDF 测试断言"无 /Image XObject"防位图冒充；产物落 `_out/` 不污染源码。
- **工具包已修复缺陷（2026-09-16）**：① `vendor/minidom.js` 与 Node≥21 不兼容已修复；② `run_tests.py` 崩溃误报已加 `norm_fail()` 计数；③ README 环境前提已明确。
- **v1.3.0 工具包同步**：`10_ui_shell_language.js` 的许可倒计时断言已同步为 10 秒（v1.2.5 需求变更，非程序缺陷）；新增 `tests/py/05_cache_interfaces.py` 与 `tests/js/16_cache_ui.js`。
- **v1.3.1 工具包同步**：`16_cache_ui.js` 扩展 10 项修复断言（60→70）；新增 `tests/js/17_cache_fix_behavior.js`（21 项，覆盖四修复：手动保存真实结果/系统保存窗 json·csv 限制与取消语义/确认与取消双路径/展开收起双向切换）；默认版本断言 1.3.0 → 1.3.1。\n- **v1.3.3 工具包同步**：`16_cache_ui.js` 扩展 2 项（85 项：收起对象为 `.cache-item` 而非 `.cache-item-btns`、样式断言 `.cache-item.collapsed`）；`17_cache_fix_behavior.js` ④ 段改为整条隐藏行为（18 项）；默认版本断言 1.3.2 → 1.3.3。\n- **v1.3.2 工具包同步**：`16_cache_ui.js` 重写为 83 项（移除导出文件列表/逐条按钮断言，新增统一展开/收起按钮断言、导出文件相关 i18n 键已删断言）；`17_cache_fix_behavior.js` ④ 段改为统一展开/收起行为验证（19 项）；默认版本断言 1.3.1 → 1.3.2。

---

## 第十章 架构红线与扩展规范

### 10.0 V2.0.0 算法引擎红线（维护者必读）

1. **未注册算法禁止调度**：算法必须经 `kt-algorithms.js` 注册进 KTR 后方可被 `KTS.dispatch` 调度；上层 UI / 业务逻辑禁止直接调用 bkt-core.js 底层函数。
2. **前端禁止直接修改 BKT 内部状态**：算法内部状态完全私有化，不挂载全局；bkt-core.js 为纯函数模块（无全局可变状态、不碰 DOM）。
3. **校验失败不得静默**：KTV 统一抛 `KT_VALIDATION_*` 标准化错误码，前端友好弹窗；禁止静默报错、禁止污染计算结果。
4. **Python 严格基线**：仅允许 3.12.x+amd64 本机 Python 或 module-addons 可信模组参与计算；**禁止非标版本**（拒绝宽松兼容）。
5. **沙箱不碰 UI/文件**：WebWorker 沙箱只计算；仅传标准化纯净数据（禁函数/DOM/循环引用）。
6. **模组版本契约**：module-addons 每次更新必须升级 manifest `module_version`；便携 Python 不改 PATH、不写注册表。
7. **双引擎一致性**：bkt_core.py / bkt-core.js 均属冻结区（8.2/10.1 红线）；改任一侧必须重跑 19 号双引擎一致性测试（diff=0）。

### 10.1 三条铁律（registry.py 文件头）

1. 对外接口必须注册进注册表，**禁止上层裸调用**底层全局函数；
2. 注册进表的计算函数必须是**纯函数**——输入全走参数、输出全靠 `return`、绝不读写全局状态；
3. 全局可变状态**只存在于 `state.py`**，对外一律返回**深拷贝**。

### 10.2 十八项红线（摘要）

| # | 红线 |
|---|---|
| 1 | **禁止修改 `bkt_core.py` 算法逻辑**（fit_skill/predict_skill/prob_to_grade/run_bkt 及四参数语义） |
| 2 | 禁止在 bkt_core 新增模块级可变全局（selftest `_check_purity` AST 拦截） |
| 3 | 禁止 bkt_core 内 import/读写 state.py 全局（默认数据由调用方传入） |
| 4 | 禁止上层裸调底层函数，唯一合法：`REG.call("接口名", ...)` |
| 5 | 禁止重复注册同名接口（registry 抛 ValueError） |
| 6 | 前端禁止直接修改 BKT 内部状态（只能 HTTP API；资源数据只进 DOM） |
| 7 | 全局状态只能由 state.py 持有（取默认一律 `state.defaults` 深拷贝） |
| 8 | 禁止通过快照反向修改状态（`_ReadOnlyView` 抛 TypeError） |
| 9 | 禁止把硬件/资源监视数据写入配置表或导出文件（隐私闸门强制剔除） |
| 10 | pretest 未放行（退出码≠0）禁止启动主程序 |
| 11 | 禁止绕过 selftest 结构自检 |
| 12 | 改前端（app.js/d3charts.js/vexport.js）极度谨慎，改后必须手动验证四弹窗/双标签/图表/单击浮层/三格式导出 |
| 13 | 新增图表类型必须在 d3charts.js 走 spec 中间层，禁止 app.js 直接拼 SVG |
| 14 | 导出功能必须经 VExport 与 prepareForExport 净化 |
| 15 | 新增接口/前端文件必须同步更新 selftest 的 REQUIRED_INTERFACES/STATIC_FILES/FRONTEND_MARKERS |
| 16 | 文档与代码不一致时，一律以代码为准 |
| 17 | `cache/` 快照仅供崩溃/断电恢复，**禁止手工编辑**；正式存档一律走 `exports/` 导出 |
| 18 | 新增 cache/exports 相关文件名必须过白名单正则（路径穿越/非法字符/同名覆盖一律拒绝） |

### 10.3 扩展开发规范

1. **新增功能优先放外围模块**（app.py 路由、config_io 配置字段、前端或新独立外围模块），不要动 bkt_core 既有算法函数。
2. **若必须扩展计算能力**：在 bkt_core **追加**新的 `@register` 纯函数（如 `bkt.new_feature`），输入全走参数、输出靠 return、不持全局状态。
3. **新增接口**用 `@register("前缀.名字", layer=..., desc=...)` 注册（layer 参考 core/state/io/monitor/cache），并同步更新 selftest。
4. **配置字段扩展**：导出（build_config_json）与解析（parse_config_json）必须成对修改；新增字段必须给默认值；字段名不得命中隐私闸门（含 cpu/gpu/memory/platform/serial）。
5. **新增文案**：前端 i18n.js 与后端 i18n.py 各自维护，中英键必须成对。
6. 跑验证：`py -3.12 selftest.py`（退出码 0=通过）→ 回归工具包 579 项。

---

## 第十一章 版本历史与演化

### 11.1 六阶段迭代主线

| 阶段 | 版本 | 主线 | 关键产出 |
|---|---|---|---|
| ① 评价扩展 | v2→v6 | 从"能算"到"能评" | 个人/编组统计 → 配置持久化 → JSON 配置 → 三档预警 + 图表 |
| ② 工程化 | v7→v9 | 从"能用"到"能发布" | 前端引用修复 → 全栈中英 i18n + 许可 + 启动器 → 启动前自检 pretest |
| ③ 体验打磨 | v10→v13 | 修 bug + 加图表 | 许可接受机制 → 点击穿透/动画修复 → rank 学生排序条形图 |
| ④ **架构基建** | **v100（v1.0.0）** | 重构分层 | 注册表 + 状态隔离 + 资源监视 + 结构自检 + 隐私闸门 |
| ⑤ 配置细化 | v110→v112 | 阈值细化 + 导出增强 | 全局 grades → 逐图表 grades → follow_warn 联动 |
| ⑥ 矢量图表化 | v120→v123 | 引擎换代 + 真矢量 + 交互 + 定版 | Chart.js→D3、渲染布局/PDF 精度、单击交互/导出净化、PDF 测试版声明 |
| ⑦ **许可协议更新** | **v124（v1.2.4）** | 合规补全 + 版本统一 | 中英双语分层开源授权协议（CC BY-NC-SA/MIT/第三方声明+4 条款+链接+双语勾选框）；六模块版本号统一 1.2.4 |
| ⑧ **许可协议修订** | **v125（v1.2.5）** | 修复用户反馈 4 点 | ① 协议正文中英双语**同屏**显示（不再跟随语言切换）；② 修复编号重复（"1.1."→"1."）；③ 勾选倒计时 5 秒→**10 秒**；④ 协议链接分两行 |
| ⑨ **快照缓存 / 崩溃恢复 / 导出管理** | **v130（v1.3.0）** | 新增 `cache.py`（9 接口）；事件驱动防抖 300ms 快照 + 闲置 60s 兜底（可关）；latest 覆写 + 毫秒时间戳滚动备份 15 份（自校验坏数据不落盘、路径穿越/非法名拦截）；防止崩溃默认开（sendBeacon 卸载保存，异常退出二次启动弹恢复提示）；导出配置表支持 JSON（新版 v3）/ CSV（旧版 v1）双格式并归档到 `exports/`（列表浏览/重命名）；UI 位于配置区下方虚线分隔；回归工具包新增 cache 测试（536 项全过） |
| ⑩ **v1.3.0 四 bug 修复** | **v131（v1.3.1）** | ① `saveSnapshotDebounced` 缺 `return` → 手动保存永远拿 undefined 报"未知错误"（实际已保存），补 `return await saveSnapshotInner(false)`；② 导出配置表不再直接落 Downloads——优先拉起**系统保存对话框**（File System Access API：可自选位置/重命名、仅限 json/csv、取消不算失败，不支持时降级原下载），仍归档 `exports/`；③ 确认弹窗被 `setTimeout(0)` 抢答导致 Promise 恒 false → 清除缓存/恢复快照"确认了但不执行"，改为 `showConfirm` 增加 `onCancel` 回调（取消按钮/点遮罩均走取消路径，新增 `cancelConfirm()`）；④ 快照备份条目缺收起按钮 → 新增展开/收起按钮（默认最新展开、备份折叠）。回归工具包 536 → **567 项 0 失败**（新增 17 号行为级回归） |
| ⑪ **迭代 v1.3.1 两项** | **v132（v1.3.2）** | ① 导出已走系统保存对话框 → **删除「导出文件」按钮、导出文件列表与重命名控件**（保留导出配置表/导入配置表；后端 exports_list/exports_rename 接口与归档保留）；② 快照列表不再每条单独按钮 → 改为**统一「全部展开 / 全部收起」按钮**（一键收起全部、再按展开全部，默认全部展开），删除 `toggleCacheItem`/`.cache-toggle`。回归工具包 567 → **578 项 0 失败** |
| ⑫ **收起语义修正** | **v133（v1.3.3）** | 「全部收起」语义修正：**收起 = 整条快照（含名称/标签/图标/操作按钮）全部折叠隐藏**（`.cache-item-btns` → `.cache-item`，样式 `.cache-item.collapsed{display:none}`）；「全部展开」恢复显示全部条目。回归工具包 578 → **579 项 0 失败** |

### 11.2 v1.2.4 变更明细（对照 v1.2.3）

| 文件 | 变更 |
|---|---|
| `static/index.html` | 许可弹窗结构重写：标题/副标题/说明/分层授权 3 条/使用条款 4 条/协议链接/双语勾选框 |
| `static/i18n.js` | zh/en 两字典许可键整体重写（20 键对齐）；勾选框为静态双语两行 |
| `static/style.css` | 新增 `.lic-agree-txt` 两行排列样式 |
| `app.py` / `config_io.py` | 版本号 1.2.3 → 1.2.4 |
| `registry.py` / `state.py` / `resmon.py` / `selftest.py` | 版本号 1.1.0 → 1.2.4（**修复历史版本号分裂缺陷 9.7**） |

**验证结论**：v1.2.4 全量回归 **448 项 0 失败**；`bkt_core.py` 哈希与 v1.2.3 完全一致（算法冻结延续）；selftest 结构自检 25 项通过；许可弹窗 jsdom 渲染验证 26 项通过（中英切换/双语勾选框/无未翻译键）。

### 11.3 v1.2.5 变更明细（对照 v1.2.4）

| 文件 | 变更 |
|---|---|
| `static/index.html` | 许可弹窗正文**静态中英双语同屏**（每条条款中英两行并排，去 `data-i18n` 语言切换）；去掉文案手写编号（编号仅由 `<ol>` 生成一次）；协议链接拆为两行（CC BY-NC-SA / MIT 各一行） |
| `static/i18n.js` | 协议正文键（lic_title/lic_sub/lic_intro/lic_ml*/lic_c*/lic_link/lic_agree 等 20 个）随静态化移除；界面文案键（lic_wait/lic_enter/lic_refuse/lic_refused_*）保留 |
| `static/style.css` | 新增 `.lic-zh`/`.lic-en` 中英行样式、标题/副标题双语子行样式、`.lic-link` 换行样式；渐变样式移至 `.lic-sub span` |
| `static/license.js` | `COUNTDOWN = 5` → `10`（v1.2.5 起 10 秒倒计时） |
| `app.py` / `config_io.py` / `registry.py` / `state.py` / `resmon.py` / `selftest.py` | 版本号 1.2.4 → 1.2.5（六处同步） |

**验证结论**：v1.2.5 全量回归 **448 项 0 失败**（含同步至 10 秒的许可倒计时断言）；selftest 结构自检 25 项通过；许可弹窗 jsdom 渲染验证 **22 项通过**（双语同屏/编号唯一/链接两行/倒计时 10/语言切换/字典清理）；`bkt_core.py` 哈希与 v1.2.4 完全一致（算法冻结延续）。

### 11.4 v1.3.0 变更明细（对照 v1.2.5）

| 文件 | 变更 |
|---|---|
| `cache.py` | **新增模块**（9 接口，layer="cache"）：`cache.save`（latest 覆写 + 毫秒时间戳滚动备份 15 份 + 自校验坏数据不落盘）、`cache.list`、`cache.preview`、`cache.clear`、`cache.status`、`cache.mark_clean`、`cache.export_save`（归档 exports/）、`cache.exports_list`、`cache.exports_rename`（白名单/穿越防护） |
| `app.py` | 版本号 1.2.5 → 1.3.0；`REG.autoload` 增加 cache 层；`cac.init(BASE_DIR)`；`/api/export_config` 支持 `?fmt=json\|csv` + 归档 exports/；新增 8 路由（cache_save/cache_list/cache_preview/cache_clear/cache_status/cache_mark_clean/exports_list/exports_rename），路由总数 12 → 20 |
| `selftest.py` | 版本号 1.3.0；`PY_CORE` 加 cache.py（8 个）；`REQUIRED_INTERFACES` 加 9 个 cache.*（共 19）；app.js 前端标记加 `markDirty`/`restoreSnapshot`/`refreshCacheList`/`refreshExportsList`（共 12）；`_check_registry` 触发模块加 cache |
| `static/index.html` | 配置区重写：导出格式下拉（JSON 新版 v3 / CSV 旧版 v1）、导出文件列表（`#exportsPanel`）、虚线分隔 `.cache-divider`、快照缓存区（防崩溃/闲置兜底开关、立即保存/清除/刷新按钮、`#cacheList`）；新增崩溃恢复弹窗 `#crashMask` 与快照预览弹窗 `#cachePreviewMask` |
| `static/app.js` | 版本 79KB→92KB：新增 `markDirty`（change 捕获委托 + 关键函数显式触发，防抖 300ms）、`saveSnapshotInner`（POST /api/cache_save）、60s 闲置兜底、`pagehide` sendBeacon 防崩溃、启动 `initCacheSystem` 崩溃检测、`refreshCacheList`/`previewSnapshot`/`restoreSnapshot`/`clearCache`、`toggleExports`/`refreshExportsList`/`renameExport`；`exportConfig` 支持格式选择 + 归档刷新 |
| `static/i18n.js` | zh/en 各新增 ~38 个键（导出格式/导出文件管理/快照缓存/崩溃提示/预览恢复等） |
| `static/style.css` | 新增 `.cfg-fmt`/`.cache-divider`（虚线）/`.cache-panel`/`.cache-list`/`.cache-item`/`.cache-tag`/`.cache-preview-tbl` 等样式，交互动画沿用 cubic-bezier 过渡 |
| `cache/`、`exports/` | 新增运行期目录（启动自动创建） |
| 版本号 | `cache.py` `__version__` 1.3.0；六处同步扩展为七处（app/config_io/registry/state/resmon/selftest/cache） |

**验证结论**：v1.3.0 全量回归 **536 项 0 失败**（原 448 + 新增 `tests/py/05_cache_interfaces.py` 28 项 + `tests/js/16_cache_ui.js` 60 项）；cache 接口 Flask test client 实测全过（含滚动备份/坏数据拦截/路径穿越拒绝/同名覆盖保护）；selftest 结构自检通过；jsdom 渲染验证 60 项通过；`bkt_core.py` 哈希与 v1.2.5 完全一致（算法冻结延续）。

### 11.5 v1.3.1 变更明细（对照 v1.3.0）

| 文件 | 变更 |
|---|---|
| `static/app.js` | **四 bug 修复**：① `saveSnapshotDebounced` 补 `return await saveSnapshotInner(false)`（手动保存不再报"未知错误"）；② `exportConfig` 优先 `_saveViaPicker()`（`window.showSaveFilePicker` 系统保存对话框，suggestedName + 类型限制 json/csv，`AbortError` 取消视为已处理，不支持时降级 `a[download]`）；③ 确认弹窗机制重构——`showConfirm` 增加第 5 参 `onCancel`，新增 `cancelConfirm()`（取消按钮与点遮罩统一走取消路径），移除 `setTimeout(res(false),0)` 抢答，`clearCache`/`restoreSnapshot` 传 onCancel；④ 快照列表新增展开/收起按钮 `.cache-toggle`（默认最新展开、备份折叠）+ `toggleCacheItem()` |
| `static/index.html` | 二次确认弹窗：遮罩去掉内联 `onclick="hideConfirm()"`（改由 JS 监听触发取消路径）；取消按钮 `onclick` 改为 `cancelConfirm()` |
| `static/style.css` | 新增 `.cache-toggle`（展开/收起按钮样式与 hover）与 `.cache-item-btns.collapsed`（折叠态隐藏操作按钮） |
| 版本号 | 七处 `__version__`/`APP_VERSION` 1.3.0 → 1.3.1（app/config_io/registry/state/resmon/selftest/cache） |
| 回归工具包 | `tests/js/16_cache_ui.js` 扩展 10 项 v1.3.1 修复断言（60→70）；新增 `tests/js/17_cache_fix_behavior.js`（21 项行为级回归：保存真实结果/系统保存窗/确认与取消路径/展开收起）；默认版本断言 1.3.0 → 1.3.1 |

**验证结论**：v1.3.1 全量回归 **567 项 0 失败**（536 + 16 号扩展 10 + 17 号新增 21）；selftest 结构自检通过；jsdom 行为验证 21/21 通过（① 手动保存拿到真实结果 ② 导出走系统保存窗且取消不算失败 ③ 确认后真正清除、取消不执行 ④ 展开/收起双向切换）；`bkt_core.py` 哈希与 v1.3.0 完全一致（算法冻结延续）。

### 11.6 v1.3.2 变更明细（对照 v1.3.1）

| 文件 | 变更 |
|---|---|
| `static/index.html` | **删除「🗂 导出文件」按钮与 `#exportsPanel`/`#exportsList`**（导出已走系统保存对话框）；**快照区新增统一按钮行**：`⇅ 全部展开`（`expandAllSnapshots()`）+ `⇵ 全部收起`（`collapseAllSnapshots()`） |
| `static/app.js` | **删除** `toggleExports()`/`refreshExportsList()`/`renameExport()` 与 `refreshExportsList()` 两处调用（exportConfig 归档提示后、initCacheSystem 启动时）；**删除** `toggleCacheItem()` 与逐条 `.cache-toggle` 渲染（快照默认全部展开）；**新增** `expandAllSnapshots()`/`collapseAllSnapshots()`（遍历 `#cacheList .cache-item-btns` 增删 `collapsed` 类） |
| `static/i18n.js` | **删除** 导出文件相关键 7 个（zh/en 成对：cfg_exports_btn/cfg_exports_title/exports_empty/exports_rename/exports_rename_prompt/exports_renamed/exports_rename_fail）；**新增** cache_expand_all/cache_collapse_all（zh/en 成对） |
| `static/style.css` | **删除** `.cache-toggle`（逐条按钮样式）；**保留** `.cache-item-btns.collapsed`（统一收起仍使用折叠类） |
| `selftest.py` | `FRONTEND_MARKERS["app.js"]`：`refreshExportsList` → `expandAllSnapshots`/`collapseAllSnapshots`（仍 12 标记） |
| 版本号 | 七处 `__version__`/`APP_VERSION` 1.3.1 → 1.3.2（app/config_io/registry/state/resmon/selftest/cache） |
| 回归工具包 | `tests/js/16_cache_ui.js` 重写为 83 项（移除导出文件列表/逐条按钮断言，新增统一按钮断言、`!includes` 删除断言、i18n 键删除断言）；`tests/js/17_cache_fix_behavior.js` ④ 段改为统一展开/收起行为（19 项）；默认版本断言 1.3.1 → 1.3.2 |

**验证结论**：v1.3.2 全量回归 **578 项 0 失败**（567 − 16 号 70 + 16 号重写 83 − 17 号 21 + 17 号更新 19 = 578）；selftest 结构自检通过；jsdom 行为验证通过（统一展开/收起双向、无逐条按钮、无导出文件列表）；`bkt_core.py` 哈希与 v1.3.1 完全一致（算法冻结延续）。后端 `cache.exports_list`/`cache.exports_rename` 接口保留（未破坏注册表/路由基线）。

### 11.7 v1.3.3 变更明细（对照 v1.3.2）

| 文件 | 变更 |
|---|---|
| `static/app.js` | `collapseAllSnapshots()`/`expandAllSnapshots()` 操作对象由 `.cache-item-btns` 改为 **`#cacheList .cache-item`（整条快照）**——收起=名称/标签/图标/操作按钮全部折叠隐藏，不再只是隐藏操作按钮 |
| `static/style.css` | `.cache-item-btns.collapsed{display:none}` 改为 **`.cache-item.collapsed{display:none}`**（整条隐藏） |
| 版本号 | 七处 `__version__`/`APP_VERSION` 1.3.2 → 1.3.3（app/config_io/registry/state/resmon/selftest/cache） |
| 回归工具包 | `tests/js/16_cache_ui.js` 扩展 2 项（85 项：收起对象 `.cache-item`、样式断言 `.cache-item.collapsed`、无 `.cache-item-btns.collapsed`）；`tests/js/17_cache_fix_behavior.js` ④ 段改为整条隐藏行为（18 项）；默认版本断言 1.3.2 → 1.3.3 |

**验证结论**：v1.3.3 全量回归 **579 项 0 失败**（578 + 16 号扩展 2 − 17 号调整 1 = 579）；selftest 结构自检通过；jsdom 行为验证通过（默认全部显示 → 收起整条隐藏 → 展开恢复）；`bkt_core.py` 哈希与 v1.3.2 完全一致（算法冻结延续）。

---

## 第十二章 已知缺陷与技术债务（v1.3.3 现状）

| # | 缺陷/债务 | 说明 |
|---|---|---|
| 9.1 | **~~README 严重滞后~~** | **v1.3.0 已修复**：README 已重写为中英双语版并随版本同步（v1.2.4 起不再滞后，v1.3.0 已包含许可修订说明） |
| 9.2 | **v2 README 未更新** | v2 的 README 与 v1 同尺寸 |
| 9.3 | **app.js 单文件仍偏大（91KB）** | v1.2.0 拆出 d3charts/vexport 后回落，v1.3.0/v1.3.1 因快照/导出管理逻辑增长，v1.3.2 移除导出文件列表/重命名后回落至 91KB，相对 v1 约 8 倍；维护者不熟悉 JS，改动需谨慎 |
| 9.4 | **pretest 装饰性依赖可能误阻断启动** | 检查 scipy/pandas/sklearn/pyBKT 但主程序只用 flask+numpy |
| 9.5 | **config_io.py 体积偏大（57.6KB）** | 阈值三级细化的序列化与校验共处一文件 |
| 9.6 | **PDF 导出中文被替换为「·」** | WinAnsi 限制；v1.2.3 起显式声明"PDF 测试版"；需中文用 SVG/PNG |
| 9.7 | **~~版本号分裂~~** | **v1.2.4 已修复**：六模块 `__version__` 全部 1.2.4（v1.2.3 及以前 registry/state/resmon/selftest 停在 1.1.0）；v1.3.0 延续六处同步 |
| 9.8 | **版本号不连续** | 目录缺 v4/v12/v113-v119 |
| 9.9 | **bkt_core.py 头部注释引用不存在的 bkt_first_run.py** | 注释遗留 |
| 9.10 | **selftest 只查结构不做功能断言** | 回归工具包已补齐行为级断言 |
| 9.11 | **快照备份上限 15 份、cache/ 非手工编辑对象** | v1.3.0 设计：滚动备份超 15 份自动删最旧（防磁盘膨胀）；`cache/` 内文件由程序自动维护，手工改动可能导致恢复失败——正式存档用 `exports/` 导出 |
| 9.12 | **exports/ 不再有 UI 入口** | v1.3.2 移除「导出文件」列表/重命名控件后，用户无法在界面内浏览归档文件；归档仍自动写入 `exports/`（`bkt_config_时间戳.json/.csv`），需自行到程序目录查看。属 v1.3.2 有意的精简（导出已走系统保存对话框），非缺陷 |

**关键约束速查**：

| 项 | 说明 |
|---|---|
| **PDF 汉字** | PDF 内置 Times 标准字体无中文字形，导出自动切英文标签（测试版）；需中文用 SVG |
| **GPU 使用率** | 核显无通用占用率接口，显示「不支持获取」而非报错 |
| **psutil** | 可选依赖，缺失时回退系统原生接口 |
| **隐私** | 硬件数据只进 DOM，落盘前 sanitize_snapshot 剔除，永不写入配置 |
| **.bat 编码** | 全部纯 ASCII——中文在 GBK 代码页下会被撕碎 |
| **离线** | D3、字体、图标全部本地内置，断网可运行 |

---

## 第十三章 English Version

### 13.1 Overview

Polar Blue Panther BKT (PBP_BKT) is a **local educational research tool** (v1.3.3). It takes students' 0/1 response data, runs **Bayesian Knowledge Tracing (BKT)** to estimate each student's knowledge mastery probability, and presents results as a text console (FakeShellOutput) plus **true-vector charts** (D3.js v7 SVG). Charts can be exported as PNG / SVG / PDF (editable vectors for academic papers). Fully offline.

**Design philosophy**: the BKT algorithm core (`bkt_core.py`) has been **frozen since v1** (hash-identical across 19+ versions, still true in v1.3.3); all iteration happens in peripheral engineering, front-end visualization and export modules. Backend (Python) computes, frontend (browser) renders, communicating via JSON APIs.

### 13.2 License (v1.3.3 current)

Multi-license declaration: core modules/visual assets/brand materials → **CC BY-NC-SA 4.0** (non-commercial); auxiliary utilities (resource monitor, self-check, pre-check, launcher, build scripts, offline fallback page) → **MIT**; third-party libraries (pyBKT MIT, Werkzeug BSD-3-Clause, D3.js ISC) called via API only. Four terms of use: strict non-commercial scope, attribution retention, share-alike for derivatives, disclaimer (research prototype, no warranty). Links: creativecommons.org/licenses/by-nc-sa/4.0 and opensource.org/licenses/MIT. Since v1.2.5 the dialog shows zh/en terms **side by side on the same screen** (non-duplicated numbering, license links on separate lines) with a **10-second** countdown before the consent checkbox is enabled; the consent checkbox itself is bilingual and stacked.

### 13.3 Dependency Stack

| Item | Role | Required |
|---|---|---|
| Python 3.12.x | Runtime | Yes |
| Flask | Local HTTP server | Yes |
| NumPy ≥1.26 | BKT numerics | Yes |
| scipy/pandas/sklearn/pyBKT | Declarative pre-check only | No (but pre-check blocks if missing) |
| psutil | Resource monitor priority source | Optional (auto fallback) |
| D3.js v7 (embedded) | Frontend vector chart engine | Bundled |

### 13.4 Module Map

- **bkt_core.py** (FROZEN): pure BKT functions — EM fit (`fit_skill`), recursion (`predict_skill`), grading (`prob_to_grade`), stats (`compute_stats`), warnings (`compute_warnings`). 8 registered interfaces.
- **app.py**: sole HTTP entry; 20 routes (/, license_status/accept/reset, defaults, gen, run, resources, version, export, export_config, import_config + 8 cache/export routes). FakeShell text generation with i18n lookup.
- **registry.py**: registration table; `REG.call` is the only call path; duplicate registration raises ValueError; 19 interfaces total (incl. 9 `cache.*`).
- **state.py**: single state owner; `DEFAULT_SEQS` (80 students × 8 items) + `DEFAULT_PARAMS` (PL0=.30, Pt=.15, Pg=.20, Ps=.10); deep-copy read-only snapshots.
- **config_io.py**: JSON (v3) / CSV (v1) config build/parse with field-path validation; privacy gate strips cpu/gpu/vram/memory/platform/serial before export.
- **resmon.py**: static hardware info (cached once) + dynamic usage (differential sampling); graceful degradation; display-only, never persisted.
- **selftest.py**: AST structure check — files, syntax, layer purity, required interfaces (19), frontend markers (12).
- **pretest.py**: environment pre-check (Python 3.12, deps, HTML5) with heartbeat-based release; exit codes 0/1/2/3.
- **Frontend**: index.html (skeleton; license dialog body is static zh/en same-screen since v1.2.5; config area has export/import config + snapshot cache since v1.3.0; the export-file list/rename controls were **removed in v1.3.2**), app.js (91KB main logic + snapshot/crash-recovery, HIGH RISK; unified expand/collapse-all buttons since v1.3.2, whole-item collapse since v1.3.3), d3charts.js (spec middle-layer + SVG render), vexport.js (SVG/PDF/PNG export), i18n.js (zh/en dictionary, UI strings only), license.js (10s countdown + dual-record consent), style.css.

### 13.5 Data Flow

User edits left panel → click "Run BKT" → `buildPayload()` → `POST /api/run` → `REG.call("bkt.stats")` (EM fit per module → recursion → grading → stats) + `REG.call("bkt.warn")` → JSON {ok, log, log_cls, result, warn} → frontend renders FakeShell lines (warning rows colorized) and charts via `D3Charts.buildSpec/render` → export via `VExport` (SVG/PDF) or backend CSV.

### 13.6 Deployment

Windows, Python 3.12.x. `py -3.12 -m pip install flask numpy` (+ optional scipy pandas scikit-learn pyBKT for full pre-check). Launch: double-click `run.bat` (pre-check → app.py → browser at 127.0.0.1:5000), or `py -3.12 app.py`, or launcher.pyw / packaged exe. Optional packaging: `build.bat` → `dist\PolarBluePanther_BKT.exe` (launcher only; target machine still needs Python + deps).

### 13.7 Troubleshooting Quick Table

| Symptom | Likely module | Don't touch |
|---|---|---|
| Python backend error | pretest (deps) / app.py routes | bkt_core.py |
| Weird BKT results | input data / imported config (config_io) | bkt_core EM/recursion |
| Page won't open | port 5000 occupied / Python missing / static files missing | static/d3.min.js |
| Charts fail to draw | d3charts.js / d3.min.js | d3charts.js, app.js |
| Export PNG/SVG/PDF broken | vexport.js / browser download blocked | vexport.js |
| PDF Chinese shows "·" | known WinAnsi limitation (test build) — use SVG/PNG | — |

### 13.8 Regression

Three-level: selftest (AST structure) → pretest (environment) → RegressionKit (**579 assertions, 0 failures on v1.3.3**; run with `py -3.12`, version assertion overridable via `PBP_EXPECT_VER=1.3.1`; license countdown assertions synced to 10s; 16_cache_ui extended with whole-item collapse assertions + 17_cache_fix_behavior updated).

### 13.9 Red Lines (summary)

Never modify `bkt_core.py` algorithms; never bypass `REG.call`; no module-level mutable globals outside `state.py`; frontend never touches backend state directly; privacy gate must strip hardware data before any export; pre-check exit code 0 required to launch; document-vs-code conflicts always resolved in favor of code.

### 13.10 Known Defects (v1.3.2)

### 13.10 Known Defects (v1.3.3)

**README no longer outdated (9.1 FIXED in v1.2.4/v1.3.0)**; app.js still large at 91KB (9.3); pre-test declarative deps may block startup (9.4); config_io large (9.5); PDF Chinese unsupported (9.6); **version-number split FIXED in v1.2.4, carried into v1.3.0** (9.7); non-continuous version numbers (9.8); stale comment referencing bkt_first_run.py (9.9); selftest is structure-only (9.10, mitigated by RegressionKit); snapshot cache backups capped at 15 and not for hand-editing (9.11, new in v1.3.0); exports/ has no UI entry since v1.3.2 (9.12, intentional simplification — archiving still auto-writes into exports/).

---

*本手册基于 v1.3.3 源码（`bkt_app_v133\bkt_app\`）、顶层架构文档、独立校验清单、版本演化分析报告与回归工具包实测撰写；可对照《project_arch 校验清单》逐条核实。*


---

## 11.4 v2.4.2 变更明细（对照 v2.4.1）

### 一、内核独立化（架构）
- BKT 推理内核独立为 `panther-bkt-core/` 目录，与主程序 exe 同级，是**独立 Flask 服务（127.0.0.1:5001，本地隔离）**。主程序只通过本地 HTTP 端口调用内核，不再 `import`、不拷贝、不同进程，**客户端与内核是两个完全独立的程序**（二者各自独立授权；内核自 v2.4.3 起为 PBP 私有闭源许可）。
- 内核可单独命令行使用：`core_cli.py` 支持 `--version`、`info`、`run --input X.json`（兼容 mini-io 与原生 `{modules}` 两种 JSON、兼容带 BOM 的记事本文件）、`serve`。
- Pre-test 把内核列为**强制项**：未加载任何内核会报「⛔ 错误！您的 PBP 程序未加载任何内核！」并退出；内核被识别为独立 `kernel_core`，不会再被当成插件。

### 二、可编辑学号（W3）
- 主数据网格首列学号可直接改。规则：**字母前缀可缺省、必须以数字结尾**，如 `A01`、`S27`、`502`、`001`；不接受纯字母、`1A2`、`A-1` 或空串；长度 ≤16。
- 非法或重复学号会自动回退原号并提示；新增学生学号自动顺延。导出的 JSON/CSV 携带名册，回导时自定义学号不会错位。

### 三、容量扩容与防卡顿（W4/W5）
- 学生上限扩到 **1024**，组块 / 每项数 / 编组上限扩到 **2048**。
- 超过一页（200 行 × 60 列）的大数据网格改为分页显示，翻页按模块各自记忆，不再覆盖表头/数据行。
- 单次把学生数/项数/组块数改大 **超过 200**（Δ>200，防手滑多打一个 0）时弹出二次确认，低配机可选择取消；手动导入大配置同样拦截，崩溃恢复不拦截。

### 四、官方 Addon
- Eternal-Sofia 升级 v0.2.0：新增 Eye-Of-Sleuth 视觉插件、思考开关、流式输出、GPU 检测与多模型切换。
- 新增 Panther-Paw v0.1.0：OMR 答题卡 / 阅卷平台 Excel / 匿名电子阅卷三通道，采集台模板可配置（学号、题目、选项、客观/主观均自由编辑）。

### 五、自检与稳定性
- `selftest.py` 新增 v2.4.2 一致性检查（上限/闸门/种子/学号规则/内核版本，含正反例）。
- 修复：学号修改误调不存在的 `renderAll`（已改为 `render()`）、若干源码文件 BOM 导致 Pre-test 报 U+FEFF、内核同进程死回退清理、网格分页状态切模块串用。
- 内核退化保护（v2.4.1）在 v2.4.2 保持：**全错→0.0252 不及格、全对→0.999997 优秀**（见 §4.4b）。
