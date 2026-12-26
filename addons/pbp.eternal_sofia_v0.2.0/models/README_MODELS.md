# Model file placement directory / Models directory

> **Bilingual edition / 双语版本**：本文件英文译文在前、中文原文在后；译文为机器辅助参考译文，若与中文原文有歧义，以中文原文为准。
> The English translation appears first, followed by the original Chinese text. The translation is machine-assisted for reference; the Chinese original prevails.


This mod is **not packaged or distributed** GGUF large model weights (approximately 1.9–2.1 GB each).
Please put one (or both) of the following two Q8_0 quantization files into this directory:

- `Qwen3.5-2B-Q8_0.gguf` (high precision, about 1.92 GB, corresponding to the plug-in pbp.llm.model_qwen35_2b)
- `Qwen3-1.7B-Q8_0.gguf` (low memory/faster, about 2.07 GB, corresponding to the plug-in pbp.llm.model_qwen3_17b)

## Multi-level search (just put it in the right position)

The model manager will search in the following order, and it will take effect as soon as it is found to avoid repeatedly occupying the disk:

1. This directory: `pbp.eternal_sofia_v0.0.1/models/`
2. `models/gguf/` in the module directory
3. Module root directory (directly the same level as manifest.json)
4. The parent directory of the module (the folder where the plug-in module is located, that is, the same level as bkt_app)
5. `models/`, `models/gguf/` of the parent directory
6. Go up multiple levels (up to 4 levels) of `models/`, `models/gguf/`

> The copyright of model weights belongs to the original author. This module only provides loading and calling capabilities.
> When GGUF is not placed: deterministic rule reporting, file import, and office export are all normal,
> Only "AI Polish" is unavailable and automatically downgraded to template direct export.

---

<!-- ===== 中文原文 / Original Chinese Text ===== -->

# 模型文件放置目录 / Models directory

本模组**不打包、不分发** GGUF 大模型权重（每个约 1.9–2.1 GB）。
请把以下两个 Q8_0 量化文件之一（或全部）放到本目录：

- `Qwen3.5-2B-Q8_0.gguf`  （高精度，约 1.92 GB，对应插件 pbp.llm.model_qwen35_2b）
- `Qwen3-1.7B-Q8_0.gguf`  （低内存/更快，约 2.07 GB，对应插件 pbp.llm.model_qwen3_17b）

## 多级搜索（放对一个位置即可）

模型管理器会按以下顺序搜索，找到即生效，避免重复占用磁盘：

1. 本目录：`pbp.eternal_sofia_v0.0.1/models/`
2. 模组目录下的 `models/gguf/`
3. 模组根目录（直接和 manifest.json 同级）
4. 模组的父目录（外挂模组所在文件夹，即 bkt_app 同级）
5. 父目录的 `models/`、`models/gguf/`
6. 再向上多级（最多 4 层）的 `models/`、`models/gguf/`

> 模型权重版权归原作者所有，本模组仅提供加载与调用能力。
> 未放置 GGUF 时：确定性规则报告、文件导入、办公导出全部正常，
> 仅“AI 润色”不可用并自动降级为模板直出。
