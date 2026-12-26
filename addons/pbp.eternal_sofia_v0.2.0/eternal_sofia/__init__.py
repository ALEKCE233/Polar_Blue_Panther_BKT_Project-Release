"""
Eternal-Sofia 离线推理引擎（pbp.eternal_sofia）
=================================================
PBP-BKT 的离线 LLM 推理引擎 Addon。

红线（v0.0.1 硬约束）：
* 学情结论全部由确定性规则映射层 rule_mapper 产生，LLM 只做语言润色；
* 纯离线，无外网请求；
* 推理子进程只监听 127.0.0.1:5010；
* 禁用 Addon 时必须停止子进程、释放端口。

本包只依赖 Python 标准库；llama-cpp-python / docx / openpyxl / python-pptx
等重依赖在便携 Python 子进程中按需加载，缺失时优雅降级，绝不令主程序崩溃。
"""

__addon_id__ = "pbp.eternal_sofia"
__version__ = "0.0.1"
__namespace__ = "pbp.addons.eternal_sofia"
