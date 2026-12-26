# PBP Chart3D 3D chart rendering and export module / PBP Chart3D Rendering & Export Addon

> **Bilingual edition / 双语版本**：本文件英文译文在前、中文原文在后；译文为机器辅助参考译文，若与中文原文有歧义，以中文原文为准。
> The English translation appears first, followed by the original Chinese text. The translation is machine-assisted for reference; the Chinese original prevails.


- **addon_id**：`pbp.chart3d`
- **Version/Version**: `0.1.0`
- **Compatibility**: `compat_app >=2.4.0, <3.0.0`, manifest `schema_version = "2.4.0"`
- **License/License**: MIT License
- **Type**: Pure front-end panel plug-in module (`module_addon`, `kind = "panel"`); **Does not rely on Python runtime**, no need for `pbp.python_runtime` base.

---

## 1. What is this / Overview (Chinese)

This module adds an independent 3D chart workbench to the Polar Blue Panther BKT console (select "3D Chart Studio" from the drop-down menu of the **ModuleAddons** tab on the right side of the main interface). It renders the results of the latest BKT calculation into three 3D graphs and supports paper-level export:

| Chart | Three-dimensional meaning | Applicable scenarios |
| --- | --- | --- |
| **Scatter3D three-dimensional scatter** | X = students, Y = knowledge points, Z = mastery probability | See the overall distribution and polarization of the class at a glance |
| **Bar3D three-dimensional column** |
| **Surface3D Mastery Evolution Surface** |

Four exports:

- **HTML (interactive vector)**: Export **a single .html file**, inline with three sets of zero-dependency engines and current data of this module, **completely offline, double-click to open**. The graphics on the page are **real vector SVG** (not embedded bitmaps). Readers can use the browser to **drag and rotate with the mouse, zoom with the wheel (0.5×–2.2×), hover to view values, reset the viewing angle**, and save the current viewing angle as SVG** within the page. It is suitable for sending explorable 3D images as attachments/emails to others without installing any software.
- **SVG (True Vector)**: Outputs `<svg>` native lines and polygons, **not embedded bitmaps**, infinitely scalable in Illustrator / Inkscape / Thesis.
- **PNG (HD)**: Internal 720×460, export 1440×920 HD bitmap at 2× device pixel ratio.
- **JSON (data matrix)**: Export pure data such as students/knowledge points/probability matrices/binnings/trajectories to facilitate secondary analysis.

> The difference between interactive HTML and static SVG: Static SVG is a picture with a fixed perspective; interactive HTML is a miniature viewer that can rotate/zoom. Both graphics are real vectors, and HTML is a single file and does not rely on the Internet.

Color binning is consistent with the main program: **P ≥ 0.80 green (mastered)**; **0.40–0.80 yellow**; **P < 0.40 red (unmastered)**.

### Interaction

- Mouse dragging: horizontal rotation azimuth angle, vertical rotation pitch angle;
- Scroll wheel: zoom (0.5×–2.2×);
- Hover: Display the student/knowledge point/time step/accurate probability of mastering the point;
- Controls: chart type, student (surface chart), column student upper limit, zoom, grid switch, reset perspective, refresh data.

## 2. Directory structure and responsibilities / Files

```
pbp.chart3d_v0.1.0/
├── manifest.json                 # 模组清单（v2.4.0 协议，加载器识别入口）
├── README_PBP_chart3d.md         # 本文件
├── chart3d_engine/
│   ├── __init__.py               # 后端包说明（仅注册元信息/数据矩阵工具）
│   └── addon_entry.py            # Chart3DAddon：注册 5 个只读方法
├── ui/
│   ├── panel.html                # 面板骨架（内联 <style>，全部 [data-addon] 作用域隔离）
│   ├── c3d_math.js               # 零依赖软件 3D 引擎：正交相机+画家算法，归一化/建帧
│   ├── c3d_canvas.js             # Canvas2D 渲染器（交互预览、图例、PNG 导出）
│   ├── c3d_svg.js                # 真矢量 SVG 渲染器（与画布同坐标）
│   ├── c3d_html.js               # 可交互矢量 HTML 导出器（内联引擎+数据，离线拖拽/缩放）
│   └── panel.js                  # 面板控制器（数据读取、交互、双语、导出、轮询）
└── verify/
    ├── verify_chart3d.py         # 结构/清单/关键元素自检
    └── run_verify.bat            # Windows 一键自检
```

**Rendering pipeline (three layers, renderer replaceable)**:

```
最近一次 BKT result（只读）
   │  c3d_math.normalize()
   ▼
归一化矩阵（学生×知识点×概率 + 轨迹）
   │  c3d_math.buildFrame()：正交相机投影 → 与渲染器无关的 2D 图元 frame
   ├──► c3d_canvas.js  → 屏幕交互预览 / PNG
   ├──► c3d_svg.js     → 真矢量 SVG（坐标完全一致，所见即所导）
   └──► c3d_html.js    → 单文件可交互 HTML（内联上面三套引擎+数据，离线可拖拽/缩放）
```

## 3. Data sources and security boundaries / Data Boundary (important)

- This module **reads only** the host's latest running result `state.lastResult` (provided by the `app.js` top-level state, read with the realm classic script), **never writes back, does not modify any main program state, and does not change the BKT kernel**.
- The module does not import, inline or copy any BKT kernel code, nor is it directly connected to the kernel service port; all drawing is done in the local front end.
- If BKT has not been run yet, the panel will prompt "Please run BKT on the main interface first"; after the data is updated, the panel will automatically refresh in polling (about 1.5s, only when the panel is visible).
- The backend `chart3d_engine` only provides **read-only tool methods** such as `build_matrix / describe / get_chart_types / get_permissions / get_version`, and the frontend can render independently even if the backend bridge is unavailable (best-effort).
- Declared permissions: `read_bkt_result` (read-only results), `render_canvas` (canvas rendering), `export_file` (download to user-selected location via browser).

## 4. Installation method / Installation

Place according to the existing modules (such as gray box modules), **unzip and place it in any addon scan directory of the main program**, restart or refresh in "Environment Self-Check":

1. **Recommended (included with the program)**: Place `bkt_app/addons/` in parallel with other addon folders;
2. **or (outside the program)**: placed in the addons scanning directory of the upper level of `bkt_app`;
3. The folder name is for display purposes only, and the loader shall be based on `addon_id = pbp.chart3d` in `manifest.json`.

> This module is a pure front-end and does not require a portable Python package; do not mix the module directory into the `bkt_app/static/` main program resource directory.

## 5. About the "⭐Official / 🌐Community" logo / Whitelist Notice

This module is an official module, `official = true`, `signature = PBP-OFFICIAL-CHART3D` within `manifest.json`. However, the official signature whitelist of the v2.4.1 main program is hard-coded. As of the time of development, it only contains three signatures: runtime/grey-box/primary-school-bridge, and it does not yet include `PBP-OFFICIAL-CHART3D`.

Therefore, before the main program whitelist is updated, when this module is put into v2.4.1, the self-test and module management panel may display it as "🌐Community/Unofficial". This is not a module defect, but the main program whitelist is not synchronized; when subsequent main program versions add `PBP-OFFICIAL-CHART3D` to the official whitelist, it will automatically display as "⭐Official". As required in this round, the main program will not be modified**.

## 6. Explanation on Three.js (deviation from the plan)/Why not Three.js

The development environment is **offline environment**, Three.js cannot be obtained (cdnjs / unpkg / jsdelivr / npm are all unreachable), and about 600KB of third-party libraries cannot be manually inlined into the release package. Therefore, in this version** we have developed a set of zero-dependency software 3D renderer**:

- Orthographic camera (azimuth/elevation/zoom) + **Painter's algorithm** (sorted by depth);
- Canvas2D is responsible for interacting with PNG; the same set of projected coordinates generates **true vector SVG**.

`buildFrame()` produces "renderer-independent" primitives, and the renderer is an adapter structure: after the network is connected in the future, a Three.js renderer can be added as a parallel adapter without changing the panel or the data normalization pipeline (Canvas2D and SVG adapters are reserved for offline use). This deviation is recorded truthfully and does not affect the three types of diagrams, three types of exports and the acceptance of all functions of v0.1.0.

## 7. Development requirements / Development

- Pure front-end, it is prohibited to introduce network dependencies; new scripts must be declared in `manifest.json` and `ui.scripts` in the order of dependencies (math → canvas → svg → html → panel).
- All DOM id / CSS selectors are isolated with `c3d-` / `c3d_` / `[data-addon="pbp.chart3d"]` prefixes and must not pollute the main program global style.
- All user-visible copy must be bilingual in Chinese and English (`panel.js` within `I18N` dictionary, following the main program `#langSel`).
- No host data other than the results may be read, and no host data may be written back to the main program state.
- Run `verify/run_verify.bat` (structure/manifest/key element self-test) before committing.

---

## English Summary

**PBP Chart3D (`pbp.chart3d`, v0.1.0, MIT)** is a pure front-end panel addon for the PBP-BKT console. Select **"3D Chart Studio 3D Chart Studio"** in the **ModuleAddons** tab. It renders the latest BKT result as three 3D charts:

- **Scatter3D** — X student, Y skill, Z mastery;
- **Bar3D** — X skill, Y student, Z mastery (with a student cap for large classes);
- **Surface3D** — X skill, Y (resampled) time-step, Z mastery, per selected student.

Exports: a **single-file interactive HTML** (offline; real vector SVG; drag to rotate, wheel to zoom, hover for values, save-current-view SVG, no dependency), **true vector SVG** (native SVG elements, not an embedded raster), **2× hi-res PNG** (1440×920), and a **JSON data matrix**. Colors: P≥0.80 green, 0.40–0.80 yellow, <0.40 red.

**Data & safety boundary**: the addon only *reads* the host’s latest result (`state.lastResult`); it never writes back, never imports/copies kernel code, and never touches the kernel port. It needs **no Python runtime**.

**Engine note**: the build environment is offline and Three.js cannot be fetched, so v0.1.0 ships a dependency-free software renderer (orthographic camera + painter’s algorithm), with Canvas2D for interaction/PNG and a coordinate-identical real-vector SVG writer. `buildFrame()` is renderer-agnostic, so a Three.js adapter can be added later without touching the panel or data pipeline.

**Whitelist note**: the addon declares `official=true` and `signature=PBP-OFFICIAL-CHART3D`, but v2.4.1’s hard-coded official-signature whitelist does not yet include it; it may therefore show as “🌐 Unofficial” until a future main-program release adds the signature. This is not an addon defect.

**Install**: unzip into any addon scan directory (recommended: alongside other addons under `bkt_app/addons/`), then restart / refresh self-check.

## License

MIT License — see `LICENSE` text. Copyright © 2026 Polar Blue Panther (Alexei / project author).

---

<!-- ===== 中文原文 / Original Chinese Text ===== -->

# PBP Chart3D 三维图表渲染与导出模组 / PBP Chart3D Rendering & Export Addon

- **addon_id**：`pbp.chart3d`
- **版本 / Version**：`0.1.0`
- **兼容 / Compatibility**：`compat_app >=2.4.0, <3.0.0`，manifest `schema_version = "2.4.0"`
- **许可 / License**：MIT License
- **类型 / Type**：纯前端面板型外挂模组（`module_addon`，`kind = "panel"`）；**不依赖 Python 运行时**，无需 `pbp.python_runtime` 底座。

---

## 一、这是什么 / Overview（中文）

本模组为 Polar Blue Panther BKT 控制台新增一个独立的三维图表工作台（主界面右侧 **ModuleAddons** 标签页的下拉菜单中选择「三维图表台 3D Chart Studio」）。它把最近一次 BKT 计算的结果渲染为三种 3D 图，并支持论文级导出：

| 图表 | 三维含义 | 适用场景 |
| --- | --- | --- |
| **Scatter3D 三维散点** | X = 学生，Y = 知识点，Z = 掌握概率 | 一眼看全班整体分布与两极分化 |
| **Bar3D 三维柱状** | X = 知识点，Y = 学生，Z = 掌握概率 | 逐生×逐知识点对比，班级人多时可设学生上限 |
| **Surface3D 掌握演化曲面** | X = 知识点，Y = 时间步（等比重采样），Z = 掌握概率 | 观察单个学生掌握度随时间的连续抬升 |

四种导出：

- **HTML（可交互矢量）**：导出**单个 .html 文件**，内联了本模组三套零依赖引擎与当前数据，**完全离线、双击即开**。页面中的图形是**真矢量 SVG**（不是内嵌位图），阅读者可在浏览器里**鼠标拖拽旋转、滚轮缩放（0.5×–2.2×）、悬停查看数值、重置视角**，并可在页面内把当前视角**另存为 SVG**。适合把可探索的三维图随论文附件/邮件发给他人，无需安装任何软件。
- **SVG（真矢量）**：输出 `<svg>` 原生线条与多边形，**不是内嵌位图**，可在 Illustrator / Inkscape / 论文中无限缩放。
- **PNG（高清）**：内部 720×460，按 2× 设备像素比导出 1440×920 高清位图。
- **JSON（数据矩阵）**：导出学生 / 知识点 / 概率矩阵 / 分档 / 轨迹等纯数据，便于二次分析。

> 可交互 HTML 与静态 SVG 的区别：静态 SVG 是**一张定视角的图**；可交互 HTML 是**一个可转动/缩放的微型查看器**。两者图形均为真矢量，HTML 为单文件、不依赖网络。

颜色分档与主程序一致：**P ≥ 0.80 绿（掌握）**；**0.40–0.80 黄**；**P < 0.40 红（未掌握）**。

### 交互

- 鼠标拖拽：水平旋转方位角、垂直旋转俯仰角；
- 滚轮：缩放（0.5×–2.2×）；
- 悬停：显示该点的学生 / 知识点 / 时间步 / 精确掌握概率；
- 控件：图表类型、学生（曲面图）、柱体学生上限、缩放、网格开关、重置视角、刷新数据。

## 二、目录结构与职责 / Files

```
pbp.chart3d_v0.1.0/
├── manifest.json                 # 模组清单（v2.4.0 协议，加载器识别入口）
├── README_PBP_chart3d.md         # 本文件
├── chart3d_engine/
│   ├── __init__.py               # 后端包说明（仅注册元信息/数据矩阵工具）
│   └── addon_entry.py            # Chart3DAddon：注册 5 个只读方法
├── ui/
│   ├── panel.html                # 面板骨架（内联 <style>，全部 [data-addon] 作用域隔离）
│   ├── c3d_math.js               # 零依赖软件 3D 引擎：正交相机+画家算法，归一化/建帧
│   ├── c3d_canvas.js             # Canvas2D 渲染器（交互预览、图例、PNG 导出）
│   ├── c3d_svg.js                # 真矢量 SVG 渲染器（与画布同坐标）
│   ├── c3d_html.js               # 可交互矢量 HTML 导出器（内联引擎+数据，离线拖拽/缩放）
│   └── panel.js                  # 面板控制器（数据读取、交互、双语、导出、轮询）
└── verify/
    ├── verify_chart3d.py         # 结构/清单/关键元素自检
    └── run_verify.bat            # Windows 一键自检
```

**渲染管线（三层，渲染器可替换）**：

```
最近一次 BKT result（只读）
   │  c3d_math.normalize()
   ▼
归一化矩阵（学生×知识点×概率 + 轨迹）
   │  c3d_math.buildFrame()：正交相机投影 → 与渲染器无关的 2D 图元 frame
   ├──► c3d_canvas.js  → 屏幕交互预览 / PNG
   ├──► c3d_svg.js     → 真矢量 SVG（坐标完全一致，所见即所导）
   └──► c3d_html.js    → 单文件可交互 HTML（内联上面三套引擎+数据，离线可拖拽/缩放）
```

## 三、数据来源与安全边界 / Data Boundary（重要）

- 本模组**只读**宿主最近一次运行结果 `state.lastResult`（由 `app.js` 顶层状态提供，同 realm 经典脚本读取），**从不写回、不修改任何主程序状态、不改动 BKT 内核**。
- 模组**不 import、不内联、不拷贝任何 BKT 内核代码**，也不直连内核服务端口；所有绘图都在本地前端完成。
- 若尚未运行 BKT，面板会提示“请先在主界面运行 BKT”；数据更新后面板会自动轮询刷新（约 1.5s，仅在面板可见时）。
- 后端 `chart3d_engine` 仅提供 `build_matrix / describe / get_chart_types / get_permissions / get_version` 等**只读工具方法**，前端即便后端桥接不可用也能独立渲染（best-effort）。
- 声明的权限：`read_bkt_result`（只读结果）、`render_canvas`（画布渲染）、`export_file`（经浏览器下载到用户自选位置）。

## 四、安装方式 / Installation

参照现有模组（如灰箱模组）放置，**解压后放到主程序的任一 addon 扫描目录**即可，重启或在「环境自检」中刷新：

1. **推荐（随程序）**：放入 `bkt_app/addons/`，与其它 addon 文件夹并列；
2. **或（程序外部）**：放在 `bkt_app` 的上一级 addons 扫描目录；
3. 文件夹名仅作展示用途，加载器以 `manifest.json` 中的 `addon_id = pbp.chart3d` 为准。

> 本模组为纯前端，**不需要**便携式 Python 套件；**不要**把模组目录混入 `bkt_app/static/` 主程序资源目录。

## 五、关于“⭐官方 / 🌐社区”标识 / Whitelist Notice

本模组为官方模组，`manifest.json` 内 `official = true`、`signature = PBP-OFFICIAL-CHART3D`。但 **v2.4.1 主程序的官方签名白名单是硬编码的**，截至开发时仅包含 runtime / grey-box / primary-school-bridge 三个签名，**尚未包含 `PBP-OFFICIAL-CHART3D`**。

因此在主程序白名单更新前，将本模组放入 v2.4.1 时，自检与模组管理面板可能将其显示为「🌐社区 / Unofficial」。这**不是模组缺陷**，而是主程序白名单未同步；待后续主程序版本把 `PBP-OFFICIAL-CHART3D` 加入官方白名单后即自动显示为「⭐官方」。本轮按要求**不修改主程序**。

## 六、关于 Three.js 的说明（与企划案的偏离）/ Why not Three.js

开发环境为**离线环境**，无法获取 Three.js（cdnjs / unpkg / jsdelivr / npm 均不可达），且不能把约 600KB 的第三方库手工内联进发布包。因此本版本**自研了一套零依赖软件 3D 渲染器**：

- 正交相机（方位角 / 俯仰角 / 缩放）+ **画家算法**（按深度排序）；
- Canvas2D 负责交互与 PNG；同一套投影坐标生成**真矢量 SVG**。

`buildFrame()` 产出的是“与渲染器无关”的图元，渲染器是**适配器**结构：未来联网后，可在**不改面板、不改数据归一化管线**的前提下，新增一个 Three.js 渲染器作为平行适配器（Canvas2D 与 SVG 适配器保留作离线兜底）。该偏离如实记录，不影响 v0.1.0 的三种图、三种导出与全部功能验收。

## 七、开发要求 / Development

- 纯前端，禁止引入网络依赖；新增脚本须在 `manifest.json` 的 `ui.scripts` 中**按依赖顺序**声明（math → canvas → svg → html → panel）。
- 所有 DOM id / CSS 选择器以 `c3d-` / `c3d_` / `[data-addon="pbp.chart3d"]` 前缀隔离，**不得污染主程序全局样式**。
- 所有用户可见文案必须中英双语（`panel.js` 内 `I18N` 字典，跟随主程序 `#langSel`）。
- 不得读取结果之外的任何宿主数据，不得写回主程序状态。
- 提交前运行 `verify/run_verify.bat`（结构/清单/关键元素自检）。

---

## English Summary

**PBP Chart3D (`pbp.chart3d`, v0.1.0, MIT)** is a pure front-end panel addon for the PBP-BKT console. Select **“三维图表台 3D Chart Studio”** in the **ModuleAddons** tab. It renders the latest BKT result as three 3D charts:

- **Scatter3D** — X student, Y skill, Z mastery;
- **Bar3D** — X skill, Y student, Z mastery (with a student cap for large classes);
- **Surface3D** — X skill, Y (resampled) time-step, Z mastery, per selected student.

Exports: a **single-file interactive HTML** (offline; real vector SVG; drag to rotate, wheel to zoom, hover for values, save-current-view SVG, no dependency), **true vector SVG** (native SVG elements, not an embedded raster), **2× hi-res PNG** (1440×920), and a **JSON data matrix**. Colors: P≥0.80 green, 0.40–0.80 yellow, <0.40 red.

**Data & safety boundary**: the addon only *reads* the host’s latest result (`state.lastResult`); it never writes back, never imports/copies kernel code, and never touches the kernel port. It needs **no Python runtime**.

**Engine note**: the build environment is offline and Three.js cannot be fetched, so v0.1.0 ships a dependency-free software renderer (orthographic camera + painter’s algorithm), with Canvas2D for interaction/PNG and a coordinate-identical real-vector SVG writer. `buildFrame()` is renderer-agnostic, so a Three.js adapter can be added later without touching the panel or data pipeline.

**Whitelist note**: the addon declares `official=true` and `signature=PBP-OFFICIAL-CHART3D`, but v2.4.1’s hard-coded official-signature whitelist does not yet include it; it may therefore show as “🌐 Unofficial” until a future main-program release adds the signature. This is not an addon defect.

**Install**: unzip into any addon scan directory (recommended: alongside other addons under `bkt_app/addons/`), then restart / refresh self-check.

## License

MIT License — 见 `LICENSE` 文本。Copyright © 2026 Polar Blue Panther（阿列克谢 / 项目作者）。
