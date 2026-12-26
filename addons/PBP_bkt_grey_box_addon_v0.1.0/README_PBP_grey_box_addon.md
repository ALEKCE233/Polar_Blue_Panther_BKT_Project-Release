# PBP BKT gray box enhancement module v0.0.1

> **Bilingual edition / 双语版本**：本文件英文译文在前、中文原文在后；译文为机器辅助参考译文，若与中文原文有歧义，以中文原文为准。
> The English translation appears first, followed by the original Chinese text. The translation is machine-assisted for reference; the Chinese original prevails.

# PBP BKT Grey-Box Enhancement Addon v0.0.1

> **Official Addon** ⭐
> **License Agreement / License**: MIT License
> **Adapt main program / Compatible**: bkt_app v2.1.0+ (including v2.2.0 / v2.2.0-E)
> **Plugin Protocol**: PBP open source plug-in standard communication protocol v2.1.0

---

## Table of Contents

1. [Module Introduction / Introduction](#1-Module Introduction--introduction)
2. [Core Functions / Features](#2-Core Functions--features)
3. [Architecture Design / Architecture](#3-Architecture Design--architecture)
4. [Directory Structure](#4-Directory Structure--directory-structure)
5. [Installation & Usage/Installation & Usage](#5-Installation and Usage--installation--usage)
6. [Development Guidelines](#6-Development Guidelines--development-guidelines)
7. [Self-test and Verification / Verification](#7-Self-test and Verification--verification)
8. [Version Planning / Roadmap](#8-Version Planning--roadmap)

---

## 1. Module Introduction / Introduction

### Chinese

This module is the **peripheral enhancement plug-in** of PBP-BKT. Without modifying the BKT core algorithm (bkt_core.py)**, it expands the pure white box BKT into a switchable gray box model through **three layers of controlled noise injection**: data layer, parameter layer, and output layer.

**Core Design Philosophy**: The core algorithm is frozen and peripheral modules are iterated. The BKT four-parameter model, EM fitting, and Bayesian recursion are fully retained, and all gray box logic is implemented peripherally.

### English

This addon is a **peripheral enhancement plugin** for PBP-BKT. Without modifying the BKT core algorithm (`bkt_core.py`), it extends the pure white-box BKT into a switchable grey-box model through **three layers of controlled noise injection**: data layer, parameter layer, and output layer.

**Core Design Philosophy**: The core algorithm is frozen; peripheral modules iterate. The BKT four-parameter model, EM fitting, and Bayesian recursion are fully preserved. All grey-box logic is implemented peripherally.

---

## 2. Core functions / Features

### 2.1 One-click switching between white box/gray box / White-Box/Grey-Box Switching

- **White box mode (α=0)**: Bit-by-bit consistent with the current BKT behavior, zero disturbance
- **Gray box mode (α>0)**: three layers of controlled noise injection, reproducible results

### 2.2 Seed Reproducibility System / Seed Reproducibility

- Integer Seed (0 ~ 2^31-1)
- Same Seed + Same input → Exactly same output
- Support "Random" button and "Fixed" checkbox

### 2.3 Noise Intensity Slider / Noise Intensity Slider

- α ∈ [0, 1] Continuous adjustment (0% ~ 100%)
- Default 20%
- Real-time preview of effects

### 2.4 Three-Layer Noise Injection

| Layer | Noise type | Strength formula | Formula | Upper limit / Max |
|---|---|---|---|
| Data layer / Data | Answer Flip | flip_ratio = α × 0.10 | 10% |
| Data Layer / Data | Missing Injection | miss_ratio = α × 0.05 | 5% |
| Parameter layer / Param | Individual Pt perturbation / Per-student Pt Delta | delta = α × 0.05 × N(0,1) | ±5% |
| Output Layer | Probability Noise | noise_std = α × 0.08 | σ ≤ 0.08 |
| Output layer / Output | Grade Threshold Blur / Grade Threshold Blur | threshold_delta = α × 0.03 | ±3% |

### 2.5 Monte Carlo Sampling (Optional)

- N graybox BKT runs (default 20)
- Output mean, standard deviation, 95% confidence interval
- Early warning stability judgment (whether CI crosses the threshold)

---

## 3. Architecture design / Architecture

### 3.1 Layered Architecture / Layered Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    主程序 UI / App UI                        │
│              (灰箱控制面板 + 结果展示)                         │
└──────────────────────────┬──────────────────────────────────┘
                           │ registry.call("grey_box.run")
┌──────────────────────────▼──────────────────────────────────┐
│              灰箱运行器 / GreyBoxRunner                       │
│         (编排三层注入 + 调用冻结核心)                          │
├──────────────┬──────────────┬───────────────────────────────┤
│  数据层注入   │  参数层注入   │  输出层注入                    │
│ DataInjector │ ParamInjector│ OutputInjector                │
│ (翻转+缺失)   │ (Pt扰动)     │ (概率噪声+等级模糊)            │
└──────────────┴──────────────┴───────────────────────────────┘
                           │ registry.call("bkt.stats")
                           │ registry.call("bkt.predict")
┌──────────────────────────▼──────────────────────────────────┐
│              BKT 核心 / bkt_core.py 【冻结，严禁修改】          │
│         (四参数模型 + EM拟合 + 贝叶斯递推)                     │
└─────────────────────────────────────────────────────────────┘
```

### 3.2 RNG Management / RNG Management

**Use of global random or numpy.random state is strictly prohibited**. All random numbers are managed through `RNGManager`:

| RNG Stream / Stream | Offset / Offset | Purpose / Purpose |
|---|---|---|
| `data_rng` | seed + 0 | Data layer injection (flip, missing) |
| `param_rng` | seed + 1 | Parameter layer injection (Pt perturbation) |
| `output_rng` | seed + 2 | Output layer injection (probabilistic noise) |
| `mc_rng` | seed + 3 | Monte Carlo sub-seed |

Four independent RNG streams are derived from the same Base Seed, ensuring that the random sequences injected in the three layers are independent of each other while ensuring reproducibility.

### 3.3 Data Flow / Data Flow

```
用户输入 payload
    │
    ▼
[白箱模式?] ──是──► registry.call("bkt.stats", payload) ──► 返回结果
    │
    否
    ▼
第一层：数据层注入（翻转+缺失）
    │
    ▼
registry.call("bkt.stats", perturbed_payload) → 得到 fitted params
    │
    ▼
第二层：参数层注入（per-student Pt 扰动）
    │  对每个学生，用扰动后的参数调用 registry.call("bkt.predict")
    ▼
更新 scores / traces / summary / stats
    │
    ▼
第三层：输出层注入（概率噪声 + 等级边界模糊）
    │
    ▼
附加 grey_box_meta（seed, alpha, noise_level, timing）
    │
    ▼
返回最终结果
```

---

## 4. Directory Structure

```
PBP_bkt_grey_box_addon_v0.0.1/
├── manifest.json                         # 模组清单（版本契约，符合 PBP 插件标准 v2.1.0）
├── README_PBP_grey_box_addon.md          # 本文件（中英双语说明文档）
├── grey_box_engine/                      # 模组核心代码
│   ├── __init__.py                       # 包初始化（导出 GreyBoxRunner, RNGManager, GreyBoxConfig）
│   ├── config.py                         # 噪声参数默认值配置（所有上限参数）
│   ├── rng_manager.py                    # 随机数生成器管理（4个独立 RNG 流）
│   ├── data_injector.py                  # 第一层：数据层噪声注入（作答翻转 + 缺失制造）
│   ├── param_injector.py                 # 参数层：个体参数扰动（per-student Pt）
│   ├── output_injector.py                # 第三层：输出层后处理（概率噪声 + 等级边界模糊）
│   ├── grey_box_runner.py                # 灰箱运行器（编排三层注入 + 调用核心）
│   └── monte_carlo.py                    # 蒙特卡洛采样（可选功能）
├── verify/                               # 模组自检
│   ├── verify_grey_box.py                # 自检脚本（11项测试：8功能 + 3红线）
│   └── run_verify.bat                    # 自检入口（Windows）
└── assets/                               # 静态资源
    └── icon.png                          # 模组图标（可选）
```

---

## 5. Installation & Usage / Installation & Usage

### 5.1 Installation

**Method 1: Place in sibling directory (Recommended)**

Place the `PBP_bkt_grey_box_addon_v0.0.1` folder in the same directory as `bkt_app`:

```
your_project/
├── bkt_app/                    # 主程序
│   ├── app.py
│   ├── bkt_core.py
│   └── ...
└── PBP_bkt_grey_box_addon_v0.0.1/   # 本模组
    ├── manifest.json
    ├── grey_box_engine/
    └── ...
```

This module is automatically identified through the plug-in scanner when the main program is started.

**Method 2: module-addons directory**

It can also be placed in the `module-addons` subdirectory:

```
bkt_app/
└── module-addons/
    └── PBP_bkt_grey_box_addon_v0.0.1/
```

### 5.2 Code Usage

```python
import sys
sys.path.insert(0, "/path/to/PBP_bkt_grey_box_addon_v0.0.1")

from grey_box_engine import GreyBoxRunner
import registry  # 主程序注册表

# 初始化灰箱运行器
runner = GreyBoxRunner(
    seed=42,           # 随机种子
    alpha=0.3,         # 噪声强度 30%
    mode="grey_box"    # "white_box" 或 "grey_box"
)

# 运行灰箱 BKT
result = runner.run(payload, registry)

# 结果包含 grey_box_meta
print(result["grey_box_meta"])
# {
#   "mode": "grey_box",
#   "seed": 42,
#   "alpha": 0.3,
#   "noise_level": "30%",
#   ...
# }
```

### 5.3 White-Box Mode / White-Box Mode

```python
runner = GreyBoxRunner(seed=42, alpha=0.0, mode="white_box")
result = runner.run(payload, registry)
# 结果与直接调用 registry.call("bkt.stats", payload) 完全一致
```

---

## 6. Development Guidelines

### 6.1 Absolutely Forbidden / Absolutely Forbidden

- ❌ **Modify any code** of `bkt_core.py` (including comments, blank lines)
- ❌ Use `random.seed()` or `numpy.random.seed()` to modify the global random state
- ❌ direct `import bkt_core` (must be called via `registry.call`)
- ❌ Directly modify the original data structure of the result returned by BKT in gray box mode (a copy must be created before modification)
- ❌ Setting the noise intensity upper limit too high (the upper limit is already fixed in `config.py`)
- ❌ Expose advanced parameters such as `max_flip_ratio` in the UI (to avoid user misadjustment)
- ❌ Hide "This is a random result" prompt in graybox mode (Seed and noise level must always be displayed)

### 6.2 Must Follow / Must Follow

- ✅ All random numbers use instance-level RNG (`RNGManager`), not global random
- ✅ When white box mode α=0, the code path must be completely consistent with directly calling the core (without any injection logic)
- ✅ The same Seed must produce exactly the same output (including intermediate perturbation results)
- ✅ Export results must contain `grey_box_meta` metadata
- ✅ All result modifications must be performed on the deep copy and the original payload/result will not be modified.
- ✅ The document clearly states that "This module does not modify the BKT core algorithm and only injects controlled noise in the periphery"

### 6.3 Naming Conventions

| Project / Item | Specification / Standard |
|---|---|
| Module directory name / Directory | `PBP_bkt_grey_box_addon_v0.0.1` |
| plugin_id | `pbp-grey-box-addon` |
| Official signature / Signature | `PBP-OFFICIAL-GREY-BOX` |
| Chinese Name / Chinese Name | PBP BKT Gray Box Enhancement Module |
| English Name / English Name | PBP BKT Grey-Box Enhancement Addon |

**It is prohibited** to use "improved BKT", "BKT 2.0", "new BKT" and other names that imply modification of the core.

### 6.4 Configuration Parameters

All noise ceiling parameters are managed uniformly in `grey_box_engine/config.py`:

| Parameter | Default | Description |
|---|---|---|
| `max_flip_ratio` | 0.10 | Maximum response flip ratio of data layer |
| `max_miss_ratio` | 0.05 | Maximum missing manufacturing ratio of data layer |
| `max_param_delta` | 0.05 | Maximum individual disturbance amplitude of parameter layer |
| `max_output_noise` | 0.08 | Maximum probability noise standard deviation of output layer |
| `max_threshold_delta` | 0.03 | Output layer maximum level threshold offset |
| `default_alpha` | 0.20 | Default slider position (20%) |
| `default_mc_samples` | 20 | Default Monte Carlo sampling times |

The UI does not expose these parameters. If you need to adjust them, modify `config.py` directly.

---

## 7. Self-test and Verification / Verification

### 7.1 Run Self-Test / Run Verification

```bash
cd verify
python verify_grey_box.py
```

Or double-click `run_verify.bat` under Windows.

### 7.2 Test Projects / Test Cases

**Functional Acceptance/Functional Tests (8 items)**

| Number / ID | Test item / Test | Pass criteria / Pass Criteria |
|---|---|---|
| A1 | White box mode consistency | When α=0, the result is consistent bit by bit with directly calling the core |
| A2 | Seed reproducibility | Run the same Seed twice, the results are exactly the same |
| A3 | Random Seed Difference | Different Seed results are slightly different (noise takes effect) |
| A4 | α=0 consistency | Gray box mode α=0 is consistent with white box mode results |
| A5 | α=100 range | All probabilities ∈ [0,1], none NaN/Inf |
| A6 | Data layer injection ratio | Flip rate ≤10%, missing rate ≤5% |
| A7 | Output layer injection range | All mastering probabilities ∈ [0,1] |
| A8 | grey_box_meta | Result contains mode/seed/alpha/noise_level |

**Red-Line Tests (3 items)**

| Number / ID | Test item / Test | Pass criteria / Pass Criteria |
|---|---|---|
| B2 | No global variable state | Code static inspection without module level random/numpy global call |
| B3 | Does not bypass the registry | No direct import bkt_core, all calls go through the registry |
| B4 | Pure offline | No network request code (requests/urllib/socket, etc.) |

---

## 8. Version Planning / Roadmap

| Version / Version | Planned Features / Planned Features |
|---|---|
| **v0.0.1** | ✅ Three layers of noise injection, white box/gray box switching, Seed reproducibility, Monte Carlo sampling, self-test script |
| v0.0.2 | Counterfactual reasoning tool ("If you got one more question right/wrong"), the noise injection position can be switched individually |
| v0.0.3 | Robust BKT variant experiment (abnormal answers are downgraded), personalized BKT (independent Pt fitting for each student), linkage with LLM analysis module |
| v0.1.0 | Stable version, included in the official module recommendation list, and writing teaching demonstration cases |

---

## License Agreement / License

MIT License

Copyright (c) 2026 Polar Blue Panther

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

> **End of Document**
>
> The auxiliary tool code of this module adopts the MIT license (can be freely used/modified/distributed, and the copyright statement is retained);
> The BKT core algorithm is hierarchically licensed along with the main program (the kernel is PBP private closed source license since v2.4.3).
>
> This addon's utility code is licensed under MIT (free to use/modify/distribute with attribution);
> the BKT core algorithm follows the main program's layered licensing (PBP proprietary closed-source since v2.4.3).

---

<!-- ===== 中文原文 / Original Chinese Text ===== -->

# PBP BKT 灰箱增强模组 v0.0.1
# PBP BKT Grey-Box Enhancement Addon v0.0.1

> **官方模组 / Official Addon** ⭐
> **许可协议 / License**: MIT License
> **适配主程序 / Compatible**: bkt_app v2.1.0+ (含 v2.2.0 / v2.2.0-E)
> **插件协议 / Plugin Protocol**: PBP 开源插件标准沟通协议 v2.1.0

---

## 目录 / Table of Contents

1. [模组简介 / Introduction](#1-模组简介--introduction)
2. [核心功能 / Features](#2-核心功能--features)
3. [架构设计 / Architecture](#3-架构设计--architecture)
4. [目录结构 / Directory Structure](#4-目录结构--directory-structure)
5. [安装与使用 / Installation & Usage](#5-安装与使用--installation--usage)
6. [开发规范 / Development Guidelines](#6-开发规范--development-guidelines)
7. [自检与验证 / Verification](#7-自检与验证--verification)
8. [版本规划 / Roadmap](#8-版本规划--roadmap)

---

## 1. 模组简介 / Introduction

### 中文

本模组是 PBP-BKT 的**外围增强插件**，在**不修改 BKT 核心算法（bkt_core.py）**的前提下，通过**数据层、参数层、输出层三层受控噪声注入**，将纯白箱 BKT 扩展为可切换的灰箱模型。

**核心设计哲学**：核心算法冻结，外围模块迭代。BKT 四参数模型、EM 拟合、贝叶斯递推完全保留，所有灰箱化逻辑在外围实现。

### English

This addon is a **peripheral enhancement plugin** for PBP-BKT. Without modifying the BKT core algorithm (`bkt_core.py`), it extends the pure white-box BKT into a switchable grey-box model through **three layers of controlled noise injection**: data layer, parameter layer, and output layer.

**Core Design Philosophy**: The core algorithm is frozen; peripheral modules iterate. The BKT four-parameter model, EM fitting, and Bayesian recursion are fully preserved. All grey-box logic is implemented peripherally.

---

## 2. 核心功能 / Features

### 2.1 白箱/灰箱一键切换 / White-Box/Grey-Box Switching

- **白箱模式（α=0）**：与当前 BKT 行为逐位一致，零扰动
- **灰箱模式（α>0）**：三层受控噪声注入，结果可复现

### 2.2 Seed 可复现系统 / Seed Reproducibility

- 整数 Seed（0 ~ 2^31-1）
- 相同 Seed + 相同输入 → 完全相同的输出
- 支持「随机」按钮和「固定」复选框

### 2.3 噪声强度滑条 / Noise Intensity Slider

- α ∈ [0, 1] 连续调节（0% ~ 100%）
- 默认 20%
- 实时预览效果

### 2.4 三层噪声注入 / Three-Layer Noise Injection

| 层级 / Layer | 噪声类型 / Type | 强度公式 / Formula | 上限 / Max |
|---|---|---|---|
| 数据层 / Data | 作答翻转 / Answer Flip | flip_ratio = α × 0.10 | 10% |
| 数据层 / Data | 缺失制造 / Missing Injection | miss_ratio = α × 0.05 | 5% |
| 参数层 / Param | 个体 Pt 扰动 / Per-student Pt Delta | delta = α × 0.05 × N(0,1) | ±5% |
| 输出层 / Output | 概率噪声 / Probability Noise | noise_std = α × 0.08 | σ ≤ 0.08 |
| 输出层 / Output | 等级边界模糊 / Grade Threshold Blur | threshold_delta = α × 0.03 | ±3% |

### 2.5 蒙特卡洛采样（可选）/ Monte Carlo Sampling (Optional)

- N 次灰箱 BKT 运行（默认 20 次）
- 输出均值、标准差、95% 置信区间
- 预警稳定性判断（CI 是否跨越阈值）

---

## 3. 架构设计 / Architecture

### 3.1 分层架构 / Layered Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    主程序 UI / App UI                        │
│              (灰箱控制面板 + 结果展示)                         │
└──────────────────────────┬──────────────────────────────────┘
                           │ registry.call("grey_box.run")
┌──────────────────────────▼──────────────────────────────────┐
│              灰箱运行器 / GreyBoxRunner                       │
│         (编排三层注入 + 调用冻结核心)                          │
├──────────────┬──────────────┬───────────────────────────────┤
│  数据层注入   │  参数层注入   │  输出层注入                    │
│ DataInjector │ ParamInjector│ OutputInjector                │
│ (翻转+缺失)   │ (Pt扰动)     │ (概率噪声+等级模糊)            │
└──────────────┴──────────────┴───────────────────────────────┘
                           │ registry.call("bkt.stats")
                           │ registry.call("bkt.predict")
┌──────────────────────────▼──────────────────────────────────┐
│              BKT 核心 / bkt_core.py 【冻结，严禁修改】          │
│         (四参数模型 + EM拟合 + 贝叶斯递推)                     │
└─────────────────────────────────────────────────────────────┘
```

### 3.2 RNG 管理 / RNG Management

**严禁使用全局 random 或 numpy.random 状态**。所有随机数通过 `RNGManager` 管理：

| RNG 流 / Stream | 偏移 / Offset | 用途 / Purpose |
|---|---|---|
| `data_rng` | seed + 0 | 数据层注入（翻转、缺失） |
| `param_rng` | seed + 1 | 参数层注入（Pt 扰动） |
| `output_rng` | seed + 2 | 输出层注入（概率噪声） |
| `mc_rng` | seed + 3 | 蒙特卡洛子种子 |

四个独立 RNG 流从同一 Base Seed 派生，保证三层注入的随机序列互不相关，同时保证可复现性。

### 3.3 数据流 / Data Flow

```
用户输入 payload
    │
    ▼
[白箱模式?] ──是──► registry.call("bkt.stats", payload) ──► 返回结果
    │
    否
    ▼
第一层：数据层注入（翻转+缺失）
    │
    ▼
registry.call("bkt.stats", perturbed_payload) → 得到 fitted params
    │
    ▼
第二层：参数层注入（per-student Pt 扰动）
    │  对每个学生，用扰动后的参数调用 registry.call("bkt.predict")
    ▼
更新 scores / traces / summary / stats
    │
    ▼
第三层：输出层注入（概率噪声 + 等级边界模糊）
    │
    ▼
附加 grey_box_meta（seed, alpha, noise_level, timing）
    │
    ▼
返回最终结果
```

---

## 4. 目录结构 / Directory Structure

```
PBP_bkt_grey_box_addon_v0.0.1/
├── manifest.json                         # 模组清单（版本契约，符合 PBP 插件标准 v2.1.0）
├── README_PBP_grey_box_addon.md          # 本文件（中英双语说明文档）
├── grey_box_engine/                      # 模组核心代码
│   ├── __init__.py                       # 包初始化（导出 GreyBoxRunner, RNGManager, GreyBoxConfig）
│   ├── config.py                         # 噪声参数默认值配置（所有上限参数）
│   ├── rng_manager.py                    # 随机数生成器管理（4个独立 RNG 流）
│   ├── data_injector.py                  # 第一层：数据层噪声注入（作答翻转 + 缺失制造）
│   ├── param_injector.py                 # 参数层：个体参数扰动（per-student Pt）
│   ├── output_injector.py                # 第三层：输出层后处理（概率噪声 + 等级边界模糊）
│   ├── grey_box_runner.py                # 灰箱运行器（编排三层注入 + 调用核心）
│   └── monte_carlo.py                    # 蒙特卡洛采样（可选功能）
├── verify/                               # 模组自检
│   ├── verify_grey_box.py                # 自检脚本（11项测试：8功能 + 3红线）
│   └── run_verify.bat                    # 自检入口（Windows）
└── assets/                               # 静态资源
    └── icon.png                          # 模组图标（可选）
```

---

## 5. 安装与使用 / Installation & Usage

### 5.1 安装 / Installation

**方式一：同级目录放置（推荐）/ Method 1: Place in sibling directory (Recommended)**

将 `PBP_bkt_grey_box_addon_v0.0.1` 文件夹放在与 `bkt_app` 同级的目录：

```
your_project/
├── bkt_app/                    # 主程序
│   ├── app.py
│   ├── bkt_core.py
│   └── ...
└── PBP_bkt_grey_box_addon_v0.0.1/   # 本模组
    ├── manifest.json
    ├── grey_box_engine/
    └── ...
```

主程序启动时通过插件扫描器自动识别本模组。

**方式二：module-addons 目录 / Method 2: module-addons directory**

也可以放在 `module-addons` 子目录中：

```
bkt_app/
└── module-addons/
    └── PBP_bkt_grey_box_addon_v0.0.1/
```

### 5.2 代码调用 / Code Usage

```python
import sys
sys.path.insert(0, "/path/to/PBP_bkt_grey_box_addon_v0.0.1")

from grey_box_engine import GreyBoxRunner
import registry  # 主程序注册表

# 初始化灰箱运行器
runner = GreyBoxRunner(
    seed=42,           # 随机种子
    alpha=0.3,         # 噪声强度 30%
    mode="grey_box"    # "white_box" 或 "grey_box"
)

# 运行灰箱 BKT
result = runner.run(payload, registry)

# 结果包含 grey_box_meta
print(result["grey_box_meta"])
# {
#   "mode": "grey_box",
#   "seed": 42,
#   "alpha": 0.3,
#   "noise_level": "30%",
#   ...
# }
```

### 5.3 白箱模式 / White-Box Mode

```python
runner = GreyBoxRunner(seed=42, alpha=0.0, mode="white_box")
result = runner.run(payload, registry)
# 结果与直接调用 registry.call("bkt.stats", payload) 完全一致
```

---

## 6. 开发规范 / Development Guidelines

### 6.1 绝对禁止 / Absolutely Forbidden

- ❌ **修改 `bkt_core.py` 的任何代码**（包括注释、空行）
- ❌ 使用 `random.seed()` 或 `numpy.random.seed()` 修改全局随机状态
- ❌ 直接 `import bkt_core`（必须通过 `registry.call` 调用）
- ❌ 在灰箱模式下直接修改 BKT 返回结果的原始数据结构（必须创建副本后修改）
- ❌ 将噪声强度上限设置过高（上限已在 `config.py` 中固定）
- ❌ 在 UI 中暴露 `max_flip_ratio` 等高级参数（避免用户误调）
- ❌ 灰箱模式下隐藏"这是随机结果"的提示（必须始终显示 Seed 和噪声等级）

### 6.2 必须遵守 / Must Follow

- ✅ 所有随机数使用实例级 RNG（`RNGManager`），不使用全局 random
- ✅ 白箱模式 α=0 时，代码路径必须与直接调用核心完全一致（不经过任何注入逻辑）
- ✅ 相同 Seed 必须产生完全相同的输出（包括中间扰动结果）
- ✅ 导出结果必须包含 `grey_box_meta` 元数据
- ✅ 所有结果修改必须在深拷贝上进行，不修改原始 payload/result
- ✅ 文档中明确说明"本模组不修改 BKT 核心算法，仅在外围注入受控噪声"

### 6.3 命名规范 / Naming Conventions

| 项目 / Item | 规范 / Standard |
|---|---|
| 模组目录名 / Directory | `PBP_bkt_grey_box_addon_v0.0.1` |
| plugin_id | `pbp-grey-box-addon` |
| 官方签名 / Signature | `PBP-OFFICIAL-GREY-BOX` |
| 中文名称 / Chinese Name | PBP BKT 灰箱增强模组 |
| 英文名称 / English Name | PBP BKT Grey-Box Enhancement Addon |

**禁止**使用"改良 BKT"、"BKT 2.0"、"新 BKT"等暗示修改核心的名称。

### 6.4 配置参数 / Configuration Parameters

所有噪声上限参数在 `grey_box_engine/config.py` 中统一管理：

| 参数 / Parameter | 默认值 / Default | 说明 / Description |
|---|---|---|
| `max_flip_ratio` | 0.10 | 数据层最大作答翻转比例 |
| `max_miss_ratio` | 0.05 | 数据层最大缺失制造比例 |
| `max_param_delta` | 0.05 | 参数层最大个体扰动幅度 |
| `max_output_noise` | 0.08 | 输出层最大概率噪声标准差 |
| `max_threshold_delta` | 0.03 | 输出层最大等级阈值偏移 |
| `default_alpha` | 0.20 | 默认滑条位置（20%） |
| `default_mc_samples` | 20 | 默认蒙特卡洛采样次数 |

UI 不暴露这些参数，如需调整直接修改 `config.py`。

---

## 7. 自检与验证 / Verification

### 7.1 运行自检 / Run Verification

```bash
cd verify
python verify_grey_box.py
```

或 Windows 下双击 `run_verify.bat`。

### 7.2 测试项目 / Test Cases

**功能验收 / Functional Tests (8项)**

| 编号 / ID | 测试项 / Test | 通过标准 / Pass Criteria |
|---|---|---|
| A1 | 白箱模式一致性 | α=0 时结果与直接调用核心逐位一致 |
| A2 | Seed 可复现性 | 相同 Seed 运行两次，结果完全相同 |
| A3 | 随机 Seed 差异性 | 不同 Seed 结果略有不同（噪声生效） |
| A4 | α=0 一致性 | 灰箱模式 α=0 与白箱模式结果一致 |
| A5 | α=100 范围 | 所有概率 ∈ [0,1]，无 NaN/Inf |
| A6 | 数据层注入比例 | 翻转率 ≤10%，缺失率 ≤5% |
| A7 | 输出层注入范围 | 所有掌握概率 ∈ [0,1] |
| A8 | grey_box_meta | 结果包含 mode/seed/alpha/noise_level |

**红线验收 / Red-Line Tests (3项)**

| 编号 / ID | 测试项 / Test | 通过标准 / Pass Criteria |
|---|---|---|
| B2 | 无全局可变状态 | 代码静态检查无模块级 random/numpy 全局调用 |
| B3 | 不绕过注册表 | 无直接 import bkt_core，所有调用通过 registry |
| B4 | 纯离线 | 无网络请求代码（requests/urllib/socket 等） |

---

## 8. 版本规划 / Roadmap

| 版本 / Version | 计划功能 / Planned Features |
|---|---|
| **v0.0.1** | ✅ 三层噪声注入、白箱/灰箱切换、Seed 可复现、蒙特卡洛采样、自检脚本 |
| v0.0.2 | 反事实推理工具（"如果多做对/做错一道题"）、噪声注入位置可单独开关 |
| v0.0.3 | 鲁棒 BKT 变体实验（异常作答降权）、个性化 BKT（每学生独立 Pt 拟合）、与 LLM 分析模组联动 |
| v0.1.0 | 稳定版，纳入官方模组推荐列表，编写教学演示案例 |

---

## 许可协议 / License

MIT License

Copyright (c) 2026 Polar Blue Panther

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

> **文档结束 / End of Document**
>
> 本模组辅助工具类代码采用 MIT 协议（可自由使用/修改/分发，保留版权声明）；
> BKT 核心算法随主程序分层授权（内核自 v2.4.3 起为 PBP 私有闭源许可）。
>
> This addon's utility code is licensed under MIT (free to use/modify/distribute with attribution);
> the BKT core algorithm follows the main program's layered licensing (PBP proprietary closed-source since v2.4.3).
