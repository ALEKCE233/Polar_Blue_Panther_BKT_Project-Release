# -*- coding: utf-8 -*-
"""
verify_engine.py —— 官方模组基准回归引擎（module-addons / verify）
------------------------------------------------------------------
用途：用「官方基线 Python」对给定 payload 计算 BKT 基准结果（result + warn），
输出 JSON 供前端 JS 引擎一致性对比（容差 1e-6）。
环境：
  · 系统 Python 3.12.x（amd64，含 flask/numpy）—— 或
  · 本模组内便携 Python python-3.12.0-embed-amd64（先安装 offline_pkgs 依赖）
用法：
  python verify_engine.py <payload.json> [<out.json>]
  out 缺省 = payload 同目录下 verify_out.json
退出码：0=成功；1=参数错误；2=环境不可用；3=计算失败
"""
import os
import sys
import json

PAYLOAD_ARG = "payload.json"


def _load_engine(here):
    """加载 BKT 基准引擎：从本目录向上搜索 bkt_core.py 所在源码目录。"""
    up = os.path.dirname(here)          # module-addons
    up2 = os.path.dirname(up)           # 项目根（new-chat）
    candidates = [
        here,
        os.path.join(here, "bkt_app"),
        os.path.join(here, "bkt_app_v200", "bkt_app"),
        up,
        os.path.join(up, "bkt_app"),
        os.path.join(up, "bkt_app_v200", "bkt_app"),
        up2,
        os.path.join(up2, "bkt_app"),
        os.path.join(up2, "bkt_app_v200", "bkt_app"),
    ]
    for c in candidates:
        if os.path.isfile(os.path.join(c, "bkt_core.py")):
            sys.path.insert(0, c)
            return c
    return None


def main():
    if len(sys.argv) < 2:
        print("[verify_engine] 用法: python verify_engine.py <payload.json> [out.json]")
        return 1
    payload_path = sys.argv[1]
    out_path = sys.argv[2] if len(sys.argv) > 2 else (
        os.path.join(os.path.dirname(os.path.abspath(payload_path)), "verify_out.json"))
    if not os.path.isfile(payload_path):
        print("[verify_engine] payload 不存在: %s" % payload_path)
        return 1
    here = os.path.dirname(os.path.abspath(__file__))
    src_dir = _load_engine(here)
    if src_dir is None:
        print("[verify_engine] 未找到 bkt_core.py（把 verify 放到程序源码旁）")
        return 2
    try:
        import registry as REG
    except ImportError as e:
        print("[verify_engine] 环境不可用（导入 registry 失败: %s）。" % e)
        print("  方案 A：安装 Python 3.12 + flask/numpy；")
        print("  方案 B：使用模组内便携 Python（先安装 offline_pkgs 依赖）。")
        return 2
    REG.autoload(("state", "bkt_core"))
    try:
        with open(payload_path, "r", encoding="utf-8") as f:
            payload = json.load(f)
    except Exception as e:
        print("[verify_engine] payload 解析失败: %s" % e)
        return 1
    try:
        res = REG.call("bkt.stats", payload)
        warn = REG.call("bkt.warn", payload, res)
    except Exception as e:
        print("[verify_engine] 计算失败: %s" % e)
        return 3
    out = {
        "engine": "python-baseline",
        "engine_version": "2.0.0",
        "payload": os.path.basename(payload_path),
        "result": res,
        "warn": warn,
    }
    try:
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False, indent=1)
    except Exception as e:
        print("[verify_engine] 输出写入失败: %s" % e)
        return 3
    print("[verify_engine] OK -> %s（scores=%d）" % (out_path, len(res["scores"])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
