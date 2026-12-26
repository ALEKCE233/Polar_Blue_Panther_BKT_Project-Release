# Schema Isolation Compliance Confirmation Report

> **Bilingual edition / 双语版本**：本文件英文译文在前、中文原文在后；译文为机器辅助参考译文，若与中文原文有歧义，以中文原文为准。
> The English translation appears first, followed by the original Chinese text. The translation is machine-assisted for reference; the Chinese original prevails.


**Polar Blue Panther BKT（PBP-BKT）v2.4.3**
**Report Type: Architectural Isolation and Open Source Protocol Compliance Confirmation**
**Report date: September 18, 2026** (v2.4.3 protocol changes and additions: September 28, 2026)
**Applicable versions: v2.2.0 and subsequent versions**

---

> ## ⚠️ v2.4.3 protocol change instructions (read this section first)
>
> Since **v2.4.3**, the BKT inference core has been changed from the original "AGPLv3 + commercial authorization dual license"** to the author's own PBP private closed source license** (see `LICENSE-CORE.md`).
> - Both the kernel and the client are private and closed source by the author. They are only distributed as compiled binaries and the kernel source code is not disclosed.
> - The legal arguments regarding "AGPLv3 does not infect clients" in the following chapters of this article are compliance records during the dual-license architecture period (v2.2.0–v2.4.2) and are retained for historical archiving.
> - The underlying technical facts still hold true and are more important: the kernel and the client are independent processes, only HTTP API communication, no code-level coupling, and pluggable replacement. This technical isolation continues to be established in v2.4.3, and is the architectural basis for protecting the core algorithm and preventing reverse engineering after the kernel is closed.
> - The module (MIT) and material (CC-BY-NC-SA 4.0) licenses remain unchanged and are still independent from the kernel.

---

## 1. Purpose and scope of the report

### 1.1 Reporting purpose

This report aims to confirm that the process-level isolation architecture of PBP-BKT v2.2.0 meets the following goals from the dual dimensions of technical architecture and legal compliance:

1. **Technical Isolation**: BKT inference kernel and main client achieve complete process-level isolation, no code coupling
2. **Protocol Compliance**: The client’s closed source private license is not infected by the kernel AGPLv3 protocol
3. **Scalability**: The kernel can be seamlessly replaced with DKT or other private commercial kernels without any changes to the upper layer
4. **Academic Compliance**: Meet open source citation and attribution requirements in academic research
5. **Commercial Compliance**: Provide clear legal boundaries for future commercial authorization and kernel replacement

### 1.2 Report Scope

This report covers all architectural components of PBP-BKT v2.2.0:
- BKT inference kernel service (`bkt_core_server.py`, port 5001)
- PBP master client (`app.py`, port 5000)
- Front-end H5 interface (`static/`)
- Plug-in module ecology (`module-addons`)
- Static resources and brand materials

---

## 2. Confirmation of architecture isolation technology

### 2.1 Process-level isolation

#### 2.1.1 Independent process confirmation

| Component | Process | Startup Mode | Listening Address | Port |
|---|---|---|---|---|
| BKT inference kernel | Standalone Python process | `py -3.12 bkt_core_server.py` | 127.0.0.1 (local only) | 5001 |
| PBP master client | Standalone Python process | `py -3.12 app.py` | 127.0.0.1 (local only) | 5000 |

**Confirmed conclusion**: The kernel and client run in **completely independent operating system processes**, with independent memory space, independent Python interpreter instance, and independent global variable environment.

#### 2.1.2 Startup script confirmation

`start_all.py` The dual-process startup script starts two independent processes through `subprocess.Popen`:
- Kernel service process: `Popen([sys.executable, "bkt_core_server.py"])`
- Main client process: `Popen([sys.executable, "app.py"])`

The two processes wait for each other to be ready through port polling, and there is no inter-process memory sharing or code-level calls.

### 2.2 Communication method confirmation

#### 2.2.1 Pure HTTP API communication

Network communication between the client and the kernel is only through the HTTP API. The communication link is as follows:

```
用户操作 → 前端 H5（fetch）→ 主客户端 app.py（urllib）→ 内核服务 bkt_core_server.py（Flask）
                                                                              ↓
                                                                         BKT 核心计算
                                                                              ↓
用户界面 ← 前端 H5 ← JSON 响应 ← 主客户端 app.py ← JSON 响应 ← 内核服务
```

#### 2.2.2 Kernel API List

Kernel services expose the following standardized HTTP APIs (all listening on 127.0.0.1:5001):

| API Endpoints | Methods | Functions |
|---|---|---|
| `/api/health` | GET | Health Check |
| `/api/version` | GET | Kernel version information |
| `/api/gen` | POST | Generate default student sequence |
| `/api/run` | POST | Perform BKT complete calculation (fitting + prediction + level + warning) |
| `/api/stats` | POST | Calculate statistical indicators |
| `/api/warn` | POST | Calculate warning level |
| `/api/fit` | POST | EM fitting parameters |
| `/api/predict` | POST | Predict mastery probability |
| `/api/grade` | POST | Level conversion |
| `/api/engine_verify` | POST | Engine Verification |

#### 2.2.3 Data format confirmation

- Both requests and responses are in **JSON format**
- Only transfer structured data (student sequence, parameter configuration, calculation results)
- **Do not pass** functions, DOM objects, circular reference objects, Python object references
- There is no behavior for serializing/deserializing code objects

### 2.3 Codeless coupling confirmation

#### 2.3.1 Client code review

Code review of master client `app.py` confirms:

| Check items | Results | Evidence |
|---|---|---|
| `import bkt_core` | ❌ does not exist | v2.2.0 removed |
| `from bkt_core import` | ❌ does not exist | v2.2.0 removed |
| `import numpy` (for kernel calculations) | ❌ does not exist | v2.2.0 has been removed (only retained for client-side statistics) |
| `REG.autoload("bkt_core")` | ❌ does not exist | v2.2.0 has been removed from the autoload list |
| Call `bkt_core.*` function directly | ❌ does not exist | Change all to `core_call()` proxy |
| Copy the kernel code to the client directory | ❌ does not exist | The client directory has no kernel computing logic |

#### 2.3.2 Client proxy mechanism confirmation

The client proxies all kernel calls through the `core_call()` function:

```python
def core_call(endpoint, payload=None):
    """通过 HTTP API 调用内核服务，不 import 任何内核代码"""
    url = f"http://127.0.0.1:5001/api/{endpoint}"
    req = urllib.request.Request(url, data=json.dumps(payload).encode(),
                                   headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode())
```

**Confirmation conclusion**: The client does not hold, reference or copy any kernel code at all, and only communicates over the network through the HTTP API.

#### 2.3.3 Front-end code review

Code review of frontend `static/app.js` confirms:
- The front-end JS algorithm engine (`kt/`) is reserved as **reference and fallback**
- The actual calculation path takes the back-end API (`fetch("/api/run")`) and does not directly call the front-end JS engine.
- The front end does not hold Python kernel code, and there is no JS translation or copy of the kernel code.

---

## 3. Legal analysis of AGPLv3 not infecting clients

### 3.1 AGPLv3 Derivative Works Recognition Standard

According to the spirit of the GNU Affero General Public License v3.0 agreement and open source legal practice, the identification of "derivative work" must meet one of the following conditions:

1. **Code-level modification**: Modify, reconstruct, and expand the source code of the original work
2. **Code-level linking**: Form a single executable file with the original work through compilation linking, dynamic linking, static linking, etc.
3. **Code-level integration**: Copy and embed the code of the original work into other works
4. **Shared memory/same process**: Running in the same process space as the original work, there are direct function calls and memory sharing

### 3.2 Pure network API calls do not constitute derivative works

Between client and kernel of PBP-BKT v2.2.0:

| Conditions for identification of derivative works | Current status of PBP-BKT architecture | Whether it constitutes a derivative work |
|---|---|---|
| Code-level modification | The client does not modify the kernel code | ❌ Does not constitute |
| Code-level linking | The client does not link to the kernel code | ❌ Does not constitute |
| Code-level integration | The client does not copy or embed kernel code | ❌ Does not constitute |
| Shared memory/same process | Client and kernel run in independent processes | ❌ Not constituted |
| Pure network API call | Client calls the kernel through HTTP API | ✅ Does not constitute a derivative work |

**Legal Conclusion**:

> **Calling the services of an independent process through a pure network API does not constitute a "derivative work" within the meaning of AGPLv3. The client's closed source private license is not infected by the kernel AGPLv3 protocol, and the client can maintain closed source status permanently. **

This conclusion is consistent with the following open source legal practice:
- GNU official explanation of "Online services do not constitute derivative works"
- Boundary identification of network API calls in MySQL dual license (GPL + commercial)
- Special provisions for "network services" in the MongoDB SSPL protocol (reverse verification that ordinary AGPLv3 does not infect network callers)

### 3.3 Client closed source qualification confirmation

Based on the above analysis, the PBP-BKT main client has the following closed source qualifications:

1. **Internal testing phase**: Completely closed source binary distribution, no client source code will be disclosed ✅
2. **Public beta stage**: The author reserves the final decision on whether to disclose the client source code ✅
3. **Commercial Authorization**: The client can independently perform commercial authorization and is not subject to the kernel AGPLv3 ✅
4. **OEM integration**: The client can be integrated into closed source commercial products (client commercial authorization is required)✅

---

## 4. Kernel pluggability and commercial replacement confirmation

### 4.1 Standardized API Contract

The core service adopts the **standardized HTTP API contract**, and all computing interfaces follow a unified request/response format:

**Request Format**:
```json
{
  "seqs": [[0,1,1,1,0,1,1,1], [1,1,1,1,1,1,1,1]],
  "params": {"PL0": 0.3, "Pt": 0.15, "Pg": 0.2, "Ps": 0.1},
  "lang": "zh"
}
```

**Response Format**:
```json
{
  "ok": true,
  "result": {
    "params": {...},
    "scores": [...],
    "traces": [...],
    "warnings": [...]
  },
  "log": [...]
}
```

### 4.2 Kernel replacement scenario

Based on the standardized API contract, the following kernel replacement scenarios do not require changes to the upper client, module, or interface:

| Replacement scenario | Replacement method | Upper layer changes | Licensing impact |
|---|---|---|---|
| BKT → DKT | Replace kernel service implementation, keep API contract | Zero changes | DKT kernel applies its own license |
| BKT → Private commercial kernel | Replace kernel service implementation, keep API contract | Zero changes | Commercial kernel applies commercial license |
| BKT → Self-developed algorithm kernel | Replace the kernel service implementation and maintain the API contract | Zero changes | Self-developed kernel is suitable for custom licenses |
| BKT parameter optimization | Only modify the internal parameters of the kernel and maintain the API contract | Zero changes | Still applicable to AGPLv3 (modifications need to be open source) |

### 4.3 Legal boundaries of commercial replacement

When the kernel is replaced with a private commercial kernel:

1. **The client is not affected**: The client is still PBP customized private license, closed source distribution ✅
2. **Mods are not affected**: Mods are still MIT licensed and open source distributed ✅
3. **Materials are not affected**: The materials are still CC-BY-NC-SA 4.0 ✅
4. **Independent licensing of commercial kernel**: The license of the commercial kernel is independently determined by its author and has nothing to do with other modules of this project ✅
5. **API contract maintenance**: Commercial kernels must implement standardized API contracts to ensure upper-layer compatibility ✅

---

## 5. Academic Compliance Confirmation

### 5.1 Academic citation standards

PBP-BKT v2.2.0 meets the following citation specifications in academic research:

1. **Open source kernel is reproducible**: The BKT kernel is open source with AGPLv3, and researchers can review, verify, and reproduce the calculation logic ✅
2. **Client can be demonstrated**: The client is provided in binary form and can be used for thesis defense and academic conference presentations ✅
3. **Clear signature requirements**: All modules are required to retain the signature of the original author and meet academic citation standards ✅
4. **Data can be exported**: Support JSON/CSV export, research data can be independently verified ✅

### 5.2 Paper citation format

The following format is recommended when citing this project in academic papers:

> Polar Blue Panther BKT (v2.2.0), the BKT inference kernel is open source under AGPLv3, and the main client is distributed closed source under the PBP private license. Project address: https://github.com/ALEKCE233/Polar_Blue_Panther_BKT_Project-Release

---

## 6. Business Compliance Confirmation

### 6.1 Commercial authorization path

PBP-BKT v2.2.0 provides a clear commercial authorization path:

| Business Scenario | Authorization Method | Authorization Object |
|---|---|---|
| Commercial Deployment BKT Kernel | Kernel Independent Commercial License | Author Polar Blue Panther |
| Commercial use client | Client independent commercial license | Author Polar Blue Panther |
| Replaced by DKT commercial kernel | DKT kernel commercial license | DKT kernel author |
| Replaced with self-developed commercial kernel | No authorization required for this project | Author of self-developed kernel |
| Use the module (MIT) | No license required (MIT allows commercial use) | — |
| Use branded materials | Material commercial license (CC-BY-NC-SA prohibits commercial use) | Author Polar Blue Panther |

### 6.2 Business Compliance Boundaries

1. **Cannot bypass kernel authorization**: It is prohibited to indirectly bypass the commercial authorization constraints of the kernel through clients or modules ❌
2. **Non-removable attribution**: Commercial use must retain the original author’s attribution (unless exempted in writing) ❌
3. **Do not confuse sources**: Commercial products must clearly distinguish between this project module and self-developed module ❌
4. **Module calls to the kernel are subject to restrictions**: The module code is MIT, but the module’s behavior of calling kernel services is still subject to the dual license restrictions of the kernel ❌

---

## 7. Compliance Checklist

### 7.1 Technical isolation inspection

| Check items | Status | Verification method |
|---|---|---|
| The kernel and the client run in separate processes | ✅ View two independent python.exe processes through | `tasklist` |
| Client does not import kernel code | ✅ Pass | `grep "import bkt_core" app.py` No result |
| The client does not copy the kernel code | ✅ Passed | The client directory does not have bkt_core calculation logic |
| Communication only via HTTP API | ✅ Pass | Capture confirmation only 5000→5001 HTTP traffic |
| The kernel only listens on the local loopback address | ✅ Confirmed by | `netstat -an` 127.0.0.1:5001 |

### 7.2 Protocol Compliance Check

| Check items | Status | Verification method |
|---|---|---|
| Kernel private closed source (v2.4.3 onwards) | ✅ Passed | LICENSE-CORE.md Clear statement |
| Client closed source with private license | ✅ Passed | LICENSE-CLIENT.md Explicit statement |
| The module is open sourced from MIT | ✅ Passed | LICENSE-MODULE.md Clear statement |
| Material licensed under CC-BY-NC-SA 4.0 | ✅ Passed | LICENSE-ASSET.md Clear statement |
| Four-tier license conflict-free | ✅ Ensure license independence through | architectural isolation |
| Complete third-party dependency statement | ✅ Passed | Both README and EULA are stated |

### 7.3 Scalability check

| Check items | Status | Verification method |
|---|---|---|
| Kernel API contract standardization | ✅ Passed | All interfaces adopt unified JSON format |
| The kernel can be replaced with DKT | ✅ Decoupling from | API contracts and specific algorithms |
| Kernel can be replaced with commercial kernel | ✅ Through | API contract and license agreement decoupling |
| Zero changes to the upper client | ✅ Passed | The client only relies on the API contract and does not rely on the kernel implementation |

---

## 8. Conclusion

### 8.1 Overall conclusion

The process-level isolation architecture of PBP-BKT v2.2.0 meets compliance requirements in both technical and legal dimensions:

1. **Technical isolation is effective**: The kernel and the client achieve complete process-level isolation, no code coupling, and only communicate through HTTP API ✅
2. **Protocol Compliance and Valid**: The client’s closed source private license is not infected by the kernel AGPLv3, and the client can permanently maintain closed source qualifications ✅
3. **Effective scalability**: The kernel can be seamlessly replaced with DKT or other private commercial kernels, and no upper-layer clients, modules, and interfaces need to be changed ✅
4. **Academic Compliance Valid**: Meet the open source citation, signature, and reproducibility requirements in academic research ✅
5. **Effective business compliance**: Provide clear business authorization paths and legal boundaries ✅

### 8.2 Final confirmation

> **The architectural isolation solution of PBP-BKT v2.2.0 is effective in both academic compliance and commercial compliance dimensions. The client and the kernel are two completely independent programs. They only communicate over the network through ports and are not AGPLv3 derivative works. The client is permanently qualified as closed source. The kernel is completely pluggable and can be seamlessly replaced with other private commercial kernels in the future. The upper client, modules, and interfaces do not need to be modified. **

---

## Babu, v2.3.0 dual-layer plug-in system compliance confirmation

v2.3.0 introduces **dual-layer plug-in system (module-addon vs plug-in) + module dual-role classification (🟩base / 🟢extension)** on top of the v2.2.0 dual-process architecture. This section confirms that the system **does not break** the architectural isolation and closed source qualifications established in v2.2.0.

### 8b.1 The two-tier plug-in system does not affect the isolation of the dual-process architecture

| Confirmation items | Conclusion |
|---|---|
| On which side the plugin loading occurs | **On the main client side only**: `plugin_loader.py`, `module-addons/`, `plugin-libraries/`, `module_states.json` all on the client side (port 5000 side) |
| Whether the kernel side (port 5001) has changed | **No change**: `bkt_core_server.py` is still an independent process, only listening to 127.0.0.1:5001, and no plug-in loading logic has been introduced |
| How modules/plug-ins use computing power | The kernel can still only be called indirectly through the **main client HTTP API**; modules/plug-in **import and copying of kernel code are prohibited** (write project_arch.md 8.6c red line No. 6) |
| Has the communication method changed | **unchanged**: client↔kernel is still just a pure JSON HTTP API of 5000→5001, no new code-level coupling |

**Conclusion**: The two-layer plug-in system is a component management mechanism inside the client**, which does not enter the kernel process and does not introduce new inter-process code coupling; the **dual-process architecture isolation conclusion of v2.2.0 is fully continued and unaffected**.

### 8b.2 One-way dependency on plug-in does not constitute AGPL infection risk

- The dependency direction is strictly limited to **module-addon → plug-in**, plug-in is **absolutely prohibited** from importing/referencing/calling any module-addon, nor nesting dependencies (dependency graph leaf nodes).
- Both module-addon and plug-in are licensed under the MIT License (see LICENSE-MODULE.md v2.3.0), and there is no code-level link/embedding/same-process relationship with the AGPLv3 kernel - they use the kernel indirectly through the client HTTP API.
- Therefore, the plug-in's one-way dependency is **"local tool library called by the upper module"**, which neither modifies the kernel, does not link to the kernel, nor is in the same process as the kernel, **does not constitute a derivative work in the AGPLv3 sense, and does not cause AGPL infection**.

**Conclusion**: The one-way dependency of plug-in/module-addon does not pose a risk of AGPL contagion; the third-layer MIT module license is independent of the kernel AGPLv3.

### 8b.3 Binding when the base module is started does not affect the client’s closed source qualifications

- 🟩Basic base module (such as portable Python runtime environment) **one-time binding at startup, always forced to enable, non-disableable/non-hot-swappable** - This is the **internal client** dependence on the basic runtime environment, which occurs within the boundaries of the client process.
- Base module (portable Python) **does not import, embed, or replace** BKT kernel code; it provides a local running environment for the client, and calculations still use the 5001 kernel HTTP API.
- There is **no code-level coupling** between the base and the kernel, which is qualitatively consistent with v2.2.0's established "pure network API calling independent process".

**Conclusion**: The startup binding of the base module belongs to the internal arrangement of the client's running environment, **does not change the fact that the client and the kernel "only communicate with HTTP API, no code coupling", and does not affect the client's permanent closed source qualification**.

### 8b.4 v2.3.0 General Confirmation

> **Dual-layer plug-in system (module-addon / plug-in) and module dual-role classification (🟩base / 🟢Extension). All loading and management logic are located on the main client side; there are zero changes on the kernel side. The one-way dependency of the plug-in does not constitute AGPL infection, and the binding when the base module is started does not constitute code-level coupling. The dual-process isolation conclusion of v2.2.0 and the permanent closed-source qualification of the client are fully continued in v2.3.0. **

---

## 9. Appendix

### 9.1 Related document index

| Documentation | Path | Description |
|---|---|---|
| Kernel License | `LICENSE-CORE.md` | PBP Private Closed Source License (since v2.4.3; previously AGPLv3 + commercial license dual license) |
| Client License | `LICENSE-CLIENT.md` | PBP Custom Private License |
| Module License | `LICENSE-MODULE.md` | MIT License |
| Material License | `LICENSE-ASSET.md` | CC-BY-NC-SA 4.0 |
| User Agreement | `EULA.md` | End User Agreement |
| Project description | `README.md` | Project overview and authorization instructions |

### 9.2 Version History

| Version | Schema | Isolation Level | Description |
|---|---|---|---|
| v1.x - v2.1.x | Same process | No isolation | Kernel and client run in the same Flask process |
| v2.2.0 | Dual process | Process-level isolation | Kernel serves Flask independently (port 5001), client only HTTP API calls |

---

**Report Prepared**: Polar Blue Panther
**Report Date**: September 18, 2026
**Report version**: v1.0 (corresponding to PBP-BKT v2.2.0)

Copyright © 2024-2026 Polar Blue Panther. All Rights Reserved.

---

<!-- ===== 中文原文 / Original Chinese Text ===== -->

# 架构隔离合规性确认报告

**Polar Blue Panther BKT（PBP-BKT）v2.4.3**
**报告类型：架构隔离与开源协议合规性确认**
**报告日期：2026年9月18日**（v2.4.3 协议变更增补：2026年9月28日）
**适用版本：v2.2.0 及后续版本**

---

> ## ⚠️ v2.4.3 协议变更说明（先读本节）
>
> 自 **v2.4.3** 起，BKT 推理内核由原「AGPLv3 + 商业授权双许可」**改为作者自有 PBP 私有闭源许可**（见 `LICENSE-CORE.md`）。
> - 内核与客户端**均为作者私有闭源**，仅以编译后二进制分发，不公开内核源码。
> - 本文以下章节中关于"AGPLv3 不传染客户端"的法律论证，是**双许可架构时期（v2.2.0–v2.4.2）的合规记录**，予以保留以作历史存档。
> - 其底层**技术事实仍然成立且更为重要**：内核与客户端为独立进程、仅 HTTP API 通信、无代码级耦合、可插拔替换。这一技术隔离在 v2.4.3 继续成立，是内核闭源后保护核心算法、防止逆向的架构基础。
> - 模组（MIT）与素材（CC-BY-NC-SA 4.0）许可不变，仍与内核独立。

---

## 一、报告目的与范围

### 1.1 报告目的

本报告旨在从技术架构与法律合规双重维度，确认 PBP-BKT v2.2.0 的进程级隔离架构满足以下目标：

1. **技术隔离**：BKT 推理内核与主客户端实现完全的进程级隔离，无代码耦合
2. **协议合规**：客户端的闭源私有许可不受内核 AGPLv3 协议传染
3. **可扩展性**：内核可无缝替换为 DKT 或其他私有商用内核，上层无需改动
4. **学术合规**：满足学术研究中的开源引用与署名要求
5. **商业合规**：为未来商业授权与内核替换提供清晰的法律边界

### 1.2 报告范围

本报告覆盖 PBP-BKT v2.2.0 的全部架构组件：
- BKT 推理内核服务（`bkt_core_server.py`，端口 5001）
- PBP 主客户端（`app.py`，端口 5000）
- 前端 H5 界面（`static/`）
- 外挂模组生态（`module-addons`）
- 静态资源与品牌素材

---

## 二、架构隔离技术确认

### 2.1 进程级隔离

#### 2.1.1 独立进程确认

| 组件 | 进程 | 启动方式 | 监听地址 | 端口 |
|---|---|---|---|---|
| BKT 推理内核 | 独立 Python 进程 | `py -3.12 bkt_core_server.py` | 127.0.0.1（仅本地） | 5001 |
| PBP 主客户端 | 独立 Python 进程 | `py -3.12 app.py` | 127.0.0.1（仅本地） | 5000 |

**确认结论**：内核与客户端运行在**完全独立的操作系统进程**中，拥有独立的内存空间、独立的 Python 解释器实例、独立的全局变量环境。

#### 2.1.2 启动脚本确认

`start_all.py` 双进程启动脚本通过 `subprocess.Popen` 分别启动两个独立进程：
- 内核服务进程：`Popen([sys.executable, "bkt_core_server.py"])`
- 主客户端进程：`Popen([sys.executable, "app.py"])`

两个进程通过端口轮询等待对方就绪，不存在进程间内存共享或代码级调用。

### 2.2 通信方式确认

#### 2.2.1 纯 HTTP API 通信

客户端与内核之间**仅通过 HTTP API 进行网络通信**，通信链路如下：

```
用户操作 → 前端 H5（fetch）→ 主客户端 app.py（urllib）→ 内核服务 bkt_core_server.py（Flask）
                                                                              ↓
                                                                         BKT 核心计算
                                                                              ↓
用户界面 ← 前端 H5 ← JSON 响应 ← 主客户端 app.py ← JSON 响应 ← 内核服务
```

#### 2.2.2 内核 API 清单

内核服务开放以下标准化 HTTP API（全部监听 127.0.0.1:5001）：

| API 端点 | 方法 | 功能 |
|---|---|---|
| `/api/health` | GET | 健康检查 |
| `/api/version` | GET | 内核版本信息 |
| `/api/gen` | POST | 生成默认学生序列 |
| `/api/run` | POST | 执行 BKT 完整计算（拟合+预测+等级+预警） |
| `/api/stats` | POST | 计算统计指标 |
| `/api/warn` | POST | 计算预警等级 |
| `/api/fit` | POST | EM 拟合参数 |
| `/api/predict` | POST | 预测掌握概率 |
| `/api/grade` | POST | 等级转换 |
| `/api/engine_verify` | POST | 引擎验证 |

#### 2.2.3 数据格式确认

- 请求与响应均采用 **JSON 格式**
- 仅传递结构化数据（学生序列、参数配置、计算结果）
- **不传递**函数、DOM 对象、循环引用对象、Python 对象引用
- 不存在序列化/反序列化代码对象的行为

### 2.3 无代码耦合确认

#### 2.3.1 客户端代码审查

对主客户端 `app.py` 的代码审查确认：

| 检查项 | 结果 | 证据 |
|---|---|---|
| `import bkt_core` | ❌ 不存在 | v2.2.0 已移除 |
| `from bkt_core import` | ❌ 不存在 | v2.2.0 已移除 |
| `import numpy`（内核计算用） | ❌ 不存在 | v2.2.0 已移除（仅保留客户端侧统计用） |
| `REG.autoload("bkt_core")` | ❌ 不存在 | v2.2.0 已从 autoload 列表移除 |
| 直接调用 `bkt_core.*` 函数 | ❌ 不存在 | 全部改为 `core_call()` 代理 |
| 内核代码拷贝到客户端目录 | ❌ 不存在 | 客户端目录无内核计算逻辑 |

#### 2.3.2 客户端代理机制确认

客户端通过 `core_call()` 函数代理所有内核调用：

```python
def core_call(endpoint, payload=None):
    """通过 HTTP API 调用内核服务，不 import 任何内核代码"""
    url = f"http://127.0.0.1:5001/api/{endpoint}"
    req = urllib.request.Request(url, data=json.dumps(payload).encode(),
                                   headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode())
```

**确认结论**：客户端完全不持有、不引用、不拷贝任何内核代码，仅通过 HTTP API 进行网络通信。

#### 2.3.3 前端代码审查

对前端 `static/app.js` 的代码审查确认：
- 前端 JS 算法引擎（`kt/`）保留作为**参考与 fallback**
- 实际计算路径走后端 API（`fetch("/api/run")`），不直接调用前端 JS 引擎
- 前端不持有 Python 内核代码，不存在内核代码的 JS 翻译或拷贝

---

## 三、AGPLv3 不传染客户端的法律分析

### 3.1 AGPLv3 衍生作品认定标准

根据 GNU Affero General Public License v3.0 协议精神与开源法律实践，"衍生作品"（derivative work）的认定需满足以下条件之一：

1. **代码级修改**：对原作品的源代码进行修改、重构、扩展
2. **代码级链接**：通过编译链接、动态链接、静态链接等方式与原作品形成单一可执行文件
3. **代码级集成**：将原作品的代码拷贝、嵌入到其他作品中
4. **共享内存/同进程**：与原作品运行在同一进程空间，存在直接的函数调用与内存共享

### 3.2 纯网络 API 调用不构成衍生作品

PBP-BKT v2.2.0 的客户端与内核之间：

| 衍生作品认定条件 | PBP-BKT 架构现状 | 是否构成衍生作品 |
|---|---|---|
| 代码级修改 | 客户端不修改内核代码 | ❌ 不构成 |
| 代码级链接 | 客户端不链接内核代码 | ❌ 不构成 |
| 代码级集成 | 客户端不拷贝、不嵌入内核代码 | ❌ 不构成 |
| 共享内存/同进程 | 客户端与内核运行在独立进程 | ❌ 不构成 |
| 纯网络 API 调用 | 客户端通过 HTTP API 调用内核 | ✅ 不构成衍生作品 |

**法律结论**：

> **通过纯网络 API 调用独立进程的服务，不构成 AGPLv3 意义上的"衍生作品"。客户端的闭源私有许可不受内核 AGPLv3 协议传染，客户端可永久保持闭源资格。**

这一结论与以下开源法律实践一致：
- GNU 官方对"网络服务不构成衍生作品"的解释
- MySQL 双许可（GPL + 商业）中网络 API 调用的边界认定
- MongoDB SSPL 协议中对"网络服务"的特别规定（反向印证普通 AGPLv3 不传染网络调用方）

### 3.3 客户端闭源资格确认

基于上述分析，PBP-BKT 主客户端具备以下闭源资格：

1. **内测阶段**：完全闭源二进制分发，不公开任何客户端源代码 ✅
2. **公测阶段**：作者保留是否公开客户端源码的最终决定权 ✅
3. **商业授权**：客户端可独立进行商业授权，不受内核 AGPLv3 约束 ✅
4. **OEM 集成**：客户端可集成到闭源商业产品中（需获得客户端商业授权）✅

---

## 四、内核可插拔与商用替换确认

### 4.1 标准化 API 契约

内核服务采用**标准化 HTTP API 契约**，所有计算接口遵循统一的请求/响应格式：

**请求格式**：
```json
{
  "seqs": [[0,1,1,1,0,1,1,1], [1,1,1,1,1,1,1,1]],
  "params": {"PL0": 0.3, "Pt": 0.15, "Pg": 0.2, "Ps": 0.1},
  "lang": "zh"
}
```

**响应格式**：
```json
{
  "ok": true,
  "result": {
    "params": {...},
    "scores": [...],
    "traces": [...],
    "warnings": [...]
  },
  "log": [...]
}
```

### 4.2 内核替换场景

基于标准化 API 契约，以下内核替换场景均无需改动上层客户端、模组、界面：

| 替换场景 | 替换方式 | 上层改动 | 许可影响 |
|---|---|---|---|
| BKT → DKT | 替换内核服务实现，保持 API 契约 | 零改动 | DKT 内核适用其自身许可 |
| BKT → 私有商用内核 | 替换内核服务实现，保持 API 契约 | 零改动 | 商用内核适用商业许可 |
| BKT → 自研算法内核 | 替换内核服务实现，保持 API 契约 | 零改动 | 自研内核适用自定义许可 |
| BKT 参数优化 | 仅修改内核内部参数，保持 API 契约 | 零改动 | 仍适用 AGPLv3（修改需开源） |

### 4.3 商用替换的法律边界

当内核替换为私有商用内核时：

1. **客户端不受影响**：客户端仍为 PBP 自定义私有许可，闭源分发 ✅
2. **模组不受影响**：模组仍为 MIT 许可，开源分发 ✅
3. **素材不受影响**：素材仍为 CC-BY-NC-SA 4.0 ✅
4. **商用内核独立授权**：商用内核的许可由其作者独立决定，与本项目其他模块无关 ✅
5. **API 契约保持**：商用内核必须实现标准化 API 契约，以保证上层兼容性 ✅

---

## 五、学术合规确认

### 5.1 学术引用规范

PBP-BKT v2.2.0 满足学术研究中的以下引用规范：

1. **开源内核可复现**：BKT 内核以 AGPLv3 开源，研究人员可审查、验证、复现计算逻辑 ✅
2. **客户端可演示**：客户端以二进制形式提供，可用于论文答辩与学术会议演示 ✅
3. **署名要求明确**：所有模块均要求保留原作者署名，满足学术引用规范 ✅
4. **数据可导出**：支持 JSON/CSV 导出，研究数据可独立验证 ✅

### 5.2 论文引用格式

推荐在学术论文中引用本项目时使用以下格式：

> Polar Blue Panther BKT (v2.2.0), BKT 推理内核以 AGPLv3 开源，主客户端以 PBP 私有许可闭源分发。项目地址：https://github.com/ALEKCE233/Polar_Blue_Panther_BKT_Project-Release

---

## 六、商业合规确认

### 6.1 商业授权路径

PBP-BKT v2.2.0 提供清晰的商业授权路径：

| 商业场景 | 授权方式 | 授权对象 |
|---|---|---|
| 商业部署 BKT 内核 | 内核独立商业授权 | 作者 Polar Blue Panther |
| 商业使用客户端 | 客户端独立商业授权 | 作者 Polar Blue Panther |
| 替换为 DKT 商用内核 | DKT 内核商业授权 | DKT 内核作者 |
| 替换为自研商用内核 | 无需本项目授权 | 自研内核作者 |
| 使用模组（MIT） | 无需授权（MIT 允许商用） | — |
| 使用品牌素材 | 素材商业授权（CC-BY-NC-SA 禁止商用） | 作者 Polar Blue Panther |

### 6.2 商业合规边界

1. **不可绕过内核授权**：禁止通过客户端或模组间接绕过内核的商业授权约束 ❌
2. **不可移除署名**：商业使用必须保留原作者署名（除非获得书面豁免）❌
3. **不可混淆来源**：商业产品必须明确区分本项目模块与自研模块 ❌
4. **模组调用内核受约束**：模组代码为 MIT，但模组调用内核服务的行为仍受内核双许可约束 ❌

---

## 七、合规性检查清单

### 7.1 技术隔离检查

| 检查项 | 状态 | 验证方法 |
|---|---|---|
| 内核与客户端运行在独立进程 | ✅ 通过 | `tasklist` 查看两个独立 python.exe 进程 |
| 客户端不 import 内核代码 | ✅ 通过 | `grep "import bkt_core" app.py` 无结果 |
| 客户端不拷贝内核代码 | ✅ 通过 | 客户端目录无 bkt_core 计算逻辑 |
| 通信仅通过 HTTP API | ✅ 通过 | 抓包确认仅 5000→5001 HTTP 流量 |
| 内核仅监听本地回环地址 | ✅ 通过 | `netstat -an` 确认 127.0.0.1:5001 |

### 7.2 协议合规检查

| 检查项 | 状态 | 验证方法 |
|---|---|---|
| 内核私有闭源（v2.4.3 起） | ✅ 通过 | LICENSE-CORE.md 明确声明 |
| 客户端以私有许可闭源 | ✅ 通过 | LICENSE-CLIENT.md 明确声明 |
| 模组以 MIT 开源 | ✅ 通过 | LICENSE-MODULE.md 明确声明 |
| 素材以 CC-BY-NC-SA 4.0 授权 | ✅ 通过 | LICENSE-ASSET.md 明确声明 |
| 四层许可无冲突 | ✅ 通过 | 架构隔离确保许可独立 |
| 第三方依赖声明完整 | ✅ 通过 | README 与 EULA 均有声明 |

### 7.3 可扩展性检查

| 检查项 | 状态 | 验证方法 |
|---|---|---|
| 内核 API 契约标准化 | ✅ 通过 | 全部接口采用统一 JSON 格式 |
| 内核可替换为 DKT | ✅ 通过 | API 契约与具体算法实现解耦 |
| 内核可替换为商用内核 | ✅ 通过 | API 契约与许可协议解耦 |
| 上层客户端零改动 | ✅ 通过 | 客户端仅依赖 API 契约，不依赖内核实现 |

---

## 八、结论

### 8.1 总体结论

PBP-BKT v2.2.0 的进程级隔离架构在技术与法律双重维度均满足合规要求：

1. **技术隔离有效**：内核与客户端实现完全的进程级隔离，无代码耦合，仅通过 HTTP API 通信 ✅
2. **协议合规有效**：客户端的闭源私有许可不受内核 AGPLv3 传染，客户端可永久保持闭源资格 ✅
3. **可扩展性有效**：内核可无缝替换为 DKT 或其他私有商用内核，上层客户端、模组、界面全部无需改动 ✅
4. **学术合规有效**：满足学术研究中的开源引用、署名、可复现要求 ✅
5. **商业合规有效**：提供清晰的商业授权路径与法律边界 ✅

### 8.2 最终确认

> **PBP-BKT v2.2.0 的架构隔离方案在学术合规与商业合规双重维度均有效。客户端与内核为完全独立的两个程序，仅通过端口进行网络通信，不属于 AGPLv3 衍生作品，客户端永久具备闭源资格。内核完全可插拔，未来可无缝替换为其他私有商用内核，上层客户端、模组、界面全部无需改动。**

---

## 八补、v2.3.0 双层插件体系合规确认

v2.3.0 在 v2.2.0 双进程架构之上引入**双层插件体系（module-addon vs plug-in）+ 模组双角色分类（🟩底座 / 🟢扩展）**。本节确认该体系**不破坏** v2.2.0 已确立的架构隔离与闭源资格结论。

### 8b.1 双层插件体系不影响双进程架构隔离

| 确认项 | 结论 |
|---|---|
| 插件加载发生在哪一侧 | **仅在主客户端侧**：`plugin_loader.py`、`module-addons/`、`plugin-libraries/`、`module_states.json` 全部位于客户端（端口 5000 一侧） |
| 内核侧（端口 5001）是否变化 | **无变化**：`bkt_core_server.py` 仍为独立进程、仅监听 127.0.0.1:5001，未引入任何插件加载逻辑 |
| 模组/插件如何使用计算能力 | 仍只能经**主客户端 HTTP API** 间接调用内核；模组/plug-in **禁止 import、拷贝内核代码**（写入 project_arch.md 8.6c 红线第 6 条） |
| 通信方式是否改变 | **未改变**：客户端↔内核仍仅为 5000→5001 的纯 JSON HTTP API，无新的代码级耦合 |

**结论**：双层插件体系是**客户端内部的组件管理机制**，不进入内核进程，不引入新的进程间代码耦合；v2.2.0 的**双进程架构隔离结论完全延续、不受影响**。

### 8b.2 plug-in 的单向依赖不构成 AGPL 传染风险

- 依赖方向被严格限制为 **module-addon → plug-in**，plug-in **绝对禁止** import / 引用 / 调用任何 module-addon，也不嵌套依赖（依赖图叶子节点）。
- module-addon 与 plug-in **均以 MIT License 授权**（见 LICENSE-MODULE.md v2.3.0），与 AGPLv3 内核之间**不存在代码级链接/嵌入/同进程**关系——它们通过客户端 HTTP API 间接使用内核。
- 因此 plug-in 的单向依赖关系是**"被上层模组调用的本地工具库"**，既不修改内核、不链接内核、也不与内核同进程，**不构成 AGPLv3 意义上的衍生作品，不产生 AGPL 传染**。

**结论**：plug-in / module-addon 的单向依赖不构成 AGPL 传染风险；第三层 MIT 模组许可独立于内核 AGPLv3。

### 8b.3 底座模组启动时绑定不影响客户端闭源资格

- 🟩基础底座模组（如便携 Python 运行环境）**启动时一次性绑定、永远强制启用、不可禁用/不可热插拔**——这是**客户端内部**对基础运行环境的依赖，发生在客户端进程边界之内。
- 底座模组（便携 Python）**不 import、不内嵌、不替换** BKT 内核代码；它为客户端提供本地运行环境，计算仍走 5001 内核 HTTP API。
- 底座与内核之间**没有代码级耦合**，与 v2.2.0 既定的"纯网络 API 调用独立进程"定性一致。

**结论**：底座模组的启动时绑定属于客户端运行环境的内部安排，**不改变客户端与内核"仅 HTTP API 通信、无代码耦合"的事实，不影响客户端永久闭源资格**。

### 8b.4 v2.3.0 总体确认

> **双层插件体系（module-addon / plug-in）与模组双角色分类（🟩底座 / 🟢扩展）全部加载与管理逻辑位于主客户端侧；内核侧零变化。plug-in 的单向依赖不构成 AGPL 传染，底座模组启动时绑定不构成代码级耦合。v2.2.0 的双进程隔离结论与客户端永久闭源资格在 v2.3.0 完全延续。**

---

## 九、附录

### 9.1 相关文档索引

| 文档 | 路径 | 说明 |
|---|---|---|
| 内核许可 | `LICENSE-CORE.md` | PBP 私有闭源许可（v2.4.3 起；此前为 AGPLv3 + 商业授权双许可） |
| 客户端许可 | `LICENSE-CLIENT.md` | PBP 自定义私有许可 |
| 模组许可 | `LICENSE-MODULE.md` | MIT License |
| 素材许可 | `LICENSE-ASSET.md` | CC-BY-NC-SA 4.0 |
| 用户协议 | `EULA.md` | 最终用户使用协议 |
| 项目说明 | `README.md` | 项目概述与授权说明 |

### 9.2 版本历史

| 版本 | 架构 | 隔离级别 | 说明 |
|---|---|---|---|
| v1.x - v2.1.x | 同进程 | 无隔离 | 内核与客户端运行在同一 Flask 进程 |
| v2.2.0 | 双进程 | 进程级隔离 | 内核独立为 Flask 服务（端口 5001），客户端仅 HTTP API 调用 |

---

**报告编制**：Polar Blue Panther
**报告日期**：2026年9月18日
**报告版本**：v1.0（对应 PBP-BKT v2.2.0）

Copyright © 2024-2026 Polar Blue Panther. All Rights Reserved.
