# -*- coding: utf-8 -*-
"""
verify_eternal_sofia.py
=======================
Eternal-Sofia 离线 LLM 模组验收脚本（无外网依赖）。

覆盖企划 §8 验收：
  E1 manifest 合规 / E2 模型注册 / E4 流式协议(mock) / E5 裸核 / E6 禁用即停
  E7 规则映射 / E8 输出校验 / E9 结论随数据交换
  E10 GPU 无 N 卡灰锁 / E11 勾选 GPU 且环境兼容时 n_gpu_layers=-1 /
  E12 CUDA 失败自动回退 CPU（含 AVX-512 非法指令识别）
  E13 本机 Python 三级探测优先 / E14 便携环境兜底与🛡️文案 / E15 全不可用锁定与❌文案
  M1/M3 模型插件注册与 no_mtp / M4 多 GGUF 下拉切换与自动识别
  R1 xlsx 解析（openpyxl 可用时）
  O1/O2/O3/O5 办公生成与可打开（库可用时）
  X2 离线(无第三方网络) / X3 仅监听 127.0.0.1 / X5 插件不反向 import 引擎

用法：
    python verify_eternal_sofia.py            # 跳过 mock 服务
    python verify_eternal_sofia.py --server   # 额外启动 mock 推理服务做协议自检
退出码：0 全部硬检查通过；1 存在失败。
"""
import base64
import importlib
import io
import json
import os
import re
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

results = []


def check(code, name, ok, detail=""):
    results.append((code, name, bool(ok), detail))
    print(("[PASS]" if ok else "[FAIL]"), code, name, ("| " + detail if detail else ""))


def warn(code, name, ok, detail=""):
    print(("[WARN]" if not ok else "[ok  ]"), code, name, ("| " + detail if detail else ""))


# ---------- 简易注册中心 ----------
class MockReg:
    def __init__(self):
        self.fns = {}

    def register(self, ns, name, fn):
        self.fns[ns + "." + name] = fn

    def unregister_namespace(self, ns):
        for k in [k for k in self.fns if k.startswith(ns + ".")]:
            del self.fns[k]

    def call(self, name, *a, **k):
        return self.fns[name](*a, **k)

    def has(self, name):
        return name in self.fns


def load_plugin(reg, addon, folder, entry):
    pdir = os.path.join(ROOT, "plugins", folder)
    if pdir not in sys.path:
        sys.path.insert(0, pdir)
    mod, cls = entry.split(":")
    m = importlib.import_module(mod)
    return getattr(m, cls)(reg, addon)


def main():
    run_server = "--server" in sys.argv

    # ===== E1 manifest 合规 =====
    with open(os.path.join(ROOT, "manifest.json"), encoding="utf-8") as f:
        am = json.load(f)
    check("E1", "addon schema_version=2.4.0", str(am.get("schema_version")) == "2.4.0")
    check("E1", "addon_type=module_addon", am.get("addon_type") == "module_addon")
    check("E1", "addon_id=pbp.eternal_sofia", am.get("addon_id") == "pbp.eternal_sofia")
    check("E1", "entry_point 存在", bool(am.get("entry_point")))
    check("E1", "ui 面板声明", bool(am.get("ui", {}).get("panel")))
    check("E1", "强依赖 python_runtime",
          any(d.get("addon_id") == "pbp.python_runtime" for d in am.get("dependencies", [])))

    # 必备文件结构
    for rel in ["eternal_sofia/rule_mapper.py", "eternal_sofia/output_guard.py",
                "eternal_sofia/prompt_builder.py", "eternal_sofia/llm_server.py",
                "eternal_sofia/server_launcher.py", "eternal_sofia/client.py",
                "eternal_sofia/sandbox.py", "eternal_sofia/model_manager.py",
                "eternal_sofia/gpu_detector.py", "eternal_sofia/python_env_detector.py",
                "eternal_sofia/_py_bootstrap.py",
                "ui/panel.html", "ui/panel.js", "LICENSE"]:
        check("FS", "文件存在 " + rel, os.path.isfile(os.path.join(ROOT, rel)))

    # ===== E10–E12 GPU 硬件检测与开关（企划 §2.7）=====
    from eternal_sofia.gpu_detector import GpuDetector, MIN_CUDA_MAJOR
    gd = GpuDetector()
    hw = gd.detect()
    check("E10", "gpu_detector 返回合法硬件状态",
          hw.get("status") in ("available", "cuda_too_old", "no_nvidia_gpu",
                               "detect_failed", "no_cuda_wheel"),
          str(hw.get("status")))

    def _hw(st, available):
        return {"status": st, "available": available, "gpu_name": "Test GPU",
                "driver_version": "999.00", "cuda_version": "13.0" if available else "",
                "cuda_major": 13 if available else None,
                "min_cuda_major": MIN_CUDA_MAJOR, "message_zh": "x", "message_en": "x"}

    env_gpu = {"selected": True, "gpu_capable": True, "label_zh": "测试环境",
               "selected_candidate": {"label_zh": "测试环境", "gpu_capable": True}}
    env_nogpu = {"selected": True, "gpu_capable": False, "label_zh": "测试环境",
                 "selected_candidate": {"label_zh": "测试环境", "gpu_capable": False}}
    # 无 N 卡 / CUDA 过低 / 检测失败：无论环境如何，GPU 都必须灰锁（E10）
    for st in ("no_nvidia_gpu", "cuda_too_old", "detect_failed"):
        eff = gd.effective_status(env_gpu, hw_override=_hw(st, False))
        layers = gd.effective_n_gpu_layers(True, env_gpu, hw_override=_hw(st, False))
        check("E10", "硬件状态 %s 时 GPU 灰锁（n_gpu_layers=0）" % st,
              eff.get("available") is False and layers == 0)
    # E11：硬件可用 + 兼容 CUDA wheel：勾选 -> -1，未勾选 -> 0
    check("E11", "勾选 GPU 且环境具备兼容 CUDA wheel 时 n_gpu_layers=-1",
          gd.effective_n_gpu_layers(True, env_gpu, hw_override=_hw("available", True)) == -1
          and gd.effective_n_gpu_layers(False, env_gpu, hw_override=_hw("available", True)) == 0)
    # 硬件可用但环境无兼容 CUDA wheel（AVX-512 wheel 场景）-> no_cuda_wheel 锁 CPU
    eff_locked = gd.effective_status(env_nogpu, hw_override=_hw("available", True))
    check("E11", "硬件可用但环境无兼容 CUDA wheel 时锁 CPU(no_cuda_wheel)",
          eff_locked.get("status") == "no_cuda_wheel" and eff_locked.get("available") is False
          and gd.effective_n_gpu_layers(True, env_nogpu,
                                        hw_override=_hw("available", True)) == 0)
    # E12：双层 CUDA 失败自动回退 + 非法指令识别
    srv_src = open(os.path.join(ROOT, "eternal_sofia", "llm_server.py"),
                   encoding="utf-8").read()
    ln_src = open(os.path.join(ROOT, "eternal_sofia", "server_launcher.py"),
                  encoding="utf-8").read()
    check("E12", "服务端 GPU 初始化失败自动回退 CPU（GPU_LOAD_FAILED/GPU_FALLBACK_CPU）",
          "GPU_FALLBACK_CPU" in srv_src and "GPU_LOAD_FAILED" in srv_src)
    check("E12", "启动器整进程 CPU 重启 + 非法指令识别（CPU_INCOMPATIBLE）",
          "cpu_incompatible" in ln_src and "CPU_INCOMPATIBLE" in srv_src)
    check("E12", "识别 AVX-512 非法指令崩溃标记 0xc000001d / -1073741795",
          "0xc000001d" in srv_src and "-1073741795" in srv_src)

    # ===== E13–E15 三级 Python 环境探测（企划 §2.8）=====
    from eternal_sofia.python_env_detector import (
        PythonEnvDetector, _BOOTSTRAP, INFERENCE_MODULES)
    check("E14", "_py_bootstrap.py 引导脚本存在", os.path.isfile(_BOOTSTRAP))
    check("E13", "推理必需清单含 diskcache / jinja2（llama_cpp 硬依赖）",
          "diskcache" in INFERENCE_MODULES and "jinja2" in INFERENCE_MODULES)
    det_src = open(os.path.join(ROOT, "eternal_sofia", "python_env_detector.py"),
                   encoding="utf-8").read()
    check("E13", "AVX-512 构建与本机 CPU 兼容性判定（IsProcessorFeaturePresent）",
          "IsProcessorFeaturePresent" in det_src and "avx_incompatible" in det_src)
    check("E14", "便携就绪文案 🛡️ 存在", "🛡️" in det_src)
    check("E15", "全不可用锁定文案 ❌️ 存在", "❌️" in det_src and "GGUF 推理不可用" in det_src)
    # 真实探测（本机若有可用环境）
    det = PythonEnvDetector()
    res = det.detect()
    cands = res.get("candidates", [])
    srcs = [c.get("source") for c in cands]
    li = [i for i, s in enumerate(srcs) if s == "local"]
    pi = [i for i, s in enumerate(srcs) if s == "portable"]
    order_ok = (not pi) or (not li) or (min(li) < min(pi))
    check("E13", "候选顺序：本机优先于便携", order_ok, str(srcs))
    if res.get("selected"):
        sel = res.get("selected_candidate") or {}
        check("E13", "选中环境推理依赖齐全", bool(sel.get("inference_ready")),
              "%s %s" % (sel.get("kind"), sel.get("python_version")))
        expect = "🟢" if sel.get("source") == "local" else "🛡️"
        check("E13/E14", "状态文案与来源一致（本机🟢/便携🛡️）",
              expect in res.get("message_zh", ""), res.get("message_zh", ""))
    else:
        warn("E13", "本机/便携均无推理就绪环境（CI 常见），锁定文案路径静态核对", False)
    # offline_pkgs 必须含 diskcache wheel（llama_cache 硬依赖）
    pkgs = os.listdir(os.path.join(ROOT, "offline_pkgs"))
    check("E13", "offline_pkgs 含 diskcache wheel",
          any(n.lower().startswith("diskcache") and n.endswith(".whl") for n in pkgs))
    # requirements.txt 不得再锁死 typing_extensions 4.12.2（与 pydantic 2.13 冲突）
    req_txt = open(os.path.join(ROOT, "offline_pkgs", "requirements.txt"),
                   encoding="utf-8").read()
    check("E13", "requirements 未锁死 typing_extensions 4.12.2（避免 pydantic 冲突）",
          "typing_extensions==4.12.2" not in req_txt
          and "typing_extensions>=4.14.1" in req_txt)

    # ===== 插件 manifest 合规 =====
    expected_plugins = {
        "pbp.llm.model_qwen35_2b": ("pbp.llm.model_qwen35_2b_v0.1.0",
                                    "model_qwen35_2b.runner:Qwen35Model"),
        "pbp.llm.model_qwen3_17b": ("pbp.llm.model_qwen3_17b_v0.1.0",
                                    "model_qwen3_17b.runner:Qwen3Model"),
        "pbp.llm.reader": ("pbp.llm.reader_v0.1.0", "file_reader.runner:FileReader"),
        "pbp.llm.office": ("pbp.llm.office_v0.1.0", "office_writer.runner:OfficeWriter"),
    }
    for pid, (folder, entry) in expected_plugins.items():
        mp = os.path.join(ROOT, "plugins", folder, "manifest.json")
        ok = os.path.isfile(mp)
        if ok:
            d = json.load(open(mp, encoding="utf-8"))
            ok = (d.get("plugin_type") == "assembly_plugin" and
                  d.get("plugin_id") == pid and d.get("host_addon") == "pbp.eternal_sofia"
                  and d.get("entry_point") == entry and
                  bool(d.get("registry_namespace")) and bool(d.get("ui", {}).get("panel")))
            forbidden = [k for k in ("dependencies", "compat_app", "supported_plugins")
                         if k in d]
            check("E1", "plugin %s 合规" % pid, ok and not forbidden,
                  ("非法字段:" + ",".join(forbidden)) if forbidden else "")
        else:
            check("E1", "plugin %s manifest 存在" % pid, False)

    # ===== E7 规则映射 =====
    from eternal_sofia import rule_mapper, output_guard
    cfg = rule_mapper.load_thresholds()
    check("E7", "0.85->熟练掌握",
          rule_mapper.map_probability(0.85, cfg["bands"])["grade_key"] == "mastered")
    check("E7", "0.55->基本掌握",
          rule_mapper.map_probability(0.55, cfg["bands"])["grade_key"] == "proficient")
    check("E7", "0.30->未掌握",
          rule_mapper.map_probability(0.30, cfg["bands"])["grade_key"] == "needs_help")

    # ===== E8 输出校验 =====
    g1 = output_guard.guard("张三课堂表现积极，对数学兴趣浓厚。", {"李四", "方程"},
                            [0.31, 0.42], "fb")
    check("E8", "越界评价拦截", not g1["ok"])
    g2 = output_guard.guard("李四在【方程】上掌握概率 0.97，非常好。", {"李四", "方程"},
                            [0.31, 0.42], "fb")
    check("E8", "编造概率拦截", not g2["ok"])
    g3 = output_guard.guard("李四在【方程】上掌握概率 0.31，尚未掌握。", {"李四", "方程"},
                            [0.31, 0.42], "fb")
    check("E8", "合规文案放行", g3["ok"])

    # ===== X3 仅监听 loopback（静态） =====
    src = open(os.path.join(ROOT, "eternal_sofia", "llm_server.py"), encoding="utf-8").read()
    bad_bind = re.search(r"0\.0\.0\.0|::\s*0", src)
    check("X3", "无 0.0.0.0 绑定", not bad_bind)

    # ===== X5 插件不反向 import 引擎 =====
    leak = []
    for dirpath, _, files in os.walk(os.path.join(ROOT, "plugins")):
        for fn in files:
            if fn.endswith(".py"):
                txt = open(os.path.join(dirpath, fn), encoding="utf-8").read()
                if re.search(r"^\s*(from|import)\s+eternal_sofia", txt, re.M):
                    leak.append(os.path.join(dirpath, fn))
    check("X5", "插件不 import 引擎内部", not leak, ";".join(leak))

    # ===== E2 / M1 / M3 注册 + E9 结论随数据交换 =====
    reg = MockReg()
    from eternal_sofia.addon_entry import EternalSofiaAddon
    addon = EternalSofiaAddon(reg, None)
    addon.on_load()
    m35 = load_plugin(reg, addon, "pbp.llm.model_qwen35_2b_v0.1.0",
                      "model_qwen35_2b.runner:Qwen35Model"); m35.on_load()
    m3 = load_plugin(reg, addon, "pbp.llm.model_qwen3_17b_v0.1.0",
                     "model_qwen3_17b.runner:Qwen3Model"); m3.on_load()
    rd = load_plugin(reg, addon, "pbp.llm.reader_v0.1.0",
                     "file_reader.runner:FileReader"); rd.on_load()
    of = load_plugin(reg, addon, "pbp.llm.office_v0.1.0",
                     "office_writer.runner:OfficeWriter"); of.on_load()

    # E10/E13：五个环境/GPU 接口全部注册
    for iface in ("detect_gpu", "get_gpu_status", "set_gpu_pref",
                  "detect_python_env", "get_env_status"):
        check("E10/E13", "接口已注册 pbp.addons.eternal_sofia." + iface,
              reg.has("pbp.addons.eternal_sofia." + iface))
    # get_status 同时返回 effective GPU / 硬件 GPU / 环境探测结果
    st = addon.get_status()
    check("E10", "get_status 含 gpu / gpu_hardware / python_env",
          isinstance(st.get("gpu"), dict) and isinstance(st.get("gpu_hardware"), dict)
          and isinstance(st.get("python_env"), dict)
          and "status" in st["gpu"] and "candidates" in st["python_env"])
    # set_gpu_pref 在 GPU 不可用时自动回落并返回 ok=False
    gp = addon.set_gpu_pref(True)
    gpu_status = st.get("gpu", {}).get("status")
    if gpu_status == "available":
        check("E11", "GPU 可用时 set_gpu_pref(True) 生效",
              gp.get("ok") is True and gp.get("effective_gpu") is True)
    else:
        check("E10", "GPU 不可用时 set_gpu_pref(True) 自动回落 CPU",
              gp.get("ok") is False and gp.get("gpu_pref") is False,
              "status=%s" % gpu_status)

    models = addon.models.list_models()
    check("E2", "两个模型 Plugin 已注册", len(models) >= 2,
          "%d 个" % len(models))
    m35meta = next((m for m in models if m["plugin_id"] == "pbp.llm.model_qwen35_2b"), {})
    check("M3", "Qwen3.5-2B 标记 no_mtp", m35meta.get("no_mtp") is True)
    m3meta = next((m for m in models if m["plugin_id"] == "pbp.llm.model_qwen3_17b"), {})
    check("M1", "Qwen3-1.7B 常规加载(no_mtp false)", m3meta.get("no_mtp") is False)

    # M4：未注册的外部 GGUF 自动识别（generic:: 前缀，通用默认参数）
    import tempfile
    models_dir = os.path.join(addon.addon_root, "models")
    os.makedirs(models_dir, exist_ok=True)
    probe_gguf = os.path.join(models_dir, "VerifyProbe-7B.gguf")
    try:
        with open(probe_gguf, "wb") as f:
            f.write(b"FAKEGGUF")
        extras = addon.models.discover_external()
        probe = next((m for m in extras if m["gguf_filename"] == "VerifyProbe-7B.gguf"), None)
        check("M4", "外部 GGUF 自动识别为 generic",
              probe is not None and probe.get("generic") is True
              and probe.get("plugin_id") == "generic::VerifyProbe-7B.gguf"
              and probe.get("context_length") == 4096)
        check("M4", "find_external 按 generic id 取回且不误判注册模型",
              addon.models.find_external("generic::VerifyProbe-7B.gguf") is not None
              and addon.models.find_external("pbp.llm.model_qwen35_2b") is None)
    finally:
        if os.path.exists(probe_gguf):
            os.remove(probe_gguf)

    # 前端面板：模型切换下拉 + 加载/卸载按钮
    ui_js = open(os.path.join(ROOT, "ui", "panel.js"), encoding="utf-8").read()
    ui_html = open(os.path.join(ROOT, "ui", "panel.html"), encoding="utf-8").read()
    check("M4", "面板含模型切换下拉 esModelSel",
          "esModelSel" in ui_html and "esModelSel" in ui_js)
    check("M4", "面板切换走 load_model 并可卸载",
          "switchModel" in ui_js and "load_model" in ui_js and "esUnloadSel" in ui_html)
    # 运行环境卡片（环境状态条 + GPU 复选框 + 候选表）
    for hid in ("esEnvBar", "esEnvBarEn", "esEnvCands", "esGpuChk", "esGpuState"):
        check("E10/E13", "面板含环境/GPU 节点 " + hid, hid in ui_html and hid in ui_js)
    check("E10", "面板含三态环境条样式 ok/shield/dead",
          all(c in ui_html for c in ("es-envbar", "ok", "shield", "dead")))
    check("E10", "panel.js 渲染环境并绑定 GPU 开关",
          "renderEnvironment" in ui_js and "toggleGpu" in ui_js
          and "set_gpu_pref" in ui_js and "python_env" in ui_js)
    check("E15", "无环境时锁定模型加载按钮",
          "esLoadSel" in ui_js and "useLLM" in ui_js and "disabled" in ui_js)

    # E9：交换两个学生的数据，薄弱/预警结论必须随之交换
    def res_for(a, b):
        return {"scores": [
            {"user_id": "甲", "skill": "k", "final": a},
            {"user_id": "乙", "skill": "k", "final": b}]}
    r1 = addon.analyze(res_for(0.2, 0.9), "class", use_llm=False)
    r2 = addon.analyze(res_for(0.9, 0.2), "class", use_llm=False)
    swapped = (r1["summary"]["at_risk_students"] == ["甲"] and
               r2["summary"]["at_risk_students"] == ["乙"])
    check("E9", "结论随数据交换（模型不决定结论）", swapped)

    # E5：裸核（无模型可用时 analyze 走确定性）
    check("E5", "无模型时确定性报告可用",
          addon.analyze(res_for(0.2, 0.9), "class", use_llm=False).get("source") == "deterministic")

    # ===== R1 reader（openpyxl 可用）=====
    try:
        import openpyxl  # noqa
        have_openpyxl = True
    except Exception:
        have_openpyxl = False
    if have_openpyxl:
        import tempfile
        wb = openpyxl.Workbook(); ws = wb.active
        ws.append(["学生", "k1", "k2"]); ws.append(["甲", 1, 0]); ws.append(["乙", 0, 1])
        tp = os.path.join(tempfile.gettempdir(), "es_verify.xlsx"); wb.save(tp)
        rr = addon.read_file(tp)
        check("R1", "xlsx 解析学生×知识点",
              rr.get("ok") and rr.get("students") == ["甲", "乙"] and rr.get("items") == ["k1", "k2"],
              rr.get("summary", rr.get("error", "")))
    else:
        warn("R1", "openpyxl 缺失，跳过 xlsx 解析（便携环境安装 wheel 后可用）", False)

    # ===== O1/O2/O3/O5 office（库可用时）=====
    try:
        import docx, openpyxl, pptx  # noqa
        have_office = True
    except Exception:
        have_office = False
    data = res_for(0.2, 0.9)
    if have_office:
        for fmt, opener in (("docx", "docx"), ("xlsx", "openpyxl"), ("pptx", "pptx")):
            r = addon.write_file(data, fmt, "verify", "测试AI段", True)
            ok = r.get("ok")
            if ok:
                raw = base64.b64decode(r["b64"])
                try:
                    if fmt == "docx":
                        import docx as _d; _d.Document(io.BytesIO(raw))
                    elif fmt == "xlsx":
                        import openpyxl as _o; _o.load_workbook(io.BytesIO(raw))
                    else:
                        import pptx as _p; _p.Presentation(io.BytesIO(raw))
                    reopen = True
                except Exception as e:
                    reopen = False
                    r["error"] = "reopen: %s" % e
                check("O1/O2/O3/O5", fmt + " 生成并可重新打开", ok and reopen,
                      "%d bytes" % len(raw))
            else:
                check("O", fmt + " 生成", False, r.get("error"))
    else:
        warn("O", "docx/openpyxl/pptx 缺失，跳过办公生成（便携环境安装 wheel 后可用）", False)

    # ===== E4 / X2 mock 服务协议自检 =====
    if run_server:
        srv = os.path.join(ROOT, "eternal_sofia", "llm_server.py")
        port = 5099
        p = subprocess.Popen([sys.executable, srv, "--mock", "--port", str(port)],
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                             creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        try:
            from eternal_sofia.client import LocalLLMClient
            c = LocalLLMClient("127.0.0.1", port, timeout=30)
            h = {}
            for _ in range(30):
                h = c.health(timeout=1)
                if h.get("status") == "ok":
                    break
                time.sleep(0.5)
            check("E4", "mock 健康检查", h.get("status") == "ok")
            msgs = [{"role": "user", "content": "测试"}]
            ns = c.chat(msgs)
            check("E4", "非流式返回", ns.get("ok") and bool(ns.get("text")))
            chunks = []
            st = c.chat_stream(msgs, on_chunk=lambda d: chunks.append(d))
            check("E4", "SSE 流式返回", st.get("ok") and len(chunks) >= 1,
                  "%d chunks" % len(chunks))
        finally:
            p.terminate()
            try:
                p.wait(timeout=5)
            except Exception:
                subprocess.run(["taskkill", "/PID", str(p.pid), "/T", "/F"],
                               capture_output=True)
            time.sleep(1)
            import socket
            sk = socket.socket(); sk.settimeout(0.5)
            check("E6", "停止后端口释放", sk.connect_ex(("127.0.0.1", port)) != 0)

    # ===== S1–S7 v2.4.1 思考开关 + SSE 流式 + 随流守卫（企划 §2.9）=====
    check("S1", "Qwen3.5-2B supports_thinking=True", m35meta.get("supports_thinking") is True)
    check("S1", "Qwen3-1.7B supports_thinking=False", m3meta.get("supports_thinking") is False)

    # 前端 content 内联思考标记切分（含跨 token 边界）
    from eternal_sofia.client import ThinkStreamSplitter
    sp = ThinkStreamSplitter()
    pieces = []
    for seg in ["<think>我先想", "想", "</think>正文", "继续"]:
        pieces += sp.feed(seg)
    pieces += sp.flush()
    think_txt = "".join(t for k, t in pieces if k == "think")
    answer_txt = "".join(t for k, t in pieces if k == "answer")
    check("S2", "ThinkStreamSplitter 内联标记正确分离（含跨边界）",
          "我先想想" in think_txt and "正文继续" in answer_txt and "<think" not in answer_txt,
          "think=%r answer=%r" % (think_txt, answer_txt))

    # 服务端原始流切分（start_in_think=True：续写思考→闭合→正文）
    from eternal_sofia import llm_server
    rsp = llm_server._RawThinkSplitter(True)
    raw_pieces = []
    for seg in ["推理中", "</think>正式", "答案"]:
        raw_pieces += rsp.feed(seg)
    raw_pieces += rsp.flush()
    raw_think = "".join(t for k, t in raw_pieces if k == "think")
    raw_ans = "".join(t for k, t in raw_pieces if k == "answer")
    check("S2", "_RawThinkSplitter 起始思考态正确切分",
          "推理中" in raw_think and "正式答案" in raw_ans and "</think>" not in raw_ans)

    # 自渲染思考开关（绕开 0.3.35 不支持 chat_template_kwargs）静态核对
    check("S3", "render_chat_prompt 自渲染函数存在",
          callable(getattr(llm_server, "render_chat_prompt", None)))
    check("S3", "原始流走 create_completion + tokenize(special=True) + Jinja 自渲染",
          "create_completion" in srv_src and "special=True" in srv_src
          and "jinja2" in srv_src.lower() and "enable_thinking" in srv_src)
    check("S3", "reasoning_content 思考通道 + 正文 content 通道",
          "reasoning_content" in srv_src)

    BKT_FIX = {"scores": [
        {"user_id": "S1", "skill": "加法", "final": 0.31, "score": 31, "grade": "needs_help"},
        {"user_id": "S2", "skill": "加法", "final": 0.42, "score": 42, "grade": "needs_help"},
    ]}

    def _collect(gen):
        evs, result = [], None
        for ev in gen:
            evs.append(ev)
            if ev.get("type") == "output_end":
                result = ev.get("result")
        return evs, result

    def _has(evs, t):
        return any(e.get("type") == t for e in evs)

    class _FakeClient:
        def __init__(self, mode):
            self.mode = mode
        def stream_events(self, messages, model=None, max_tokens=600,
                          enable_thinking=None, **kw):
            if self.mode == "thinkonly" and enable_thinking is True:
                yield {"kind": "think", "text": "我反复起草，数着字数，不收尾。"}
                yield {"kind": "finish", "finish_reason": "length"}
            elif self.mode == "thinkonly":
                yield {"kind": "answer", "text": "全班共 2 名学生，平均掌握概率 0.36，未掌握。"}
                yield {"kind": "answer", "text": "薄弱知识点为加法，重点关注 S1。"}
                yield {"kind": "finish", "finish_reason": "stop"}
            elif self.mode == "banned":
                yield {"kind": "answer", "text": "该生很聪明，学习态度积极"}
                yield {"kind": "answer", "text": "，后续原文应只进原始框。"}
                yield {"kind": "finish", "finish_reason": "stop"}
            else:
                yield {"kind": "answer", "text": "正常报告，无越界词。"}
                yield {"kind": "finish", "finish_reason": "stop"}

    class _FakeLauncher:
        def __init__(self, mode):
            self.mode = mode; self.host = "127.0.0.1"; self.port = 5010
        def status(self):
            return {"running": True, "host": self.host, "port": self.port, "mode": "llm"}
        def client(self):
            return _FakeClient(self.mode)

    real_launcher = addon.launcher
    real_models = addon.models
    addon.models = type("M", (), {"list_models": lambda self: [
        {"plugin_id": "pbp.llm.model_qwen35_2b", "current": True, "supports_thinking": True}]})()
    try:
        # S4：确定性路径（服务未运行）：facts/output_start/output_chunk/output_end，无思考
        addon.launcher = type("L", (), {
            "status": lambda self: {"running": False},
            "client": lambda self: None})()
        evs_det, _ = _collect(addon.analyze_stream(BKT_FIX, "class", None, None, True, False))
        check("S4", "确定性事件序列 facts/output_start/output_chunk/output_end",
              _has(evs_det, "facts") and _has(evs_det, "output_start")
              and _has(evs_det, "output_chunk") and _has(evs_det, "output_end")
              and not _has(evs_det, "think_start"))

        # S5：思考预算耗尽只产思考→自动免思考补正文
        addon.launcher = _FakeLauncher("thinkonly")
        evs_rc, res_rc = _collect(
            addon.analyze_stream(BKT_FIX, "class", "pbp.llm.model_qwen35_2b", None, True, True))
        out_txt = "".join(e.get("text", "") for e in evs_rc if e.get("type") == "output_chunk")
        check("S5", "思考截断后自动免思考补正文（think 开合 + 正文非空 + llm_guarded）",
              _has(evs_rc, "think_start") and _has(evs_rc, "think_end")
              and bool(out_txt) and res_rc.get("source") == "llm_guarded"
              and res_rc.get("llm_truncated") is True and res_rc.get("guard", {}).get("ok"),
              "out=%r" % out_txt[:60])

        # S6：随流硬守卫整体回滚（违规块不进正式输出，原文进原始框）
        addon.launcher = _FakeLauncher("banned")
        evs_g, res_g = _collect(
            addon.analyze_stream(BKT_FIX, "class", "pbp.llm.model_qwen35_2b", None, True, False))
        visible = "".join(e.get("text", "") for e in evs_g if e.get("type") == "output_chunk")
        raw_txt = "".join(e.get("text", "") for e in evs_g if e.get("type") == "output_raw_chunk")
        check("S6", "随流守卫触发一次、整体换模板、原文进原始框",
              sum(1 for e in evs_g if e.get("type") == "guard_triggered") == 1
              and visible == "" and "聪明" in raw_txt and "态度" in raw_txt
              and "后续原文" in raw_txt and res_g.get("source") == "fallback_after_guard")
    finally:
        addon.launcher = real_launcher
        addon.models = real_models

    # S7：面板静态核对：思考按钮 / 独立思考面板 / 原始输出 AI 警示 / 流式通道
    check("S7", "面板含可开关思考按钮与独立思考面板",
          "esThinkBtn" in ui_html and "esThinkPanel" in ui_html
          and "toggleThink" in ui_js and "supports_thinking" in ui_js)
    check("S7", "原始输出窗口含 AI 生成/未校验警示（中英）",
          "AI-generated" in ui_html and "AI 生成" in ui_html)
    check("S7", "前端走 PBPAddon.stream 流式通道",
          "PBPAddon.stream" in ui_js and "analyze_stream" in ui_js)

    # llama_cpp 仅提示（非硬失败）
    env = addon.launcher.environment()
    warn("ENV", "llama_cpp 可用", env["llama_cpp_available"],
         "缺失时模型润色降级，确定性报告不受影响")

    failed = [r for r in results if not r[2]]
    print("\n========================")
    print("硬检查：%d 项，通过 %d，失败 %d" % (len(results), len(results) - len(failed), len(failed)))
    print("========================")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
