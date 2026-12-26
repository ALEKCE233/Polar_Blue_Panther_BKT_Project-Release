# -*- coding: utf-8 -*-
"""2.2.1 小学各学科 BKT 观测数据预处理规则"""
import time


class Preprocessor:
    """统一小学阶段学生作答数据预处理管道"""

    SUSPICIOUS_THRESHOLD_SEC = 3.0  # <3秒标记为疑似猜答

    def run(self, records):
        """预处理管道：时间归一化 → 异常过滤 → ID 规范化 → 排序"""
        if not isinstance(records, list):
            return []
        cleaned = []
        for rec in records:
            if not self.validate(rec):
                continue
            r = dict(rec)
            # 时间戳归一化（已是 ISO 则直接用，否则转 epoch）
            ts = r.get("timestamp", 0)
            if isinstance(ts, (int, float)):
                r["timestamp_iso"] = time.strftime(
                    "%Y-%m-%dT%H:%M:%S", time.localtime(ts))
            else:
                r["timestamp_iso"] = str(ts)
            # 异常值标记
            elapsed = r.get("elapsed_sec", 0)
            r["suspected_guess"] = (elapsed < self.SUSPICIOUS_THRESHOLD_SEC)
            cleaned.append(r)
        # 按时间升序
        cleaned.sort(key=lambda x: x.get("timestamp", 0))
        return cleaned

    def validate(self, record):
        """校验单条记录基本完整性"""
        if not isinstance(record, dict):
            return False
        if "knowledge_id" not in record:
            return False
        if "correct" not in record:
            return False
        return True
