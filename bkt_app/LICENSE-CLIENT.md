# LICENSE-CLIENT — PBP main client private license (Polar Blue Panther Proprietary Client License)

> **Bilingual edition / 双语版本**：本文件英文译文在前、中文原文在后；译文为机器辅助参考译文，若与中文原文有歧义，以中文原文为准。
> The English translation appears first, followed by the original Chinese text. The translation is machine-assisted for reference; the Chinese original prevails.


**Scope of application**: This document applies to the main client module in the Polar Blue Panther BKT (PBP-BKT) project, including but not limited to:

- `app.py` —— Flask main scheduling service (port 5000)
- `static/` —— H5 front-end page skeleton, interaction logic, style sheet
- `index.html` —— Front-end page skeleton
- `app.js` —— Front-end interaction logic
- `style.css` ——Interface style
- `i18n.js` —— Bilingual copywriting
- `license.js` —— License agreement pop-up window logic
- `d3charts.js` —— D3 vector visualization engine
- `vexport.js` —— Vector export module
- `kt/` —— Front-end algorithm engine reference implementation (only for fallback and reference, the actual calculation is through the kernel service API)
- `cache.py` - Snapshot caching and crash recovery
- `config_io.py` —— Configure IO verification
- `state.py` ——Status management
- `resmon.py` —— System resource monitoring
- `envprobe.py` ——Environmental level three self-inspection
- `plugin_scanner.py` - PBP open source plug-in standard communication protocol detection
- `pretest.py` - Start preflight service
- `selftest.py` —— Code self-test module
- `launcher.pyw` - interfaceless launcher
- `start_all.py` ——Dual process startup script
- Packaged build scripts (`build.bat`, `run.bat`, etc.)
- Offline static bottom page (`pretest_nopython.html`)

The main client runs in an independent process (port 5000), only calls the BKT inference kernel service (port 5001) through HTTP API, and does not hold, import, or copy any kernel code.

---

## 1. Nature of license

This main client uses **Polar Blue Panther custom private license** (Proprietary License), which is not open source software**.

### 1.1 Internal beta stage

Currently in **internal beta**, the main client is provided as a **fully closed source binary distribution**:
- Do not disclose any client source code
- Only compiled executable files (EXE) are provided
- Internal test participants are required to sign a confidentiality agreement (see "PBP-BKT End User Agreement" for details)

### 1.2 Public beta stage

After entering the public beta stage, the author **reserves the final decision on whether to disclose the client source code**:
- Authors may choose to continue closed source distribution
- The author can choose to open source some parts (such as tool code)
- The author can choose to be completely open source (need to declare separate license agreement)

Without written authorization from the author, no one may claim the open source rights of the client source code.

---

## 2. Terms of use

### 2.1 Scope of License

This license grants the user a **non-exclusive, non-transferable, limited right to use**, limited to the following scenarios:

- **Non-Commercial Academic Research**: Knowledge tracing research by individuals or academic institutions
- **Non-commercial education and teaching**: teacher classroom demonstration, student learning and use
- **Project Demonstration and Thesis Display**: Used in demonstrations at academic conferences and thesis defenses

### 2.2 Strictly prohibited conduct

Without written authorization from the author, the following actions are **strictly prohibited**:

1. **Commercial use**:
- Any form of commercial deployment (internal commercial use, customer-oriented commercial services)
- SaaS (Software as a Service) business model
- Package sales, pre-installed distribution, OEM integration
- Business course sales, paid training
- Profitable secondary distribution

2. **Reverse Engineering**:
- Decompilation, disassembly, reverse engineering
- Extract, restore, and rebuild client source code
- Bypass, crack, and tamper with client protection mechanisms

3. **Code Tampering**:
- Modify and tamper with client binaries
- Remove, obscure, or tamper with the original author's signature and copyright mark
- Disguise and impersonate the official version

4. **Secondary distribution**:
- Distribute the client (or modified versions thereof) to third parties
- Integrate clients into other products for distribution
- Provide client download mirrors, network disk sharing, etc.

### 2.3 Obligation to retain signature

Any use, demonstration, or reference to this client must:
- Retain original author signature (Polar Blue Panther)
- Keep the copyright mark and license statement
- Prominently indicate "From the Polar Blue Panther BKT Project" in derivative works or presentation materials

---

## 3. Architectural isolation and license independence

### 3.1 Isolation from the kernel

There is **strict architectural isolation** between the main client and the BKT inference kernel (PBP's own private license, closed source):

- **Process Isolation**: Client (port 5000) and kernel (port 5001) run in completely independent processes
- **Communication Isolation**: Network communication only through HTTP API, no code-level import, no shared memory
- **Code Isolation**: The client does not hold, copy, or import any kernel code

### 3.2 Legal characterization

> The main client and the kernel are independently licensed (both are privately licensed by the author PBP), and pure network API calls are not infective to each other.

Therefore, the main client and the kernel are each closed source and do not affect each other.

### 3.3 Isolation from modules

Plug-in modules (MIT license) communicate with clients through standardized plug-in protocols, and there is no code-level coupling. A module's MIT license does not affect the client's private license, and vice versa.

---

## 4. Third-party dependency statement

This main client relies on the following third-party open source libraries, and the copyright of each dependency belongs to its original author:

| Dependency library | Protocol | Purpose |
|---|---|---|
| Flask | BSD 3-Clause | Web Services Framework |
| Werkzeug | BSD 3-Clause | WSGI tool library |
| NumPy | BSD 3-Clause | Numerical calculations (client-side statistics) |
| D3.js | ISC | Front-end vector visualization |
| Markupsafe | BSD 3-Clause | String safe handling |

This project only calls third-party libraries through API, and does not embed or tamper with third-party source code. Users are responsible for complying with the original open source agreement of each dependency.

---

## 5. Disclaimer

This main client is an **education and scientific research prototype** and does not guarantee:
- Stability and reliability of production environment
- Functional integrity and freedom from defects
- Applicability to specific scenarios
- Continuous maintenance and updates

**User bears all risks of use. The author is not responsible for any direct or indirect losses. **

---

## 6. Termination of license

This license automatically terminates when:
1. The user violates any term of this License
2. Users reverse engineer or commercially use the client
3. Users remove or tamper with author signatures and copyright marks

Upon termination of the license, the user must immediately cease use and destroy all copies of the client.

---

## 7. Copyright Statement

Copyright © 2024-2026 Polar Blue Panther. All Rights Reserved.

The final interpretation right of this license agreement belongs to the original author. Without written authorization, no organization or individual may use this software in violation of the terms of this license.

**Commercial licensing and cooperation consultation**: Contact the original author Polar Blue Panther via GitHub (https://github.com/ALEKCE233) or Bilibili (https://space.bilibili.com/393433555)

---

<!-- ===== 中文原文 / Original Chinese Text ===== -->

# LICENSE-CLIENT — PBP 主客户端私有许可（Polar Blue Panther Proprietary Client License）

**适用范围**：本文件适用于 Polar Blue Panther BKT（PBP-BKT）项目中的主客户端模块，包括但不限于：

- `app.py` —— Flask 主调度服务（端口 5000）
- `static/` —— H5 前端页面骨架、交互逻辑、样式表
  - `index.html` —— 前端页面骨架
  - `app.js` —— 前端交互逻辑
  - `style.css` —— 界面样式
  - `i18n.js` —— 双语文案
  - `license.js` —— 许可协议弹窗逻辑
  - `d3charts.js` —— D3 矢量可视化引擎
  - `vexport.js` —— 矢量导出模块
  - `kt/` —— 前端算法引擎参考实现（仅作 fallback 与参考，实际计算走内核服务 API）
- `cache.py` —— 快照缓存与崩溃恢复
- `config_io.py` —— 配置 IO 校验
- `state.py` —— 状态管理
- `resmon.py` —— 系统资源监控
- `envprobe.py` —— 环境三级自检
- `plugin_scanner.py` —— PBP 开源插件标准沟通协议检测
- `pretest.py` —— 启动预检服务
- `selftest.py` —— 代码自检模块
- `launcher.pyw` —— 无界面启动器
- `start_all.py` —— 双进程启动脚本
- 打包构建脚本（`build.bat`、`run.bat` 等）
- 离线静态兜底页面（`pretest_nopython.html`）

主客户端运行在独立进程（端口 5000），仅通过 HTTP API 调用 BKT 推理内核服务（端口 5001），不持有、不 import、不拷贝任何内核代码。

---

## 一、许可性质

本主客户端采用 **Polar Blue Panther 自定义私有许可**（Proprietary License），**不属于开源软件**。

### 1.1 内测阶段

当前为**内测阶段**，主客户端以**完全闭源二进制分发**形式提供：
- 不公开任何客户端源代码
- 仅提供编译后的可执行文件（EXE）
- 内测参与者需签署保密协议（详见《PBP-BKT 最终用户使用协议》）

### 1.2 公测阶段

进入公测阶段后，作者**保留是否公开客户端源码的最终决定权**：
- 作者可选择继续闭源分发
- 作者可选择部分开源（如工具类代码）
- 作者可选择完全开源（需另行声明许可协议）

未经作者书面授权，任何人不得主张客户端源码的开源权利。

---

## 二、使用条款

### 2.1 许可范围

本许可授予使用者**非排他性、不可转让、有限的使用权**，仅限以下场景：

- **非商业学术研究**：个人或学术机构的知识追踪研究
- **非商业教育教学**：教师课堂演示、学生学习使用
- **课题演示与论文展示**：学术会议、论文答辩中的演示使用

### 2.2 严格禁止的行为

未经作者书面授权，**严格禁止**以下行为：

1. **商业使用**：
   - 任何形式的商业部署（企业内部商用、面向客户的商业服务）
   - SaaS（软件即服务）商业模式
   - 打包售卖、预装分发、OEM 集成
   - 商业课程售卖、付费培训
   - 盈利性二次分发

2. **逆向工程**：
   - 反编译、反汇编、逆向工程
   - 提取、还原、重建客户端源代码
   - 绕过、破解、篡改客户端的保护机制

3. **代码篡改**：
   - 修改、篡改客户端二进制文件
   - 移除、遮挡、篡改原作者署名与版权标识
   - 伪装、冒充官方版本

4. **二次分发**：
   - 将客户端（或其修改版本）分发给第三方
   - 将客户端集成到其他产品中分发
   - 提供客户端的下载镜像、网盘分享等

### 2.3 署名保留义务

任何使用、演示、引用本客户端的场景，必须：
- 保留原作者署名（Polar Blue Panther）
- 保留版权标识与许可声明
- 在衍生作品或演示材料中显著标注"源自 Polar Blue Panther BKT 项目"

---

## 三、架构隔离与许可独立性

### 3.1 与内核的隔离

主客户端与 BKT 推理内核（PBP 自有私有许可，闭源）之间存在**严格的架构隔离**：

- **进程隔离**：客户端（端口 5000）与内核（端口 5001）运行在完全独立的进程中
- **通信隔离**：仅通过 HTTP API 进行网络通信，无代码级 import、无共享内存
- **代码隔离**：客户端不持有、不拷贝、不 import 任何内核代码

### 3.2 法律定性

> 主客户端与内核为各自独立授权（均为作者 PBP 私有许可），纯网络 API 调用互不传染。

因此，主客户端与内核各自闭源，互不影响。

### 3.3 与模组的隔离

外挂模组（MIT 许可）通过标准化插件协议与客户端通信，不存在代码级耦合。模组的 MIT 许可不影响客户端的私有许可，反之亦然。

---

## 四、第三方依赖声明

本主客户端依赖以下第三方开源库，各依赖版权归其原作者所有：

| 依赖库 | 协议 | 用途 |
|---|---|---|
| Flask | BSD 3-Clause | Web 服务框架 |
| Werkzeug | BSD 3-Clause | WSGI 工具库 |
| NumPy | BSD 3-Clause | 数值计算（客户端侧统计） |
| D3.js | ISC | 前端矢量可视化 |
| Markupsafe | BSD 3-Clause | 字符串安全处理 |

本项目仅通过 API 调用第三方库，未嵌入、篡改第三方源码。使用者需自行遵守各依赖的原始开源协议。

---

## 五、免责声明

本主客户端属于**教育科研原型**，不保证：
- 稳定性与生产环境可靠性
- 功能完整性与无缺陷性
- 特定场景的适用性
- 持续维护与更新

**使用者自行承担全部使用风险。作者不对任何直接或间接损失承担责任。**

---

## 六、许可终止

发生以下情况时，本许可自动终止：
1. 使用者违反本许可的任何条款
2. 使用者对客户端进行逆向工程或商业使用
3. 使用者移除或篡改作者署名与版权标识

许可终止后，使用者必须立即停止使用并销毁所有客户端副本。

---

## 七、版权声明

Copyright © 2024-2026 Polar Blue Panther. All Rights Reserved.

本许可协议的最终解释权归原作者所有。未经书面授权，任何单位和个人不得违反本许可条款使用本软件。

**商业授权与合作咨询**：通过 GitHub（https://github.com/ALEKCE233）或哔哩哔哩（https://space.bilibili.com/393433555）联系原作者 Polar Blue Panther
