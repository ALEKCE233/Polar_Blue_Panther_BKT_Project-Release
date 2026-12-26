/* =====================================================================
 * panel.js —— PBP Chart3D 面板控制器
 * ---------------------------------------------------------------------
 * 职责：
 *   - 只读获取宿主最近一次 BKT 结果（state.lastResult，不写回）；
 *   - 归一化 → 选择图表类型 → 构建 3D 帧 → Canvas2D 渲染；
 *   - 拖拽旋转 / 滚轮缩放 / 悬停取数；
 *   - 导出真矢量 SVG / 高清 PNG / 数据矩阵 JSON；
 *   - 中英双语；通过 PBPAddon 桥接 best-effort 调用后端元信息接口。
 * 不 import / 不内联任何内核代码；不修改主程序状态；所有 DOM id 以 c3d_ 前缀。
 * ===================================================================== */
(function () {
  "use strict";
  var C3D = window.C3D;
  var AID = "pbp.chart3d";
  var W = 720, H = 460;

  /* ---------------- 双语 ---------------- */
  var I18N = {
    zh: {
      type: "图表类型", t_scatter: "三维散点图 Scatter3D",
      t_bar: "三维柱状图 Bar3D", t_surface: "掌握演化曲面 Surface3D",
      student: "学生（曲面图）",
      axisX: "X 轴", axisY: "Y 轴", swap: "调换",
      dim_skill: "知识包 Skill", dim_step: "时间步 Step",
      dim_opp: "机会序号 Opportunity", dim_student: "学生 Student",
      smooth: "插值平滑（仅供观赏）",
      smoothWarn: "⚠️此模式为视觉平滑，非实测数据，可能掩盖真实波动，不建议用于研究结论",
      stroke: "图形描边",
      cap: "柱体最多显示学生数", zoom: "缩放",
      grid: "坐标轴网格透视", reset: "重置视角", refresh: "刷新数据",
      svg: "导出 SVG（矢量）", png: "导出 PNG（高清）", json: "导出 JSON（数据矩阵）",
      html: "导出 HTML（可拖拽缩放·矢量）",
      htmlDone: "已导出可交互 HTML：双击即可在浏览器中拖拽旋转、滚轮缩放",
      green: "P≥0.80 掌握", yellow: "0.40–0.80", red: "P<0.40 未掌握",
      noData: "尚无 BKT 结果。\n请先在主界面配置并运行一次 BKT，再回到本页查看三维图。",
      scatterTitle: "三维散点图 · 学生×知识点掌握概率",
      barTitle: "三维柱状图 · 学生×知识点掌握概率",
      surfaceTitle: "掌握演化曲面 · {stu} · 知识点×时间步",
      axisScatter: "X 轴＝学生　Y 轴＝知识点　Z 轴＝掌握概率",
      axisBar: "X 轴＝知识点　Y 轴＝学生（前 {cap} 名）　Z 轴＝掌握概率",
      axisSurface: "X 轴＝知识点　Y 轴＝时间步（等比重采样）　Z 轴＝掌握概率",
      loaded: "已载入最近 BKT 结果：{n} 名学生 × {k} 个知识点，{c} 个单元格",
      backend: "后端引擎：{engine} v{ver}",
      exportDone: "已导出 {f}",
      hint: "拖拽旋转、滚轮缩放、悬停查看数值；导出的 SVG 为真矢量（非内嵌位图），适合论文插图。数据为最近一次 BKT 结果的只读副本，请先在主界面运行 BKT。"
    },
    en: {
      type: "Chart type", t_scatter: "Scatter3D",
      t_bar: "Bar3D", t_surface: "Mastery Surface3D",
      student: "Student (surface)",
      axisX: "X axis", axisY: "Y axis", swap: "Swap",
      dim_skill: "Skill", dim_step: "Time step",
      dim_opp: "Opportunity", dim_student: "Student",
      smooth: "Smooth interpolation (viewing only)",
      smoothWarn: "⚠️ Visual smoothing only, not measured data; may hide real fluctuations, not for research conclusions",
      stroke: "Edge width",
      cap: "Max students (bars)", zoom: "Zoom",
      grid: "Perspective grid", reset: "Reset view", refresh: "Refresh data",
      svg: "Export SVG (vector)", png: "Export PNG (hi-res)", json: "Export JSON (matrix)",
      html: "Export HTML (interactive vector)",
      htmlDone: "Interactive HTML exported: double-click to open, drag to rotate and wheel to zoom",
      green: "P≥0.80 Mastered", yellow: "0.40–0.80", red: "P<0.40",
      noData: "No BKT result yet.\nConfigure and run BKT in the main console first, then return here.",
      scatterTitle: "Scatter3D · student × skill mastery",
      barTitle: "Bar3D · student × skill mastery",
      surfaceTitle: "Mastery surface · {stu} · skill × time-step",
      axisScatter: "X = student　Y = skill　Z = mastery probability",
      axisBar: "X = skill　Y = student (first {cap})　Z = mastery probability",
      axisSurface: "X = skill　Y = time-step (resampled)　Z = mastery probability",
      loaded: "Latest BKT result loaded: {n} students × {k} skills, {c} cells",
      backend: "Backend engine: {engine} v{ver}",
      exportDone: "Exported {f}",
      hint: "Drag to rotate, wheel to zoom, hover for values. The exported SVG is true vector (not an embedded raster), suitable for papers. Data is a read-only copy of the latest BKT result; run BKT first."
    }
  };

  /* ---------------- DOM ---------------- */
  var root = document.querySelector('[data-addon="pbp.chart3d"]');
  if (!root || !C3D) return;
  var $ = function (id) { return root.querySelector("#" + id); };
  var canvas = $("c3d_canvas"), tip = $("c3d_tip"), overlay = $("c3d_overlay");
  var typeSel = $("c3d_type"), studentSel = $("c3d_student"),
      axisXSel = $("c3d_axis_x"), axisYSel = $("c3d_axis_y"),
      axisSwap = $("c3d_axis_swap");
  var capRange = $("c3d_cap"), capVal = $("c3d_capVal"),
      zoomRange = $("c3d_zoom"), zoomVal = $("c3d_zoomVal"),
      strokeRange = $("c3d_stroke"), strokeVal = $("c3d_strokeVal"),
      smoothChk = $("c3d_smooth"), smoothWarn = root.querySelector(".c3d-smooth-warn"),
      gridChk = $("c3d_grid"), statusBox = $("c3d_status");

  /* ---------------- 状态 ---------------- */
  var lang = "zh";
  var view = { az: -0.68, el: 0.52, zoom: 1.0 };
  var raw = null, model = null, frame = null, lastSig = "";
  var dragging = false, lastX = 0, lastY = 0;

  function tr(k, rep) {
    var s = (I18N[lang] && I18N[lang][k]) || (I18N.zh[k] || k);
    if (rep) Object.keys(rep).forEach(function (key) {
      s = s.replace("{" + key + "}", rep[key]);
    });
    return s;
  }

  function detectLang() {
    var sel = document.getElementById("langSel");
    if (sel && sel.value) return String(sel.value).toLowerCase().indexOf("en") === 0 ? "en" : "zh";
    return "zh";
  }

  /* ---------------- 只读获取宿主结果 ---------------- */
  function getHostResult() {
    try {
      // 宿主 app.js 顶层 let state（同 realm 经典脚本可见）；只读，不写回。
      if (typeof state !== "undefined" && state && state.lastResult) return state.lastResult;
    } catch (e) { /* 标识符不可达时静默 */ }
    try { if (window.state && window.state.lastResult) return window.state.lastResult; } catch (e) {}
    return null;
  }

  function signature(result) {
    if (!result || !Array.isArray(result.scores)) return "";
    var s = result.scores.length + "|" + Object.keys(result.traces || {}).length;
    for (var i = 0; i < result.scores.length; i += 17) {
      s += ":" + Math.round(Number(result.scores[i].final) * 1000);
    }
    return s;
  }

  function loadData(force) {
    var r = getHostResult();
    if (!r) { raw = null; model = null; return false; }
    var sig = signature(r);
    if (!force && sig === lastSig && model) return true;
    raw = r;
    lastSig = sig;
    model = C3D.normalize(r);
    populateStudents();
    return !!model.ok;
  }

  function populateStudents() {
    if (!model) return;
    var cur = studentSel.value;
    studentSel.innerHTML = model.students.map(function (u) {
      return '<option value="' + u + '">' + u + "</option>";
    }).join("");
    if (cur && model.students.indexOf(cur) >= 0) studentSel.value = cur;
    capRange.max = Math.max(10, model.students.length);
    capRange.value = Math.min(parseInt(capRange.value, 10) || 60, model.students.length);
  }

  /* ---------------- 渲染 ---------------- */
  function currentType() { return typeSel.value || "scatter3d"; }

  function chartTitle() {
    var t = currentType();
    if (t === "bar3d") return tr("barTitle");
    if (t === "surface3d") {
      var ax = surfAxes();
      var dx = dimName(ax.x), dy = dimName(ax.y);
      // T2：图题按当前 surfAxes 动态生成
      return (lang === "zh"
        ? "掌握演化阶梯曲面 · " + dx + "×" + dy
        : "Mastery Step Surface · " + dx + " × " + dy);
    }
    return tr("scatterTitle");
  }

  function legendLabels() {
    return { green: tr("green"), yellow: tr("yellow"), red: tr("red") };
  }

  /* ---------------- 曲面换轴（F） ---------------- */
  var AX_DIMS = ["skill", "step", "opportunity", "student"];
  function dimName(d) { return tr("dim_" + (d === "opportunity" ? "opp" : d)); }
  function fillAxisSelects() {
    [axisXSel, axisYSel].forEach(function (sel) {
      if (!sel) return;
      var cur = sel.value;
      sel.innerHTML = AX_DIMS.map(function (d) {
        return '<option value="' + d + '">' + dimName(d) + "</option>";
      }).join("");
      if (AX_DIMS.indexOf(cur) >= 0) sel.value = cur;
    });
    if (!axisXSel.value) axisXSel.value = "skill";
    if (!axisYSel.value) axisYSel.value = "step";
    syncAxisSelects();
  }
  /* 防重合：X 已选维度在 Y 中禁用，反之亦然；并联动学生选择器可用性 */
  function syncAxisSelects() {
    if (!axisXSel || !axisYSel) return;
    var xv = axisXSel.value, yv = axisYSel.value;
    Array.prototype.forEach.call(axisYSel.options, function (o) {
      o.disabled = (o.value === xv);
    });
    Array.prototype.forEach.call(axisXSel.options, function (o) {
      o.disabled = (o.value === yv);
    });
    // 学生上了 X/Y 轴时，固定学生选择器失效
    var studentOnAxis = (xv === "student" || yv === "student");
    studentSel.disabled = studentOnAxis;
  }
  function surfAxes() {
    return { x: (axisXSel && axisXSel.value) || "skill",
             y: (axisYSel && axisYSel.value) || "step" };
  }
  function isSmooth() { return !!(smoothChk && smoothChk.checked); }
  function strokeWidth() {
    var v = strokeRange ? parseFloat(strokeRange.value) : 0.8;
    return isFinite(v) ? v : 0.8;
  }
  /* T4：平滑模式输出强制追加的橙色标识 */
  function smoothBanner() {
    return isSmooth()
      ? (lang === "zh" ? "🟠含插值平滑，非原始观测分布"
                       : "🟠 Visual smoothing, not raw observations")
      : null;
  }
  /* 勾选平滑时才显示警告（T4） */
  function syncSmoothWarn() {
    if (smoothWarn) smoothWarn.classList.toggle("c3d-hide", !isSmooth());
  }
  /* 曲面状态栏/导出副标题：按当前 X/Y 轴动态生成 */
  function axisSurfaceLine() {
    var ax = surfAxes();
    var dx = dimName(ax.x), dy = dimName(ax.y);
    var note = "";
    if (ax.x === "step" || ax.y === "step")
      note = lang === "zh" ? "（时间步=归一化拉伸对齐·阶梯保持无插值）"
        : " (time-step=normalized/aligned, step-hold)";
    else if (ax.x === "opportunity" || ax.y === "opportunity")
      note = lang === "zh" ? "（机会序号=原始次数·超出长度不绘制）"
        : " (opportunity=raw count, overflow clipped)";
    var mid = lang === "zh" ? "　Y 轴＝" : "　Y = ";
    var tail = lang === "zh" ? "　Z 轴＝掌握概率" : "　Z = mastery probability";
    return (lang === "zh" ? "X 轴＝" : "X = ") + dx + mid + dy + tail + note;
  }

  function buildFrame() {
    var opts = {
      width: W, height: H, az: view.az, el: view.el, zoom: view.zoom,
      showGrid: gridChk.checked,
      maxStudents: parseInt(capRange.value, 10) || 60,
      surfaceStudent: studentSel.value,
      surfAxes: surfAxes(),
      smooth: isSmooth(),
      strokeWidth: strokeWidth(),
      labels: { z: "P" }
    };
    return C3D.buildFrame(model, currentType(), opts);
  }

  function render() {
    if (!model || !model.ok) {
      frame = null;
      var ctx = canvas.getContext("2d");
      ctx.clearRect(0, 0, W, H);
      ctx.fillStyle = "#fbfcfd"; ctx.fillRect(0, 0, W, H);
      overlay.style.display = "flex";
      overlay.innerText = tr("noData");
      setButtonsEnabled(false);
      return;
    }
    overlay.style.display = "none";
    setButtonsEnabled(true);
    frame = buildFrame();
    C3D.renderCanvas(canvas, frame, {
      width: W, height: H, title: chartTitle(), labels: legendLabels(),
      banner: currentType() === "surface3d" ? smoothBanner() : null
    });
    // 状态栏
    var d = frame.dims || {};
    var axisLine;
    if (currentType() === "bar3d")
      axisLine = tr("axisBar", { cap: d.yCap });
    else if (currentType() === "surface3d")
      axisLine = axisSurfaceLine();
    else axisLine = tr("axisScatter");
    var html = '<span class="c3d-ok">' +
      tr("loaded", { n: model.students.length, k: model.skills.length, c: model.counts.cells }) +
      "</span>　" + axisLine;
    if (currentType() === "bar3d" && d.yCap < d.totalY)
      html += '<br><span class="c3d-warn">' + (lang === "zh"
        ? "为避免过密，仅显示前 " + d.yCap + " 名学生（可用滑块调整）"
        : "Showing only the first " + d.yCap + " students to avoid clutter (adjust with slider).") + "</span>";
    statusBox.innerHTML = html;
  }

  function setButtonsEnabled(on) {
    ["c3d_exp_html", "c3d_exp_svg", "c3d_exp_png", "c3d_exp_json"].forEach(function (id) {
      $(id).disabled = !on;
    });
  }

  /* ---------------- 交互：旋转/缩放/悬停 ---------------- */
  function eventPos(e) {
    var rect = canvas.getBoundingClientRect();
    return {
      x: (e.clientX - rect.left) * W / rect.width,
      y: (e.clientY - rect.top) * H / rect.height
    };
  }
  canvas.addEventListener("pointerdown", function (e) {
    dragging = true; lastX = e.clientX; lastY = e.clientY;
    canvas.setPointerCapture(e.pointerId);
  });
  canvas.addEventListener("pointermove", function (e) {
    if (dragging) {
      var dx = e.clientX - lastX, dy = e.clientY - lastY;
      lastX = e.clientX; lastY = e.clientY;
      view.az += dx * 0.008;
      view.el = C3D.clamp(view.el + dy * 0.008, -0.05, 1.35);
      if (frame) render();
    } else if (frame) {
      var p = eventPos(e), h = C3D.hitAt(frame, p.x, p.y, 12);
      if (h) {
        tip.style.display = "block";
        var px = (Math.round(h.value * 1000) / 1000);
        var txt;
        if (lang === "en") {
          txt = "Student: <b>" + h.student + "</b><br>Skill: <b>" + h.skill + "</b><br>";
          if (h.kind === "surface" && h.step) txt += "Step: <b>" + h.step + "</b><br>";
          txt += "P = <b>" + px + "</b>";
        } else {
          txt = "学生：<b>" + h.student + "</b><br>知识点：<b>" + h.skill + "</b><br>";
          if (h.kind === "surface" && h.step) txt += "时间步：<b>" + h.step + "</b><br>";
          txt += "掌握概率 P = <b>" + px + "</b>";
        }
        tip.innerHTML = txt;
        var rect = canvas.getBoundingClientRect();
        var left = (e.clientX - rect.left) + 14, top = (e.clientY - rect.top) + 14;
        tip.style.left = Math.min(left, rect.width - 150) + "px";
        tip.style.top = Math.min(top, rect.height - 70) + "px";
      } else { tip.style.display = "none"; }
    }
  });
  canvas.addEventListener("pointerup", function () { dragging = false; });
  canvas.addEventListener("pointerleave", function () { dragging = false; tip.style.display = "none"; });
  canvas.addEventListener("wheel", function (e) {
    e.preventDefault();
    view.zoom = C3D.clamp(view.zoom * (e.deltaY < 0 ? 1.08 : 0.92), 0.5, 2.2);
    zoomRange.value = view.zoom;
    zoomVal.textContent = view.zoom.toFixed(2);
    if (frame) render();
  }, { passive: false });

  /* ---------------- 控件 ---------------- */
  typeSel.addEventListener("change", function () {
    var t = currentType();
    root.querySelectorAll(".c3d-only-surface").forEach(function (el) {
      el.classList.toggle("c3d-hide", t !== "surface3d");
    });
    root.querySelector(".c3d-only-bar").classList.toggle("c3d-hide", t !== "bar3d");
    render();
  });
  studentSel.addEventListener("change", render);
  axisXSel.addEventListener("change", function () { syncAxisSelects(); render(); });
  axisYSel.addEventListener("change", function () { syncAxisSelects(); render(); });
  axisSwap.addEventListener("click", function () {
    var xv = axisXSel.value;
    axisXSel.value = axisYSel.value;
    axisYSel.value = xv;
    syncAxisSelects();
    // T7：⇄ 按钮点击动画
    axisSwap.classList.remove("c3d-swap-anim");
    void axisSwap.offsetWidth; // 强制重排以重启动画
    axisSwap.classList.add("c3d-swap-anim");
    render();
  });
  capRange.addEventListener("input", function () {
    capVal.textContent = capRange.value; render();
  });
  zoomRange.addEventListener("input", function () {
    view.zoom = parseFloat(zoomRange.value);
    zoomVal.textContent = view.zoom.toFixed(2);
    render();
  });
  gridChk.addEventListener("change", render);
  if (smoothChk) smoothChk.addEventListener("change", function () {
    syncSmoothWarn(); render();
  });
  if (strokeRange) strokeRange.addEventListener("input", function () {
    strokeVal.textContent = parseFloat(strokeRange.value).toFixed(1);
    render();
  });
  $("c3d_reset").addEventListener("click", function () {
    view.az = -0.68; view.el = 0.52; view.zoom = 1;
    zoomRange.value = 1; zoomVal.textContent = "1.00";
    render();
  });
  $("c3d_refresh").addEventListener("click", function () {
    if (loadData(true)) { render(); } else { render(); }
  });

  /* ---------------- 导出 ---------------- */
  function stamp() {
    var d = new Date(), p = function (n) { return String(n).padStart(2, "0"); };
    return "" + d.getFullYear() + p(d.getMonth() + 1) + p(d.getDate()) + "_" +
      p(d.getHours()) + p(d.getMinutes());
  }
  function downloadBlob(filename, mime, text) {
    var blob = new Blob([text], { type: mime });
    triggerDownload(filename, URL.createObjectURL(blob));
  }
  function triggerDownload(filename, url) {
    var a = document.createElement("a");
    a.href = url; a.download = filename;
    document.body.appendChild(a); a.click();
    setTimeout(function () { document.body.removeChild(a); }, 100);
  }
  function exportOpts() {
    // T4：平滑模式下所有位图/矢量输出强制带橙色标识
    var banner = currentType() === "surface3d" ? smoothBanner() : null;
    return { width: W, height: H, title: chartTitle(), labels: legendLabels(),
      banner: banner };
  }

  $("c3d_exp_svg").addEventListener("click", function () {
    if (!frame) return;
    var svg = C3D.frameToSvg(frame, exportOpts());
    downloadBlob("chart3d_" + currentType() + "_" + stamp() + ".svg", "image/svg+xml;charset=utf-8", svg);
    flashStatus(tr("exportDone", { f: "SVG" }));
  });

  // 可交互矢量 HTML：内联三套引擎源码 + 数据，输出单文件、可拖拽旋转/滚轮缩放
  $("c3d_exp_html").addEventListener("click", function () {
    if (!model || !frame) return;
    var btn = $("c3d_exp_html");
    btn.disabled = true;
    flashStatus(lang === "zh" ? "正在打包可交互 HTML…" : "Packing interactive HTML…");
    function assetUrl(rel) {
      return window.PBPAddon && window.PBPAddon.assetUrl
        ? window.PBPAddon.assetUrl(AID, rel) : rel;
    }
    function fetchText(rel) {
      return fetch(assetUrl(rel)).then(function (r) {
        if (!r.ok) throw new Error(rel + " HTTP " + r.status);
        return r.text();
      });
    }
    Promise.all([
      fetchText("ui/c3d_math.js"),
      fetchText("ui/c3d_canvas.js"),
      fetchText("ui/c3d_svg.js")
    ]).then(function (srcs) {
      var d = frame.dims || {};
      var axisLine;
      if (currentType() === "bar3d") axisLine = tr("axisBar", { cap: d.yCap });
      else if (currentType() === "surface3d") axisLine = axisSurfaceLine();
      else axisLine = tr("axisScatter");
      var payload = {
        title: chartTitle(),
        subtitle: tr("loaded", { n: model.students.length, k: model.skills.length,
          c: model.counts.cells }),
        type: currentType(),
        surfaceStudent: currentType() === "surface3d" ? studentSel.value : null,
        maxStudents: parseInt(capRange.value, 10) || 60,
        showGrid: gridChk.checked,
        labels: { z: "P" }, legend: legendLabels(),
        model: model, axisLine: axisLine,
        surfAxes: surfAxes(),
        smooth: isSmooth(),
        strokeWidth: strokeWidth(),
        lang: lang, width: W, height: H,
        generatedAt: new Date().toISOString()
      };
      var html = C3D.frameToInteractiveHtml(payload,
        { math: srcs[0], canvas: srcs[1], svg: srcs[2] });
      downloadBlob("chart3d_" + currentType() + "_interactive_" + stamp() + ".html",
        "text/html;charset=utf-8", html);
      flashStatus(tr("htmlDone"));
    }).catch(function (e) {
      flashStatus((lang === "zh" ? "打包失败：" : "Export failed: ") + e.message);
    }).then(function () { btn.disabled = false; });
  });
  $("c3d_exp_png").addEventListener("click", function () {
    if (!frame) return;
    try {
      var url = C3D.frameToPng(frame, exportOpts(), 2);
      triggerDownload("chart3d_" + currentType() + "_" + stamp() + ".png", url);
      flashStatus(tr("exportDone", { f: "PNG" }));
    } catch (e) {
      flashStatus((lang === "zh" ? "PNG 导出失败：" : "PNG export failed: ") + e.message);
    }
  });
  $("c3d_exp_json").addEventListener("click", function () {
    if (!model) return;
    var payload = {
      addon_id: AID, addon_version: "0.1.10",
      exported_at: new Date().toISOString(),
      chart_type: currentType(),
      surface_student: currentType() === "surface3d" ? studentSel.value : null,
      color_thresholds: { green_at: C3D.GREEN_AT, yellow_at: C3D.YELLOW_AT },
      students: model.students, skills: model.skills,
      mastery_matrix: model.matrix, score_matrix: model.score,
      color_bands: model.bands,
      traces: currentType() === "surface3d"
        ? (model.traces[studentSel.value] || {}) : model.traces
    };
    downloadBlob("chart3d_data_" + stamp() + ".json", "application/json;charset=utf-8",
      JSON.stringify(payload, null, 2));
    flashStatus(tr("exportDone", { f: "JSON" }));
  });

  function flashStatus(msg) {
    var old = statusBox.innerHTML;
    statusBox.innerHTML = '<span class="c3d-ok">' + msg + "</span>";
    setTimeout(function () { if (model) render(); }, 1600);
  }

  /* ---------------- 双语应用 ---------------- */
  function applyI18nLocal() {
    lang = detectLang();
    root.querySelectorAll("[data-c3d]").forEach(function (el) {
      var k = el.getAttribute("data-c3d");
      if (I18N[lang][k] !== undefined) el.textContent = I18N[lang][k];
    });
    root.querySelector(".addon-hint").textContent = tr("hint");
    typeSel.options[0].textContent = tr("t_scatter");
    typeSel.options[1].textContent = tr("t_bar");
    typeSel.options[2].textContent = tr("t_surface");
    fillAxisSelects();
    if (model) render();
  }

  /* ---------------- 后端元信息（best-effort，仅证明桥接） ---------------- */
  function probeBackend() {
    try {
      if (!window.PBPAddon || !window.PBPAddon.invoke) return;
      window.PBPAddon.invoke(AID, "get_version", []).then(function (r) {
        if (r && r.ok && r.result && r.result.engine) {
          var en = r.result.engine;
          // 仅在状态栏留一条轻量记录，不打断；真实渲染不依赖后端
          window.__c3dBackend = tr("backend", { engine: en, ver: r.result.version });
        }
      }).catch(function () { /* 桥接不可用时静默，面板仍可独立工作 */ });
    } catch (e) { /* 忽略 */ }
  }

  /* ---------------- 轮询（仅面板可见、数据变化时重绘） ---------------- */
  function tick() {
    if (dragging) return;
    var r = getHostResult();
    var sig = r ? signature(r) : "";
    if (sig && sig !== lastSig) { loadData(true); render(); }
    else if (!r && model) { model = null; lastSig = ""; render(); }
  }

  /* ---------------- 初始化（防重复绑定） ---------------- */
  function init() {
    lang = detectLang();
    fillAxisSelects();
    // 初始控件可见性
    var t = currentType();
    root.querySelectorAll(".c3d-only-surface").forEach(function (el) {
      el.classList.toggle("c3d-hide", t !== "surface3d");
    });
    root.querySelector(".c3d-only-bar").classList.toggle("c3d-hide", t !== "bar3d");
    capVal.textContent = capRange.value;
    zoomVal.textContent = view.zoom.toFixed(2);
    if (strokeVal) strokeVal.textContent = parseFloat(strokeRange.value).toFixed(1);
    syncSmoothWarn();
    loadData(true);
    applyI18nLocal();
    render();
    probeBackend();

    // 语言切换（先移除旧监听，避免重复注入堆叠）
    var langSel = document.getElementById("langSel");
    if (langSel) {
      if (window.__c3dLangHandler) langSel.removeEventListener("change", window.__c3dLangHandler);
      window.__c3dLangHandler = applyI18nLocal;
      langSel.addEventListener("change", applyI18nLocal);
    }
    if (window.__c3dTimer) clearInterval(window.__c3dTimer);
    window.__c3dTimer = setInterval(tick, 1500);
  }
  init();
})();
