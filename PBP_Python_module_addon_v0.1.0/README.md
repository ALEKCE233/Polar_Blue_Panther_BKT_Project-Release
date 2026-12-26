# PBP_Python_module_addon v0.1.0

> **Bilingual edition / 双语版本**：本文件英文译文在前、中文原文在后；译文为机器辅助参考译文，若与中文原文有歧义，以中文原文为准。
> The English translation appears first, followed by the original Chinese text. The translation is machine-assisted for reference; the Chinese original prevails.


## Module Introduction
PBP portable Python operating environment (underlying guarantee module) provides the Python 3.12 environment required for running BKT on a blank machine without deployment.

## Architecture
```
PBP_Python_module_addon_v0.1.0/
├── manifest.json              # v2.4.0 Addon 清单
├── README.md                  # 本文件
├── python_runtime/
│   ├── __init__.py
│   ├── runner.py              # 入口类 PythonRuntime
│   └── _guard.py              # 守护子程序（保持文件占用）
├── python-3.12.0-embed-amd64/ # 便携 Python 3.12.0 (win_amd64)
└── offline_pkgs/              # 预编译 wheel 包
```

## Features
- **base (bottom) module**: can_disable=false, cannot be hot-swapped, cannot be turned off
- **Strict version binding**: compat_app `>=2.4.0,<2.5.0`, only compatible with v2.4.0
- **Safe mode automatically enabled**: Automatically switch to this module when the system Python is unavailable
- **Runtime Protection**: The daemon subroutine keeps the file handle occupied and prevents it from being deleted at runtime.
- **Process-level temporary environment**: Do not modify system PATH, do not write to the registry

## Usage
1. Place this directory in `bkt_app_v240/addons/` or its parent directory
2. Automatically identify and load the main program when it starts
3. The Pre-test card will display the "⭐Official official" mark

## Dependencies
- Python 3.12.0 (win_amd64) embed
- flask, numpy, pandas, scipy, scikit-learn, pyBKT, werkzeug, requests

## License
MIT License

---

<!-- ===== 中文原文 / Original Chinese Text ===== -->

# PBP_Python_module_addon v0.1.0

## 模组简介
PBP 便携 Python 运行环境（底层保障模组），提供空白机器免部署运行 BKT 所需的 Python 3.12 环境。

## 架构
```
PBP_Python_module_addon_v0.1.0/
├── manifest.json              # v2.4.0 Addon 清单
├── README.md                  # 本文件
├── python_runtime/
│   ├── __init__.py
│   ├── runner.py              # 入口类 PythonRuntime
│   └── _guard.py              # 守护子程序（保持文件占用）
├── python-3.12.0-embed-amd64/ # 便携 Python 3.12.0 (win_amd64)
└── offline_pkgs/              # 预编译 wheel 包
```

## 特性
- **base（底层）模组**：can_disable=false，不可热插拔，不可关闭
- **严格版本绑定**：compat_app `>=2.4.0,<2.5.0`，仅兼容 v2.4.0
- **安全模式自动启用**：系统 Python 不可用时自动切换本模组
- **运行时保护**：守护子程序保持文件句柄占用，防止运行时删除
- **进程级临时环境**：不修改系统 PATH，不写注册表

## 使用方式
1. 将本目录放在 `bkt_app_v240/addons/` 或其父目录
2. 主程序启动时自动识别并加载
3. Pre-test 卡片会显示"⭐Official 官方"标记

## 依赖
- Python 3.12.0 (win_amd64) embed
- flask, numpy, pandas, scipy, scikit-learn, pyBKT, werkzeug, requests

## 许可
MIT License
