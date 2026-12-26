# PBP-BKT End User License Agreement

> **Bilingual edition / 双语版本**：本文件英文译文在前、中文原文在后；译文为机器辅助参考译文，若与中文原文有歧义，以中文原文为准。
> The English translation appears first, followed by the original Chinese text. The translation is machine-assisted for reference; the Chinese original prevails.


**Polar Blue Panther BKT Knowledge Tracking Console**
**Version: v2.4.3**
**Effective date: September 28, 2026**

---

## 1. Overview of the Agreement

This Agreement is a legal agreement between you, the end user, and Polar Blue Panther (the "Author") regarding the use of the Polar Blue Panther BKT Knowledge Tracking Console (the "Software" or "PBP-BKT").

This software is an **education and scientific research prototype system** and adopts a **four-layer hierarchical authorization system**. Please read all terms of this agreement carefully before using this software. Clicking "I have fully read and agree to all the above terms" means that you have read, understood and agreed to be bound by all the terms of this agreement.

---

## 2. System architecture and hierarchical authorization

### 2.1 Architecture Description

Starting from v2.2.0, this software adopts **process-level isolation architecture**:

| Components | Processes | Ports | License Agreement |
|---|---|---|---|
| BKT inference kernel | Independent process (local isolation sandbox) | 5001 | PBP own private license (closed source) |
| PBP Master Client | Standalone Process | 5000 | PBP Custom Private License (Closed Source) |
| Plug-in module | Independent process / independent directory | — | MIT License |
| Static resources and branding materials | Distributed with the client | — | CC-BY-NC-SA 4.0 |

**Core Architecture Principles**:
- The client and the kernel are **completely independent programs** and only communicate over the network through the HTTP API.
- The client does not import, copy or package any kernel code
- Call the kernel service of an independent process through a pure network API, and the client and the kernel are independently authorized
- Both the client and the kernel are licensed privately by the author and are not infective to each other.

### 2.2 Four-tier authorization system

#### First layer: BKT inference core (PBP has its own private license, closed source)

**Applicable modules**: `bkt_core.py`, `bkt_core_server.py`, kernel process `registry.py`

**License Nature**: Private and closed source, **not open source software**, only distributed as compiled binary, and the kernel source code is not disclosed.
- Applicable: non-commercial education and teaching, academic research, project demonstrations, personal study (non-commercial use only)
- Since v2.4.3, the kernel is no longer open source under AGPLv3, and the author retains all rights to the kernel.

**STRICTLY PROHIBITED**:
- Decompile, disassemble, reverse engineer the kernel, extract and restore the BKT algorithm and parameter estimation process
- Any form of commercial use (SaaS, commercial deployment, packaged sales, OEM integration, commercial course sales, profitable secondary distribution)
- Secondary distribution of the kernel or its decompiled/modified version
- Commercial License: For commercial use, please contact the author Polar Blue Panther via GitHub (https://github.com/ALEKCE233) or Bilibili (https://space.bilibili.com/393433555) to obtain

#### Second layer: PBP main client (PBP custom private license, closed source)

**Applicable modules**: `app.py`, `static/` (H5 front-end), `cache.py`, `config_io.py`, `state.py`, `resmon.py`, `envprobe.py`, `plugin_scanner.py`, `pretest.py`, `selftest.py`, `launcher.pyw`, `start_all.py`, packaged build script

**License Nature**: Private license, **not open source software**

**Internal testing phase**: Completely closed source binary distribution, no client source code is disclosed

**Scope of use**: Only for non-commercial academic research, non-commercial education and teaching, project demonstrations and paper presentations

**STRICTLY PROHIBITED**:
- Any form of commercial use (SaaS, commercial deployment, packaged sales, OEM, commercial courses, profitable distribution)
- Reverse engineering, decompilation, disassembly, extraction and restoration of source code
- Modify and tamper with client binaries
- Remove, obscure, or tamper with the original author's signature and copyright mark
- Secondary distribution, providing download images, integrating into other product distribution

#### The third layer: Plug-in module (MIT License, permanent)

**Applicable modules**: All official and third-party plug-in modules (`module-addons`)

**Official Mod List**:
1. Portable compatible Python runtime environment module (released)
2. LLM data analysis and interpretation module (under planning)
3. Three-dimensional vector drawing and data export module (under planning)
4. Iflytek Cloud Device Adaptation API Module (under planning)
5. Seewo teaching equipment cloud adaptation API module (under planning)

**MIT License**: The most liberal open source license, allowing free use, modification, distribution, commercial use, and integration into closed source products

**Only Obligation**: Keep the original copyright statement and license statement

**Important constraints**: The module code itself is fully open to MIT, but **the module's behavior of calling BKT kernel services is still subject to the kernel's private license**. It is prohibited to indirectly bypass the kernel authorization through modules for unauthorized commercial use or reverse engineering.

#### The fourth layer: static resources and brand materials (CC-BY-NC-SA 4.0)

**Applicable modules**: LOGO, brand vision, SVG charts, interface skins, project documents, user manuals, bilingual copywriting, supporting paper display materials

**CC-BY-NC-SA 4.0**: Attribution-NonCommercial-ShareAlike 4.0 International License

**Core Obligations**:
- Signature: Keep the signature of the original author, and the derivative works are marked as originating from this project
- Non-commercial: Non-commercial educational, academic, and research use only, commercial use prohibited
- Share Alike: Derivative works must be published under the CC-BY-NC-SA 4.0 license

---

## 3. Terms of Use

### 3.1 Scope of use

This software is limited to the following scenarios:
- ✅ Non-commercial education and teaching (teachers’ classroom demonstrations, student learning)
- ✅ Academic research and project demonstrations (knowledge tracking research, paper experiments)
- ✅Personal learning and non-profit technology exchange
- ✅ Used in thesis defense and presentations at academic conferences

**Strictly Prohibited** The following scenarios:
- ❌ Any form of commercial deployment and commercial services
- ❌ SaaS (Software as a Service) business model
- ❌ Package sales, pre-installed distribution, OEM integration
- ❌ Business course sales, paid training
- ❌ Profitable secondary distribution
- ❌ Integrate the Software (or modified versions thereof) into closed source commercial products

### 3.2 Obligation to retain signature

Any use, demonstration, or reference to this software must:
- Retain original author signature (Polar Blue Panther)
- Keep the copyright mark and license statement
- Prominently indicate "From the Polar Blue Panther BKT Project" in derivative works or presentation materials
- The original author's signature and copyright mark may not be removed, obscured or tampered with

### 3.3 Kernel usage and prohibition of reverse engineering

The BKT inference kernel (`bkt_core.py`, `bkt_core_server.py`) is the author's private closed source code and is distributed as a compiled binary. You **not**:
- Decompile, disassemble, reverse engineer kernel, extract or restore algorithms
- Modify and tamper with the kernel binary
- Restore the BKT algorithm logic and parameter estimation process through packet capture, reverse inference, etc.

**Note**: The closed source of the kernel does not affect your normal use of this software; the client and the kernel communicate through HTTP API, and both are authorized independently.

### 3.4 Kernel pluggable and replaceable

The core service of this software adopts a standardized HTTP API contract. You can replace the BKT core with:
- DKT (Deep Knowledge Tracing) kernel
- Other private commercial kernels
- Self-developed algorithm core

The replaced kernel is subject to its own license agreement and does not affect the license of other modules of this project. After replacing the kernel, the upper client, module, and interface do not need to be changed.

### 3.5 Module and plug-in library (new in v2.3.0)

Since v2.3.0, this system adopts a **dual-layer plug-in system**: plug-in components are divided into two layers: **module-addon (module, users can see it in the "Module Management Panel" and can be switched on and off)** and **plug-in (plug-in library, the underlying tools behind the module, which users cannot see and cannot directly operate)**; modules are further divided into **🟩basic base** and **🟢optional extension** according to their roles. By using the mod, you accept the following terms:

#### 3.5.1 The difference between base module and expansion module

- **🟩Basic base module**: The basic computing environment that the system depends on (such as the built-in portable Python runtime environment), **automatically loaded at startup, always enabled, and cannot be disabled**. Users do not need and should not turn it on or off; it does not affect your daily use.
- **🟢 Optional expansion module**: additional functions that can be switched on and off by yourself. You can enable or disable it as needed in the "Module Management Panel"; its start and stop status is recorded locally by the program `module_states.json` and will be automatically restored next time.
- **plug-in plug-in library**: The underlying tools that the module depends on are **not visible to the user and do not need to be operated** in the panel. They are automatically loaded/unloaded with the upper-layer module.

#### 3.5.2 User’s responsibility for installing third-party modules

- Official modules are released by the author and verified by digital signature; **Third-party (community) modules are released by third-party authors themselves, and the author does not make any guarantees on their quality, security, and compatibility**.
- You are **at your own risk** for downloading, installing, and enabling any third-party modules; please confirm that the source of a third-party module is trustworthy before installing it.
- The behavior, data processing, and impact of third-party modules on your machine are the responsibility of the publisher of the module and **does not constitute an obligation or warranty** from the author of this software.
- You may not install modules to circumvent the scope of use, signature obligations, and kernel licensing constraints of this Agreement (see 3.3 and 6.2 Commercial Compliance Boundaries).

#### 3.5.3 Module data privacy

- Module related status (which expansion modules are enabled/disabled) is only saved locally in `module_states.json`, **only records the module identification and switch status, and does not include any student response data, personal information or hardware information**.
- If the module itself generates student data, it is still bound by the software's principle of "purely running locally, no uploading, and no telemetry"; however, the actual data behavior of third-party modules is the responsibility of their publishers, and the author does not endorse the privacy implementation of third-party modules.
- The resource monitoring/snapshot privacy gate of the software itself also applies to the module status file: `module_states.json` will not be written to any student data or hardware information.

#### 3.5.4 Distinguishing responsibilities between official and third-party modules

| | Official Mods | Third-Party Mods |
|---|---|---|
| Published/Signed | Author published, digital signature verification (⭐Official) | Third party self-published (🌐Community/🔖Unsigned) |
| Quality/Safety Responsibility | The author is responsible for maintenance | **The third-party author who published this mod is responsible** |
| License | MIT | MIT (must retain its own copyright notice) |
| Impact on this software | Officially tested | Users bear their own risk |

---

## 4. Third-party dependency statement

This software relies on the following third-party open source libraries, and the copyright of each dependency belongs to its original author:

| Dependency library | Protocol | Purpose |
|---|---|---|
| pyBKT | MIT | BKT reference implementation |
| NumPy | BSD 3-Clause | Numerical Computation |
| Pandas | BSD 3-Clause | Data processing |
| Flask | BSD 3-Clause | Web Services Framework |
| Werkzeug | BSD 3-Clause | WSGI tool library |
| D3.js | ISC | Front-end vector visualization |

This project only calls third-party libraries through API. The warehouse does not contain any third-party source code, and the third-party source code is not embedded or tampered with. Users are responsible for complying with the original open source agreement of each dependency.

---

## 5. Privacy and Data Security

### 5.1 Local operation

This software is a desktop application that runs purely locally, and all data calculation and storage are completed locally by the user:
- No user data is collected
- Does not upload any data to the remote server
- Does not contain any telemetry, statistics, or ad tracking code
- Student data, configuration files, and cached snapshots are all stored in the user's local directory

### 5.2 Data security recommendations

- It is recommended to regularly back up important configuration files and exported data
- Cached snapshots (`cache/`) are used for crash recovery and do not contain sensitive personal information
- When uninstalling the software, please manually delete the local data directory

---

## 6. Disclaimer

This software belongs to the **Educational and Scientific Research Prototype System** and does not guarantee:

1. **Stability**: The stability and reliability of the production environment are not guaranteed, and there may be undiscovered defects.
2. **Accuracy**: Calculation results are for research reference only, absolute accuracy is not guaranteed, and should not be used in high-risk decision-making scenarios
3. **Universality**: Applicability to all teaching scenarios and research needs is not guaranteed.
4. **Continuous Maintenance**: Continuous maintenance and updates are not guaranteed, and the author reserves the right to stop maintenance at any time.
5. **Defect-free**: There is no guarantee that the software will be error-free, defect-free, or interruption-free.

**User bears all risks of use. Under no circumstances will the author be liable for any direct or indirect losses, including but not limited to loss of data, loss of profits, business interruption, deviation of research results, etc. **

---

## 7. Termination of license

The license granted to you by this Agreement **automatically terminates** when the following circumstances occur:

1. You violate any terms of this Agreement
2. You reverse engineer, decompile or commercially use the client
3. You remove or tamper with the author’s signature and copyright logo
4. You use this software for illegal purposes

After the license is terminated, you must:
- Stop using this software immediately
- Destroy all copies of the software (including but not limited to local installations, backups, distribution copies)
- Stop the distribution of any derivative works based on this software

---

## 8. Dispute Resolution

The formation, execution, interpretation and dispute resolution of this Agreement shall be governed by the laws of the People's Republic of China**.

Any dispute arising out of or related to this agreement shall first be resolved through friendly negotiation between the two parties; if the negotiation fails, either party has the right to file a lawsuit with the People's Court with jurisdiction over the location of the author.

---

## 9. Agreement changes

The author reserves the right to modify this Agreement at any time. The revised agreement will be released together with the software update. Your continued use of the modified software constitutes your agreement to be bound by the modified Agreement.

---

## 10. Contact information

- **Author**: Polar Blue Panther (ALEKCE233)
- **GitHub**: https://github.com/ALEKCE233
- **Project Repository**: https://github.com/ALEKCE233/Polar_Blue_Panther_BKT_Project-Release
- **Bilibili**: https://space.bilibili.com/393433555
- **Commercial licensing consultation**: Contact the author via GitHub or Bilibili
- **Technical Support and Feedback**: Submit an Issue in the project repository

---

## Protocol link

- **PBP kernel/client private license**: see LICENSE-CORE.md / LICENSE-CLIENT.md (closed source, not open to the public)
- **MIT License**：https://opensource.org/licenses/MIT
- **CC BY-NC-SA 4.0**：https://creativecommons.org/licenses/by-nc-sa/4.0/

---

Copyright © 2024-2026 Polar Blue Panther. All Rights Reserved.

The final interpretation right of this agreement belongs to the original author.

---

<!-- ===== 中文原文 / Original Chinese Text ===== -->

# PBP-BKT 最终用户使用协议（End User License Agreement）

**Polar Blue Panther BKT 知识追踪控制台**
**版本：v2.4.3**
**生效日期：2026年9月28日**

---

## 一、协议概述

本协议是您（最终用户）与 Polar Blue Panther（以下简称"作者"）之间关于使用 Polar Blue Panther BKT 知识追踪控制台（以下简称"本软件"或"PBP-BKT"）的法律协议。

本软件为**教育科研原型系统**，采用**四层分层授权体系**。在使用本软件前，请仔细阅读本协议全部条款。点击"我已完整阅读并同意以上全部条款"即表示您已阅读、理解并同意接受本协议的全部约束。

---

## 二、系统架构与分层授权

### 2.1 架构说明

v2.2.0 起，本软件采用**进程级隔离架构**：

| 组件 | 进程 | 端口 | 许可协议 |
|---|---|---|---|
| BKT 推理内核 | 独立进程（本地隔离沙箱） | 5001 | PBP 自有私有许可（闭源） |
| PBP 主客户端 | 独立进程 | 5000 | PBP 自定义私有许可（闭源） |
| 外挂模组 | 独立进程 / 独立目录 | — | MIT License |
| 静态资源与品牌素材 | 随客户端分发 | — | CC-BY-NC-SA 4.0 |

**核心架构原则**：
- 客户端与内核为**完全独立的两个程序**，仅通过 HTTP API 进行网络通信
- 客户端**不 import、不拷贝、不打包**任何内核代码
- 通过纯网络 API 调用独立进程的内核服务，客户端与内核为各自独立授权
- 客户端与内核均为作者私有闭源许可，互不传染

### 2.2 四层授权体系

#### 第一层：BKT 推理内核（PBP 自有私有许可，闭源）

**适用模块**：`bkt_core.py`、`bkt_core_server.py`、内核进程内 `registry.py`

**许可性质**：私有闭源，**不属于开源软件**，仅以编译后二进制分发，不公开内核源代码。
- 适用：非商业教育教学、学术研究、课题演示、个人学习（仅限非商业用途）
- 自 v2.4.3 起内核不再以 AGPLv3 开源，作者保留内核全部权利

**严格禁止**：
- 反编译、反汇编、逆向工程内核，提取还原 BKT 算法与参数估计过程
- 任何形式的商业使用（SaaS、商业部署、打包售卖、OEM 集成、商业课程售卖、盈利性二次分发）
- 二次分发内核或其反编译/修改版本
- 商业授权：如需商业使用，请通过 GitHub（https://github.com/ALEKCE233）或哔哩哔哩（https://space.bilibili.com/393433555）联系作者 Polar Blue Panther 获取

#### 第二层：PBP 主客户端（PBP 自定义私有许可，闭源）

**适用模块**：`app.py`、`static/`（H5 前端）、`cache.py`、`config_io.py`、`state.py`、`resmon.py`、`envprobe.py`、`plugin_scanner.py`、`pretest.py`、`selftest.py`、`launcher.pyw`、`start_all.py`、打包构建脚本

**许可性质**：私有许可，**不属于开源软件**

**内测阶段**：完全闭源二进制分发，不公开任何客户端源码

**使用范围**：仅限非商业学术研究、非商业教育教学、课题演示与论文展示

**严格禁止**：
- 任何形式的商业使用（SaaS、商业部署、打包售卖、OEM、商业课程、盈利性分发）
- 逆向工程、反编译、反汇编、提取还原源代码
- 修改、篡改客户端二进制文件
- 移除、遮挡、篡改原作者署名与版权标识
- 二次分发、提供下载镜像、集成到其他产品分发

#### 第三层：外挂模组（MIT License，永久不变）

**适用模块**：全部官方与第三方外挂模组（`module-addons`）

**官方模组清单**：
1. 便携式兼容 Python 运行环境模组（已发布）
2. LLM 数据分析解读模组（规划中）
3. 三维矢量绘图与数据导出模组（规划中）
4. 科大讯飞云设备适配 API 模组（规划中）
5. 希沃教学设备云适配 API 模组（规划中）

**MIT 许可**：最宽松的开源协议，允许自由使用、修改、分发、商业使用、集成到闭源产品

**唯一义务**：保留原版权声明与许可声明

**重要约束**：模组代码本身为 MIT 完全开放，但**模组调用 BKT 内核服务的行为，仍受内核私有许可约束**。禁止通过模组间接绕过内核授权进行未授权商业使用或逆向。

#### 第四层：静态资源与品牌素材（CC-BY-NC-SA 4.0）

**适用模块**：LOGO、品牌视觉、SVG 图表、界面皮肤、项目文档、使用手册、双语文案、论文配套展示素材

**CC-BY-NC-SA 4.0**：署名-非商业性使用-相同方式共享 4.0 国际许可协议

**核心义务**：
- 署名：保留原作者署名，衍生作品标注源自本项目
- 非商业：仅限非商业教育、学术、研究使用，禁止商业用途
- 相同方式共享：衍生作品必须采用 CC-BY-NC-SA 4.0 协议发布

---

## 三、使用条款

### 3.1 使用范围

本软件仅限以下场景使用：
- ✅ 非商业性质的教育教学（教师课堂演示、学生学习）
- ✅ 学术研究与课题演示（知识追踪研究、论文实验）
- ✅ 个人学习与非盈利性技术交流
- ✅ 论文答辩与学术会议中的演示使用

**严格禁止**以下场景：
- ❌ 任何形式的商业部署与商业服务
- ❌ SaaS（软件即服务）商业模式
- ❌ 打包售卖、预装分发、OEM 集成
- ❌ 商业课程售卖、付费培训
- ❌ 盈利性二次分发
- ❌ 将本软件（或其修改版本）集成到闭源商业产品中

### 3.2 署名保留义务

任何使用、演示、引用本软件的场景，必须：
- 保留原作者署名（Polar Blue Panther）
- 保留版权标识与许可声明
- 在衍生作品或演示材料中显著标注"源自 Polar Blue Panther BKT 项目"
- 不得移除、遮挡、篡改原作者署名与版权标识

### 3.3 内核使用与禁止逆向

BKT 推理内核（`bkt_core.py`、`bkt_core_server.py`）为作者私有闭源代码，以编译后二进制分发。您**不得**：
- 反编译、反汇编、逆向工程内核，提取或还原算法
- 修改、篡改内核二进制
- 通过抓包、反推等方式还原 BKT 算法逻辑与参数估计过程

**注意**：内核闭源不影响您正常使用本软件；客户端与内核通过 HTTP API 通信，二者各自独立授权。

### 3.4 内核可插拔与替换

本软件的内核服务采用标准化 HTTP API 契约，您可将 BKT 内核替换为：
- DKT（深度知识追踪）内核
- 其他私有商用内核
- 自研算法内核

替换后的内核适用其自身的许可协议，不影响本项目其他模块的许可。替换内核后，上层客户端、模组、界面全部无需改动。

### 3.5 模组与插件库（v2.3.0 新增）

自 v2.3.0 起，本系统采用**双层插件体系**：外挂组件分为 **module-addon（模组，用户可在"模组管理面板"看到、可开关）** 与 **plug-in（插件库，模组背后的底层工具，用户看不到、不可直接操作）** 两层；模组再按角色分为 **🟩基础底座** 与 **🟢可选扩展**。使用模组即表示您接受以下条款：

#### 3.5.1 底座模组与扩展模组的区别

- **🟩 基础底座模组**：系统运行依赖的基础运算环境（如内置便携 Python 运行环境），**启动时自动加载、永远处于启用状态、不可禁用**。用户无需也不应去开关它；它不影响您的日常使用。
- **🟢 可选扩展模组**：可自行开关的额外功能。您可在"模组管理面板"按需启用或禁用；其启停状态由程序记在本地 `module_states.json`，下次自动恢复。
- **plug-in 插件库**：模组依赖的底层工具，用户在面板中**看不到、也不需要操作**，随上层模组自动加载/卸载。

#### 3.5.2 用户安装第三方模组的责任

- 官方模组由作者发布、经数字签名验证；**第三方（社区）模组由第三方作者自行发布，作者不对其质量、安全性、兼容性作任何保证**。
- 您**自行承担**下载、安装、启用任何第三方模组的风险；安装第三方模组前请确认其来源可信。
- 第三方模组的行为、数据处理、对您机器的影响，由该模组的发布者负责，**不构成本软件作者的义务或担保**。
- 您不得通过安装模组的方式绕过本协议的使用范围、署名义务与内核授权约束（见 3.3、6.2 商业合规边界）。

#### 3.5.3 模组数据隐私

- 模组相关状态（哪些扩展模组启用/禁用）仅保存在本地 `module_states.json`，**只记录模组标识与开关状态，不包含任何学生作答数据、个人信息或硬件信息**。
- 模组本身若产生学生数据，仍受本软件"纯本地运行、不上传、不遥测"原则约束；但**第三方模组的实际数据行为由其发布者负责**，作者不对第三方模组的隐私实现作背书。
- 软件本身的资源监视/快照隐私闸门对模组状态文件同样适用：`module_states.json` 不会被写入任何学生数据或硬件信息。

#### 3.5.4 官方与第三方模组的责任区分

| | 官方模组 | 第三方模组 |
|---|---|---|
| 发布/签名 | 作者发布、数字签名验证（⭐官方） | 第三方自行发布（🌐社区/🔖未签名） |
| 质量/安全责任 | 作者负责维护 | **发布该模组的第三方作者负责** |
| 许可 | MIT | MIT（须保留其自身版权声明） |
| 对本软件的影响 | 经官方测试 | 由用户自行承担风险 |

---

## 四、第三方依赖声明

本软件依赖以下第三方开源库，各依赖版权归其原作者所有：

| 依赖库 | 协议 | 用途 |
|---|---|---|
| pyBKT | MIT | BKT 参考实现 |
| NumPy | BSD 3-Clause | 数值计算 |
| Pandas | BSD 3-Clause | 数据处理 |
| Flask | BSD 3-Clause | Web 服务框架 |
| Werkzeug | BSD 3-Clause | WSGI 工具库 |
| D3.js | ISC | 前端矢量可视化 |

本项目仅通过 API 调用第三方库，**仓库不包含任何第三方源码**，未嵌入、篡改第三方源码。使用者需自行遵守各依赖的原始开源协议。

---

## 五、隐私与数据安全

### 5.1 本地运行

本软件为**纯本地运行**的桌面应用，所有数据计算与存储均在用户本地完成：
- 不收集任何用户数据
- 不上传任何数据到远程服务器
- 不包含任何遥测、统计、广告追踪代码
- 学生数据、配置文件、缓存快照均存储在用户本地目录

### 5.2 数据安全建议

- 建议定期备份重要的配置文件与导出数据
- 缓存快照（`cache/`）用于崩溃恢复，不包含敏感个人信息
- 卸载软件时，请手动删除本地数据目录

---

## 六、免责声明

本软件属于**教育科研原型系统**，不保证：

1. **稳定性**：不保证生产环境的稳定性与可靠性，可能存在未发现的缺陷
2. **准确性**：计算结果仅供研究参考，不保证绝对准确性，不应用于高风险决策场景
3. **通用性**：不保证适用于所有教学场景与研究需求
4. **持续维护**：不保证持续维护与更新，作者保留随时停止维护的权利
5. **无缺陷**：不保证软件无错误、无缺陷、无中断

**使用者自行承担全部使用风险。在任何情况下，作者不对任何直接或间接损失承担责任，包括但不限于数据丢失、利润损失、业务中断、研究成果偏差等。**

---

## 七、许可终止

发生以下情况时，本协议授予您的许可**自动终止**：

1. 您违反本协议的任何条款
2. 您对客户端进行逆向工程、反编译或商业使用
3. 您移除或篡改作者署名与版权标识
4. 您将本软件用于非法用途

许可终止后，您必须：
- 立即停止使用本软件
- 销毁所有本软件的副本（包括但不限于本地安装、备份、分发副本）
- 停止任何基于本软件的衍生作品分发

---

## 八、争议解决

本协议的订立、执行、解释及争议解决均适用**中华人民共和国法律**。

因本协议引起的或与本协议有关的任何争议，双方应首先通过友好协商解决；协商不成的，任何一方均有权向作者所在地有管辖权的人民法院提起诉讼。

---

## 九、协议变更

作者保留随时修改本协议的权利。修改后的协议将在软件更新时一并发布。继续使用修改后的软件即表示您同意接受修改后的协议。

---

## 十、联系方式

- **作者**：Polar Blue Panther（ALEKCE233）
- **GitHub**：https://github.com/ALEKCE233
- **项目仓库**：https://github.com/ALEKCE233/Polar_Blue_Panther_BKT_Project-Release
- **哔哩哔哩**：https://space.bilibili.com/393433555
- **商业授权咨询**：通过 GitHub 或哔哩哔哩联系作者
- **技术支持与反馈**：通过项目仓库 Issue 提交

---

## 协议链接

- **PBP 内核/客户端私有许可**：见 LICENSE-CORE.md / LICENSE-CLIENT.md（闭源，不公开源码）
- **MIT License**：https://opensource.org/licenses/MIT
- **CC BY-NC-SA 4.0**：https://creativecommons.org/licenses/by-nc-sa/4.0/

---

Copyright © 2024-2026 Polar Blue Panther. All Rights Reserved.

本协议的最终解释权归原作者所有。
