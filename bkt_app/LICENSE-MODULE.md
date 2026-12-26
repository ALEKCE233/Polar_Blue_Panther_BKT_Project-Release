# LICENSE-MODULE — Plug-in module MIT License (MIT License)

> **Bilingual edition / 双语版本**：本文件英文译文在前、中文原文在后；译文为机器辅助参考译文，若与中文原文有歧义，以中文原文为准。
> The English translation appears first, followed by the original Chinese text. The translation is machine-assisted for reference; the Chinese original prevails.


> **Applicable version**: v2.3.0
> **v2.3.0 dual-layer plug-in system description**: Since v2.3.0, this license covers both **module-addon (plug-in module, including 🟩basic base and 🟢optional extension)** and **plug-in (small component library/plug-in library)** two types of components, both of which are applicable to the **MIT License**.

**Scope of application**: This document applies to all official and third-party plug-in modules (module-addon, including 🟩base / 🟢extension) in the Polar Blue Panther BKT (PBP-BKT) project and the plug-in plug-in libraries they depend on, including but not limited to:

### Official Mod List

1. **Portable compatible Python runtime environment module** (`PBP_Python_module_addon`)
- Blank machine runs without deployment
- Safe mode automatically enables compatible environments
- Built-in fixed baseline portable Python + pre-compiled full set of Wheel dependencies

2. **LLM data analysis and interpretation module** (under planning)
- Academic data analysis driven by big language model
- Automatically generate research reports and interpretation texts

3. **Three-dimensional vector drawing and data export module** (under planning)
- 3D visualization drawing engine
- Advanced data export format support

4. **Iflytek Cloud Device Adaptation API Module** (under planning)
- iFlytek teaching equipment cloud adaptation interface
- Device data synchronization and interaction

5. **Seewo Teaching Equipment Cloud Adaptation API Module** (under planning)
- Seewo teaching equipment cloud adaptation interface
- Device data synchronization and interaction

### Third-party compliance access module

All third-party modules (module-addon, including 🟩base / 🟢extension) and plug-in plug-in libraries that comply with the PBP open source plug-in standard communication protocol are uniformly applicable to the MIT license, and the ecosystem is open and relaxed.

---

## plug-in (plug-in library) license (new in v2.3.0)

### Both types of components are suitable for MIT

Since v2.3.0 dual-layer plug-in system:

- **module-addon (plug-in module)**: including 🟩basic base module and 🟢optional expansion module, **both applicable to MIT License**.
- **plug-in (small component library/plug-in library)**: The underlying tool library (such as data cleaning library, parameter tool library, color matching library) that module-addon relies on, **also applies to the MIT License**.

### License inheritance when plug-in is distributed with module-addon

1. **Distributed with**: The plug-in is usually packaged and distributed with the module-addon that depends on it (located at `plugin-libraries/`, and is modulated at runtime `import`). At this time, the plug-in **inherits the MIT license** of the distribution package in which it is located, and maintains the same MIT license as the module-addon it belongs to, without any stricter terms.
2. **Separate distribution**: The plug-in can also be distributed separately. When distributed separately, it is still authorized under the MIT License.
3. **License Consistency**: Whether accompanying or separately distributed, the plug-in's copyright notice and MIT License Notice must be retained with copies (MIT's sole obligation).
4. **Do not infect the kernel**: plug-in, like module-addon, **not** gain any rights to bypass the BKT kernel-private license through this license - the plug-in/module code itself is MIT, but the act of calling kernel services is still subject to the kernel-private license (see below).

---

## MIT License (full agreement text)

Copyright © 2024-2026 Polar Blue Panther

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

---

## MIT protocol Chinese description

The MIT license is one of the loosest open source licenses, allowing users to:

- ✅ **FREE TO USE**: Available for commercial and non-commercial use
- ✅ **Free modification**: can be modified, reconstructed, and re-developed
- ✅ **Free Distribution**: Can be copied, distributed and sold
- ✅ **Free to integrate**: can be integrated into closed source commercial products
- ✅ **Patent Authorization**: Contributors grant the right to use patents

**Only Obligation**:
- The original copyright statement and permission statement must be retained
- The software is provided "as is" and the author assumes no warranty

---

## Constraints on modules calling kernel services

### Important Statement

The module code itself is **fully open to MIT**, but the **module's behavior of calling BKT kernel services is still subject to the kernel's private license**.

Specifically:

1. **Non-commercial scenario**: The module calls the kernel service for non-commercial education and academic research, which is in line with the scope of use of the kernel private license.
2. **Business scenario**: When the module calls the kernel service for commercial purposes, it **must obtain the kernel commercial authorization** from the author.
3. **Not Bypassable**: It is prohibited to indirectly bypass the authorization constraints of the kernel through modules for unauthorized commercial use or reverse engineering of the kernel.

### Isolation of modules and kernel

The module communicates with the main client through a standardized plug-in protocol, and the main client calls the core service through HTTP API. The module does not directly hold, import, or copy any kernel code.

---

## Third-party dependency statement

The module may rely on the following third-party open source libraries, and the copyright of each dependency belongs to its original author:

| Dependency library | Protocol | Purpose |
|---|---|---|
| Python Runtime | PSF License | Python Interpreter |
| NumPy | BSD 3-Clause | Numerical Computation |
| Pandas | BSD 3-Clause | Data processing |
| Flask | BSD 3-Clause | Web Services Framework |
| pyBKT | MIT | BKT reference implementation |

The module only calls third-party libraries through API and does not embed or tamper with third-party source code.

---

## Official module signature and verification

The official module comes with **PBP-OFFICIAL** digital signature, which is verified through the PBP open source plug-in standard communication protocol when the main client is started:

- ✅ **Official signature verification passed**: marked as "⭐Official" and can be loaded normally
- ⚠️ **Signature mismatch/missing file**: An orange warning pops up, indicating that the module is incomplete or modified
- 🌐 **Unofficial Mods**: Marked as "🌐Unofficial" and used at the user's own risk

The module version is locked through the `module_version` field in `manifest.json`, and the main client strictly verifies the version contract to prevent the mixing of old and new modules.

---

## Copyright Statement

Copyright © 2024-2026 Polar Blue Panther. All Rights Reserved.

The final interpretation right of this module's MIT license belongs to the original author.

**Protocol link**:
- MIT License：https://opensource.org/licenses/MIT

---

<!-- ===== 中文原文 / Original Chinese Text ===== -->

# LICENSE-MODULE — 外挂模组 MIT 许可（MIT License）

> **适用版本**：v2.3.0
> **v2.3.0 双层插件体系说明**：自 v2.3.0 起，本许可同时覆盖 **module-addon（外挂模组，含 🟩基础底座 与 🟢可选扩展两种角色）** 与 **plug-in（小型组件库 / 插件库）** 两类组件，二者均适用 **MIT License**。

**适用范围**：本文件适用于 Polar Blue Panther BKT（PBP-BKT）项目中的全部官方与第三方外挂模组（module-addon，含 🟩底座 / 🟢扩展）以及被它们依赖的 plug-in 插件库，包括但不限于：

### 官方模组清单

1. **便携式兼容 Python 运行环境模组**（`PBP_Python_module_addon`）
   - 空白机器免部署运行
   - 安全模式自动启用兼容环境
   - 内置固定基线便携 Python + 预编译全套 Wheel 依赖

2. **LLM 数据分析解读模组**（规划中）
   - 大语言模型驱动的学情数据分析
   - 自动生成研究报告与解读文本

3. **三维矢量绘图与数据导出模组**（规划中）
   - 三维可视化绘图引擎
   - 高级数据导出格式支持

4. **科大讯飞云设备适配 API 模组**（规划中）
   - 科大讯飞教学设备云适配接口
   - 设备数据同步与交互

5. **希沃教学设备云适配 API 模组**（规划中）
   - 希沃教学设备云适配接口
   - 设备数据同步与交互

### 第三方合规接入模组

所有符合 PBP 开源插件标准沟通协议的第三方模组（module-addon，含 🟩底座 / 🟢扩展）与 plug-in 插件库，统一适用 MIT 许可，生态开放宽松。

---

## plug-in（插件库）的许可（v2.3.0 新增）

### 两类组件均适用 MIT

自 v2.3.0 双层插件体系起：

- **module-addon（外挂模组）**：含 🟩基础底座模组与 🟢可选扩展模组，**均适用 MIT License**。
- **plug-in（小型组件库 / 插件库）**：被 module-addon 依赖的底层工具库（如数据清洗库、参数工具库、配色库），**同样适用 MIT License**。

### plug-in 随 module-addon 分发时的许可继承关系

1. **随附分发**：plug-in 通常随依赖它的 module-addon 一起打包分发（位于 `plugin-libraries/`，被模组在运行时 `import`）。此时该 plug-in **继承其所在分发包的 MIT 许可**，与所属 module-addon 保持同一 MIT 协议，不另设更严格的条款。
2. **单独分发**：plug-in 也可单独分发，单独分发时仍以 MIT License 授权。
3. **许可一致性**：无论随附还是单独分发，plug-in 的版权声明与 MIT 许可声明都必须随副本保留（MIT 唯一义务）。
4. **不传染内核**：plug-in 与 module-addon 一样，**不得**通过本许可获得任何绕过 BKT 内核私有许可的权利——plug-in / 模组代码本身是 MIT，但调用内核服务的行为仍受内核私有许可约束（见下文）。

---

## MIT License（完整协议文本）

Copyright © 2024-2026 Polar Blue Panther

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

---

## MIT 协议中文说明

MIT 协议是最宽松的开源协议之一，允许使用者：

- ✅ **自由使用**：可用于商业和非商业用途
- ✅ **自由修改**：可修改、重构、二次开发
- ✅ **自由分发**：可复制、分发、售卖
- ✅ **自由集成**：可集成到闭源商业产品中
- ✅ **专利授权**：贡献者授予专利使用权

**唯一义务**：
- 必须保留原版权声明与许可声明
- 软件按"原样"提供，作者不承担任何担保责任

---

## 模组调用内核服务的约束

### 重要声明

模组代码本身为 **MIT 完全开放**，但**模组调用 BKT 内核服务的行为，仍受内核私有许可约束**。

具体而言：

1. **非商业场景**：模组调用内核服务用于非商业教育、学术研究，符合内核私有许可的使用范围。
2. **商业场景**：模组调用内核服务用于商业用途时，**必须获得作者的内核商业授权**。
3. **不可绕过**：禁止通过模组间接绕过内核的授权约束，进行未授权的商业使用或逆向内核。

### 模组与内核的隔离

模组通过标准化插件协议与主客户端通信，再由主客户端通过 HTTP API 调用内核服务。模组不直接持有、不 import、不拷贝任何内核代码。

---

## 第三方依赖声明

模组可能依赖以下第三方开源库，各依赖版权归其原作者所有：

| 依赖库 | 协议 | 用途 |
|---|---|---|
| Python 运行时 | PSF License | Python 解释器 |
| NumPy | BSD 3-Clause | 数值计算 |
| Pandas | BSD 3-Clause | 数据处理 |
| Flask | BSD 3-Clause | Web 服务框架 |
| pyBKT | MIT | BKT 参考实现 |

模组仅通过 API 调用第三方库，未嵌入、篡改第三方源码。

---

## 官方模组签名与验证

官方模组附带 **PBP-OFFICIAL** 数字签名，主客户端启动时通过 PBP 开源插件标准沟通协议进行验证：

- ✅ **官方签名验证通过**：标记为"⭐官方"，可正常加载
- ⚠️ **签名不匹配 / 文件缺失**：弹出橙色警告，提示模组不完整或遭到修改
- 🌐 **非官方模组**：标记为"🌐非官方"，由使用者自行承担风险

模组版本通过 `manifest.json` 中的 `module_version` 字段锁定，主客户端严格校验版本契约，防止新旧模组混用。

---

## 版权声明

Copyright © 2024-2026 Polar Blue Panther. All Rights Reserved.

本模组 MIT 许可的最终解释权归原作者所有。

**协议链接**：
- MIT License：https://opensource.org/licenses/MIT
