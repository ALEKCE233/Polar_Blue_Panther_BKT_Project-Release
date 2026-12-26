# -*- coding: utf-8 -*-
"""
client.py
=========
与推理子进程（127.0.0.1:5010）通信的 HTTP 客户端，仅用标准库。

子进程提供 OpenAI 兼容接口：
    GET  /health
    POST /v1/chat/completions（stream=true 返回 SSE）
仅允许连接本机地址，任何外部 URL 都会被拒绝（纯离线红线）。
"""
from __future__ import annotations

import json
import re
import urllib.request
import urllib.error

ALLOWED_HOSTS = ("127.0.0.1", "localhost", "::1")


class LocalLLMClient:
    def __init__(self, host="127.0.0.1", port=5010, timeout=120):
        self.host = host
        self.port = port
        self.timeout = timeout
        if host not in ALLOWED_HOSTS:
            raise ValueError("仅允许连接本机地址，拒绝连接 %s" % host)

    @property
    def base(self):
        return "http://%s:%d" % (self.host, self.port)

    def health(self, timeout=3):
        try:
            with urllib.request.urlopen(self.base + "/health", timeout=timeout) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def _post(self, payload, timeout=None):
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            self.base + "/v1/chat/completions",
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        return urllib.request.urlopen(req, timeout=timeout or self.timeout)

    def chat(self, messages, model="eternal-sofia", max_tokens=600, temperature=0.3):
        """非流式推理，返回完整文本。"""
        payload = {
            "model": model,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "stream": False,
        }
        try:
            with self._post(payload) as r:
                body = json.loads(r.read().decode("utf-8"))
            choice = (body.get("choices", [{}]) or [{}])[0]
            raw_full = _extract_content(body)
            answer, think = split_think(raw_full)
            return {"ok": True, "text": answer,
                    "raw_text": raw_full, "think": think,
                    "finish_reason": choice.get("finish_reason")}
        except urllib.error.HTTPError as e:
            try:
                detail = e.read().decode("utf-8", "replace")
            except Exception:
                detail = ""
            return {"ok": False, "error": "HTTP %s: %s" % (e.code, detail[:300])}
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def chat_stream(self, messages, model="eternal-sofia", max_tokens=600,
                    temperature=0.3, on_chunk=None):
        """SSE 流式推理：逐 token 回调；最后返回完整文本（适配注册表只能返回 JSON）。"""
        payload = {
            "model": model,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "stream": True,
        }
        pieces = []
        try:
            with self._post(payload, timeout=max(self.timeout, 300)) as r:
                for raw in r:
                    line = raw.decode("utf-8", "replace").strip()
                    if not line or not line.startswith("data:"):
                        continue
                    data = line[5:].strip()
                    if data == "[DONE]":
                        break
                    try:
                        chunk = json.loads(data)
                    except Exception:
                        continue
                    delta = (chunk.get("choices", [{}])[0]
                             .get("delta", {}).get("content", ""))
                    if delta:
                        pieces.append(delta)
                        if on_chunk:
                            try:
                                on_chunk(delta)
                            except Exception:
                                pass
            raw_full = "".join(pieces)
            answer, think = split_think(raw_full)
            return {"ok": True, "text": answer,
                    "raw_text": raw_full, "think": think}
        except Exception as e:
            raw_full = "".join(pieces)
            answer, think = split_think(raw_full)
            return {"ok": False, "error": str(e), "text": answer,
                    "raw_text": raw_full, "think": think}

    def chat_with_images(self, prompt, image_urls, model="eternal-sofia",
                         max_tokens=1024, temperature=0.2):
        """v0.2.0 多模态非流式：OpenAI 风格 image_url 输入，返回原始 OpenAI 兼容 body
        （供 Eye-Of-Sleuth 批处理解析 choices[0].message.content）。
        image_urls 元素可为完整 data URI 或裸 base64（自动补 data:image/jpeg;base64,）。"""
        content = [{"type": "text", "text": str(prompt)}]
        for u in image_urls or []:
            if isinstance(u, str) and (u.startswith("data:") or u.startswith("http")):
                url = u
            else:
                url = "data:image/jpeg;base64,%s" % u
            content.append({"type": "image_url", "image_url": {"url": url}})
        payload = {
            "model": model,
            "messages": [{"role": "user", "content": content}],
            "max_tokens": max_tokens,
            "temperature": temperature,
            "stream": False,
        }
        try:
            with self._post(payload) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            try:
                detail = e.read().decode("utf-8", "replace")
            except Exception:
                detail = ""
            return {"error": "HTTP %s: %s" % (e.code, detail[:300])}
        except Exception as e:
            return {"error": str(e)}

    def stream_events(self, messages, model="eternal-sofia", max_tokens=600,
                      temperature=0.3, enable_thinking=None, max_think_tokens=None):
        """SSE 流式生成器：逐片段 yield 事件 dict。

        事件类型：
            {"kind": "think", "text": ...}     思考片段（供独立思考面板）
            {"kind": "answer", "text": ...}    正式输出片段（供逐字正文）
            {"kind": "finish", "finish_reason": ...}
            {"kind": "error", "error": ...}
        同时兼容两种思考通道：独立 reasoning_content 字段、content 内联标记；
        token 边界切断标记时由 ThinkStreamSplitter 缓冲，不会把半个标记吐给正文。
        enable_thinking=None 时不传 chat_template_kwargs（靠消息里的 /no_think 控制）；
        True/False 显式透传，旧版服务端不支持时由其自行忽略。
        max_think_tokens：思考阶段硬上限（仅服务端流式原始路径支持），思考过长且
        不闭合时服务端提前结束并回 finish=length，交由调用方免思考补跑正文。
        """
        payload = {
            "model": model,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "stream": True,
        }
        if enable_thinking is not None:
            payload["chat_template_kwargs"] = {"enable_thinking": bool(enable_thinking)}
        if max_think_tokens is not None:
            try:
                v = int(max_think_tokens)
                if v > 0:
                    payload["max_think_tokens"] = v
            except (TypeError, ValueError):
                pass
        splitter = ThinkStreamSplitter()
        finish_reason = None
        try:
            with self._post(payload, timeout=max(self.timeout, 300)) as r:
                for raw in r:
                    line = raw.decode("utf-8", "replace").strip()
                    if not line or not line.startswith("data:"):
                        continue
                    data = line[5:].strip()
                    if data == "[DONE]":
                        break
                    try:
                        chunk = json.loads(data)
                    except Exception:
                        continue
                    choice = (chunk.get("choices", [{}])[0]) or {}
                    delta = choice.get("delta", {}) or {}
                    fr = choice.get("finish_reason")
                    if fr:
                        finish_reason = fr
                    reasoning = delta.get("reasoning_content") or ""
                    if reasoning:
                        yield {"kind": "think", "text": reasoning}
                    content = delta.get("content") or ""
                    if content:
                        for kind, txt in splitter.feed(content):
                            yield {"kind": kind, "text": txt}
                for kind, txt in splitter.flush():
                    yield {"kind": kind, "text": txt}
                yield {"kind": "finish", "finish_reason": finish_reason}
        except urllib.error.HTTPError as e:
            try:
                detail = e.read().decode("utf-8", "replace")
            except Exception:
                detail = ""
            yield {"kind": "error", "error": "HTTP %s: %s" % (e.code, detail[:300])}
        except Exception as e:
            yield {"kind": "error", "error": str(e)}


def _extract_content(body):
    try:
        return body["choices"][0]["message"]["content"]
    except Exception:
        return ""


# Qwen3 等混合推理模型会输出 <think>内部推理</think> 后再给正式答案。
# 内部推理会占用大量 token、并可能复述“态度/性格”等禁用词，绝不能送进 guard 或
# 正式展示。这里把开头的 think 块剥离出来：answer 为正式答案，think 为内部推理（仅供调试）。
_THINK_CLOSED = re.compile(r"<think>\s*(.*?)\s*</think>\s*", re.S | re.I)
_THINK_OPEN = re.compile(r"<think>\s*(.*)$", re.S | re.I)
_THINK_EMBED = re.compile(r"<think>.*?</think>", re.S | re.I)


def split_think(text):
    """把模型原文拆成 (正式答案, 内部推理)。未闭合的 think（推理被 token 上限截断）时答案为空。"""
    if not text:
        return "", ""
    s = text.lstrip()
    thinks = []
    while True:
        m = _THINK_CLOSED.match(s)
        if not m:
            break
        thinks.append(m.group(1))
        s = s[m.end():]
    m2 = _THINK_OPEN.match(s)
    if m2:
        thinks.append(m2.group(1))
        s = ""
    s = _THINK_EMBED.sub("", s)
    s = s.replace("<think>", "").replace("</think>", "")
    answer = s.strip()
    think = "\n".join(t.strip() for t in thinks if t and t.strip())
    return answer, think


class ThinkStreamSplitter:
    """把含思考标记的流式增量切成 think / answer 片段。

    模型可能在 content 里内联思考标记，也可能走独立 reasoning_content（后者
    由调用方直接产 think，不经本类）。token 边界可能正好切断标记，因此把
    尾部疑似标记前缀缓冲，避免把半个标记当成正文。
    """

    OPEN_TAG = "<think>"
    CLOSE_TAG = "</think>"

    def __init__(self):
        self.buf = ""
        self.in_think = False

    def feed(self, text):
        """喂入一段 content，返回 [(kind, text), ...]，kind ∈ think/answer。"""
        if not text:
            return []
        out = []
        self.buf += text
        while True:
            if self.in_think:
                idx = self.buf.find(self.CLOSE_TAG)
                if idx >= 0:
                    if self.buf[:idx]:
                        out.append(("think", self.buf[:idx]))
                    self.buf = self.buf[idx + len(self.CLOSE_TAG):]
                    self.in_think = False
                    continue
                hold = len(self.CLOSE_TAG) - 1
                if len(self.buf) > hold:
                    out.append(("think", self.buf[:-hold]))
                    self.buf = self.buf[-hold:]
                break
            else:
                idx = self.buf.find(self.OPEN_TAG)
                if idx >= 0:
                    if self.buf[:idx]:
                        out.append(("answer", self.buf[:idx]))
                    self.buf = self.buf[idx + len(self.OPEN_TAG):]
                    self.in_think = True
                    continue
                hold = len(self.OPEN_TAG) - 1
                tail = self.buf[-hold:] if hold else ""
                if tail and self.OPEN_TAG.startswith(tail):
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
        """流结束：把残余缓冲按当前状态吐出。"""
        out = []
        if self.buf:
            out.append(("think" if self.in_think else "answer", self.buf))
            self.buf = ""
        return out

# 兼容旧命名（v0.2.0 Eye-Of-Sleuth 曾引用 LLMServerClient）
LLMServerClient = LocalLLMClient
