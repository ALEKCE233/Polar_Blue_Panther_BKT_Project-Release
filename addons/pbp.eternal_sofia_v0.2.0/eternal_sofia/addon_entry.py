# -*- coding: utf-8 -*-
"""
addon_entry.py
==============
Eternal-Sofia 离线推理引擎 Addon 入口（v2.4.0 module_addon）。

对主程序注册的接口（namespace = pbp.addons.eternal_sofia）：
  模型管理 : register_model / list_models / load_model / unload_model
  推理     : chat / chat_stream
  模板     : register_prompt / list_prompts
  规则层   : map_bkt_result / get_grade
  校验     : guard_output / analyze（一键：规则判定 + 受控润色 + 后置校验）
  文件管道 : read_file / read_file_b64 / write_file
  子进程   : run_python_worker / start_mock_server / stop_server
  GPU      : detect_gpu / get_gpu_status / set_gpu_pref
  环境     : detect_python_env / get_env_status
  状态     : get_status / self_check

学情结论只由确定性规则层产生；LLM 只做语言润色，且输出必经 output_guard。
"""
from __future__ import annotations

import os
import traceback

from . import rule_mapper
from . import output_guard
from . import prompt_builder
from . import result_normalizer
from . import integration_context
from .model_manager import ModelManager
from .server_launcher import ServerLauncher
from .gpu_detector import GpuDetector
from .python_env_detector import PythonEnvDetector
from . import sandbox

_ADDON_ROOT = os.path.dirname(os.path.abspath(os.path.dirname(__file__)))
NAMESPACE = "pbp.addons.eternal_sofia"
READER_NS = "pbp.plugins.llm.reader"
OFFICE_NS = "pbp.plugins.llm.office"

REPORT_TYPE_CLASS = "class"
REPORT_TYPE_STUDENT = "student"


class EternalSofiaAddon:
    """v2.4.0 Eternal-Sofia LLM 离线推理引擎 Addon。"""

    def __init__(self, registry, host_app):
        self.registry = registry
        self.host_app = host_app
        self.namespace = NAMESPACE
        self.addon_root = _ADDON_ROOT
        self.models = ModelManager(self.addon_root)
        # v2.1：GPU 检测 + 三级 Python 环境探测（与启动器共享同一实例，结果缓存）
        self.gpu_detector = GpuDetector()
        self.env_detector = PythonEnvDetector(registry, self.addon_root)
        self.launcher = ServerLauncher(registry, host="127.0.0.1", port=5010,
                                       addon_root=self.addon_root,
                                       env_detector=self.env_detector,
                                       gpu_detector=self.gpu_detector)
        self._extra_prompts = {}
        self._last_error = ""
        self._gpu_pref = False  # 用户 GPU 开关偏好，默认关（CPU）

    # ------------------------------------------------------------------
    # 生命周期
    # ------------------------------------------------------------------
    def on_load(self):
        regs = [
            ("register_model", self.register_model),
            ("list_models", self.list_models),
            ("load_model", self.load_model),
            ("unload_model", self.unload_model),
            ("chat", self.chat),
            ("chat_stream", self.chat_stream),
            ("register_prompt", self.register_prompt),
            ("list_prompts", self.list_prompts),
            ("map_bkt_result", self.map_bkt_result),
            ("get_grade", self.get_grade),
            ("guard_output", self.guard_output),
            ("analyze", self.analyze),
            ("analyze_stream", self.analyze_stream),
            ("read_file", self.read_file),
            ("read_file_b64", self.read_file_b64),
            ("write_file", self.write_file),
            ("run_python_worker", self.run_python_worker),
            ("start_mock_server", self.start_mock_server),
            ("stop_server", self.stop_server),
            ("detect_gpu", self.detect_gpu),
            ("get_gpu_status", self.get_gpu_status),
            ("set_gpu_pref", self.set_gpu_pref),
            ("detect_python_env", self.detect_python_env),
            ("get_env_status", self.get_env_status),
            ("get_status", self.get_status),
            ("get_thresholds", self.get_thresholds),
            ("save_thresholds", self.save_thresholds),
            ("self_check", self.self_check),
        ]
        for name, fn in regs:
            try:
                self.registry.register(self.namespace, name, fn)
            except Exception as e:  # 单个接口注册失败不影响其余
                self._last_error = "register %s failed: %s" % (name, e)

        # v2.4.1 生命周期：新会话启动时回收上一次强杀残留的推理子进程（占用 5010）。
        # 模型只能由用户点击“加载模型”启动；避免孤儿进程让新会话误判为模型已加载。
        try:
            self.launcher.cleanup_orphan()
        except Exception:
            pass

    def on_unload(self):
        try:
            self.launcher.stop()
        except Exception:
            pass
        try:
            self.registry.unregister_namespace(self.namespace)
        except Exception:
            pass

    # ------------------------------------------------------------------
    # 模型管理
    # ------------------------------------------------------------------
    def register_model(self, plugin_id, model_meta):
        return self.models.register(plugin_id, model_meta)

    def list_models(self):
        return self.models.list_models()

    def load_model(self, plugin_id, mock=False, gpu_enabled=None):
        if gpu_enabled is not None:
            self._gpu_pref = bool(gpu_enabled)
        if mock:
            r = self.launcher.start_mock()
            if r.get("ok"):
                self.models.set_current("__mock__")
            return r
        meta = self.models.get(plugin_id)
        if meta is None:
            # 自动识别的外部 GGUF（未注册为模型 Plugin）
            meta = self.models.find_external(plugin_id)
        if not meta:
            return {"ok": False, "error": "模型未注册，请先启用对应模型 Plugin：%s" % plugin_id}
        # 防呆：加载前重新解析主模型与 mmproj 路径，用户在运行中放入/更新 GGUF 无需重启
        meta = dict(meta)
        if meta.get("gguf_filename"):
            meta["resolved_path"] = self.models.resolve_path(meta.get("gguf_filename"))
        if meta.get("mmproj_filename"):
            meta["mmproj_resolved_path"] = self.models.resolve_path(meta.get("mmproj_filename"))
        r = self.launcher.start(meta, gpu_enabled=self._gpu_pref)
        if r.get("ok"):
            self.models.set_current(plugin_id)
        else:
            # 加载失败分两种情况：
            #  - 依赖/文件缺失在 start() 停止旧服务前就提前返回：旧服务仍在运行，
            #    恢复“当前”标记以与实际运行的服务保持一致（新模型未顶替成功）；
            #  - 旧服务已停止（进程启动后退出等）：清空当前标记。
            st = self.launcher.status()
            if st.get("running") and self.launcher.current_model:
                self.models.set_current(self.launcher.current_model)
            else:
                self.models.clear_current()
        return r

    def unload_model(self):
        r = self.launcher.stop()
        self.models.clear_current()
        return r

    # ------------------------------------------------------------------
    # 推理
    # ------------------------------------------------------------------
    def _messages(self, prompt, think=False):
        # v0.1.0 修订：系统角色学科中立，面向各学段、各学科教师与教育研究者；
        # 具体学科角色/指导语由用户提示词里的学科 Plugin 画像提供（见 prompt_builder）。
        system = ("你是严谨的 BKT 学情分析助手，服务于各学段、各学科的教师与教育研究者，"
                  "只能依据给定的结构化学情数据改写教师口吻文案；若提示词已指定学科/学段，"
                  "则按该学科的视角组织语言，否则保持学科中立、不预设任何学科；"
                  "禁止添加数据中没有的信息，禁止评价课堂表现、态度、性格、智力与家庭。")
        # Qwen3 混合推理模型默认会先输出内部推理并占满 token。
        # think=False（默认）：消息结尾追加 /no_think 关闭思考、直接给答案；
        # think=True：移除 /no_think，允许模型先思考（配合面板的思考开关）。
        prompt = str(prompt)
        if think:
            # 开启思考：移除 /no_think；约束思考篇幅，避免小模型冗长推理吃光 token
            # 导致正文被截断（思考仅用于调试，不进入最终结论）。
            user_content = prompt.replace("/no_think", "").rstrip()
            user_content += (
                "\n\n请先用简短的中文思考（控制在 200 字以内，只核对数据与口径），"
                "再输出最终的教师口吻报告。")
        else:
            user_content = prompt if prompt.rstrip().endswith("/no_think") else prompt + "\n/no_think"
        return [{"role": "system", "content": system},
                {"role": "user", "content": user_content}]

    def _current_model_meta(self):
        """当前加载模型的 meta（含 supports_thinking 能力位）；无则 None。"""
        for m in self.models.list_models():
            if m.get("current"):
                return m
        return None

    def _current_model_vision(self):
        """当前模型是否支持视觉（图表识别）；未知/未加载一律按纯文本 False。"""
        meta = self._current_model_meta()
        return bool(meta and meta.get("supports_vision"))

    def get_capabilities(self, model_id=None):
        """v0.2.0：当前（或指定）模型能力位，供 Eye-Of-Sleuth 等视觉插件判定。"""
        meta = None
        if model_id:
            meta = self.models.get(model_id)
        else:
            meta = self._current_model_meta()
        if not meta:
            return {"ok": False, "error": "未加载模型"}
        return {
            "ok": True,
            "model_id": meta.get("plugin_id"),
            "capabilities": meta.get("capabilities",
                                     ["text"] + (["vision"] if meta.get("supports_vision") else [])),
            "supports_vision": bool(meta.get("supports_vision")),
            "supports_thinking": bool(meta.get("supports_thinking")),
        }

    def _sync_subject_to_bridge(self, auto_subject, selected_subjects):
        """把 Sofia 界面的学科选择同步到小学桥接 Addon（就近原则，AI 听 Sofia 的）。
        
        逻辑：
        - auto_subject=True → set_active_subject(None)（自动模式，无固定学科）
        - auto_subject=False 且选了具体学科 → set_active_subject(selected[0])
        - 既没开 Auto-detect 又没选学科 → 自动启用 Auto-detect（默认行为）
        """
        try:
            # 既没开自动，又没选具体学科 → 默认自动模式
            if not auto_subject and not selected_subjects:
                auto_subject = True

            # 软联动（P3）：桥接缺失/未启用时 link_call 返回 (False, None)，绝不抛错。
            # 注意：位置参数必须直接传，不能包成 list——桥接 call(name,*args) 会把
            # [None] 当作单个位置参数，使 normalize_subject 收到列表、学科同步静默失败。
            full = "pbp.addons.primary_school_bridge.set_active_subject"
            if auto_subject:
                # 自动模式：清除活动学科，让模型自己猜
                self.registry.link_call(full, None)
            elif selected_subjects and len(selected_subjects) > 0:
                # 手动选了学科：设第一个为活动学科
                self.registry.link_call(full, selected_subjects[0])
        except Exception:
            # 桥接 Addon 未安装或调用失败，静默忽略（不影响报告生成）
            pass

    def _gather_context(self, norm, summary, bkt_result,
                        report_type, student_id, refs, scope=None):
        """采集跨模组联动上下文，并把其数值并入守卫白名单（防误判编造）。"""
        try:
            ctx = integration_context.gather(
                self.registry, norm, summary, bkt_result,
                report_type=report_type, student_id=student_id,
                supports_vision=self._current_model_vision(),
                chart2d_scope=scope)
        except Exception:
            ctx = {"text": "", "allowed_numbers": [], "available": {},
                   "grey": {}, "subject": {}, "chart2d": {}, "chart3d": {}}
        for n in ctx.get("allowed_numbers", []):
            try:
                refs.add(round(float(n), 2))
            except (TypeError, ValueError):
                pass
        return ctx

    # v2.4.1：生成上限提高到 600 token（旧默认 300 会截断较长的教师报告）。
    DEFAULT_MAX_TOKENS = 1024
    # v0.1.0 修复：思考阶段硬上限（约 700 token）。小模型遇到矛盾提示会在思考里
    # 反复咀嚼、迟迟不闭合（见 integration_context 灰箱“已开启但未运行”逻辑），
    # 超过该上限由服务端提前结束（finish=length），本类随后走“免思考补跑正文”兜底，
    # 避免 CPU 空转、半天不出正文。
    THINK_CAP_TOKENS = 2048

    def chat(self, messages, model_plugin_id=None, max_tokens=None):
        st = self.launcher.status()
        if not st["running"]:
            return {"ok": False, "error": "推理服务未启动（请先加载模型）；确定性报告不受影响。"}
        if isinstance(messages, str):
            messages = self._messages(messages)
        return self.launcher.client().chat(
            messages, model=model_plugin_id or "eternal-sofia",
            max_tokens=int(max_tokens or self.DEFAULT_MAX_TOKENS))

    def chat_stream(self, messages, model_plugin_id=None):
        # 主程序 invoke 只能返回 JSON，无法透传 SSE；这里收集完整文本返回。
        # 子进程本身已提供标准 SSE，外部客户端可直连 5010 做真流式。
        st = self.launcher.status()
        if not st["running"]:
            return {"ok": False, "error": "推理服务未启动（请先加载模型）；确定性报告不受影响。"}
        if isinstance(messages, str):
            messages = self._messages(messages)
        return self.launcher.client().chat_stream(messages, model=model_plugin_id or "eternal-sofia")

    # ------------------------------------------------------------------
    # Prompt 模板
    # ------------------------------------------------------------------
    def register_prompt(self, name, content):
        self._extra_prompts[name] = content
        return {"ok": True, "name": name}

    def list_prompts(self):
        builtin = ["class_summary", "student_detail", "office_report"]
        return {"builtin": builtin, "custom": sorted(self._extra_prompts.keys())}

    # ------------------------------------------------------------------
    # 确定性规则层（结论的唯一来源）
    # ------------------------------------------------------------------
    def map_bkt_result(self, bkt_result):
        norm, err = result_normalizer.normalize(bkt_result)
        if norm is None:
            return {"ok": False, "error": err}
        cfg = rule_mapper.load_thresholds()
        summary = rule_mapper.map_class_summary(norm, cfg)
        return {"ok": True, "normalized": norm, "summary": summary,
                "thresholds": cfg["bands"]}

    def get_grade(self, probability):
        cfg = rule_mapper.load_thresholds()
        return rule_mapper.map_probability(probability, cfg["bands"])

    def guard_output(self, text, bkt_result=None, allowed_entities=None,
                     mapped_probabilities=None, fallback=""):
        ents = set(allowed_entities or [])
        probs = list(mapped_probabilities or [])
        if bkt_result is not None:
            norm, _ = result_normalizer.normalize(bkt_result)
            if norm:
                ents |= output_guard.collect_entities(norm)
                summary = rule_mapper.map_class_summary(norm, rule_mapper.load_thresholds())
                probs.extend(output_guard.collect_probabilities(summary))
        refs = output_guard.collect_reference_numbers(rule_mapper.load_thresholds())
        return output_guard.guard(text, ents, probs, fallback,
                                  reference_numbers=refs)

    # ------------------------------------------------------------------
    # 一键分析：规则判定 → 槽位 Prompt → 受控润色 → 后置校验/降级
    # ------------------------------------------------------------------
    def analyze(self, bkt_result, report_type=REPORT_TYPE_CLASS,
                model_plugin_id=None, student_id=None, use_llm=True,
                want_think=False, style_level=50, auto_subject=False,
                selected_subjects=None):
        norm, err = result_normalizer.normalize(bkt_result)
        if norm is None:
            return {"ok": False, "error": err}
        cfg = rule_mapper.load_thresholds()
        phrases = rule_mapper.load_action_phrases()
        summary = rule_mapper.map_class_summary(norm, cfg)

        if report_type == REPORT_TYPE_STUDENT:
            if student_id is None and norm["students"]:
                student_id = norm["students"][0]
            detail = rule_mapper.map_student_detail(norm, student_id, cfg)
            if detail is None:
                return {"ok": False, "error": "未找到学生：%s" % student_id}
            fallback = rule_mapper.fallback_student_text(detail, phrases)
            entities = set(norm["students"]) | set(norm["items"])
            probs = output_guard.collect_probabilities(detail=detail)
            scope = detail
        else:
            detail = None
            fallback = rule_mapper.fallback_class_text(summary, phrases)
            entities = output_guard.collect_entities(norm)
            probs = output_guard.collect_probabilities(summary=summary)
            scope = summary

        # v0.1.2 学科联动同步：Sofia 界面的学科选择 → 调用小学桥接 set_active_subject
        # 就近原则：AI 听 Sofia 界面里的，小学桥接那边不再单独设 AI 活动学科 UI
        self._sync_subject_to_bridge(auto_subject, selected_subjects)

        # v2.4.1 跨模组联动：灰箱 / 学科素养 / 图表映射（只读，数值并入守卫白名单）。
        # 先取上下文，再用活动学科 Plugin 的提示词画像（角色/指导语）构建基础提示词；
        # 无活动学科时 prompt_builder 自动使用学科中立默认角色。
        refs = output_guard.collect_reference_numbers(cfg)
        ctx = self._gather_context(norm, summary, bkt_result, report_type,
                                   student_id, refs, scope=scope)
        profile = ctx.get("prompt_profile")
        if report_type == REPORT_TYPE_STUDENT:
            curriculum_ref = ctx.get("curriculum_summary", "")
            prompt = prompt_builder.build_student_prompt(detail, profile,
                curriculum_ref=curriculum_ref, style_level=style_level)
        else:
            curriculum_ref = ctx.get("curriculum_summary", "")
            prompt = prompt_builder.build_class_prompt(summary, profile,
                curriculum_ref=curriculum_ref, style_level=style_level)
        prompt_with_ctx = prompt + ctx.get("text", "")

        result = {
            "ok": True,
            "report_type": report_type,
            "normalized": norm,
            "summary": summary,
            "detail": detail,
            "prompt": prompt_with_ctx,
            "base_prompt": prompt,
            "integration": ctx.get("available", {}),
            "deterministic_text": fallback,
            "final_text": fallback,
            "llm_raw": "",
            "llm_think": "",
            "guard_warnings": [],
            "source": "deterministic",
            "guard": {"ok": True, "reason": "未启用模型润色，直接使用确定性结论"},
            "server": self.launcher.status(),
        }

        if not use_llm:
            return result

        st = self.launcher.status()
        if not st["running"]:
            result["guard"] = {"ok": True, "reason": "模型未加载，使用确定性模板直出"}
            return result

        chat = self.chat(prompt_with_ctx, model_plugin_id)
        if not chat.get("ok"):
            result["llm_raw"] = chat.get("text", "") or ""
            result["llm_think"] = chat.get("think", "") or ""
            result["guard"] = {"ok": True,
                               "reason": "模型调用失败（%s），已降级" % chat.get("error", "")}
            return result
        raw = chat.get("text", "") or ""
        think = chat.get("think", "") or ""
        result["llm_think"] = think
        finish = chat.get("finish_reason")
        verdict = output_guard.guard(raw, entities, probs, fallback,
                                     reference_numbers=refs)
        result["llm_raw"] = raw
        result["llm_finish_reason"] = finish
        result["llm_truncated"] = (finish == "length")
        warns = list(verdict.get("warnings", []))
        if result["llm_truncated"]:
            warns.append("模型输出在 token 上限处被截断（可能不完整），可查看原始输出")
        result["guard_warnings"] = warns
        result["guard"] = {"ok": verdict["ok"],
                           "reason": verdict.get("reason", ""),
                           "warnings": warns}
        if verdict["ok"]:
            result["final_text"] = verdict["text"]
            result["source"] = "llm_guarded"
        else:
            result["final_text"] = verdict["fallback"]
            result["source"] = "fallback_after_guard"
        return result

    # ------------------------------------------------------------------
    # 流式一键分析（v2.4.1）：规则判定秒出 → 思考流（可选）→ 正文逐字流 →
    # 随流守卫（只看正式输出，不看思考）；违规整体回滚模板，原文继续进原始框。
    # ------------------------------------------------------------------
    def _streaming_hard_violation(self, text):
        """随流守卫只做无歧义的硬检查（越界评价词 / 失控超长）。

        概率编造、虚构姓名等需要看完整上下文的检查放到流末的完整 guard，
        避免半个句子/半个数字触发误杀、把正常报告整体回滚。
        """
        hit = [w for w in output_guard.BANNED_PHRASES if w in text]
        if hit:
            return "输出包含越界评价（BKT 数据无此字段）：%s" % "、".join(hit)
        if len(text) > output_guard.MAX_OUTPUT_CHARS:
            return "输出超过硬上限（%d 字），疑似失控" % output_guard.MAX_OUTPUT_CHARS
        return ""

    def analyze_stream(self, bkt_result, report_type=REPORT_TYPE_CLASS,
                       model_plugin_id=None, student_id=None, use_llm=True,
                       think=False, style_level=50, auto_subject=False,
                       selected_subjects=None):
        """流式版 analyze（生成器），经宿主 SSE 通道逐事件推给前端。

        事件（type 字段）：
          facts                       事实/模板/提示词就绪，前端立即渲染事实表
          capability                  当前模型思考能力与本次是否思考
          think_start/think_chunk/think_end   思考流（绝不送守卫）
          output_start/output_chunk   正式输出逐字流（随流守卫）
          guard_triggered {reason}    正式输出违规：前端清空已流文本，整体换模板
          output_raw_chunk {text}     违规后剩余模型原文继续进“原始输出”框
          output_end {result}         与 analyze 同形的完整结果（供导出/渲染复用）
          error {error}
        """
        def emit(t, **kw):
            d = {"type": t}
            d.update(kw)
            return d

        # 1) 规则层——与 analyze 完全一致，结论唯一来源
        norm, err = result_normalizer.normalize(bkt_result)
        if norm is None:
            yield emit("error", error=err)
            return
        cfg = rule_mapper.load_thresholds()
        phrases = rule_mapper.load_action_phrases()
        summary = rule_mapper.map_class_summary(norm, cfg)
        if report_type == REPORT_TYPE_STUDENT:
            if student_id is None and norm["students"]:
                student_id = norm["students"][0]
            detail = rule_mapper.map_student_detail(norm, student_id, cfg)
            if detail is None:
                yield emit("error", error="未找到学生：%s" % student_id)
                return
            fallback = rule_mapper.fallback_student_text(detail, phrases)
            entities = set(norm["students"]) | set(norm["items"])
            probs = output_guard.collect_probabilities(detail=detail)
        else:
            detail = None
            fallback = rule_mapper.fallback_class_text(summary, phrases)
            entities = output_guard.collect_entities(norm)
            probs = output_guard.collect_probabilities(summary=summary)
        refs = output_guard.collect_reference_numbers(cfg)
        # v0.1.2 学科联动同步：Sofia 界面的学科选择 → 调用小学桥接 set_active_subject
        self._sync_subject_to_bridge(auto_subject, selected_subjects)
        # v2.4.1 跨模组联动上下文（只读；数值并入守卫白名单）。
        # 先取上下文，再用活动学科 Plugin 的提示词画像构建基础提示词；
        # 无活动学科时使用学科中立默认角色。
        stream_scope = detail if report_type == REPORT_TYPE_STUDENT else summary
        ctx = self._gather_context(norm, summary, bkt_result, report_type,
                                   student_id, refs, scope=stream_scope)
        profile = ctx.get("prompt_profile")
        if report_type == REPORT_TYPE_STUDENT:
            curriculum_ref = ctx.get("curriculum_summary", "")
            prompt = prompt_builder.build_student_prompt(detail, profile,
                curriculum_ref=curriculum_ref, style_level=style_level)
        else:
            curriculum_ref = ctx.get("curriculum_summary", "")
            prompt = prompt_builder.build_class_prompt(summary, profile,
                curriculum_ref=curriculum_ref, style_level=style_level)
        prompt_with_ctx = prompt + ctx.get("text", "")

        base = {
            "ok": True, "report_type": report_type, "normalized": norm,
            "summary": summary, "detail": detail, "prompt": prompt_with_ctx,
            "base_prompt": prompt,
            "integration": ctx.get("available", {}),
            "deterministic_text": fallback, "final_text": fallback,
            "llm_raw": "", "llm_think": "", "guard_warnings": [],
            "source": "deterministic",
            "guard": {"ok": True, "reason": "未启用模型润色，直接使用确定性结论"},
            "server": self.launcher.status(),
        }
        # 联动数据就绪：前端渲染“灰箱/学科/2D/3D 数据来源”徽章（确定性事实）
        yield emit("integration",
                   available=ctx.get("available", {}),
                   supports_vision=self._current_model_vision(),
                   grey=ctx.get("grey", {}).get("text", ""),
                   subject=ctx.get("subject", {}).get("text", ""),
                   chart2d=ctx.get("chart2d", {}).get("text", ""),
                   chart3d=ctx.get("chart3d", {}).get("text", ""))
        yield emit("facts", result=base,
                   facts={"summary": summary, "detail": detail,
                          "fallback": fallback, "prompt": prompt_with_ctx})

        # 2) 未启用润色 / 服务未运行：确定性模板直出（规则层秒出）
        if not use_llm or not self.launcher.status()["running"]:
            result = dict(base)
            if use_llm:
                result["guard"] = {"ok": True, "reason": "模型未加载，使用确定性模板直出"}
            yield emit("output_start")
            yield emit("output_chunk", text=fallback)
            yield emit("output_end", result=result)
            return

        # 3) 模型能力门控：模型不支持思考时强制关闭（前后端双保险）
        meta = self._current_model_meta()
        supports = bool(meta and meta.get("supports_thinking"))
        supports_vision = bool(meta and meta.get("supports_vision"))
        want_think = bool(think) and supports
        yield emit("capability",
                   model=(meta or {}).get("plugin_id") or model_plugin_id or "",
                   supports_thinking=supports, thinking=want_think,
                   supports_vision=supports_vision)

        messages = self._messages(prompt_with_ctx, think=want_think)
        client = self.launcher.client()
        # 思考开启时给思考预留更多 token（小模型推理较长）；若仍只产出思考、未闭合
        # 就耗尽预算，下面会“免思考补跑一次正文”兜底，保证正式输出一定有内容。
        think_truncated = False
        max_tokens = int(self.DEFAULT_MAX_TOKENS * (2 if want_think else 1))

        answer_buf, raw_buf, think_buf = [], [], []
        triggered = False
        trigger_reason = ""
        finish_reason = None
        err_text = None
        think_started = False
        answer_started = False

        for ev in client.stream_events(
                messages, model=model_plugin_id or "eternal-sofia",
                max_tokens=max_tokens,
                enable_thinking=(True if want_think else None),
                max_think_tokens=(self.THINK_CAP_TOKENS if want_think else None)):
            kind = ev.get("kind")
            if kind == "think":
                txt = ev.get("text", "")
                if not txt:
                    continue
                if not think_started:
                    yield emit("think_start")
                    think_started = True
                think_buf.append(txt)
                yield emit("think_chunk", text=txt)
            elif kind == "answer":
                if not answer_started:
                    if think_started:
                        yield emit("think_end")
                    yield emit("output_start")
                    answer_started = True
                txt = ev.get("text", "")
                raw_buf.append(txt)
                if triggered:
                    # 已拦截：剩余模型原文只进“原始输出”框，连接不断、模型跑完
                    yield emit("output_raw_chunk", text=txt)
                    continue
                answer_buf.append(txt)
                # 硬检查仅为“越界词子串 + 长度”两种廉价操作，逐块判定，使违规块
                # 在被当作正式输出推送前就被拦下；概率/实体等上下文检查仍放流末。
                fired_now = False
                hard = self._streaming_hard_violation("".join(answer_buf))
                if hard:
                    triggered, trigger_reason = True, hard
                    fired_now = True
                if fired_now:
                    # 触发即整体回滚：前端清空已流文本换模板；本块原文转入原始框
                    yield emit("guard_triggered", reason=hard)
                    yield emit("output_raw_chunk", text=txt)
                else:
                    yield emit("output_chunk", text=txt)
            elif kind == "finish":
                finish_reason = ev.get("finish_reason")
            elif kind == "error":
                err_text = ev.get("error", "推理流错误")

        # 兜底：小模型在思考预算内可能只产出推理、迟迟不闭合 </think>
        # （finish=length 且正文为空）。此时关闭思考补跑一次“仅正文”，保证正式输出
        # 一定有真实内容；思考面板保留已产出的推理，并在结果里标注“思考被截断”。
        if want_think and not answer_started and not err_text:
            think_truncated = True
            rec_messages = self._messages(prompt_with_ctx, think=False)
            for ev in client.stream_events(
                    rec_messages, model=model_plugin_id or "eternal-sofia",
                    max_tokens=self.DEFAULT_MAX_TOKENS, enable_thinking=None):
                kind = ev.get("kind")
                if kind == "answer":
                    if not answer_started:
                        if think_started:
                            yield emit("think_end")
                            think_started = False
                        yield emit("output_start")
                        answer_started = True
                    txt = ev.get("text", "")
                    raw_buf.append(txt)
                    if triggered:
                        yield emit("output_raw_chunk", text=txt)
                        continue
                    answer_buf.append(txt)
                    hard = self._streaming_hard_violation("".join(answer_buf))
                    if hard:
                        triggered, trigger_reason = True, hard
                        yield emit("guard_triggered", reason=hard)
                        yield emit("output_raw_chunk", text=txt)
                    else:
                        yield emit("output_chunk", text=txt)
                elif kind == "finish":
                    if ev.get("finish_reason"):
                        finish_reason = ev.get("finish_reason")
                elif kind == "error":
                    err_text = ev.get("error", "推理流错误")

        if think_started and not answer_started:
            yield emit("think_end")
        if not answer_started:
            yield emit("output_start")

        raw = "".join(raw_buf).strip()
        think_text = "".join(think_buf).strip()
        result = dict(base)
        result["llm_raw"] = raw
        result["llm_think"] = think_text
        result["llm_finish_reason"] = finish_reason
        result["llm_truncated"] = (finish_reason == "length") or think_truncated
        warns = []
        if think_truncated:
            warns.append("模型思考过长、在思考阶段被截断，已自动免思考补生成正文；"
                         "完整思考过程可在“查看模型原始输出”中查看")

        if err_text:
            reason = "模型调用失败（%s），已降级" % err_text
            if raw and not triggered:
                yield emit("guard_triggered", reason=reason)
            elif not triggered:
                yield emit("output_chunk", text=fallback)
            result.update({"final_text": fallback, "source": "fallback_after_guard",
                           "guard": {"ok": False, "reason": reason, "warnings": warns},
                           "guard_warnings": warns})
            yield emit("output_end", result=result)
            return

        # 流末完整守卫：补概率编造 / 虚构姓名等上下文相关检查
        think_warn = ("模型思考过长、在思考阶段被截断，已自动免思考补生成正文；"
                      "完整思考过程可在“查看模型原始输出”中查看")
        if not triggered and raw:
            verdict = output_guard.guard(raw, entities, probs, fallback,
                                         reference_numbers=refs)
            warns = list(verdict.get("warnings", []))
            if think_truncated:
                warns.append(think_warn)
            if not verdict["ok"]:
                triggered, trigger_reason = True, verdict.get("reason", "")
                yield emit("guard_triggered", reason=trigger_reason)
        if finish_reason == "length":
            warns.append("模型正文在 token 上限处被截断（可能不完整），可查看原始输出")

        result["guard_warnings"] = warns
        if triggered:
            # 正式框已由前端清空并整体替换为模板；不再追加正文
            result.update({"final_text": fallback,
                           "source": "fallback_after_guard",
                           "guard": {"ok": False, "reason": trigger_reason,
                                     "warnings": warns}})
        elif raw:
            result.update({"final_text": raw, "source": "llm_guarded",
                           "guard": {"ok": True, "reason": "", "warnings": warns}})
        else:
            # 模型空输出：整体换模板
            yield emit("output_chunk", text=fallback)
            result.update({"final_text": fallback, "source": "fallback_after_guard",
                           "guard": {"ok": False, "reason": "模型输出为空",
                                     "warnings": warns}})
        yield emit("output_end", result=result)

    # ------------------------------------------------------------------
    # 文件管道（分发给 reader / office Plugin，仅通过 registry.call）
    # ------------------------------------------------------------------
    def _call_plugin(self, ns, method, *args):
        full = "%s.%s" % (ns, method)
        try:
            if hasattr(self.registry, "has") and not self.registry.has(full):
                return {"ok": False, "error": "所需 Plugin 未启用（%s）" % ns}
        except Exception:
            pass
        try:
            return self.registry.call(full, *args)
        except Exception as e:
            return {"ok": False, "error": "调用 %s 失败：%s" % (full, e)}

    def read_file(self, file_path):
        return self._call_plugin(READER_NS, "read_file", file_path)

    def read_file_b64(self, filename, b64, ext=None):
        return self._call_plugin(READER_NS, "read_file_b64", filename, b64, ext)

    def write_file(self, data, fmt, filename=None, analysis=None, b64=True):
        return self._call_plugin(OFFICE_NS, "generate", fmt, data, filename, analysis, b64)

    # ------------------------------------------------------------------
    # 子进程 / 状态
    # ------------------------------------------------------------------
    def run_python_worker(self, worker_script, payload, timeout=180):
        # worker_script 为相对 addon 根的路径或绝对路径
        if not os.path.isabs(worker_script):
            worker_script = os.path.join(self.addon_root, worker_script)
        return sandbox.run_worker(worker_script, payload, self.registry, timeout=timeout)

    def start_mock_server(self):
        return self.load_model("__mock__", mock=True)

    def stop_server(self):
        return self.unload_model()

    # ------------------------------------------------------------------
    # GPU 检测与开关（企划 §2.7）
    # ------------------------------------------------------------------
    def detect_gpu(self, force=False):
        """纯硬件扫描（nvidia-smi）。"""
        return self.gpu_detector.detect(force=bool(force))

    def get_gpu_status(self):
        """有效 GPU 状态：硬件 × 当前 Python 环境的实际 CUDA 能力。"""
        env = self.env_detector.detect()
        return self.gpu_detector.effective_status(env)

    def get_gpu_hardware(self, force=False):
        """纯硬件 GPU 信息（型号/驱动/CUDA），供插件读取，插件不得反向 import 引擎。"""
        try:
            return self.gpu_detector.get_status() or {}
        except Exception:
            return {}

    def has_nvidia_gpu(self):
        """布尔：本机是否有 N 卡（供插件轻量探测，避免插件 import 引擎内部）。"""
        hw = self.get_gpu_hardware()
        return bool(hw.get("gpu_present") or hw.get("available") or hw.get("found"))

    def get_llm_client(self):
        """返回已加载模型的本地推理客户端（插件统一从此取，不 import client）。

        模型未加载时返回 None；调用方应先经 get_capabilities / 服务状态判断。
        """
        try:
            return self.launcher.client()
        except Exception:
            return None

    def inference_port(self):
        """返回当前推理服务监听端口（默认 5010），供插件诊断使用。"""
        return int(getattr(self.launcher, "port", 5010))

    def set_gpu_pref(self, enabled):
        """记录用户的 GPU 开关偏好；仅在“硬件可用且当前环境有兼容 CUDA wheel”时生效。"""
        self._gpu_pref = bool(enabled)
        env = self.env_detector.detect()
        gpu = self.gpu_detector.effective_status(env)
        if self._gpu_pref and not gpu.get("available"):
            # 偏好不满足时自动回落到 CPU，避免以无效参数启动
            self._gpu_pref = False
            return {"ok": False, "gpu_pref": False,
                    "effective_gpu": False,
                    "error": gpu.get("message_zh", "GPU 不可用"),
                    "gpu": gpu,
                    "hardware_gpu": self.gpu_detector.get_status()}
        return {"ok": True, "gpu_pref": self._gpu_pref,
                "effective_gpu": self._gpu_pref and gpu.get("available", False),
                "gpu": gpu}

    # ------------------------------------------------------------------
    # Python 环境三级探测（企划 §2.8）
    # ------------------------------------------------------------------
    def detect_python_env(self, force=False):
        return self.env_detector.detect(force=bool(force))

    def get_env_status(self):
        return self.env_detector.get_status()

    def get_thresholds(self):
        """读取当前等级判定阈值配置。"""
        try:
            cfg = rule_mapper.load_thresholds()
            return {"ok": True, "bands": cfg["bands"], "weak_below": cfg.get("weak_below", 0.4)}
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def save_thresholds(self, mastered=None, basic=None):
        """保存新的等级判定阈值。
        
        Args:
            mastered: 熟练阈值（0.6~0.95），超过此值为"熟练掌握"
            basic: 基本掌握阈值（0.2~0.6），低于此值为"未掌握"
        """
        try:
            if mastered is None or basic is None:
                return {"ok": False, "error": "参数缺失"}
            # 校验范围
            mastered = float(mastered)
            basic = float(basic)
            if not (0.5 <= mastered <= 0.95):
                return {"ok": False, "error": "熟练阈值需在 0.50~0.95 之间"}
            if not (0.1 <= basic <= 0.6):
                return {"ok": False, "error": "基本阈值需在 0.10~0.60 之间"}
            if mastered <= basic:
                return {"ok": False, "error": "熟练阈值必须大于基本阈值"}
            
            # 写入 JSON 文件
            cfg = rule_mapper.load_thresholds()
            bands = cfg["bands"]
            for b in bands:
                if b["grade_key"] == "mastered":
                    b["min"] = mastered
                elif b["grade_key"] == "proficient":
                    b["min"] = basic
            # 未掌握档保持 0.0
            
            # 保存到文件
            import json
            mappings_dir = rule_mapper._mappings_dir()
            path = mappings_dir / "grade_thresholds.json"
            path.parent.mkdir(parents=True, exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                json.dump(cfg, f, ensure_ascii=False, indent=2)
            
            return {"ok": True, "bands": bands}
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def get_status(self):
        env = self.launcher.environment()
        srv = self.launcher.status()
        penv = self.env_detector.detect()
        return {
            "ok": True,
            "addon": "pbp.eternal_sofia",
            "version": "0.1.0",
            "models": self.models.list_models(),
            "current_model": self.models._current,
            "server": srv,
            "environment": env,
            "gpu": self.gpu_detector.effective_status(penv),
            "gpu_hardware": self.gpu_detector.get_status(),
            "gpu_pref": self._gpu_pref,
            "python_env": penv,
            "reader_enabled": self._plugin_available(READER_NS, "read_file"),
            "office_enabled": self._plugin_available(OFFICE_NS, "generate"),
            "prompts": self.list_prompts(),
        }

    def _plugin_available(self, ns, method):
        try:
            return hasattr(self.registry, "has") and self.registry.has("%s.%s" % (ns, method))
        except Exception:
            return False

    def self_check(self):
        """离线自检：规则层 / 阈值 / 环境 / 模型文件 / 红线。

        核心防线（规则判定、越界拦截、红线）为硬检查，任一失败即 ok=False；
        llama_cpp / 模型文件 / 便携 Python 属于“可选增强”，缺失记为 warning
        （确定性报告仍可用），不影响 ok。
        """
        report = {"ok": True, "checks": [], "warnings": []}

        def add(name, ok, detail=""):
            report["checks"].append({"name": name, "ok": bool(ok), "detail": detail})
            if not ok:
                report["ok"] = False

        def warn(name, ok, detail=""):
            if not ok:
                report["warnings"].append({"name": name, "detail": detail})

        cfg = rule_mapper.load_thresholds()
        # E7
        add("E7 0.85->熟练掌握",
            rule_mapper.map_probability(0.85, cfg["bands"])["grade_key"] == "mastered")
        add("E7 0.55->基本掌握",
            rule_mapper.map_probability(0.55, cfg["bands"])["grade_key"] == "proficient")
        add("E7 0.30->未掌握",
            rule_mapper.map_probability(0.30, cfg["bands"])["grade_key"] == "needs_help")
        # E8 越界拦截
        fb = "测试模板"
        g = output_guard.guard("张三课堂表现积极，对数学兴趣浓厚。", {"李四", "方程"},
                               [0.31, 0.42], fb)
        add("E8 越界评价拦截", not g["ok"])
        # 数值编造拦截
        g2 = output_guard.guard("李四在【方程】上掌握概率 0.97，非常好。", {"李四", "方程"},
                                [0.31, 0.42], fb)
        add("E8 编造概率拦截", not g2["ok"], g2.get("reason", ""))
        # 合规放行
        g3 = output_guard.guard("李四在【方程】上掌握概率 0.31，尚未掌握，建议重点关注。",
                                {"李四", "方程"}, [0.31, 0.42], fb)
        add("合规文案放行", g3["ok"], g3.get("reason", ""))
        # 红线
        add("X3 仅监听 127.0.0.1", self.launcher.host in ("127.0.0.1", "localhost", "::1"))

        # 可选增强（缺失不致命）—— 三级 Python 环境
        env = self.launcher.environment()
        penv = env.get("env", {})
        warn("Python 运行环境（本机/便携三级探测）", bool(penv.get("selected")),
             "本机与官方便携 Python 均不可用：文件解析/导出与模型推理将不可用"
             "（确定性报告不受影响）")
        warn("llama_cpp 依赖", env["llama_cpp_available"],
             "缺少 llama_cpp_python：模型润色不可用，已降级为确定性模板直出")
        gpu = env.get("gpu", {})
        gpu_hw = env.get("gpu_hardware", {})
        warn("GPU 检测结构完整", gpu.get("status") in
             ("available", "no_nvidia_gpu", "cuda_too_old", "detect_failed",
              "no_cuda_wheel"),
             "gpu_detector 返回异常")
        if gpu.get("status") == "available":
            warn("NVIDIA GPU（CUDA≥12 且当前环境可启用）", True, gpu.get("message_zh", ""))
        elif gpu.get("status") == "no_cuda_wheel":
            # 有 N 卡但当前 Python 环境没有兼容 CUDA wheel：锁定 CPU 并给出原因
            warn("NVIDIA GPU（硬件可用，当前环境无兼容 CUDA wheel）", False,
                 gpu.get("message_zh", "GPU 已锁定为 CPU"))
        else:
            warn("NVIDIA GPU", False,
                 (gpu_hw.get("message_zh") or gpu.get("message_zh", "GPU 不可用，将使用 CPU 运行")))
        models = self.models.list_models()
        warn("模型 Plugin 已注册", len(models) >= 1, "未发现模型 Plugin")
        for m in models:
            warn("模型文件 %s" % m.get("gguf_filename"), m.get("found"),
                 "未放置（请按 README 放入 models/ 或模组父目录）；模型润色不可用")
        warn("reader 阅读器 Plugin", self._plugin_available(READER_NS, "read_file"),
             "未启用 reader，无法导入 Word/Excel/PPT")
        warn("office 导出 Plugin", self._plugin_available(OFFICE_NS, "generate"),
             "未启用 office，无法导出 Word/Excel/PPT")
        return report
