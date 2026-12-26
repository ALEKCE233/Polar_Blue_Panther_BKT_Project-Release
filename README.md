# Polar Blue Panther BKT — Public Release Repository (v2.4.4-E)

This repository is the public release distribution of **Polar Blue Panther BKT (PBP-BKT) v2.4.4-E** — a locally running Bayesian Knowledge Tracing (BKT) console for STEAM classrooms.

## Contents

| Path | Description |
|---|---|
| `bkt_app/` | Main client (packaged EXE + supporting modules), BKT inference core, static frontend, documentation and licenses |
| `addons/` | Standard addons: `pbp.eternal_sofia_v0.2.0`, `PBP_bkt_grey_box_addon_v0.1.0`, `pbp.chart3d_v0.1.0`, `pbp.merit_funnel_v0.1.0`, `pbp.panther_paw_v0.1.0`, `pbp.primary_school_bridge_v1.1.0` |
| `PBP_Python_module_addon_v0.1.0/` | Official portable Python 3.12 runtime addon (base addon) |

## Quick Start

1. Open `bkt_app/` and double-click `PolarBluePanther_BKT.exe`.
2. The launcher starts the BKT inference core service (port 5001) and the main client (port 5000), then opens the local web console.
3. See `bkt_app/PBP_BKT教师使用手册.md` and `bkt_app/PBP_BKT用户使用与维护手册.md` for details. Both manuals are bilingual (English first, Chinese original second).

## Release Notices

- **No AI weights are included.** This public release package **does not include any AI model weight files (`.gguf`)**. Local LLM features of addons such as Eternal-Sofia require the user to obtain and place weights as described in `addons/pbp.eternal_sofia_v0.2.0/models/README_MODELS.md`.
- **Large CUDA runtime files.** Two files in `addons/pbp.eternal_sofia_v0.2.0/offline_pkgs/llama_variants/cuda12/` exceed GitHub's 100 MB per-file limit (`llama_cpp_python-0.3.35-py3-none-win_amd64.whl`, `cublasLt64_12.dll`). They are provided as the GitHub Release asset `pbp.eternal_sofia_v0.2.0_offline_pkgs_cuda12.zip`. Extract it back to `addons/pbp.eternal_sofia_v0.2.0/offline_pkgs/llama_variants/` if you need the CUDA 12 offline runtime.
- **Bilingual documentation.** All readable engineering-related documents (README, EULA, LICENSE files, user/teacher manuals, architecture documents, checksum checklist, addon READMEs) have an **English title**, with the **English translation first and the original Chinese text afterwards**. The Chinese original prevails.
- **Licensing.** Multi-licensed: PBP Proprietary Client License + PBP Proprietary Core License + CC BY-NC-SA 4.0 (assets/docs) + MIT (addons). AGPLv3 applies only to historical core versions v2.2.0–v2.4.2. Full notice: see `LICENSE`.

## Documentation Index (bilingual)

- `bkt_app/README.md` — main project README
- `bkt_app/EULA.md` — end-user license terms
- `bkt_app/LICENSE-ASSET.md`, `LICENSE-CLIENT.md`, `LICENSE-CORE.md`, `LICENSE-MODULE.md`
- `bkt_app/PBP_BKT教师使用手册.md` — teacher manual
- `bkt_app/PBP_BKT用户使用与维护手册.md` — user operation and maintenance manual
- `bkt_app/project_arch.md`, `project_arch_校验清单.md`, `ARCHITECTURE_COMPLIANCE_REPORT.md`, `DEV_GUIDE.md`, `DEVICE_ADAPT.md`
- `addons/.../README*.md` — addon documentation

## Contact

- **Author GitHub**: https://github.com/ALEKCE233
- **Bilibili**: https://space.bilibili.com/393433555
- **Project Repository**: https://github.com/ALEKCE233/Polar_Blue_Panther_BKT_Project-Release

## Copyright

Copyright (c) 2024-2026 Polar Blue Panther. All Rights Reserved.

---

# Polar Blue Panther BKT — 公开发布仓库（v2.4.4-E）

本仓库为 **Polar Blue Panther BKT（PBP-BKT）v2.4.4-E** 的公开发布版，是一款面向 STEAM 课堂的本地贝叶斯知识追踪（BKT）控制台。

## 仓库内容

| 路径 | 说明 |
|---|---|
| `bkt_app/` | 主客户端（打包 EXE 及支持模块）、BKT 推理内核、静态前端、文档与许可协议 |
| `addons/` | 标准外挂模组：`pbp.eternal_sofia_v0.2.0`、`PBP_bkt_grey_box_addon_v0.1.0`、`pbp.chart3d_v0.1.0`、`pbp.merit_funnel_v0.1.0`、`pbp.panther_paw_v0.1.0`、`pbp.primary_school_bridge_v1.1.0` |
| `PBP_Python_module_addon_v0.1.0/` | 官方便携式 Python 3.12 运行环境模组（基础底座模组） |

## 快速开始

1. 进入 `bkt_app/`，双击 `PolarBluePanther_BKT.exe`。
2. 启动器会拉起 BKT 推理内核服务（端口 5001）与主客户端（端口 5000），并自动打开本地 Web 控制台。
3. 详细说明见 `bkt_app/PBP_BKT教师使用手册.md` 与 `bkt_app/PBP_BKT用户使用与维护手册.md`，两份手册均为双语（英文在前、中文原文在后）。

## 发布声明

- **不含 AI 权重文件。** 本公开发布包**不包含任何 AI 大模型权重文件（`.gguf`）**。Eternal-Sofia 等模组的本地大模型能力需用户按 `addons/pbp.eternal_sofia_v0.2.0/models/README_MODELS.md` 的说明自行获取并放置权重文件后启用。
- **大型 CUDA 运行时文件。** `addons/pbp.eternal_sofia_v0.2.0/offline_pkgs/llama_variants/cuda12/` 下有两个文件超过 GitHub 单文件 100 MB 限制（`llama_cpp_python-0.3.35-py3-none-win_amd64.whl`、`cublasLt64_12.dll`），以 GitHub Release 附件 `pbp.eternal_sofia_v0.2.0_offline_pkgs_cuda12.zip` 形式另行提供；如需 CUDA 12 离线运行时，请解压回 `addons/pbp.eternal_sofia_v0.2.0/offline_pkgs/llama_variants/`。
- **双语文档。** 全部可读工程相关文档（README、EULA、LICENSE、用户/教师使用手册、架构文档、校验清单、模组 README）均为**英文标题**，**英文译文在前、中文原文在后**；如有歧义以中文原文为准。
- **许可协议。** 采用多协议：PBP 主客户端私有许可 + PBP 内核私有许可 + CC BY-NC-SA 4.0（素材/文档）+ MIT（外挂模组）。AGPLv3 仅适用于历史内核版本 v2.2.0–v2.4.2。完整声明见 `LICENSE`。

## 文档索引（双语）

- `bkt_app/README.md` — 项目主 README
- `bkt_app/EULA.md` — 最终用户协议
- `bkt_app/LICENSE-ASSET.md`、`LICENSE-CLIENT.md`、`LICENSE-CORE.md`、`LICENSE-MODULE.md`
- `bkt_app/PBP_BKT教师使用手册.md` — 教师使用手册
- `bkt_app/PBP_BKT用户使用与维护手册.md` — 用户使用与维护手册
- `bkt_app/project_arch.md`、`project_arch_校验清单.md`、`ARCHITECTURE_COMPLIANCE_REPORT.md`、`DEV_GUIDE.md`、`DEVICE_ADAPT.md`
- `addons/.../README*.md` — 各外挂模组说明

## 联系方式

- **作者 GitHub**：https://github.com/ALEKCE233
- **哔哩哔哩**：https://space.bilibili.com/393433555
- **项目仓库**：https://github.com/ALEKCE233/Polar_Blue_Panther_BKT_Project-Release

## 版权声明

Copyright (c) 2024-2026 Polar Blue Panther. All Rights Reserved.