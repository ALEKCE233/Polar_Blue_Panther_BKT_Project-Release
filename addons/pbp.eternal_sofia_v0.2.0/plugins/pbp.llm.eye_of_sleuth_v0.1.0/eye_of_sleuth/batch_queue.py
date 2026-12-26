# -*- coding: utf-8 -*-
"""
batch_queue.py —— 后台批处理队列
支持：开始 / 暂停 / 停止 / 断点续跑 / SSE 进度推送
"""
import os
import json
import time
import threading
import uuid


class BatchQueue:
    """视觉阅卷批处理队列"""

    def __init__(self, work_dir, llm_client, expected_items=None):
        """
        work_dir: 断点缓存目录
        llm_client: LLM Client 实例
        expected_items: 预期题号列表
        """
        self.work_dir = work_dir
        self.llm_client = llm_client
        self.expected_items = expected_items or []

        self.job_id = None
        self.images = []
        self.results = {}
        self.status = "idle"  # idle / running / paused / stopped / done
        self.total = 0
        self.done = 0
        self.errors = []
        self._lock = threading.Lock()
        self._thread = None
        self._processed = set()  # 已处理图片下标，防重复计数/断点续跑

        os.makedirs(work_dir, exist_ok=True)

    def start(self, images_b64, prompt):
        """
        开始批处理
        images_b64: 预处理后的图片列表
        prompt: 视觉阅卷提示词
        """
        # 防呆：仍有存活线程在跑时，拒绝重复启动（避免同一批图被多个线程重复计数）
        if self._thread is not None and self._thread.is_alive() and self.status == "running":
            return {"ok": True, "job_id": self.job_id, "total": self.total,
                    "already_running": True}

        self.job_id = f"JOB-{uuid.uuid4().hex[:8]}"
        self.images = images_b64
        self.total = len(images_b64)
        self.done = 0
        self.errors = []
        self.status = "running"
        self.results = {}
        self._processed = set()
        self._current_prompt = prompt

        # 保存断点文件
        self._save_checkpoint()

        # 启动后台线程（携带 job_id 作为“代际”标记，旧任务线程发现换代后自行退出）
        self._thread = threading.Thread(
            target=self._worker_loop,
            args=(prompt, self.job_id),
            daemon=True
        )
        self._thread.start()

        return {
            "ok": True,
            "job_id": self.job_id,
            "total": self.total
        }

    def pause(self):
        """暂停"""
        self.status = "paused"
        self._save_checkpoint()
        return {"ok": True, "status": "paused"}

    def resume(self):
        """恢复（断点续跑）。仅允许从 paused 续跑；已结束(done/stopped)任务不能用
        resume 重开（会重复计数），需要重新开始识别。"""
        if self.status == "running" and self._thread and self._thread.is_alive():
            return {"ok": True}
        if self.status != "paused":
            return {"ok": False,
                    "error": "当前任务已结束（%s），无法继续；请重新开始识别。" % self.status}
        self.status = "running"
        # 重新启动线程，从断点继续（跳过已处理下标）
        self._thread = threading.Thread(
            target=self._worker_loop,
            args=(self._current_prompt, self.job_id),
            daemon=True
        )
        self._thread.start()
        return {"ok": True, "resumed": True}

    def stop(self):
        """停止"""
        self.status = "stopped"
        self._save_checkpoint()
        return {"ok": True, "status": "stopped"}

    def get_progress(self):
        """获取进度"""
        return {
            "job_id": self.job_id,
            "status": self.status,
            "total": self.total,
            "done": self.done,
            "errors": len(self.errors),
            "progress": round(self.done / self.total * 100, 1) if self.total > 0 else 0
        }

    def get_results(self):
        """获取所有结果"""
        return {
            "job_id": self.job_id,
            "status": self.status,
            "results": list(self.results.values()),
            "errors": self.errors
        }

    def _worker_loop(self, prompt, job_id):
        """
        后台工作线程：逐张调用视觉模型。
        job_id 是“代际”标记：若用户已开始新任务，旧线程发现不匹配立即退出。
        """
        for i, img_b64 in enumerate(self.images):
            # 已被新任务取代：旧线程退出，不再写数据
            if self.job_id != job_id:
                return
            if self.status in ("stopped",):
                break
            while self.status == "paused":
                if self.job_id != job_id:
                    return
                time.sleep(0.5)
            if self.status in ("stopped",):
                break
            # 断点续跑：已处理过的下标直接跳过，绝不重复计数
            with self._lock:
                if i in self._processed:
                    continue
                self._processed.add(i)

            # 调用视觉模型
            try:
                resp = self.llm_client.chat_with_images(
                    prompt=prompt,
                    image_urls=[img_b64],
                    max_tokens=1024
                )
                if self.job_id != job_id:
                    return
                if "error" in resp:
                    self.errors.append({"index": i, "error": resp["error"]})
                else:
                    content = resp.get("choices", [{}])[0].get("message", {}).get("content", "")
                    # 用 schema 校验
                    from . import schema
                    validated = schema.validate_grading_output(content, self.expected_items)
                    self.results[i] = {
                        "index": i,
                        "raw": content,
                        "validated": validated
                    }
            except Exception as e:
                if self.job_id != job_id:
                    return
                self.errors.append({"index": i, "error": str(e)})

            with self._lock:
                self.done = min(self.total, self.done + 1)
            self._save_checkpoint()

        if self.job_id == job_id and self.status not in ("stopped", "paused"):
            self.status = "done"
            self._save_checkpoint()

    def _save_checkpoint(self):
        """保存断点到磁盘"""
        if not self.job_id:
            return
        cp_file = os.path.join(self.work_dir, f"{self.job_id}.json")
        data = {
            "job_id": self.job_id,
            "status": self.status,
            "total": self.total,
            "done": self.done,
            "results": self.results,
            "errors": self.errors,
            "processed": sorted(self._processed),
            "saved_at": time.time()
        }
        with open(cp_file, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def load_checkpoint(self, job_id):
        """从断点恢复"""
        cp_file = os.path.join(self.work_dir, f"{job_id}.json")
        if not os.path.isfile(cp_file):
            return {"ok": False, "error": "断点文件不存在"}

        with open(cp_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        self.job_id = data["job_id"]
        self.status = data["status"]
        self.total = data["total"]
        self.done = data["done"]
        self.results = data["results"]
        self.errors = data["errors"]
        self._processed = set(data.get("processed", []))
        if not self._processed:
            # 兼容旧断点：成功结果与失败下标都视为已处理
            self._processed = set(int(k) for k in self.results.keys()) | set(
                e.get("index", 0) for e in self.errors)

        return {"ok": True, "resumed_from": job_id, "done": self.done}
