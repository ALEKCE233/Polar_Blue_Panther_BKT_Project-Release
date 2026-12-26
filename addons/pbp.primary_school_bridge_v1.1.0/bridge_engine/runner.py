# -*- coding: utf-8 -*-
"""PrimarySchoolBridge 入口类（v1.1.0）

v1.1.0 修订：
- 学科集合扩为 7 个（语文/数学/英语/科学/美术 + STEAM/STEM 跨学科）；
- 学科勾选开关（勾选卡片）：只有“真实存在并已注册”的学科插件才出卡片；
- AI 提示词画像（角色/指导语）由各学科 Plugin 自己的 data/prompt_profile.json
  提供，桥接只负责中转给 Eternal Sofia 等 LLM 模组，LLM 模组不再内置任何学科角色。
"""
from .preprocessor import Preprocessor
from .assessor import Assessor
from .literacy import LiteracyMapper
from .grouper import Grouper
from .bkt_params import BKTParams
from . import literacy_dimensions as ld


# 学科与其插件命名空间（v1.1.0，含 STEAM/STEM 跨学科）
SUBJECT_PLUGIN_NS = {
    "chinese": "pbp.plugins.primary_school.chinese",
    "math": "pbp.plugins.primary_school.math",
    "english": "pbp.plugins.primary_school.english",
    "science": "pbp.plugins.primary_school.science",
    "art": "pbp.plugins.primary_school.art",
    "steam": "pbp.plugins.primary_school.steam",
    "stem": "pbp.plugins.primary_school.stem",
}

GREY_BOX_GET_STATE = "pbp.addons.grey_box.get_state"
GREY_BOX_GET_MC = "pbp.addons.grey_box.get_monte_carlo_state"


class PrimarySchoolBridge:
    """小学课标 BKT 桥接外挂模组入口（v1.1.0）"""

    def __init__(self, registry, host_app):
        self.registry = registry
        self.host_app = host_app
        self.namespace = "pbp.addons.primary_school_bridge"
        self.plugin_registry = {}
        self._pp = Preprocessor()
        self._as = Assessor()
        self._lm = LiteracyMapper()
        self._gr = Grouper()
        self._bp = BKTParams()
        # v1.1.0：当前教师正在查看/评价的学科（由学科面板勾选卡片时写入）
        self._active_subject = None
        # v1.1.0：教师在勾选卡片上手动开关的学科（sid -> bool）。
        # 严格 opt-in：未显式勾选时一律不启用，平台不预设任何学科（含数学），
        # 教师勾选哪个学科，哪个学科才参与追踪并成为 AI 报告的活动学科。
        self._subject_toggles = {}

    def on_load(self):
        self.registry.register(self.namespace, "preprocess", self._pp.run)
        self.registry.register(self.namespace, "validate_record", self._pp.validate)
        self.registry.register(self.namespace, "assess_level", self._as.assess)
        self.registry.register(self.namespace, "get_level_thresholds", self._as.get_thresholds)
        self.registry.register(self.namespace, "map_literacy", self._lm.map)
        self.registry.register(self.namespace, "group_students", self._gr.group)
        self.registry.register(self.namespace, "get_bkt_params", self._bp.get_params)
        # v1.1.0：学科导航 / 素养维度 / 灰箱置信度（供学科面板与 Eternal-Sofia 联动）
        self.registry.register(self.namespace, "set_active_subject", self._set_active_subject)
        self.registry.register(self.namespace, "get_active_subject", self._get_active_subject)
        self.registry.register(self.namespace, "get_enabled_subjects", self._get_enabled_subjects)
        self.registry.register(self.namespace, "get_subjects", self._get_subjects)
        self.registry.register(self.namespace, "get_literacy_dimensions", self._get_literacy_dimensions)
        self.registry.register(self.namespace, "evaluate_literacy", self._evaluate_literacy)
        self.registry.register(self.namespace, "get_grey_box_confidence", self._get_grey_box_confidence)
        # v1.1.0 修订：学科勾选卡片开关
        self.registry.register(self.namespace, "set_subject_enabled", self._set_subject_enabled)
        # v1.1.0 修订：AI 提示词画像中转（真正的提示词来自学科 Plugin）
        self.registry.register(self.namespace, "get_subject_prompt_profile", self._get_subject_prompt_profile)
        self.registry.register(self.namespace, "get_active_prompt_profile", self._get_active_prompt_profile)
        # v1.2.0 新增：课标摘要知识库（供 Eternal-Sofia AI 模组调用）
        self.registry.register(self.namespace, "get_curriculum_summary", self._get_curriculum_summary)

    def on_unload(self):
        self.registry.unregister_namespace(self.namespace)

    def get_plugin_registry(self):
        return self.plugin_registry

    # ------------------------------------------------------------------
    # v1.1.0 联动接口
    # ------------------------------------------------------------------
    def _has(self, full_name):
        try:
            return bool(self.registry and self.registry.has(full_name))
        except Exception:
            return False

    def _is_installed(self, sid):
        """该学科插件是否真实存在并已注册（不做任何关键词猜测）。"""
        ns = SUBJECT_PLUGIN_NS.get(sid)
        return bool(ns and self._has(ns + ".get_knowledge_blocks"))

    def _user_enabled(self, sid):
        """教师勾选状态；严格 opt-in，未显式勾选即 False（不预设任何学科）。"""
        return bool(self._subject_toggles.get(sid, False))

    def _set_active_subject(self, subject):
        """教师在学科面板切换学科时写入；归一化，非法返回 ok=False。"""
        sid = ld.normalize_subject(subject)
        if sid is None:
            self._active_subject = None
            return {"ok": False, "error": "未知学科：%s" % subject}
        self._active_subject = sid
        spec = next((s for s in ld.get_subjects() if s["id"] == sid), None)
        return {"ok": True, "subject": sid,
                "subject_cn": spec["name_cn"] if spec else sid}

    def _get_active_subject(self):
        """返回当前活动学科（含名称）；未选择返回 active=False。"""
        if not self._active_subject:
            return {"active": False, "subject": None}
        spec = next((s for s in ld.get_subjects() if s["id"] == self._active_subject), None)
        return {
            "active": True,
            "subject": self._active_subject,
            "subject_cn": spec["name_cn"] if spec else self._active_subject,
            "subject_en": spec["name_en"] if spec else self._active_subject,
        }

    def _get_subjects(self):
        """返回全部学科定义。"""
        return ld.get_subjects()

    def _get_enabled_subjects(self):
        """返回学科清单及其状态：
        - installed：学科插件真实存在并已注册（卡片只对这些学科出现）；
        - user_enabled：教师勾选开关（严格 opt-in，默认不勾选，不预设学科）；
        - active：是否为当前 Sofia 读取的活动学科；
        - enabled：installed 且 user_enabled（向后兼容字段）。
        """
        out = []
        for s in ld.get_subjects():
            sid = s["id"]
            ns = SUBJECT_PLUGIN_NS.get(sid)
            installed = self._is_installed(sid)
            user_enabled = self._user_enabled(sid)
            out.append({
                "subject": sid,
                "subject_cn": s["name_cn"],
                "subject_en": s["name_en"],
                "cross_disciplinary": bool(s.get("cross_disciplinary")),
                "plugin_namespace": ns,
                "installed": installed,
                "user_enabled": user_enabled,
                "active": (sid == self._active_subject),
                "enabled": installed and user_enabled,
            })
        return out

    def _set_subject_enabled(self, subject, enabled):
        """勾选卡片：开关某学科知识追踪（v1.1.1 修订：不再自动设为活动学科）。
        - 只对真实存在的学科插件生效；
        - 勾选（True）：仅启用该学科的数据统计与知识组块；
        - 取消勾选（False）：仅停用该学科；若它是活动学科，清空活动学科（由用户从下拉菜单重新选择）。
        - 活动学科由 set_active_subject() 单独设置，与勾选解耦。"""
        sid = ld.normalize_subject(subject)
        if sid is None:
            return {"ok": False, "error": "未知学科：%s" % subject}
        if not self._is_installed(sid):
            return {"ok": False, "error": "该学科插件未安装：%s" % sid}
        self._subject_toggles[sid] = bool(enabled)
        # 取消勾选时，若它正是活动学科，清空活动学科（用户从下拉菜单重新选）
        if not enabled and self._active_subject == sid:
            self._active_subject = None
        return {"ok": True, "subject": sid, "user_enabled": bool(enabled),
                "active_subject": self._active_subject}

    # ------------------------------------------------------------------
    # AI 提示词画像中转（真正的提示词来自学科 Plugin）
    # ------------------------------------------------------------------
    def _get_subject_prompt_profile(self, subject):
        """向指定学科 Plugin 索取其提示词画像（角色/指导语）。"""
        sid = ld.normalize_subject(subject)
        if sid is None:
            return {"ok": False, "error": "未知学科：%s" % subject}
        ns = SUBJECT_PLUGIN_NS.get(sid)
        if not ns or not self._is_installed(sid):
            return {"ok": False, "installed": False, "subject": sid,
                    "error": "该学科插件未安装：%s" % sid}
        if not self._has(ns + ".get_prompt_profile"):
            return {"ok": False, "installed": True, "subject": sid,
                    "error": "该学科插件未提供提示词画像接口（旧版插件）"}
        try:
            profile = self.registry.call(ns + ".get_prompt_profile")
        except Exception as e:  # noqa: BLE001
            return {"ok": False, "subject": sid, "error": "读取提示词画像失败：%s" % e}
        return {"ok": True, "subject": sid, "profile": profile or {}}

    def _get_active_prompt_profile(self):
        """返回当前活动学科（否则取第一个已勾选学科）的提示词画像；
        没有任何学科插件时返回 active=False，由 LLM 模组使用学科中立的默认角色。"""
        sid = self._active_subject
        if sid is None or not self._is_installed(sid) or not self._user_enabled(sid):
            sid = next((s["subject"] for s in self._get_enabled_subjects()
                        if s["installed"] and s["user_enabled"]), None)
        if sid is None:
            return {"ok": True, "active": False, "subject": None, "profile": None}
        r = self._get_subject_prompt_profile(sid)
        if not r.get("ok"):
            return {"ok": True, "active": False, "subject": sid, "profile": None,
                    "error": r.get("error")}
        return {"ok": True, "active": True, "subject": sid, "profile": r.get("profile")}

    # ------------------------------------------------------------------
    # v1.2.0 课标摘要知识库（供 Eternal-Sofia AI 模组调用）
    # ------------------------------------------------------------------
    def _get_curriculum_summary(self, subject=None):
        """读取指定学科的 2022 课标摘要文件，作为 AI 模组的外置知识库参考。
        未指定学科时返回当前活动学科的课标摘要。
        返回格式：{"ok": True, "subject": sid, "summary": "课标摘要文本"}"""
        import os
        sid = ld.normalize_subject(subject) if subject else self._active_subject
        if sid is None:
            return {"ok": False, "error": "未指定学科且无活动学科"}
        if not self._is_installed(sid):
            return {"ok": False, "subject": sid, "error": "该学科插件未安装：%s" % sid}
        # 学科中文名映射
        subject_cn_map = {
            "chinese": "语文", "math": "数学", "english": "英语",
            "science": "科学", "art": "美术",
        }
        cn_name = subject_cn_map.get(sid, sid)
        # 课标文件路径：plugins/pbp.primary_school.{sid}_v1.1.0/data/{学科}_2022课标摘要.md
        plugin_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        curriculum_file = os.path.join(
            plugin_dir, "plugins", "pbp.primary_school.%s_v1.1.0" % sid,
            "data", "%s_2022课标摘要.md" % cn_name)
        if not os.path.isfile(curriculum_file):
            return {"ok": False, "subject": sid, "error": "课标摘要文件不存在：%s" % curriculum_file}
        try:
            with open(curriculum_file, "r", encoding="utf-8") as f:
                content = f.read()
            # 只返回前 2000 字，避免 prompt 过长
            if len(content) > 2000:
                content = content[:2000] + "\n...（后续内容已省略，如需完整课标请查阅官方文件）"
            return {"ok": True, "subject": sid, "summary": content}
        except Exception as e:
            return {"ok": False, "subject": sid, "error": "读取课标摘要失败：%s" % e}

    def _get_literacy_dimensions(self, subject):
        """返回指定学科的素养维度定义（供雷达图 / Sofia 渲染）。"""
        sid = ld.normalize_subject(subject)
        if sid is None:
            return {"ok": False, "error": "未知学科：%s" % subject}
        return {"ok": True, "subject": sid, "dimensions": ld.get_dimensions(sid)}

    def _get_grey_box_confidence(self):
        """只读灰箱状态与蒙特卡洛结果；灰箱未加载时 available=False。"""
        state = {"available": False, "active": False, "mode": "",
                 "alpha": 0.0, "ran_in_session": False, "monte_carlo": None}
        if not self._has(GREY_BOX_GET_STATE):
            return state
        try:
            gs = self.registry.call(GREY_BOX_GET_STATE)
            state.update({
                "available": True,
                "active": bool(gs.get("active")),
                "mode": gs.get("mode", ""),
                "alpha": gs.get("alpha", 0.0),
                "ran_in_session": bool(gs.get("ran_in_session")),
                "last_run": gs.get("last_run"),
            })
        except Exception:
            pass
        if self._has(GREY_BOX_GET_MC):
            try:
                state["monte_carlo"] = self.registry.call(GREY_BOX_GET_MC)
            except Exception:
                state["monte_carlo"] = None
        return state

    def _evaluate_literacy(self, subject, bkt_result, use_monte_carlo=True):
        """计算指定学科的素养分；若灰箱已开启并已采样，自动叠加置信度。"""
        sid = ld.normalize_subject(subject) or self._active_subject
        if sid is None:
            return {"ok": False, "error": "未指定学科且无活动学科"}
        mc_state = None
        if use_monte_carlo:
            conf = self._get_grey_box_confidence()
            if conf.get("available") and conf.get("monte_carlo"):
                mc_state = conf["monte_carlo"]
        return ld.evaluate(sid, bkt_result, mc_state=mc_state)
