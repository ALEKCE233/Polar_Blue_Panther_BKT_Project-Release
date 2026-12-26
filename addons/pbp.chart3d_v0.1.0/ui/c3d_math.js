/* =====================================================================
 * c3d_math.js —— PBP Chart3D 三维图表外挂模组（零依赖软件 3D 引擎）
 * ---------------------------------------------------------------------
 * 本文件只负责：
 *   1) 把宿主 /api/run 的 result 归一化为「学生×知识点」概率矩阵；
 *   2) 正交 3D 相机（azimuth/elevation/zoom）的 3D→2D 投影；
 *   3) 由数据 + 相机生成一帧「与渲染器无关」的 2D 图元（frame），
 *      供 c3d_canvas.js（Canvas2D 交互/PNG）与 c3d_svg.js（SVG 矢量）
 *      用同一套坐标绘制，保证屏幕所见与导出一致。
 *
 * 设计为纯函数、无 DOM 依赖（可在 node 下直接做数值自测）。
 * 颜色档位（与主程序/后端一致）：P>=0.80 绿；0.40~0.80 黄；<0.40 红。
 * ===================================================================== */
(function (global) {
  "use strict";

  var C3D = {};

  /* ---------- 常量 ---------- */
  C3D.GREEN_AT = 0.80;
  C3D.YELLOW_AT = 0.40;
  C3D.COLOR = {
    green:  { hex: "#2e7d32", rgb: [46, 125, 50] },
    yellow: { hex: "#f9a825", rgb: [249, 168, 37] },
    red:    { hex: "#c62828", rgb: [198, 40, 40] },
    none:   { hex: "#9e9e9e", rgb: [158, 158, 158] }
  };

  C3D.clamp = function (v, lo, hi) { return Math.max(lo, Math.min(hi, v)); };
  C3D.num = function (v, d) {
    var n = Number(v);
    return (typeof n === "number" && isFinite(n)) ? n : (d || 0);
  };
  C3D.band = function (p) {
    if (p === null || p === undefined || !isFinite(p)) return "none";
    if (p >= C3D.GREEN_AT) return "green";
    if (p >= C3D.YELLOW_AT) return "yellow";
    return "red";
  };
  C3D.shade = function (bandName, factor) {
    var c = C3D.COLOR[bandName] || C3D.COLOR.none;
    var f = C3D.clamp(factor, 0.05, 1);
    var r = Math.round(c.rgb[0] * f), g = Math.round(c.rgb[1] * f), b = Math.round(c.rgb[2] * f);
    return "rgb(" + r + "," + g + "," + b + ")";
  };

  /* ---------- 学生 ID 排序（尽量按数字，其次字符串） ---------- */
  function studentKey(uid) {
    var s = String(uid).trim();
    var n = Number(s);
    return isFinite(n) && s !== "" ? [0, n] : [1, s];
  }
  function cmpStudent(a, b) {
    var ka = studentKey(a), kb = studentKey(b);
    if (ka[0] !== kb[0]) return ka[0] - kb[0];
    if (ka[0] === 0) return ka[1] - kb[1];
    return ka[1] < kb[1] ? -1 : (ka[1] > kb[1] ? 1 : 0);
  }

  /* =====================================================================
   * 归一化：把宿主 result（scores/traces）整理成矩阵
   * 与后端 chart3d_engine.addon_entry.build_matrix 等价（前端兜底版）。
   * ===================================================================== */
  C3D.normalize = function (result) {
    var empty = { ok: false, students: [], skills: [], matrix: [],
      score: [], bands: [], traces: {}, counts: { students: 0, skills: 0, cells: 0 } };
    if (!result || typeof result !== "object") return empty;
    var scores = result.scores;
    if (!Array.isArray(scores) || !scores.length) return empty;

    var studentSet = {}, skillIndex = {}, skills = [];
    scores.forEach(function (r) {
      if (!r || typeof r !== "object") return;
      if (r.user_id !== undefined && r.user_id !== null) studentSet[String(r.user_id)] = true;
      if (r.skill !== undefined && r.skill !== null && !(String(r.skill) in skillIndex)) {
        skillIndex[String(r.skill)] = skills.length;
        skills.push(String(r.skill));
      }
    });
    var students = Object.keys(studentSet).sort(cmpStudent);
    var stuIndex = {};
    students.forEach(function (u, i) { stuIndex[u] = i; });

    var ns = students.length, nk = skills.length;
    var matrix = [], scoreM = [], bands = [];
    for (var i = 0; i < ns; i++) {
      matrix.push(new Array(nk).fill(null));
      scoreM.push(new Array(nk).fill(null));
      bands.push(new Array(nk).fill(null));
    }
    var cells = 0;
    scores.forEach(function (r) {
      if (!r || typeof r !== "object") return;
      var u = String(r.user_id), s = String(r.skill);
      if (!(u in stuIndex) || !(s in skillIndex)) return;
      var a = stuIndex[u], b = skillIndex[s];
      var p = C3D.clamp(C3D.num(r.final, 0), 0, 1);
      matrix[a][b] = p;
      scoreM[a][b] = isFinite(Number(r.score)) ? Number(r.score) : Math.round(p * 1000) / 10;
      bands[a][b] = C3D.band(p);
      cells++;
    });

    /* 轨迹（曲面图）原样清洗 */
    var traces = {};
    var rawTr = result.traces || {};
    if (rawTr && typeof rawTr === "object") {
      Object.keys(rawTr).forEach(function (uid) {
        var skmap = rawTr[uid];
        if (!skmap || typeof skmap !== "object") return;
        var row = {};
        Object.keys(skmap).forEach(function (sk) {
          var tr = skmap[sk];
          if (!Array.isArray(tr)) return;
          row[sk] = tr.filter(function (t) { return t && typeof t === "object"; }).map(function (t) {
            return {
              step: Math.round(C3D.num(t.step, 0)),
              correct: C3D.num(t.correct, 0),
              before: C3D.num(t.before, 0),
              after: C3D.num(t.after, 0)
            };
          });
        });
        traces[uid] = row;
      });
    }

    return {
      ok: true, students: students, skills: skills,
      matrix: matrix, score: scoreM, bands: bands, traces: traces,
      counts: { students: ns, skills: nk, cells: cells }
    };
  };

  /* =====================================================================
   * 正交相机
   *   数据坐标 (dx,dy,dz) 均在 [0,1]；z 为竖直的概率轴。
   *   先绕竖直 z 轴旋转 azimuth，再绕水平 x 轴倾斜 elevation；
   *   投影到屏幕：sx 取旋转后的 x，sy 取 -z（向上为正）。
   * ===================================================================== */
  function Camera(az, el, zoom, width, height) {
    this.az = az; this.el = el; this.zoom = zoom;
    this.W = width; this.H = height;
    this.ca = Math.cos(az); this.sa = Math.sin(az);
    this.ce = Math.cos(el); this.se = Math.sin(el);
    this.scale = Math.min(width, height) * 0.50 * zoom;
    this.cx = width * 0.53;
    this.cy = height * 0.56;
  }
  Camera.prototype.project = function (dx, dy, dz) {
    var a = dx - 0.5, b = dy - 0.5, c = dz - 0.5;
    // 绕 z 轴（azimuth）
    var x1 = this.ca * a - this.sa * b;
    var y1 = this.sa * a + this.ca * b;
    var z1 = c;
    // 绕 x 轴倾斜（elevation）
    var x2 = x1;
    var y2 = this.ce * y1 - this.se * z1;
    var z2 = this.se * y1 + this.ce * z1;
    return {
      sx: this.cx + x2 * this.scale,
      sy: this.cy - z2 * this.scale,
      depth: y2   // 观察者在 +y2 一侧；y2 越大越靠近，越后绘制
    };
  };
  C3D.Camera = Camera;

  /* ===================================================================
   * T1（业务优先级画家算法）：图元渲染权重。
   * 数值方向全局统一：priority 越小越早画（背景），越大越晚上画
   * （前景），后画者直接覆盖，无逐像素深度测试。
   *   层级色：绿(掌握)=300  黄(部分)=200  红(未掌握)=100
   *   面类型：顶面/踏面=50  侧面/踢面=10  底板/背景=0
   *   高度项：中心 Z∈[0,1] 归一化 ×0.1
   *   柱体侧面：再叠加相机深度微偏置（depth 越大越近→越后画），
   *             量级 1e-3，永不跨层级。
   * 层级带预留：底板=-2000；轴线/网格/刻度=-1500 带；
   *             数据面=100 起；数据点圆/标签=1000 带。
   * =================================================================== */
  function facePriority(bandKey, faceType, zCenter, camDepth) {
    var bandW = bandKey === "green" ? 300 : bandKey === "yellow" ? 200 : 100;
    var typeW = faceType === "top" ? 50 : (faceType === "side" ? 10 : 0);
    var pr = bandW + typeW + C3D.clamp(C3D.num(zCenter, 0), 0, 1) * 0.1;
    if (faceType === "side" && typeof camDepth === "number" && isFinite(camDepth)) {
      pr += camDepth * 0.001;
    }
    return pr;
  }
  C3D.FLOOR_PRIORITY = -2000;

  /* ---------- 小工具：连接两点图元 / 多边形 ---------- */
  function line3d(cam, p1, p2, stroke, width, depthBias) {
    var a = cam.project(p1[0], p1[1], p1[2]);
    var b = cam.project(p2[0], p2[1], p2[2]);
    /* depthBias 仅保留给 SVG 导出的远→近排序与画布背景层级键使用。 */
    return { kind: "line", x1: a.sx, y1: a.sy, x2: b.sx, y2: b.sy,
      stroke: stroke, width: width || 1,
      depth: (a.depth + b.depth) / 2 + (depthBias || 0) };
  }
  function poly3d(cam, pts, fill, stroke, width, depthBias, priority) {
    /* 业务优先级画家算法：depths 回归原始相机深度（仅供命中/SVG
     * 参考）；遮挡顺序完全由 priority 决定。 */
    var bias = depthBias || 0;
    var sp = pts.map(function (p) { return cam.project(p[0], p[1], p[2]); });
    var d = sp.reduce(function (s, q) { return s + q.depth; }, 0) / sp.length;
    return { kind: "polygon", pts: sp.map(function (q) { return [q.sx, q.sy]; }),
      depths: sp.map(function (q) { return q.depth; }),
      fill: fill || null, stroke: stroke || null, width: width || 1,
      depth: d + bias,
      priority: typeof priority === "number" ? priority : null };
  }
  function text3d(cam, p, text, opts) {
    opts = opts || {};
    var q = cam.project(p[0], p[1], p[2]);
    return { kind: "text", x: q.sx, y: q.sy, text: String(text),
      size: opts.size || 11, fill: opts.fill || "#37474f",
      anchor: opts.anchor || "middle",
      weight: opts.weight || "normal",
      depth: q.depth + (opts.depthBias || 0) };
  }

  /* ---------- 轴定义（每个图表类型把数据维度映射到 x/y/z） ---------- */
  var CHART_META = {
    scatter3d: {
      horiz: "student", depth: "skill",
      axisTitle: { x: "student", y: "skill", z: "P" }
    },
    bar3d: {
      horiz: "skill", depth: "student",
      axisTitle: { x: "skill", y: "student", z: "P" }
    },
    surface3d: {
      horiz: "skill", depth: "step",
      axisTitle: { x: "skill", y: "step", z: "P" }
    }
  };

  /* =====================================================================
   * 构造一帧
   *   model: C3D.normalize() 的结果
   *   type : scatter3d | bar3d | surface3d
   *   opts : {
   *     width,height, az,el,zoom,
   *     maxStudents(柱体过密时上限), surfaceStudent(曲面图选中的学生ID),
   *     showGrid, labels:{...}
   *   }
   * 返回 { axes:[], data:[已按depth排序], hits:[], dims:{...} }
   * ===================================================================== */
  C3D.buildFrame = function (model, type, opts) {
    opts = opts || {};
    var W = opts.width || 720, H = opts.height || 460;
    var cam = new Camera(opts.az, opts.el, opts.zoom, W, H);
    var axes = [], data = [], hits = [];
    var meta = CHART_META[type] || CHART_META.scatter3d;

    /* 立方体底面（z=0）填充 + 12 条棱 + 网格。
     * 业务优先级方案中底板 priority=-2000，永远最先绘制。 */
    var floor = poly3d(cam, [[0,0,0],[1,0,0],[1,1,0],[0,1,0]],
      "rgba(120,134,156,0.25)", "rgba(96,110,130,0.55)", 1, -10, C3D.FLOOR_PRIORITY);
    axes.push(floor);
    // 12 条棱（淡灰，帮助 3D 定位）
    var edges = [
      [[0,0,0],[1,0,0]], [[1,0,0],[1,1,0]], [[1,1,0],[0,1,0]], [[0,1,0],[0,0,0]],
      [[0,0,1],[1,0,1]], [[1,0,1],[1,1,1]], [[1,1,1],[0,1,1]], [[0,1,1],[0,0,1]],
      [[0,0,0],[0,0,1]], [[1,0,0],[1,0,1]], [[1,1,0],[1,1,1]], [[0,1,0],[0,1,1]]
    ];
    edges.forEach(function (e) {
      axes.push(line3d(cam, e[0], e[1], "rgba(96,110,130,0.35)", 1, -9));
    });

    /* =====================================================================
     * 曲面图：X/Y 轴可由 surfAxes 指定（知识包/时间步/机会序号/学生），
     * Z=掌握概率。阶梯曲面，无插值。
     * ===================================================================== */
    if (type === "surface3d") {
      /* ==============================================================
       * v0.1.1 重构（D+F）：
       *  D) 阶梯化：相邻观测点之间不做任何插值。时间步轴用 floor
       *     采样保持上一观测后验；曲面由「水平踏面 + 跳变踢面」构成，
       *     沿 X/Y 两个方向都不生成斜坡（梯田形态）。
       *  F) 换轴：X/Y 可在 知识包/时间步/机会序号/学生 中任选两个。
       *     时间步=归一化拉伸对齐；机会序号=原始次数，超出自身长度
       *     的格子不绘制（null）；第三维固定（学生轴缺失时用选中
       *     学生，知识包轴缺失时用第一个知识包）。
       * ============================================================== */
      var nk = model.skills.length, ns = model.students.length;
      var surfAxes = opts.surfAxes || {};
      var axX = surfAxes.x || "skill", axY = surfAxes.y || "step";
      var skillOnAxis = (axX === "skill" || axY === "skill");
      var studentOnAxis = (axX === "student" || axY === "student");
      var uid = opts.surfaceStudent || model.students[0];
      var fixedSi = Math.max(0, model.students.indexOf(uid));
      var fixedKi = 0; // 知识包不在轴时固定为第一个

      function traceOf(si, ki) {
        var row = model.traces && model.traces[model.students[si]];
        var tr = row && row[model.skills[ki]];
        return Array.isArray(tr) ? tr : [];
      }
      // step-hold 采样：floor（不用 round），保持上一个真实观测值
      function stepHoldAt(tr, t, T) {
        if (!tr.length) return null;
        if (tr.length === 1 || T === 1) return C3D.clamp(tr[0].after, 0, 1);
        var ft = t * (tr.length - 1) / (T - 1);
        return C3D.clamp(tr[Math.floor(ft)].after, 0, 1);
      }
      function oppAt(tr, k) {
        return k < tr.length ? C3D.clamp(tr[k].after, 0, 1) : null;
      }

      // 参与轨迹集合（决定 maxT / maxOpp）
      var relTraces = [];
      if (skillOnAxis && !studentOnAxis) {
        for (var k0 = 0; k0 < nk; k0++) relTraces.push(traceOf(fixedSi, k0));
      } else if (studentOnAxis && !skillOnAxis) {
        for (var s0 = 0; s0 < ns; s0++) relTraces.push(traceOf(s0, fixedKi));
      } else if (!skillOnAxis && !studentOnAxis) {
        relTraces.push(traceOf(fixedSi, fixedKi));
      }
      var maxLen = 1;
      relTraces.forEach(function (tr) { if (tr.length > maxLen) maxLen = tr.length; });
      var maxT = Math.max(2, Math.min(maxLen, 80));    // 时间步（拉伸）
      var maxOpp = Math.max(1, Math.min(maxLen, 80));  // 机会序号（原始）

      // 轴维度描述：n=刻度数，label(i)=刻度文字
      function dimSpec(kind) {
        if (kind === "skill") return { kind: kind, n: nk,
          label: function (i) { return model.skills[i]; } };
        if (kind === "student") return { kind: kind, n: ns,
          label: function (i) { return model.students[i]; } };
        if (kind === "opportunity") return { kind: kind, n: maxOpp,
          label: function (i) { return String(i + 1); } };
        return { kind: "step", n: maxT,
          label: function (i) { return String(i + 1); } };
      }
      var xDim = dimSpec(axX), yDim = dimSpec(axY);
      var nx2 = xDim.n, ny2 = yDim.n;
      /* 类别中心（刻度、悬停点对齐）；阶梯几何在绘制段内铺满整段并以踢面相连。 */
      function bandCenter(i, n) { return (i + 0.5) / n; }

      // 单元格取值：把 (X维度,xi, Y维度,yi) 映射到 (si,ki,观测序)
      function cell(xk, xi, yk, yi) {
        var si = -1, ki = -1, tStep = -1, kOpp = -1;
        var pair = [[xk, xi], [yk, yi]];
        for (var d = 0; d < 2; d++) {
          var knd = pair[d][0], val = pair[d][1];
          if (knd === "student") si = val;
          else if (knd === "skill") ki = val;
          else if (knd === "step") tStep = val;
          else if (knd === "opportunity") kOpp = val;
        }
        if (si < 0) si = fixedSi;
        if (ki < 0) ki = fixedKi;
        var tr = traceOf(si, ki);
        if (tStep >= 0 && kOpp >= 0) {
          // 时间步×机会序号：两者同源于观测序号，仅对角映射处有值
          if (!tr.length) return null;
          var ks = tr.length === 1 ? 0 :
            Math.floor(tStep * (tr.length - 1) / (maxT - 1));
          return kOpp === ks ? C3D.clamp(tr[kOpp].after, 0, 1) : null;
        }
        if (tStep >= 0) {
          if (!tr.length) {
            var fp = (model.matrix[si] || [])[ki];
            return fp == null ? null : fp; // 无轨迹退化为最终概率水平面
          }
          return stepHoldAt(tr, tStep, maxT);
        }
        if (kOpp >= 0) return oppAt(tr, kOpp); // 超出自身长度 → null 不绘制
        // 无时间轴（学生×知识包）：取最后一次观测后验
        var fb = (model.matrix[si] || [])[ki];
        return tr.length ? C3D.clamp(tr[tr.length - 1].after, 0, 1)
          : (fb == null ? null : fb);
      }

      var grid = [];
      for (var gi = 0; gi < nx2; gi++) {
        grid.push([]);
        for (var gj = 0; gj < ny2; gj++) grid[gi][gj] = cell(axX, gi, axY, gj);
      }

      // T3：坐标轴网格透视 —— 地面 + 两面背景墙（淡线，被曲面遮挡时由深度排序处理）
      if (opts.showGrid !== false) {
        var NG = 6;
        for (var gxa = 0; gxa <= NG; gxa++) {
          var gx = gxa / NG;
          axes.push(line3d(cam, [gx, 0, 0], [gx, 1, 0], "rgba(96,110,130,0.20)", 1, -8));
          axes.push(line3d(cam, [gx, 1, 0], [gx, 1, 1], "rgba(96,110,130,0.10)", 1, -8));
          axes.push(line3d(cam, [gx, 0, 0], [gx, 0, 1], "rgba(96,110,130,0.10)", 1, -8));
        }
        for (var gya = 0; gya <= NG; gya++) {
          var gy = gya / NG;
          axes.push(line3d(cam, [0, gy, 0], [1, gy, 0], "rgba(96,110,130,0.20)", 1, -8));
          axes.push(line3d(cam, [0, gy, 1], [1, gy, 1], "rgba(96,110,130,0.10)", 1, -8));
          axes.push(line3d(cam, [1, gy, 0], [1, gy, 1], "rgba(96,110,130,0.10)", 1, -8));
        }
        for (var gza = 1; gza < NG; gza++) {
          var gz = gza / NG;
          axes.push(line3d(cam, [0, 1, gz], [1, 1, gz], "rgba(96,110,130,0.10)", 1, -8));
          axes.push(line3d(cam, [0, 0, gz], [1, 0, gz], "rgba(96,110,130,0.10)", 1, -8));
        }
      }

      /* 描边宽度（T3 滑条 0.1–5px，默认 0.8） */
      var strokeW = C3D.clamp(C3D.num(opts.strokeWidth, 0.8), 0.1, 5);
      var edgeStroke = "rgba(20,28,36," + C3D.clamp(0.18 + strokeW * 0.10, 0.15, 0.65) + ")";

      var SMOOTH = !!opts.smooth;
      if (SMOOTH) {
        /* ============================================================
         * T2：Catmull-Rom 双三次样条平滑（仅供观赏）。
         *  1) 对 null 单元做最近邻填充仅供样条求值（不改变有效区域）；
         *  2) 在 40×40 稠密网格上做双三次插值，曲面 C1 连续、过真实点；
         *  3) 原始 null 的 band 用掩码裁剪，边缘沿稠密网格整齐切断，
         *     不再出现破洞碎条；z 超界 clamp[0,1] 防过冲穿模。
         * ============================================================ */
        var RES = 40;
        // 全局均值（全空时兜底）
        var gSum = 0, gCnt = 0;
        for (var mi = 0; mi < nx2; mi++)
          for (var mj = 0; mj < ny2; mj++)
            if (grid[mi][mj] != null) { gSum += grid[mi][mj]; gCnt++; }
        var gMean = gCnt ? gSum / gCnt : 0.5;
        // 填充场 fillG（最近邻，两遍）+ 原始有效掩码
        var fillG = [], maskG = [];
        for (var fi2 = 0; fi2 < nx2; fi2++) { fillG.push(new Array(ny2)); maskG.push(new Array(ny2)); }
        for (var fj2 = 0; fj2 < ny2; fj2++) {
          var lastV = null;
          for (fi2 = 0; fi2 < nx2; fi2++) {
            var vv = grid[fi2][fj2];
            maskG[fi2][fj2] = vv != null;
            if (vv != null) lastV = vv;
            fillG[fi2][fj2] = lastV == null ? gMean : lastV;
          }
          lastV = null;
          for (fi2 = nx2 - 1; fi2 >= 0; fi2--) {
            if (grid[fi2][fj2] != null) lastV = grid[fi2][fj2];
            else if (lastV != null) fillG[fi2][fj2] = lastV;
          }
        }
        function cr1(p0, p1, p2, p3, t) {
          var t2 = t * t, t3 = t2 * t;
          return 0.5 * ((2 * p1) + (-p0 + p2) * t +
            (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 +
            (-p0 + 3 * p1 - 3 * p2 + p3) * t3);
        }
        function fg(ii, jj) {
          return fillG[Math.max(0, Math.min(nx2 - 1, ii))]
                      [Math.max(0, Math.min(ny2 - 1, jj))];
        }
        // 双三次求值；数据控制点位于 band 中心 (i+0.5)/n，边界平坦延展
        function surfZ(x, y) {
          var fi = x * nx2 - 0.5, fj = y * ny2 - 0.5;
          var i0, j0, tu, tv;
          if (fi <= 0) { i0 = 0; tu = 0; }
          else if (fi >= nx2 - 1) { i0 = nx2 - 1; tu = 1; }
          else { i0 = Math.floor(fi); tu = fi - i0; }
          if (fj <= 0) { j0 = 0; tv = 0; }
          else if (fj >= ny2 - 1) { j0 = ny2 - 1; tv = 1; }
          else { j0 = Math.floor(fj); tv = fj - j0; }
          var rows = [];
          for (var jj = j0 - 1; jj <= j0 + 2; jj++) {
            rows.push(cr1(fg(i0 - 1, jj), fg(i0, jj), fg(i0 + 1, jj), fg(i0 + 2, jj), tu));
          }
          return C3D.clamp(cr1(rows[0], rows[1], rows[2], rows[3], tv), 0, 1);
        }
        function bandIdx(x, n) { return Math.max(0, Math.min(n - 1, Math.floor(x * n))); }
        function validAt(x, y) { return maskG[bandIdx(x, nx2)][bandIdx(y, ny2)]; }
        for (var ri = 0; ri < RES - 1; ri++) {
          for (var rj = 0; rj < RES - 1; rj++) {
            var xa = ri / (RES - 1), xb = (ri + 1) / (RES - 1);
            var ya = rj / (RES - 1), yb = (rj + 1) / (RES - 1);
            // 四角掩码：任一落在无效 band 则跳过，边缘整齐切断
            if (!validAt(xa, ya) || !validAt(xb, ya) ||
                !validAt(xb, yb) || !validAt(xa, yb)) continue;
            var za = surfZ(xa, ya), zb = surfZ(xb, ya),
                zc = surfZ(xb, yb), zd = surfZ(xa, yb);
            var zmS = (za + zb + zc + zd) / 4;
            data.push(poly3d(cam, [[xa, ya, za], [xb, ya, zb], [xb, yb, zc], [xa, yb, zd]],
              C3D.shade(C3D.band(zmS), 0.94),
              "rgba(20,28,36,0.10)", Math.max(0.15, strokeW * 0.35), 0,
              facePriority(C3D.band(zmS), "top", zmS)));
          }
        }
      } else {
        /* ============================================================
         * T1（三改）：连续阶梯曲面 —— G0 连续、step-hold、绝不平滑。
         *  数据组织：按 Y 主序构建 yMajor[j][i]（严格按 Y 行排序，
         *  每行内 X 序列完整有序），保证二维矩阵拓扑正确，避免
         *  三角剖分错乱导致的穿模。
         *  顶点格 (2nx+1)×(2ny+1)：世界坐标
         *    wx(k)=((k>>1)+(k&1))/nx，own(k)=min(k>>1,nx-1)
         *  边界处相邻两顶点共享同一 x/y 但 z 可取不同值 → 自动形成
         *  竖直踢面；单元内部 k 偶区间为水平踏面。
         *  面分类（全部为平面凸四边形，无剖分歧义、无穿插）：
         *    偶×偶=水平踏面；奇×偶=X 向竖直踢面；
         *    偶×奇=Y 向竖直踢面；奇×奇=四墙交线退化面，跳过。
         *  着色严格三档分段（>=.80 绿 / .40-.80 橙 / <.40 红），
         *  踢面仅按受光方向压暗，不做任何颜色渐变。
         * ============================================================ */
        var nvx = 2 * nx2 + 1, nvy = 2 * ny2 + 1;
        var yMajor = []; // Y 主序：yMajor[y][x]
        for (var my = 0; my < ny2; my++) {
          var rowM = [];
          for (var mx = 0; mx < nx2; mx++) rowM.push(grid[mx][my]);
          yMajor.push(rowM);
        }
        function ownX(k) { return Math.min(k >> 1, nx2 - 1); }
        function ownY(l) { return Math.min(l >> 1, ny2 - 1); }
        function worldX(k) { return ((k >> 1) + (k & 1)) / nx2; }
        function worldY(l) { return ((l >> 1) + (l & 1)) / ny2; }
        /* 一次性投影全部格点；null 单元顶点置 null（任何相邻面都不生成） */
        var lattice = [];
        for (var ly = 0; ly < nvy; ly++) {
          var lrow = [];
          for (var lx = 0; lx < nvx; lx++) {
            var zvL = yMajor[ownY(ly)][ownX(lx)];
            if (zvL === null || zvL === undefined) { lrow.push(null); continue; }
            var pp = cam.project(worldX(lx), worldY(ly), zvL);
            pp.z = zvL;
            lrow.push(pp);
          }
          lattice.push(lrow);
        }
        /* 业务优先级画家算法：stepQuad 按面类型（top 踏面 / side
         * 踢面）与档位色计算 priority，踢面再叠加相机深度微偏置；
         * depths/depth 回归原始相机深度，作为同层级决胜键。 */
        function stepQuad(c0, c1, c2, c3, repZ, factor, wdt, faceType) {
          var dpt = (c0.depth + c1.depth + c2.depth + c3.depth) / 4;
          data.push({ kind: "polygon",
            pts: [[c0.sx, c0.sy], [c1.sx, c1.sy], [c2.sx, c2.sy], [c3.sx, c3.sy]],
            depths: [c0.depth, c1.depth, c2.depth, c3.depth],
            fill: C3D.shade(C3D.band(repZ), factor),
            stroke: edgeStroke, width: wdt, depth: dpt,
            priority: facePriority(C3D.band(repZ), faceType, repZ, dpt) });
        }
        var treadW = Math.max(0.1, strokeW * 0.55);
        var riserW = Math.max(0.1, strokeW * 0.5);
        for (var fk = 0; fk < nvx - 1; fk++) {
          var xRiser = (fk & 1) === 1, iA = ownX(fk), iB = ownX(fk + 1);
          for (var fl = 0; fl < nvy - 1; fl++) {
            var yRiser = (fl & 1) === 1;
            if (xRiser && yRiser) continue;            // 四墙交线（退化，零面积）
            var q0 = lattice[fl][fk], q1 = lattice[fl][fk + 1],
                q2 = lattice[fl + 1][fk + 1], q3 = lattice[fl + 1][fk];
            if (!q0 || !q1 || !q2 || !q3) continue;     // 无效观测区：边缘整齐切断
            if (!xRiser && !yRiser) {
              // 水平踏面：整块档位色
              stepQuad(q0, q1, q2, q3, q0.z, 1.0, treadW, "top");
            } else if (xRiser) {
              // X 向竖直踢面：两侧同高时踏面已齐平，无需重复立面
              var zLx = yMajor[ownY(fl)][iA], zRx = yMajor[ownY(fl)][iB];
              if (Math.abs(zLx - zRx) < 1e-9) continue;
              stepQuad(q0, q1, q2, q3, (q0.z + q1.z) / 2, 0.70, riserW, "side");
            } else {
              // Y 向竖直踢面
              var zLy = yMajor[ownY(fl)][ownX(fk)], zHy = yMajor[ownY(fl + 1)][ownX(fk)];
              if (Math.abs(zLy - zHy) < 1e-9) continue;
              stepQuad(q0, q1, q2, q3, (q0.z + q2.z) / 2, 0.55, riserW, "side");
            }
          }
        }
      }

      // 顶点（用于悬停 + 强化）；null 格子跳过，位于 band 中心
      for (var j3 = 0; j3 < nx2; j3++) {
        for (var t3 = 0; t3 < ny2; t3++) {
          var zv = grid[j3][t3];
          if (zv === null || zv === undefined) continue;
          var sp = cam.project(bandCenter(j3, nx2), bandCenter(t3, ny2), zv);
          var stuTxt = axX === "student" ? model.students[j3]
            : (axY === "student" ? model.students[t3] : model.students[fixedSi]);
          var sklTxt = axX === "skill" ? model.skills[j3]
            : (axY === "skill" ? model.skills[t3] : model.skills[fixedKi]);
          var stepTxt = axX === "step" || axX === "opportunity" ? j3 + 1
            : (axY === "step" || axY === "opportunity" ? t3 + 1 : 0);
          hits.push({ sx: sp.sx, sy: sp.sy, kind: "surface",
            student: stuTxt, skill: sklTxt, step: stepTxt, value: zv });
          data.push({ kind: "circle", x: sp.sx, y: sp.sy, r: 2.2,
            fill: C3D.COLOR[C3D.band(zv)].hex, stroke: "#ffffff",
            strokeWidth: 0.4, depth: sp.depth + 0.01 });
        }
      }

      // 曲面片与顶点统一按深度排序（画家算法，远→近）
      data.sort(function (a, b) { return a.depth - b.depth; });

      addSurfaceAxes(axes, cam, xDim, yDim, opts);
      return { axes: axes, data: data, hits: hits, cam: cam,
        dims: { students: ns, skills: nk, surfaceStudent: model.students[fixedSi],
          maxT: maxT, maxOpp: maxOpp, surfAxes: { x: axX, y: axY },
          fixedSkill: skillOnAxis ? null : model.skills[fixedKi],
          smooth: SMOOTH } };
    }

    /* =====================================================================
     * 散点图 / 柱体图：X/Y 为学生/知识点，Z=概率
     * ===================================================================== */
    var ns = model.students.length, nks = model.skills.length;
    var ix = {}, iy = {};
    // 维度映射
    var nX, nY, mapX, mapY, xLabel, yLabel;
    if (type === "bar3d") {
      nX = nks; nY = ns;                 // X=知识点, Y=学生
      mapX = function (i, j) { return j; }; // 数据里 i=学生,j=知识点
      mapY = function (i, j) { return i; };
      xLabel = function (xi) { return model.skills[xi]; };
      yLabel = function (yi) { return model.students[yi]; };
    } else {
      nX = ns; nY = nks;                 // X=学生, Y=知识点
      mapX = function (i, j) { return i; };
      mapY = function (i, j) { return j; };
      xLabel = function (xi) { return model.students[xi]; };
      yLabel = function (yi) { return model.skills[yi]; };
    }
    function nx(xi) { return nX > 1 ? xi / (nX - 1) : 0; }
    function ny(yi) { return nY > 1 ? yi / (nY - 1) : 0; }

    // 柱体学生上限（避免过密）
    var yCap = nY;
    if (type === "bar3d" && opts.maxStudents && opts.maxStudents > 0) {
      yCap = Math.min(nY, opts.maxStudents);
    }
    function yActive(yi) { return yi < yCap; }

    // 地面网格 + T3 三面透视背景墙
    if (opts.showGrid !== false) {
      var gx = Math.min(nX, 12), gy = Math.min(yCap, 12);
      for (var g = 0; g <= gx; g++) {
        var x = nX > 1 ? g / gx : 0;
        axes.push(line3d(cam, [x, 0, 0], [x, ny(yCap - 1) < 0 ? 1 : ny(Math.max(yCap - 1,0)), 0],
          "rgba(96,110,130,0.20)", 1, -8));
      }
      for (var h = 0; h <= gy; h++) {
        var y = yCap > 1 ? h / gy : 0;
        axes.push(line3d(cam, [0, y, 0], [1, y, 0], "rgba(96,110,130,0.20)", 1, -8));
      }
      var NB = 6;
      for (var gb = 0; gb <= NB; gb++) {
        var gxb = gb / NB;
        axes.push(line3d(cam, [gxb, 1, 0], [gxb, 1, 1], "rgba(96,110,130,0.10)", 1, -8));
        axes.push(line3d(cam, [gxb, 0, 0], [gxb, 0, 1], "rgba(96,110,130,0.10)", 1, -8));
      }
      for (var hb = 0; hb <= NB; hb++) {
        var gyb = hb / NB;
        axes.push(line3d(cam, [0, gyb, 1], [1, gyb, 1], "rgba(96,110,130,0.10)", 1, -8));
        axes.push(line3d(cam, [1, gyb, 0], [1, gyb, 1], "rgba(96,110,130,0.10)", 1, -8));
      }
    }

    var barFoot = type === "bar3d" ? barFootprint(nX, yCap, nY) : null;

    // 逐个单元格
    for (var i = 0; i < ns; i++) {
      for (var j = 0; j < nks; j++) {
        var p = model.matrix[i][j];
        if (p === null || p === undefined) continue;
        var xi = mapX(i, j), yi = mapY(i, j);
        if (!yActive(yi)) continue;
        var bn = model.bands[i][j] || C3D.band(p);
        var ax = nx(xi), ay = ny(yi);
        var student = model.students[i], skill = model.skills[j];

        if (type === "bar3d") {
          var f = barFoot; // 每根柱的 x/y 半宽
          var x0 = ax - f.hx, x2 = ax + f.hx;
          var y0 = ay - f.hy, y2 = ay + f.hy;
          var z = C3D.clamp(p, 0.0001, 1);
          // 8 个顶点
          var c000 = cam.project(x0, y0, 0), c100 = cam.project(x2, y0, 0),
              c110 = cam.project(x2, y2, 0), c010 = cam.project(x0, y2, 0);
          var c001 = cam.project(x0, y0, z), c101 = cam.project(x2, y0, z),
              c111 = cam.project(x2, y2, z), c011 = cam.project(x0, y2, z);
          var dTop = (c001.depth + c101.depth + c111.depth + c011.depth) / 4;
          var barSW = C3D.clamp(C3D.num(opts.strokeWidth, 0.8), 0.1, 5); // T3 描边滑条
          var barEdge = "rgba(20,28,36," + C3D.clamp(0.20 + barSW * 0.09, 0.15, 0.6) + ")";
          /* 业务优先级画家算法：五面全部生成（6 面封闭柱体，底面
           * 落在底板上不可见故省略）。priority 决定绘制先后：
           * 顶面恒晚于一切同档侧面；同层级内侧面按相机深度微偏置
           * 由远及近；绿>黄>红 跨档由档位权重强制保证。
           * depths/depth 为原始相机深度，仅作同层级决胜键。 */
          var dA = (c000.depth + c100.depth + c101.depth + c001.depth) / 4;
          var dB = (c100.depth + c110.depth + c111.depth + c101.depth) / 4;
          var dC = (c110.depth + c010.depth + c011.depth + c111.depth) / 4;
          var dD = (c010.depth + c000.depth + c001.depth + c011.depth) / 4;
          // 顶面（最亮）
          data.push({ kind: "polygon",
            pts: [[c001.sx,c001.sy],[c101.sx,c101.sy],[c111.sx,c111.sy],[c011.sx,c011.sy]],
            depths: [c001.depth, c101.depth, c111.depth, c011.depth],
            fill: C3D.shade(bn, 1.0), stroke: barEdge, width: barSW, depth: dTop,
            priority: facePriority(bn, "top", z) });
          // 侧面 A（沿 y0 边）
          data.push({ kind: "polygon",
            pts: [[c000.sx,c000.sy],[c100.sx,c100.sy],[c101.sx,c101.sy],[c001.sx,c001.sy]],
            depths: [c000.depth, c100.depth, c101.depth, c001.depth],
            fill: C3D.shade(bn, 0.72), stroke: barEdge, width: barSW * 0.85, depth: dA,
            priority: facePriority(bn, "side", z / 2, dA) });
          // 侧面 B（沿 x2 边）
          data.push({ kind: "polygon",
            pts: [[c100.sx,c100.sy],[c110.sx,c110.sy],[c111.sx,c111.sy],[c101.sx,c101.sy]],
            depths: [c100.depth, c110.depth, c111.depth, c101.depth],
            fill: C3D.shade(bn, 0.55), stroke: barEdge, width: barSW * 0.85, depth: dB,
            priority: facePriority(bn, "side", z / 2, dB) });
          // 侧面 C（沿 y2 边）
          data.push({ kind: "polygon",
            pts: [[c110.sx,c110.sy],[c010.sx,c010.sy],[c011.sx,c011.sy],[c111.sx,c111.sy]],
            depths: [c110.depth, c010.depth, c011.depth, c111.depth],
            fill: C3D.shade(bn, 0.55), stroke: barEdge, width: barSW * 0.85, depth: dC,
            priority: facePriority(bn, "side", z / 2, dC) });
          // 侧面 D（沿 x0 边）
          data.push({ kind: "polygon",
            pts: [[c010.sx,c010.sy],[c000.sx,c000.sy],[c001.sx,c001.sy],[c011.sx,c011.sy]],
            depths: [c010.depth, c000.depth, c001.depth, c011.depth],
            fill: C3D.shade(bn, 0.72), stroke: barEdge, width: barSW * 0.85, depth: dD,
            priority: facePriority(bn, "side", z / 2, dD) });
          var topC = cam.project(ax, ay, z);
          hits.push({ sx: topC.sx, sy: topC.sy, kind: "bar",
            student: student, skill: skill, value: p, band: bn });
        } else {
          // 散点（billboard 圆）
          var sp2 = cam.project(ax, ay, p);
          var depthFade = 0.85 + 0.3 * C3D.clamp(sp2.depth + 0.5, 0, 1);
          data.push({ kind: "circle", x: sp2.sx, y: sp2.sy,
            r: 4.2 + (sp2.depth > 0 ? 1.2 : 0),
            fill: C3D.COLOR[bn].hex, stroke: "#ffffff", strokeWidth: 0.7,
            depth: sp2.depth, opacity: C3D.clamp(depthFade, 0.6, 1) });
          hits.push({ sx: sp2.sx, sy: sp2.sy, kind: "scatter",
            student: student, skill: skill, value: p, band: bn });
        }
      }
    }

    // 排序（画家算法，远→近）
    data.sort(function (a, b) { return a.depth - b.depth; });

    addGridAxes(axes, cam, type, nX, yCap, nY, xLabel, yLabel,
      model.students, model.skills, opts, meta);

    return { axes: axes, data: data, hits: hits, cam: cam,
      dims: { students: ns, skills: nks, yCap: yCap, totalY: nY } };
  };

  /* 柱体底面半宽（随网格数量自适应，留间隙）。T5：系数 0.22 使柱体更窄、
   * 间距更宽，避免视觉重叠。 */
  function barFootprint(nX, yCap, nY) {
    var hx = nX > 1 ? 0.22 / (nX - 1) : 0.20;
    var hy = yCap > 1 ? 0.22 / (yCap - 1) : 0.20;
    return { hx: hx, hy: hy };
  }

  /* =====================================================================
   * 轴 / 刻度 / 标签（散点 & 柱体）
   * ===================================================================== */
  function addGridAxes(axes, cam, type, nX, yCap, nY, xLabel, yLabel,
                       students, skills, opts, meta) {
    var L = opts.labels || {};
    // 三条主轴加粗
    axes.push(line3d(cam, [0,0,0],[1,0,0], "#455a64", 1.6, -7));
    axes.push(line3d(cam, [0,0,0],[0,1,0], "#455a64", 1.6, -7));
    axes.push(line3d(cam, [0,0,0],[0,0,1], "#455a64", 1.6, -7));

    // Z 轴（概率）刻度 0/.25/.5/.75/1
    for (var z = 0; z <= 4; z++) {
      var zv = z / 4;
      axes.push(line3d(cam, [-0.012,0,zv],[0.012,0,zv], "#455a64", 1, -6));
      var q = cam.project(-0.03, 0, zv);
      axes.push({ kind: "text", x: q.sx, y: q.sy, text: zv.toFixed(2),
        size: 10, fill: "#455a64", anchor: "end", depth: q.depth + 2 });
    }
    // 轴标题
    var zt = cam.project(0, 0, 1.06);
    axes.push({ kind: "text", x: zt.sx, y: zt.sy, text: L.z || "P",
      size: 12, fill: "#263238", anchor: "middle", weight: "bold", depth: zt.depth + 2 });

    // X 轴刻度（最多 ~10）
    var xn = Math.max(1, nX - 1);
    var xSteps = Math.min(nX, 10);
    for (var a = 0; a < xSteps; a++) {
      var xi = nX === 1 ? 0 : Math.round(a * (nX - 1) / (xSteps - 1));
      var px = nxPos(xi);
      var qx = cam.project(px, 0, 0);
      axes.push(line3d(cam, [px,0,-0.01],[px,0,0.01], "#90a4ae", 1, -6));
      axes.push({ kind: "text", x: qx.sx, y: qx.sy + 13,
        text: trunc(xLabel(xi), 8), size: 9.5, fill: "#546e7a",
        anchor: "middle", depth: qx.depth + 2 });
    }
    // Y 轴刻度（最多 ~10，按 yCap 显示范围）
    var ySteps = Math.min(yCap, 10);
    for (var b = 0; b < ySteps; b++) {
      var yi = yCap === 1 ? 0 : Math.round(b * (yCap - 1) / (ySteps - 1));
      var py = nY > 1 ? yi / (nY - 1) : 0;
      var qy = cam.project(0, py, 0);
      axes.push(line3d(cam, [0,py,-0.01],[0,py,0.01], "#90a4ae", 1, -6));
      axes.push({ kind: "text", x: qy.sx - 9, y: qy.sy - 2,
        text: trunc(yLabel(yi), 8), size: 9.5, fill: "#546e7a",
        anchor: "end", depth: qy.depth + 2 });
    }
    function nxPos(xi) { return nX > 1 ? xi / (nX - 1) : 0; }
  }

  /* 曲面轴/刻度：v0.1.1 起按维度描述（xDim/yDim={n,label(i)}）泛化，
     支持知识包/时间步/机会序号/学生任意两轴组合 */
  function addSurfaceAxes(axes, cam, xDim, yDim, opts) {
    var L = opts.labels || {};
    axes.push(line3d(cam, [0,0,0],[1,0,0], "#455a64", 1.6, -7));
    axes.push(line3d(cam, [0,0,0],[0,1,0], "#455a64", 1.6, -7));
    axes.push(line3d(cam, [0,0,0],[0,0,1], "#455a64", 1.6, -7));

    for (var z = 0; z <= 4; z++) {
      var zv = z / 4;
      var q = cam.project(-0.03, 0, zv);
      axes.push({ kind: "text", x: q.sx, y: q.sy, text: zv.toFixed(2),
        size: 10, fill: "#455a64", anchor: "end", depth: q.depth + 2 });
    }
    // X 轴刻度（最多 ~10）—— T1：刻度对齐到 band 中心 (i+0.5)/n
    var xn = xDim.n, xSteps = Math.min(xn, 10);
    for (var a = 0; a < xSteps; a++) {
      var j = xn === 1 ? 0 : Math.round(a * (xn - 1) / (xSteps - 1));
      var px = (j + 0.5) / xn;
      var qx = cam.project(px, 0, 0);
      axes.push({ kind: "text", x: qx.sx, y: qx.sy + 13,
        text: trunc(xDim.label(j), 8), size: 9.5, fill: "#546e7a",
        anchor: "middle", depth: qx.depth + 2 });
    }
    // Y 轴刻度（最多 ~8）—— 对齐到 band 中心
    var yn = yDim.n, ySteps = Math.min(yn, 8);
    for (var b = 0; b < ySteps; b++) {
      var t = yn === 1 ? 0 : Math.round(b * (yn - 1) / (ySteps - 1));
      var py = (t + 0.5) / yn;
      var qy = cam.project(0, py, 0);
      axes.push({ kind: "text", x: qy.sx - 9, y: qy.sy - 2,
        text: trunc(yDim.label(t), 8), size: 9.5, fill: "#546e7a",
        anchor: "end", depth: qy.depth + 2 });
    }
    var zt = cam.project(0, 0, 1.06);
    axes.push({ kind: "text", x: zt.sx, y: zt.sy, text: L.z || "P",
      size: 12, fill: "#263238", anchor: "middle", weight: "bold", depth: zt.depth + 2 });
  }

  function trunc(s, n) {
    s = String(s);
    return s.length > n ? s.slice(0, n - 1) + "…" : s;
  }

  global.C3D = C3D;
})(typeof window !== "undefined" ? window : globalThis);
