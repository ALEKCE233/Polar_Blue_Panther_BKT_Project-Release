# -*- coding: utf-8 -*-
"""
queue.py —— 匿名阅卷队列组织
打乱学生顺序，隐藏身份，避免阅卷人光环效应
"""
import random
import uuid


class GradingQueue:
    """匿名阅卷队列"""

    def __init__(self, subjective_blocks, shuffle_seed=None):
        """
        subjective_blocks: 来自 cropper 的题块列表
        """
        self.blocks = subjective_blocks
        self.shuffle_seed = shuffle_seed
        self.queue = []
        self.grading_map = {}  # grading_id → original_block
        self.progress = {
            "total": 0,
            "graded": 0,
            "pending": 0
        }

    def build_queue(self):
        """
        构建匿名队列：
        ① 打乱学生顺序
        ② 每个题块分配匿名阅卷编号
        ③ 隐藏 student_id
        """
        # 打乱顺序
        blocks_copy = list(self.blocks)
        if self.shuffle_seed is not None:
            random.seed(self.shuffle_seed)
        random.shuffle(blocks_copy)

        # 分配匿名编号
        self.queue = []
        self.grading_map = {}

        for i, block in enumerate(blocks_copy):
            anon_id = f"GRD-{uuid.uuid4().hex[:8]}"
            anon_block = {
                "anon_id": anon_id,
                "region_id": block["region_id"],
                "item_id": block.get("item_id"),
                "module_id": block.get("module_id", ""),
                "page_no": block.get("page_no", 1),
                "image_path": block.get("image_path"),
                "image_b64": block.get("image_b64"),
                "full_score": block.get("full_score", 10),
                "sub_type": block.get("sub_type"),
                "reference_only": bool(block.get("sub_type") == "judge_line"
                                       or block.get("full_score") == 0),
                "is_dispute": bool(block.get("is_dispute")),
                "dispute_type": block.get("dispute_type"),
                "status": "pending"
                # 注意：student_id 在这里被剥离了！
            }
            self.queue.append(anon_block)
            self.grading_map[anon_id] = block  # 保留映射，但阅卷时不可见

        self.progress["total"] = len(self.queue)
        self.progress["pending"] = len(self.queue)

        return self.queue

    def next_pending(self):
        """取下一个待阅卷题块"""
        for block in self.queue:
            if block["status"] == "pending":
                return block
        return None

    def submit_score(self, anon_id, score, comment=None):
        """
        提交阅卷分数（匿名）
        """
        # 找到对应的原始 block
        original = self.grading_map.get(anon_id)
        if not original:
            return {"ok": False, "error": "未找到该阅卷编号"}

        # 更新状态
        for block in self.queue:
            if block["anon_id"] == anon_id:
                block["status"] = "graded"
                block["score"] = score
                block["comment"] = comment
                break

        self.progress["graded"] += 1
        self.progress["pending"] -= 1

        return {
            "ok": True,
            "anon_id": anon_id,
            "score": score
        }

    def get_progress(self):
        """获取阅卷进度"""
        return dict(self.progress)

    def finalize(self):
        """
        完成阅卷，把匿名分数映射回原始 student_id
        """
        results = []
        for block in self.queue:
            if block["status"] != "graded":
                continue
            original = self.grading_map.get(block["anon_id"])
            if original:
                results.append({
                    "student_id": original["student_id"],
                    "region_id": block["region_id"],
                    "item_id": original.get("item_id") or block["region_id"],
                    "module_id": original.get("module_id", ""),
                    "is_dispute": bool(original.get("is_dispute")),
                    "sub_type": block.get("sub_type"),
                    "reference_only": bool(block.get("reference_only")),
                    "full_score": block.get("full_score", 0),
                    "score": block.get("score"),
                    "comment": block.get("comment")
                })

        return {
            "total_graded": self.progress["graded"],
            "results": results
        }
