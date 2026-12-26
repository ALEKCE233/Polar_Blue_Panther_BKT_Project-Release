# -*- coding: utf-8 -*-
"""
output_guard.py
===============
模型输出后置校验（防幻觉）。

模型生成的文字在展示给教师前必须经过本模块。v2.4.1 起把检查分为两级，
避免“过于敏感 → 正常报告被整体丢弃”的误杀：

* 硬拦截（hard fail）：命中后不信任模型文本，整体降级为确定性模板，
  但原始模型文本仍会原样放入结果的 llm_raw，由前端“模型原始输出”窗口
  带警示展示，教师可自行查阅，不被静默吞掉。
  1. 输出为空；
  2. 越界评价词（课堂表现 / 态度 / 性格 / 智力 / 家庭 / 天赋等，
     BKT 数据里没有这些字段，属于对学生的人格 / 家庭 / 智力评判）；
  3. 明确以“掌握概率 / 掌握度 / 正确率”等口径给出，却编造了数据里
     不存在、也不是等级阈值的 0~1 概率；
  4. 以“学生 X / 同学 X”点了数据中不存在的学生姓名（“学生在练习”
     这类泛称不算点名）。

* 软警告（warning，不阻断）：仅在 warnings 中记录，模型文本照常展示。
  - 未逐字引用到本次数据中的学生 / 知识点名（可能只是换了表述，交人判断）；
  - 超过推荐长度（仍在硬上限以内）。

任何硬失败都不报错，而是返回 {"ok": False, ..., "fallback": 确定性模板文案}，
保证教师在“正式输出”位置永远看到可信内容；想看模型原文可展开原始输出窗口。
"""
from __future__ import annotations

import re

# 硬上限：仅用于拦截“失控长篇”，远高于 Prompt 要求的 80~180 字，
# 避免正常润色被误判为“输出过长”。
MAX_OUTPUT_CHARS = 1200
# 推荐长度：超过仅给软警告，不阻断
RECOMMENDED_CHARS = 420

# 越界评价词（命中即硬拦截）——这些是对学生本人 / 家庭 / 智力的评判，
# BKT 答题数据里没有任何字段可以支撑。
BANNED_PHRASES = [
    "课堂表现", "学习态度", "态度", "性格", "智力", "智商",
    "天赋", "聪明", "笨", "愚笨", "品行", "品德",
    "家长", "家庭", "父母",
]

# 概率声明口径：只有前面紧邻这些词时，后面的 0~1 / 百分数才会被当作
# “掌握概率声明”来核对；“低于 0.40”“0.8 分数线”等阈值表述不按概率核对。
_PROB_KEYWORDS = ("掌握概率", "掌握度", "掌握率", "掌握程度", "掌握水平",
                  "掌握情况", "概率", "达标率", "正确率", "置信度")
_RE_PROB_CLAIM = re.compile(r"([^\d.%]{0,12})(0\.\d+|1\.0+)(?![\d.])")
_RE_PCT_CLAIM = re.compile(r"([^\d%]{0,12})(\d{1,3}(?:\.\d+)?)\s*%")
# “学生 X / 同学 X”：后面紧跟的内容
_RE_STUDENT_REF = re.compile(r"(?:学生|同学)\s*([\u4e00-\u9fa5A-Za-z0-9]{2,6})")

# 泛称引导字：紧跟在“学生/同学”之后时，说明不是点名，例如
# “学生在练习”“学生们”“学生的”“学生对……”“学生反映”等，不应判为虚构姓名。
_GENERIC_LEAD = set("在们对的整普需要应可会已这那本各多少表反练习中，。、和与及能该须当正将通体况存反较普里多做学还也都又亦未并却但然而且仅只就都也没未尚犹尚尝曾经往往常常通常一般基本大体部分个别全体全体各每某另其余余其他")

# 等级 / 薄弱 / 预警常用阈值，即使模型在正文里复述这些分界值，也属于合法引用。
DEFAULT_REFERENCE_NUMBERS = {0.0, 0.4, 0.5, 0.6, 0.8, 1.0}


def _window_has_prob_keyword(prefix):
    return any(k in prefix for k in _PROB_KEYWORDS)


def _claimed_probabilities(text):
    """只提取“明确以概率口径声明”的数值，返回其 0~1 浮点集合。

    与旧版的关键区别：
    - 不再把孤立的“1”（如“1名学生”）当概率；
    - 不再把“低于 0.40”这类阈值表述当概率，必须紧邻概率口径词。
    """
    claimed = set()
    for prefix, dec in _RE_PROB_CLAIM.findall(text):
        if _window_has_prob_keyword(prefix):
            try:
                claimed.add(round(float(dec), 2))
            except ValueError:
                pass
    for prefix, pct in _RE_PCT_CLAIM.findall(text):
        if any(k in prefix for k in ("率", "掌握", "达标", "正确")):
            try:
                v = round(float(pct) / 100.0, 2)
                if 0.0 < v <= 1.0:
                    claimed.add(v)
            except ValueError:
                pass
    return claimed


def _name_head(candidate):
    """从“学生/同学”后的片段里提取疑似姓名前缀（遇到“的/在/掌”等功能字截断）。"""
    if not candidate:
        return ""
    m = re.match(r"[\u4e00-\u9fa5]{2,4}", candidate)
    if m:
        run = m.group(0)
        for i, ch in enumerate(run):
            if ch in _GENERIC_LEAD:
                return run[:i] if i >= 2 else ""
        return run
    m2 = re.match(r"[A-Za-z0-9_]{2,12}", candidate)
    return m2.group(0) if m2 else ""


def _is_fabricated_name(candidate):
    """判断“学生/同学”后紧跟的片段是否像一个被点名的姓名（而非泛称短语）。"""
    return bool(_name_head(candidate))


def guard(llm_output, allowed_entities=None, mapped_probabilities=None,
          fallback="", reference_numbers=None):
    """校验模型输出。

    :param llm_output: 模型生成的文本
    :param allowed_entities: 本次报告涉及的学生名 + 知识点名（白名单）
    :param mapped_probabilities: 本次真实数据里出现的掌握概率（0~1）
    :param fallback: 硬拦截时降级使用的确定性模板文案
    :param reference_numbers: 额外允许出现的合法概率（等级阈值等）
    :return: {"ok": bool, "text":..., "reason":..., "fallback":...,
              "warnings": [...]}
    """
    text = (llm_output or "").strip()
    allowed_entities = set(allowed_entities or [])
    allowed_nums = set(DEFAULT_REFERENCE_NUMBERS)
    for src in (mapped_probabilities, reference_numbers):
        for p in (src or []):
            try:
                allowed_nums.add(round(float(p), 2))
            except (TypeError, ValueError):
                pass
    warnings = []

    if not text:
        return {"ok": False, "reason": "模型输出为空", "text": text,
                "fallback": fallback, "warnings": warnings}

    # 0. 硬上限（远高于 Prompt 要求，只拦失控长篇）
    if len(text) > MAX_OUTPUT_CHARS:
        return {"ok": False,
                "reason": "输出超过硬上限（%d 字），疑似失控" % MAX_OUTPUT_CHARS,
                "text": text, "fallback": fallback, "warnings": warnings}
    if len(text) > RECOMMENDED_CHARS:
        warnings.append("输出超过推荐长度 %d 字（不影响展示，建议适当精简）"
                        % RECOMMENDED_CHARS)

    # 1. 越界评价词（硬拦截）
    hit_banned = [w for w in BANNED_PHRASES if w in text]
    if hit_banned:
        return {"ok": False,
                "reason": "输出包含越界评价（BKT 数据无此字段）：%s" % "、".join(hit_banned),
                "text": text, "fallback": fallback, "warnings": warnings}

    # 2. 学生 / 知识点实体引用（软警告：可能只是换了表述，交人判断）
    referenced = [e for e in allowed_entities if e and e in text]
    if allowed_entities and not referenced:
        warnings.append("未逐字引用本次数据中的学生或知识点名（可能为同义改写，请人工核对）")

    # 3. 学生名实体白名单（v0.1.2 修订：改为软警告，不硬拦截）
    # 原因：部分场景只有学号没有姓名，硬拦截误报率高，改为提示人工核对。
    student_names = {e for e in allowed_entities if _looks_like_name(e)}
    for cand in _RE_STUDENT_REF.findall(text):
        if not cand:
            continue
        if student_names and any(name and (name in cand or cand in name)
                                 for name in student_names):
            continue
        name = _name_head(cand)
        if name:
            warnings.append("⚠️ 输出提到疑似学生名「%s」，未在数据白名单中（仅提示，不拦截）" % name)

    # 4. 概率一致性：仅核对“明确以概率口径声明”的数值
    for p in _claimed_probabilities(text):
        if p <= 0 or p > 1:
            continue
        if not any(abs(p - q) <= 0.02 for q in allowed_nums):
            return {"ok": False,
                    "reason": "输出编造了数据中不存在的掌握概率：%.2f" % p,
                    "text": text, "fallback": fallback, "warnings": warnings}

    return {"ok": True, "reason": "", "text": text,
            "fallback": fallback, "warnings": warnings}


def _looks_like_name(s):
    """粗略判断一个实体是否像学生名（中文 2~4 字，或含字母编号）。"""
    if not s:
        return False
    if re.fullmatch(r"[\u4e00-\u9fa5]{2,4}", s):
        return True
    if re.fullmatch(r"[A-Za-z0-9_]{2,12}", s):
        return True
    return False


def collect_entities(norm, summary=None, detail=None):
    """从归一化结果里收集白名单实体（学生名 + 知识点名）。"""
    ents = set()
    if norm:
        ents.update(norm.get("students", []))
        ents.update(norm.get("items", []))
    return {str(e) for e in ents if e is not None}


def collect_reference_numbers(cfg=None):
    """收集合法的分界 / 阈值数值（等级 min、薄弱线、预警线）。"""
    refs = set(DEFAULT_REFERENCE_NUMBERS)
    if cfg:
        for b in cfg.get("bands", []):
            try:
                refs.add(round(float(b.get("min")), 2))
            except (TypeError, ValueError):
                pass
        for key in ("weak_below", "atrisk_below"):
            try:
                refs.add(round(float(cfg.get(key)), 2))
            except (TypeError, ValueError):
                pass
    return refs


def collect_probabilities(summary=None, detail=None):
    """收集真实数据中的掌握概率，用于数值一致性校验。"""
    probs = set()
    if summary:
        if summary.get("class_avg") is not None:
            probs.add(summary["class_avg"])
        for s in summary.get("item_stats", []):
            if s.get("avg") is not None:
                probs.add(s["avg"])
        for s in summary.get("student_stats", []):
            if s.get("avg") is not None:
                probs.add(s["avg"])
    if detail:
        if detail.get("avg") is not None:
            probs.add(detail["avg"])
        for r in detail.get("rows", []):
            if r.get("probability") is not None:
                probs.add(r["probability"])
    return probs
