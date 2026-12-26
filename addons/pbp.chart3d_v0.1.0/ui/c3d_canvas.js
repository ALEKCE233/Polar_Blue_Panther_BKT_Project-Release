/* =====================================================================
 * c3d_canvas.js —— Canvas2D 渲染器（屏幕交互 + PNG 导出）
 * ---------------------------------------------------------------------
 * 消费 c3d_math 产出的「与渲染器无关」的图元帧，绘制到 Canvas2D。
 * 不依赖任何第三方库。PNG 导出直接 canvas.toDataURL，为真实位图。
 *
 * 渲染管线：基于业务规则的优先级画家算法（无逐像素 Z-Buffer）。
 * 每个图元带 priority，绘制前按 priority 从小到大稳定排序，
 * 后画者直接覆盖。层级带：
 *   底板 -2000；轴/网格/刻度 -1500 带；数据多边形 100~360 带；
 *   数据点圆/标签 1000 带；标题/徽章/图例为屏幕覆盖层最后绘制。
 * ===================================================================== */
(function (global) {
  "use strict";
  var C3D = global.C3D;

  /* ---------- 直接覆盖绘制（无深度测试） ---------- */
  function drawPolygon(ctx, it) {
    if (!it.pts || it.pts.length < 2) return;
    ctx.beginPath();
    ctx.moveTo(it.pts[0][0], it.pts[0][1]);
    for (var i = 1; i < it.pts.length; i++) ctx.lineTo(it.pts[i][0], it.pts[i][1]);
    ctx.closePath();
    if (it.fill) { ctx.fillStyle = it.fill; ctx.fill(); }
    if (it.stroke) {
      ctx.lineWidth = it.width || 1;
      ctx.strokeStyle = it.stroke;
      ctx.stroke();
    }
  }

  function drawLine(ctx, it) {
    ctx.beginPath();
    ctx.moveTo(it.x1, it.y1);
    ctx.lineTo(it.x2, it.y2);
    ctx.lineWidth = it.width || 1;
    ctx.strokeStyle = it.stroke;
    ctx.stroke();
  }

  function drawText(ctx, it) {
    ctx.font = (it.weight || "normal") + " " + (it.size || 11) +
      "px 'Segoe UI', 'Microsoft YaHei', sans-serif";
    ctx.fillStyle = it.fill;
    ctx.textAlign = it.anchor === "end" ? "right"
      : (it.anchor === "start" ? "left" : "center");
    ctx.textBaseline = "middle";
    ctx.fillText(it.text, it.x, it.y);
  }

  function drawCircle(ctx, it) {
    ctx.beginPath();
    ctx.arc(it.x, it.y, it.r, 0, Math.PI * 2);
    if (it.opacity != null) ctx.globalAlpha = it.opacity;
    ctx.fillStyle = it.fill;
    ctx.fill();
    if (it.stroke) {
      ctx.lineWidth = it.strokeWidth || 0.7;
      ctx.strokeStyle = it.stroke;
      ctx.stroke();
    }
    ctx.globalAlpha = 1;
  }

  function drawItem(ctx, it) {
    if (it.kind === "polygon") drawPolygon(ctx, it);
    else if (it.kind === "line") drawLine(ctx, it);
    else if (it.kind === "circle") drawCircle(ctx, it);
    else if (it.kind === "text") drawText(ctx, it);
  }

  /* ---------- 业务优先级排序键 ----------
   * 多边形使用 c3d_math 挂载的 priority（底板/踏面/踢面/柱面/平滑面）；
   * 数据点圆固定 1000 带，始终在所有数据面之上（业务标记可见）；
   * 轴线/网格/刻度文字固定 -1500 带，整体作背景；
   * depth∈约[-0.71,0.71]，×10 仅在同一层级带内做由远及近决胜。 */
  function sortKey(it) {
    var dep = (it.depth || 0) * 10;
    if (it.kind === "polygon") {
      return typeof it.priority === "number" ? it.priority : dep;
    }
    if (it.kind === "circle") return 1000 + dep;
    return -1500 + dep; // line / text（坐标轴、网格、刻度）
  }

  /* 图例（右上角） */
  function drawLegend(ctx, W, labels) {
    var items = [
      { c: C3D.COLOR.green.hex, t: labels.green },
      { c: C3D.COLOR.yellow.hex, t: labels.yellow },
      { c: C3D.COLOR.red.hex, t: labels.red }
    ];
    ctx.font = "11px 'Segoe UI','Microsoft YaHei',sans-serif";
    var pad = 8, lh = 18, box = 12, w = 0;
    items.forEach(function (it) {
      w = Math.max(w, ctx.measureText(it.t).width);
    });
    var bw = w + box + pad * 3, bh = items.length * lh + pad * 1.4;
    var x = W - bw - 10, y = 10;
    ctx.fillStyle = "rgba(255,255,255,0.82)";
    ctx.strokeStyle = "rgba(0,0,0,0.12)";
    ctx.lineWidth = 1;
    roundRect(ctx, x, y, bw, bh, 6);
    ctx.fill(); ctx.stroke();
    items.forEach(function (it, i) {
      var yy = y + pad + i * lh + 2;
      ctx.fillStyle = it.c;
      ctx.fillRect(x + pad, yy - 9, box, box);
      ctx.strokeStyle = "rgba(0,0,0,0.2)";
      ctx.strokeRect(x + pad, yy - 9, box, box);
      ctx.fillStyle = "#37474f";
      ctx.textAlign = "left";
      ctx.textBaseline = "middle";
      ctx.fillText(it.t, x + pad + box + 6, yy - 3);
    });
  }

  function roundRect(ctx, x, y, w, h, r) {
    ctx.beginPath();
    ctx.moveTo(x + r, y);
    ctx.arcTo(x + w, y, x + w, y + h, r);
    ctx.arcTo(x + w, y + h, x, y + h, r);
    ctx.arcTo(x, y + h, x, y, r);
    ctx.arcTo(x, y, x + w, y, r);
    ctx.closePath();
  }

  /* 主绘制：把帧画到给定 ctx（CSS 像素坐标系；外层负责 devicePixelRatio） */
  C3D.drawFrame = function (ctx, frame, opts) {
    opts = opts || {};
    var W = opts.width, H = opts.height;
    ctx.clearRect(0, 0, W, H);
    if (opts.background) {
      ctx.fillStyle = opts.background;
      ctx.fillRect(0, 0, W, H);
    }
    /* 合并 axes+data，打稳定序号后按业务 priority 升序直接覆盖绘制。
     * 决胜顺序：priority → 相机深度(远→近) → 生成序号(稳定)。 */
    var all = (frame.axes || []).concat(frame.data || []);
    for (var k = 0; k < all.length; k++) all[k].__ord = k;
    all.sort(function (a, b) {
      var dk = sortKey(a) - sortKey(b);
      if (dk !== 0) return dk;
      var dd = (a.depth || 0) - (b.depth || 0);
      if (dd !== 0) return dd;
      return a.__ord - b.__ord;
    });
    for (var i = 0; i < all.length; i++) drawItem(ctx, all[i]);

    if (opts.title) {
      ctx.font = "bold 14px 'Segoe UI','Microsoft YaHei',sans-serif";
      ctx.fillStyle = "#263238";
      ctx.textAlign = "left";
      ctx.textBaseline = "top";
      ctx.fillText(opts.title, 12, 10);
    }
    // T4：平滑模式强制橙色标识（输出与实时视图均显示）
    if (opts.banner) {
      ctx.font = "bold 12px 'Segoe UI','Microsoft YaHei',sans-serif";
      var bw2 = ctx.measureText(opts.banner).width + 16;
      var bx2 = 10, by2 = H - 26, bh2 = 20;
      ctx.fillStyle = "rgba(255,243,224,0.92)";
      ctx.strokeStyle = "#e65100";
      ctx.lineWidth = 1;
      roundRect(ctx, bx2, by2, bw2, bh2, 5);
      ctx.fill(); ctx.stroke();
      ctx.fillStyle = "#e65100";
      ctx.textAlign = "left";
      ctx.textBaseline = "middle";
      ctx.fillText(opts.banner, bx2 + 8, by2 + bh2 / 2 + 0.5);
    }
    if (opts.legend !== false && opts.labels) drawLegend(ctx, W, opts.labels);
  };

  /* 屏幕渲染（处理 DPR） */
  C3D.renderCanvas = function (canvas, frame, opts) {
    opts = opts || {};
    var W = opts.width, H = opts.height;
    var dpr = opts.dpr || (global.devicePixelRatio || 1);
    canvas.width = Math.round(W * dpr);
    canvas.height = Math.round(H * dpr);
    canvas.style.width = W + "px";
    canvas.style.height = H + "px";
    var ctx = canvas.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    C3D.drawFrame(ctx, frame, { width: W, height: H, title: opts.title,
      labels: opts.labels, legend: opts.legend, background: opts.background,
      banner: opts.banner });
  };

  /* 离屏高清渲染 → PNG dataURL */
  C3D.frameToPng = function (frame, opts, scale) {
    scale = scale || 2;
    var W = opts.width, H = opts.height;
    var cv = document.createElement("canvas");
    cv.width = W * scale; cv.height = H * scale;
    var ctx = cv.getContext("2d");
    ctx.setTransform(scale, 0, 0, scale, 0, 0);
    ctx.fillStyle = "#ffffff";
    ctx.fillRect(0, 0, W, H);
    C3D.drawFrame(ctx, frame, { width: W, height: H, title: opts.title,
      labels: opts.labels, legend: opts.legend, background: "#ffffff",
      banner: opts.banner });
    return cv.toDataURL("image/png");
  };

  /* 命中测试：返回最近的命中点（容差 px） */
  C3D.hitAt = function (frame, mx, my, tol) {
    tol = tol || 11;
    var best = null, bestD = tol;
    (frame.hits || []).forEach(function (h) {
      var d = Math.hypot(h.sx - mx, h.sy - my);
      if (d <= bestD) { bestD = d; best = h; }
    });
    return best;
  };
})(typeof window !== "undefined" ? window : globalThis);
