# -*- coding: utf-8 -*-
"""
llm_server.py
=============
Eternal-Sofia 推理子进程：在便携 Python 中运行，只监听 127.0.0.1:5010。

* 提供 OpenAI 兼容接口：GET /health、GET /v1/models、POST /v1/chat/completions；
* 支持 stream=true 的 SSE 流式输出；
* 重依赖 llama_cpp 延迟导入；--mock 为无模型的协议自检模式（不产出真实学情结论）；
* 纯标准库 HTTP 层，避免额外依赖 flask；
* 红线：只绑定 127.0.0.1，不访问外网，不操作 DOM/文件，只做计算。

用法（由 server_launcher 拉起，不建议手动运行）：
    python llm_server.py --model <gguf> --host 127.0.0.1 --port 5010 \
        --context 8192 --threads 4 --gpu-layers 0 [--no-mtp] [--mock]
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

# 白板老机型（Haswell i3-4170 / 老版 Win10 等）兼容：llama_cpp 底层 OpenMP(vcomp140)/
# ggml 运行库在 import 时即初始化线程池，偶发 access violation reading 0x0。
# 必须在 import llama_cpp 之前设置，故放在模块最顶部。
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
os.environ.setdefault("OMP_WAIT_POLICY", "passive")

def _preload_llama_dlls():
    """白板老机型修复（v0.2.1）：llama_cpp 包内部 _ctypes_extensions 用
    winmode=RTLD_GLOBAL(=0) 加载 llama.dll。在干净老版 Win10（i3-4170）上，
    winmode=0 会让 llama.dll 的依赖 ggml*.dll 走错 DLL 搜索路径，导致
    llama_backend_init() 访问空指针（access violation reading 0x0）；而 Python
    默认（不传 winmode，安全搜索）加载则一切正常。

    修复办法：在 import llama_cpp 之前，按依赖顺序用 Python 默认（安全）winmode
    把 lib 目录里的 ggml-base / ggml-cpu / ggml / llama / mtmd 全部预载进进程。
    之后包再以 winmode=0 CDLL llama.dll 时，Windows 按模块名命中已加载实例，
    不再走偏路径。返回实际生效的 lib 目录（或 None）。
    """
    import ctypes
    for p in list(sys.path):
        if not p:
            continue
        lib = os.path.join(p, "llama_cpp", "lib")
        if os.path.exists(os.path.join(lib, "llama.dll")):
            try:
                os.add_dll_directory(lib)
                # 按依赖顺序预载；ggml-base -> ggml-cpu -> ggml -> llama -> mtmd
                for name in ("ggml-base.dll", "ggml-cpu.dll", "ggml.dll",
                             "llama.dll", "mtmd.dll"):
                    full = os.path.join(lib, name)
                    if os.path.exists(full):
                        # 不传 winmode，走 Python 3.8+ 默认安全搜索（DLL 同目录优先）
                        ctypes.CDLL(full)
                print("[llm_server] preloaded llama DLLs from:", lib,
                      file=sys.stderr)
                return lib
            except Exception as e:
                print("[llm_server] preload attempt failed for", lib,
                      ":", e, file=sys.stderr)
                continue
    return None


_PRELOADED_LIB = _preload_llama_dlls()

LLM = None
MODEL_PATH = None
ARGS = None
DEVICE = "cpu"          # 实际运行设备：cpu / gpu
ACTUAL_GPU_LAYERS = 0   # 实际生效的 n_gpu_layers


def _new_llama(llama_cls, kwargs, no_mtp, mmproj=None):
    """构造 Llama；Qwen3.5 混合架构需要跳过 MTP 层；mmproj 非空时挂载多模态视觉投影器。"""
    def _build(extra=None):
        k = dict(kwargs)
        if extra:
            k.update(extra)
        if no_mtp:
            for name in ("enable_mtp", "enable_mtp_module"):
                try:
                    return llama_cls(**dict(k, **{name: False}))
                except TypeError:
                    continue
                except Exception:
                    # 该参数不是 TypeError 的其它错误，交回默认构造再试一次
                    break
        return llama_cls(**k)
    if mmproj:
        # Qwen2-VL / Qwen2.5-VL / Qwen3-VL 的视觉投影器架构与 LLaVA 不同，
        # 必须用 Qwen25VLChatHandler；误用 Llava15 会在喂图时编码错误/崩溃。
        low = os.path.basename(str(kwargs.get("model_path", ""))).lower().replace("-", "").replace("_", "")
        is_qwen_vl = ("qwen" in low and "vl" in low)
        handler_cls = None
        if is_qwen_vl:
            try:
                from llama_cpp.llama_chat_format import Qwen25VLChatHandler
                handler_cls = Qwen25VLChatHandler
            except Exception:
                handler_cls = None
        if handler_cls is None:
            try:
                from llama_cpp.llama_chat_format import Llava15ChatHandler
                handler_cls = Llava15ChatHandler
            except Exception:
                handler_cls = None
        if handler_cls is not None:
            try:
                return _build({"chat_handler": handler_cls(
                    clip_model_path=mmproj, verbose=False)})
            except Exception:
                pass
        # 旧版 llama_cpp：直接接受 mmproj_path
        try:
            return _build({"mmproj_path": mmproj})
        except Exception:
            pass
    return _build()


def _message_text(m):
    """把单条消息 content 压成纯文本。多模态 content 是 list（text/image_url 片段），
    只取其中的 text 片段；直接 join 一个 list 会抛
    'sequence item 0: expected str instance, list found'。"""
    c = m.get("content", "")
    if isinstance(c, str):
        return c
    if isinstance(c, list):
        parts = []
        for it in c:
            if isinstance(it, dict) and it.get("type") == "text":
                parts.append(str(it.get("text", "")))
        return "\n".join(parts)
    return ""


def _messages_have_image(messages):
    """OpenAI 风格多模态消息中是否含 image_url（视觉输入）。"""
    for m in messages or []:
        c = m.get("content")
        if isinstance(c, list):
            for it in c:
                if isinstance(it, dict) and it.get("type") == "image_url":
                    return True
    return False


# 非法指令（AVX-512 构建跑在无 AVX-512 的 CPU 上会触发）的识别特征
_CPU_ILLEGAL_MARKERS = ("0xc000001d", "illegal instruction", "-1073741795")
# GPU 相关错误的识别特征（含非法指令——CUDA wheel 常因 CPU 指令集问题在上下文构造时崩溃）
_GPU_ERR_KEYWORDS = ("cuda", "gpu", "ggml", "device", "offload", "vram",
                     "0xc000001d", "illegal instruction", "-1073741795")


def _is_illegal_instruction(msg):
    low = str(msg).lower()
    return any(m in low for m in _CPU_ILLEGAL_MARKERS)


def load_model(args):
    """延迟加载 llama_cpp；失败抛异常（由调用方记录）。

    GPU 容错（企划 §2.7）：请求 GPU（n_gpu_layers != 0）但 CUDA 初始化失败时，
    自动以 n_gpu_layers=0 重建 CPU 模型，并打印 GPU_FALLBACK_CPU 哨兵行。
    CPU 重试若仍触发非法指令（0xc000001d），说明该 wheel 为 AVX-512 构建而
    本机 CPU 不支持，抛出带 CPU_INCOMPATIBLE 标记的明确错误（不可再重试）。
    """
    global DEVICE, ACTUAL_GPU_LAYERS
    try:
        from llama_cpp import Llama
    except Exception as e:  # pragma: no cover - 依赖缺失路径
        raise RuntimeError(
            "无法导入 llama_cpp，请确认运行环境已安装 llama_cpp_python 预编译 wheel"
            "（本机 Python 用 pip 安装；便携环境由模组自动解压 offline_pkgs）。原始错误：%s" % e
        )
    base = {
        "model_path": args.model,
        "n_ctx": int(args.context),
        "n_threads": int(args.threads),
        "verbose": False,
    }
    want_gpu = int(args.gpu_layers) != 0
    if want_gpu:
        kwargs = dict(base, n_gpu_layers=int(args.gpu_layers))
        try:
            llm = _new_llama(Llama, kwargs, bool(args.no_mtp), getattr(args, "mmproj", None))
            DEVICE = "gpu"
            ACTUAL_GPU_LAYERS = int(args.gpu_layers)
            print("DEVICE gpu n_gpu_layers=%d" % int(args.gpu_layers), flush=True)
            return llm
        except Exception as e:
            msg = str(e)
            print("GPU_LOAD_FAILED: %s" % msg[:500], flush=True)
            # 与 CUDA/GPU 无关的错误（模型损坏等）直接抛出
            low = msg.lower()
            if not any(k in low for k in _GPU_ERR_KEYWORDS):
                raise
            print("GPU_FALLBACK_CPU: CUDA 初始化失败，已自动切换为 CPU 模式。", flush=True)
    kwargs = dict(base, n_gpu_layers=0)
    try:
        llm = _new_llama(Llama, kwargs, bool(args.no_mtp), getattr(args, "mmproj", None))
    except Exception as e:
        if _is_illegal_instruction(e):
            # 典型：CUDA wheel 以 AVX-512 编译，本机 CPU 无 AVX-512 → 上下文构造即崩
            print("CPU_INCOMPATIBLE: llama_cpp 构建与本机 CPU 不兼容（疑似 AVX-512 指令集）。",
                  flush=True)
            raise RuntimeError(
                "llama_cpp 构建与本机 CPU 不兼容（构造上下文时触发非法指令 0xc000001d，"
                "常见于该 wheel 为 AVX-512 构建而本机 CPU 不支持 AVX-512）。"
                "请更换与本机 CPU 兼容的 llama_cpp 预编译 wheel（CPU 版或 AVX2 构建的 CUDA 版）。"
                "原始错误：%s" % e
            )
        # 老 CPU/老 Windows 上 ggml backend 初始化偶发 access violation（非非法指令）：
        # 通常是 OpenMP 线程池/CPU 拓扑探测在老机型上读 NULL。强制 OMP_NUM_THREADS=1
        # 并以单线程重建一次；仍失败再抛出。
        if "access violation" in str(e).lower() and int(base.get("n_threads", 0)) != 1:
            print("CPU_AV_RETRY: llama_backend_init 访问违例，强制单线程 n_threads=1 重试。", flush=True)
            os.environ["OMP_NUM_THREADS"] = "1"
            retry_kwargs = dict(kwargs, n_threads=1)
            llm = _new_llama(Llama, retry_kwargs, bool(args.no_mtp), getattr(args, "mmproj", None))
            base["n_threads"] = 1
        else:
            raise
    DEVICE = "cpu"
    ACTUAL_GPU_LAYERS = 0
    print("DEVICE cpu n_gpu_layers=0", flush=True)
    return llm


def mock_completion(prompt):
    """协议自检用的确定性占位文本（不代表真实学情，面板仍会走 output_guard）。"""
    return ("[协议自检] 推理服务链路正常；学情结论请以系统确定性规则判定为准，"
            "请结合系统给出的薄弱知识点进行针对性辅导。")


# v2.4.1：llama_cpp 0.3.35 的 create_chat_completion 不接受 chat_template_kwargs，
# 无法把 Qwen3/Qwen3.5 内嵌模板的 enable_thinking 打开（默认会渲染成
# "<think>\n\n</think>\n\n" 的关闭思考前缀）。这里改用模型自带 Jinja 模板自行渲染
# 对话前缀（显式传 enable_thinking），再走底层 create_completion，保证思考开关在
# 旧版 llama_cpp 上也能生效。渲染/推理失败时由调用方回退到原始 chat 路径。
def render_chat_prompt(llm, messages, enable_thinking):
    """用模型内嵌 tokenizer.chat_template 渲染带 generation 前缀的对话文本。"""
    template = None
    try:
        template = llm.metadata.get("tokenizer.chat_template")
    except Exception:
        template = getattr(llm, "chat_template", None)
    if not template:
        raise RuntimeError("model has no tokenizer.chat_template")
    from jinja2 import Environment, BaseLoader, StrictUndefined

    def _raise(msg):
        raise RuntimeError("chat template error: %s" % msg)

    env = Environment(loader=BaseLoader(), undefined=StrictUndefined,
                      autoescape=False, trim_blocks=False, lstrip_blocks=False)
    env.globals["raise_exception"] = _raise
    tpl = env.from_string(template)
    return tpl.render(
        messages=messages,
        add_generation_prompt=True,
        enable_thinking=bool(enable_thinking),
        tools=None,
        tool_choices=None,
        tool_choice=None,
        add_vision_id=None,
        bos_token="",
        eos_token="<|im_end|>",
    )


def _estimate_tokens(text):
    """跨语言粗估 token 数：CJK 汉字约 1 token/字，其余按空白分词约 1 token/词。

    仅用于"思考是否在空转、是否过长"的熔断阈值，不参与正文统计，也不要求精确；
    中英文混排都不会高估太多。
    """
    if not text:
        return 0
    cjk = 0
    non_cjk = []
    for ch in text:
        o = ord(ch)
        if (0x4E00 <= o <= 0x9FFF) or (0x3400 <= o <= 0x4DBF):
            cjk += 1
        else:
            non_cjk.append(ch)
    return cjk + len("".join(non_cjk).split())


class _RawThinkSplitter:
    """把 create_completion 原始文本流切成 think / answer 片段。

    思考开启时，渲染前缀已以 ``<think>\\n`` 结尾，模型直接续写推理、再吐
    ``</think>`` 与正文，因此起始状态可设为 in_think=True；关闭时从正文开始。
    也兼容模型自己重复吐 <think> 开标记的情况。token 边界可能切断标记，尾部
    疑似标记前缀做缓冲，避免把半个标记送给正文。
    """
    OPEN = "<think>"
    CLOSE = "</think>"

    def __init__(self, start_in_think):
        self.buf = ""
        self.in_think = bool(start_in_think)

    def feed(self, text):
        out = []
        if not text:
            return out
        self.buf += text
        while True:
            if self.in_think:
                idx = self.buf.find(self.CLOSE)
                if idx >= 0:
                    if self.buf[:idx]:
                        out.append(("think", self.buf[:idx]))
                    self.buf = self.buf[idx + len(self.CLOSE):]
                    self.in_think = False
                    continue
                hold = len(self.CLOSE) - 1
                if len(self.buf) > hold:
                    out.append(("think", self.buf[:-hold]))
                    self.buf = self.buf[-hold:]
                break
            else:
                idx = self.buf.find(self.OPEN)
                if idx >= 0:
                    if self.buf[:idx]:
                        out.append(("answer", self.buf[:idx]))
                    self.buf = self.buf[idx + len(self.OPEN):]
                    self.in_think = True
                    continue
                hold = len(self.OPEN) - 1
                tail = self.buf[-hold:] if hold else ""
                if tail and self.OPEN.startswith(tail):
                    if len(self.buf) > hold:
                        out.append(("answer", self.buf[:-hold]))
                        self.buf = tail
                    break
                if self.buf:
                    out.append(("answer", self.buf))
                    self.buf = ""
                break
        return out

    def flush(self):
        out = []
        if self.buf:
            out.append(("think" if self.in_think else "answer", self.buf))
            self.buf = ""
        return out


class Handler(BaseHTTPRequestHandler):
    server_version = "EternalSofiaLLM/0.0.1"

    def log_message(self, *a):
        pass  # 安静运行，不打印访问日志

    def _send(self, code, obj, content_type="application/json"):
        body = obj if isinstance(obj, bytes) else json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", content_type + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path.split("?")[0] == "/health":
            self._send(200, {"status": "ok", "engine": "eternal-sofia",
                             "mock": bool(ARGS and ARGS.mock),
                             "model": MODEL_PATH or "",
                             "device": DEVICE,
                             "gpu_layers": ACTUAL_GPU_LAYERS})
        elif self.path.split("?")[0] == "/v1/models":
            self._send(200, {"object": "list", "data": [
                {"id": "eternal-sofia", "object": "model",
                 "owned_by": "pbp.eternal_sofia"}]})
        else:
            self._send(404, {"error": "not found"})

    def do_POST(self):
        if self.path.split("?")[0] != "/v1/chat/completions":
            self._send(404, {"error": "not found"})
            return
        try:
            length = int(self.headers.get("Content-Length", 0))
            payload = json.loads(self.rfile.read(length).decode("utf-8") or "{}")
        except Exception as e:
            self._send(400, {"error": "bad json: %s" % e})
            return

        stream = bool(payload.get("stream", False))
        messages = payload.get("messages", [])
        max_tokens = int(payload.get("max_tokens", 600))
        temperature = float(payload.get("temperature", 0.3))
        # 思考阶段独立硬上限（只在流式原始路径生效）：思考超过该 token 即提前结束，
        # 让客户端的“免思考补跑正文”兜底尽快接管，避免小模型在思考里反复咀嚼空转。
        max_think_tokens = payload.get("max_think_tokens")
        if max_think_tokens is not None:
            try:
                max_think_tokens = int(max_think_tokens)
                if max_think_tokens <= 0:
                    max_think_tokens = None
            except (TypeError, ValueError):
                max_think_tokens = None
        prompt = "\n".join(_message_text(m) for m in messages if isinstance(m, dict))

        # v2.4.1 思考开关：优先走“自渲染模板 + create_completion”原始路径，
        # 让 enable_thinking 在旧版 llama_cpp（0.3.35 不支持 chat_template_kwargs）
        # 上也能控制 Qwen3/Qwen3.5 的思考；失败再回退到 create_chat_completion。
        ctk = payload.get("chat_template_kwargs")
        want_think = False
        if isinstance(ctk, dict):
            want_think = bool(ctk.get("enable_thinking"))
        extra_kwargs = {}
        if isinstance(ctk, dict):
            extra_kwargs["chat_template_kwargs"] = ctk

        if ARGS.mock:
            content = mock_completion(prompt)
            if stream:
                self._sse([content], payload)
            else:
                self._full(content, payload)
            return

        if LLM is None:
            self._send(503, {"error": "model not loaded"})
            return

        # 流式：优先原始路径（可靠控制思考开关）
        if stream:
            # v0.2.0 多模态：图像消息必须走 create_chat_completion（chat_handler 处理视觉），
            # 文本裸渲染（render_chat_prompt + create_completion）不支持图像。
            if _messages_have_image(messages):
                try:
                    resp = LLM.create_chat_completion(
                        messages=messages, max_tokens=max_tokens,
                        temperature=temperature, stream=True, **extra_kwargs
                    )
                    self._sse_stream(resp)
                except TypeError:
                    resp = LLM.create_chat_completion(
                        messages=messages, max_tokens=max_tokens,
                        temperature=temperature, stream=True,
                    )
                    self._sse_stream(resp)
                except Exception as e:
                    self._send(500, {"error": "vision inference failed: %s" % e})
                return
            try:
                rendered = render_chat_prompt(LLM, messages, want_think)
                prompt_ids = LLM.tokenize(rendered.encode("utf-8"),
                                          add_bos=False, special=True)
                # Qwen3/3.5 混合推理模型推荐采样：temperature≈0.6、repeat_penalty≈1.1。
                # 原 repeat_penalty=1.0 + 低温会让小模型在长思考里陷入“逐字编号”
                # 式退化循环（如 (1)(2)(3)...），把 token 预算全部耗光、无法产出正文。
                raw = LLM.create_completion(
                    prompt=prompt_ids, stream=True, max_tokens=max_tokens,
                    temperature=0.6, top_p=0.95, top_k=40,
                    repeat_penalty=1.1,
                    stop=["<|im_end|>", "<|endoftext|>"],
                )
                self._sse_stream_raw(raw, start_in_think=want_think,
                                     max_think_tokens=max_think_tokens)
                return
            except Exception as e:  # 原始路径失败时回退，保证可用
                print("RAW_STREAM_FALLBACK: %s" % str(e)[:300], flush=True)
            try:
                resp = LLM.create_chat_completion(
                    messages=messages, max_tokens=max_tokens,
                    temperature=temperature, stream=True, **extra_kwargs
                )
                self._sse_stream(resp)
            except TypeError:
                resp = LLM.create_chat_completion(
                    messages=messages, max_tokens=max_tokens,
                    temperature=temperature, stream=True,
                )
                self._sse_stream(resp)
            except Exception as e:
                self._send(500, {"error": "inference failed: %s" % e})
            return

        # 非流式
        try:
            try:
                resp = LLM.create_chat_completion(
                    messages=messages, max_tokens=max_tokens,
                    temperature=temperature, stream=False, **extra_kwargs
                )
            except TypeError:
                # 旧版 llama_cpp 不支持 chat_template_kwargs，退化为默认参数
                resp = LLM.create_chat_completion(
                    messages=messages, max_tokens=max_tokens,
                    temperature=temperature, stream=False,
                )
            choice = (resp.get("choices", [{}]) or [{}])[0]
            msg = choice.get("message", {}) or {}
            text = msg.get("content", "")
            reasoning = msg.get("reasoning_content", "")
            self._full(text, payload, choice.get("finish_reason", "stop"),
                       reasoning=reasoning)
        except Exception as e:
            self._send(500, {"error": "inference failed: %s" % e})

    # ---- 响应构造 ----
    def _full(self, text, payload, finish_reason="stop", reasoning=""):
        message = {"role": "assistant", "content": text}
        if reasoning:
            # v2.4.1：独立思考通道（部分 llama_cpp 版本把思考放在 reasoning_content）
            message["reasoning_content"] = reasoning
        self._send(200, {
            "id": "chatcmpl-eternal",
            "object": "chat.completion",
            "model": payload.get("model", "eternal-sofia"),
            "choices": [{"index": 0,
                         "message": message,
                         "finish_reason": finish_reason or "stop"}],
        })

    def _sse(self, pieces, payload):
        self._sse_begin()
        for piece in pieces:
            self._sse_chunk(piece, payload)
        self._sse_end()

    def _sse_stream(self, resp):
        """转发真实模型流。逐块透传 content 与 reasoning_content（思考），
        并在结束时补一个 finish_reason 帧。"""
        self._sse_begin()
        last_finish = None
        for chunk in resp:
            try:
                choice = (chunk.get("choices", [{}])[0]) or {}
                delta = choice.get("delta", {}) or {}
                content = delta.get("content", "") or ""
                reasoning = delta.get("reasoning_content", "") or ""
                fr = choice.get("finish_reason")
            except Exception:
                content, reasoning, fr = "", "", None
            if content or reasoning:
                self._sse_chunk(content, {}, reasoning=reasoning)
            if fr:
                last_finish = fr
        if last_finish:
            self._sse_finish(last_finish)
        self._sse_end()

    def _sse_stream_raw(self, resp, start_in_think, max_think_tokens=None):
        """转发 create_completion 原始流，并把思考/正文拆成两条 SSE 通道。

        思考片段进 reasoning_content（仅在“查看模型原始输出/思考面板”可见），
        正文片段进 content；结束补 finish_reason 帧。

        max_think_tokens 给思考阶段一个硬上限：若思考一直不闭合（小模型被矛盾提示
        卡住、反复咀嚼），累计思考 token 达到上限即主动停止生成，finish=length。
        此时正文为空，调用方据此走“免思考补跑正文”兜底，避免 CPU 空转。
        """
        self._sse_begin()
        splitter = _RawThinkSplitter(start_in_think)
        last_finish = None
        think_tokens = 0
        think_capped = False
        try:
            think_cap = int(max_think_tokens) if max_think_tokens else None
        except (TypeError, ValueError):
            think_cap = None
        if think_cap is not None and think_cap <= 0:
            think_cap = None
        for chunk in resp:
            try:
                choice = (chunk.get("choices", [{}])[0]) or {}
                piece = choice.get("text", "") or ""
                fr = choice.get("finish_reason")
            except Exception:
                piece, fr = "", None
            if fr:
                last_finish = fr
            for kind, txt in splitter.feed(piece):
                if not txt:
                    continue
                if kind == "think":
                    self._sse_chunk("", {}, reasoning=txt)
                    if think_cap is not None and splitter.in_think:
                        think_tokens += _estimate_tokens(txt)
                        if think_tokens >= think_cap:
                            think_capped = True
                else:
                    self._sse_chunk(txt, {})
            if think_capped:
                break
        for kind, txt in splitter.flush():
            if not txt:
                continue
            if kind == "think":
                self._sse_chunk("", {}, reasoning=txt)
            else:
                self._sse_chunk(txt, {})
        if think_capped:
            # 主动终止仍在空转的推理流，释放底层生成；标记 length 触发客户端补跑。
            try:
                resp.close()
            except Exception:
                pass
            last_finish = "length"
        # 模型自行在思考处被截断（未闭合）时，finish 可能是 length，保持透传
        self._sse_finish(last_finish or "stop")
        self._sse_end()

    def _sse_begin(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Connection", "close")
        self.end_headers()

    def _sse_chunk(self, content, payload, reasoning=""):
        delta = {"role": "assistant"}
        if reasoning:
            delta["reasoning_content"] = reasoning
        if content:
            delta["content"] = content
        if not reasoning and not content:
            return
        obj = {
            "id": "chatcmpl-eternal",
            "object": "chat.completion.chunk",
            "model": payload.get("model", "eternal-sofia"),
            "choices": [{"index": 0, "delta": delta,
                         "finish_reason": None}],
        }
        self.wfile.write(("data: " + json.dumps(obj, ensure_ascii=False) + "\n\n").encode("utf-8"))
        self.wfile.flush()

    def _sse_finish(self, finish_reason):
        obj = {
            "id": "chatcmpl-eternal",
            "object": "chat.completion.chunk",
            "model": "eternal-sofia",
            "choices": [{"index": 0, "delta": {},
                         "finish_reason": finish_reason or "stop"}],
        }
        self.wfile.write(("data: " + json.dumps(obj, ensure_ascii=False) + "\n\n").encode("utf-8"))
        self.wfile.flush()

    def _sse_end(self):
        self.wfile.write(b"data: [DONE]\n\n")
        self.wfile.flush()


def main():
    global LLM, MODEL_PATH, ARGS
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=5010)
    ap.add_argument("--context", type=int, default=8192)
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--gpu-layers", dest="gpu_layers", type=int, default=0)
    ap.add_argument("--no-mtp", dest="no_mtp", action="store_true")
    ap.add_argument("--mmproj", default=None, help="多模态视觉投影器 mmproj GGUF 路径")
    ap.add_argument("--mock", action="store_true")
    args = ap.parse_args()
    ARGS = args

    # 红线：拒绝非本机绑定
    if args.host not in ("127.0.0.1", "localhost", "::1"):
        print("REFUSE: only loopback binding allowed", file=sys.stderr)
        sys.exit(2)

    if args.mock:
        MODEL_PATH = "MOCK"
        DEVICE = "cpu"
        print("DEVICE cpu n_gpu_layers=0", flush=True)
        print("Eternal-Sofia server in MOCK mode on %s:%d" % (args.host, args.port),
              flush=True)
    else:
        print("Loading model: %s" % args.model, flush=True)
        LLM = load_model(args)
        MODEL_PATH = args.model
        print("Model loaded on %s:%d" % (args.host, args.port), flush=True)

    httpd = ThreadingHTTPServer((args.host, args.port), Handler)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()


if __name__ == "__main__":
    main()
