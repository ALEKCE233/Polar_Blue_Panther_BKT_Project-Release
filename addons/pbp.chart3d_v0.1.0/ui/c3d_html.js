/* =====================================================================
 * c3d_html.js —— 可交互矢量 HTML 导出器（拖拽旋转 / 滚轮缩放 / 悬停取数）
 * ---------------------------------------------------------------------
 * 输出一个【完全离线、单文件】的 HTML：
 *   - 内联 c3d_math / c3d_canvas / c3d_svg 三套零依赖引擎源码；
 *   - 内联归一化后的模型数据（纯 JSON，无内核代码）；
 *   - 页面里的图形全部由真矢量 <polygon>/<line>/<circle>/<text> 构成，
 *     支持鼠标/触摸拖拽旋转、滚轮缩放、重置、悬停取数、另存当前视角 SVG。
 * 不依赖任何网络与第三方库，可直接双击用浏览器打开。
 *
 * 用法：C3D.frameToInteractiveHtml(payload, sources)
 *   payload: { title, subtitle, type, surfaceStudent, maxStudents,
 *              showGrid, labels, legend, model, axisLine, lang,
 *              width, height, generatedAt }
 *   sources: { math: c3d_math.js 源码, canvas: c3d_canvas.js 源码,
 *              svg: c3d_svg.js 源码 }
 * ===================================================================== */
(function (global) {
  "use strict";
  var C3D = global.C3D;

  function esc(s) {
    return String(s == null ? "" : s).replace(/&/g, "&amp;").replace(/</g, "&lt;")
      .replace(/>/g, "&gt;");
  }

  C3D.frameToInteractiveHtml = function (payload, sources) {
    payload = payload || {};
    var W = payload.width || 720, H = payload.height || 460;
    var dataJson = JSON.stringify(payload).replace(/</g, "\\u003c");

    var bootstrap = [
      "(function(){",
      "  'use strict';",
      "  var P = window.__C3D_PAYLOAD__, C3D = window.C3D;",
      "  var W = P.width || 720, H = P.height || 460;",
      "  var stage = document.getElementById('stage');",
      "  var tip = document.getElementById('tip');",
      "  var zoomLbl = document.getElementById('zoomLbl');",
      "  var titleEl = document.getElementById('titleEl');",
      "  var subEl = document.getElementById('subEl');",
      "  titleEl.textContent = P.title || 'Chart3D';",
      "  subEl.textContent = (P.subtitle || '') + (P.axisLine ? '　·　' + P.axisLine : '');",
      "  var view = { az: -0.68, el: 0.52, zoom: 1.0 };",
      "  var frame = null, dragging = false, lastX = 0, lastY = 0;",
      "  function clamp(v, lo, hi){ return Math.max(lo, Math.min(hi, v)); }",
      "  function frameOpts(){ return { width: W, height: H, az: view.az, el: view.el,",
      "    zoom: view.zoom, showGrid: P.showGrid !== false,",
      "    maxStudents: P.maxStudents || 60, surfaceStudent: P.surfaceStudent,",
      "    surfAxes: P.surfAxes,",
      "    smooth: P.smooth,",
      "    strokeWidth: P.strokeWidth,",
      "    labels: { z: 'P' } }; }",
      "  function draw(){",
      "    frame = C3D.buildFrame(P.model, P.type, frameOpts());",
      "    stage.innerHTML = C3D.frameToSvg(frame, { width: W, height: H,",
      "      title: null, labels: P.legend,",
      "      banner: (P.type==='surface3d' && P.smooth)",
      "        ? ((P.lang||'zh')==='en' ? '\\uD83D\\uDFE0 Visual smoothing, not raw observations'",
      "           : '\\uD83D\\uDFE0\\u542B\\u63D2\\u503C\\u5E73\\u6ED1\\uFF0C\\u975E\\u539F\\u59CB\\u89C2\\u6D4B\\u5206\\u5E03') : null });",
      "    var svg = stage.querySelector('svg');",
      "    if (svg){ svg.setAttribute('preserveAspectRatio','xMidYMid meet');",
      "      svg.setAttribute('width','100%'); svg.setAttribute('height','auto');",
      "      svg.style.display='block'; svg.style.touchAction='none'; }",
      "    zoomLbl.textContent = (view.zoom*100).toFixed(0) + '%';",
      "  }",
      "  function pos(e){ var r = stage.getBoundingClientRect();",
      "    var pt = (e.touches && e.touches[0]) ? e.touches[0] : e;",
      "    return { x: (pt.clientX - r.left) * W / r.width, y: (pt.clientY - r.top) * H / r.height,",
      "             cx: pt.clientX - r.left, cy: pt.clientY - r.top }; }",
      "  stage.addEventListener('pointerdown', function(e){",
      "    dragging = true; lastX = e.clientX; lastY = e.clientY;",
      "    stage.setPointerCapture && stage.setPointerCapture(e.pointerId);",
      "    stage.style.cursor = 'grabbing'; });",
      "  stage.addEventListener('pointermove', function(e){",
      "    if (dragging){ var dx = e.clientX - lastX, dy = e.clientY - lastY;",
      "      lastX = e.clientX; lastY = e.clientY;",
      "      view.az += dx * 0.008; view.el = clamp(view.el + dy * 0.008, -0.05, 1.35);",
      "      draw(); tip.style.display = 'none';",
      "    } else if (frame){ var p = pos(e), h = C3D.hitAt(frame, p.x, p.y, 12);",
      "      if (h){ var px = (Math.round(h.value*1000)/1000);",
      "        var lang = (P.lang || 'zh');",
      "        tip.innerHTML = (lang==='en'",
      "          ? 'Student: <b>'+esc(h.student)+'</b><br>Skill: <b>'+esc(h.skill)+'</b>'+(h.kind==='surface'&&h.step?'<br>Step: <b>'+esc(h.step)+'</b>':'')+'<br>P = <b>'+px+'</b>'",
      "          : '学生：<b>'+esc(h.student)+'</b><br>知识点：<b>'+esc(h.skill)+'</b>'+(h.kind==='surface'&&h.step?'<br>时间步：<b>'+esc(h.step)+'</b>':'')+'<br>掌握概率 P = <b>'+px+'</b>');",
      "        tip.style.display = 'block';",
      "        var rr = stage.getBoundingClientRect();",
      "        tip.style.left = Math.min(p.cx + 14, rr.width - 160) + 'px';",
      "        tip.style.top = Math.min(p.cy + 14, rr.height - 70) + 'px';",
      "      } else { tip.style.display = 'none'; } }",
      "  });",
      "  window.addEventListener('pointerup', function(){ dragging = false; stage.style.cursor='grab'; });",
      "  stage.addEventListener('pointerleave', function(){ dragging = false; tip.style.display='none'; });",
      "  stage.addEventListener('wheel', function(e){ e.preventDefault();",
      "    view.zoom = clamp(view.zoom * (e.deltaY < 0 ? 1.08 : 0.92), 0.5, 2.2); draw();",
      "  }, { passive: false });",
      "  document.getElementById('btnReset').addEventListener('click', function(){",
      "    view = { az: -0.68, el: 0.52, zoom: 1.0 }; draw(); });",
      "  document.getElementById('btnIn').addEventListener('click', function(){",
      "    view.zoom = clamp(view.zoom * 1.12, 0.5, 2.2); draw(); });",
      "  document.getElementById('btnOut').addEventListener('click', function(){",
      "    view.zoom = clamp(view.zoom / 1.12, 0.5, 2.2); draw(); });",
      "  document.getElementById('btnSvg').addEventListener('click', function(){",
      "    var svg = stage.querySelector('svg'); if(!svg) return;",
      "    var s = new XMLSerializer().serializeToString(svg);",
      "    var blob = new Blob(['<?xml version=\"1.0\" encoding=\"UTF-8\"?>\\n' + s],",
      "      { type: 'image/svg+xml;charset=utf-8' });",
      "    var url = URL.createObjectURL(blob), a = document.createElement('a');",
      "    a.href = url; a.download = 'chart3d_' + P.type + '.svg';",
      "    document.body.appendChild(a); a.click();",
      "    setTimeout(function(){ URL.revokeObjectURL(url); a.remove(); }, 300);",
      "  });",
      "  function esc(s){ return String(s==null?'':s).replace(/&/g,'&amp;').replace(/</g,'&lt;'); }",
      "  stage.style.cursor = 'grab';",
      "  draw();",
      "})();"
    ].join("\n");

    return [
      "<!DOCTYPE html>",
      '<html lang="' + (payload.lang === "en" ? "en" : "zh-CN") + '">',
      "<head>",
      '<meta charset="UTF-8">',
      '<meta name="viewport" content="width=device-width, initial-scale=1.0">',
      "<title>" + esc(payload.title) + " · PBP Chart3D</title>",
      "<style>",
      "  *{box-sizing:border-box;} body{margin:0;font-family:'Segoe UI','Microsoft YaHei',sans-serif;",
      "    background:#eef1f5;color:#263238;}",
      "  .wrap{max-width:1080px;margin:0 auto;padding:14px 16px 26px;}",
      "  h1{font-size:18px;margin:2px 0;} .sub{font-size:12px;color:#607d8b;margin-bottom:10px;}",
      "  .bar{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-bottom:8px;}",
      "  button{height:34px;padding:0 12px;border:1px solid #b0bec5;border-radius:7px;background:#fff;",
      "    cursor:pointer;font-size:12.5px;color:#263238;} button:hover{background:#eef3f8;}",
      "  #zoomLbl{font-size:12px;color:#455a64;min-width:42px;display:inline-block;text-align:center;}",
      "  .card{background:#fff;border:1px solid #d7dee3;border-radius:10px;padding:8px;position:relative;}",
      "  #stage{width:100%;overflow:hidden;} #stage svg{width:100%;height:auto;display:block;}",
      "  #tip{position:absolute;display:none;pointer-events:none;z-index:5;background:rgba(25,34,43,.92);",
      "    color:#fff;font-size:11.5px;line-height:1.45;padding:6px 9px;border-radius:6px;max-width:240px;white-space:nowrap;}",
      "  .hint{font-size:11.5px;color:#78909c;margin-top:8px;line-height:1.6;}",
      "  .foot{font-size:11px;color:#90a4ae;margin-top:10px;}",
      "</style></head>",
      "<body><div class=\"wrap\">",
      '  <h1 id="titleEl"></h1><div class="sub" id="subEl"></div>',
      '  <div class="bar">',
      '    <button id="btnReset">↺ 重置视角 Reset</button>',
      '    <button id="btnOut">－</button><span id="zoomLbl">100%</span><button id="btnIn">＋</button>',
      '    <button id="btnSvg">⤓ 另存当前视角 SVG</button>',
      "  </div>",
      '  <div class="card"><div id="stage"></div><div id="tip"></div></div>',
      '  <div class="hint">🖱️ 拖拽旋转 · 滚轮缩放 · 悬停查看数值（Drag to rotate · wheel to zoom · hover for values）。',
      ' 图形为真矢量 SVG，可无损放大；本页面完全离线，无任何外部依赖。</div>',
      '  <div class="foot">PBP-BKT Chart3D 可交互矢量图 · 生成于 ' + esc(payload.generatedAt || "") +
        " · 颜色档位 P≥0.80 掌握 / 0.40–0.80 / P&lt;0.40 未掌握" +
        (payload.smooth ? " · 🟠含插值平滑，非原始观测分布" : "") + "</div>",
      "</div>",
      "<script>window.__C3D_PAYLOAD__=" + dataJson + ";</script>",
      "<script>\n" + (sources.math || "") + "\n</script>",
      "<script>\n" + (sources.canvas || "") + "\n</script>",
      "<script>\n" + (sources.svg || "") + "\n</script>",
      "<script>\n" + bootstrap + "\n</script>",
      "</body></html>"
    ].join("\n");
  };
})(typeof window !== "undefined" ? window : globalThis);
