# -*- coding: utf-8 -*-
"""
PantherPawAddon —— Panther-Paw 采集模组入口
职责：答题卡模板（card profile）的增删改查、归一化记录拼装、给三条采集通道
（OMR / 阅卷表 Excel / 电子阅卷台）与采集台前端提供统一注册接口。
"""
import os
import json
import re

from . import card_profile as cp
from . import normalize as nz

_SID_RE = re.compile(r"^[A-Za-z]*[0-9]+$")


class PantherPawAddon:
    """v2.4.1 采集层外挂模组入口（OMR + 电子阅卷 + vendor Excel）。"""

    def __init__(self, registry, host_app):
        self.registry = registry
        self.host_app = host_app
        self.namespace = "pbp.addons.panther_paw"
        self.addon_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    def on_load(self):
        for name, fn in (
            ("default_profile", self.default_profile),
            ("normalize_profile", self.normalize_profile),
            ("validate_profile", self.validate_profile),
            ("list_profiles", self.list_profiles),
            ("save_profile", self.save_profile),
            ("load_profile", self.load_profile),
            ("delete_profile", self.delete_profile),
            ("validate_student_ids", self.validate_student_ids),
            ("build_normalized", self.build_normalized),
            ("build_config_text", self.build_config_text),
        ):
            self.registry.register(self.namespace, name, fn)
        print("[Panther-Paw] 采集模组已加载（v0.1.0）")

    def on_unload(self):
        self.registry.unregister_namespace(self.namespace)
        print("[Panther-Paw] 采集模组已卸载")

    # ---- 模板 ----
    def default_profile(self):
        return {"ok": True, "profile": cp.default_card_profile()}

    def normalize_profile(self, profile):
        p, errors = cp.normalize_profile(profile)
        return {"ok": True, "profile": p, "errors": errors}

    def validate_profile(self, profile):
        return {"ok": True, "errors": cp.validate_card_profile(profile)}

    def _profiles_dir(self):
        return os.path.join(self.addon_root, "profiles")

    def list_profiles(self):
        d = self._profiles_dir()
        if not os.path.isdir(d):
            return {"ok": True, "profiles": []}
        return {"ok": True, "profiles": [f[:-5] for f in os.listdir(d) if f.endswith(".json")]}

    def save_profile(self, name, profile):
        name = str(name or "").strip()
        if not name or not re.match(r"^[\w.\-]+$", name):
            return {"ok": False, "error": "模板名仅允许中英文、数字、下划线、连字符"}
        p, errors = cp.normalize_profile(profile)
        d = self._profiles_dir()
        os.makedirs(d, exist_ok=True)
        path = os.path.join(d, name + ".json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(p, f, ensure_ascii=False, indent=2)
        return {"ok": True, "path": path, "name": name, "errors": errors}

    def load_profile(self, name):
        path = os.path.join(self._profiles_dir(), str(name) + ".json")
        if not os.path.isfile(path):
            return {"ok": False, "error": "模板不存在"}
        with open(path, "r", encoding="utf-8") as f:
            return {"ok": True, "profile": json.load(f)}

    def delete_profile(self, name):
        path = os.path.join(self._profiles_dir(), str(name) + ".json")
        if os.path.isfile(path):
            os.remove(path)
        return {"ok": True}

    # ---- 名册 ----
    def validate_student_ids(self, student_ids):
        """校验自由编辑的学号（与主程序一致：字母前缀可缺省、末位必须是数字）。"""
        bad, clean = [], []
        seen = set()
        for raw in student_ids or []:
            s = str(raw or "").strip()
            if not s:
                continue
            if not _SID_RE.match(s) or len(s) > 16:
                bad.append(s)
                continue
            if s in seen:
                bad.append(s + "(重复)")
                continue
            seen.add(s)
            clean.append(s)
        return {"ok": not bad, "student_ids": clean, "bad": bad}

    # ---- 归一化 ----
    def build_normalized(self, assessment_id, rows):
        """统一拼装归一化长表（student_id/item_id/score/source/confidence）。"""
        clean = []
        for r in rows or []:
            sid = str(r.get("student_id", "")).strip()
            item = str(r.get("item_id", "")).strip()
            score = r.get("score")
            if score not in (0, 1, None):
                try:
                    score = int(score)
                    if score not in (0, 1):
                        score = None
                except (TypeError, ValueError):
                    score = None
            if not sid or not item or score is None:
                continue
            clean.append(nz.normalize_row(
                sid, item, score,
                r.get("source", "tap"),
                float(r.get("confidence", 1.0) or 1.0)))
        return {"ok": True, "payload": nz.build_normalized_payload(assessment_id, clean)}

    def build_config_text(self, normalized_rows, assessment_id):
        """归一化长表 → BKT 导入用长表 CSV 文本（student_id,item_id,score,...）。

        说明：采集层与 BKT 内核通过配置文件交接，不直接写内核状态；
        导出的 CSV/JSON 可由主程序“导入配置表”读入（CONFIG_VERSION 2 长表）。
        """
        r = self.build_normalized(assessment_id, normalized_rows)
        payload = r["payload"]
        lines = [",".join(payload["columns"])]
        for row in payload["rows"]:
            lines.append(",".join(str(row[c]) for c in payload["columns"]))
        return {"ok": True, "csv": "\n".join(lines), "json": payload}
