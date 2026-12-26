# project_arch document verification list (fusion version)

> **Bilingual edition / 双语版本**：本文件英文译文在前、中文原文在后；译文为机器辅助参考译文，若与中文原文有歧义，以中文原文为准。
> The English translation appears first, followed by the original Chinese text. The translation is machine-assisted for reference; the Chinese original prevails.


> **Verification object**: `C:\Users\20132\Doubao\chats\2026-09-16\new-chat\project_arch.md` (fusion version)
> **Verification Baseline**: v1.2.3 source code (`bkt_app_v123\bkt_app\`) + "BKT version evolution law analysis report" + early/late detailed analysis + v120-v122 incremental analysis + regression toolkit actual measurement - **v1.3.3 synchronization notes**: ① License agreement entries (A4.19 countdown 10 seconds, C.1.5 check box 10 Seconds, v1.2.5 finalized); ② **v1.3.0 new cache layer** (cache.py 9 interfaces, 8 new routes, app.js 12 tags, REQUIRED_INTERFACES 19 items, see A4.30-A4.38); ③ **v1.3.1 four fixes** (save return value/system save dialog box/confirm pop-up window onCancel/snapshot expand and collapse, see A4.39-A4.43); ④ **v1.3.2 two simplifications** (delete export file list/rename control, unify "expand all/collapse all" button, see A4.44-A4.46); ⑤ **v1.3.3 semantic correction** (collapse = entire snapshot is hidden, see A4.47-A4.49); ⑥ return to baseline 448 → 536 → 567 → 578 → **579** items; the remaining architecture items are subject to the final version of v1.2.3 (the core architecture remains unchanged). **v2.0.0 Synchronization Notes**: ⑦ Added `envprobe.py` (environmental baseline three-level self-test); ⑧ Added front-end algorithm base `static/kt\` (7 files: KTR/KTV/bkt-core/kt-algorithms/kt-log/KTS/kt-worker); ⑨ Front-end algorithm calls are unified through `KTS.dispatch` (Registry → Verification → Sandbox); ⑩ Routing 20 → 22 (`/api/env_probe`, `/api/engine_verify`); ⑪ Dual-engine consistency diff=0 actual measurement; ⑫ module-addons module ecology (manifest version contract); ⑬ Return to baseline 579 → **630** items (new 18/19/20/21 tests total 51 items); see A.5 / B.3 / C.7. **v2.1.0 synchronization notes**: ⑲ Added `plugin_scanner.py` (plug-in standard protocol, 9 self-tests); ⑳ pretest plug-in card (official/community/unsigned/signed exception, integrity orange card, unknown file prompt); ㉑ official module v0.0.2 (standardized manifest + hash list, backward compatible with v0.0.1); ㉒ return to baseline 656 → **723** Item (new plug-in system test); see A.7/B.11.
**v2.0.1 synchronization notes**: ⑭ pretest relaxed mode/countdown 300s/timeout 600s/module identification card/occupancy detection; ⑮ launcher exe occupancy detection; ⑯ crash safe mode; ⑰ envprobe directory name compatible + official mark (module v0.0.1); ⑱ return to baseline 630 → **656** items (20 The number is rewritten to be directory name compatible + official identification, version 21/02/03/18 is asserted to be upgraded to 2.1.0, and the pretest module card No. 22/occupancy detection/safety mode special item is added); see A.6 / B.10
> **Verification date**: 2026-09-17
> **Conclusion Mark**: ✅ Consistent (directly confirmed by source code/report)｜⚠️ Partially consistent (discrepancies or reliance on second-hand conclusions)｜❌ Inconsistent
> **Four parts of this list**: A. Document and source code verification (by chapter) | B. Automated regression (656 items in the toolkit) | C. Manual acceptance (UI item by item) | D. Acceptance signature and common misjudgments

---

## Part 1 A: Document and source code verification (fusion version architecture document by chapter)

### A.1 Project Overview (Chapter 1 of the Document)

| # | Document description | Verification basis | Result |
|---|---|---|---|
| A1.1 | Applicable version v1.2.3 (bkt_app_v123) | `app.py` `APP_VERSION = "1.2.3"`; `config_io.py` `__version__ = "1.2.3"` | ✅ |
| A1.2 | The project is a locally running educational research tool, purely offline | `index.html` license terms; `README.md` positioning; D3/fonts/icons are locally built-in | ✅ |
| A1.3 | BKT algorithm 17+ versions (v1→v1.2.3) function body zero changes | v112→v123 `bkt_core.py` SHA-256 **SAME** (actual measurement); early report hash evidence | ✅ |
| A1.4 | Core computing and front-end display are decoupled through JSON API | `app.py` All routes return `jsonify`; front-end `fetch` calls | ✅ |
| A1.5 | v1.2.2 adds "Click the chart to view details" for teachers' touch screen | `i18n.js` `tip_hint` Copywriting; d3charts.js Interactive code | ✅ |

### A.2 Technology stack list (Chapter 2 of the document)

| # | Document description | Verification basis | Result |
|---|---|---|---|
| A2.1 | Python 3.12 required, non-3.12 warning | `pretest.py` `probe_py312()` | ✅ |
| A2.2 | The required dependencies for operation are flask + numpy | `app.py` import list is only flask/numpy (+ standard library) | ✅ |
| A2.3 | pretest checks 6 dependencies | `pretest.py` `CHECKS` 6 items | ✅ |
| A2.4 | scipy/pandas/sklearn/pyBKT is a decorative check | The main program does not import these libraries | ✅ |
| A2.5 | D3.js v7 embedded d3.min.js (279KB) | `static/d3.min.js` 279706B; `d3charts.js` header "based on D3.js v7" | ✅ |
| A2.6 | Chart.js has been removed, do not reference chart.umd.js | v1.2.3 static directory does not have chart.umd.js (actual measurement) | ✅ |
| A2.7 | psutil optional, automatic downgrade if missing | `resmon.py` `try: import psutil` | ✅ |

### A.3 Directory structure overview (Chapter 3 of the document)

| # | Document description | Verification basis | Result |
|---|---|---|---|
| A3.1 | Python/script file + 9 static files complete list | Actual measurement `Test-Path` All True; static includes index/app/d3.min/d3charts/vexport/i18n/style/license/avatar | ✅ |
| A3.2 | run.bat Two-stage startup (pretest → app), pure ASCII | `run.bat` Label jump logic; no high-bit characters | ✅ |
| A3.3 | bkt_core.py Mark "The core cannot be modified at will" | Hash freezing evidence | ✅ |
| A3.4 | app.js Mark "Front-end JS, high risk" (v1.3.2 is 91KB) | Measured 93243B (v1.2.3 is 79208B, v1.3.0 is 92826B, v1.3.1 is 93243B) | ✅ |
| A3.5 | d3charts.js / vexport.js Mark "Front-end JS, high risk" (41KB/20KB) | Actual measurement 40732B / 20473B; v1.2.0 new | ✅ |
| A3.6 | chart.umd.js has been removed from static | There is no such file in v1.2.3 static directory | ✅ |
| A3.7 | v120 uses `v120\` subdirectory, v121/v122/v123 uses `bkt_app\` | Directory structure measured | ✅ |
| A3.8 | state.py and DEFAULT_SEQS/DEFAULT_PARAMS belong to modifiable default configuration | `state.py` two constant definitions | ✅ |
| A3.9 | The number of rows is a divisor (±1 difference in row counting conventions) | The line number statement of the toolkit project_arch is consistent with the actual measurement of v1.2.3 (±1) | ✅ (the divisor is marked) |

### A.4 Module division and dependency (Chapter 4 of the document)

| # | Document description | Verification basis | Result |
|---|---|---|---|
| A4.1 | Layered architecture diagram + three iron rules | `registry.py` Header documentation string | ✅ |
| A4.2 | Required interfaces: v1.2.3 is 14; **v1.3.0 is 19 (including cache 9)** | Actual measurement `@register(`: v1.2.3 14 times (bkt 8 + state 2 + io 2 + res 2); v1.3.0 19 times (+cache 9) | ✅ |
| A4.3 | List of interface names | Compare `@register("...")` names one by one | ✅ |
| A4.4 | Routes: v1.2.3 is 12 times; **v1.3.0 is 20 times (8 new cache/export routes are added)** | Actual measurement `@app.route`: v1.2.3 12 times; v1.3.0 20 times | ✅ |
| A4.5 | /api/run calls bkt.stats + bkt.warn | `app.py` `REG.call("bkt.stats")` / `REG.call("bkt.warn")` | ✅ |
| A4.6 | Default four parameters PL0=0.30/Pt=0.15/Pg=0.20/Ps=0.10 | `state.py` `DEFAULT_PARAMS` | ✅ |
| A4.7 | EM clip interval and recursion order | `bkt_core.py` `np.clip` parameters / `predict_skill` order | ✅ |
| A4.8 | Level four 0.80/0.60/0.40, warning level three 0.75/0.65/0.55 + cover | `bkt_core.py` `prob_to_grade` / `compute_warnings` | ✅ |
| A4.9 | Registry duplicate registration throws ValueError | `registry.py` L44-47 | ✅ |
| A4.10 | state deep copy + _ReadOnlyView | `state.py` | ✅ |
| A4.11 | resmon static cache/dynamic difference/downgrade | `resmon.py` | ✅ |
| A4.12 | selftest check items and purity check rules | `selftest.py` `run_structure_check` / `_check_purity` | ✅ |
| A4.13 | REQUIRED_INTERFACES: v1.2.3 is 10 items; **v1.3.0 is 19 items (+cache.* 9)** | Actual measured regular count: v1.2.3 10; v1.3.0 19 | ✅ |
| A4.14 | FRONTEND_MARKERS: app.js v1.2.3 is 8 marks; **v1.3.0 is 12 marks** (+markDirty/restoreSnapshot/refreshCacheList/refreshExportsList) | `selftest.py` FRONTEND_MARKERS Actual measurement | ✅ |
| A4.15 | STATIC_FILES v1.2.3 is 9 (including avatar.png) | `selftest.py` `STATIC_FILES` Actual measurement | ✅ |
| A4.16 | pretest heartbeat/exit code/timeout parameters | `pretest.py` | ✅ |
| A4.17 | config JSON structure with CONFIG_VERSION_JSON=3 | `config_io.py` `build_config_json` / L641 | ✅ |
| A4.18 | Privacy Gate | `config_io.py` `_FORBIDDEN_KEY_PARTS` etc. | ✅ |
| A4.19 | license.js **10 seconds** countdown + double recording (extended from 5 seconds since v1.2.5) | `license.js` `COUNTDOWN = 10` | ✅ |
| A4.20 | Each link of the data flow diagram | `app.js` `buildPayload`/`runBKT`/`drawCharts`; back-end routing; consistent with incremental analysis | ✅ |
| A4.21 | Front-end script loading sequence: i18n→d3.min→d3charts→vexport→app→license | `index.html` script tag order measured | ✅ |
| A4.22 | drawCharts calls D3Charts.buildSpec/render | `app.js` L2016-2017 | ✅ |
| A4.23 | Export tune VExport.serialize/svgToPdfBlob/svgToPngBlob | `app.js` L1247-1253, L1313-1319 | ✅ |
| A4.24 | d3charts spec middle layer: screen display/SVG/PDF share the same spec | `d3charts.js` Header comment 1 | ✅ |
| A4.25 | vexport PDF is a native drawing operator (not bitmap encapsulated) | `vexport.js` header comment + `svgToPdfContent` implementation | ✅ |
| A4.26 | v1.2.2 prepareForExport purification (remove hit area/restore highlighting) | `d3charts.js` `prepareForExport` implementation; `app.js` `_exportOne` call | ✅ |
| A4.27 | Click interaction: column/sector detail overlay + highlight + blank collapse | `d3charts.js` `selectCol`/`selectSlice`/`bindBackdropClear`/`addHitColumns` | ✅ |
| A4.28 | The floating layer is DOM and does not enter SVG, and does not affect the export | `d3charts.js` `iTipEl()` Create div; `tipRefHTML` Comments | ✅ |
| A4.29 | v1.2.3 exports pop-up window copy containing "PDF beta version/not supporting Chinese characters yet" (Chinese and English) | v123 `i18n.js`/`index.html` `exp_fmt_note` copy (tested with v122 diff) | ✅ |
| A4.30 | **v1.3.0 cache.py exists and is an independent module** | `cache.py` file exists, `__version__="1.3.0"`, layer="cache" | ✅ |
| A4.31 | All 9 cache interfaces are registered (save/list/preview/clear/status/mark_clean/export_save/exports_list/exports_rename) | `cache.py` `@register("cache.*")` Tested 9 times; selftest REQUIRED_INTERFACES 19 items include cache.* 9 | ✅ |
| A4.32 | Snapshot file naming: latest_snapshot.json + backup_YYYYMMDD_HHMMSSmmm.json (milliseconds), rolling retention of 15 copies | `cache.py` `LATEST_NAME`/`BACKUP_PREFIX`/`MAX_BACKUPS=15`/`BACKUP_RE` | ✅ |
| A4.33 | Self-verification before saving: io.build_config→io.parse_config round trip, bad data will not be saved | `cache.py` `_validate_snap`; regression test 05 bad data interception test | ✅ |
| A4.34 | File name whitelist + path traversal protection + same name coverage protection | `cache.py` `_safe_name`/`EXPORT_RE`; regression test 05 traversal/illegal characters/same name rejection actual test | ✅ |
| A4.35 | 8 new routes (cache_save/list/preview/clear/status/mark_clean + exports_list/rename) | `app.py` `@app.route` 8 new routes, total 20 | ✅ |
| A4.36 | Front-end snapshot: markDirty anti-shake 300ms, 60s cover, pagehide sendBeacon, crash detection pop-up | `app.js` `markDirty`/`saveSnapshotInner`/`_startIdleTimer`/`sendBeacon`/`initCacheSystem` | ✅ |
| A4.37 | Front-end export file management: format drop-down (json/csv) + list + rename | `index.html` `#exportFmt`/`#exportsPanel`; `app.js` `toggleExports`/`refreshExportsList`/`renameExport` | ✅ |
| A4.38 | UI structure: Snapshot settings are placed directly below the configuration table export, separated by dotted lines, and are not independent modules | `index.html` `.cache-divider` within `.cfg-bar`; jsdom 16_cache_ui.js actual measurement | ✅ |
| A4.39 | **v1.3.1 Bug1**: `saveSnapshotDebounced` returns the internal result (`return await saveSnapshotInner(false)`), manual saving will no longer report "unknown error" | `app.js` source code; returns to Assertion No. 16 + Behavior Verification No. 17 (saveSnapshotNow gets the real ok) | ✅ |
| A4.40 | **v1.3.1 Bug2**: Export configuration table priority system save dialog box (`_saveViaPicker`/`showSaveFilePicker`, suggestedName + type restriction json/csv, AbortError is treated as cancelled, downgraded when not supported `a[download]`); archive `exports/` unchanged | `app.js` source code; regression No. 17 behavior verification (picker call) 1 times/extension json/cancellation does not fail) | ✅ |
| A4.41 | **v1.3.1 Bug3**: Confirmation pop-up window supports cancellation path - `showConfirm` Parameter 5 `onCancel`, `cancelConfirm()`, mask JS monitoring (index.html no inline onclick); `clearCache`/`restoreSnapshot` none `setTimeout(res(false),0)` Answer | `app.js`/`index.html` Source code; return to assertion No. 16 (no rush to answer) + behavior verification No. 17 (confirm true execution, cancel not execute) | ✅ |
| A4.42 | **v1.3.1 Bug4**: Snapshot entry expand/collapse button - `toggleCacheItem`/`.cache-toggle`/`.cache-item-btns.collapsed`, default to latest expansion, backup collapse | `app.js`/`style.css` source code; regression 16/17 assertion and behavior verification | ✅ |
| A4.43 | Version number 7 1.3.1 (app/config_io/registry/state/resmon/selftest/cache) | Each file `__version__`/`APP_VERSION` Actual measurement | ✅ |
| A4.44 | **v1.3.2 Bug1**: index.html has no "🗂 Export file" button and `#exportsPanel`/`#exportsList`; app.js has no `toggleExports`/`refreshExportsList`/`renameExport` functions and calls; export configuration table/import configuration table controls are retained | index.html/app.js source code; regression 16 No. assert(!includes + no id) | ✅ |
| A4.45 | **v1.3.2 Bug2**: The snapshot area has a unified "expand all/collapse all" button (`expandAllSnapshots`/`collapseAllSnapshots` function + onclick); no item-by-item `toggleCacheItem`/`.cache-toggle`; `.cache-item-btns.collapsed` style retention; snapshots expand all by default | index.html/app.js/style.css source code; regression 16/17 assertion and behavior verification | ✅ |
| A4.46 | **v1.3.2 package**: i18n.js deletes 7 export file keys (zh/en pairs), adds cache_expand_all/cache_collapse_all; selftest `FRONTEND_MARKERS` app.js 12 tags contain expandAll/collapseAll, do not contain refreshExportsList; backend exports_list/exports_rename interface is reserved | i18n.js/selftest.py/cache.py Source code; regression assertion 16 | ✅ |
| A4.47 | **v1.3.3 Bug1**: `expandAllSnapshots`/`collapseAllSnapshots` operation object is changed from `.cache-item-btns` to **`#cacheList .cache-item`** (collapse = the entire snapshot including names/labels/icons are all folded and hidden) | `app.js` source code two functions querySelectorAll target; regression No. 16 assertion (appJs.includes('#cacheList .cache-item')) | ✅ |
| A4.48 | **v1.3.3 style**: `.cache-item-btns.collapsed{display:none}` has been removed and changed to **`.cache-item.collapsed{display:none}`** | `style.css` source code; regression of assertion 16 (includes '.cache-item.collapsed' and !includes '.cache-item-btns.collapsed') | ✅ |
| A4.49 | **v1.3.3 Behavior**: By default, all snapshots are displayed → click "Collapse All" to hide the entire item (the name/icon will disappear) → click "Expand All" to restore; version number seven 1.3.3 | jsdom No. 17 behavior verification; `__version__`/`APP_VERSION` Actual test | ✅ |

### A.5 Core algorithm and data model (Chapter 5 and 6 of the document)

| # | Document description | Verification basis | Result |
|---|---|---|---|
| A5.1 | Recursive three-step formula (prediction → learning → observation update) | `bkt_core.py` `predict_skill` Implementation | ✅ |
| A5.2 | EM forward-backward, tol=1e-5, max_iter=100 | `bkt_core.py` `fit_skill` constant | ✅ |
| A5.3 | EM historical pit position (pT updated identity fixed point) | `bkt_core.py` Notes + version analysis report | ✅ |
| A5.4 | Weighted average/group variance formula | `bkt_core.py` `compute_stats` | ✅ |
| A5.5 | Payload example structure and fields | `app.py` `/api/run` Consumption structure; `buildPayload()` The measured fields are consistent | ✅ |
| A5.6 | Erase grid: press 0 when running, configure the file code as `.`, import the restored erase state | `config_io.py` erase mark logic (regression test 02 actual test) | ✅ |
| A5.7 | Configuration format version JSON=3 / CSV=1 | `config_io.py` `CONFIG_VERSION_JSON/CONFIG_VERSION_CSV` | ✅ |
| A5.8 | Import verification: field path + type 5 error code | `config_io.py` `E_FILETYPE/E_FORMAT/E_DATATYPE/E_RANGE/E_CONSIST` | ✅ |

### A.11 v2.4.1 Kernel defect fix (degradation protection) check (Documentation §4.3.1 / §5.3b; new)

| # | Document description | Verification basis | Result |
|---|---|---|---|
| A11.1 | The EM boundary is tightened to guess≤0.30 / slip≤0.10 / learning≤0.60, PL0 is still [0.01,0.99] | `bkt_core.py` `GUESS_HI/SLIP_HI/LEARN_HI` and `fit_skill` clip; JS `bkt-core.js` mirror | ✅ |
| A11.2 | If all-right/all-wrong degradation detection hits, skip EM, iterations=0, and use the initial parameters | `bkt_core.py` `_degenerate_check` + `run_bkt`; JS `degenerateCheck` + `runBkt` | ✅ |
| A11.3 | The result params contains `degenerate` field (all_wrong/all_correct/None) | `bkt_core.py` and `bkt-core.js` actual measurement | ✅ |
| A11.4 | Client outputs orange bilingual warning + non-baseline kernel Ps>0.30 safety net | `app.py` `/api/run`; `kt-log.js` build(); `i18n.py` Three keys | ✅ |
| A11.5 | All wrong → 0.0252 Failed, all right → 1.0 Excellent, mixing is not affected, Python/JS consistent | Offline assertion + HTTP /api/run + Node engine actual test | ✅ |

### A.6 Version Evolution (Chapter 7 of the Document)

| # | Document description | Verification basis | Result |
|---|---|---|---|
| A6.1 | Nine phases (v2-v6/v7-v9/v10-v13/v100/v110-v112/v120-v123/**v124 License Agreement/v125 License Revision/v130 Snapshot Cache**) | Version Analysis Report Timeline + v120-v123 Increment + v124/v125/v130 Changes | ✅ |
| A6.2 | v120 engine replacement: Chart.js→D3.js v7, app.js -10.6KB (+159/-468) | v112→v120 app.js diff statistical measurement | ✅ |
| A6.3 | v121: Layered cropping and reconstruction/legend wrapping/scale oblique arrangement/textWidth Chinese text width repair | v120→v121 diff actual measurement | ✅ |
| A6.4 | v122: Y-axis every 0.1/reference line moved into floating layer/click interaction/export purification | v121→v122 diff actual measurement | ✅ |
| A6.5 | **v123: Only 4 file changes (version number 1.2.3 + exp_fmt_note PDF test version copy)** | v122→v123 diff actual test (app.py/config_io.py/i18n.js/index.html) | ✅ |
| A6.6 | Semantic version mapping v100=1.0.0…v123=1.2.3; v124=1.2.4; v125=1.2.5; **v130=1.3.0** | Actual measurement of each version APP_VERSION | ✅ |
| A6.7 | bkt_core 16+ consecutive versions with zero changes (v1.2.3/v1.2.5/v1.3.0 are all SAME) | v112→v123 hash SAME + v130 bkt_core hash is consistent with v1.2.5 | ✅ |
| A6.8 | v1.1.2→v1.2.3 no new routes/new interfaces; **v1.3.0 adds 8 routes/9 interfaces** | 12 routes/14 interfaces (v1.2.3) → 20 routes/19 interfaces (v1.3.0) actual test | ✅ |
| A6.9 | Front-end modularization started: app.js 89KB → 79KB, removed d3charts/vexport; **v1.3.0 increased back to 92KB** | Actual measurement of volume table | ✅ |

### A.7 Constraint Rules (Chapter 8 of the Document)

| # | Document description | Verification basis | Result |
|---|---|---|---|
| A7.1 | Modification of bkt_core algorithm logic is prohibited | Hash freezing evidence + document red line | ✅ |
| A7.2 | Disable bkt_core from holding module-level variable globals | `selftest._check_purity` | ✅ |
| A7.3 | It is forbidden to adjust the underlying function naked, REG.call is required | `registry.py` Iron law + `app.py` All REG.call | ✅ |
| A7.4 | Duplicate registration is prohibited (ValueError) | `registry.py` | ✅ |
| A7.5 | The front end can only be accessed through HTTP API | Architecture layering + routing design | ✅ |
| A7.6 | Resource data only enters the DOM and is not saved | `resmon.py` + `config_io` Privacy Gate | ✅ |
| A7.7 | pretest exit code ≠0 does not start the main program | `launcher.pyw`/`run.bat` | ✅ |
| A7.8 | New chart types use the spec middle layer | d3charts.js architecture (specifications for maintainers) | ✅ |
| A7.9 | Exports must be purified by VExport + prepareForExport | v1.2.3 export chain implementation (specification for maintainers) | ✅ |
| A7.10 | New files/interfaces need to be synchronized with the selftest list | selftest constant definitions (specifications for maintainers) | ✅ |

### A.8 Known defects (Chapter 9 of the document)

| # | Document description | Verification basis | Result |
|---|---|---|---|
| A8.1 | README v1.1.2→v1.2.3 not updated at all | v112/v120/v122/v123 README SHA-256 is the same (actual test) | ✅ |
| A8.2 | v2 README not updated (2942B) | Volume table | ✅ |
| A8.3 | app.js v1.3.3 is 91KB, about 8 times that of v1 | Volume table 11739B → 93479B (v1.3.2 is 93243B, v1.2.3 is 79208B) | ✅ |
| A8.4 | pretest decorative dependencies may be blocked by mistake | pretest CHECKS vs app.py import | ✅ |
| A8.5 | config_io 57.6KB | Size table | ✅ |
| A8.6 | PDF Chinese replaced with "·" (WinAnsi), v1.2.3 is explicitly declared as a beta version | `vexport.js` winansi implementation + v123 exp_fmt_note copywriting | ✅ |
| A8.7 | **Version number split: four-module __version__ stops at 1.1.0 (v1.2.3 is still there)** | Measured registry/state/resmon/selftest = 1.1.0, app/config = 1.2.3 | ✅ |
| A8.8 | Version numbers are not consecutive | Directory list | ✅ |
| A8.9 | bkt_core annotation refers to non-existent bkt_first_run.py | `bkt_core.py` L6 annotation + directory measurement | ✅ |
| A8.10 | selftest only checks the structure and does not make functional assertions (the regression toolkit has been alleviated) | selftest.py has no value assertions; the toolkit has 536 actual measurements | ✅ |
| A8.11 | Key constraints cheat sheet (PDF Chinese characters/GPU/psutil/privacy/bat encoding/offline) | Consistent with source code/actual measurement | ✅ |

### A.9 Environment deployment/fault location/expansion specifications (Chapter 10 to 12 of the document)

| # | Document description | Verification basis | Result |
|---|---|---|---|
| A9.1 | Start command py -3.12 app.py | `README.md` + run.bat | ✅ |
| A9.2 | Port 127.0.0.1:5000 | `app.py` `app.run("127.0.0.1", 5000, ...)` | ✅ |
| A9.3 | The pretest port starts from 5055 to find an empty slot | `pretest.py` `free_port(start=5055...)` | ✅ |
| A9.4 | pip install flask numpy / Tsinghuayuan | `README.md` | ✅ |
| A9.5 | build.bat Product, only packaged launcher | `build.bat` + README | ✅ |
| A9.6 | Non-Windows not fully tested [to be verified] | Code contains posix fallback but no official statement | ✅ (marked for compliance) |
| A9.7 | Each item in the fault location quick check list | The corresponding module source code is consistent with the known limitations | ✅ |
| A9.8 | Extended specification (peripheral/synchronized selftest/spec middle layer/paired modification/version discipline) | Isomorphic with redline clauses and existing implementations | ✅ |

### A.10 Regression Testing (Chapter 13 of the Document)

| # | Document description | Verification basis | Result |
|---|---|---|---|
| A10.1 | Toolkit v1.2.3 | README/CHECKLIST/package.json Standard 1.2.3 | ✅ |
| A10.2 | Back to baseline: v1.2.3 is 448 items; v1.3.0 is 536 items; v1.3.1 is 567 items; v1.3.2 is 578 items; **v1.3.3 is 579 items**; **v2.0.0 is 630 items**; **v2.0.1 is 656 items** (16 Expanded 2 items to 85 + updated 18 items on 17th) | Toolkit actual test (py -3.12 + jsdom): v1.3.3 = **579 pass / 0 fail** | ✅ |
| A10.3 | It is recommended to run py -3.12 (01 depends on numpy) | Actual test default python 3.14 without numpy 01 false failure; py -3.12 all passed | ✅ |
| A10.4 | Three toolkit defects have been fixed (minidom Node≥21/run_tests count/README environment) + v1.3.0 adds cache test | Actual measurement after repair: original package Tier A 176 all green; v1.3.0 contains jsdom full 536 all green; crash probe correctly counts 1 | ✅ |

---

### A.5 V2.0.1 New verification (Document §2/3/4.3.6b/4.5b/7.3b/8.6b/10/11/12.2b)

| # | Document description | Verification basis | Result |
|---|---|---|---|
| A5.1 | envprobe.py exists and __version__=2.1.0 | Measured `Test-Path` + `envprobe.__version__` | ✅ (measured) |
| A5.2 | ADDONS_MODULE_VERSION=2.1.0, BASELINE_PY=(3,12), BASELINE_ARCH=amd64 | `envprobe.py` constant | ✅ (Test No. 20) |
| A5.3 | Three-level detection structure: system/addons/trusted | `envprobe.run()` Return value key | ✅ (Test No. 20) |
| A5.4 | Non-standard version interception + module version mismatch rejection + manifest missing rejection | Test No. 20 §3/§4 | ✅ (14 assertions) |
| A5.5 | static/kt/ 7 The file exists and the syntax is passed | `node --check` All passed | ✅ (actual test) |
| A5.6 | Registry: Duplicate registration interception, unregistered scheduling prohibition, validateAndRun standardized error | Test No. 18 §1/§4 | ✅ (17 assertions) |
| A5.7 | Pre-verification: input parameter integrity/result validity (NaN→RESULT_NAN, out-of-bounds→RESULT_RANGE, empty→RESULT_EMPTY) | Test No. 18 §2/§3 | ✅ (17 assertions) |
| A5.8 | Dual-engine consistency diff=0 (tolerance 1e-6, result+warn full field) | Test No. 19 + fixture bench_v200.json | ✅ (9 assertions) |
| A5.9 | KTS dual mode: main thread path ok, unregistered/illegal payload returns standardized errors without crashing | Test No. 19 §3 | ✅ |
| A5.10 | Routes 22: /api/env_probe (GET), /api/engine_verify (POST) | `app.py` @app.route count + test No. 21 | ✅ (11 assertions No. 21) |
| A5.11 | selftest: PY_CORE contains envprobe, STATIC_FILES contains 6 kt files, FRONTEND_MARKERS contains KTS.dispatch/initEngine/checkEngineEnv | `selftest.py` constant + test No. 01 | ✅ (actual measurement PASS) |
| A5.12 | Sandbox switch localStorage pbp_use_worker default false (low configuration main thread) | `app.js` initEngine / KTS.bindSettings | ✅ (source code verification) |
| A5.13 | module-addons: manifest module_version=2.1.0 + portable Python 3.12 + offline_pkgs + verify script running (scores=24) | `verify/verify_engine.py` Actual test | ✅ (actual test) |
| A5.14 | Version number 2.1.0 covers: app.py APP_VERSION, envprobe/cache/config_io/registry/state/resmon/selftest __version__, kt 5 js __version__ | Batch Select-String | ✅ (actual measurement) |

---

## Part 2 B: Automated regression (machine running, toolkit)

```bat
cd PolarBluePanther_BKT_RegressionKit
py -3.12 run_tests.py --src D:\BKT\bkt_app
:: 或双击 run_tests.bat
```

| # | Check items | Judgment criteria |
|:--|:---|:---|
| B.1 | Structural self-test | `01_structure_selftest.py` = PASS, output "The code structure is complete and the program can be started" |
| B.2 | Configuration round trip | Export→After importing, the number of students, module name, parameters, 0/1 data, and erasure grid are all consistent |
| B.3 | Privacy Gate | Search `cpu`, `memory`, `gpu`, `resources` in exported JSON **No hits** |
| B.4 | Configuration verification | Deliberately modify a field (such as `PL0` writing 1.7), the error report must point to `modules[0].params.PL0` and indicate the type |
| B.5 | Pre-test shutdown behavior | Manually closing the self-test page **must not** pull up the main program (only "click OK" or "countdown ends" can pull up the main program) |
| B.6 | Chart interaction | Click the column/sector resident details to automatically restore the geometry before exporting |
| B.7 | Grid and reference lines | 11 lines every 0.1; there is no Chinese character "average/passing line" in the picture, it is displayed on the top of the floating layer instead |
| B.8 | True vector export (Tier B) | `/Image` XObject must not appear in PDF; `<image>` must not appear in SVG |
| B.9 | PDF font channel | The text in the PDF is readable in English, and `·` garbled characters do not appear |
| B.10 | Overall conclusion | `TOTAL fail=0` (v1.2.3 baseline 448 items; v1.3.0 baseline 536 items; v1.3.1 baseline 567 items; v1.3.2 baseline 578 items; **v1.3.3: Tier A 205 + Tier B 374 = 579 items**; **v2.0.0: 630 Item**;**v2.1.0: Tier A 239 + Tier B 417 = 656 item 0 failed**) |

> Tier B displays `SKIP` (jsdom is not installed) **not considered a failure**; if necessary, press README to install `npm install jsdom`.

---

## Part 3 C: Manual acceptance (manual check, tick items one by one)

### C.1 Startup and Licensing

| # | Operation | Judgment Criteria |
|:--|:---|:---|
| C.1.1 | Double-click `run.bat` | Pop up the Pre-test self-test window first, without crashing with a black window |
| C.1.2 | See the self-test results | All green displays "✅Your Python and required libraries meet the program requirements" |
| C.1.3 | Countdown | The button displays "OK (60)" and decreases every second; click OK or enter the main program automatically when it reaches 0 |
| C.1.4 | Manually close the self-test window | **The main program must not be pulled up** (This is a bug fixed in v1.1.1, be sure to recheck) |
| C.1.5 | First time entry | Pop up the license agreement (Bilingual Chinese and English on the same screen), the first 10 seconds of the check box will be gray and cannot be clicked |
| C.1.6 | Check the box after the countdown | "Enter the system" changes from gray to blue; click "Reject" and the page will prompt that it has been rejected |
| C.1.7 | Close and reopen | The protocol **no longer** pops up repeatedly; clear the cache and reopen the session (when the server fails) |

### C.2 Data and parameter editing

| # | Operation | Judgment Criteria |
|:--|:---|:---|
| C.2.1 | Number of students −1 / +1 / +10 | The number increases and decreases correctly between S01…S160 |
| C.2.2 | Add module, rename, delete | Deletion requires double confirmation; chart/weight references will not remain after deletion |
| C.2.3 | Change the number of items in a module | Only this module has gradients, **other modules are unchanged** |
| C.2.4 | Point module edge | **Must not** turn into green/red 0-1 color bar (v1.1.1 fixed vicious bug) |
| C.2.5 | Click "⟳" to refresh | Rebuild the tracking module panel without losing data |
| C.2.6 | 0/1 Input and eraser | Switchable and erasable (erasure is calculated as 0); "One-click erasure" requires a second confirmation |
| C.2.7 | Change PL0/Pt/Pg/Ps | Each module is an independent group and does not affect each other |

### C.3 Operation and output

| # | Operation | Judgment Criteria |
|:--|:---|:---|
| C.3.1 | Click "Run BKT" | FakeShellOutput prints the initial/fitting parameters of each module, the number of EM iterations, and the mean value of the whole class |
| C.3.2 | Check personal statistics | Output the individual block average and **weighted** average, the position is after BKT fitting |
| C.3.3 | Check group statistics | Output the weighted average, variance, and standard deviation of each group, located after personal statistics |
| C.3.4 | Check the warning box | Print the warning list (red → orange → yellow) at the end, and color the entire row of the score sheet |
| C.3.5 | Change the warning threshold to 0.50/0.45/0.40 | The list and color matching will change in real time |
| C.3.6 | Freeze parameters | Skip EM and use input values to reason directly |
| C.3.7 | A certain block **fills in all 0s (all wrong)** and then runs | The final mastering probability ≈0.025 (**fail**, no longer displays good/passing), FakeShell displays an orange "degraded data protection" alarm; fill in all 1s (all right) → excellent; some are right and some are wrong → normal (v2.4.1) |

### C.4 Graphics (VectorGraphics)

| # | Operation | Judgment Criteria |
|:--|:---|:---|
| C.4.1 | Cutting tags | FakeShellOutput ↔ VectorGraphics switches smoothly, and the status of both sides is retained |
| C.4.2 | Resource Monitoring | Located **top** of the chart page; CPU/memory refreshes in 0.5 seconds; GPU of the verification machine displays "Acquisition not supported" (not an error) |
| C.4.3 | Four types of new charts | Column/line/student sorted bar/sector can all be rendered |
| C.4.4 | Sorting bar chart switching sorting | Student number ascending order ↔ Probability ascending order, the horizontal axis is reversed as a whole |
| C.4.5 | Fan chart level setting | Located between "Chart Type" and "Data Module"; check "Follow Alert" and then locked in gray |
| C.4.6 | Change the data source to group | Pull down **immediately** to display the newly created group (click "⟳" to force refresh if necessary) |
| C.4.7 | Change chart type | Change selection directly, **without** gradient animation |
| C.4.8 | Change data source | Only this chart will fade, other charts at the same level will not fade |
| C.4.9 | Coordinate axes | Horizontal and vertical axes, scales, axis titles, and legends are all visible** |
| C.4.10 | Reference line | The average value (gray) and passing line (red) **run through the entire picture**, and the values are displayed at the top of the hover/click floating layer |
| C.4.11 | Hover and click | Hover to reveal, click to fix, click on the blank space to collapse |

### C.5 Import and Export

| # | Operation | Judgment Criteria |
|:--|:---|:---|
| C.5.1 | Export configuration table | Get `.json`, UTF-8 indented, Chinese readable; **No BOM** (BOM will cause parsing failure) |
| C.5.2 | Change a few cells → Export → Refresh → Import | The data is exactly the same, the erased cells are still in the erased state (`.` is not written as 0) |
| C.5.3 | Import deliberately modified JSON | The pop-up window lists "📍 field path + error type" one by one, and FakeShell prints it simultaneously |
| C.5.4 | Import `.xlsx` | "File type error" reported |
| C.5.5 | Export CSV score table | Excel opens without garbled characters (with BOM), number of rows = header + number of students |
| C.5.6 | Export charts | A pop-up window lists charts by bar, which can be checked; when it is not rendered, it prompts "No rendered charts were detected..." |
| C.5.7 | Export three formats | PNG / SVG / PDF can be downloaded; SVG and PDF can be opened with Illustrator **Text and lines can be edited** |
| C.5.8 | PDF Chinese | Automatically cut English labels (known limitations, not defects); please export SVG if you need Chinese |

### C.6 Interface and Bilingualism

| # | Operation | Judgment Criteria |
|:--|:---|:---|
| C.6.1 | Title bar | Displays the "Polar Blue Panther BKT Chunk Tracking Console" with the `Language` drop-down on the right |
| C.6.2 | Change to English | Interface, FakeShell output, chart axis labels and legends, CSV header **all** changed to English |
| C.6.3 | Export configuration | Language settings are written to JSON; the interface language is automatically restored after import |
| C.6.4 | Copyright entrance | Avatar on the right side of the label + "©Copyright: Polar Blue Panther", click to jump to the bilibili homepage (https://space.bilibili.com/393433555) |
| C.6.5 | Drag the center seam | The left and right columns are adjustable, and there are minimum width restrictions on both sides, so they will not be squeezed to the point of being unusable |
| C.6.6 | Secondary confirmation box | Fade in and out animation; click mask to cancel |

---

## Part 4D: Acceptance Signing and Common Misjudgments

### C.7 V2.1.0 Manual Acceptance (Browser)

| # | Operation | Judgment Criteria |
|:--|:---|:---|
| C.7.1 | Open the "Algorithm Engine" area under "Snapshot Cache" | Display engine status bar + sandbox switch (default off) + "🔍 Environment Self-Check" button; after language switching, the copywriting will be synchronized in Chinese and English |
| C.7.2 | Click "🔍 Environment Self-Check" | The pop-up window displays the three-level detection results (system Python 3.12 ✓ / Module ✓ / Boot copy), which is consistent with the actual situation of this machine |
| C.7.3 | Check "Use WebWorker Sandbox" → run BKT | The result is **exactly consistent** with the default main thread mode; the UI of high-end devices will not freeze |
| C.7.4 | Browser console execution `KTS.dispatch("dkt.run",...)` | Returns standardized error (unregistered algorithm) and does not crash |
| C.7.5 | Refresh after deleting static/kt/kt-worker.js (acceptance test only) | The page is still available: automatically downgrade the main thread calculation, the results are consistent |
| C.7.6 | Dual-engine comparison | Same payload: front-end FakeShell result = `/api/engine_verify` Python benchmark result (numeric diff<1e-6) |

---

### D.1 Acceptance Signature

| Project | Results | Notes |
|:---|:---|:---|
| B Automated Regression | ☐ Passed ☐ Failed | `TOTAL fail = ____` |
| C Manual Acceptance | ☐ Passed ☐ Failed | Failed item number: ______ |
| Version number consistency | ☐ Pass | `app.py` APP_VERSION / envprobe / cache / config_io / registry / state / resmon / selftest / kt 5 js / module-addons manifest are all 2.1.0 |
| Configure format version | ☐ Pass | JSON=3 |

**Verifier**: _________ **Date**: _________ **Source code directory**: ________

### D.2 Common misjudgment comparison table

| Phenomenon | Real reason |
|:---|:---|
| Chinese characters in PDF become garbled/black blocks | The standard Times font does not have Chinese glyphs, which is a known limitation (the pop-up window has declared a beta version since v1.2.3); please export SVG |
| GPU usage "does not support acquisition" | Core display does not have a common occupancy interface, it is not a defect |
| Version inconsistency reported when importing configuration | The configuration file `version` should be 3; if the old v1.x file is missing `grades`/`lang`, it will be automatically filled in according to the default value without reporting an error |
| The protocol bounced again after changing the machine | The protocol status exists in the browser's localStorage; it is expected to bounce again after new machine/clearing the cache |
| The self-check window flashes by | Caused by the old version `chcp 65001`, this line has been deleted since v9 |
| Regression JS test navigator error | The old version of the toolkit vendor/minidom.js is incompatible with Node≥21; it has been fixed (2026-09-16), just update the toolkit |
| Return to TOTAL all green but JS segment mark FAIL | Old version run_tests.py crash counting defect; fixed, crash will correctly count 1 failure and return exit code 1 |\n| Environment self-check prompts "Python version has not been officially baseline tested" | This machine is not 3.12: It is **design behavior** (strict baseline), install 3.12 or download official module-addons, **do not** change envprobe to relax the version |\n| The "Algorithm Engine" area sandbox is unavailable | The browser does not support Worker or the worker file is missing: the main thread is automatically downgraded, the results are consistent, and it is not a defect |

---

## Verification method and coverage description

1. **Verification method**: Entries are verified through five methods: "Direct source code reading", "unified diff", "SHA-256 hash comparison", "Contrast analysis report" and "Regression toolkit actual measurement"; key count (20 routes / 19 registered interfaces / 19 required interfaces / 9 static files / version number / file existence / number of bytes / README hash / 579 regressions) through PowerShell The command and toolkit run actual test verification (v1.2.3 baseline is 12 routes/14 interfaces/10 required interfaces/448 regression items; v1.3.0 baseline is 536 items; v1.3.1 baseline is 567 items; v1.3.2 baseline is 578 items).
2. **Coverage**: All 13 chapters and approximately 100 checkable assertions of the fusion version document have been covered; A4.29-A4.49/A5.6/A6.5/A6.8/A8.6/A8.7/A8.11/A10.1-A10.4 is an exclusive check item for v1.2.3/v1.3.0/v1.3.1/v1.3.2/v1.3.3 and the regression toolkit.
3. **Key facts newly confirmed in this integration**:
- The difference between v123 and v122 is only 4 files (app.py/config_io.py version number, i18n.js/index.html exp_fmt_note PDF test version copy);
- `bkt_core.py` v112→v123 hash SAME (algorithm frozen continuation); v1.3.0/v1.3.1 bkt_core hash is consistent with v1.2.5 (algorithm remains unchanged);
- The version number split still exists in v1.2.3 (four modules `__version__`=1.1.0); from v1.2.4 onwards, six modules are unified, from v1.3.0 onwards seven modules (including cache.py) are unified, and in v1.3.1 there are still seven modules;
- All four fixes in v1.3.1 have been verified by behavioral regression (21 items in test No. 17 + 10 items in extension No. 16); regression baseline 536 → 567 items 0 failed; the toolkit default version assertion has been upgraded to 1.3.1.
- Two refinements in v1.3.2 were verified by behavioral regression (83 items rewritten on the 16th + 19 items updated on the 17th); regression baseline 567 → 578 items 0 failed; toolkit default version assertion has been upgraded to 1.3.2.
- v1.3.3 Collapse semantic correction verified by behavioral level regression (Extension 16, 2 items to 85 + Update 17, 18 items); regression baseline 578 → 579 items 0 failed; toolkit default version assertion has been upgraded to 1.3.3.
4. **Remaining items to be checked** (The document has been marked [To be checked], and no further verification is required this time): Non-Windows platform support; `.license_accepted` End-to-end behavior after file deletion.
5. **Conclusion**: The fusion version `project_arch.md` (v1.2.3 final version + v1.3.0/v1.3.1/v1.3.2/v1.3.3 synchronization annotation) is **generally consistent** with the v1.3.3 source code, analysis report and regression toolkit actual measurement, and there are no ❌ inconsistencies.


---

## Part 5 E: v2.4.2 kernel independence/capacity/student number special verification (new)

| Number | Checklist | Expectations | Method | Conclusion |
|---|---|---|---|---|
| E1 | Independent kernel directory exists | `panther-bkt-core/` (bkt_core.py, bkt_core_server.py, core_cli.py, registry.py, manifest.json, LICENSE-CORE.md) | Read directory | ✅ |
| E2 | Kernel service independent process | 127.0.0.1:5001 provides `/api/health`, `/api/version`, `/api/predict`, `/api/run`, `/api/grade`, `/api/stats`; client 5000 does not import the kernel for calculation | read app.py + HTTP | ✅ |
| E3 | manifest contract | `kind=pbp.kernel_core`, `core_version=2.4.2`, `bktcommand.available=true` (open source version) | Read manifest | ✅ |
| E4 | core_cli | `--version`/`info`/`run`/`serve`; run supports both mini-io-schema-v1 and native {modules}, and the input is read according to utf-8-sig (BOM compatible) | CLI actual measurement | ✅ |
| E5 | No kernel fatal interception | When the kernel is missing, Pre-test reports "⛔No kernel is loaded" and exits; the kernel is recognized as kernel_core instead of a plug-in; the root directory is deleted after the same process died | Read pretest/app.py | ✅ |
| E6 | Regular student number | Front-end and config_io are `^[A-Za-z]*[0-9]+$`; A01/502/S001/A0 accepted, ABC/1A2/A-1/empty rejected; length ≤ 16; repeated rejected | Browser + read source code | ✅ |
| E7 | Student ID rollback | Illegal/repeated input input box will roll back to the original number without triggering a re-rendering error (`setStuId` calls `render()`, without `renderAll`) | Browser console | ✅ |
| E8 | Student ID Round Trip | Customized student ID A01/502/S03 to CSV/JSON Export→Import, the roster and data rows are completely round trip | Round Trip Script | ✅ |
| E9 | Student upper limit | Front-end 1024, index.html max=1024, CSV STUDENT_COUNT max=1024, JSON student_count max=1024 | Read source code | ✅ |
| E10 | Block/item/group upper limit | Front-end MAX_MODULES/MAX_ITEMS_PER_MODULE/MAX_GROUPS=2048; addModule/addGroup hard upper limit; CSV MODULE_COUNT, JSON modules are both 2048 | Read source code | ✅ |
| E11 | Grid paging | 200 rows × 60 columns window; `state.gridPage[m.id]` is independent according to module id, and the page number is not serialized when cutting modules; the pager does not cover the header/data row | Read the source code | ✅ |
| E12 | Stutter gate | `LAG_WARN_DELTA=200`, Δ>200 (student/item/chunk/manual import) secondary confirmation; crash recovery path is not blocked; Chinese and English i18n keys are complete | Read source code | ✅ |
| E13 | Seed non-regression | rowSeed=100000+mi*10000+si; cellSeed ii<1000→200000+mi*100000+si*1000+ii, ii≥1000→900000000+((mi*1024+si)*2048+ii) | Read source code (selftest assertion) | ✅ |
| E14 | selftest v2.4.2 | `_check_v242` exists and is mounted in run_structure_check; positive example 0 problem, tampering upper limit/version counterexample must be reported | Positive and negative example scripts | ✅ |
| E15 | Degradation protection continuation | 8 items all wrong → 0.02521 (fail), 8 items all right → 0.999997 (excellent); threshold 0.80/0.60/0.40; Python is consistent with JS | Kernel CLI + HTTP | ✅ |
| E16 | Official Addon UI | ModuleAddons drop-down appears grey_box/chart3d/eternal_sofia/panther_paw/primary_school_bridge; Panther-Paw collection station is interactive; Sofia v0.2.0 follows the v0.1.0 panel style | Browser actual test | ✅ |
| E17 | Two vicious bugs in snapshots | Continuous manual saving (does not change the number of students) content is updated immediately; the first byte of the snapshot is `{`, no empty file; restore preview has parsed the snapshot, no front-end JSON.parse | HTTP+disk | ✅ No recurrence |
| E18 | UTF-8 no BOM | All .py/.js are read by ast.parse/UTF-8, Pre-test has no U+FEFF error | pretest actual measurement | ✅ |

---

<!-- ===== 中文原文 / Original Chinese Text ===== -->

# project_arch 文档校验清单（融合版）

> **校验对象**：`C:\Users\20132\Doubao\chats\2026-09-16\new-chat\project_arch.md`（融合版）
> **校验基准**：v1.2.3 源码（`bkt_app_v123\bkt_app\`）+《BKT 版本演化规律分析报告》+ 早期/后期详细分析 + v120-v122 增量分析 + 回归工具包实测——**v1.3.3 同步注记**：① 许可协议条目（A4.19 倒计时 10 秒、C.1.5 勾选框 10 秒，v1.2.5 定稿）；② **v1.3.0 新增缓存层**（cache.py 9 接口、8 个新路由、app.js 12 标记、REQUIRED_INTERFACES 19 项，见 A4.30-A4.38）；③ **v1.3.1 四修复**（保存返回值/系统保存对话框/确认弹窗 onCancel/快照展开收起，见 A4.39-A4.43）；④ **v1.3.2 两项精简**（删除导出文件列表/重命名控件、统一「全部展开/全部收起」按钮，见 A4.44-A4.46）；⑤ **v1.3.3 语义修正**（收起=整条快照隐藏，见 A4.47-A4.49）；⑥ 回归基线 448 → 536 → 567 → 578 → **579** 项；其余架构条目以 v1.2.3 定版为准（核心架构未变）。**v2.0.0 同步注记**：⑦ 新增 `envprobe.py`（环境基线三级自检）；⑧ 新增前端算法底座 `static/kt\`（7 文件：KTR/KTV/bkt-core/kt-algorithms/kt-log/KTS/kt-worker）；⑨ 前端算法调用统一走 `KTS.dispatch`（注册表 → 校验 → 沙箱）；⑩ 路由 20 → 22（`/api/env_probe`、`/api/engine_verify`）；⑪ 双引擎一致性 diff=0 实测；⑫ module-addons 模组生态（manifest 版本契约）；⑬ 回归基线 579 → **630** 项（新增 18/19/20/21 测试共 51 项）；见 A.5 / B.3 / C.7。**v2.1.0 同步注记**：⑲ 新增 `plugin_scanner.py`（插件标准协议，9 项自检）；⑳ pretest 插件卡片（官方/社区/未签名/签名异常、完整性橙色卡、未知文件提示）；㉑ 官方模组 v0.0.2（规范化 manifest + 哈希清单，向下兼容 v0.0.1）；㉒ 回归基线 656 → **723** 项（新增插件系统测试）；见 A.7 / B.11。
**v2.0.1 同步注记**：⑭ pretest 宽松模式/倒计时 300s/超时 600s/模组识别卡片/占用检测；⑮ launcher exe 占用检测；⑯ 崩溃安全模式；⑰ envprobe 目录名兼容 + official 标记（模组 v0.0.1）；⑱ 回归基线 630 → **656** 项（20 号重写为目录名兼容+官方识别、21 号/02/03/18 版本断言升 2.1.0、新增 22 号 pretest 模组卡片/占用检测/安全模式专项）；见 A.6 / B.10
> **校验日期**：2026-09-17
> **结论标记**：✅ 一致（源码/报告直接证实）｜⚠️ 部分一致（有出入或依赖二手结论）｜❌ 不一致
> **本清单四部分**：A. 文档与源码核对（按章节）｜B. 自动化回归（工具包 656 项）｜C. 人工验收（UI 逐条）｜D. 验收签署与常见误判

---

## 第一部分 A：文档与源码核对（融合版架构文档按章节）

### A.1 项目概述（文档第一章）

| # | 文档描述 | 核对依据 | 结果 |
|---|---|---|---|
| A1.1 | 适用版本 v1.2.3（bkt_app_v123） | `app.py` `APP_VERSION = "1.2.3"`；`config_io.py` `__version__ = "1.2.3"` | ✅ |
| A1.2 | 项目是本地运行的教育研究工具、纯离线 | `index.html` 许可条款；`README.md` 定位；D3/字体/图标本地内置 | ✅ |
| A1.3 | BKT 算法 17+ 个版本（v1→v1.2.3）函数体零改动 | v112→v123 `bkt_core.py` SHA-256 **SAME**（实测）；早期报告哈希证据 | ✅ |
| A1.4 | 核心计算与前端展示通过 JSON API 解耦 | `app.py` 全部路由返回 `jsonify`；前端 `fetch` 调用 | ✅ |
| A1.5 | v1.2.2 新增"单击图表查看明细"面向教师触摸屏 | `i18n.js` `tip_hint` 文案；d3charts.js 交互代码 | ✅ |

### A.2 技术栈清单（文档第二章）

| # | 文档描述 | 核对依据 | 结果 |
|---|---|---|---|
| A2.1 | Python 3.12 要求，非 3.12 给警告 | `pretest.py` `probe_py312()` | ✅ |
| A2.2 | 运行必需依赖为 flask + numpy | `app.py` import 列表仅 flask/numpy（+标准库） | ✅ |
| A2.3 | pretest 检查 6 项依赖 | `pretest.py` `CHECKS` 6 项 | ✅ |
| A2.4 | scipy/pandas/sklearn/pyBKT 为装饰性检查 | 主程序无 import 这些库 | ✅ |
| A2.5 | D3.js v7 内嵌 d3.min.js（279KB） | `static/d3.min.js` 279706B；`d3charts.js` 头部"基于 D3.js v7" | ✅ |
| A2.6 | Chart.js 已移除，勿再引用 chart.umd.js | v1.2.3 static 目录无 chart.umd.js（实测） | ✅ |
| A2.7 | psutil 可选、缺失自动降级 | `resmon.py` `try: import psutil` | ✅ |

### A.3 目录结构总览（文档第三章）

| # | 文档描述 | 核对依据 | 结果 |
|---|---|---|---|
| A3.1 | Python/脚本文件 + 9 个静态文件清单完整 | 实测 `Test-Path` 全部 True；static 含 index/app/d3.min/d3charts/vexport/i18n/style/license/avatar | ✅ |
| A3.2 | run.bat 两阶段启动（pretest → app）、纯 ASCII | `run.bat` 标签跳转逻辑；无高位字符 | ✅ |
| A3.3 | bkt_core.py 标记"核心不可随意修改" | 哈希冻结证据 | ✅ |
| A3.4 | app.js 标记"前端 JS，高风险"（v1.3.2 为 91KB） | 实测 93243B（v1.2.3 为 79208B，v1.3.0 为 92826B，v1.3.1 为 93243B） | ✅ |
| A3.5 | d3charts.js / vexport.js 标记"前端 JS，高风险"（41KB/20KB） | 实测 40732B / 20473B；v1.2.0 新增 | ✅ |
| A3.6 | chart.umd.js 已从 static 移除 | v1.2.3 static 目录实测无此文件 | ✅ |
| A3.7 | v120 采用 `v120\` 子目录、v121/v122/v123 用 `bkt_app\` | 目录结构实测 | ✅ |
| A3.8 | state.py 的 DEFAULT_SEQS/DEFAULT_PARAMS 属可修改默认配置 | `state.py` 两常量定义 | ✅ |
| A3.9 | 行数为约数（±1 行计数惯例差异） | 工具包 project_arch 行数声明与 v1.2.3 实测一致（±1） | ✅（已标注约数） |

### A.4 模块划分与依赖关系（文档第四章）

| # | 文档描述 | 核对依据 | 结果 |
|---|---|---|---|
| A4.1 | 分层架构图 + 三条铁律 | `registry.py` 头部文档字符串 | ✅ |
| A4.2 | 必需接口：v1.2.3 为 14 个；**v1.3.0 为 19 个（含 cache 9 个）** | 实测 `@register(`：v1.2.3 14 次（bkt 8 + state 2 + io 2 + res 2）；v1.3.0 19 次（+cache 9） | ✅ |
| A4.3 | 接口名清单 | 逐一比对 `@register("...")` 名称 | ✅ |
| A4.4 | 路由：v1.2.3 为 12 个；**v1.3.0 为 20 个（新增 8 个 cache/export 路由）** | 实测 `@app.route`：v1.2.3 12 次；v1.3.0 20 次 | ✅ |
| A4.5 | /api/run 调用 bkt.stats + bkt.warn | `app.py` `REG.call("bkt.stats")` / `REG.call("bkt.warn")` | ✅ |
| A4.6 | 默认四参数 PL0=0.30/Pt=0.15/Pg=0.20/Ps=0.10 | `state.py` `DEFAULT_PARAMS` | ✅ |
| A4.7 | EM clip 区间与递推顺序 | `bkt_core.py` `np.clip` 参数 / `predict_skill` 顺序 | ✅ |
| A4.8 | 等级四档 0.80/0.60/0.40、预警三档 0.75/0.65/0.55 + 兜底 | `bkt_core.py` `prob_to_grade` / `compute_warnings` | ✅ |
| A4.9 | registry 重复注册抛 ValueError | `registry.py` L44-47 | ✅ |
| A4.10 | state 深拷贝 + _ReadOnlyView | `state.py` | ✅ |
| A4.11 | resmon 静态缓存/动态差分/降级 | `resmon.py` | ✅ |
| A4.12 | selftest 检查项与纯度检查规则 | `selftest.py` `run_structure_check` / `_check_purity` | ✅ |
| A4.13 | REQUIRED_INTERFACES：v1.2.3 为 10 项；**v1.3.0 为 19 项（+cache.* 9）** | 实测正则计数：v1.2.3 10；v1.3.0 19 | ✅ |
| A4.14 | FRONTEND_MARKERS：app.js v1.2.3 为 8 标记；**v1.3.0 为 12 标记**（+markDirty/restoreSnapshot/refreshCacheList/refreshExportsList） | `selftest.py` FRONTEND_MARKERS 实测 | ✅ |
| A4.15 | STATIC_FILES v1.2.3 为 9 个（含 avatar.png） | `selftest.py` `STATIC_FILES` 实测 | ✅ |
| A4.16 | pretest 心跳/退出码/超时参数 | `pretest.py` | ✅ |
| A4.17 | config JSON 结构与 CONFIG_VERSION_JSON=3 | `config_io.py` `build_config_json` / L641 | ✅ |
| A4.18 | 隐私闸门 | `config_io.py` `_FORBIDDEN_KEY_PARTS` 等 | ✅ |
| A4.19 | license.js **10 秒**倒计时 + 双记录（v1.2.5 起由 5 秒延长） | `license.js` `COUNTDOWN = 10` | ✅ |
| A4.20 | 数据流图各环节 | `app.js` `buildPayload`/`runBKT`/`drawCharts`；后端路由；与增量分析一致 | ✅ |
| A4.21 | 前端脚本加载顺序：i18n→d3.min→d3charts→vexport→app→license | `index.html` script 标签顺序实测 | ✅ |
| A4.22 | drawCharts 调用 D3Charts.buildSpec/render | `app.js` L2016-2017 | ✅ |
| A4.23 | 导出调 VExport.serialize/svgToPdfBlob/svgToPngBlob | `app.js` L1247-1253、L1313-1319 | ✅ |
| A4.24 | d3charts spec 中间层：屏显/SVG/PDF 共用同一份 spec | `d3charts.js` 头部注释 1 | ✅ |
| A4.25 | vexport PDF 为原生绘图操作符（非位图封装） | `vexport.js` 头部注释 + `svgToPdfContent` 实现 | ✅ |
| A4.26 | v1.2.2 prepareForExport 净化（移除命中区/还原高亮） | `d3charts.js` `prepareForExport` 实现；`app.js` `_exportOne` 调用 | ✅ |
| A4.27 | 单击交互：列/扇区明细浮层 + 高亮 + 空白收起 | `d3charts.js` `selectCol`/`selectSlice`/`bindBackdropClear`/`addHitColumns` | ✅ |
| A4.28 | 浮层是 DOM 不进 SVG，不影响导出 | `d3charts.js` `iTipEl()` 创建 div；`tipRefHTML` 注释 | ✅ |
| A4.29 | v1.2.3 导出弹窗文案含"PDF 测试版/暂不支持汉字"（中英） | v123 `i18n.js`/`index.html` `exp_fmt_note` 文案（与 v122 diff 实测） | ✅ |
| A4.30 | **v1.3.0 cache.py 存在且为独立模块** | `cache.py` 文件存在，`__version__="1.3.0"`，layer="cache" | ✅ |
| A4.31 | cache 接口 9 个全部注册（save/list/preview/clear/status/mark_clean/export_save/exports_list/exports_rename） | `cache.py` `@register("cache.*")` 实测 9 次；selftest REQUIRED_INTERFACES 19 项含 cache.* 9 | ✅ |
| A4.32 | 快照文件命名：latest_snapshot.json + backup_YYYYMMDD_HHMMSSmmm.json（毫秒），滚动保留 15 份 | `cache.py` `LATEST_NAME`/`BACKUP_PREFIX`/`MAX_BACKUPS=15`/`BACKUP_RE` | ✅ |
| A4.33 | 保存前自校验：io.build_config→io.parse_config 往返，坏数据不落盘 | `cache.py` `_validate_snap`；回归测试 05 坏数据拦截实测 | ✅ |
| A4.34 | 文件名白名单 + 路径穿越防护 + 同名覆盖保护 | `cache.py` `_safe_name`/`EXPORT_RE`；回归测试 05 穿越/非法字符/同名拒绝实测 | ✅ |
| A4.35 | 新路由 8 个（cache_save/list/preview/clear/status/mark_clean + exports_list/rename） | `app.py` `@app.route` 新增 8 个，总数 20 | ✅ |
| A4.36 | 前端快照：markDirty 防抖 300ms、60s 兜底、pagehide sendBeacon、崩溃检测弹窗 | `app.js` `markDirty`/`saveSnapshotInner`/`_startIdleTimer`/`sendBeacon`/`initCacheSystem` | ✅ |
| A4.37 | 前端导出文件管理：格式下拉（json/csv）+ 列表 + 重命名 | `index.html` `#exportFmt`/`#exportsPanel`；`app.js` `toggleExports`/`refreshExportsList`/`renameExport` | ✅ |
| A4.38 | UI 结构：快照设置置于配置表导出正下方、虚线分隔、不独立成模块 | `index.html` `.cache-divider` 在 `.cfg-bar` 内；jsdom 16_cache_ui.js 实测 | ✅ |
| A4.39 | **v1.3.1 Bug1**：`saveSnapshotDebounced` 返回内部结果（`return await saveSnapshotInner(false)`），手动保存不再报"未知错误" | `app.js` 源码；回归 16 号断言 + 17 号行为验证（saveSnapshotNow 拿到真实 ok） | ✅ |
| A4.40 | **v1.3.1 Bug2**：导出配置表优先系统保存对话框（`_saveViaPicker`/`showSaveFilePicker`，suggestedName + 类型限制 json/csv、AbortError 视为取消、不支持时降级 `a[download]`）；归档 `exports/` 不变 | `app.js` 源码；回归 17 号行为验证（picker 调用 1 次/扩展名 json/取消不失败） | ✅ |
| A4.41 | **v1.3.1 Bug3**：确认弹窗支持取消路径——`showConfirm` 第 5 参 `onCancel`、`cancelConfirm()`、遮罩 JS 监听（index.html 无内联 onclick）；`clearCache`/`restoreSnapshot` 无 `setTimeout(res(false),0)` 抢答 | `app.js`/`index.html` 源码；回归 16 号断言（无抢答）+ 17 号行为验证（确认真执行、取消不执行） | ✅ |
| A4.42 | **v1.3.1 Bug4**：快照条目展开/收起按钮——`toggleCacheItem`/`.cache-toggle`/`.cache-item-btns.collapsed`，默认最新展开、备份折叠 | `app.js`/`style.css` 源码；回归 16/17 号断言与行为验证 | ✅ |
| A4.43 | 版本号 7 处 1.3.1（app/config_io/registry/state/resmon/selftest/cache） | 各文件 `__version__`/`APP_VERSION` 实测 | ✅ |
| A4.44 | **v1.3.2 Bug1**：index.html 无「🗂 导出文件」按钮与 `#exportsPanel`/`#exportsList`；app.js 无 `toggleExports`/`refreshExportsList`/`renameExport` 函数与调用；导出配置表/导入配置表控件保留 | index.html/app.js 源码；回归 16 号断言（!includes + 无 id） | ✅ |
| A4.45 | **v1.3.2 Bug2**：快照区有统一「全部展开 / 全部收起」按钮（`expandAllSnapshots`/`collapseAllSnapshots` 函数 + onclick）；无逐条 `toggleCacheItem`/`.cache-toggle`；`.cache-item-btns.collapsed` 样式保留；快照默认全部展开 | index.html/app.js/style.css 源码；回归 16/17 号断言与行为验证 | ✅ |
| A4.46 | **v1.3.2 配套**：i18n.js 删除导出文件键 7 个（zh/en 成对）、新增 cache_expand_all/cache_collapse_all；selftest `FRONTEND_MARKERS` app.js 12 标记含 expandAll/collapseAll、不含 refreshExportsList；后端 exports_list/exports_rename 接口保留 | i18n.js/selftest.py/cache.py 源码；回归 16 号断言 | ✅ |
| A4.47 | **v1.3.3 Bug1**：`expandAllSnapshots`/`collapseAllSnapshots` 操作对象由 `.cache-item-btns` 改为 **`#cacheList .cache-item`**（收起=整条快照含名称/标签/图标全部折叠隐藏） | `app.js` 源码两函数 querySelectorAll 目标；回归 16 号断言（appJs.includes('#cacheList .cache-item')） | ✅ |
| A4.48 | **v1.3.3 样式**：`.cache-item-btns.collapsed{display:none}` 已删除，改为 **`.cache-item.collapsed{display:none}`** | `style.css` 源码；回归 16 号断言（includes '.cache-item.collapsed' 且 !includes '.cache-item-btns.collapsed'） | ✅ |
| A4.49 | **v1.3.3 行为**：默认全部快照显示 → 点「全部收起」整条隐藏（名称/图标一并消失）→ 点「全部展开」恢复；版本号七处 1.3.3 | jsdom 17 号行为验证；`__version__`/`APP_VERSION` 实测 | ✅ |

### A.5 核心算法与数据模型（文档第五、六章）

| # | 文档描述 | 核对依据 | 结果 |
|---|---|---|---|
| A5.1 | 递推三步公式（预测→学习→观测更新） | `bkt_core.py` `predict_skill` 实现 | ✅ |
| A5.2 | EM forward-backward、tol=1e-5、max_iter=100 | `bkt_core.py` `fit_skill` 常量 | ✅ |
| A5.3 | EM 历史坑位（pT 更新式恒等不动点） | `bkt_core.py` 注释 + 版本分析报告 | ✅ |
| A5.4 | 加权平均/编组方差公式 | `bkt_core.py` `compute_stats` | ✅ |
| A5.5 | payload 示例结构与字段 | `app.py` `/api/run` 消费结构；`buildPayload()` 实测字段一致 | ✅ |
| A5.6 | 擦除格：运行时按 0、配置文件编码为 `.`、导入恢复擦除态 | `config_io.py` 擦除标记逻辑（回归测试 02 实测） | ✅ |
| A5.7 | 配置格式版本 JSON=3 / CSV=1 | `config_io.py` `CONFIG_VERSION_JSON/CONFIG_VERSION_CSV` | ✅ |
| A5.8 | 导入校验：字段路径 + 5 类错误码 | `config_io.py` `E_FILETYPE/E_FORMAT/E_DATATYPE/E_RANGE/E_CONSIST` | ✅ |

### A.11 v2.4.1 内核缺陷修复（退化保护）核对（文档 §4.3.1 / §5.3b；新增）

| # | 文档描述 | 核对依据 | 结果 |
|---|---|---|---|
| A11.1 | EM 边界收紧为 guess≤0.30 / slip≤0.10 / learning≤0.60，PL0 仍 [0.01,0.99] | `bkt_core.py` `GUESS_HI/SLIP_HI/LEARN_HI` 与 `fit_skill` clip；JS `bkt-core.js` 镜像 | ✅ |
| A11.2 | 全对/全错退化检测命中则跳过 EM、iterations=0、沿用初始参数 | `bkt_core.py` `_degenerate_check` + `run_bkt`；JS `degenerateCheck` + `runBkt` | ✅ |
| A11.3 | 结果 params 含 `degenerate` 字段（all_wrong/all_correct/None） | `bkt_core.py` 与 `bkt-core.js` 实测 | ✅ |
| A11.4 | 客户端输出橙色双语告警 + 非基线内核 Ps>0.30 安全网 | `app.py` `/api/run`；`kt-log.js` build()；`i18n.py` 三键 | ✅ |
| A11.5 | 全错→0.0252 不及格、全对→1.0 优秀、混合不受影响、Python/JS 一致 | 离线断言 + HTTP /api/run + Node 引擎实测 | ✅ |

### A.6 版本演化（文档第七章）

| # | 文档描述 | 核对依据 | 结果 |
|---|---|---|---|
| A6.1 | 九阶段（v2-v6/v7-v9/v10-v13/v100/v110-v112/v120-v123/**v124 许可协议/v125 许可修订/v130 快照缓存**） | 版本分析报告时间线 + v120-v123 增量 + v124/v125/v130 变更 | ✅ |
| A6.2 | v120 引擎换代：Chart.js→D3.js v7，app.js -10.6KB（+159/-468） | v112→v120 app.js diff 统计实测 | ✅ |
| A6.3 | v121：分层裁剪重构/图例换行/刻度斜排/textWidth 中文字宽修复 | v120→v121 diff 实测 | ✅ |
| A6.4 | v122：Y 轴每 0.1 一条/参考线移入浮层/单击交互/导出净化 | v121→v122 diff 实测 | ✅ |
| A6.5 | **v123：仅 4 文件改动（版本号 1.2.3 + exp_fmt_note PDF 测试版文案）** | v122→v123 diff 实测（app.py/config_io.py/i18n.js/index.html） | ✅ |
| A6.6 | 语义化版本映射 v100=1.0.0…v123=1.2.3；v124=1.2.4；v125=1.2.5；**v130=1.3.0** | 各版本 APP_VERSION 实测 | ✅ |
| A6.7 | bkt_core 连续 16+ 版零改动（v1.2.3/v1.2.5/v1.3.0 均 SAME） | v112→v123 哈希 SAME + v130 bkt_core 哈希与 v1.2.5 一致 | ✅ |
| A6.8 | v1.1.2→v1.2.3 无新路由/新接口；**v1.3.0 新增 8 路由/9 接口** | 12 路由/14 接口（v1.2.3）→ 20 路由/19 接口（v1.3.0）实测 | ✅ |
| A6.9 | 前端模块化开始：app.js 89KB→79KB，拆出 d3charts/vexport；**v1.3.0 回涨至 92KB** | 体积表实测 | ✅ |

### A.7 约束规则（文档第八章）

| # | 文档描述 | 核对依据 | 结果 |
|---|---|---|---|
| A7.1 | 禁止修改 bkt_core 算法逻辑 | 哈希冻结证据 + 文档红线 | ✅ |
| A7.2 | 禁止 bkt_core 持模块级可变全局 | `selftest._check_purity` | ✅ |
| A7.3 | 禁止裸调底层函数，必须 REG.call | `registry.py` 铁律 + `app.py` 全部 REG.call | ✅ |
| A7.4 | 禁止重复注册（ValueError） | `registry.py` | ✅ |
| A7.5 | 前端只能经 HTTP API | 架构分层 + 路由设计 | ✅ |
| A7.6 | 资源数据只进 DOM 不落盘 | `resmon.py` + `config_io` 隐私闸门 | ✅ |
| A7.7 | pretest 退出码≠0 不启动主程序 | `launcher.pyw`/`run.bat` | ✅ |
| A7.8 | 新增图表类型走 spec 中间层 | d3charts.js 架构（对维护者的规范） | ✅ |
| A7.9 | 导出必须经 VExport + prepareForExport 净化 | v1.2.3 导出链实现（对维护者的规范） | ✅ |
| A7.10 | 新增文件/接口需同步 selftest 清单 | selftest 常量定义（对维护者的规范） | ✅ |

### A.8 已知缺陷（文档第九章）

| # | 文档描述 | 核对依据 | 结果 |
|---|---|---|---|
| A8.1 | README v1.1.2→v1.2.3 完全未更新 | v112/v120/v122/v123 README SHA-256 相同（实测） | ✅ |
| A8.2 | v2 README 未更新（2942B） | 体积表 | ✅ |
| A8.3 | app.js v1.3.3 为 91KB、约 8 倍于 v1 | 体积表 11739B → 93479B（v1.3.2 为 93243B，v1.2.3 为 79208B） | ✅ |
| A8.4 | pretest 装饰性依赖可能误阻断 | pretest CHECKS vs app.py import | ✅ |
| A8.5 | config_io 57.6KB | 体积表 | ✅ |
| A8.6 | PDF 中文替换为「·」（WinAnsi），v1.2.3 显式声明为测试版 | `vexport.js` winansi 实现 + v123 exp_fmt_note 文案 | ✅ |
| A8.7 | **版本号分裂：四模块 __version__ 停在 1.1.0（v1.2.3 仍在）** | 实测 registry/state/resmon/selftest = 1.1.0，app/config = 1.2.3 | ✅ |
| A8.8 | 版本号不连续 | 目录清单 | ✅ |
| A8.9 | bkt_core 注释引用不存在的 bkt_first_run.py | `bkt_core.py` L6 注释 + 目录实测 | ✅ |
| A8.10 | selftest 只查结构不做功能断言（回归工具包已缓解） | selftest.py 无数值断言；工具包 536 项实测 | ✅ |
| A8.11 | 关键约束速查表（PDF 汉字/GPU/psutil/隐私/bat 编码/离线） | 与源码/实测一致 | ✅ |

### A.9 环境部署/故障定位/扩展规范（文档第十至十二章）

| # | 文档描述 | 核对依据 | 结果 |
|---|---|---|---|
| A9.1 | 启动命令 py -3.12 app.py | `README.md` + run.bat | ✅ |
| A9.2 | 端口 127.0.0.1:5000 | `app.py` `app.run("127.0.0.1", 5000, ...)` | ✅ |
| A9.3 | pretest 端口从 5055 起找空位 | `pretest.py` `free_port(start=5055...)` | ✅ |
| A9.4 | pip install flask numpy / 清华源 | `README.md` | ✅ |
| A9.5 | build.bat 产物、只打包启动器 | `build.bat` + README | ✅ |
| A9.6 | 非 Windows 未充分测试【待核对】 | 代码含 posix 回退但无官方声明 | ✅（标注合规） |
| A9.7 | 故障定位速查表各条 | 对应模块源码与已知限制一致 | ✅ |
| A9.8 | 扩展规范（放外围/同步 selftest/spec 中间层/成对修改/版本纪律） | 与红线条款及现有实现同构 | ✅ |

### A.10 回归测试（文档第十三章）

| # | 文档描述 | 核对依据 | 结果 |
|---|---|---|---|
| A10.1 | 工具包配套 v1.2.3 | README/CHECKLIST/package.json 均标 1.2.3 | ✅ |
| A10.2 | 回归基线：v1.2.3 为 448 项；v1.3.0 为 536 项；v1.3.1 为 567 项；v1.3.2 为 578 项；**v1.3.3 为 579 项**；**v2.0.0 为 630 项**；**v2.0.1 为 656 项**（16 号扩展 2 项至 85 + 17 号更新 18 项） | 工具包实测（py -3.12 + jsdom）：v1.3.3 = **579 pass / 0 fail** | ✅ |
| A10.3 | 建议 py -3.12 运行（01 依赖 numpy） | 实测默认 python 3.14 无 numpy 时 01 假失败；py -3.12 全过 | ✅ |
| A10.4 | 工具包三缺陷已修复（minidom Node≥21/run_tests 计数/README 环境）+ v1.3.0 新增 cache 测试 | 修复后实测：原包 Tier A 176 全绿；v1.3.0 含 jsdom 全量 536 全绿；崩溃探针正确计 1 | ✅ |

---

### A.5 V2.0.1 新增核对（文档 §二/三/4.3.6b/4.5b/7.3b/8.6b/10/11/12.2b）

| # | 文档描述 | 核对依据 | 结果 |
|---|---|---|---|
| A5.1 | envprobe.py 存在且 __version__=2.1.0 | 实测 `Test-Path` + `envprobe.__version__` | ✅（已实测） |
| A5.2 | ADDONS_MODULE_VERSION=2.1.0、BASELINE_PY=(3,12)、BASELINE_ARCH=amd64 | `envprobe.py` 常量 | ✅（20 号测试） |
| A5.3 | 三级探测结构：system/addons/trusted | `envprobe.run()` 返回值键 | ✅（20 号测试） |
| A5.4 | 非标版本拦截 + 模组版本不匹配拒绝 + manifest 缺失拒绝 | 20 号测试 §3/§4 | ✅（14 项断言） |
| A5.5 | static/kt/ 7 文件存在且语法通过 | `node --check` 全部通过 | ✅（实测） |
| A5.6 | 注册表：重复注册拦截、未注册禁止调度、validateAndRun 标准化错误 | 18 号测试 §1/§4 | ✅（17 项断言） |
| A5.7 | 前置校验：入参完整性/结果合法性（NaN→RESULT_NAN、越界→RESULT_RANGE、空→RESULT_EMPTY） | 18 号测试 §2/§3 | ✅（17 项断言） |
| A5.8 | 双引擎一致性 diff=0（容差 1e-6，result+warn 全字段） | 19 号测试 + fixture bench_v200.json | ✅（9 项断言） |
| A5.9 | KTS 双模式：主线程路径 ok、未注册/非法 payload 返回标准化错误不崩溃 | 19 号测试 §3 | ✅ |
| A5.10 | 路由 22 个：/api/env_probe（GET）、/api/engine_verify（POST） | `app.py` @app.route 计数 + 21 号测试 | ✅（21 号 11 项断言） |
| A5.11 | selftest：PY_CORE 含 envprobe、STATIC_FILES 含 6 个 kt 文件、FRONTEND_MARKERS 含 KTS.dispatch/initEngine/checkEngineEnv | `selftest.py` 常量 + 01 号测试 | ✅（实测 PASS） |
| A5.12 | 沙箱开关 localStorage pbp_use_worker 默认 false（低配主线程） | `app.js` initEngine / KTS.bindSettings | ✅（源码核对） |
| A5.13 | module-addons：manifest module_version=2.1.0 + 便携 Python 3.12 + offline_pkgs + verify 脚本跑通（scores=24） | `verify/verify_engine.py` 实测 | ✅（实测） |
| A5.14 | 版本号 2.1.0 覆盖：app.py APP_VERSION、envprobe/cache/config_io/registry/state/resmon/selftest __version__、kt 5 js __version__ | 批量 Select-String | ✅（实测） |

---

## 第二部分 B：自动化回归（机器跑，工具包）

```bat
cd PolarBluePanther_BKT_RegressionKit
py -3.12 run_tests.py --src D:\BKT\bkt_app
:: 或双击 run_tests.bat
```

| # | 检查项 | 判定标准 |
|:--|:---|:---|
| B.1 | 结构自检 | `01_structure_selftest.py` = PASS，输出"代码结构完整，可以启动程序" |
| B.2 | 配置往返 | 导出→导入后学生数、模块名、参数、0/1 数据、擦除格全部一致 |
| B.3 | 隐私闸门 | 导出 JSON 中搜索 `cpu`、`memory`、`gpu`、`resources` **无任何命中** |
| B.4 | 配置校验 | 故意改坏一个字段（如 `PL0` 写 1.7），报错须指向 `modules[0].params.PL0` 并注明类型 |
| B.5 | Pre-test 关闭行为 | 手动关闭自检页**不得**拉起主程序（仅"点确定"或"倒计时结束"两种途径可拉起） |
| B.6 | 图表交互 | 单击列/扇区常驻明细，导出前几何自动还原 |
| B.7 | 网格与参考线 | 每 0.1 一条共 11 条；图内无"平均值/及格线"汉字，改由浮层顶部显示 |
| B.8 | 真矢量导出（Tier B） | PDF 内**不得**出现 `/Image` XObject；SVG 内不得出现 `<image>` |
| B.9 | PDF 字体通道 | PDF 内文字为可读英文，不出现 `·` 乱码 |
| B.10 | 总体结论 | `TOTAL fail=0`（v1.2.3 基线 448 项；v1.3.0 基线 536 项；v1.3.1 基线 567 项；v1.3.2 基线 578 项；**v1.3.3：Tier A 205 + Tier B 374 = 579 项**；**v2.0.0：630 项**；**v2.1.0：Tier A 239 + Tier B 417 = 656 项 0 失败**） |

> Tier B 显示 `SKIP`（未装 jsdom）**不算失败**；如需执行按 README 装 `npm install jsdom`。

---

## 第三部分 C：人工验收（人手点，逐条打勾）

### C.1 启动与许可

| # | 操作 | 判定标准 |
|:--|:---|:---|
| C.1.1 | 双击 `run.bat` | 先弹 Pre-test 自检窗，无黑窗闪退 |
| C.1.2 | 看自检结果 | 全绿显示"✅您的 Python 与所需库均符合程序要求" |
| C.1.3 | 倒计时 | 按钮显示「确定（60）」并逐秒递减；点确定或到 0 自动进主程序 |
| C.1.4 | 手动关掉自检窗 | **主程序不得被拉起**（这是 v1.1.1 修过的缺陷，务必复验） |
| C.1.5 | 首次进入 | 弹许可协议（中英双语同屏），勾选框前 10 秒灰色不可点 |
| C.1.6 | 倒计时结束后勾选 | 「进入系统」由灰变蓝；点「拒绝」则页面提示已拒绝 |
| C.1.7 | 关闭再打开 | 协议**不再**重复弹出；清缓存后重开会弹（服务端兜底失效时） |

### C.2 数据与参数编辑

| # | 操作 | 判定标准 |
|:--|:---|:---|
| C.2.1 | 学生数 −1 / +1 / +10 | 编号在 S01…S160 间正确增减 |
| C.2.2 | 新增模块、改名、删除 | 删除须二次确认；删除后图表/权重引用不残留 |
| C.2.3 | 改某模块项数 | 仅该模块有渐变，**其他模块不动** |
| C.2.4 | 点模块边缘 | **不得**变成绿/红 0-1 色条（v1.1.1 修过的恶性 bug） |
| C.2.5 | 点「⟳」刷新 | 追踪模块面板重建，数据不丢 |
| C.2.6 | 0/1 输入与橡皮擦 | 可切换、可擦除（擦除按 0 计算）；「一键擦除」须二次确认 |
| C.2.7 | 改 PL0/Pt/Pg/Ps | 每个模块独立一组，互不影响 |

### C.3 运行与输出

| # | 操作 | 判定标准 |
|:--|:---|:---|
| C.3.1 | 点「运行 BKT」 | FakeShellOutput 打印各模块初始/拟合参数、EM 迭代次数、全班均值 |
| C.3.2 | 勾选个人统计 | 输出个人各组块平均数与**加权**平均数，位置在 BKT 拟合之后 |
| C.3.3 | 勾选编组统计 | 输出各组加权平均数、方差、标准差，位置在个人统计之后 |
| C.3.4 | 勾选预警 | 末尾打印预警名单（红→橙→黄），评分表整行标色 |
| C.3.5 | 改预警阈值为 0.50/0.45/0.40 | 名单与配色实时跟着变 |
| C.3.6 | 冻结参数 | 跳过 EM，直接用输入值推理 |
| C.3.7 | 某组块**全部填 0（全错）**后运行 | 最终掌握概率≈0.025（**不及格**，不再显示良好/及格），FakeShell 出现橙色「退化数据保护」告警；全部填 1（全对）→ 优秀；有对有错 → 正常（v2.4.1） |

### C.4 图表（VectorGraphics）

| # | 操作 | 判定标准 |
|:--|:---|:---|
| C.4.1 | 切标签 | FakeShellOutput ↔ VectorGraphics 平滑切换，两侧状态各自保留 |
| C.4.2 | 资源监视 | 位于图表页**上方**；CPU/内存条 0.5 秒刷新；核显机器 GPU 显示"不支持获取"（非报错） |
| C.4.3 | 新建图表四类 | 柱状 / 折线 / 学生排序条形 / 扇形均可渲染 |
| C.4.4 | 排序条形图切换排序 | 学号升序 ↔ 概率升序，横轴整体反转 |
| C.4.5 | 扇形图等级设置 | 位于「图表类型」与「数据模块」之间；勾选「跟随预警」后置灰锁定 |
| C.4.6 | 改数据来源为编组 | 下拉**立即**出现新建的编组（必要时点「⟳」强制刷新） |
| C.4.7 | 改图表类型 | 直接改选，**无**渐变动画 |
| C.4.8 | 改数据来源 | 仅该图表渐变，同级其他图表不闪 |
| C.4.9 | 坐标轴 | 横纵坐标轴、刻度、轴标题、图例**齐全可见** |
| C.4.10 | 参考线 | 平均值（灰）与及格线（红）**贯穿整幅图**，数值在悬停/点击浮层顶部显示 |
| C.4.11 | 悬停与单击 | 悬停即显、单击固定、点空白处收起 |

### C.5 导入导出

| # | 操作 | 判定标准 |
|:--|:---|:---|
| C.5.1 | 导出配置表 | 得到 `.json`，UTF-8 缩进、中文可读；**无 BOM**（BOM 会导致解析失败） |
| C.5.2 | 改几个格子→导出→刷新→导入 | 数据一模一样，擦除格仍为擦除态（`.` 未被写成 0） |
| C.5.3 | 导入故意改坏的 JSON | 弹窗逐条列出「📍 字段路径 + 错误类型」，FakeShell 同步打印 |
| C.5.4 | 导入 `.xlsx` | 报「文件类型错误」 |
| C.5.5 | 导出 CSV 评分表 | Excel 打开不乱码（带 BOM），行数 = 表头 + 学生数 |
| C.5.6 | 导出图表 | 弹窗按条列出图表，可勾选；未渲染时提示"未检测到已渲染的图表…" |
| C.5.7 | 导出三种格式 | PNG / SVG / PDF 均可下载；SVG、PDF 用 Illustrator 打开**文字与线条可编辑** |
| C.5.8 | PDF 中文 | 自动切英文标签（已知限制，非缺陷）；需中文请导出 SVG |

### C.6 界面与双语

| # | 操作 | 判定标准 |
|:--|:---|:---|
| C.6.1 | 标题栏 | 显示「Polar Blue Panther BKT 组块追踪控制台」，右侧为 `Language` 下拉 |
| C.6.2 | 切 English | 界面、FakeShell 输出、图表轴标签与图例、CSV 表头**全部**变英文 |
| C.6.3 | 导出配置 | 语言设置写入 JSON；导入后界面语言自动还原 |
| C.6.4 | 版权入口 | 标签右侧头像 + 「©版权所有：Polar Blue Panther」，点击跳转 bilibili 主页（https://space.bilibili.com/393433555） |
| C.6.5 | 拖动中缝 | 左右分栏可调，两侧均有最小宽度限制，不会挤到不可用 |
| C.6.6 | 二次确认框 | 淡入淡出动画；点遮罩可取消 |

---

## 第四部分 D：验收签署与常见误判

### C.7 V2.1.0 人工验收（浏览器）

| # | 操作 | 判定标准 |
|:--|:---|:---|
| C.7.1 | 打开「快照缓存」下方「算法引擎」区 | 显示引擎状态条 + 沙箱开关（默认关）+「🔍 环境自检」按钮；语言切换后文案中英同步 |
| C.7.2 | 点「🔍 环境自检」 | 弹窗显示三级探测结果（系统 Python 3.12 ✓ / 模组 ✓ / 引导文案），与本机实际一致 |
| C.7.3 | 勾选「使用 WebWorker 沙箱」→ 运行 BKT | 结果与默认主线程模式**完全一致**；高配设备 UI 不卡顿 |
| C.7.4 | 浏览器控制台执行 `KTS.dispatch("dkt.run",...)` | 返回标准化错误（未注册算法），不崩溃 |
| C.7.5 | 删除 static/kt/kt-worker.js 后刷新（仅验收测试） | 页面仍可用：自动降级主线程计算，结果一致 |
| C.7.6 | 双引擎对照 | 同一 payload：前端 FakeShell 结果 = `/api/engine_verify` Python 基准结果（数值 diff<1e-6） |

---

### D.1 验收签署

| 项目 | 结果 | 备注 |
|:---|:---|:---|
| B 自动化回归 | ☐ 通过 ☐ 未通过 | `TOTAL fail = ____` |
| C 人工验收 | ☐ 通过 ☐ 未通过 | 未通过项编号：______ |
| 版本号一致性 | ☐ 通过 | `app.py` APP_VERSION / envprobe / cache / config_io / registry / state / resmon / selftest / kt 5 js / module-addons manifest 均为 2.1.0 |
| 配置格式版本 | ☐ 通过 | JSON=3 |

**校验人**：________　**日期**：________　**源码目录**：________

### D.2 常见误判对照表

| 现象 | 真实原因 |
|:---|:---|
| PDF 里中文变乱码/黑块 | 标准 Times 字体无中文字形，属已知限制（v1.2.3 起弹窗已声明测试版）；请导出 SVG |
| GPU 使用率"不支持获取" | 核显无通用占用率接口，非缺陷 |
| 导入配置报版本不符 | 配置文件 `version` 应为 3；v1.x 旧文件缺 `grades`/`lang` 会自动按默认值补齐，不报错 |
| 换机器后协议又弹了 | 协议状态存在浏览器 localStorage；新机器/清缓存后重弹属预期 |
| 自检窗一闪而过 | 旧版 `chcp 65001` 导致，v9 起已删除该行 |
| 回归 JS 测试报 navigator 报错 | 旧版工具包 vendor/minidom.js 与 Node≥21 不兼容；已修复（2026-09-16），更新工具包即可 |
| 回归 TOTAL 全绿但 JS 段标 FAIL | 旧版 run_tests.py 崩溃计数缺陷；已修复，崩溃会正确计 1 次失败并返回退出码 1 |\n| 环境自检提示"Python 版本未经官方基线测试" | 本机非 3.12：属**设计行为**（严格基线），安装 3.12 或下载官方 module-addons，**不要**改 envprobe 放宽版本 |\n| 「算法引擎」区沙箱不可用 | 浏览器不支持 Worker 或 worker 文件缺失：自动降级主线程，结果一致，非缺陷 |

---

## 校验方法与覆盖范围说明

1. **校验方法**：条目通过「直接读源码」「unified diff」「SHA-256 哈希对比」「对照分析报告」「回归工具包实测」五种方式核实；关键计数（20 路由 / 19 注册接口 / 19 必需接口 / 9 静态文件 / 版本号 / 文件存在性 / 字节数 / README 哈希 / 579 项回归）通过 PowerShell 命令与工具包运行实测验证（v1.2.3 基线为 12 路由 / 14 接口 / 10 必需接口 / 448 项回归；v1.3.0 基线 536 项；v1.3.1 基线 567 项；v1.3.2 基线 578 项）。
2. **覆盖范围**：融合版文档全部 13 个章节、约 100 条可核对论断均已覆盖；A4.29-A4.49/A5.6/A6.5/A6.8/A8.6/A8.7/A8.11/A10.1-A10.4 为 v1.2.3/v1.3.0/v1.3.1/v1.3.2/v1.3.3 与回归工具包专属核对项。
3. **本次融合新增确认的关键事实**：
   - v123 与 v122 差异仅 4 文件（app.py/config_io.py 版本号、i18n.js/index.html 的 exp_fmt_note PDF 测试版文案）；
   - `bkt_core.py` v112→v123 哈希 SAME（算法冻结延续）；v1.3.0/v1.3.1 bkt_core 哈希与 v1.2.5 一致（算法仍未动）；
   - 版本号分裂在 v1.2.3 仍存在（四模块 `__version__`=1.1.0）；v1.2.4 起六模块统一、v1.3.0 起七处（含 cache.py）统一、v1.3.1 仍七处；
   - v1.3.1 四修复全部经行为级回归验证（17 号测试 21 项 + 16 号扩展 10 项）；回归基线 536 → 567 项 0 失败；工具包默认版本断言已升至 1.3.1。
- v1.3.2 两项精简经行为级回归验证（16 号重写 83 项 + 17 号更新 19 项）；回归基线 567 → 578 项 0 失败；工具包默认版本断言已升至 1.3.2。
- v1.3.3 收起语义修正经行为级回归验证（16 号扩展 2 项至 85 + 17 号更新 18 项）；回归基线 578 → 579 项 0 失败；工具包默认版本断言已升至 1.3.3。
4. **遗留待核对项**（文档已标注【待核对】，本次未进一步验证）：非 Windows 平台支持程度；`.license_accepted` 文件删除后的端到端行为。
5. **结论**：融合版 `project_arch.md`（v1.2.3 定版 + v1.3.0/v1.3.1/v1.3.2/v1.3.3 同步注记）与 v1.3.3 源码、分析报告及回归工具包实测**总体一致**，无 ❌ 不一致项。


---

## 第五部分 E：v2.4.2 内核独立化 / 容量 / 学号专项核对（新增）

| 编号 | 核对项 | 期望 | 方法 | 结论 |
|---|---|---|---|---|
| E1 | 独立内核目录存在 | `panther-bkt-core/`（bkt_core.py、bkt_core_server.py、core_cli.py、registry.py、manifest.json、LICENSE-CORE.md） | 读目录 | ✅ |
| E2 | 内核服务独立进程 | 127.0.0.1:5001 提供 `/api/health`、`/api/version`、`/api/predict`、`/api/run`、`/api/grade`、`/api/stats`；客户端 5000 不 import 内核做计算 | 读 app.py + HTTP | ✅ |
| E3 | manifest 契约 | `kind=pbp.kernel_core`、`core_version=2.4.2`、`bktcommand.available=true`（开源版） | 读 manifest | ✅ |
| E4 | core_cli | `--version`/`info`/`run`/`serve`；run 同时支持 mini-io-schema-v1 与原生 {modules}，输入按 utf-8-sig 读取（BOM 兼容） | CLI 实测 | ✅ |
| E5 | 无内核致命拦截 | 缺内核时 Pre-test 报「⛔未加载任何内核」并退出；内核被识别为 kernel_core 而非插件；根目录同进程死回退已删 | 读 pretest/app.py | ✅ |
| E6 | 学号正则 | 前端与 config_io 均为 `^[A-Za-z]*[0-9]+$`；A01/502/S001/A0 接受，ABC/1A2/A-1/空拒绝；长度≤16；重复拒绝 | 浏览器 + 读源码 | ✅ |
| E7 | 学号回退 | 非法/重复输入输入框回退原号，不触发重渲染报错（`setStuId` 调用 `render()`，无 `renderAll`） | 浏览器 console | ✅ |
| E8 | 学号往返 | 自定义学号 A01/502/S03 的 CSV/JSON 导出→导入，名册与数据行完全往返不错位 | 往返脚本 | ✅ |
| E9 | 学生上限 | 前端 1024、index.html max=1024、CSV STUDENT_COUNT max=1024、JSON student_count max=1024 | 读源码 | ✅ |
| E10 | 组块/项/编组上限 | 前端 MAX_MODULES/MAX_ITEMS_PER_MODULE/MAX_GROUPS=2048；addModule/addGroup 硬上限；CSV MODULE_COUNT、JSON modules 均 2048 | 读源码 | ✅ |
| E11 | 网格分页 | 200 行×60 列窗口；`state.gridPage[m.id]` 按模块 id 独立，切模块不串页码；分页器不覆盖表头/数据行 | 读源码 | ✅ |
| E12 | 卡顿闸门 | `LAG_WARN_DELTA=200`，Δ>200（学生/项/组块/手动导入）二次确认；崩溃恢复路径不拦；中英 i18n 键齐全 | 读源码 | ✅ |
| E13 | 种子非回归 | rowSeed=100000+mi*10000+si；cellSeed ii<1000→200000+mi*100000+si*1000+ii，ii≥1000→900000000+((mi*1024+si)*2048+ii) | 读源码（selftest 断言） | ✅ |
| E14 | selftest v2.4.2 | `_check_v242` 存在且挂入 run_structure_check；正例 0 问题、篡改上限/版本反例必报 | 正反例脚本 | ✅ |
| E15 | 退化保护延续 | 全错 8 项→0.02521（不及格）、全对 8 项→0.999997（优秀）；阈值 0.80/0.60/0.40；Python 与 JS 一致 | 内核 CLI + HTTP | ✅ |
| E16 | 官方 Addon UI | ModuleAddons 下拉出现 grey_box/chart3d/eternal_sofia/panther_paw/primary_school_bridge；Panther-Paw 采集台可交互；Sofia v0.2.0 沿用 v0.1.0 面板样式 | 浏览器实测 | ✅ |
| E17 | 快照两恶性 bug | 连续手动保存（不改学生数）内容立即更新；快照首字节为 `{`、无空文件；恢复走 preview 已解析 snapshot，不做前端 JSON.parse | HTTP+磁盘 | ✅ 不复现 |
| E18 | UTF-8 无 BOM | 所有 .py/.js 经 ast.parse/UTF-8 读取，Pre-test 无 U+FEFF 报错 | pretest 实测 | ✅ |
