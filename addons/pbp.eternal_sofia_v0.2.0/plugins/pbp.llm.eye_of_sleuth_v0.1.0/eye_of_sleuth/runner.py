# -*- coding: utf-8 -*-
"""Eye-Of-Sleuth 侦探之眼插件入口"""
import os
import sys

# 插件目录（用于自身 work 目录）
_current_dir = os.path.dirname(os.path.abspath(__file__))

from . import image_prep
from . import schema
from .batch_queue import BatchQueue


class EyeOfSleuth:
    """VLM 拍照阅卷插件"""

    def __init__(self, registry, host_addon):
        self.registry = registry
        self.host_addon = host_addon
        self.namespace = "pbp.plugins.llm.eye"
        self.queues = {}  # job_id → BatchQueue
        self.work_dir = os.path.join(
            os.path.dirname(os.path.dirname(_current_dir)),
            "work", "eye_jobs"
        )
        os.makedirs(self.work_dir, exist_ok=True)

    def _client(self):
        """经宿主 Addon 取推理客户端（插件不反向 import 引擎，符合 X5）。

        宿主未提供工厂时退回其 launcher.client()；模型未加载返回 None。
        """
        host = self.host_addon
        if host is not None:
            if hasattr(host, "get_llm_client"):
                try:
                    c = host.get_llm_client()
                    if c is not None:
                        return c
                except Exception:
                    pass
            if hasattr(host, "launcher") and getattr(host.launcher, "client", None):
                try:
                    return host.launcher.client()
                except Exception:
                    return None
        return None

    def on_load(self):
        """注册视觉阅卷方法"""
        self.registry.register(self.namespace, "start_batch", self.start_batch)
        self.registry.register(self.namespace, "get_progress", self.get_progress)
        self.registry.register(self.namespace, "pause_batch", self.pause_batch)
        self.registry.register(self.namespace, "resume_batch", self.resume_batch)
        self.registry.register(self.namespace, "stop_batch", self.stop_batch)
        self.registry.register(self.namespace, "get_results", self.get_results)
        print("[Eye-Of-Sleuth] 视觉阅卷插件已加载（管线 v0.2）")

    def on_unload(self):
        self.registry.unregister_namespace(self.namespace)

    def start_batch(self, images_b64, assessment_config):
        """
        开始批量识别
        完整管线：预处理 → 加载 Prompt → 后台队列 → 模型推理 → 结构化校验
        """
        # 检查是否有视觉模型
        cap = self.host_addon.get_capabilities()
        if not cap.get("supports_vision"):
            return {
                "ok": False,
                "error": "当前模型不支持视觉",
                "hint": "请切换到 Qwen3-VL / Qwen2.5-VL 视觉模型"
            }

        # 1. 预处理图片
        prepped_images = image_prep.prepare_batch(images_b64, max_side=1024, quality=85)

        # 2. 加载 Prompt
        prompt_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(_current_dir))),
            "eternal_sofia", "prompts", "eye_grading.txt"
        )
        if os.path.isfile(prompt_path):
            with open(prompt_path, "r", encoding="utf-8") as f:
                prompt = f.read()
        else:
            prompt = "请识别卷面批改痕迹，输出结构化 JSON。"

        # 3. 获取预期题号
        expected_items = assessment_config.get("item_ids", [])

        # 4. 创建批处理队列（经宿主取推理客户端；模型未加载时明确报错）
        client = self._client()
        if client is None:
            return {
                "ok": False,
                "error": "视觉模型尚未加载，推理服务未运行",
                "hint": "请先在「② 模型切换」中加载 Qwen3-VL / Qwen2.5-VL 视觉模型"
            }
        # 防呆：已有任务仍在运行时，拒绝再开一批（防止 1 张图被重复计数）
        for jid, q in list(self.queues.items()):
            if q.status == "running" and q._thread is not None and q._thread.is_alive():
                return {"ok": True, "job_id": jid, "total": q.total,
                        "already_running": True}
        queue = BatchQueue(self.work_dir, client, expected_items)
        result = queue.start(prepped_images, prompt)

        if result["ok"]:
            self.queues[result["job_id"]] = queue

        return result

    def get_progress(self, job_id):
        """获取批量进度"""
        queue = self.queues.get(job_id)
        if not queue:
            return {"ok": False, "error": "任务不存在"}
        return {"ok": True, **queue.get_progress()}

    def pause_batch(self, job_id):
        """暂停"""
        queue = self.queues.get(job_id)
        if not queue:
            return {"ok": False, "error": "任务不存在"}
        return queue.pause()

    def resume_batch(self, job_id):
        """恢复（断点续跑）"""
        queue = self.queues.get(job_id)
        if not queue:
            # 尝试从断点加载（模型未加载时无法续跑，明确报错）
            client = self._client()
            if client is None:
                return {"ok": False, "error": "视觉模型尚未加载，无法恢复任务",
                        "hint": "请先加载视觉模型后再恢复"}
            queue = BatchQueue(self.work_dir, client)
            r = queue.load_checkpoint(job_id)
            if r["ok"]:
                self.queues[job_id] = queue
            return r
        return queue.resume()

    def stop_batch(self, job_id):
        """停止"""
        queue = self.queues.get(job_id)
        if not queue:
            return {"ok": False, "error": "任务不存在"}
        return queue.stop()

    def get_results(self, job_id):
        """获取结果"""
        queue = self.queues.get(job_id)
        if not queue:
            return {"ok": False, "error": "任务不存在"}
        return {"ok": True, **queue.get_results()}
