# PBP official plug-in module · Merit-Funnel (v0.1.0)

> **Bilingual edition / 双语版本**：本文件英文译文在前、中文原文在后；译文为机器辅助参考译文，若与中文原文有歧义，以中文原文为准。
> The English translation appears first, followed by the original Chinese text. The translation is machine-assisted for reference; the Chinese original prevails.


- addon_id：`pbp.merit_funnel`
- Official signature: `PBP-OFFICIAL-MERIT-FUNNEL` (official module, already in the main program
`addon_loader.OFFICIAL_ADDONS` and `plugin_scanner.OFFICIAL_PLUGINS` are registered in two whitelists)
- License: MIT (official plug-in modules adopt MIT)
- Compatible with main program: `compat_app >= 2.4.2, < 3.0.0`
- Authorization: `read_bkt_payload`, `build_tracking_layout`, `import_to_bkt`

## 1. Function (what problem is solved)

In reality, a question often does not test all knowledge blocks. If you also fill in 0 for the "not tested" block,
It is equivalent to the default that students "can't" and are not rigorous; and the BKT core does not recognize blank spaces.

The Excellent Funnel allows teachers to break down questions by **question → dimension**:

- Only one knowledge block (BKT module/module) is attached to each dimension;
- Each big question can be divided into up to **256** dimensions (such as (1) and (2) of subjective short-answer questions);
- Each dimension is an **observation item (item)** in its corresponding block.

Solution A, zero-change kernel: BKT inherently supports "each student has a different number of observations for each block (the sequence is variable length)".
After dimension grouping, each block naturally receives a series of consecutive 0/1 observations arranged in time sequence by question number.
Questions that are not tested in this block will not enter this block sequence at all - **neither mistakenly fill in 0's nor rely on blanks**.

## 2. Two projections (one source data, two views)

- **Projection A (teacher view, vertically aligned)**: sparse matrix of rows = dimensions, columns = chunks,
`●` means that this block will be tested in this dimension, and `—` means that it will not be tested, which facilitates vertical verification of the "topic-block" correspondence.
- **Projection B (BKT view, horizontally coherent)**: Each block has a series of observation slots arranged in order of question number,
That is, the continuous sequence of observations that is actually fed to the BKT (answer 0/1 is subsequently entered in the main control grid or Panther-Paw).

## 3. Directory structure

```
pbp.merit_funnel_v0.1.0/
├─ manifest.json                 # 模组清单（id/版本/签名/入口/UI/权限）
├─ LICENSE                       # MIT
├─ README_PBP_merit_funnel.md    # 本文件
├─ merit_funnel_engine/
│  ├─ __init__.py
│  ├─ addon_entry.py             # 入口类，注册 get_status/validate_plan/materialize
│  └─ materializer.py            # 纯数据：计划校验 + 快照物化（不依赖 Flask/DOM）
└─ ui/
   ├─ panel.html                 # 注入 ModuleAddons 标签页的面板片段
   └─ panel.js                   # 面板逻辑（mf 前缀、幂等、中英双语）
```

## 4. Data flow and architectural boundaries

```
面板输入（大题/维度/组块）
   │  window.PBPAddon.invoke("materialize", [plan, base, mode])
   ▼
后端 materializer（校验 + 生成完整快照 + 两份投影）
   │  返回 snapshot（与主控 applySnapshot 同构）
   ▼
window.PBPAddon.importToBkt(snapshot)   ← 受控写入边界（主程序 app.js）
   │  主程序校验上限 → applySnapshot → 持久化
   ▼
主控出现对应组块/项（之后录入 0/1，跑标准 BKT）
```

- **Read-only script**: `window.PBPAddon.hostConsole()` Returns the current master's
`nStudents / modules[{name, items, params, data(1/0/null)}]` for "Import Master"
and "Append" mode to retain recorded data.
- **Controlled Write**: The only write channel is `window.PBPAddon.importToBkt(snapshot)`,
It does the capacity gate in the main program (`MAX_STUDENTS=1024 / MAX_MODULES=2048 /
MAX_ITEMS_PER_MODULE=2048`）后调用 `applySnapshot`, the same path as crash recovery/configuration import.
- The module does not directly access or modify the main program `state`, and does not contain or modify any BKT inference code.

## 5. Import mode

- **append (default)**: retain existing chunks and recorded data; the dimensions of this volume are appended as new observations in chunks;
New chunks are created at the end. If you import the same volume repeatedly, additional volumes will continue to be added. Please pay attention before importing.
- **Overwrite replace**: Clear the existing chunks and rebuild only this volume (the panel will confirm twice and cannot be restored).

## 6. Development requirements/conventions

1. Panel JS always uses `window.PBPAddon` bridge (`invoke / hostConsole / importToBkt`),
It is not directly connected to the internal state of the main program and does not operate other module UIs.
2. The DOM id has the unified `mf` prefix; the script may be injected repeatedly, and the "reuse surviving closure and re-render only" process has been implemented.
3. The structure/upper limit rules are based on the backend `materializer.py` (256 dimensions per question, single block ≤2048 items);
The main program host bridge will also perform a capacity gate again for double checks.
4. Question type (choice/fill in the blank/judgment/short answer/writing) is only metadata and does not affect the BKT structure;
Each dimension ultimately contributes only one observation slot to the corresponding block.
5. To add new capabilities, please declare permissions in `manifest.json`; if you need to write master control, you can only use the new host bridge method.
`importToBkt` must not be bypassed.
6. This module is licensed by MIT and can be used, modified, and distributed freely, and the copyright statement must be retained.

---

<!-- ===== 中文原文 / Original Chinese Text ===== -->

# PBP 官方外挂模组 · 卓越漏斗 Merit-Funnel（v0.1.0）

- addon_id：`pbp.merit_funnel`
- 官方签名：`PBP-OFFICIAL-MERIT-FUNNEL`（官方模组，已在主程序
  `addon_loader.OFFICIAL_ADDONS` 与 `plugin_scanner.OFFICIAL_PLUGINS` 两处白名单登记）
- 许可证：MIT（官方外挂模组统一采用 MIT）
- 兼容主程序：`compat_app >= 2.4.2, < 3.0.0`
- 授权：`read_bkt_payload`、`build_tracking_layout`、`import_to_bkt`

## 1. 作用（解决什么问题）

现实中一道题往往**不考全部知识组块**。若给“不考”的组块也填 0，
等于默认学生“不会”，不严谨；而 BKT 内核又不承认空白。

卓越漏斗让教师按 **大题（question）→ 维度（dimension）** 拆题：

- 每个维度只挂**一个**知识组块（BKT 模块/module）；
- 每道大题最多拆 **256** 个维度（例如主观简答题的 (1)、(2) 小问）；
- 每个维度在其所属组块里就是一个**观测项（item）**。

方案甲、零改内核：BKT 本就支持“每个学生对每个组块的观测数不同（序列可变长）”。
维度归组后，每个组块天然收到一串按题号时间序排列的连续 0/1 观测，
未考该组块的题根本不会进入该组块序列——**既不误填 0，也不依赖空白**。

## 2. 两份投影（一份源数据，两个视图）

- **投影 A（教师视图，纵向对齐）**：行=维度、列=组块的稀疏矩阵，
  `●` 表示该维度考此组块、`—` 表示不考，便于纵向核对“题目—组块”对应。
- **投影 B（BKT 视图，横向连贯）**：每个组块一串按题号顺序排列的观测槽位，
  即真正喂给 BKT 的连续观测序列（作答 0/1 随后在主控网格或 Panther-Paw 录入）。

## 3. 目录结构

```
pbp.merit_funnel_v0.1.0/
├─ manifest.json                 # 模组清单（id/版本/签名/入口/UI/权限）
├─ LICENSE                       # MIT
├─ README_PBP_merit_funnel.md    # 本文件
├─ merit_funnel_engine/
│  ├─ __init__.py
│  ├─ addon_entry.py             # 入口类，注册 get_status/validate_plan/materialize
│  └─ materializer.py            # 纯数据：计划校验 + 快照物化（不依赖 Flask/DOM）
└─ ui/
   ├─ panel.html                 # 注入 ModuleAddons 标签页的面板片段
   └─ panel.js                   # 面板逻辑（mf 前缀、幂等、中英双语）
```

## 4. 数据流与架构边界

```
面板输入（大题/维度/组块）
   │  window.PBPAddon.invoke("materialize", [plan, base, mode])
   ▼
后端 materializer（校验 + 生成完整快照 + 两份投影）
   │  返回 snapshot（与主控 applySnapshot 同构）
   ▼
window.PBPAddon.importToBkt(snapshot)   ← 受控写入边界（主程序 app.js）
   │  主程序校验上限 → applySnapshot → 持久化
   ▼
主控出现对应组块/项（之后录入 0/1，跑标准 BKT）
```

- **只读底稿**：`window.PBPAddon.hostConsole()` 返回当前主控的
  `nStudents / modules[{name, items, params, data(1/0/null)}]`，用于“导入主控底稿”
  和“追加”模式保留已录数据。
- **受控写入**：唯一写入通道是 `window.PBPAddon.importToBkt(snapshot)`，
  它在主程序内做容量闸门（`MAX_STUDENTS=1024 / MAX_MODULES=2048 /
  MAX_ITEMS_PER_MODULE=2048`）后调用 `applySnapshot`，与崩溃恢复/配置导入同路径。
- 模组**不直接访问、不修改**主程序 `state`，不包含也不修改任何 BKT 推理代码。

## 5. 导入模式

- **追加 append（默认）**：保留现有组块与已录数据；本卷维度按组块追加为新观测项；
  新组块在末尾新建。重复导入同一份卷会继续追加，导入前请留意。
- **覆盖 replace**：清空现有组块，仅按本卷重建（面板会二次确认，不可恢复）。

## 6. 开发要求 / 约定

1. 面板 JS 一律走 `window.PBPAddon` 桥接（`invoke / hostConsole / importToBkt`），
   不直连主程序内部状态、不操作其它模组 UI。
2. DOM id 统一 `mf` 前缀；脚本可能被重复注入，已做“复用存活闭包、只重渲染”处理。
3. 结构/上限规则以后端 `materializer.py` 为准（每题 256 维度、单组块 ≤2048 项）；
   主程序宿主桥还会再做一次容量闸门，双重把关。
4. 题目类型（选择/填空/判断/简答/写作）仅为元数据，不影响 BKT 结构；
   每个维度最终只对所属组块贡献一个观测槽位。
5. 新增能力请在 `manifest.json` 声明权限；需要写主控只能通过新增的宿主桥方法，
   不得绕过 `importToBkt`。
6. 本模组为 MIT 许可，可自由使用、修改、分发，须保留版权声明。
