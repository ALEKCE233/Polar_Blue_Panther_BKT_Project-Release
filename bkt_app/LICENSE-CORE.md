# LICENSE-CORE — PBP Inference Core Proprietary License (Polar Blue Panther Inference Core Proprietary License)

> **Bilingual edition / 双语版本**：本文件英文译文在前、中文原文在后；译文为机器辅助参考译文，若与中文原文有歧义，以中文原文为准。
> The English translation appears first, followed by the original Chinese text. The translation is machine-assisted for reference; the Chinese original prevails.


**Scope of application**: This document applies to the BKT inference kernel module in the Polar Blue Panther BKT (PBP-BKT) project, including but not limited to:

- `bkt_core.py` —— BKT core calculation logic (EM fitting, forward and backward recursion, mastery probability prediction, level conversion, early warning calculation)
- `bkt_core_server.py` —— BKT inference kernel independent Flask service (v2.2.0 architectural isolation)
- `registry.py` - Kernel service registry (only used within the kernel process)

The kernel module runs in an independent process (local isolation sandbox, port 5001) and only provides external computing capabilities through HTTP API.

> **Since v2.4.3, this kernel has been changed from the original "AGPLv3 + commercial authorization dual license" to the author's own PBP private license. **
> This kernel** is not open source software**, the source code is not disclosed, and is only distributed in compiled binary form.

---

## 1. Nature of license

This inference core uses **Polar Blue Panther's own private license** (Proprietary License).

- The kernel is provided as a fully closed-source binary distribution, with no kernel source code disclosed.
- No open source (AGPL/GPL/MIT) license of any kind is provided.
- The author retains all rights to the kernel. Without written authorization from the author, no one may claim the open source rights of the kernel or the right to obtain source code.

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
- Decompile, disassemble, and reverse engineer kernel binaries
- Extract, restore, and reconstruct kernel algorithms or source code
- Bypass, crack, and tamper with the kernel's protection mechanism
- Restore the BKT algorithm logic and parameter estimation process through packet capture, reverse inference, etc.

3. **Code Tampering**:
- Modify and tamper with kernel binaries
- Remove, obscure, or tamper with the original author's signature and copyright mark
- Disguise and impersonate the official kernel version

4. **Secondary distribution**:
- Distribute the kernel (or modified/decompiled versions thereof) to third parties
- Integrate the kernel into other products for distribution
- Provide kernel download images, network disk sharing, etc.

### 2.3 Obligation to retain signature

Any scenario where this kernel is used, demonstrated, or quoted must:
- Retain original author signature (Polar Blue Panther)
- Keep the copyright mark and license statement
- Prominently indicate "From the Polar Blue Panther BKT Project" in derivative works or presentation materials

---

## 3. Architectural isolation and license independence

### 3.1 Process-level isolation

Starting from v2.2.0, the BKT inference kernel runs in an independent process (`bkt_core_server.py`, local isolation sandbox, port 5001), completely separated from the main client (`app.py`, port 5000).

Network communication between the main client and the kernel is only via the HTTP API and does not exist:
- Code level import / link
- shared memory
- Run in the same process
- Copy the kernel code to the client

### 3.2 Legal characterization

> The main client, plug-in modules, and static materials call the kernel services of independent processes through pure network APIs. They are authorized independently from the kernel and do not infect each other.

- **Master Client** applies its own PBP client private license.
- **Plug-in modules (MIT)** are subject to their own MIT license; however, **the module's behavior of calling kernel services is still subject to the kernel's private license** - it is prohibited to indirectly bypass the kernel authorization through modules for unauthorized commercial use or reverse engineering.
- **Static assets and branding assets (CC-BY-NC-SA 4.0)** are subject to their own license.

### 3.3 Kernel pluggable design

The core service adopts a standardized HTTP API contract, which can be seamlessly replaced by:
- DKT (Deep Knowledge Tracing) kernel
- Other private commercial kernels
- Self-developed algorithm core

After replacing the kernel, the upper client, modules, and interfaces all do not need to be changed**. The replaced kernel is subject to its own license agreement and does not affect the license of other modules of this project.

---

## 4. Third-party dependency statement

This kernel module relies on the following third-party open source libraries, and the copyright of each dependency belongs to its original author:

| Dependency library | Protocol | Purpose |
|---|---|---|
| NumPy | BSD 3-Clause | Numerical Computation |
| Flask | BSD 3-Clause | Web Services Framework |
| Werkzeug | BSD 3-Clause | WSGI tool library |

This project only calls third-party libraries through API, and does not embed or tamper with third-party source code. Users are responsible for complying with the original open source agreement of each dependency. The Permissive License (BSD) of third-party libraries does not affect the private closed-source nature of the kernel itself.

---

## 5. Disclaimer

This kernel module is an **education and scientific research prototype** and does not guarantee:
- Stability and reliability of production environment
- Absolute accuracy of calculation results (for research reference only)
- Universality and applicability to specific scenarios
- Continuous maintenance and updates

**User bears all risks of use. The author is not responsible for any direct or indirect losses. **

---

## 6. Termination of license

This license automatically terminates when:
1. The user violates any term of this License
2. Users reverse engineer, decompile or commercially use the kernel
3. Users remove or tamper with author signatures and copyright marks

Upon termination of the license, the user must immediately cease use and destroy all copies of the kernel.

---

## 7. Copyright Statement

Copyright © 2024-2026 Polar Blue Panther. All Rights Reserved.

The final interpretation right of this private license agreement belongs to the original author. Without written authorization, no organization or individual may use this kernel in violation of the terms of this license.

**Commercial licensing and cooperation consultation**: Contact the original author Polar Blue Panther via GitHub (https://github.com/ALEKCE233) or Bilibili (https://space.bilibili.com/393433555)

---

<!-- ===== 中文原文 / Original Chinese Text ===== -->

# LICENSE-CORE — PBP 推理内核私有许可（Polar Blue Panther Inference Core Proprietary License）

**适用范围**：本文件适用于 Polar Blue Panther BKT（PBP-BKT）项目中的 BKT 推理内核模块，包括但不限于：

- `bkt_core.py` —— BKT 核心计算逻辑（EM 拟合、前向后向递推、掌握概率预测、等级转换、预警计算）
- `bkt_core_server.py` —— BKT 推理内核独立 Flask 服务（v2.2.0 架构隔离）
- `registry.py` —— 内核服务注册表（仅内核进程内使用）

内核模块运行在独立进程（本地隔离沙箱，端口 5001），仅通过 HTTP API 对外提供计算能力。

> **自 v2.4.3 起，本内核由原「AGPLv3 + 商业授权双许可」改为作者自有 PBP 私有许可。**
> 本内核**不属于开源软件**，不公开源代码，仅以编译后的二进制形式分发。

---

## 一、许可性质

本推理内核采用 **Polar Blue Panther 自有私有许可**（Proprietary License）。

- 内核以**完全闭源二进制分发**形式提供，**不公开任何内核源代码**。
- 不提供任何形式的开源（AGPL/GPL/MIT）授权。
- 作者保留内核全部权利。未经作者书面授权，任何人不得主张内核的开源权利或源码获取权利。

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
   - 反编译、反汇编、逆向工程内核二进制
   - 提取、还原、重建内核算法或源代码
   - 绕过、破解、篡改内核的保护机制
   - 通过抓包、反推等方式还原 BKT 算法逻辑与参数估计过程

3. **代码篡改**：
   - 修改、篡改内核二进制文件
   - 移除、遮挡、篡改原作者署名与版权标识
   - 伪装、冒充官方内核版本

4. **二次分发**：
   - 将内核（或其修改/反编译版本）分发给第三方
   - 将内核集成到其他产品中分发
   - 提供内核的下载镜像、网盘分享等

### 2.3 署名保留义务

任何使用、演示、引用本内核的场景，必须：
- 保留原作者署名（Polar Blue Panther）
- 保留版权标识与许可声明
- 在衍生作品或演示材料中显著标注"源自 Polar Blue Panther BKT 项目"

---

## 三、架构隔离与许可独立性

### 3.1 进程级隔离

v2.2.0 起，BKT 推理内核运行在**独立进程**（`bkt_core_server.py`，本地隔离沙箱，端口 5001），与主客户端（`app.py`，端口 5000）完全分离。

主客户端与内核之间**仅通过 HTTP API 进行网络通信**，不存在：
- 代码级 import / 链接
- 共享内存
- 同进程运行
- 内核代码拷贝到客户端

### 3.2 法律定性

> 主客户端、外挂模组、静态素材通过纯网络 API 调用独立进程的内核服务，与内核各自独立授权，互不传染。

- **主客户端**适用其自身的 PBP 客户端私有许可。
- **外挂模组（MIT）**适用其自身的 MIT 许可；但**模组调用内核服务的行为，仍受本内核私有许可约束**——禁止通过模组间接绕过内核授权进行未授权商业使用或逆向。
- **静态资源与品牌素材（CC-BY-NC-SA 4.0）**适用其自身许可。

### 3.3 内核可插拔设计

内核服务采用标准化 HTTP API 契约，未来可无缝替换为：
- DKT（深度知识追踪）内核
- 其他私有商用内核
- 自研算法内核

替换内核后，上层客户端、模组、界面**全部无需改动**。替换后的内核适用其自身的许可协议，不影响本项目其他模块的许可。

---

## 四、第三方依赖声明

本内核模块依赖以下第三方开源库，各依赖版权归其原作者所有：

| 依赖库 | 协议 | 用途 |
|---|---|---|
| NumPy | BSD 3-Clause | 数值计算 |
| Flask | BSD 3-Clause | Web 服务框架 |
| Werkzeug | BSD 3-Clause | WSGI 工具库 |

本项目仅通过 API 调用第三方库，未嵌入、篡改第三方源码。使用者需自行遵守各依赖的原始开源协议。第三方库的宽松许可（BSD）不影响本内核本身的私有闭源属性。

---

## 五、免责声明

本内核模块属于**教育科研原型**，不保证：
- 稳定性与生产环境可靠性
- 计算结果的绝对准确性（仅供研究参考）
- 通用性与特定场景适用性
- 持续维护与更新

**使用者自行承担全部使用风险。作者不对任何直接或间接损失承担责任。**

---

## 六、许可终止

发生以下情况时，本许可自动终止：
1. 使用者违反本许可的任何条款
2. 使用者对内核进行逆向工程、反编译或商业使用
3. 使用者移除或篡改作者署名与版权标识

许可终止后，使用者必须立即停止使用并销毁所有内核副本。

---

## 七、版权声明

Copyright © 2024-2026 Polar Blue Panther. All Rights Reserved.

本私有许可协议的最终解释权归原作者所有。未经书面授权，任何单位和个人不得违反本许可条款使用本内核。

**商业授权与合作咨询**：通过 GitHub（https://github.com/ALEKCE233）或哔哩哔哩（https://space.bilibili.com/393433555）联系原作者 Polar Blue Panther
