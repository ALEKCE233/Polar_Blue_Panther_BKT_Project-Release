# pbp.primary_school_bridge · Primary school curriculum standard BKT bridge plug-in module

> **Bilingual edition / 双语版本**：本文件英文译文在前、中文原文在后；译文为机器辅助参考译文，若与中文原文有歧义，以中文原文为准。
> The English translation appears first, followed by the original Chinese text. The translation is machine-assisted for reference; the Chinese original prevails.


> **Addon ID**：`pbp.primary_school_bridge`
> **Version**: v1.0.0
> **Type**: Module-Add-Ons (plug-in module, system-level bridging layer)
> **Adaptation main program**: PBP-BKT v2.4.0 ~ v2.4.x
> **Protocol**: manifest schema_version 2.4.0

---

## What does it do?

This module is the "translation layer" of the BKT system in the primary school education scenario.

The BKT kernel of the main program only does one thing: input the answer records of students × knowledge points, and output the mastery probability (0~1) of each knowledge point for each student. It doesn't know the difference between "first grade of elementary school" and "high school", doesn't know how to group "numbers and algebra" and "graphs and geometry", and doesn't know whether P=0.75 counts as "basic mastery" or "good" in the elementary school curriculum standards.

**The bridging module is the layer that adds these "elementary school contexts". ** It does not re-calculate BKT, but after the BKT results come out, it translates the cold probability values ​​into grades, vocabulary, grouping suggestions, and early warning signals that primary school teachers can understand.

### One sentence summary

> The BKT kernel tells you "the probability is 0.72", and the bridge module tells you "this is called 'basic mastery'. It is recommended to do a small amount of consolidation exercises. This student should be assigned to Group B".

---

## Architecture Overview

```
主程序 BKT 内核（输出掌握概率）
        │
        ▼
┌─────────────────────────────────────────┐
│  pbp.primary_school_bridge（桥接层）    │
│                                         │
│  ① Preprocessor   作答数据预处理        │
│  ② Assessor       概率→学情等级映射     │
│  ③ LiteracyMapper 素养维度映射          │
│  ④ Grouper        蛇形混合分组          │
│  ⑤ BKTParams      按年级返回BKT四参数   │
└─────────────────────────────────────────┘
        │
        │ 桥接层提供通用接口，学科插件注入学科专属规则
        ▼
┌────────────────────────────────────────────┐
│  5 个学科插件（Assembly-Plug-Ins）         │
│                                            │
│  语文  数学  英语  科学  美术              │
│  各自提供：知识组块 / 学科评价 / 预警规则  │
└────────────────────────────────────────────┘
```

---

## Five core modules of the bridge layer

### ① Preprocessor (`preprocessor.py`)——Answer data preprocessing

Before BKT calculation, first wash the original answer records:

- **Time stamp normalization**: Convert epoch seconds to ISO format
- **Guess answer mark**: Single question answer time < 3 seconds is marked as `suspected_guess=True` (suspected to be confused)
- **Field verification**: Must contain two fields `knowledge_id` and `correct`, otherwise they will be discarded
- **Time sorting**: Sort by answering time in ascending order to ensure that the BKT observation sequence is correct

### ② Assessor (`assessor.py`)——Probability to level mapping

Mapping the BKT mastery probability to the five primary school academic levels:

| Mastering Probability P | Level | Tags | Teaching Suggestions |
|---|---|---|---|
| P ≥ 0.90 | Has been firmly mastered | Can be used independently and skillfully | Can enter the next stage of learning |
| 0.75 ≤ P < 0.90 | Basic mastery | Basic understanding, occasional omissions | A small amount of consolidation practice is recommended |
| 0.50 ≤ P < 0.75 | Under formation | Initial understanding, need guidance | Suggested targeted exercises |
| 0.25 ≤ P < 0.50 | Initial contact | Begin to build awareness | Suggested teacher explanation |
| P < 0.25 | Not established | Awareness not yet established | Re-teaching recommended |

This set of thresholds benchmarks the evaluation context of the primary school stage of the 2022 version of the new compulsory education curriculum standards, and is not a simple "pass/fail".

### ③ LiteracyMapper (`literacy.py`)——Literacy dimension mapping

Transform mastery probability and answer time into three core literacy dimensions:

- **Knowledge and Skills**: directly equal to the mastery probability P
- **Process and Method**: Calculated by the stability of response time (the smaller the time variance, the higher the score, normalized to 0~1)
- **Emotional Attitudes and Values**: Leave the bridging layer blank (`None`), which will be supplemented by plug-ins in each discipline.

### ④ Grouper (`grouper.py`)——Snake-shaped mixed grouping

The default is a group of 4 people, using the Snake Draft strategy:

1. Students are ranked from low to high according to the probability of mastering
2. Arrange the first half from low to high and the second half from high to low.
3. Cut into groups of 4 people

**Purpose**: To ensure that each group has high, medium and low level students, suitable for cooperative learning in primary school classrooms.

### ⑤ BKTParams (`bkt_params.py`)——Adapt BKT four parameters according to grade

Different BKT four parameters are used in grades 1 to 6 of primary school (P(L0) prior mastery probability, P(T) learning probability, P(G) guessing probability, P(S) error probability). The lower the grade, the higher the probability of guessing (lower grades are more likely to be fooled), and the lower the prior mastery:

| Grade | P(L0) | P(T) | P(G) | P(S) |
|---|---|---|---|---|
| 1 | 0.10 | 0.10 | 0.30 | 0.20 |
| 2 | 0.08 | 0.10 | 0.28 | 0.18 |
| 3 | 0.08 | 0.11 | 0.27 | 0.17 |
| 4 | 0.07 | 0.11 | 0.26 | 0.16 |
| 5 | 0.06 | 0.12 | 0.25 | 0.15 |
| 6 | 0.05 | 0.12 | 0.25 | 0.15 |

---

## Five subject plug-ins

The bridging layer itself does not contain any subject knowledge. Each discipline is an independent Assembly-Plug-Ins and must rely on the bridging layer to work.

### Subject plug-in list

| Plugin ID | Subject | Knowledge Chunk |
|---|---|---|
| `pbp.primary_school.chinese` | Chinese | Literacy and writing, reading, homework, oral communication, comprehensive learning |
| `pbp.primary_school.math` | Mathematics | Numbers and algebra, graphics and geometry, statistics and probability, synthesis and practice |
| `pbp.primary_school.english` | English | Language knowledge, language skills, emotional attitudes, learning strategies, cultural awareness |
| `pbp.primary_school.science` | Science | Physical sciences, life sciences, earth and universe, technology and engineering |
| `pbp.primary_school.art` | Fine Arts | Modeling·Expression, Design·Application, Appreciation·Commentary, Synthesis·Exploration |

### What does each subject plugin offer?

Each subject plugin registers four functions into its own namespace:

1. **`get_knowledge_blocks`**: Returns the knowledge block tree of the subject (first-level field → second-level knowledge point), benchmarked against the 2022 new curriculum standards
2. **`evaluate`**: subject-specific evaluation (call `assess_level` + `map_literacy` of the bridging layer, and then superimpose subject-specific judgment)
3. **`check_alert`**: Subject-specific early warning rules (for example, mathematics: accuracy rate of application question list < 0.30 → "question review and modeling skills need to be strengthened")
4. **`group`**: Subject-specific grouping strategy (v1.0.0 first calls the default snake-shaped grouping of the bridge layer, and subsequent versions can be customized by subject)

### What subject plug-ins cannot do

- ❌ Cannot run independently (the bridge layer must be loaded)
- ❌ You cannot change the four parameters of BKT by yourself (managed by the bridge layer `BKTParams`)
- ❌ You cannot define the academic level threshold yourself (managed by the bridge layer `Assessor`)
- ❌ Cannot back-reference the internal implementation of the bridge layer (the interface can only be called through registry.call)

---

## Directory structure

```
pbp.primary_school_bridge_v1.1.0/
├── manifest.json                          # 桥接层清单
├── bridge_engine/                         # 桥接层核心代码
│   ├── runner.py                          #   入口类 PrimarySchoolBridge
│   ├── preprocessor.py                    #   ① 数据预处理
│   ├── assessor.py                        #   ② 概率→等级
│   ├── literacy.py                        #   ③ 素养维度映射
│   ├── grouper.py                         #   ④ 蛇形分组
│   └── bkt_params.py                      #   ⑤ 年级BKT参数
├── standards/                             # 课标数据（5个学科）
│   ├── chinese_curriculum.json
│   ├── math_curriculum.json
│   ├── english_curriculum.json
│   ├── science_curriculum.json
│   └── art_curriculum.json
├── templates/                             # 报告/分组模板
│   ├── group_template.json
│   └── report_template.json
├── ui/                                    # 桥接层面板
│   ├── panel.html
│   └── panel.js
└── plugins/                               # 5个学科插件
    ├── pbp.primary_school.chinese_v1.1.0/
    │   ├── manifest.json
    │   ├── chinese_strategies/
    │   │   ├── runner.py                  #     学科入口
    │   │   ├── knowledge_blocks.py       #     知识组块
    │   │   ├── assessment.py              #     学科评价
    │   │   ├── alert_rules.py            #     预警规则
    │   │   └── grouping_rules.py          #     学科分组
    │   ├── data/
    │   │   └── chinese_knowledge_tree.json
    │   └── ui/
    │       ├── panel.html
    │       └── panel.js
    ├── pbp.primary_school.math_v1.1.0/    # 数学（结构同上）
    ├── pbp.primary_school.english_v1.1.0/ # 英语
    ├── pbp.primary_school.science_v1.1.0/  # 科学
    └── pbp.primary_school.art_v1.1.0/     # 美术
```

---

## Subject panel (v1.1.0 unified UI)

v1.1.0 unifies the interactive panels for the five subject plug-ins. After selecting "Primary School Curriculum Standard Subject Configuration" on the ModuleAddons tab of the console,
Pull down at the top to switch subjects and dynamically load the `ui/panel.html` that comes with the subject plug-in (the five subjects share the same renderer `panel.js`).

Each subject panel has five panels from top to bottom:

1. **📚Knowledge block**: first-level field → second-level knowledge point (curriculum tree, from the subject `get_knowledge_blocks`).
2. **📊 Student academic level distribution (five grades)**: The pure front-end is divided into grades based on the average mastery probability of students across blocks based on BKT results——
Firmly mastered ≥0.90 / Basic mastery ≥0.70 / Developing ≥0.50 / Initial contact ≥0.30 / Not established <0.30,
Number of people and proportion horizontal bars.
3. **⚠️ Subject early warning rules**: from the subject `check_alert` (such as mathematics "correctness rate of application problem list < 0.30").
4. **🎯 Core Competency Radar Chart**: Benchmark the literacy dimensions of each subject in the 2022 new curriculum standards (3 dimensions of mathematics, 4 dimensions of Chinese/English/Science/Art);
The vertices are elements, and the translucent color band is the gray box Monte Carlo σ error band (±σ); the vertices of the uncovered dimensions fall at the center of the circle and are marked as "no corresponding block".
Numerical/confidence legend (with σ and high/medium/low confidence) preserved below the radar.
5. **🔍 Gray box linkage·Literacy confidence**: When the gray box is turned on, the mode, α, Monte Carlo sampling number and number of "σ>0.10 unstable" cells are displayed;
White box mode displays "results consistent with standard BKT, no confidence interval data".

- Subject panel CSS only takes effect in the `.ps-host` scope, and JS is only called through `window.PBPAddon` and does not operate the main program DOM.
- Subject plug-in **read-only** gray box results (`get_grey_box_confidence`), does not modify α/seed/number of samples.
- Use the host bridge `set_active_subject(subject)` for subject switching; Eternal-Sofia will read the current subject and literacy assessment when generating reports.

Bridge/plug-in methods used by the panel (all through the registry):

| Method | Attribution | Usage |
|---|---|---|
| `set_active_subject(subject)` / `get_active_subject()` | Bridging layer | Read/switch current subject |
| `get_knowledge_blocks()` | Subject plug-in | Knowledge block tree |
| `check_alert(payload)` | Subject plug-in | Subject warning rules |
| `evaluate_literacy(subject, bkt_result, with_grey_box)` | Bridging layer | Core competency dimension score + σ confidence |
| `get_grey_box_confidence()` | Bridging layer | Summary of gray box states and Monte Carlo results |

---

## Relationship with other modules

| Mods | Relationships |
|---|---|
| Main program BKT kernel | **Data source**. The bridge layer does not calculate the mastery probability and only consumes the BKT output result |
| Eternal-Sofia AI (`pbp.eternal_sofia`) | **Linkage**. When AI generates a report, the level threshold and literacy skills of the bridging layer can be used to make the report conform to the context of primary school curriculum standards |
| Gray box BKT (`pbp.addons.grey_box`) | **Linkage**. The noise-adjusted probability of the gray box output still goes through the bridge layer level mapping |
| Python running environment (`pbp.python_runtime`) | **Indirect dependencies**. The bridging layer is pure Python with no third-party dependencies |

---

## Usage

### Teacher side

1. Enable "Primary School Curriculum Standard BKT Bridging" in the main program "Module Panel"
2. Check the required subject plug-ins (for example, if you only teach mathematics, check only mathematics)
3. Enter student response data normally
4. After the BKT calculation is completed, the results will be automatically brought:
- Academic level of each knowledge point (five levels)
- Class snake grouping suggestions
- Subject warning prompts
- Literacy dimension score

### Developer side

The bridge layer registers the following functions under its own namespace `pbp.addons.primary_school_bridge`, which other modules can call through `registry.call`:

| Function | Purpose |
|---|---|
| `preprocess(records)` | Preprocessing answer record list |
| `validate_record(record)` | Verify the integrity of a single record |
| `assess_level(probability)` | probability → (rank, label, suggestion) |
| `get_level_thresholds()` | Get the five-level threshold table |
| `map_literacy(p, time_variance)` | Probability → 3D nutrients |
| `group_students(students, size)` | Snake grouping |
| `get_bkt_params(grade)` | Get BKT four parameters by grade |

---

## Version information

- **Current Version**: v1.1.0
- **Protocol version**: manifest schema 2.4.0
- **Published by**: PBP-OFFICIAL
- **Based on**: "Compulsory Education Curriculum Plan (2022 Edition)" Curriculum Standards for Each Subject at the Primary School Stage

---

© Polar Blue Panther · 2026 · MIT License

---

<!-- ===== 中文原文 / Original Chinese Text ===== -->

# pbp.primary_school_bridge · 小学课标 BKT 桥接外挂模组

> **Addon ID**：`pbp.primary_school_bridge`
> **版本**：v1.0.0
> **类型**：Module-Add-Ons（外挂模组，系统级桥接层）
> **适配主程序**：PBP-BKT v2.4.0 ~ v2.4.x
> **协议**：manifest schema_version 2.4.0

---

## 它是干什么的

这个模组是**小学教育场景下 BKT 系统的"翻译层"**。

主程序的 BKT 内核只做一件事：输入学生×知识点的作答记录，输出每个学生每个知识点的掌握概率（0~1）。它不知道"小学一年级"和"高中"有什么区别，不知道"数与代数"和"图形与几何"该怎么分组，也不知道 P=0.75 在小学课标里算"基本掌握"还是"良好"。

**桥接模组就是把这些"小学语境"补上的那一层。** 它不重新做 BKT 计算，而是在 BKT 结果出来之后，把冰冷的概率值翻译成小学教师看得懂的等级、话术、分组建议、预警信号。

### 一句话概括

> BKT 内核告诉你"概率是 0.72"，桥接模组告诉你"这叫'基本掌握'，建议少量巩固练习，这个学生应该分到 B 组"。

---

## 架构总览

```
主程序 BKT 内核（输出掌握概率）
        │
        ▼
┌─────────────────────────────────────────┐
│  pbp.primary_school_bridge（桥接层）    │
│                                         │
│  ① Preprocessor   作答数据预处理        │
│  ② Assessor       概率→学情等级映射     │
│  ③ LiteracyMapper 素养维度映射          │
│  ④ Grouper        蛇形混合分组          │
│  ⑤ BKTParams      按年级返回BKT四参数   │
└─────────────────────────────────────────┘
        │
        │ 桥接层提供通用接口，学科插件注入学科专属规则
        ▼
┌────────────────────────────────────────────┐
│  5 个学科插件（Assembly-Plug-Ins）         │
│                                            │
│  语文  数学  英语  科学  美术              │
│  各自提供：知识组块 / 学科评价 / 预警规则  │
└────────────────────────────────────────────┘
```

---

## 桥接层五大核心模块

### ① Preprocessor（`preprocessor.py`）——作答数据预处理

在 BKT 计算之前，先把原始作答记录洗一遍：

- **时间戳归一化**：epoch 秒转 ISO 格式
- **猜答标记**：单题作答时间 < 3 秒标记为 `suspected_guess=True`（疑似蒙的）
- **字段校验**：必须包含 `knowledge_id` 和 `correct` 两个字段，否则丢弃
- **时间排序**：按作答时间升序排列，保证 BKT 观测序列正确

### ② Assessor（`assessor.py`）——概率到等级映射

把 BKT 掌握概率映射为五档小学学情等级：

| 掌握概率 P | 等级 | 标签 | 教学建议 |
|---|---|---|---|
| P ≥ 0.90 | 已稳固掌握 | 能独立、熟练运用 | 可进入下一阶段学习 |
| 0.75 ≤ P < 0.90 | 基本掌握 | 基本理解，偶有疏漏 | 建议少量巩固练习 |
| 0.50 ≤ P < 0.75 | 正在形成 | 初步理解，需引导 | 建议针对性练习 |
| 0.25 ≤ P < 0.50 | 初步接触 | 开始建立认知 | 建议教师讲解 |
| P < 0.25 | 未建立 | 尚未建立认知 | 建议重新教学 |

这套阈值对标 2022 版义务教育新课标小学阶段的评价语境，不是简单的"及格/不及格"。

### ③ LiteracyMapper（`literacy.py`）——素养维度映射

把掌握概率和作答用时转化为三个核心素养维度：

- **知识与技能**：直接等于掌握概率 P
- **过程与方法**：由作答用时稳定性计算（用时方差越小分越高，归一化到 0~1）
- **情感态度与价值观**：桥接层留空（`None`），由各学科插件自行补充

### ④ Grouper（`grouper.py`）——蛇形混合分组

默认按 4 人一组，采用蛇形（Snake Draft）策略：

1. 学生按掌握概率从低到高排序
2. 前一半从低到高、后一半从高到低交叉排列
3. 依次切成每组 4 人

**目的**：确保每组都有高、中、低水平的学生，适合小学课堂合作学习。

### ⑤ BKTParams（`bkt_params.py`）——按年级适配 BKT 四参数

小学 1~6 年级使用不同的 BKT 四参数（P(L0) 先验掌握概率、P(T) 学习概率、P(G) 猜测概率、P(S) 失误概率）。年级越低，猜测概率越高（低年级容易蒙），先验掌握越低：

| 年级 | P(L0) | P(T) | P(G) | P(S) |
|---|---|---|---|---|
| 1 | 0.10 | 0.10 | 0.30 | 0.20 |
| 2 | 0.08 | 0.10 | 0.28 | 0.18 |
| 3 | 0.08 | 0.11 | 0.27 | 0.17 |
| 4 | 0.07 | 0.11 | 0.26 | 0.16 |
| 5 | 0.06 | 0.12 | 0.25 | 0.15 |
| 6 | 0.05 | 0.12 | 0.25 | 0.15 |

---

## 五个学科插件

桥接层本身不包含任何学科知识。每个学科是一个独立的 Assembly-Plug-Ins，必须依赖桥接层才能工作。

### 学科插件清单

| 插件 ID | 学科 | 知识组块 |
|---|---|---|
| `pbp.primary_school.chinese` | 语文 | 识字与写字、阅读、习作、口语交际、综合性学习 |
| `pbp.primary_school.math` | 数学 | 数与代数、图形与几何、统计与概率、综合与实践 |
| `pbp.primary_school.english` | 英语 | 语言知识、语言技能、情感态度、学习策略、文化意识 |
| `pbp.primary_school.science` | 科学 | 物质科学、生命科学、地球与宇宙、技术与工程 |
| `pbp.primary_school.art` | 美术 | 造型·表现、设计·应用、欣赏·评述、综合·探索 |

### 每个学科插件提供什么

每个学科插件注册四个函数到自己的命名空间：

1. **`get_knowledge_blocks`**：返回该学科的知识组块树（一级领域 → 二级知识点），对标 2022 新课标
2. **`evaluate`**：学科专属评价（调用桥接层的 `assess_level` + `map_literacy`，再叠加学科特有判断）
3. **`check_alert`**：学科专属预警规则（例如数学：应用题列式正确率 < 0.30 → "审题与建模能力需加强"）
4. **`group`**：学科专属分组策略（v1.0.0 先调用桥接层默认蛇形分组，后续版本可学科定制）

### 学科插件不能做什么

- ❌ 不能独立运行（必须加载桥接层）
- ❌ 不能自己改 BKT 四参数（由桥接层 `BKTParams` 统一管）
- ❌ 不能自己定义学情等级阈值（由桥接层 `Assessor` 统一管）
- ❌ 不能反向引用桥接层内部实现（只能通过 registry.call 调用接口）

---

## 目录结构

```
pbp.primary_school_bridge_v1.1.0/
├── manifest.json                          # 桥接层清单
├── bridge_engine/                         # 桥接层核心代码
│   ├── runner.py                          #   入口类 PrimarySchoolBridge
│   ├── preprocessor.py                    #   ① 数据预处理
│   ├── assessor.py                        #   ② 概率→等级
│   ├── literacy.py                        #   ③ 素养维度映射
│   ├── grouper.py                         #   ④ 蛇形分组
│   └── bkt_params.py                      #   ⑤ 年级BKT参数
├── standards/                             # 课标数据（5个学科）
│   ├── chinese_curriculum.json
│   ├── math_curriculum.json
│   ├── english_curriculum.json
│   ├── science_curriculum.json
│   └── art_curriculum.json
├── templates/                             # 报告/分组模板
│   ├── group_template.json
│   └── report_template.json
├── ui/                                    # 桥接层面板
│   ├── panel.html
│   └── panel.js
└── plugins/                               # 5个学科插件
    ├── pbp.primary_school.chinese_v1.1.0/
    │   ├── manifest.json
    │   ├── chinese_strategies/
    │   │   ├── runner.py                  #     学科入口
    │   │   ├── knowledge_blocks.py       #     知识组块
    │   │   ├── assessment.py              #     学科评价
    │   │   ├── alert_rules.py            #     预警规则
    │   │   └── grouping_rules.py          #     学科分组
    │   ├── data/
    │   │   └── chinese_knowledge_tree.json
    │   └── ui/
    │       ├── panel.html
    │       └── panel.js
    ├── pbp.primary_school.math_v1.1.0/    # 数学（结构同上）
    ├── pbp.primary_school.english_v1.1.0/ # 英语
    ├── pbp.primary_school.science_v1.1.0/  # 科学
    └── pbp.primary_school.art_v1.1.0/     # 美术
```

---

## 学科面板（v1.1.0 统一 UI）

v1.1.0 为五个学科插件统一了可交互面板。控制台 ModuleAddons 标签页选择「小学课标学科配置」后，
顶部下拉切换学科，动态加载该学科插件自带的 `ui/panel.html`（五学科共享同一份渲染器 `panel.js`）。

每个学科面板自上而下为五块：

1. **📚 知识组块**：一级领域 → 二级知识点（课标树，来自该学科 `get_knowledge_blocks`）。
2. **📊 学生学情等级分布（五档）**：纯前端由 BKT 结果按学生跨组块平均掌握概率分档——
   已稳固掌握 ≥0.90 / 基本掌握 ≥0.70 / 正在形成 ≥0.50 / 初步接触 ≥0.30 / 未建立 <0.30，
   人数与占比横向条形。
3. **⚠️ 学科预警规则**：来自该学科 `check_alert`（如数学「应用题列式正确率 < 0.30」）。
4. **🎯 核心素养雷达图**：对标 2022 新课标各学科素养维度（数学 3 维、语文/英语/科学/美术 4 维）；
   顶点为素养分，半透明色带为灰箱蒙特卡洛 σ 误差带（±σ）；未覆盖维度顶点落在圆心并标注「无对应组块」。
   雷达下方保留数值/置信度图例（含 σ 与高/中/低置信）。
5. **🔍 灰箱联动·素养置信度**：灰箱开启时显示模式、α、蒙特卡洛采样次数与「σ>0.10 不稳定」单元格数；
   白箱模式显示「结果与标准 BKT 一致，无置信区间数据」。

- 学科面板 CSS 仅在 `.ps-host` 作用域生效，JS 只通过 `window.PBPAddon` 调用，不操作主程序 DOM。
- 学科插件**只读**灰箱结果（`get_grey_box_confidence`），不修改 α/seed/采样次数。
- 学科切换走宿主桥接 `set_active_subject(subject)`；Eternal-Sofia 生成报告时会读取当前学科与素养评估。

面板用到的桥接/插件方法（均经注册表）：

| 方法 | 归属 | 用途 |
|---|---|---|
| `set_active_subject(subject)` / `get_active_subject()` | 桥接层 | 读取/切换当前学科 |
| `get_knowledge_blocks()` | 学科插件 | 知识组块树 |
| `check_alert(payload)` | 学科插件 | 学科预警规则 |
| `evaluate_literacy(subject, bkt_result, with_grey_box)` | 桥接层 | 核心素养维度分 + σ 置信 |
| `get_grey_box_confidence()` | 桥接层 | 灰箱状态与蒙特卡洛结果摘要 |

---

## 与其他模组的关系

| 模组 | 关系 |
|---|---|
| 主程序 BKT 内核 | **数据来源**。桥接层不计算掌握概率，只消费 BKT 输出结果 |
| Eternal-Sofia AI（`pbp.eternal_sofia`） | **联动**。AI 生成报告时可调用桥接层的等级阈值和素养话术，让报告符合小学课标语境 |
| 灰箱 BKT（`pbp.addons.grey_box`） | **联动**。灰箱输出的噪声调整后的概率仍走桥接层等级映射 |
| Python 运行环境（`pbp.python_runtime`） | **间接依赖**。桥接层是纯 Python，无第三方依赖 |

---

## 使用方式

### 教师侧

1. 在主程序"模组面板"中启用「小学课标 BKT 桥接」
2. 勾选需要的学科插件（如只教数学就只勾数学）
3. 正常录入学生作答数据
4. BKT 计算完成后，结果会自动带上：
   - 每个知识点的学情等级（五档）
   - 班级蛇形分组建议
   - 学科预警提示
   - 素养维度评分

### 开发者侧

桥接层在自己的命名空间 `pbp.addons.primary_school_bridge` 下注册了以下函数，其他模组可通过 `registry.call` 调用：

| 函数 | 用途 |
|---|---|
| `preprocess(records)` | 预处理作答记录列表 |
| `validate_record(record)` | 校验单条记录完整性 |
| `assess_level(probability)` | 概率 → (等级, 标签, 建议) |
| `get_level_thresholds()` | 获取五档阈值表 |
| `map_literacy(p, time_variance)` | 概率 → 三维素养分 |
| `group_students(students, size)` | 蛇形分组 |
| `get_bkt_params(grade)` | 按年级取 BKT 四参数 |

---

## 版本信息

- **当前版本**：v1.1.0
- **协议版本**：manifest schema 2.4.0
- **发布方**：PBP-OFFICIAL
- **依据**：《义务教育课程方案（2022 年版）》小学阶段各学科课程标准

---

© Polar Blue Panther · 2026 · MIT License
