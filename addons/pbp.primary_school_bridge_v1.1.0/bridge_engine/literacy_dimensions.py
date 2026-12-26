# -*- coding: utf-8 -*-
"""
literacy_dimensions.py —— 学科核心素养维度引擎（v1.1.0 新增，对标 2022 新课标）
================================================================================

职责：
  1. 给出五个学科的核心素养维度定义（语文/数学/英语/科学/美术，2022 年版课标）；
  2. 把 BKT 的“知识点（组块）掌握概率”按关键词映射到学科素养维度，
     输出“素养分 + 等级”；
  3. 若灰箱模组提供了蒙特卡洛结果（μ/σ/95%CI），聚合出各维度的置信度
     （σ<0.05 高 / 0.05~0.10 中 / >0.10 低），供学科面板与 Eternal-Sofia 只读使用。

设计红线（与企划一致）：
  * 本模块只读 BKT 结果，不调用、不修改 bkt_core；
  * 不直接 import 灰箱 GreyBoxRunner，蒙特卡洛结果由调用方（bridge runner）
    从注册表 `pbp.addons.grey_box.get_monte_carlo_state` 只读取得后传入；
  * 关键词映射是“可解释的启发式”：当 BKT 组块名与任何维度关键词都不匹配时，
    该维度记为 None（无数据），绝不编造素养分；班级总体均值始终给出，保证可降级。
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional


# 等级阈值（与 Sofia / 桥接 assessor 的三档一致：0.80 / 0.40）
def _grade_of(p: Optional[float]) -> Optional[Dict[str, str]]:
    if p is None:
        return None
    if p >= 0.80:
        return {"grade_key": "mastered", "grade_label": "熟练掌握", "grade_label_en": "Mastered"}
    if p >= 0.40:
        return {"grade_key": "proficient", "grade_label": "基本掌握", "grade_label_en": "Proficient"}
    return {"grade_key": "needs_help", "grade_label": "未掌握", "grade_label_en": "Needs Help"}


# 五个学科：id -> 名称 + 素养维度（key / 中文名 / 英文名 / 关键词）
# 关键词用于把 BKT 组块名（教师可自定义）匹配到维度；按顺序优先匹配，
# 一个组块只计入第一个命中的维度，避免重复计数。
SUBJECTS: Dict[str, Dict[str, Any]] = {
    "chinese": {
        "id": "chinese", "name_cn": "语文", "name_en": "Chinese",
        "dimensions": [
            {"key": "cultural_confidence", "name_cn": "文化自信", "name_en": "Cultural Confidence",
             "keywords": ["古诗", "古文", "汉字", "传统", "节日", "文化", "起源", "经典", "诵读", "课文"]},
            {"key": "language_use", "name_cn": "语言运用", "name_en": "Language Use",
             "keywords": ["拼音", "识字", "写字", "书写", "朗读", "口语", "交际", "习作", "写话",
                          "阅读", "词汇", "字", "词", "句", "默读", "表达"]},
            {"key": "thinking", "name_cn": "思维能力", "name_en": "Thinking Ability",
             "keywords": ["理解", "逻辑", "信息", "提取", "梳理", "探究", "标点", "规律",
                          "推理", "概括", "思考", "判断"]},
            {"key": "aesthetic_creation", "name_cn": "审美创造", "name_en": "Aesthetic Creation",
             "keywords": ["鉴赏", "欣赏", "审美", "诗歌", "文学", "创意", "创作", "童话", "艺术"]},
        ],
    },
    "math": {
        "id": "math", "name_cn": "数学", "name_en": "Math",
        "dimensions": [
            {"key": "observe", "name_cn": "会用数学眼光观察", "name_en": "Observe Mathematically",
             "keywords": ["数的认识", "数感", "量感", "常见的量", "图形", "几何", "测量", "认识",
                          "位置", "符号", "空间", "长度", "面积", "体积", "形状"]},
            {"key": "think", "name_cn": "会用数学思维思考", "name_en": "Think Mathematically",
             "keywords": ["数的运算", "运算", "计算", "口算", "估算", "推理", "方程", "比例",
                          "规律", "逻辑", "应用题", "解决问题", "算式", "式子"]},
            {"key": "express", "name_cn": "会用数学语言表达", "name_en": "Express Mathematically",
             "keywords": ["统计", "概率", "数据", "可能", "实践", "调查", "图表", "模型",
                          "项目", "综合", "应用", "随机"]},
        ],
    },
    "english": {
        "id": "english", "name_cn": "英语", "name_en": "English",
        "dimensions": [
            {"key": "language_ability", "name_cn": "语言能力", "name_en": "Language Ability",
             "keywords": ["语音", "词汇", "语法", "语篇", "听", "说", "读", "写", "看",
                          "单词", "句型", "字母", "口语"]},
            {"key": "cultural_awareness", "name_cn": "文化意识", "name_en": "Cultural Awareness",
             "keywords": ["文化", "跨文化", "中外", "节日", "习俗", "festival", "culture"]},
            {"key": "thinking_quality", "name_cn": "思维品质", "name_en": "Thinking Quality",
             "keywords": ["逻辑", "批判", "创新", "推理", "判断", "思维", "think"]},
            {"key": "learning_ability", "name_cn": "学习能力", "name_en": "Learning Ability",
             "keywords": ["策略", "自主", "合作", "资源", "错题", "复习", "学习", "认知",
                          "调控", "交际", "learn"]},
        ],
    },
    "science": {
        "id": "science", "name_cn": "科学", "name_en": "Science",
        "dimensions": [
            {"key": "concept", "name_cn": "科学观念", "name_en": "Scientific Concepts",
             "keywords": ["物质", "结构", "性质", "变化", "生命", "地球", "宇宙", "稳态",
                          "概念", "现象", "材料", "能量"]},
            {"key": "thinking", "name_cn": "科学思维", "name_en": "Scientific Thinking",
             "keywords": ["推理", "因果", "判断", "模型", "假设", "逻辑", "思维", "分类", "比较"]},
            {"key": "inquiry_practice", "name_cn": "探究实践", "name_en": "Inquiry & Practice",
             "keywords": ["实验", "观察", "操作", "记录", "提出问题", "搜集证据", "计划",
                          "制造", "设计", "实践", "探究", "测量", "调查"]},
            {"key": "attitude_responsibility", "name_cn": "态度责任", "name_en": "Attitude & Responsibility",
             "keywords": ["态度", "兴趣", "合作", "分享", "责任", "实事求是", "创新", "参与", "环保"]},
        ],
    },
    "art": {
        "id": "art", "name_cn": "美术", "name_en": "Art",
        "dimensions": [
            {"key": "aesthetic_perception", "name_cn": "审美感知", "name_en": "Aesthetic Perception",
             "keywords": ["鉴赏", "欣赏", "赏析", "评述", "作品", "色彩", "线条", "形状",
                          "肌理", "感知", "美术"]},
            {"key": "art_expression", "name_cn": "艺术表现", "name_en": "Artistic Expression",
             "keywords": ["造型", "表现", "技法", "手工", "媒材", "绘画", "技能", "描摹", "素描"]},
            {"key": "creative_practice", "name_cn": "创意实践", "name_en": "Creative Practice",
             "keywords": ["创意", "设计", "创作", "主题", "应用", "制作", "综合", "手工"]},
            {"key": "cultural_understanding", "name_cn": "文化理解", "name_en": "Cultural Understanding",
             "keywords": ["美术史", "史", "文化", "传统", "中外", "社区", "跨学科", "民俗"]},
        ],
    },
    # v1.1.0 新增：STEAM / STEM 跨学科项目式学习（科学·技术·工程·[艺术·]·数学）。
    # 与单一学科不同，其“组块”多为跨学科任务环节，关键词按任务域匹配；
    # 无法归入任一维度的组块同样记为 None（无数据），绝不编造素养分。
    "steam": {
        "id": "steam", "name_cn": "STEAM 跨学科", "name_en": "STEAM (Integrated)",
        "cross_disciplinary": True,
        "dimensions": [
            {"key": "scientific_inquiry", "name_cn": "科学探究", "name_en": "Scientific Inquiry",
             "keywords": ["科学", "实验", "观察", "探究", "提出问题", "假设", "猜想", "搜集证据",
                          "验证", "现象", "原理", "物质", "生命"]},
            {"key": "tech_application", "name_cn": "技术应用", "name_en": "Technology Application",
             "keywords": ["技术", "工具", "编程", "程序", "数字", "软件", "信息", "3D", "三维",
                          "机器人", "传感器", "电子", "操作使用"]},
            {"key": "engineering_design", "name_cn": "工程设计", "name_en": "Engineering Design",
             "keywords": ["工程", "结构", "设计", "制作", "建造", "原型", "搭建", "测试",
                          "改进", "优化", "材料", "方案"]},
            {"key": "artistic_creation", "name_cn": "艺术创意", "name_en": "Artistic Creativity",
             "keywords": ["艺术", "审美", "美术", "音乐", "造型", "色彩", "创意", "人文",
                          "表达", "美感", "美化", "外观"]},
            {"key": "math_modeling", "name_cn": "数学建模", "name_en": "Mathematical Modeling",
             "keywords": ["数学", "测量", "数据", "统计", "模型", "计算", "比例", "几何",
                          "量化", "图表", "数量", "规律"]},
            {"key": "cross_integration", "name_cn": "跨学科整合", "name_en": "Cross-disciplinary Integration",
             "keywords": ["项目", "跨学科", "综合", "实践", "主题", "解决问题", "整合",
                          "steam", "协作", "成果", "展示"]},
        ],
    },
    "stem": {
        "id": "stem", "name_cn": "STEM 跨学科", "name_en": "STEM (Integrated)",
        "cross_disciplinary": True,
        "dimensions": [
            {"key": "scientific_inquiry", "name_cn": "科学探究", "name_en": "Scientific Inquiry",
             "keywords": ["科学", "实验", "观察", "探究", "提出问题", "假设", "猜想", "搜集证据",
                          "验证", "现象", "原理", "物质", "生命"]},
            {"key": "tech_application", "name_cn": "技术应用", "name_en": "Technology Application",
             "keywords": ["技术", "工具", "编程", "程序", "数字", "软件", "信息", "3D", "三维",
                          "机器人", "传感器", "电子", "操作使用"]},
            {"key": "engineering_design", "name_cn": "工程设计", "name_en": "Engineering Design",
             "keywords": ["工程", "结构", "设计", "制作", "建造", "原型", "搭建", "测试",
                          "改进", "优化", "材料", "方案"]},
            {"key": "math_modeling", "name_cn": "数学建模", "name_en": "Mathematical Modeling",
             "keywords": ["数学", "测量", "数据", "统计", "模型", "计算", "比例", "几何",
                          "量化", "图表", "数量", "规律"]},
            {"key": "systems_thinking", "name_cn": "系统思维", "name_en": "Systems Thinking",
             "keywords": ["系统", "整体", "关联", "因果", "协同", "流程", "跨学科", "项目",
                          "stem", "综合", "统筹", "解决问题"]},
        ],
    },
}

# 学科 id 与目录/插件命名空间的对应（pbp.primary_school.<id>）
SUBJECT_ALIASES = {
    "chinese": "chinese", "语文": "chinese",
    "math": "math", "数学": "math",
    "english": "english", "英语": "english",
    "science": "science", "科学": "science",
    "art": "art", "美术": "art",
    "steam": "steam", "steam跨学科": "steam",
    "stem": "stem", "stem跨学科": "stem",
}


def normalize_subject(subject: Any) -> Optional[str]:
    """把学科 id / 中文名 / 命名空间尾缀归一化为标准 id。"""
    if not subject:
        return None
    s = str(subject).strip().lower()
    if s in SUBJECTS:
        return s
    if s in SUBJECT_ALIASES:
        return SUBJECT_ALIASES[s]
    # 形如 pbp.primary_school.math
    if "primary_school." in s:
        tail = s.rsplit(".", 1)[-1]
        if tail in SUBJECTS:
            return tail
    # 中文包含匹配（如“小学数学”“STEAM 跨学科”）。学科集合以 SUBJECTS 为准，
    # 新增 STEAM/STEM 后无需在此手改，直接按别名表逐一判断。
    for cn, sid in SUBJECT_ALIASES.items():
        if sid not in SUBJECTS:
            continue
        if cn in str(subject):
            return sid
    return None


def get_subjects() -> List[Dict[str, str]]:
    """返回全部学科概要。"""
    return [{"id": v["id"], "name_cn": v["name_cn"], "name_en": v["name_en"]}
            for v in SUBJECTS.values()]


def get_dimensions(subject) -> List[Dict[str, str]]:
    """返回指定学科的素养维度定义（不含内部关键词）。"""
    sid = normalize_subject(subject)
    if sid is None:
        return []
    return [{"key": d["key"], "name_cn": d["name_cn"], "name_en": d["name_en"]}
            for d in SUBJECTS[sid]["dimensions"]]


def _to_prob(v: Any) -> Optional[float]:
    if v is None:
        return None
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    if f != f:  # NaN
        return None
    if f > 1.0:
        f = f / 100.0
    return max(0.0, min(1.0, f))


def _skill_scores(bkt_result: Dict[str, Any]) -> Dict[str, List[float]]:
    """从 BKT 结果 scores 抽取 {skill: [p, ...]}（按学生）。"""
    out: Dict[str, List[float]] = {}
    if not isinstance(bkt_result, dict):
        return out
    for row in bkt_result.get("scores", []) or []:
        if not isinstance(row, dict):
            continue
        skill = row.get("skill")
        if skill is None:
            skill = row.get("item")
        p = _to_prob(row.get("final", row.get("score")))
        if skill is None or p is None:
            continue
        out.setdefault(str(skill), []).append(p)
    return out


def _match_dimension(skill: str, dimensions: List[Dict[str, Any]]) -> Optional[str]:
    """按关键词把一个组块名匹配到第一个命中的维度 key。"""
    name = str(skill)
    for d in dimensions:
        for kw in d["keywords"]:
            if kw and kw in name:
                return d["key"]
    return None


def _confidence_level(avg_std: Optional[float]) -> Optional[Dict[str, Any]]:
    if avg_std is None:
        return None
    if avg_std < 0.05:
        return {"key": "high", "label_cn": "高置信", "label_en": "High", "color": "green"}
    if avg_std <= 0.10:
        return {"key": "mid", "label_cn": "中置信", "label_en": "Medium", "color": "yellow"}
    return {"key": "low", "label_cn": "低置信", "label_en": "Low", "color": "red"}


def evaluate(subject, bkt_result, mc_state=None) -> Dict[str, Any]:
    """计算某学科的素养分（维度均值）+ 班级总体 + 灰箱置信度。

    Args:
        subject: 学科 id / 中文名 / 命名空间尾缀
        bkt_result: 主程序 /api/run 的结果（含 scores）
        mc_state: 可选，灰箱 get_monte_carlo_state 返回（{mean,std,ci95,...}）

    Returns:
        {
          "ok", "subject", "subject_cn/en",
          "overall_avg", "overall_grade",
          "dimensions": [{key,name_cn,name_en,score,grade,matched_items,
                          confidence?, ci95?}],
          "unmatched_items": [...],
          "grey_box": {"available":bool,"confidence_summary":...}
        }
    """
    sid = normalize_subject(subject)
    if sid is None:
        return {"ok": False, "error": "未知学科：%s" % subject}
    spec = SUBJECTS[sid]
    dimensions = spec["dimensions"]

    skill_map = _skill_scores(bkt_result)
    items = list(skill_map.keys())

    # 组块 -> 维度
    dim_items: Dict[str, List[str]] = {d["key"]: [] for d in dimensions}
    unmatched: List[str] = []
    for item in items:
        dk = _match_dimension(item, dimensions)
        if dk:
            dim_items[dk].append(item)
        else:
            unmatched.append(item)

    # 蒙特卡洛 std / ci：{uid: {skill: x}}
    mc_std = (mc_state or {}).get("std") or {}
    mc_ci = (mc_state or {}).get("ci95") or {}
    mc_mean = (mc_state or {}).get("mean") or {}

    def _avg(vals):
        vals = [v for v in vals if v is not None]
        return round(sum(vals) / len(vals), 3) if vals else None

    all_probs: List[float] = []
    dim_out = []
    for d in dimensions:
        dk = d["key"]
        matched = dim_items[dk]
        scores: List[float] = []
        stds: List[float] = []
        ci_lows, ci_highs = [], []
        for item in matched:
            scores.extend(skill_map[item])
            # 聚合该组块在全体学生下的蒙特卡洛 std / ci
            for uid, skmap in mc_std.items():
                if isinstance(skmap, dict) and item in skmap:
                    try:
                        stds.append(float(skmap[item]))
                    except (TypeError, ValueError):
                        pass
            for uid, skmap in mc_ci.items():
                if isinstance(skmap, dict) and item in skmap:
                    ci = skmap[item]
                    try:
                        ci_lows.append(float(ci[0]))
                        ci_highs.append(float(ci[1]))
                    except (TypeError, ValueError, IndexError):
                        pass
        score = _avg(scores)
        all_probs.extend(scores)
        entry = {
            "key": dk,
            "name_cn": d["name_cn"],
            "name_en": d["name_en"],
            "score": score,
            "grade": _grade_of(score),
            "matched_items": matched,
            "matched_count": len(matched),
        }
        if stds:
            avg_std = round(sum(stds) / len(stds), 4)
            entry["std"] = avg_std
            entry["confidence"] = _confidence_level(avg_std)
            if ci_lows and ci_highs:
                entry["ci95"] = [round(sum(ci_lows) / len(ci_lows), 3),
                                 round(sum(ci_highs) / len(ci_highs), 3)]
        dim_out.append(entry)

    # 班级总体均值：用全部组块（即使未匹配到维度），保证总体结论始终可给
    overall_vals = [p for plist in skill_map.values() for p in plist]
    overall = _avg(overall_vals)

    # 置信度总体概要（低置信组块/学生）
    gb_info = {"available": bool((mc_state or {}).get("available")), "n_samples": (mc_state or {}).get("n_samples", 0)}
    if gb_info["available"]:
        low_cells = []
        for uid, skmap in mc_std.items():
            if not isinstance(skmap, dict):
                continue
            for item, std in skmap.items():
                try:
                    if float(std) > 0.10:
                        low_cells.append({"user_id": uid, "skill": item, "std": round(float(std), 4)})
                except (TypeError, ValueError):
                    pass
        gb_info["low_confidence_cells"] = low_cells[:50]
        gb_info["low_confidence_count"] = len(low_cells)

    return {
        "ok": True,
        "subject": sid,
        "subject_cn": spec["name_cn"],
        "subject_en": spec["name_en"],
        "overall_avg": overall,
        "overall_grade": _grade_of(overall),
        "dimensions": dim_out,
        "unmatched_items": unmatched,
        "grey_box": gb_info,
    }
