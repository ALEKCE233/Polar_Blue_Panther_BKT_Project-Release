# -*- coding: utf-8 -*-
"""题块电子阅卷与争议复核插件入口"""
from .queue import GradingQueue
from .rubric import Rubric, default_rubrics


class BlindGrading:
    """电子阅卷台（v0.2.0）"""

    def __init__(self, registry, host_addon):
        self.registry = registry
        self.host_addon = host_addon
        self.namespace = "pbp.plugins.paw.blind_grading"
        self.queues = {}  # assessment_id → GradingQueue
        self.rubrics = {}  # assessment_id → {region_id: Rubric}

    def on_load(self):
        self.registry.register(self.namespace, "list_queues", self.list_queues)
        self.registry.register(self.namespace, "next_item", self.next_item)
        self.registry.register(self.namespace, "submit_score", self.submit_score)
        self.registry.register(self.namespace, "init_queue", self.init_queue)
        self.registry.register(self.namespace, "finalize_queue", self.finalize_queue)
        print("[Blind-Grading] 电子阅卷台插件已加载（管线 v0.2）")

    def on_unload(self):
        self.registry.unregister_namespace(self.namespace)

    def init_queue(self, assessment_id, subjective_blocks, subjective_regions,
                   shuffle_seed=None):
        """
        初始化匿名阅卷队列
        """
        # 生成默认量规；再用题块自身满分补齐（争议题/判断题书写线可能没有 regions）
        rubrics = default_rubrics(subjective_regions)
        for b in subjective_blocks or []:
            rid = b.get("region_id") or b.get("item_id")
            if rid and rid not in rubrics:
                # 显式 0 分（判断题书写线，仅参考）必须保留，不能被 “or 10” 吞掉
                full = b.get("full_score")
                if full is None:
                    full = 10
                rubrics[rid] = Rubric(rid, full)
        self.rubrics[assessment_id] = rubrics

        # 构建匿名队列
        queue = GradingQueue(subjective_blocks, shuffle_seed)
        anon_queue = queue.build_queue()
        self.queues[assessment_id] = queue

        return {
            "ok": True,
            "total": len(anon_queue),
            "queue": anon_queue,
            "rubrics": {k: v.describe() for k, v in rubrics.items()}
        }

    def list_queues(self, assessment_id):
        """列出阅卷队列"""
        queue = self.queues.get(assessment_id)
        if not queue:
            return {"ok": True, "dispute_queue_count": 0, "subjective_queue_count": 0}

        progress = queue.get_progress()
        return {
            "ok": True,
            "dispute_queue_count": 0,  # TODO: 接入争议队列
            "subjective_queue_count": progress["pending"],
            "graded_count": progress["graded"]
        }

    def next_item(self, assessment_id, kind="subjective"):
        """取下一个阅卷项"""
        queue = self.queues.get(assessment_id)
        if not queue:
            return {"ok": False, "error": "队列不存在"}

        item = queue.next_pending()
        if not item:
            return {"ok": False, "error": "无待阅卷项"}

        rubric = self.rubrics.get(assessment_id, {}).get(item["region_id"])
        return {
            "ok": True,
            "item": item,
            "rubric": rubric.describe() if rubric else None
        }

    def submit_score(self, assessment_id, anon_id, score, comment=None):
        """提交给分"""
        queue = self.queues.get(assessment_id)
        if not queue:
            return {"ok": False, "error": "队列不存在"}

        result = queue.submit_score(anon_id, score, comment)
        if not result["ok"]:
            return result

        # 应用量规转 0/1
        rubric = self.rubrics.get(assessment_id, {}).get(result.get("region_id"))
        if rubric:
            result["binary_score"] = rubric.score_to_binary(score)
            result["level_name"] = rubric.get_level_name(score)

        return result

    def finalize_queue(self, assessment_id):
        """完成阅卷，导出最终结果（含按量规换算的 0/1）"""
        queue = self.queues.get(assessment_id)
        if not queue:
            return {"ok": False, "error": "队列不存在"}

        result = queue.finalize()
        rubrics = self.rubrics.get(assessment_id, {})
        for row in result.get("results", []):
            rid = row.get("region_id")
            # 判断题书写线（满分 0，仅参考）不产生 0/1，避免生成孤儿题项
            if row.get("reference_only") or row.get("full_score") == 0:
                row["binary"] = None
                row["reference_only"] = True
                continue
            rub = rubrics.get(rid)
            if rub:
                row["binary"] = rub.score_to_binary(row.get("score"))
                row["full_score"] = rub.full_score
            else:
                row["binary"] = 1 if (float(row.get("score") or 0) >= 6) else 0
        return {"ok": True, **result}
