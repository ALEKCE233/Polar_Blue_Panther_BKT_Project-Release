# PolarBluePanther_BKT Teacher Manual

> **Bilingual edition / 双语版本**：本文件英文译文在前、中文原文在后；译文为机器辅助参考译文，若与中文原文有歧义，以中文原文为准。
> The English translation appears first, followed by the original Chinese text. The translation is machine-assisted for reference; the Chinese original prevails.


> **Applicable version**: v2.4.2 (the official release package comes with exe + official module by default; BKT kernel is independent, student ID is editable, maximum 1024 students)
> **Reader**: Primary school teachers/educational researchers (no need to be able to program)
> **Document Positioning**: Quick Start Training Manual. Explain clearly "what it is, what it can do, and how to use it" in plain English, and explain any proper nouns that cannot be avoided.
> **Supporting Documents**: "PBP_BKT User Use and Maintenance Manual" (a professional manual for maintainers, read it when you want to see the details of the principles or encounter problems and want to troubleshoot yourself).

---

## v2.2.0 Get started quickly (a must-see for new users)

**Good news: starting from v2.2.0, you can use it directly after getting the compressed package and decompressing it, no need to install Python! **

The official release package already comes with three things:
1. **`PolarBluePanther_BKT.exe`** - Double-click this icon to start the program (in the bkt_app directory after decompressing the compressed package)
2. **`bkt_app\` folder** - the main file of the program, don’t worry about it
3. **`PBP_Python_module_addon_v0.0.2\` folder** - built-in portable Python environment, allowing you to run it on a computer without Python installed (also don’t worry about it)

**Startup steps**:
1. Unzip the compressed package to any location (such as desktop)
2. Enter the `bkt_app` folder and double-click **`PolarBluePanther_BKT.exe`**
3. Wait a few seconds, a black window will pop up automatically (don’t close it!), and then the browser will automatically open the program interface
4. The user license agreement will be displayed when you open it for the first time. After the 10-second countdown ends, check "I have fully read and agree to all the above terms" and click "Enter the system"
5. Get started!

**Close program**: Just close the black window, or close the browser tab.

> 💡 **Tips**: If there is no response after double-clicking the exe, it may be that there is already a PBP_BKT running on the computer (for example, it was not closed last time). Close all black windows and try again.

---

## 1. Welcome!

### 1.1 What is this?

**Polar Blue Panther BKT** [Chinese full name: "Polar Blue Panther" Bayesian Knowledge Tracking System] (referred to as PBP_BKT) is a **small tool** installed on your own computer to help you answer a question:

> **"After this period of practice, has each student mastered it? To what extent? Which students need to focus on?"**

What it does is: you fill in each student's **answer record** (right or wrong), and it uses a set of methods commonly used in the education research community - **Bayesian Knowledge Tracking (BKT)** - to calculate the **probability** that each student "has mastered this knowledge point" (a number between 0 and 1, the closer it is to 1, the more certain he has learned it), and then:

- Use **Text Report** to list each student's mastery status, class average, and group comparison;
- Use **color charts** to draw intuitive results, which can be exported as pictures and put into **papers or report PPT**;
- Automatically mark **students who need early warning** (red, orange, yellow) to facilitate you to provide differentiated tutoring.

**An analogy**: It's like giving a "knowledge physical examination" to the whole class. BKT is the physical examination instrument. The report sheet lists each person's indicators and helps you circle those who need to be reviewed.

### 1.2 Who is suitable for it?

| Crowd | How to use |
|---|---|
| **Primary school teacher** | Enter class answer data → See which students/knowledge points are in the warning range → Provide differentiated tutoring |
| **Education Researcher** | Use BKT to do knowledge tracking experiments → Export vector charts and data tables → Put them into papers |

### 1.3 What do I need to prepare?

- A **Windows computer** (Win10/Win11 will work)
- Install **Python 3.12** and two widgets (flask, numpy) on the computer - you can ask the school information technology teacher to help install this part, or follow the steps in Chapter 6 of this article
- A browser (Edge or Chrome will do)
- **No Internet connection required** - it runs entirely on your computer and can be used even when disconnected from the Internet

---

## 2. User License Agreement (must read)

### 2.1 Speak clearly in one sentence

This tool is **free** for everyone to use, but there are a few "rules of use":

1. **Cannot be sold for money**: The core part of this tool is only allowed to be used for **non-commercial** purposes - classroom teaching, academic research, and project demonstrations are all fine; but it cannot be used for paid services, selling courses, or commercial deployment.
2. **Retain the author's signature**: No matter how you modify or redistribute it, you cannot remove the copyright and author logo on the interface.
3. **After modification, "share the same version"**: If you make modifications based on its core parts and then release it, the modified version must also be released under the same open source license.
4. **The tool is not "packaged"**: It is a scientific research prototype. The author does not guarantee its absolute stability and reliability. The user shall bear the risk of its use.
5. **Third-party components**: It uses several open source libraries (pyBKT, Werkzeug, D3.js). The copyrights of these libraries belong to their respective authors.

> The full text of the agreement will pop up when you first open the program and can also be seen in the next section. Check **"I have fully read and agree to all the above terms"** to enter the program.

### 2.2 Full text of the complete agreement (v1.3.3)

> In the program pop-up window, **Chinese and English are displayed side by side** (one Chinese, one English, no need to switch languages); each item is numbered only once (1. 2. 3. ...), and the protocol link is divided into two lines. For the convenience of reading, Chinese and English are typed separately below. The content is exactly the same as in the program.

**Chinese version**

> **User License Agreement**
> **Polar Blue Panther BKT Knowledge Tracking Console**
> This system is an education and scientific research prototype system.
>
> **Layered Open Source Authorization Instructions**
>
> 1. **CC BY-NC-SA 4.0 (Attribution - Non-Commercial - Share Alike)** The following core modules, visual resources and brand materials adopt the CC BY-NC-SA 4.0 agreement: BKT core computing logic, state management, configuration IO verification, Flask main scheduling, front-end page skeleton, front-end interaction logic, D3 vector visualization engine, vector export module, bilingual copywriting, project LOGO, icons and document illustrations.
> 2. **MIT Protocol** The following auxiliary tool codes adopt the MIT protocol: system resource monitoring, code self-inspection module, startup pre-inspection service, interfaceless launcher, packaged build script, and offline static bottom page. This part can be freely used, modified, and distributed (including for non-malicious commercial purposes), provided that the original copyright notice is retained.
> 3. **Third Party Dependency Statement** This system relies on open source libraries to run: pyBKT (MIT), Werkzeug (BSD-3-Clause), D3.js (ISC). This project only calls third-party libraries through API, and does not embed or tamper with third-party source code. The copyright of third-party components belongs to their original authors.
>
> **Terms of Use**
>
> 1. **Scope of use** All core modules under the CC BY-NC-SA 4.0 agreement are strictly prohibited for commercial use and can only be used for non-commercial education and teaching, academic research and project demonstrations. Paid services, commercial deployment, commercial course sales, and profitable secondary distribution are prohibited. For commercial authorization, please contact the original author via GitHub (https://github.com/ALEKCE233) or Bilibili (https://space.bilibili.com/393433555).
> 2. **Obligation to retain signature** Any secondary use, modification, or distribution (source code or compiled EXE) shall not remove, obscure, or tamper with the signature and copyright mark of the original author of this project. Derivative works must be prominently credited as originating from this Project.
> 3. **Share Alike Terms** If you modify, reconstruct, re-develop and distribute derivative works based on the core modules of the CC BY-NC-SA agreement, the derivative works must be released under the CC BY-NC-SA 4.0 agreement and comply with the same non-commercial, signature, and sharing restrictions.
> 4. **Disclaimer** This system is a scientific research prototype and does not guarantee stability, versatility and business reliability. Users bear all risks of use and the author is not responsible for any direct or indirect losses.
>
> **Protocol Link**
> - CC BY-NC-SA 4.0：https://creativecommons.org/licenses/by-nc-sa/4.0/
> - MIT License：https://opensource.org/licenses/MIT

**English Version**

> **End User License Agreement**
> **Polar Blue Panther BKT Knowledge Tracing Console**
> This system is an educational research prototype.
>
> **Multi-License Declaration**
> 1. **CC BY-NC-SA 4.0**　The following core modules, visual assets and brand materials are licensed under CC BY-NC-SA 4.0: BKT core calculation logic, state management, configuration I/O validation, Flask main dispatcher, frontend page skeleton, frontend interaction logic, D3 vector visualization engine, vector export module, bilingual text, project logo, icons and documentation illustrations.
> 2. **MIT License**　The following auxiliary utility code is licensed under MIT License: system resource monitor, code self-check module, startup pre-check service, headless launcher, build scripts and offline fallback static page. This part may be freely used, modified and distributed (including non-malicious commercial use), provided that original copyright notice is retained.
> 3. **Third-Party Dependencies**　This system runs based on open-source libraries: pyBKT (MIT), Werkzeug (BSD-3-Clause), D3.js (ISC). This project calls third-party libraries via API only. No third-party source code is embedded or modified. Copyright of third-party components belongs to their respective authors.
>
> **Terms of Use**
> 1. **Scope of Use**　All core modules under CC BY-NC-SA 4.0 are strictly non-commercial. They are free only for non-commercial education, academic research and research demonstration. Any paid service, commercial deployment, commercial course sale or profitable redistribution is prohibited. Commercial license can be obtained by contacting the original author via GitHub (https://github.com/ALEKCE233) or Bilibili (https://space.bilibili.com/393433555).
> 2. **Attribution Requirement**　For any reuse, modification or redistribution (source code or compiled EXE), the original project author attribution and copyright marks must not be removed, obscured or altered. Derivative works must clearly state the origin from this project.
> 3. **ShareAlike Clause**　If you modify, refactor or further develop and distribute derivative works based on the CC BY-NC-SA licensed core modules, such derivative works must be released under CC BY-NC-SA 4.0, subject to the same non-commercial, attribution and share-alike obligations.
> 4. **Disclaimer**　This system is a research prototype. No warranty for stability, generality or operational reliability is provided. The user bears all risks arising from use. The author shall not be liable for any direct or indirect losses.
>
> **License Links**
> - CC BY-NC-SA 4.0: https://creativecommons.org/licenses/by-nc-sa/4.0/
> - MIT License: https://opensource.org/licenses/MIT

**Tick box (bilingual, side by side)**:

> I have fully read and agree to all terms above.
> I have fully read and agree to all the above terms.

---

## 3. Quick start (5 steps to get started)

```mermaid
flowchart LR
    A[第1步 双击 run.bat] --> B[第2步 自检窗口点确定]
    B --> C[第3步 阅读协议勾选同意]
    C --> D[第4步 浏览器自动打开主界面]
    D --> E[第5步 录入数据点运行 BKT]
    E --> F[看结果/看图/导出]
```

| Steps | What to do | What to see |
|---|---|---|
| 1 | Double-click **`run.bat`** in the program folder | The "Program Self-Test" window will pop up first |
| 2 | After the self-check window displays the green "Your Python and required libraries meet the program requirements", click **OK** (or wait for the 60-second countdown to end) | The browser opens automatically |
| 3 | The **User License Agreement** (Chinese and English side by side) will pop up when you use it for the first time. Wait for 10 seconds and then check the box to agree. Click **Enter the system** | Enter the main interface |
| 4 | On the left side of the main interface is the "Control Panel" and on the right side are two tabs | See the left panel |
| 5 | Click **▶ on the left to run BKT** | Text reports and charts will appear on the right |

> **Tip**: Close the program = close that black command line window (or "Stop Service" on the launcher). Next time, double-click `PolarBluePanther_BKT.exe` (recommended) or `bkt_app\run.bat` in the `bkt_app` directory to reopen it. The data has two layers of insurance: ① Automatic snapshot (a pop-up window will ask you if you want to restore when you restart after abnormal exit, see Chapter 9); ② Manually exported configuration table file (from v1.3.1, the **system save window** will pop up when exported, you can choose the location and file name, long-term archiving, recommended).

---

## 4. Get to know the interface (understand it in one minute)

When the program opens, there is a page with left and right columns:

```
┌──────────────────────────────────────────────┬────────────────────────────────────┐
│  ★ 左侧：控制台（在这里输入和设置）          │     右侧：结果区（两个标签页）     │
│                                              │                                    │
│  学生数量  [−10][−1] 80 [+1][+10]            │[FakeShellOutput] [VectorGraphics]  │
│  学号范围 S01 ~ S80                          │    ┌──────────────────────────┐    │
│                                              │    │ 标签1: FakeShellOutput   │    │
│  追踪模块（组块）                            │    │ 文字报告（像黑色终端）   │    │
│   [⟳] [+ 新增模块]                           │    └──────────────────────────┘    │
│   · 模块1 导体识别 项数 8  四参数…           │                                    │
│   · 模块2 电路连通 项数 8                    │    [VectorGraphics 标签页]         │
│                                              │     ┌──────────────────────────┐   │
│  个人统计 ☑ 加权平均 权重…                  │     │ 资源监视（电脑状态）     │   │
│  编组统计 ☑ 添加编组…                       │     ├──────────────────────────┤   │
│  矢量图表 [+ 新建矢量图表]…                  │     │ 你的图表在这里           │   │
│  预警设置 ☑ 启用 黄/橙/红阈值…               │    └──────────────────────────┘   │
│                                              │                                    │
│  [▶ 运行 BKT] [⤓ 导出CSV] [⤒ 导出图表]        │                                    │
│  [↺ 重置]                                    │                                    │
│  配置表 [⤒ 导出] [⤓ 导入]                     │                                    │
└──────────────────────────────────────────────┴────────────────────────────────────┘
```

### Left panel (top to bottom)

> Starting from v2.3.0, below the "Snapshot Cache" is a **"Module Management" area** (the one discussed in the previous section): 🟩 The first one is the system operating environment (the check box is gray, cannot be clicked, don't worry); 🟢 The first one is the function that can be turned on and off (the check box can be clicked). There is usually a "🔍 Environment Self-Check" button next to it - click it when the computer environment is not right, and it will tell you how to deal with it. Normally you don't need to touch it, the default is enough.

| Area | What’s the use | How to use |
|---|---|---|
| **Number of students** | Set the class size | Click the −/+ button, or enter the number directly (1~500 students) |
| **Tracking Module (Block)** | Define the knowledge points to be tracked | Click "+ New Module" to add knowledge points; for each module, fill in the name, number of questions, each student's right or wrong, and four parameters |
| **Personal statistics** | See the average mastery of each student | If checked and run, the average of each group of each student will be output in the report |
| **Group Statistics** | Compare by group (such as group A/B) | Check + "+ Add Group" to group students into groups |
| **Vector chart** | Generate charts (bar charts, line charts, etc.) | "+ New vector chart" → Select type/data source → Go to the right to view the chart after running |
| **Alert Settings** | Mark students who need attention | Check "Enable Alert" and adjust the yellow/orange/red score line |
| **Run Area** | Get results with one click | "▶ Run BKT" to output the report; "⤓ Export CSV" to save the score table; "⤒ Export Chart" to save the graph; "↺ Reset" to restore the default |

> Starting from **v2.1.0, there are several more prompts at startup, all of which are "Protect your data". Don't panic when you see them: **
> - **Startup self-test page (blue card)**: Appears first after opening the program to check the computer environment. Now the **checking is more relaxed** - if the Python version is wrong, it will only remind you and not stop you (just click "OK" to continue); the countdown is up to **300 seconds**, if you can't wait, click "OK (××)" to proceed directly.
> - **Plug-in module identification card**: The detected modules (expansion packs) will be listed in the middle of the self-test page. Those marked **⭐Official** are official and genuine, while those marked **🌐Unofficial** are third-party self-made products - both do not affect basic use, they are just identity marks.
> - **"Another console is running" prompt**: If this is prompted, it means that **a page of this program is already open** (or another program is running). Close the old one first and then open the new one. The program will help you prevent repeated opening and prevent data conflicts.
> - **Safe mode prompt after crash**: If the last time the program exited abnormally (such as power outage, forced shutdown), a prompt will pop up asking you if you want to restore the last data when you open it again. If the official expansion package is recognized, it will additionally display "🛡️ Safe mode enabled" - ignore it, just follow the prompts and select "Restore recent snapshot" or "Ignore".

---| **Configuration table** | Save/restore all your settings and data | "⤒ Export configuration table" (drop-down selection JSON new version / CSV old version) will pop up the **system save window**, you can choose the location and change the file name (only json/csv); the file is automatically archived to the `exports` folder of the program (there is no export file list in the interface since v1.3.2); next time you open "⤓ Import Configuration Table"Restore |

### Two tabs on the right

| tag | what it is | what to watch |
|---|---|---|
| **FakeShellOutput** [Chinese full name: Simulation terminal output panel] | That is, the text report area (like a black terminal) | Fitting parameters of each module, number of EM iterations, class average, individual/group statistics, early warning list |
| **VectorGraphics** [Chinese full name: Vector Chart Comprehensive Panel] | That is the chart area (there is also a "Resource Monitoring" small panel at the top) | Your new chart; Resource Monitoring displays the computer CPU/memory usage (only displayed on this machine and will not be saved) |

> **FakeShellOutput** The name looks scary, and it is easy for people to mistake it for false output. In fact, it is a "text output window of the program running results" - just like the hacker terminal seen in the movie, with lines of text. It prints the calculation results clearly.

---

## 4. Supplement, how to use the official module (v2.4.2 update)

> This section talks about the official function modules that you can see and click on the interface. You don’t need to memorize them all, just translate whichever one you use. All modules are **extra functions**. If not installed or checked, the main functions of BKT can still be used.

### 1. Understand two places first (30 seconds)

- **The "📦 Module Management" card on the left**: controls whether "this function is turned on or not". There is a small mark in front of each line:
- **🟩 Base**: The system’s own operating environment (equivalent to a mobile phone operating system). **It is always on and the check box is gray and does not move**. Don’t worry about it.
- **🟢Extensions**: Functions that you can turn on and off by yourself (equivalent to a mobile app), just tick if you want to use it. There is a "Collapse All/Open All" button on the top of the card to fold the module card.
- **The "ModuleAddons" tab on the right**: This is where **the module function is really used**. On the right side of the main interface, you can see tabs such as FakeShellOutput and VectorGraphics. Click **ModuleAddons** and there will be a **drop-down menu** that lists all "opened and with operation interface" modules; whose workbench is displayed below whoever is selected.

> Tips: The module is divided into two layers - **Addon (large module)** and **Plugin (subject/model small plug-in)** below it. You don't need to remember this difference, just know that "elementary school subject" is to select the subject in the large module, and "AI model" is to select the model in the large module.

### 2. One sentence for each official module + how to use it

**① Primary school curriculum standard subject bridging (Subject Console)** - Let the results "speak like primary school teachers"
- What it does: BKT gives a cold probability (such as 0.72), which translates into five levels (solid mastery/basic mastery/forming/initial contact/not established), core literacy assessments and mixed grouping suggestions for the classroom.
- How to use: Select "Primary School Curriculum Standards·Subject Configuration" in ModuleAddons → Use **check cards** to check the subjects you want to track (Chinese, mathematics, English, science, art, and interdisciplinary **STEAM/STEM**); **Only subjects with corresponding subject plug-ins will appear**. After selecting, view the grade distribution and literacy dimensions of the subject. The selected subject card will have a blue highlighted border.

**②Panther-Paw Collection Station (Answer Sheet)** - "Paper Collecting" Channel for Weekly and Monthly Tests
- What to do: Generate answer sheets, print them, collect them and then quickly enter 0/1. It can also connect to objective question scanning (OMR) and school marking sheets in Excel.
- How to use (four pieces, from top to bottom):
1. **Student Roster**: Clicking "Add Student Row" will **automatically extend the student number** (S09→S10); the student number can be changed directly or "generated according to quantity".
2. **Answer Sheet Template**: Click "Edit Answer Sheet Template (independent window)" and select the question type in the independent window - **Multiple Choice** (single/multiple/indefinite items, number of options can be set), **Fill in the blanks** (the length of the horizontal line is adjustable), **True or False** (√ / Edit and click "Generate/Print Answer Sheet".
3. **Manual input grid**: After getting back the paper, click on the grid (empty → 1 true → 0 wrong), **Subjective questions grid cannot be clicked** (leave this type to the teacher for marking).
4. **Normalized Preview and Export**: Export to a file that can be read by the main program. Return to the main interface and use "Import Configuration Table".
- There is a QR code of the student's student number (including student number, subject, and time) in a fixed position on the answer sheet, which will be automatically aligned to the corresponding block when scanned.

**③Eye-Of-Sleuth Detective's Eye (AI Photography and Grading)** - Take pictures of "corrected papers" for automatic recognition
- What to do: Use the AI visual model to identify **the test paper that the teacher has marked with a red check/red cross**, suitable for daily classes, lower grades and subjective test marks; **It is recommended to use the above Panther-Paw answer sheet (faster and more accurate) for objective questions in the official college entrance examination**.
- How to use (by card number):
1. **① Select model → Load visual model**: Select the visual model (such as Qwen3-VL) in the drop-down list and click "Load" (you have to wait about 1 minute for the first time); when finished, you can click "Unload Model" to release memory.
2. **② Quiz configuration**: Fill in the question number to be identified (such as Q1, Q2), if not filled in, there is no limit.
3. **③ Upload roll photos**: Multiple selections available, automatically compressed. There is a **thumbnail** under each photo, and the **✕ in the upper right corner can be deleted** individually; "Clear All" will **pop up a confirmation box** (to prevent accidental deletion).
4. **④ Background batch recognition**: Click "Start Recognition" to switch to other tabs and the recognition will run in the background.
5. **⑤ Preview error correction**: low-confidence grids are marked in red, and **point grids can be modified cyclically between 0/1/space**.
6. **⑥ Task output / ⑦ Original output of the model**: Pictures that fail to be recognized will have the reason stated; **If you upload textbooks, PPT, and question screenshots (not corrected papers), it will clearly prompt "No answer sheets/marks of corrections detected" and will not give random grades**; if you want to see what the AI originally said, you can expand "View model original output" (there is an AI-generated warning, which is for reference only and cannot be directly used as an evaluation basis).
7. Finally, click "Confirm and Export BKT Record" to generate JSON/CSV.

**④ Eternal-Sofia AI Assistant** ——Write data into a report in the teacher’s voice
- What to do: **Completely offline** (student data is not exported from the computer) to polish BKT results into class overview/single student comments; it can also import Word/Excel/PPT to extract lists, and export Word reports/Excel probability tables/PPT reports.
- How to use: First check the Python it detects in "⓿ Runtime Environment" (use this machine if it is compatible with it. If there is no portable Python that comes with the system, it will automatically use the portable Python that comes with the system. If neither is available, the AI function will be locked); select a text model in "② Model Switching" and "Load"; if GPU acceleration is required, check ⚡ (no N card will automatically gray lock or fall back to the CPU); click "Generate Report".
- **💡 Think button**: For models that support thinking, you can click the "Think" switch to expand and see the internal reasoning of the model (only for debugging, not conclusions); for models that do not support thinking, the button is gray.
- Red line: It uses a small model of 1.7B–2B. The level and weak list are calculated by deterministic rules (not compiled by AI). AI is only responsible for writing words fluently; once it says something that is not in the data (such as evaluation attitude, intelligence), the system will automatically intercept it and replace it with a template conclusion.

**⑤ Three-dimensional chart table (Chart3D)** - three-dimensional diagram for thesis
- What to do: Draw the latest results as three-dimensional scatter points / three-dimensional columns / master the evolution surface.
- How to use: ModuleAddons, select "3D Chart Table" → Select the graph type, drag and rotate, scroll wheel zoom, hover to see the value → Export **HTML (interactive vector, double-click to open, can rotate) / SVG (true vector, unlimited scaling of the paper) / PNG (high definition) / JSON (data matrix) **. Pure front-end, does not rely on Python.

**⑥ Merit-Funnel** - Used when one question does not test all knowledge points
- What to do: In reality, a question often only tests part of the knowledge points. It allows you to split the questions according to "**Big questions → Dimensions**" ((1)(2) of the subjective questions are considered "dimensions", only one knowledge block is attached to each dimension, and a big question can have up to 256 dimensions) to avoid mistakenly filling in 0 for "not tested" knowledge points.
- How to use: Click "Import Master Script" to read the current structure → "Add Topic/Dimension" and specify the blocks for each dimension → Select "Append" (keep existing data) or "Overwrite" (clear and rebuild, will confirm twice) → click "⤒ One-click import BKT", the corresponding blocks and items will appear in the master, and then record 0/1 normally.

**⑦ Gray-Box** - for scientific research, ordinary teachers can ignore it
- What to do: Without changing the BKT algorithm, add controlled random noise (using α slider and random seeds) to the data/parameters/results, and run Monte Carlo to see if the results are stable. **Use only when doing research, writing papers and doing robustness analysis**; please keep it in the "white box" for daily academic analysis.

### 3. Three worry-saving suggestions from teachers

1. **Daily Class**: Just use the main program + primary school subject bridging; 🟩 Just keep the base and AI model as default when not in use.
2. **Formal exam**: Priority is given to Panther-Paw answer sheets; **Practice in class and take corrected papers** before using the detective eye.
3. **Writing papers/making drawings**: The three-dimensional chart table produces drawings, the AI assistant produces reports, the Excellent Funnel handles questions that "do not test all knowledge points", and the gray box does robustness analysis.

> ⚠️ All AI-generated text (reports, recognition results) are **for reference only**. For formal evaluation, please refer to the data after previewing and error correction; for conclusions involving students, please ask the teacher for final confirmation.

---

## 5. BKT Small Classroom (explanation of proper nouns)

This part uses vernacular to explain the professional words you will see on the interface. You don’t need to memorize them. If you don’t recognize them, just come back and look them up**.

| Noun | Vernacular explanation |
|---|---|
| **BKT (Bayesian Knowledge Tracking)** | An educational research method: based on a student's past records of right and wrong, mathematical methods are used to infer whether he "has mastered" a certain knowledge point now. It is equivalent to a "physical examination" of students' mastery. |
| **Block (Module)** | A knowledge point to be tested on students (such as "Conductor Identification"). Each block is calculated independently without interfering with each other. |
| **0/1 Answer data** | The result of each question for each student: **1 = correct answer, 0 = incorrect answer**. This is the only "ingredient" for BKT. |
| **Probability of mastery (P)** | A number between 0 and 1, indicating "the possibility of this student mastering this knowledge point". **The closer it is to 1, the more likely it is to learn**. Above 0.80 is generally considered "excellent". |
| **PL0 (Initial Mastery Probability)** | Before doing the question, assume that the student has a high probability of mastering it. Default 0.30. |
| **Pt (Learning Probability)** | The probability that a student "learns" each time a question is completed. Default 0.15. |
| **Pg (guess rate)** | Students who don't know the probability of getting the answer right by guessing. Default 0.20. |
| **Ps (Error Rate)** | The probability of a student's careless answer that has been mastered. Default 0.10. |
| **EM Fitting** | The program automatically "learns" the most reasonable values of these four parameters from your data (can be understood as automatic parameter adjustment). If you check "Freeze Parameters", it will not be automatically adjusted and the value you fill in will be used directly. |
| **Individual Statistics** | Mastery averages for each student and group. |
| **Group statistics** | Divide students into groups (such as group A, group B), and compare the average and variance (the size of the difference within the group) within the group. |
| **Weight** | When calculating the average, what proportion each knowledge point accounts for. The default is 1 (treat all equally). |
| **Early Warning List** | A list of students whose mastery probability is lower than the score line, divided into three levels: yellow, orange, and red. Red is the most dangerous and needs the most attention. |
| **Vector graphics** | A picture format that is not blurry no matter how many times it is magnified, and each element in the picture (lines, columns, text) can be edited independently - **Preferred for publishing papers**. |
| **JSON** | A plain text "data archive" format used to save your configuration. You can open it with notepad. |

> **It is enough to master the default values ​​of these four parameters at one time**: PL0=0.30, Pt=0.15, Pg=0.20, Ps=0.10. If you don’t understand the meaning of the parameters, just keep the default values ​​and run directly. The program will automatically adjust it for you through EM.

> ### ⚠️ Special note (fixed in v2.4.1): The student made “all mistakes” but was shown as passing. What’s going on?
>
> In earlier versions, if a student **failed to answer any question correctly** on a certain knowledge point (block), the program may incorrectly calculate the result as "good mastery (good)" when "automatically adjusting parameters (the EM fitting mentioned above)". This is a known mathematical problem with methods such as BKT under extreme data such as all right or all wrong: there is no "contrast between right and wrong" in the data, and the program cannot distinguish between "the student really doesn't know it" or "the student knows it but makes careless mistakes every time".
>
> v2.4.1 has been fixed: ① A more reasonable upper limit has been set for the "guess rate and error rate" (according to common practice in educational research, the probability of a careless answer by a person who has mastered it is generally no more than 10%); ② Once a block is found to be **all right or all wrong**, the program will no longer automatically adjust parameters, directly use the default parameters to calculate, and give an **orange prompt** in the text report below.
>
> Performance after repair: **All wrong → about 0.025 (failure), all right → 1.0 (excellent), some right and some wrong → normal calculation**.
>
> Small suggestion: When there is only a single student, few samples, or you do not want the program to automatically change parameters, check "**Freeze Parameters**" on the interface, and the program will calculate strictly according to the parameters you fill in.

---

## 6. Data entry (fill in the class data)

### 6.1 Set the number of students

"Number of students" in the first block on the left: click `+1`/`+10` or `−1`/`−10` to adjust the number of students. The student number range (S01 ~ S80) will be displayed below. After the number of students changes, the module table will automatically add/delete student rows.

### 6.2 New knowledge module (block)

1. Click "**+Add Module**";
2. Give the module a name (such as "Conductor Identification") and set the **number of items** (there are several questions for this knowledge point, the default is 8);
3. Fill in the correct or incorrect answers for each student in the form: **click on the grid** to switch 0 / 1 (1=correct answer, 0=wrong answer);
4. Each module has four independent parameters (PL0/Pt/Pg/Ps). If you don’t understand, just keep the default.

### 6.3 Erase and one-click erase

- Grids can be **erased** (meaning "this student did not do this question"): The erased grid is calculated as 0, but it will not really become 0 - you can still recognize it as "empty and not done" when you import the configuration next time.
- If you want to clear all data of a module: click the erase button of the module, and a second confirmation will pop up. **Execute only after confirmation**.

### 6.4 Set statistics and grouping (optional)

- **Personal Statistics**: Check "Normal/Weighted Average" to adjust the weight of each module;
- **Group Statistics**: Check to enable → "+ Add Group" → Name the group (such as "First Group") → Check the students in the group → You can set the weight for each module in the group.

### 6.5 Set up the chart (optional)

"Vector Chart" card on the left: Click "**+ New Vector Chart**" and select:

| Setting items | Description |
|---|---|
| Chart type | **Line chart** (one curve for each student, see changes in mastery)/ **Bar chart** (see each student's final mastery)/ **Student sorting bar chart** (sort by probability, see who is higher and who is lower at a glance)/ **Fan chart** (distributed according to four levels) |
| Data module | Which knowledge point should be drawn on the chart |
| Data source | All students / individual students / a certain group |
| Pass line | Draw a reference line on the picture for easy comparison |
| Sort | Sort by student number or probability |
| Level settings | The boundary between the four levels of the sector chart (default 0.80/0.60/0.40), you can check "Follow warning settings" |

### 6.6 Set alerts (optional but recommended)

Check "**Enable Alert**" and adjust the three score lines (default: yellow 0.75, orange 0.65, red 0.55):

- P ≥ 0.75: normal
- 0.65 ≤ P < 0.75: Yellow warning
- 0.55 ≤ P < 0.65: Orange warning
- P < 0.55: red warning

After running, the **alert list** will be printed at the end of the report (red has the highest priority), and the students who triggered the alert in the score sheet will be color-coded in the entire row, making it easier for you to find the key objects of attention at a glance.

---

## 7. Run and see the results

### 7.1 Run

Click **▶ on the left to run BKT**. The program will:

1. Automatically use EM to fit the best parameters of each module (unless "Freeze parameters" is checked);
**⚠️Warning: Use "freeze parameters" with caution. "Freeze parameters" will make the model seem to run very fast, but it will "overestimate the student's level", and there is a risk of misjudgment of "children who are just passing/good borderline as having fully learned"⚠️**
2. Calculate the mastery probability of each student;
3. Calculate individual/group statistics;
4. Generate an early warning list.

### 7.2 View text report (FakeShellOutput tab)

After running, it will automatically switch to the text report, and you will see:

- Program readiness prompts and default loading information;
- Initial parameters of each module → parameters after fitting, number of EM iterations;
- The average mastery probability of the whole class;
- Personal statistics (average per person and block + weighted average);
- Group statistics (weighted average, variance, standard deviation of each group);
- **Early Warning List** (sorted by degree of danger, full row color-coded).

### 7.3 View charts (VectorGraphics tab)

Click on the **VectorGraphics** label on the right:

- The top is the **Resource Monitoring** small panel (displays the operating system, processor, memory usage, etc. - **only displayed on this machine, will not be saved or exported**, you can rest assured);
- Below is your chart. **Click the column/sector** in the chart, and a small permanent window will pop up to display the detailed list of this group of students (from high to low according to the probability of mastering), and then click on the blank space to close it - this function is especially easy to use on the **touch screen** and is suitable for checking item by item during class.

### 7.4 Check computer status (resource monitoring)

The resource monitoring panel at the top of the chart page shows: operating system, Python version, processor, memory, graphics card, CPU/memory usage. **Note**: The nuclear display (integrated graphics card) may display "Acquisition not supported". This is normal and not an error.

---

## 8. Export charts and data (the key to making paper illustrations)

### 8.1 Export chart (PNG/SVG/PDF)

1. Make sure the chart has been rendered (run BKT first, and the VectorGraphics page has a chart);
2. Click "**⤒ Export Chart**" on the left;
3. A selection window pops up: check the chart to be exported, select the format, and click OK;
4. How to choose among the three formats:

| Format | Suitable for the scene | Description |
|---|---|---|
| **PNG** | Paste Word / PPT | 2x resolution bitmap, clear |
| **SVG** | **Publish paper / Secondary editing with Illustrator** | True vector: lines, columns, and text can be edited independently, and they will not be blurred when enlarged |
| **PDF** | Paper illustration | True vector; **Note: PDF does not support Chinese yet** (Chinese will be automatically replaced with English tags, this is a known limitation), if you want Chinese, please use SVG |

> Little knowledge: The difference between **vector images (SVG/PDF)** and **bitmaps (PNG)** - bitmap photos are blurry when enlarged; vector image "graphic instructions" are clear no matter how many times they are enlarged, and each element can be changed. Paper journals generally prefer vector graphics.

### 8.2 Export rating table (CSV)

Click "**⤓ Export CSV**" → Download the rating table (including the probability and grade of each student), open it with Excel and it will not be garbled. You can put it into the transcript or do statistical analysis.

---

## 9. Save and restore (continue from breakpoint)

**Good news: starting from v1.3.0, the program will automatically help you "leave the bottom", so you don't have to worry about accidentally shutting it down. **

1. **Automatic snapshot (no manual operation required)**: Every time you change data or run BKT, the program will automatically save a "snapshot" of the current scene (automatic saving, 300 milliseconds anti-shake, no lag). Close the program/open it again after powering off. If you find that the last time it was **abnormal exit** (such as power outage, forced end), a window will pop up asking you if you want to **restore the most recent snapshot** - click "Restore most recent snapshot" to retrieve it.
2. **Manual export (long-term archiving, recommended)**: Click "**⤒ Export Configuration Table**" in the "Configuration Table" area on the left (the format drop-down menu can be **JSON new version** or **CSV old version**, the default JSON is more stable) → The program will pop up the **System Save Window** (from v1.3.1), you can choose the save location, or you can change the file name (the format can only be json or csv to prevent errors) → After saving, the file is automatically archived to the `exports` folder of the program (since v1.3.2, the interface no longer displays the export file list, and the archived file is in the `exports` folder of the program directory);
3. **Open next time** → Click "**⤓ Import Configuration Table**" → Select that file → Everything will be restored to the original.
4. **Snapshot cache area** (directly below the configuration table, separated by dotted lines): You can **save snapshots immediately**, **preview** the summary of a certain snapshot, **select any backup to restore**, or **clear the cache** (clicking clear will pop up a confirmation box, and **click "Confirm" to actually clear**, click "Cancel" or click the pop-up window area will not move - v1.3.1 fixed the "confirmed but not cleared" problem). There are two buttons **"⇅ Expand All" and "⇵ Collapse All"** above the list (starting from v1.3.2, replacing the previous small buttons for each snapshot): click "**Collapse All**" to **hide all snapshot entries** (names, labels, and icons are not displayed), click "**Expand All**" to restore all display (from v1.3.3 onwards, the entire snapshot is collapsed, not just the operation button; by default, all snapshots are expanded for easy viewing).

> Tip 1: Save the configuration table file by class name (such as "Grade 3 Class 1_Midterm.json"), one file for each class, and just import the corresponding file when changing classes. **When there is an import error**, the program will list the location and cause of each problem, just correct it accordingly.
>
> Tip 2: Automatic snapshots are "temporary insurance", leaving a maximum of 15 backups (automatic rolling, the oldest will be deleted if there are more); **Please use "Export Configuration Table"** for long-term archiving, do not manually browse the `cache` folder in the program directory.

---

## 10. Frequently Asked Questions (read here first if you encounter problems)

| Problem | Cause and Solution |
|---|---|
| **No response when double-clicking run.bat / a black window flashes by** | Python is not installed on the computer, or the dependencies are not installed. Please ask the information technology teacher to install Python 3.12 + flask + numpy according to Chapter 7 of the "Maintenance Manual". |
| **The self-test window prompts that the library is missing** | Follow the prompts to install the missing library (flask, numpy, etc.). |
| **Web page cannot be opened** | Port 5000 is occupied (occupied by another program), close the occupying program and try again; or change `py -3.12 app.py` to start directly and see the error. |
| **No response after clicking Run BKT** | Check whether "Request Failed" pops up at the bottom of the browser; refresh the page (F5) and try again; check whether illegal numbers (such as the number of students 0) are filled in. |
| **Chart area is blank** | Click "**⟳ Force Refresh**" first; confirm that BKT has been run; confirm that a new chart has been created ("+ New Vector Chart" on the left). |
| **Chinese characters in the exported PDF are changed into small dots "·"** | This is a known limitation: the built-in fonts of PDF do not contain Chinese characters, and the program automatically replaces Chinese characters with English labels. **If you want Chinese, please export SVG** (or PNG). |
| **License agreement pops up repeatedly** | The browser cleared the record. Just re-check and agree; you can also delete the `.license_accepted` file in the program directory and agree again. |
| **GPU displays "Acquisition not supported"** | The core display does not have a general occupancy interface, which is normal and does not affect use. |
| **Want to restore default data** | Click "**↺ Reset**" on the left. |
| **Export the configuration table directly into the "Download" folder** | v1.3.1 has been changed to pop up the **system save window**, select the location and change the file name; if your browser does not support the save window (such as Firefox), it will return to the original direct download. |
| **The "Export File" button is gone** | Deleted since v1.3.2 (the system save window will pop up when exporting, and there is no need to list the files again). The archive file is still in the `exports` folder of the program directory and can be opened and viewed by yourself. |
| **The student clearly got all wrong, but it showed "Good/Passed"** | This is a problem fixed in v2.4.1: Extreme data such as all right/all wrong will cause "automatic parameter adjustment" to go wrong. After the upgrade, all errors should display "Failed", and there will be an orange prompt in the text report; if you still see the old results, please confirm that you are using v2.4.1 and later versions, or directly check "Freeze Parameters". |

> Troubleshooting principles: **Look at the self-test page first → then look at the error report in the black window → finally consider moving the file**. Please read the Maintenance Manual before moving the file.

---

| Clicking "Environment Self-Check" prompts that the Python version is incorrect | The Python installed on the computer is not 3.12 | Follow the prompts to choose one: install Python 3.12, or put the official module-addons module folder next to the program. **Basic functions are not affected** and can be used normally |\n| "Algorithm Engine" displays "Downgraded to the main thread" | The computer is older or the browser does not support sandbox | Normal phenomenon, the results are exactly the same, don't worry |\n\n## 11. Small Dictionary of Proper Nouns (Quick Check)

| Noun | Popular explanation |
|---|---|
| BKT | Bayesian knowledge tracking, a method of inferring student mastery based on answer records |
| Chunk/Module | A knowledge point to be examined |
| 0/1 Answer | 1=correct answer, 0=wrong answer |
| Mastery probability P | The possibility of students mastering this knowledge point (0~1, the bigger the better) |
| PL0 / Pt / Pg / Ps | Four model parameters: initial mastery, learning, guessing, error (default 0.30/0.15/0.20/0.10) |
| EM fitting | The program automatically adjusts parameters from the data |
| Weighted average | Each module is averaged according to its weight (the default weight is 1) |
| Variance / Standard Deviation | Measures the degree to which a set of data is "uneven" |
| Early Warning | Marks for students whose mastery probability is lower than the score line (yellow/orange/red) |
| Vector image | Enlarged image that is not blurry and can be edited element by element (SVG/PDF) |
| JSON | Text file to save configuration (can be opened with Notepad) |
| Snapshot cache | "Temporary manuscript" automatically left by the program (recoverable after abnormal exit; up to 15 copies left, automatically scrolled) |
| Crash recovery | The last time you did not close it properly, a pop-up window will pop up asking you if you want to restore the latest snapshot after reopening |
| Export configuration table | Save all settings and answer data into a file (JSON new version / CSV old version), v1.3.1 launches the system save window and selects the location; the file is also archived to the program `exports` folder |
| Expand all / Collapse all | Two buttons above the snapshot list (from v1.3.2 onwards; Collapse from v1.3.3 = the entire snapshot is hidden): Show / hide all snapshot entries with one click |
| Resource Monitoring | A small panel that displays computer CPU/memory usage (only displayed without saving) |
| FakeShellOutput | Text report output window |
| VectorGraphics | Chart tab |

---

## 12. English Version (Teacher's Quick Guide)

### 12.1 What is this?

PBP_BKT is a **local tool** that turns students' 0/1 answers into **knowledge mastery probabilities** using **Bayesian Knowledge Tracing (BKT)**. It produces text reports, colored charts, warning lists, and exportable images (PNG/SVG/PDF) for papers. Runs fully offline. No internet needed.

### 12.2 Quick Start

1. Double-click `run.bat` → the pre-check window shows green → click OK.
2. First run shows the **End User License Agreement**; wait 10s, tick the bilingual checkbox, click Enter.
3. The browser opens the main page. Left = control panel, right = results (FakeShellOutput text / VectorGraphics charts).
4. Click **▶ Run BKT** to compute. Read the text report; switch to the VectorGraphics tab for charts.

### 12.3 Key Concepts in Plain Words

- **BKT**: a method that infers whether a student has mastered a skill from their answer history.
- **Module (chunk)**: one knowledge point; each is computed independently.
- **0/1 data**: 1 = correct, 0 = wrong.
- **Mastery probability P**: 0~1; closer to 1 means more likely mastered.
- **Four parameters**: PL0 (initial mastery, 0.30), Pt (learning, 0.15), Pg (guessing, 0.20), Ps (slipping, 0.10). Keep defaults if unsure; EM fitting adjusts them automatically.
- **EM fitting**: the program auto-tunes parameters from your data (skip if "freeze parameters" is checked).
- **Warning list**: students below thresholds are marked yellow/orange/red (defaults 0.75/0.65/0.55).
- **Vector graphics**: infinitely scalable, individually editable — best for papers.

### 12.4 Daily Workflow

1. Set student count → add modules (name, item count) → fill 0/1 answers (click cells; erase = not attempted).
2. Optional: enable personal stats / group stats (add groups) / charts (add chart, pick type & source) / warnings (thresholds).
3. Click **Run BKT** → read FakeShellOutput report → switch to VectorGraphics to view charts (click a bar/slice for student details; click empty area to close).
4. Export: **Export Charts** (PNG for Word/PPT; SVG/PDF true vector for papers — note PDF has no Chinese, use SVG for Chinese) or **Export CSV** (score table for Excel).
5. **Save your work**: the program **auto-saves snapshots** (300 ms debounce) after every edit/BKT run; if the last session ended abnormally, the next launch asks to **Restore latest snapshot**. For long-term archiving click **Export Config** (pick JSON new / CSV old) — since v1.3.1 it opens the **system Save dialog** (choose the folder and rename freely; json/csv only; cancel is fine), the file is also saved into the `exports` folder (since v1.3.2 there is no export-file list in the UI — the archives live in the program's `exports` folder); above the snapshot list there are two **"Expand all / Collapse all" buttons** (v1.3.2, replacing the per-item toggles; v1.3.3: collapse hides the **whole snapshot item** including name/icon, not just the buttons; all items shown by default); next time open the program and **Import Config** to restore everything. The "Clear cache" confirm dialog really clears on OK and really cancels on Cancel (fixed in v1.3.1).

### 12.5b v2.0.0: the "Algorithm Engine" area

Since v2.0.0 a small **"Algorithm Engine"** panel sits below the Snapshot Cache area: engine status, a sandbox switch (usually leave it off — the default main-thread mode is fine) and a **"🔍 Check Environment"** button (click it when the app warns about your Python version; follow the two options — install Python 3.12 or drop the official module-addons folder next to the program. Basic features keep working regardless).

### 12.5c v2.4.2: official add-ons (in plain words)

Open the **ModuleAddons** tab (top right) and pick an add-on from the drop-down; the left **Add-on Management** card only switches each add-on on/off. The green **🟩 base** add-on (portable Python) is always on and greyed out — ignore it.

- **Primary School Bridge**: turn each subject (Chinese/Math/English/Science/Art/STEAM/STEM) on with a checkbox; maps probabilities to five mastery tiers, literacy scores and group suggestions.
- **Panther-Paw**: build a roster (IDs auto-increment and are editable), design an answer card in a separate window (choice/fill/true-false/short-answer/writing; set marks and the knowledge chunk per question), print it, then tap the grid or use OMR; export and use **Import Config** in the main view.
- **Eye-Of-Sleuth**: photograph **already-graded** papers; load a vision model, upload photos (each has a ✕ to remove; "Clear all" asks for confirmation), run the offline batch, fix red low-confidence cells by clicking, then export. A textbook/PPT photo correctly reports "no answer card / grading marks detected" and gives no marks. Unload the model afterwards to free memory.
- **Eternal-Sofia**: fully offline AI rewrites the BKT data into a teacher-style report and can export Word/Excel/PPT. Levels and weak lists come from deterministic rules, not the AI; off-topic AI text is auto-rejected and replaced by a template.
- **Chart3D**: 3D scatter/bar/surface charts with export to interactive vector HTML, SVG, PNG and JSON (no Python needed).
- **Merit-Funnel**: when a question does not test every chunk, split it into "question → dimensions" (one chunk per dimension) and press "Import to BKT".
- **Grey-Box**: research-only controlled-noise / Monte-Carlo robustness; keep it on white-box for daily use.

### 12.5 Troubleshooting (quick)

| Problem | Fix |
|---|---|
| run.bat does nothing | Install Python 3.12 + flask + numpy |
| Page won't open | Port 5000 busy; close the occupying program or run `py -3.12 app.py` to see the error |
| Charts empty | Click the refresh button; make sure you ran BKT and created a chart |
| PDF Chinese becomes "·" | Known limit; use SVG for Chinese |
| License pops up again | Re-accept once; or delete `.license_accepted` file |

---

*This manual is based on the actual interface and functions of the v1.3.3 program; the interface copy is subject to the actual display in the program (supports switching between Chinese and English, Language drop-down in the upper right corner). *

---

<!-- ===== 中文原文 / Original Chinese Text ===== -->

# PolarBluePanther_BKT 教师使用手册

> **适用版本**：v2.4.2（官方发布包默认自带 exe + 官方模组；BKT 内核独立化、学号可编辑、最大 1024 学生）
> **读者对象**：小学教师 / 教育研究者（不需要会编程）
> **文档定位**：快速上手培训手册。用大白话讲清楚"这是什么、能干什么、怎么用"，遇到绕不开的专有名词都会解释。
> **配套文档**：《PBP_BKT 用户使用与维护手册》（面向维护者的专业手册，想看原理细节、遇到问题想自己排查时再翻它）。

---

## v2.2.0 快速上手（新用户必看）

**好消息：v2.2.0 起，拿到压缩包解压后就能直接用，不需要装 Python！**

官方发布包里已经自带了三样东西：
1. **`PolarBluePanther_BKT.exe`** —— 双击这个图标就能启动程序（在压缩包解压后的 bkt_app 目录下）
2. **`bkt_app\` 文件夹** —— 程序的主体文件，不用管它
3. **`PBP_Python_module_addon_v0.0.2\` 文件夹** —— 内置的便携 Python 环境，让你在没有装 Python 的电脑上也能运行（同样不用管它）

**启动步骤**：
1. 把压缩包解压到任意位置（比如桌面）
2. 进入 `bkt_app` 文件夹，双击 **`PolarBluePanther_BKT.exe`**
3. 等几秒钟，会自动弹出一个黑色窗口（不要关！），然后浏览器会自动打开程序界面
4. 第一次打开会显示用户许可协议，等 10 秒倒计时结束后，勾选"我已完整阅读并同意以上全部条款"，点"进入系统"
5. 开始使用！

**关闭程序**：直接关掉那个黑色窗口就行，或者关掉浏览器标签页。

> 💡 **小提示**：如果双击 exe 后没反应，可能是电脑上已经有一个 PBP_BKT 在运行了（比如上次没关好）。关掉所有黑色窗口再试一次。

---

## 一、欢迎使用！

### 1.1 这是什么？

**Polar Blue Panther BKT** [中文全称："极寒冰豹"贝叶斯知识追踪系统]（简称 PBP_BKT）是一个装在你自己电脑上的**小工具**，帮你回答一个问题：

> **"经过这段时间的练习，每个学生到底掌握了没有？掌握到什么程度？哪些学生需要重点关注？"**

它的做法是：你把每个学生的**答题记录**（对了还是错了）填进去，它用一套教育研究界常用的方法——**贝叶斯知识追踪（BKT）**——算出每个学生"已经掌握这个知识点"的**概率**（0 到 1 之间的一个数，越接近 1 越有把握他学会了），然后：

- 用**文字报告**列出每个学生的掌握情况、班级平均、分组对比；
- 用**彩色图表**画出直观结果，可以导出成图片放进**论文或汇报 PPT**；
- 自动标出**需要预警的学生**（红、橙、黄三档），方便你做差异化辅导。

**打个比方**：就像给全班学生做一次"知识体检"，BKT 就是那个体检仪器，报告单上写着每个人各项指标，还帮你圈出需要复查的人。

### 1.2 谁适合用？

| 人群 | 怎么用 |
|---|---|
| **小学教师** | 录入班级答题数据 → 看哪些学生/哪些知识点在预警区间 → 做差异化辅导 |
| **教育研究者** | 用 BKT 做知识追踪实验 → 导出矢量图表与数据表 → 放进论文 |

### 1.3 需要准备什么？

- 一台 **Windows 电脑**（Win10/Win11 都可以）
- 电脑上装好 **Python 3.12** 和两个小部件（flask、numpy）——这部分可以请学校信息技术老师帮忙装，或者对照本文第六章的步骤操作
- 一个浏览器（Edge 或 Chrome 都行）
- **不需要联网**——它完全在你电脑上运行，断网也能用

---

## 二、用户许可协议（必读）

### 2.1 一句话讲清楚

这个工具是**免费**给大家用的，但有几条"使用规则"：

1. **不能拿去卖钱**：这个工具的核心部分只允许用于**非商业**用途——课堂教学、学术研究、课题演示都没问题；但**不能**把它用来做收费服务、卖课程、商业部署。
2. **要保留作者署名**：不管你怎么改、怎么再分发，**不能去掉**界面上的版权和作者标识。
3. **改完要"同款共享"**：如果你基于它的核心部分做了修改再发出去，修改版也必须用同一个开源协议发布。
4. **工具不"包好"**：它是个科研原型，作者不保证绝对稳定、绝对可靠，使用风险由使用者自己承担。
5. **第三方组件**：它用到了几个开源库（pyBKT、Werkzeug、D3.js），这些库的版权归各自的作者。

> 完整协议全文在第一次打开程序时会弹出来，也可以在下一节看到。勾选 **"我已完整阅读并同意以上全部条款"** 才能进入程序。

### 2.2 完整协议全文（v1.3.3）

> 程序弹窗里**中英文是上下并排同时显示的**（一条中文、一条英文，不用切换语言）；每一条只编一次号（1. 2. 3. …），协议链接分两行。下面为方便阅读，把中文和英文分开排版，内容和程序里完全一样。

**中文版**

> **用户使用许可协议**
> **Polar Blue Panther BKT 知识追踪控制台**
> 本系统为教育科研原型系统。
>
> **分层开源授权说明**
>
> 1. **CC BY-NC-SA 4.0（署名 - 非商业 - 相同方式共享）**　下述核心模块、可视化资源与品牌素材采用 CC BY-NC-SA 4.0 协议：BKT 核心计算逻辑、状态管理、配置 IO 校验、Flask 主调度、前端页面骨架、前端交互逻辑、D3 矢量可视化引擎、矢量导出模块、双语文案、项目 LOGO、图标以及文档插图。
> 2. **MIT 协议**　下述辅助工具类代码采用 MIT 协议：系统资源监控、代码自检模块、启动预检服务、无界面启动器、打包构建脚本、离线静态兜底页面。该部分可自由使用、修改、分发（包含非恶意商业用途），前提是保留原版权声明。
> 3. **第三方依赖声明**　本系统依托开源库运行：pyBKT（MIT）、Werkzeug（BSD-3-Clause）、D3.js（ISC）。本项目仅通过 API 调用第三方库，未嵌入、篡改第三方源码。第三方组件版权归其原作者所有。
>
> **使用条款**
>
> 1. **使用范围**　所有 CC BY-NC-SA 4.0 协议下的核心模块严格禁止商用，仅可用于非商业性质的教育教学、学术研究与课题演示。禁止付费服务、商业部署、商业课程售卖、盈利性二次分发。如需商业授权，请通过 GitHub（https://github.com/ALEKCE233）或哔哩哔哩（https://space.bilibili.com/393433555）联系原作者。
> 2. **署名保留义务**　任何二次使用、修改、分发（源码或编译后的 EXE），不得移除、遮挡、篡改本项目原作者署名及版权标识。衍生作品必须显著标注源自本项目。
> 3. **相同方式共享条款**　如果你基于 CC BY-NC-SA 协议的核心模块进行修改、重构、二次开发并对外分发衍生作品，则衍生作品必须采用 CC BY-NC-SA 4.0 协议发布，遵守同等非商用、署名、同协议共享约束。
> 4. **免责声明**　本系统属于科研原型，不保证稳定性、通用性与业务可靠性。使用者自行承担全部使用风险，作者不对任何直接或间接损失承担责任。
>
> **协议链接**
> - CC BY-NC-SA 4.0：https://creativecommons.org/licenses/by-nc-sa/4.0/
> - MIT License：https://opensource.org/licenses/MIT

**English Version**

> **End User License Agreement**
> **Polar Blue Panther BKT Knowledge Tracing Console**
> This system is an educational research prototype.
>
> **Multi-License Declaration**
> 1. **CC BY-NC-SA 4.0**　The following core modules, visual assets and brand materials are licensed under CC BY-NC-SA 4.0: BKT core calculation logic, state management, configuration I/O validation, Flask main dispatcher, frontend page skeleton, frontend interaction logic, D3 vector visualization engine, vector export module, bilingual text, project logo, icons and documentation illustrations.
> 2. **MIT License**　The following auxiliary utility code is licensed under MIT License: system resource monitor, code self-check module, startup pre-check service, headless launcher, build scripts and offline fallback static page. This part may be freely used, modified and distributed (including non-malicious commercial use), provided that original copyright notice is retained.
> 3. **Third-Party Dependencies**　This system runs based on open-source libraries: pyBKT (MIT), Werkzeug (BSD-3-Clause), D3.js (ISC). This project calls third-party libraries via API only. No third-party source code is embedded or modified. Copyright of third-party components belongs to their respective authors.
>
> **Terms of Use**
> 1. **Scope of Use**　All core modules under CC BY-NC-SA 4.0 are strictly non-commercial. They are free only for non-commercial education, academic research and research demonstration. Any paid service, commercial deployment, commercial course sale or profitable redistribution is prohibited. Commercial license can be obtained by contacting the original author via GitHub (https://github.com/ALEKCE233) or Bilibili (https://space.bilibili.com/393433555).
> 2. **Attribution Requirement**　For any reuse, modification or redistribution (source code or compiled EXE), the original project author attribution and copyright marks must not be removed, obscured or altered. Derivative works must clearly state the origin from this project.
> 3. **ShareAlike Clause**　If you modify, refactor or further develop and distribute derivative works based on the CC BY-NC-SA licensed core modules, such derivative works must be released under CC BY-NC-SA 4.0, subject to the same non-commercial, attribution and share-alike obligations.
> 4. **Disclaimer**　This system is a research prototype. No warranty for stability, generality or operational reliability is provided. The user bears all risks arising from use. The author shall not be liable for any direct or indirect losses.
>
> **License Links**
> - CC BY-NC-SA 4.0: https://creativecommons.org/licenses/by-nc-sa/4.0/
> - MIT License: https://opensource.org/licenses/MIT

**勾选框（双语，上下并排）**：

> I have fully read and agree to all terms above.
> 我已完整阅读并同意以上全部条款。

---

## 三、快速开始（5 步上手）

```mermaid
flowchart LR
    A[第1步 双击 run.bat] --> B[第2步 自检窗口点确定]
    B --> C[第3步 阅读协议勾选同意]
    C --> D[第4步 浏览器自动打开主界面]
    D --> E[第5步 录入数据点运行 BKT]
    E --> F[看结果/看图/导出]
```

| 步骤 | 做什么 | 看到什么 |
|---|---|---|
| 1 | 双击程序文件夹里的 **`run.bat`** | 先弹出"程序自检"窗口 |
| 2 | 自检窗口显示绿色"您的 Python 与所需库均符合程序要求"后，点**确定**（或等 60 秒倒计时结束） | 浏览器自动打开 |
| 3 | 第一次使用会弹出**用户许可协议**（中英文上下并排），等 10 秒后勾选同意，点**进入系统** | 进入主界面 |
| 4 | 主界面左边是"控制台"，右边是两个标签页 | 看到左侧面板 |
| 5 | 左侧点 **▶ 运行 BKT** | 右侧出现文字报告和图表 |

> **提示**：关闭程序 = 关掉那个黑色命令行窗口（或启动器上的"停止服务"）。下次再双击 `bkt_app` 目录下的 `PolarBluePanther_BKT.exe`（推荐）或 `bkt_app\run.bat` 就能重新打开。数据有两层保险：① 自动快照（异常退出后重开时弹窗问你要不要恢复，见第九章）；② 手动导出的配置表文件（v1.3.1 起导出会弹**系统保存窗口**，可自选位置和文件名，长期存档，推荐）。

---

## 四、认识界面（一分钟看懂）

程序打开后是一个左右分栏的页面：

```
┌──────────────────────────────────────────────┬────────────────────────────────────┐
│  ★ 左侧：控制台（在这里输入和设置）          │     右侧：结果区（两个标签页）     │
│                                              │                                    │
│  学生数量  [−10][−1] 80 [+1][+10]            │[FakeShellOutput] [VectorGraphics]  │
│  学号范围 S01 ~ S80                          │    ┌──────────────────────────┐    │
│                                              │    │ 标签1: FakeShellOutput   │    │
│  追踪模块（组块）                            │    │ 文字报告（像黑色终端）   │    │
│   [⟳] [+ 新增模块]                           │    └──────────────────────────┘    │
│   · 模块1 导体识别 项数 8  四参数…           │                                    │
│   · 模块2 电路连通 项数 8                    │    [VectorGraphics 标签页]         │
│                                              │     ┌──────────────────────────┐   │
│  个人统计 ☑ 加权平均 权重…                  │     │ 资源监视（电脑状态）     │   │
│  编组统计 ☑ 添加编组…                       │     ├──────────────────────────┤   │
│  矢量图表 [+ 新建矢量图表]…                  │     │ 你的图表在这里           │   │
│  预警设置 ☑ 启用 黄/橙/红阈值…               │    └──────────────────────────┘   │
│                                              │                                    │
│  [▶ 运行 BKT] [⤓ 导出CSV] [⤒ 导出图表]        │                                    │
│  [↺ 重置]                                    │                                    │
│  配置表 [⤒ 导出] [⤓ 导入]                     │                                    │
└──────────────────────────────────────────────┴────────────────────────────────────┘
```

### 左侧面板（从上到下）

> v2.3.0 起，在「快照缓存」下方是一块**「模组管理」区域**（就是上一节讲的那块）：🟩 开头的是系统运行环境（勾选框灰色、点不动，不用管）；🟢 开头的是可开关的功能（勾选框可点）。旁边一般还有一个「🔍 环境自检」按钮——电脑环境不对时点它，会告诉你怎么处理。平时**不用动它**，默认就够用。

| 区域 | 有什么用 | 怎么用 |
|---|---|---|
| **学生数量** | 设置班级人数 | 点 −/+ 按钮，或直接输入数字（1~500 人） |
| **追踪模块（组块）** | 定义要追踪的知识点 | 点「+ 新增模块」添加知识点；每个模块要填名称、题目数、每个学生的对错、四个参数 |
| **个人统计** | 看每个学生的平均掌握情况 | 勾选后运行，会在报告里输出每个人各组块的平均数 |
| **编组统计** | 按小组对比（如小组 A/B） | 勾选 +「+ 添加编组」，把学生编进组里 |
| **矢量图表** | 生成图表（柱状图、折线图等） | 「+ 新建矢量图表」→ 选类型/数据来源 → 运行后到右边看图 |
| **预警设置** | 标记需要关注的学生 | 勾选"启用预警"，调好黄/橙/红三档分数线 |
| **运行区** | 一键出结果 | 「▶ 运行 BKT」出报告；「⤓ 导出 CSV」存评分表；「⤒ 导出图表」存图；「↺ 重置」恢复默认 |

> **v2.1.0 起，启动时多了几种提示，都是"保护你的数据"，见到别慌：**
> - **启动自检页（蓝色卡片）**：打开程序后先出现，检查电脑环境。现在**检查更宽松**——Python 版本不对也只提醒不拦你（点"确定"继续即可）；倒计时最长 **300 秒**，等不及就点"确定（××）"直接进。
> - **外挂模组识别卡片**：自检页中间会列出检测到的模组（扩展包）。标 **⭐官方** 的是官方正版，标 **🌐非官方** 的是第三方自制——两种都不影响基本使用，只是个身份标记。
> - **"另一个控制台正在运行"提示**：如果提示这个，说明**已经开着一个本程序页面**（或另一个本程序正在运行）。先关掉旧的再开新的，程序会帮你挡住重复开启，防止数据打架。
> - **崩溃后安全模式提示**：如果上次程序是异常退出的（比如断电、强制关闭），再次打开时会弹提示问你要不要恢复上次数据。如果识别到官方扩展包，会额外显示"🛡️ 已启用安全模式"——不用管它，按提示选"恢复最近快照"或"忽略"即可。

---| **配置表** | 保存/恢复你的全部设置和数据 | 「⤒ 导出配置表」（下拉选 JSON 新版 / CSV 旧版）会弹出**系统保存窗口**，你自己选位置、可改文件名（仅限 json/csv）；文件同时自动归档到程序的 `exports` 文件夹（v1.3.2 起界面里不再有导出文件列表）；下次打开「⤓ 导入配置表」恢复 |

### 右侧两个标签页

| 标签 | 是什么 | 看什么 |
|---|---|---|
| **FakeShellOutput** [中文全称：模拟终端输出面板] | 即文字报告区（像黑色终端） | 每个模块的拟合参数、EM 迭代次数、全班均值、个人/编组统计、预警名单 |
| **VectorGraphics** [中文全称：矢量图表综合面板] | 即图表区（顶部还有"资源监视"小面板） | 你新建的图表；资源监视显示电脑 CPU/内存占用（只在本机显示，不会保存） |

> **FakeShellOutput** 这个名字看着吓人，容易让人误以为是虚假输出，其实就是"程序运行结果的文字输出窗口"——就像在电影里看过的黑客终端，一行行文字。它把计算结果清清楚楚打印出来。

---

## 四·补、官方模组怎么用（v2.4.2 更新）

> 这一节讲你**在界面上能看到、能点的**官方功能模组。不用全记住，用到哪个翻哪个即可。所有模组都是**额外功能**，不装、不勾，BKT 主功能照样能用。

### 1. 先搞懂两个地方（30 秒）

- **左侧「📦 模组管理」卡片**：管"这个功能开没开"。每一行前面有个小标记：
  - **🟩 底座**：系统自带的运行环境（相当于手机操作系统），**一直开着、勾选框是灰的点不动**，不用管它。
  - **🟢 扩展**：可以自己开关的功能（相当于手机 App），想用就打勾。卡片顶部有「全部收起 / 全部打开」按钮，可把模组卡片折叠起来。
- **右侧「ModuleAddons」标签页**：这才是**真正用模组功能的地方**。在主界面右侧能看到 FakeShellOutput、VectorGraphics 等标签页，点 **ModuleAddons**，里面有一个**下拉菜单**，列出所有"已开启且带操作界面"的模组；选中谁，下方就显示谁的工作台。

> 小提示：模组分两层——**Addon（大模组）**和它下面的 **Plugin（学科/模型小插件）**。你不用记这个区别，只要知道"小学学科"是在大模组里再勾选学科、"AI 模型"是在大模组里再选模型即可。

### 2. 各官方模组一句话 + 怎么用

**① 小学课标学科桥接（Subject Console）** —— 让结果"说小学老师的话"
- 干什么：BKT 给的是冷冰冰的概率（如 0.72），它翻译成五档等级（已稳固掌握 / 基本掌握 / 正在形成 / 初步接触 / 未建立）、核心素养评估和课堂混合分组建议。
- 怎么用：ModuleAddons 里选「小学课标 · 学科配置」→ 用**勾选卡片**勾选要追踪的学科（语文、数学、英语、科学、美术，以及跨学科 **STEAM / STEM**）；**只有装了对应学科插件的学科才会出现勾选卡**。选中后查看该学科的等级分布、素养维度，被选中的学科卡片会有蓝色高亮边框。

**② Panther-Paw 采集台（答题卡）** —— 周测月考的"收卷子"通道
- 干什么：出答题卡、打印、收回后快速录入 0/1，还能接客观题扫描（OMR）和学校阅卷表 Excel。
- 怎么用（四块，从上到下）：
  1. **学生名册**：点「新增学生行」会**自动延续学号**（S09→S10）；学号可直接改，也可「按数量生成」。
  2. **答题卡模板**：点「编辑答题卡模板（独立窗口）」，在独立窗口里选题型——**选择题**（可设单/多/不定项、选项个数）、**填空题**（横线长度可调）、**判断题**（√/×，后面可加横线）、**简答题**（整块矩形、可插图并在框内拖动）、**写作题**（中文自动出方格纸、英文出横线纸）；每题可设分值、并**选择它考查的知识组块**。编辑好点「生成/打印答题卡」。
  3. **手动录入网格**：拿回卷子后点格子（空→1 对→0 错），**主观题格子点不动**（这类交给教师阅卷）。
  4. **归一化预览与导出**：导出成主程序能读的文件，回到主界面用「导入配置表」即可。
- 答题卡上**固定位置有学生学号二维码（含学号、科目、时间）**，扫描时自动对齐到对应的组块。

**③ Eye-Of-Sleuth 侦探之眼（AI 拍照阅卷）** —— 拍"已批改好的卷面"自动识别
- 干什么：用 AI 视觉模型识别**老师已经打了红勾/红叉的卷面**，适合日常随堂、低年级和主观题痕迹；**正式大考客观题建议用上面的 Panther-Paw 答题卡（更快更准）**。
- 怎么用（按卡片编号）：
  1. **① 选模型 → 加载视觉模型**：在下拉里选视觉模型（如 Qwen3-VL），点「加载」（第一次要等约 1 分钟）；用完可点「卸载模型」释放内存。
  2. **② 小测配置**：填要识别的题号（如 Q1,Q2），不填则不限制。
  3. **③ 上传卷面照片**：可多选，自动压缩。每张照片下面有**缩略图**，右上角 **✕ 可单独删除**；「清空全部」会**弹确认框**（防误删）。
  4. **④ 后台批量识别**：点「开始识别」，可以切到别的标签页，识别在后台跑。
  5. **⑤ 预览纠错**：低置信度格子标红，**点格子可在 0/1/空之间循环修改**。
  6. **⑥ 任务输出 / ⑦ 模型原始输出**：识别失败的图会写明原因；**如果你传的是教材、PPT、题目截图（不是已批改卷面），它会明确提示"未检测到答题卡/批改痕迹"，不会乱给成绩**；想看 AI 原始说了什么，可展开「查看模型原始输出」（里面有 AI 生成警示，仅供参考，不能直接当评价依据）。
  7. 最后点「确认并导出 BKT 记录」，生成 JSON/CSV。

**④ Eternal-Sofia AI 助手** —— 把数据写成教师口吻的报告
- 干什么：**完全离线**（学生数据不出本机）把 BKT 结果润色成班级总览/单生评语；还能导入 Word/Excel/PPT 提取名单、导出 Word 报告 / Excel 概率表 / PPT 汇报。
- 怎么用：先在「⓿ 运行环境」看它探测到的 Python（本机有合用的就用本机，没有会自动用系统自带的便携 Python，两者都没有才锁定 AI 功能）；在「② 模型切换」里选一个文本模型并「加载」；需要 GPU 加速可勾选 ⚡（没有 N 卡会自动灰锁或回退 CPU）；点「生成报告」即可。
- **💡 思考按钮**：支持思考的模型可点「思考」开关，展开能看到模型的内部推理（仅供调试，不是结论）；不支持思考的模型该按钮是灰的。
- 红线：它用的是 1.7B–2B 小模型，**等级、薄弱名单都由确定性规则算（不是 AI 编的），AI 只负责把话写通顺**；一旦它说出数据里没有的内容（如评价态度、智力），系统会自动拦截并换成模板结论。

**⑤ 三维图表台（Chart3D）** —— 论文用的立体图
- 干什么：把最近一次结果画成三维散点 / 三维柱状 / 掌握演化曲面。
- 怎么用：ModuleAddons 选「三维图表台」→ 选图型、可拖拽旋转、滚轮缩放、悬停看数值 → 导出 **HTML（可交互矢量，双击即开、能旋转）/ SVG（真矢量，论文无限缩放）/ PNG（高清）/ JSON（数据矩阵）**。纯前端、不依赖 Python。

**⑥ 卓越漏斗 Merit-Funnel** —— 一道题不考所有知识点时用
- 干什么：现实里一道题往往只考部分知识点。它让你按"**大题 → 维度**"拆题（主观题的 (1)(2) 才算"维度"，一个维度只挂一个知识组块，一道大题最多 256 个维度），避免给"没考"的知识点误填 0。
- 怎么用：点「导入主控底稿」读当前结构 →「添加大题/维度」并指定每个维度挂的组块 → 选「追加」（保留已有数据）或「覆盖」（清空重建，会二次确认）→ 点「⤒ 一键导入 BKT」，主控就会出现对应的组块和项，之后正常录 0/1。

**⑦ 灰箱增强（Grey-Box）** —— 科研用，普通教师可忽略
- 干什么：在**不改动 BKT 算法**的前提下，给数据/参数/结果加受控随机噪声（用 α 滑条和随机种子），并跑蒙特卡洛看结果稳不稳。**只做研究、写论文做稳健性分析时用**；日常学情分析请保持在「白箱」。

### 3. 老师的三条省心建议

1. **日常上课**：只用主程序 + 小学学科桥接就够了；🟩 底座和 AI 模型不用时保持默认即可。
2. **正式大考**：优先 Panther-Paw 答题卡；**随堂练习、拍已批改的卷子**才用侦探之眼。
3. **写论文/做图**：三维图表台出图、AI 助手出报告、卓越漏斗处理"不考全部知识点"的题、灰箱做稳健性分析。

> ⚠️ 所有 AI 生成的文字（报告、识别结果）都**仅供参考**，正式评价请以预览纠错后的数据为准；涉及学生的结论请老师最终确认。

---

## 五、BKT 小课堂（专有名词解释）

这部分用大白话解释你会在界面上看到的专业词，**不用背，遇到不认识就回来查**。

| 名词 | 大白话解释 |
|---|---|
| **BKT（贝叶斯知识追踪）** | 一种教育研究方法：根据学生过去的对错记录，用数学方法推断他"现在有没有掌握"某个知识点。相当于给学生的掌握程度做"体检"。 |
| **组块（模块）** | 一个要考察学生的知识点（比如"导体识别"）。每个组块独立计算，互不干扰。 |
| **0/1 作答数据** | 每个学生每道题的结果：**1 = 答对，0 = 答错**。这是 BKT 的唯一"原料"。 |
| **掌握概率（P）** | 0~1 之间的数，表示"这个学生掌握这个知识点的可能性"。**越接近 1 越可能学会了**。0.80 以上通常算"优秀"。 |
| **PL0（初始掌握概率）** | 还没做题前，假设学生本来就有多大概率已经掌握。默认 0.30。 |
| **Pt（学习概率）** | 每做完一道题，学生"学会"的概率。默认 0.15。 |
| **Pg（猜对率）** | 没掌握的学生靠蒙答对的概率。默认 0.20。 |
| **Ps（失误率）** | 已经掌握的学生粗心答错的概率。默认 0.10。 |
| **EM 拟合** | 程序自动从你的数据里"学习"这四个参数最合理的值（可以理解为自动调参）。勾选"冻结参数"就不自动调，直接用你填的值。 |
| **个人统计** | 每个学生各组的掌握平均值。 |
| **编组统计** | 把学生分成小组（如小组 A、小组 B），对比组内平均、方差（组内差异大小）。 |
| **权重** | 计算平均时，每个知识点占多大比重。默认都是 1（一视同仁）。 |
| **预警名单** | 掌握概率低于分数线的学生名单，分**黄、橙、红**三档，红的最危险、最需要关注。 |
| **矢量图** | 一种图片格式，放大多少倍都不模糊，而且图中每个元素（线条、柱子、文字）都能单独编辑——**发论文首选**。 |
| **JSON** | 一种纯文本的"数据档案"格式，用来保存你的配置。用记事本都能打开看。 |

> **一次掌握这四个参数默认值就够了**：PL0=0.30、Pt=0.15、Pg=0.20、Ps=0.10。不懂参数含义时，保持默认值直接运行就行，程序会通过 EM 自动帮你调。

> ### ⚠️ 特别说明（v2.4.1 修复）：学生“全错”却显示及格，是怎么回事？
>
> 早期版本里，如果某个知识点（组块）学生**一题都没答对**，程序在“自动调参（就是上面说的 EM 拟合）”时，可能错误地把结果算成“掌握得不错（良好）”。这是 BKT 这类方法在**全对或全错这种极端数据**下的一个已知数学问题：数据里没有“对与错的对比”，程序没法分清“学生是真的不会”，还是“会了但每次都粗心做错”。
>
> v2.4.1 已经修复：① 给“猜对率、失误率”设了更合理的上限（按教育研究的通行做法，已掌握的人粗心答错的概率一般不超过 10%）；② 一旦发现某组块**全对或全错**，程序就不再自动调参，直接用默认参数推算，并在下方文字报告里给一条**橙色提示**。
>
> 修复后的表现：**全错 → 约 0.025（不及格）、全对 → 1.0（优秀）、有对有错 → 正常计算**。
>
> 小建议：只有单个学生、样本很少，或你不希望程序自动改参数时，勾选界面上的“**冻结参数**”，程序就会严格按你填的参数计算。

---

## 六、数据录入（把班级数据填进去）

### 6.1 设置学生数量

左侧第一块「学生数量」：点 `+1`/`+10` 或 `−1`/`−10` 调整人数，下面会显示学号范围（S01 ~ S80）。人数变化后，模块表格会自动增加/删除学生行。

### 6.2 新增知识模块（组块）

1. 点「**+ 新增模块**」；
2. 给模块起个名字（比如"导体识别"），设置**项数**（这个知识点有几道题，默认 8）；
3. 在表格里给每个学生填对错：**点格子**可以切换 0 / 1（1=答对，0=答错）；
4. 每个模块有独立的四个参数（PL0/Pt/Pg/Ps），不懂就保持默认。

### 6.3 擦除与一键擦除

- 格子可以**擦除**（表示"这个学生没做这道题"）：擦除的格子按 0 计算，但不会真的变成 0——下次导入配置还能认出它是"空着没做"。
- 想清空某个模块所有数据：点模块的擦除按钮，会弹二次确认，**确认后才执行**。

### 6.4 设置统计与编组（可选）

- **个人统计**：勾选"普通/加权平均"，可调每个模块的权重；
- **编组统计**：勾选启用 →「+ 添加编组」→ 给组命名（如"第一组"）→ 勾选组里的学生 → 可给组内每个模块设权重。

### 6.5 设置图表（可选）

左侧「矢量图表」卡片：点「**+ 新建矢量图表**」，选择：

| 设置项 | 说明 |
|---|---|
| 图表类型 | **折线图**（每个学生一条曲线，看掌握变化）/ **柱状图**（看每个学生最终掌握）/ **学生排序条形图**（按概率排序，一眼看出谁高谁低）/ **扇形图**（按四档等级分布） |
| 数据模块 | 图表画哪个知识点 |
| 数据来源 | 全体学生 / 单个学生 / 某个编组 |
| 及格线 | 在图上画一条参考线，方便对比 |
| 排序 | 按学号或按概率排序 |
| 等级设置 | 扇形图四档的分界（默认 0.80/0.60/0.40），可勾"跟随预警设置" |

### 6.6 设置预警（可选但推荐）

勾选「**启用预警**」，调三个分数线（默认：黄 0.75、橙 0.65、红 0.55）：

- P ≥ 0.75：正常
- 0.65 ≤ P < 0.75：黄色预警
- 0.55 ≤ P < 0.65：橙色预警
- P < 0.55：红色预警

运行后，报告末尾会打印**预警名单**（红色最优先），评分表中触发预警的学生**整行标色**，方便你一眼找到重点关照对象。

---

## 七、运行与看结果

### 7.1 运行

点左侧的 **▶ 运行 BKT**。程序会：

1. 自动用 EM 拟合每个模块的最佳参数（除非勾了"冻结参数"）；
**⚠️警告：慎用「冻结参数」，"冻结参数"会让模型看起来跑得很快，但它会 “高估学生水平”，存在把 “刚好及格/良好边缘的孩子误判成已经完全学会” 的风险⚠️**
2. 计算每个学生的掌握概率；
3. 计算个人/编组统计；
4. 生成预警名单。

### 7.2 看文字报告（FakeShellOutput 标签页）

运行后自动切到文字报告，你会看到：

- 程序就绪提示、默认加载信息；
- 每个模块的初始参数 → 拟合后参数、EM 迭代次数；
- 全班平均掌握概率；
- 个人统计（每人各组块平均 + 加权平均）；
- 编组统计（各组加权平均、方差、标准差）；
- **预警名单**（按危险程度排序，整行标色）。

### 7.3 看图表（VectorGraphics 标签页）

点右侧 **VectorGraphics** 标签：

- 顶部是**资源监视**小面板（显示操作系统、处理器、内存占用等——**只在本机显示，不会保存或导出**，可以放心）；
- 下面是你的图表。**单击图表中的柱子/扇区**，会弹出一个常驻的小窗口显示这组学生的详细名单（按掌握概率从高到低），再点空白处收起——这个功能在**触摸屏**上尤其好用，适合上课时逐项核对。

### 7.4 看电脑状态（资源监视）

图表页顶部的资源监视面板显示：操作系统、Python 版本、处理器、内存、显卡、CPU/内存占用。**注意**：核显（集成显卡）可能显示"不支持获取"，这是正常的，不是出错。

---

## 八、导出图表与数据（做论文插图的关键）

### 8.1 导出图表（PNG / SVG / PDF）

1. 确保图表已渲染（先运行 BKT，且 VectorGraphics 页有图）；
2. 点左侧「**⤒ 导出图表**」；
3. 弹出选择窗口：勾选要导出的图表、选格式，点确认；
4. 三种格式怎么选：

| 格式 | 适合场景 | 说明 |
|---|---|---|
| **PNG** | 贴 Word / PPT | 2 倍分辨率位图，清晰 |
| **SVG** | **发论文 / Illustrator 二次编辑** | 真矢量：线条、柱子、文字都能单独编辑，放大不糊 |
| **PDF** | 论文插图 | 真矢量；**注意：PDF 暂不支持中文**（中文会自动换成英文标签，这是已知限制），要中文请用 SVG |

> 小知识：**矢量图（SVG/PDF）**和**位图（PNG）**的区别——位图像照片，放大就糊；矢量图像"图形指令"，放大多少倍都清晰，每个元素还能改。论文期刊通常更欢迎矢量图。

### 8.2 导出评分表（CSV）

点「**⤓ 导出 CSV**」→ 下载评分表（含每个学生的概率与等级），用 Excel 打开不乱码，可以放进成绩单或做统计分析。

---

## 九、保存与恢复（断点续用）

**好消息：v1.3.0 起程序会自动帮你"留底"，不怕意外关掉。**

1. **自动快照（不用手动操作）**：你每改一次数据、每跑一次 BKT，程序会自动把当前现场存一份"快照"（自动保存，300 毫秒防抖，不会卡）。关程序/断电后再次打开，如果发现上次是**异常退出**（比如断电、强制结束），会弹窗问你要不要**恢复最近快照**——点「恢复最近快照」即可找回。
2. **手动导出（长期存档，推荐）**：在左侧「配置表」区域点「**⤒ 导出配置表**」（格式下拉可选 **JSON 新版** 或 **CSV 旧版**，默认 JSON 更稳定）→ 程序会弹出**系统保存窗口**（v1.3.1 起），你自己选保存位置、也可以改文件名（格式只能是 json 或 csv，防止存错）→ 保存后文件同时自动归档到程序的 `exports` 文件夹（v1.3.2 起界面不再显示导出文件列表，归档文件在程序目录的 `exports` 文件夹里）；
3. **下次打开** → 点「**⤓ 导入配置表**」→ 选那个文件 → 一切恢复原样。
4. **快照缓存区**（配置表正下方、虚线分隔）：可以**立即保存快照**、**预览**某个快照的摘要、**挑选恢复**任一备份，或**清除缓存**（点清除会弹出确认框，**点"确认"后才会真的清**，点"取消"或点弹窗外区域则不动——v1.3.1 修复了"确认了却没清"的问题）。列表上方有 **「⇅ 全部展开」和「⇵ 全部收起」** 两个按钮（v1.3.2 起，替代以前每条快照的小按钮）：点「**全部收起**」所有快照条目**整体隐藏**（名称、标签、图标都不显示），点「**全部展开**」全部恢复显示（v1.3.3 起收起的是整条快照，不是只隐藏操作按钮；默认全部展开，方便查看）。

> 小贴士 1：把配置表文件按班级命名保存（比如"三年级1班_期中.json"），一个班一个文件，换班上课时导入对应文件就行。**导入错误**时程序会列出每条问题的位置和原因，照着改就行。
>
> 小贴士 2：自动快照是"临时保险"，最多留 15 份备份（自动滚动，多了删最旧）；**长期存档请用「导出配置表」**，不要手动去翻程序目录里的 `cache` 文件夹。

---

## 十、常见问题（遇到问题先看这里）

| 问题 | 原因与解决办法 |
|---|---|
| **双击 run.bat 没反应 / 黑窗一闪而过** | 电脑没装 Python，或没装依赖。请信息技术老师按《维护手册》第七章安装 Python 3.12 + flask + numpy。 |
| **自检窗口提示缺库** | 按照提示安装缺失的库（flask、numpy 等）。 |
| **网页打不开** | 端口 5000 被占用（另一个程序占用了），关闭占用程序后重试；或换 `py -3.12 app.py` 直接启动看报错。 |
| **点了运行 BKT 没反应** | 看浏览器底部是否弹"请求失败"；刷新页面（F5）重试；检查是否填了非法数字（如学生数 0）。 |
| **图表区空白** | 先点「**⟳ 强制刷新**」；确认已经运行过 BKT；确认新建了图表（左侧「+ 新建矢量图表」）。 |
| **导出 PDF 里中文变成小圆点「·」** | 这是已知限制：PDF 内置字体不含中文，程序自动把中文换成英文标签。**要中文请导出 SVG**（或 PNG）。 |
| **许可协议反复弹出** | 浏览器清理了记录。重新勾选同意一次即可；也可以删除程序目录里的 `.license_accepted` 文件后重新同意。 |
| **GPU 显示"不支持获取"** | 核显没有通用占用率接口，正常现象，不影响使用。 |
| **想恢复默认数据** | 点左侧「**↺ 重置**」。 |
| **导出配置表直接进了"下载"文件夹** | v1.3.1 已改为弹出**系统保存窗口**，自己选位置、改文件名；若你的浏览器不支持保存窗口（如 Firefox），会退回原来的直接下载。 |
| **"导出文件"按钮不见了** | v1.3.2 起已删除（导出本来就弹系统保存窗口，不需要再列文件）。归档文件仍在程序目录的 `exports` 文件夹里，可自己打开查看。 |
| **学生明明全错，却显示“良好/及格”** | 这是 v2.4.1 已修复的问题：全对/全错这类极端数据会让“自动调参”出错。升级后全错应显示“不及格”，文字报告里还有一条橙色提示；若仍看到旧结果，请确认用的是 v2.4.1 及以后版本，或直接勾选“冻结参数”。 |

> 排查原则：**先看自检页 → 再看黑色窗口里的报错 → 最后再考虑动文件**。动文件前请先翻《维护手册》。

---

| 点「环境自检」提示 Python 版本不对 | 电脑上装的 Python 不是 3.12 | 按提示二选一：装 Python 3.12，或把官方 module-addons 模组文件夹放到程序旁边。**基础功能不受影响**，可以正常用 |\n| 「算法引擎」显示"已降级到主线程" | 电脑较旧或浏览器不支持沙箱 | 正常现象，结果完全一样，不用管 |\n\n## 十一、专有名词小词典（速查）

| 名词 | 通俗解释 |
|---|---|
| BKT | 贝叶斯知识追踪，一种根据答题记录推断学生掌握程度的方法 |
| 组块 / 模块 | 一个要考察的知识点 |
| 0/1 作答 | 1=答对，0=答错 |
| 掌握概率 P | 学生掌握该知识点的可能性（0~1，越大越会） |
| PL0 / Pt / Pg / Ps | 四个模型参数：初始掌握、学习、猜对、失误（默认 0.30/0.15/0.20/0.10） |
| EM 拟合 | 程序自动从数据中调整参数 |
| 加权平均 | 每个模块按权重算平均（权重默认都是 1） |
| 方差 / 标准差 | 衡量一组数据"参差不齐"的程度 |
| 预警 | 掌握概率低于分数线的学生标记（黄/橙/红） |
| 矢量图 | 放大不模糊、可逐元素编辑的图（SVG/PDF） |
| JSON | 保存配置的文本档案（可用记事本打开） |
| 快照缓存 | 程序自动留的"临时底稿"（异常退出后可恢复；最多留 15 份，自动滚动） |
| 崩溃恢复 | 上次没正常关闭，重开后弹窗问你是否恢复最近快照 |
| 导出配置表 | 把全部设置和作答数据存成文件（JSON 新版 / CSV 旧版），v1.3.1 起弹系统保存窗口自己选位置；文件同时归档到程序 `exports` 文件夹 |
| 全部展开 / 全部收起 | 快照列表上方的两个按钮（v1.3.2 起；v1.3.3 起收起=整条快照隐藏）：一键显示 / 隐藏所有快照条目 |
| 资源监视 | 显示电脑 CPU/内存占用的小面板（只显示不保存） |
| FakeShellOutput | 文字报告输出窗口 |
| VectorGraphics | 图表标签页 |

---

## 十二、English Version (Teacher's Quick Guide)

### 12.1 What is this?

PBP_BKT is a **local tool** that turns students' 0/1 answers into **knowledge mastery probabilities** using **Bayesian Knowledge Tracing (BKT)**. It produces text reports, colored charts, warning lists, and exportable images (PNG/SVG/PDF) for papers. Runs fully offline. No internet needed.

### 12.2 Quick Start

1. Double-click `run.bat` → the pre-check window shows green → click OK.
2. First run shows the **End User License Agreement**; wait 10s, tick the bilingual checkbox, click Enter.
3. The browser opens the main page. Left = control panel, right = results (FakeShellOutput text / VectorGraphics charts).
4. Click **▶ Run BKT** to compute. Read the text report; switch to the VectorGraphics tab for charts.

### 12.3 Key Concepts in Plain Words

- **BKT**: a method that infers whether a student has mastered a skill from their answer history.
- **Module (chunk)**: one knowledge point; each is computed independently.
- **0/1 data**: 1 = correct, 0 = wrong.
- **Mastery probability P**: 0~1; closer to 1 means more likely mastered.
- **Four parameters**: PL0 (initial mastery, 0.30), Pt (learning, 0.15), Pg (guessing, 0.20), Ps (slipping, 0.10). Keep defaults if unsure; EM fitting adjusts them automatically.
- **EM fitting**: the program auto-tunes parameters from your data (skip if "freeze parameters" is checked).
- **Warning list**: students below thresholds are marked yellow/orange/red (defaults 0.75/0.65/0.55).
- **Vector graphics**: infinitely scalable, individually editable — best for papers.

### 12.4 Daily Workflow

1. Set student count → add modules (name, item count) → fill 0/1 answers (click cells; erase = not attempted).
2. Optional: enable personal stats / group stats (add groups) / charts (add chart, pick type & source) / warnings (thresholds).
3. Click **Run BKT** → read FakeShellOutput report → switch to VectorGraphics to view charts (click a bar/slice for student details; click empty area to close).
4. Export: **Export Charts** (PNG for Word/PPT; SVG/PDF true vector for papers — note PDF has no Chinese, use SVG for Chinese) or **Export CSV** (score table for Excel).
5. **Save your work**: the program **auto-saves snapshots** (300 ms debounce) after every edit/BKT run; if the last session ended abnormally, the next launch asks to **Restore latest snapshot**. For long-term archiving click **Export Config** (pick JSON new / CSV old) — since v1.3.1 it opens the **system Save dialog** (choose the folder and rename freely; json/csv only; cancel is fine), the file is also saved into the `exports` folder (since v1.3.2 there is no export-file list in the UI — the archives live in the program's `exports` folder); above the snapshot list there are two **"Expand all / Collapse all" buttons** (v1.3.2, replacing the per-item toggles; v1.3.3: collapse hides the **whole snapshot item** including name/icon, not just the buttons; all items shown by default); next time open the program and **Import Config** to restore everything. The "Clear cache" confirm dialog really clears on OK and really cancels on Cancel (fixed in v1.3.1).

### 12.5b v2.0.0: the "Algorithm Engine" area

Since v2.0.0 a small **"Algorithm Engine"** panel sits below the Snapshot Cache area: engine status, a sandbox switch (usually leave it off — the default main-thread mode is fine) and a **"🔍 Check Environment"** button (click it when the app warns about your Python version; follow the two options — install Python 3.12 or drop the official module-addons folder next to the program. Basic features keep working regardless).

### 12.5c v2.4.2: official add-ons (in plain words)

Open the **ModuleAddons** tab (top right) and pick an add-on from the drop-down; the left **Add-on Management** card only switches each add-on on/off. The green **🟩 base** add-on (portable Python) is always on and greyed out — ignore it.

- **Primary School Bridge**: turn each subject (Chinese/Math/English/Science/Art/STEAM/STEM) on with a checkbox; maps probabilities to five mastery tiers, literacy scores and group suggestions.
- **Panther-Paw**: build a roster (IDs auto-increment and are editable), design an answer card in a separate window (choice/fill/true-false/short-answer/writing; set marks and the knowledge chunk per question), print it, then tap the grid or use OMR; export and use **Import Config** in the main view.
- **Eye-Of-Sleuth**: photograph **already-graded** papers; load a vision model, upload photos (each has a ✕ to remove; "Clear all" asks for confirmation), run the offline batch, fix red low-confidence cells by clicking, then export. A textbook/PPT photo correctly reports "no answer card / grading marks detected" and gives no marks. Unload the model afterwards to free memory.
- **Eternal-Sofia**: fully offline AI rewrites the BKT data into a teacher-style report and can export Word/Excel/PPT. Levels and weak lists come from deterministic rules, not the AI; off-topic AI text is auto-rejected and replaced by a template.
- **Chart3D**: 3D scatter/bar/surface charts with export to interactive vector HTML, SVG, PNG and JSON (no Python needed).
- **Merit-Funnel**: when a question does not test every chunk, split it into "question → dimensions" (one chunk per dimension) and press "Import to BKT".
- **Grey-Box**: research-only controlled-noise / Monte-Carlo robustness; keep it on white-box for daily use.

### 12.5 Troubleshooting (quick)

| Problem | Fix |
|---|---|
| run.bat does nothing | Install Python 3.12 + flask + numpy |
| Page won't open | Port 5000 busy; close the occupying program or run `py -3.12 app.py` to see the error |
| Charts empty | Click the refresh button; make sure you ran BKT and created a chart |
| PDF Chinese becomes "·" | Known limit; use SVG for Chinese |
| License pops up again | Re-accept once; or delete `.license_accepted` file |

---

*本手册基于 v1.3.3 程序实际界面与功能撰写；界面文案以程序内实际显示为准（支持中英文切换，右上角 Language 下拉）。*
