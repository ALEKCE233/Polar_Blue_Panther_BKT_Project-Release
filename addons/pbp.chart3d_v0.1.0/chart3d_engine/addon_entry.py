# -*- coding: utf-8 -*-
"""
addon_entry.py —— 三维图表渲染与导出 Addon 入口（v2.4.0 协议）
============================================================

入口契约：__init__(self, registry, host_app)；on_load / on_unload 由加载器调用。

设计说明（重要）
----------------
* v2.4.1 客户端注册表（state/config_io/resmon/cache）并不包含 bkt.* 接口，
  BKT 推理在独立内核服务（5001）。因此本模组后端**不直接调用内核**，
  真正的 BKT 结果由前端面板以只读方式取自宿主最近一次 /api/run 的 result
  （见 ui/panel.js 的 getHostResult），再按需要传入 build_matrix 做归一化。
* 本后端无第三方依赖（仅 json/标准库），可在任何环境加载；
  即便后端不可用，前端面板仍可在本地完成全部归一化与渲染（双保险）。
* 注册的方法全部为只读 / 纯函数，不修改任何主程序状态。
"""

VERSION = "0.1.0"
NAMESPACE = "pbp.addons.chart3d"

# 掌握概率颜色阈值（与前端保持一致）
GREEN_AT = 0.80   # >= 0.80 绿
YELLOW_AT = 0.40  # [0.40, 0.80) 黄；< 0.40 红

# 支持的图表类型（id 固定，前端据此绘制；不要随意改动 id）
CHART_TYPES = [
    {
        "id": "scatter3d",
        "default": True,
        "axis": {"x": "student", "y": "skill", "z": "probability"},
    },
    {
        "id": "bar3d",
        "default": False,
        "axis": {"x": "skill", "y": "student", "z": "probability"},
    },
    {
        "id": "surface3d",
        "default": False,
        "axis": {"x": "skill", "y": "timestep", "z": "probability"},
    },
]

PERMISSIONS = ["read_bkt_result", "render_canvas", "export_file"]


def _num(v, default=0.0):
    """把数值安全转成 float，NaN / 非数 → default。"""
    try:
        f = float(v)
    except (TypeError, ValueError):
        return default
    # 前端 JSON 无 NaN 概念；这里兜底
    if f != f or f in (float("inf"), float("-inf")):
        return default
    return f


def _student_key(uid):
    """学生 ID 排序键：尽量按数字，其次按字符串。"""
    try:
        return (0, int(str(uid).strip()))
    except (TypeError, ValueError):
        return (1, str(uid))


def color_band(p):
    """概率 → 颜色档位：green / yellow / red。"""
    if p >= GREEN_AT:
        return "green"
    if p >= YELLOW_AT:
        return "yellow"
    return "red"


class Chart3DAddon:
    """三维图表渲染与导出外挂模组入口。"""

    def __init__(self, registry, host_app):
        self.registry = registry          # 注册表桥接（可为 None）
        self.host_app = host_app          # v2.4.1 传入 None
        self.namespace = NAMESPACE

    # ------------------------------------------------------------------
    # 生命周期
    # ------------------------------------------------------------------
    def on_load(self):
        """注册命名空间接口（全部只读）。"""
        if self.registry is None:
            return
        self.registry.register(self.namespace, "get_version", self.get_version)
        self.registry.register(self.namespace, "get_chart_types", self.get_chart_types)
        self.registry.register(self.namespace, "get_permissions", self.get_permissions)
        self.registry.register(self.namespace, "build_matrix", self.build_matrix)
        self.registry.register(self.namespace, "describe", self.describe)

    def on_unload(self):
        if self.registry is not None:
            try:
                self.registry.unregister_namespace(self.namespace)
            except Exception:
                pass

    # ------------------------------------------------------------------
    # 注册接口
    # ------------------------------------------------------------------
    def get_version(self):
        return {"addon_id": "pbp.chart3d", "version": VERSION,
                "namespace": NAMESPACE, "engine": "software-canvas-svg"}

    def get_chart_types(self):
        return CHART_TYPES

    def get_permissions(self):
        return list(PERMISSIONS)

    def describe(self):
        """供自检 / 文档展示的元信息。"""
        return {
            "name_zh": "三维图表渲染与导出外挂模组",
            "name_en": "3D Chart Render & Export Addon",
            "version": VERSION,
            "license": "MIT",
            "pure_frontend": True,
            "third_party": "none (self-contained software 3D renderer)",
            "exports": ["svg", "png", "json"],
            "note": "v0.1.0 因离线构建环境无 Three.js UMD，采用零依赖自研软件 3D "
                    "渲染器（Canvas2D 交互 + SVG 矢量导出）；后续可在不改面板/数据"
                    "管线的前提下替换为 Three.js 适配层。",
        }

    def build_matrix(self, bkt_result=None):
        """
        把 /api/run 的 result 归一化为三维图表数据。

        返回：
        {
          "ok": bool,
          "students": ["S01", ...],     # 去重、排序后的学生 ID
          "skills":   ["M1", ...],      # 知识点（按首次出现顺序）
          "matrix":   [[p, ...], ...],  # matrix[学生下标][知识点下标] ∈ [0,1]
          "score":    [[0-100,...]],    # 百分制，与 matrix 对齐
          "bands":    [["red",...]],    # 颜色档位
          "traces":   {uid: {skill: [{step, after, before, correct}, ...]}},
          "counts":   {"students": n, "skills": k, "cells": c}
        }
        """
        empty = {"ok": False, "students": [], "skills": [], "matrix": [],
                 "score": [], "bands": [], "traces": {}, "counts": {}}
        if not isinstance(bkt_result, dict):
            return empty

        scores = bkt_result.get("scores")
        if not isinstance(scores, list) or not scores:
            return empty

        # ---- 收集学生 / 知识点（学生按数字排序，知识点按首次出现顺序）----
        student_set, students = set(), []
        skill_list = []
        skill_index = {}
        for r in scores:
            if not isinstance(r, dict):
                continue
            uid = r.get("user_id")
            sk = r.get("skill")
            if uid is not None and uid not in student_set:
                student_set.add(uid)
                students.append(uid)
            if sk is not None and sk not in skill_index:
                skill_index[sk] = len(skill_list)
                skill_list.append(sk)

        students = sorted(student_set, key=_student_key)
        stu_index = {u: i for i, u in enumerate(students)}

        # ---- 矩阵（缺失单元格记为 None，前端据此留空）----
        ns, nk = len(students), len(skill_list)
        matrix = [[None] * nk for _ in range(ns)]
        score = [[None] * nk for _ in range(ns)]
        bands = [[None] * nk for _ in range(ns)]

        cells = 0
        for r in scores:
            if not isinstance(r, dict):
                continue
            uid, sk = r.get("user_id"), r.get("skill")
            if uid not in stu_index or sk not in skill_index:
                continue
            i, j = stu_index[uid], skill_index[sk]
            p = max(0.0, min(1.0, _num(r.get("final"), 0.0)))
            matrix[i][j] = round(p, 6)
            score[i][j] = round(_num(r.get("score"), p * 100.0), 2)
            bands[i][j] = color_band(p)
            cells += 1

        # ---- 时间演化轨迹（曲面图数据源，原样透传、只做轻量清洗）----
        traces_out = {}
        traces = bkt_result.get("traces") or {}
        if isinstance(traces, dict):
            for uid, skmap in traces.items():
                if not isinstance(skmap, dict):
                    continue
                row = {}
                for sk, tr in skmap.items():
                    if not isinstance(tr, list):
                        continue
                    row[sk] = [{
                        "step": int(_num(t.get("step"), 0)),
                        "correct": _num(t.get("correct"), 0),
                        "before": round(_num(t.get("before")), 6),
                        "after": round(_num(t.get("after")), 6),
                    } for t in tr if isinstance(t, dict)]
                traces_out[str(uid)] = row

        return {
            "ok": True,
            "students": [str(u) for u in students],
            "skills": [str(s) for s in skill_list],
            "matrix": matrix,
            "score": score,
            "bands": bands,
            "traces": traces_out,
            "counts": {"students": ns, "skills": nk, "cells": cells},
        }
