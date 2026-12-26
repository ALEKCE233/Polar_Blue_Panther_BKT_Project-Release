# -*- coding: utf-8 -*-
"""
prompt_builder.py
=================
Prompt 槽位填充器（受控生成）。

模型不是自由发挥：把确定性规则映射结果（人数、均值、薄弱项、预警名单、逐知识点等级）
塞进固定槽位，模板本身已经写死了硬约束——
“只允许润色，不允许添加数据中没有的信息，不允许推测课堂表现”。

v0.1.0 修订：角色不再内置写死“小学数学教师”。
  - 学科角色/指导语（role_cn / guidance_cn）来自小学桥接里“学科 Plugin”的
    data/prompt_profile.json，桥接只做中转；
  - 没有活动学科（平台面向各学段、各学科教师与教研人员）时，使用学科中立默认角色。
"""
from __future__ import annotations

import os

_ADDON_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_PROMPTS_DIR = os.path.join(_ADDON_ROOT, "eternal_sofia", "prompts")

# 学科中立的默认角色（未激活任何学科桥接 / 学科 Plugin 时使用）
DEFAULT_ROLE = "你是一名严谨的 BKT 学情分析助手，面向各学段、各学科的教师与教育研究者。"
DEFAULT_GUIDANCE = (
    "（当前未指定学段与学科）请保持学科中立：不要预设学生处于小学，"
    "也不要假设是数学、语文或任何具体学科；只依据给定数据描述学情，"
    "教学建议用各学科通用、不绑定特定学科内容的语言表达。"
)

# 风格滑条：0=专业深度型，100=活泼灵动型
STYLE_PROFESSIONAL = (
    "专业深度型：语言严谨、客观，用教育学术语表达，"
    "侧重数据模式分析与教学问题推断，结论明确、逻辑清晰。"
)
STYLE_FRIENDLY = (
    "活泼灵动型：语言亲切、口语化，像和同事聊天一样自然，"
    "可以用'你有没有发现''我猜可能是'这样的表达，"
    "但仍然要保持专业素养，不能太随意。"
)


def style_instruction(level: int) -> str:
    """根据风格滑条值（0~100）返回风格指导语。"""
    if level <= 25:
        return STYLE_PROFESSIONAL
    if level <= 50:
        return (
            "专业严谨为主，偶尔可以用一两句口语化的表达拉近距离，"
            "但整体仍然保持客观、逻辑清晰的风格。"
        )
    if level <= 75:
        return (
            "亲切自然为主，像和同事交流一样，"
            "可以适当用一些口语化的表达和设问，"
            "但仍然要基于数据，不能太随意。"
        )
    return STYLE_FRIENDLY


def resolve_role_guidance(profile):
    """把学科 Plugin 的提示词画像转成模板里的 {role} / {subject_guidance} 槽位。

    profile 为 None / 空 / 缺字段时回退到学科中立默认值，绝不抛错。
    """
    profile = profile or {}
    role = str(profile.get("role_cn") or "").strip() or DEFAULT_ROLE
    stage = str(profile.get("stage") or "").strip()
    subj_cn = str(profile.get("subject_cn") or "").strip()
    guidance = str(profile.get("guidance_cn") or "").strip() or DEFAULT_GUIDANCE
    head = ("【当前学段·学科】%s%s。" % (stage, subj_cn)) if subj_cn else ""
    return role, head + guidance


class _SafeDict(dict):
    """缺少槽位时填空串，而不是抛 KeyError。"""

    def __missing__(self, key):
        return ""


def _list_zh(items):
    items = [str(x) for x in items if x is not None and str(x) != ""]
    return "、".join(items) if items else "无"


def load_template(name):
    """按逻辑名读取 prompts/<name>.txt；缺失返回 None。"""
    path = os.path.join(_PROMPTS_DIR, name + ".txt")
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception:
        return None


def fill(template, slots):
    """槽位填充；模板里的 {xxx} 用 slots 提供，缺失填空。"""
    safe = _SafeDict({k: ("" if v is None else str(v)) for k, v in slots.items()})
    try:
        return template.format_map(safe)
    except Exception:
        # 模板里若出现裸花括号，format_map 可能失败，退化为简单替换
        out = template
        for k, v in safe.items():
            out = out.replace("{%s}" % k, v)
        return out


def _role_slots(profile):
    role, guidance = resolve_role_guidance(profile)
    return {"role": role, "subject_guidance": guidance}


def build_class_prompt(summary, profile=None, curriculum_ref="", style_level=50):
    """班级总览 Prompt。profile 为活动学科 Plugin 的提示词画像（可空）。
    curriculum_ref 为课标摘要参考资料（可空）。
    style_level 为风格滑条值（0=专业深度，100=活泼灵动）。"""
    tpl = load_template("class_summary")
    if not tpl:
        return ""
    item_lines = "；".join(
        "%s 平均 %.2f（%s）" % (s["item"], s["avg"], (s["grade"] or {}).get("grade_label", "—"))
        for s in summary.get("item_stats", []) if s["avg"] is not None
    ) or "无"
    cur_ref_text = ""
    if curriculum_ref:
        cur_ref_text = "\n【课标参考资料（可用于理解知识点的教学要求，但不能编造课标里没有的内容）】\n" + curriculum_ref
    slots = {
        "total_students": summary.get("total_students"),
        "total_items": summary.get("total_items"),
        "class_avg": ("数据不足" if summary.get("class_avg") is None
                      else "%.2f" % summary["class_avg"]),
        "class_grade": (summary.get("class_grade") or {}).get("grade_label", "—"),
        "weak_items": _list_zh(summary.get("weak_items")),
        "at_risk_students": _list_zh(summary.get("at_risk_students")),
        "item_lines": item_lines,
        "curriculum_ref": cur_ref_text,
        "style_instruction": style_instruction(style_level),
    }
    slots.update(_role_slots(profile))
    return fill(tpl, slots)


def build_student_prompt(detail, profile=None, curriculum_ref="", style_level=50):
    """单生详评 Prompt。profile 为活动学科 Plugin 的提示词画像（可空）。
    curriculum_ref 为课标摘要参考资料（可空）。
    style_level 为风格滑条值（0=专业深度，100=活泼灵动）。"""
    tpl = load_template("student_detail")
    if not tpl:
        return ""
    lines = "；".join(
        "%s 掌握概率 %.2f（%s，建议%s）" % (
            r["item"], r["probability"],
            (r["grade"] or {}).get("grade_label", "—"),
            (r["grade"] or {}).get("recommended_action", ""))
        for r in detail.get("rows", []) if r["probability"] is not None
    ) or "无"
    cur_ref_text = ""
    if curriculum_ref:
        cur_ref_text = "\n【课标参考资料（可用于理解知识点的教学要求，但不能编造课标里没有的内容）】\n" + curriculum_ref
    slots = {
        "student": detail.get("student"),
        "avg": ("数据不足" if detail.get("avg") is None else "%.2f" % detail["avg"]),
        "grade": (detail.get("grade") or {}).get("grade_label", "—"),
        "weak_items": _list_zh(detail.get("weak_items")),
        "rows": lines,
        "curriculum_ref": cur_ref_text,
        "style_instruction": style_instruction(style_level),
    }
    slots.update(_role_slots(profile))
    return fill(tpl, slots)


def build_office_prompt(summary, profile=None):
    """办公报告中的 AI 段落 Prompt（与班级总览一致的受控约束）。"""
    return build_class_prompt(summary, profile)
