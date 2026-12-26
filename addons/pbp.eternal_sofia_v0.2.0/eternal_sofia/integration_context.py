# -*- coding: utf-8 -*-
"""
integration_context.py —— v2.4.1 跨模组联动上下文采集器
========================================================

职责：在 Eternal-Sofia 生成报告前，运行时（非 on_load，避免加载顺序问题）
经全局 registry 只读采集其它官方模组的确定性状态，汇总成一个“LLM 可读上下文块”：

  1. 灰箱增强模组（pbp.addons.grey_box）：是否开启、噪声强度 α、本会话是否已运行、
     蒙特卡洛 μ/σ/95%CI 的稳定性结论；
  2. 小学学科桥接（pbp.addons.primary_school_bridge）：当前教师正在评价的学科、
     该学科的核心素养维度分（对标 2022 课标），用于学科针对性/维度针对性建议；
  3. 三维矢量图（pbp.addons.chart3d）：读取其结构化矩阵，转译成纯文本“五档分布映射表”；
  4. 二维 D3 矢量图：与 BKT 同源，直接从归一化结果派生逐知识点均分映射，无需跨调用。

设计原则（与企划一致）：
  * 只“取数”，绝不改任何模组状态：不 import 灰箱/桥接/3D 代码，只用 registry.call；
  * 方法不存在、模组未启用一律 try/except 静默降级，对应小节标“未启用”，绝不报错；
  * 数据能不能被模型“看懂”是一回事，先保证数据“可达”：纯文本模型走本映射表，
    视觉模型（supports_vision=True）另行通过图像通道，本文件只负责数据面；
  * 所有可被模型引用的数值汇总进 allowed_numbers，供输出守卫白名单，避免误判为编造。

红线：科学学科“态度责任”维度名含输出守卫违禁词“态度”，送给模型时改写为
“科学责任与探究意愿”，并在文本里要求模型不要出现“态度/智商/性格”等评判词。
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

GREY_NS = "pbp.addons.grey_box"
BRIDGE_NS = "pbp.addons.primary_school_bridge"
CHART3D_NS = "pbp.addons.chart3d"

# 科学维度“态度责任”给模型看的安全表述（避开输出守卫违禁词“态度”）
_DIM_LABEL_OVERRIDE = {
    "attitude_responsibility": "科学责任与探究意愿",
}


def _has(registry, full_name: str) -> bool:
    """软联动探测：伙伴缺失/未启用/异常一律返回 False，绝不抛出。
    优先使用 v2.4.2 加载器桥接的标准 link_has；旧桥接对象回退到 has()。"""
    try:
        if not registry:
            return False
        if hasattr(registry, "link_has"):
            return bool(registry.link_has(full_name))
        return bool(registry.has(full_name))
    except Exception:
        return False


def _call(registry, full_name: str, *args):
    """只读软联动调用；任何异常返回 None（模组未启用/未实现都视为无此数据）。"""
    try:
        # 标准软联动桥接：link_call 返回 (ok, result)，缺失/异常都安全降级
        if registry is not None and hasattr(registry, "link_call"):
            ok, result = registry.link_call(full_name, *args)
            return result if ok else None
        if not _has(registry, full_name):
            return None
        return registry.call(full_name, *args)
    except Exception:
        return None


def _fmt_pct(v) -> str:
    if v is None:
        return "—"
    try:
        return "%d%%" % round(float(v) * 100)
    except (TypeError, ValueError):
        return "—"


def _student_filtered(bkt_result: Dict[str, Any], student_id: str) -> Optional[Dict[str, Any]]:
    """单生报告时，只保留该学生的 scores，让素养维度按学生本人计算。"""
    try:
        rows = [r for r in bkt_result.get("scores", []) if str(r.get("user_id")) == str(student_id)]
        if not rows:
            return None
        cloned = dict(bkt_result)
        cloned["scores"] = rows
        return cloned
    except Exception:
        return None


def _collect_grey_box(registry) -> Dict[str, Any]:
    """灰箱状态 + 蒙特卡洛稳定性。"""
    info = {"available": False, "active": False, "ran": False,
            "has_stability": False, "text": "", "numbers": []}
    state = _call(registry, GREY_NS + ".get_state")
    if not state:
        return info
    info["available"] = True
    active = bool(state.get("active"))
    info["active"] = active
    alpha = state.get("alpha", 0.0)
    mode = state.get("mode", "")
    ran = bool(state.get("ran_in_session"))
    info["ran"] = ran
    try:
        info["numbers"].append(float(alpha))
    except (TypeError, ValueError):
        pass

    lines = []
    if not active:
        lines.append("灰箱增强当前为关闭/白箱模式（mode=%s，α=%.2f），本次结果与标准 BKT 完全一致。"
                     % (mode or "white_box", float(alpha or 0)))
    elif ran:
        lines.append("灰箱增强已开启（mode=%s，随机种子=%s，噪声强度 α=%.2f），"
                     "本会话已实际执行过一次灰箱计算，稳定性结论见下方蒙特卡洛数据。"
                     % (mode, state.get("seed"), float(alpha or 0)))
    else:
        # 已开启但未运行：明确告诉模型“没有稳定性结论、不得编造”，避免它在
        # “必须给稳定性结论”与“禁止编造”两条规则之间反复推理空转（v0.1.0 实测问题）。
        lines.append("灰箱增强已开启（mode=%s，随机种子=%s，噪声强度 α=%.2f），"
                     "但本会话尚未实际运行灰箱计算，因此本次没有蒙特卡洛稳定性结论；"
                     "只能如实说明“灰箱已开启、本次尚未出结果”，禁止编造稳定/中等/不稳定等结论。"
                     % (mode, state.get("seed"), float(alpha or 0)))

    # 蒙特卡洛稳定性（只读取已缓存的结果，不在报告生成时触发重采样）
    mc = _call(registry, GREY_NS + ".get_monte_carlo_state")
    if mc and mc.get("available"):
        n = mc.get("n_samples", 0)
        std = mc.get("std") or {}
        all_std = []
        for uid, skmap in std.items():
            if isinstance(skmap, dict):
                for v in skmap.values():
                    try:
                        all_std.append(float(v))
                    except (TypeError, ValueError):
                        pass
        low = [v for v in all_std if v > 0.10]
        mid = [v for v in all_std if 0.05 <= v <= 0.10]
        hi = [v for v in all_std if v < 0.05]
        if all_std:
            avg_std = sum(all_std) / len(all_std)
            info["numbers"].append(round(avg_std, 3))
            info["numbers"].extend([round(min(all_std), 3), round(max(all_std), 3)])
            if avg_std < 0.05:
                stab = "掌握状态稳定（平均 σ=%.3f，<0.05）" % avg_std
            elif avg_std <= 0.10:
                stab = "掌握状态中等稳定（平均 σ=%.3f，0.05~0.10）" % avg_std
            else:
                stab = "掌握状态不稳定（平均 σ=%.3f，>0.10），结论应谨慎" % avg_std
            lines.append("蒙特卡洛重复采样（N=%s）：%s；其中稳定单元格 %d 个、中等 %d 个、不稳定 %d 个。"
                         % (n, stab, len(hi), len(mid), len(low)))
            # 只有真正产出了蒙特卡洛结论，才允许在“必须引用”里要求模型写稳定性档位。
            info["has_stability"] = True
    info["text"] = "\n".join(lines)
    return info


# 五科核心学科列表（Auto-detect 模式下注入全部课标精华）
_ALL_SUBJECTS = [
    ("chinese", "语文", "Chinese"),
    ("math", "数学", "Math"),
    ("english", "英语", "English"),
    ("science", "科学", "Science"),
    ("art", "美术", "Art"),
]


def _inject_all_subjects_curriculum(registry, info):
    """Auto-detect 模式下，注入全部五科课标精华摘要，支持跨学科推理。"""
    all_curricula = []
    for sid, cn, en in _ALL_SUBJECTS:
        try:
            cur = _call(registry, BRIDGE_NS + ".get_curriculum_summary", sid)
            if cur and cur.get("ok") and cur.get("summary"):
                all_curricula.append("【%s %s】\n%s" % (cn, en, cur.get("summary")))
        except Exception:
            continue
    if all_curricula:
        info["curriculum_summary"] = "\n\n".join(all_curricula)
        info["text"] = ("当前为自动检测模式（未指定具体学科）。以下是小学五科 2022 课标精华摘要，"
                       "你可以根据追踪模块的名称和内容，灵活判断可能涉及的学科，并结合多学科知识给出跨学科建议。")


def _collect_subject(registry, bkt_result, report_type, student_id) -> Dict[str, Any]:
    """当前活动学科 + 核心素养维度评价。
    
    有活动学科时：注入该学科的素养评估 + 该学科课标摘要。
    无活动学科（Auto-detect 模式）时：注入全部五科课标精华，支持跨学科推理。
    """
    info = {"available": False, "active": False, "text": "", "numbers": [],
            "subject": None, "literacy": None, "prompt_profile": None}
    active = _call(registry, BRIDGE_NS + ".get_active_subject")
    if not active or not active.get("active"):
        # Auto-detect 模式：注入所有学科课标精华，支持跨学科推理
        _inject_all_subjects_curriculum(registry, info)
        return info
    
    sid = active.get("subject")
    subject_cn = active.get("subject_cn", sid)
    subject_en = active.get("subject_en", "")
    # 学科角色/指导语来自学科 Plugin（桥接中转），即使素养评估失败也不影响角色注入。
    # 这样 LLM 不会回退到任何内置学科角色；无活动学科时上游使用学科中立默认角色。
    prof = _call(registry, BRIDGE_NS + ".get_subject_prompt_profile", sid)
    if prof and prof.get("ok") and prof.get("profile"):
        info["prompt_profile"] = prof.get("profile")
    # 单生报告按学生本人过滤；班级报告用全量
    payload = bkt_result
    if report_type == "student" and student_id is not None:
        filtered = _student_filtered(bkt_result, student_id)
        if filtered:
            payload = filtered
    lit = _call(registry, BRIDGE_NS + ".evaluate_literacy", sid, payload, True)
    if not lit or not lit.get("ok"):
        return info
    ev = lit.get("result") or lit
    if not ev.get("ok"):
        return info
    info["available"] = True
    info["active"] = True
    info["subject"] = sid
    info["literacy"] = ev

    # v1.2.0 新增：读取课标摘要知识库
    cur = _call(registry, BRIDGE_NS + ".get_curriculum_summary", sid)
    if cur and cur.get("ok") and cur.get("summary"):
        info["curriculum_summary"] = cur.get("summary")
    dim_lines = []
    for d in ev.get("dimensions", []):
        label = _DIM_LABEL_OVERRIDE.get(d["key"], d["name_cn"])
        if d.get("score") is None:
            dim_lines.append("· %s（%s）：当前 BKT 组块未覆盖，无数据，不要编造" % (label, d["name_en"]))
            continue
        grade = (d.get("grade") or {}).get("grade_label", "—")
        info["numbers"].append(float(d["score"]))
        seg = "· %s（%s）：%s（%s）" % (label, d["name_en"], _fmt_pct(d["score"]), grade)
        if d.get("std") is not None:
            seg += "，重复采样 σ=%.3f（%s）" % (
                d["std"], (d.get("confidence") or {}).get("label_cn", ""))
            info["numbers"].append(float(d["std"]))
        dim_lines.append(seg)
    overall = ev.get("overall_avg")
    scope = "该生" if report_type == "student" else "班级"
    lines = ["当前教师正在评价的学科为【%s %s】（%s范围）。核心素养维度评估如下（对标 2022 课标，"
             "请据此给出学科针对性、维度针对性的教学建议；只可引用下列数据，不得编造）："
             % (subject_cn, subject_en, scope)]
    lines.extend(dim_lines)
    if overall is not None:
        info["numbers"].append(float(overall))
        lines.append("学科总体掌握：%s（%s）。" %
                     (_fmt_pct(overall), (ev.get("overall_grade") or {}).get("grade_label", "—")))
    unmatched = ev.get("unmatched_items") or []
    if unmatched:
        lines.append("注：以下 BKT 组块未归入任一素养维度（%s），不要强行归类。"
                     % "、".join(map(str, unmatched)))
    info["text"] = "\n".join(lines)
    return info


def _collect_chart3d(registry, bkt_result) -> Dict[str, Any]:
    """三维图表结构化矩阵 → LLM 可读的三档分布映射表。

    chart3d 的真实口径为三档色带：green ≥0.80 / yellow [0.40,0.80) / red <0.40。
    这里直接从 matrix（学生×知识点，0~1，缺失为 None）统计，与图表渲染完全同源。
    """
    info = {"available": False, "text": "", "numbers": []}
    mat = _call(registry, CHART3D_NS + ".build_matrix", bkt_result)
    if not mat or not mat.get("ok"):
        return info
    matrix = mat.get("matrix") or []
    skills = mat.get("skills") or []
    students = mat.get("students") or []
    if not matrix or not skills:
        return info
    info["available"] = True

    # 展平所有有效单元格
    cells = []
    for row in matrix:
        if isinstance(row, list):
            for v in row:
                if isinstance(v, (int, float)):
                    cells.append(float(v))
    if not cells:
        return info

    n_green = sum(1 for v in cells if v >= 0.80)
    n_yellow = sum(1 for v in cells if 0.40 <= v < 0.80)
    n_red = sum(1 for v in cells if v < 0.40)
    total = len(cells)
    overall = sum(cells) / total
    info["numbers"].extend([round(overall, 2)])

    lines = [
        "三维矢量图（3D 学生×知识点掌握矩阵）的结构化转译如下（纯文本模型无需看图，"
        "可直接使用；这是主程序把渲染数据转译成的映射表，与图表完全同源）：",
        "· 矩阵规模：%d 名学生 × %d 个知识点，共 %d 个有效掌握度单元格。"
        % (len(students), len(skills), total),
        "· 按三档色带统计（单元格数）：熟练掌握（绿，P≥0.80）%d 个；"
        "基本掌握（黄，0.40≤P<0.80）%d 个；未掌握（红，P<0.40）%d 个。"
        % (n_green, n_yellow, n_red),
        "· 三维矩阵全体单元格平均掌握：%s。" % _fmt_pct(overall),
    ]

    # 每个知识点（矩阵列）均值，取最薄弱的 3 个
    try:
        col_avgs = []
        for j in range(len(skills)):
            col = [matrix[i][j] for i in range(len(matrix))
                   if j < len(matrix[i]) and isinstance(matrix[i][j], (int, float))]
            if col:
                col_avgs.append((skills[j], sum(col) / len(col)))
        col_avgs.sort(key=lambda x: x[1])
        if col_avgs:
            lines.append("· 三维矩阵中知识点列均值（从薄弱到熟练，最多列 3 个）：")
            for name, av in col_avgs[:3]:
                info["numbers"].append(round(float(av), 2))
                lines.append("    - %s：%s" % (name, _fmt_pct(av)))
    except Exception:
        pass

    info["text"] = "\n".join(lines)
    return info


def _collect_chart2d(norm: Dict[str, Any], summary: Dict[str, Any]) -> Dict[str, Any]:
    """二维 D3 图表与 BKT 同源，直接从规则映射结果派生逐知识点均分映射。

    班级总览用 item_stats（列 avg）；单生详评用 rows（列 probability）。
    """
    info = {"available": False, "text": "", "numbers": []}
    summary = summary or {}
    item_stats = summary.get("item_stats")
    if item_stats:
        scope = "班级"
        seq = [(s.get("item"), s.get("avg"), (s.get("grade") or {}).get("grade_label", "—"))
               for s in item_stats if s.get("avg") is not None]
    else:
        scope = "该生"
        rows = summary.get("rows") or []
        seq = [(r.get("item"), r.get("probability"),
                (r.get("grade") or {}).get("grade_label", "—"))
               for r in rows if r.get("probability") is not None]
    if not seq:
        return info
    info["available"] = True
    lines = ["二维 D3 矢量图（与 BKT 计算同源，无需额外读图）%s逐知识点掌握映射：" % scope]
    for item, val, grade in seq:
        info["numbers"].append(float(val))
        lines.append("· %s：%.2f（%s）" % (item, float(val), grade))
    weak = summary.get("weak_items") or []
    if weak:
        lines.append("二维图中最薄弱知识点：%s。" % "、".join(map(str, weak)))
    info["text"] = "\n".join(lines)
    return info


def gather(registry, norm: Dict[str, Any], summary: Dict[str, Any],
           bkt_result: Dict[str, Any], report_type: str = "class",
           student_id: Optional[str] = None,
           supports_vision: bool = False,
           chart2d_scope: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """采集全部跨模组上下文。

    :param chart2d_scope: 单生报告时传 map_student_detail（用其 rows），
                          班级报告传 None（用 summary.item_stats）。
    :return: {"ok", "text"(拼进 prompt), "allowed_numbers"(set), "structured"(结构化),
              "available": {grey,subject,chart2d,chart3d}}
    """
    # 单生报告：3D 矩阵与素养都按该学生过滤；2D 用单生 detail
    scoped_bkt = bkt_result
    if report_type == "student" and student_id is not None:
        scoped_bkt = _student_filtered(bkt_result, student_id) or bkt_result

    grey = _collect_grey_box(registry)
    subject = _collect_subject(registry, scoped_bkt, report_type, student_id)
    chart3d = _collect_chart3d(registry, scoped_bkt)
    chart2d = _collect_chart2d(norm, chart2d_scope or summary)

    blocks: List[str] = []
    if grey["available"]:
        blocks.append("一、灰箱增强状态\n" + grey["text"])
    if subject["available"]:
        blocks.append("二、学科与核心素养\n" + subject["text"])
    if chart2d["available"]:
        blocks.append("三、可视化图表（二维）转译\n" + chart2d["text"])
    if chart3d["available"]:
        blocks.append("四、可视化图表（三维）转译\n" + chart3d["text"])

    numbers: List[float] = []
    for src in (grey, subject, chart2d, chart3d):
        numbers.extend(src.get("numbers", []))

    header = ""
    if blocks:
        vision_note = ("当前模型为支持视觉的模型，但图表数据仍以本映射表为准；"
                       if supports_vision else
                       "当前模型为纯文本模型，无法直接识别图表图像，"
                       "下方映射表已由主程序从图表渲染数据转译，可直接引用；")
        # 显式“必须引用”清单（按实际可用模块动态生成）：小模型不会主动使用可选
        # 上下文，必须明确要求它在对应小节点名，否则灰箱/学科数据虽进提示词却被忽略。
        must = []
        # ①灰箱条款必须按真实状态三态生成，避免出现“已开启就必须给稳定性结论、
        # 但数据里没有结论又禁止编造”的死规则把小模型卡在思考里反复空转：
        #   白箱/未开启 -> 不产生该条款；
        #   已开启但未运行 -> 只要求如实说“已开启、本次暂无结论”，并禁止编造；
        #   已开启且已运行 -> 才要求引用 σ 档位写稳定性结论。
        if grey["available"] and grey.get("active"):
            if grey.get("has_stability"):
                must.append("①灰箱：灰箱已开启且已实际运行，必须在报告里用一句话说明"
                            "灰箱已开启及蒙特卡洛稳定性结论（稳定/中等/不稳定），"
                            "结论只能引用上方给出的 σ 与档位，不得改写或编造。")
            else:
                must.append("①灰箱：灰箱已开启，但本会话尚未实际运行灰箱计算、"
                            "上方没有稳定性结论；只需用一句话说明“灰箱已开启、本次暂无稳定性结论”，"
                            "严禁编造稳定/中等/不稳定或任何 σ 数值。")
        if subject["available"]:
            must.append("②学科与素养：必须在报告末尾给出“学科针对性建议”，"
                        "针对得分最低的 1~2 个核心素养维度给出可操作教学建议，"
                        "并写出学科名称与该维度名称、百分比。")
        if chart3d["available"]:
            must.append("③三维分布：必须用三档色带（熟练/基本/未掌握）的单元格数"
                        "说明班级整体掌握分布，数字直接引用下方统计。")
        # 2D 的逐知识点均分已由基础提示词覆盖，不强制重复。
        must_text = ("\n写作硬性要求（必须逐条满足）：\n" + "\n".join(must)
                     + "\n若某小节没有数据则跳过该条，不得编造。")
        header = (
            "\n\n【跨模组联动上下文（只读确定性数据，必须使用）】"
            "以下数据来自灰箱增强、学科桥接与可视化模块，均为系统计算结果。"
            "这些数据不是参考资料，而是本次报告必须引用的事实来源；"
            "但不得添加其外的任何信息；"
            "涉及学科素养时只给教学建议，不得评价学生的态度、智商、性格、家庭，"
            "且不要出现“态度”二字（科学维度请写“科学责任与探究意愿”）。\n"
            + vision_note
            + must_text
        )
        # 输出格式不再用“覆盖/优先级高于前面”的措辞（会与基础模板“80–130 字、
        # 不要序号”形成显式冲突，小模型会在思考里反复仲裁）。改成“先写正文、
        # 再补充小节”的追加式指令，与基础模板并存、互不否定。
        closing = ""
        if must:
            closing = (
                "\n\n【输出格式】请先输出班级/学生学情总结正文（一段、无标题序号，"
                "符合基础提示词的字数要求）；随后在正文之后另起一行，用简洁小标题"
                "补充下面确有数据的小节，每条 1–2 句：在「数据稳健性」小节写灰箱与"
                "蒙特卡洛结论；在「学科针对性建议」小节写针对最低核心素养维度的"
                "可操作建议；在「三维分布」小节写三档色带单元格数。"
                "没有数据的小节不要写，不要编造。"
            )
        # 若没有任何模组数据，则不产出上下文块（避免空提示干扰）
    text = (header + "\n\n".join(blocks) + closing) if blocks else ""

    return {
        "ok": True,
        "text": text,
        "allowed_numbers": numbers,
        "grey": grey,
        "subject": subject,
        "chart2d": chart2d,
        "chart3d": chart3d,
        # 活动学科 Plugin 的提示词画像（角色/指导语）；无活动学科为 None，
        # 由 prompt_builder 使用学科中立默认角色。
        "prompt_profile": subject.get("prompt_profile"),
        "available": {
            "grey": grey["available"],
            "grey_active": grey["active"],
            "subject": subject["available"],
            "subject_id": subject.get("subject"),
            "chart2d": chart2d["available"],
            "chart3d": chart3d["available"],
        },
    }
