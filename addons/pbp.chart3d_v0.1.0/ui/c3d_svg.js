/* =====================================================================
 * c3d_svg.js —— 真矢量 SVG 导出器（与 Canvas 视图共用同一帧坐标）
 * ---------------------------------------------------------------------
 * 输出由 <polygon>/<line>/<circle>/<text> 组成的真矢量 SVG，
 * 不是「SVG 内嵌位图」，适合论文插图、无损放大。
 * ===================================================================== */
(function (global) {
  "use strict";
  var C3D = global.C3D;

  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;")
      .replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }
  function f(n) { return (Math.round(n * 100) / 100).toString(); }

  function itemToSvg(it) {
    if (it.kind === "polygon" && it.pts && it.pts.length >= 2) {
      var pts = it.pts.map(function (p) { return f(p[0]) + "," + f(p[1]); }).join(" ");
      return '<polygon points="' + pts + '"' +
        (it.fill ? ' fill="' + it.fill + '"' : ' fill="none"') +
        ' stroke="' + (it.stroke || "none") + '" stroke-width="' + f(it.width || 0.5) +
        '" stroke-linejoin="round"/>';
    }
    if (it.kind === "line") {
      return '<line x1="' + f(it.x1) + '" y1="' + f(it.y1) +
        '" x2="' + f(it.x2) + '" y2="' + f(it.y2) +
        '" stroke="' + it.stroke + '" stroke-width="' + f(it.width || 1) +
        '" stroke-linecap="round"/>';
    }
    if (it.kind === "circle") {
      return '<circle cx="' + f(it.x) + '" cy="' + f(it.y) + '" r="' + f(it.r) +
        '" fill="' + it.fill + '"' +
        (it.opacity != null ? ' fill-opacity="' + f(it.opacity) + '"' : "") +
        (it.stroke ? ' stroke="' + it.stroke + '" stroke-width="' + f(it.strokeWidth || 0.7) + '"' : "") +
        "/>";
    }
    if (it.kind === "text") {
      var anchor = it.anchor === "end" ? "end" : (it.anchor === "start" ? "start" : "middle");
      return '<text x="' + f(it.x) + '" y="' + f(it.y) + '" font-size="' + f(it.size) +
        '" fill="' + it.fill + '" text-anchor="' + anchor +
        '" dominant-baseline="middle" font-weight="' + (it.weight || "normal") +
        '" font-family="Segoe UI, Microsoft YaHei, sans-serif">' + esc(it.text) + "</text>";
    }
    return "";
  }

  C3D.frameToSvg = function (frame, opts) {
    opts = opts || {};
    var W = opts.width, H = opts.height;
    var parts = [];
    parts.push('<?xml version="1.0" encoding="UTF-8" standalone="no"?>');
    parts.push('<svg xmlns="http://www.w3.org/2000/svg" version="1.1" ' +
      'width="' + W + '" height="' + H + '" viewBox="0 0 ' + W + " " + H + '">');
    parts.push('<rect x="0" y="0" width="' + W + '" height="' + H + '" fill="#ffffff"/>');
    if (opts.title) {
      parts.push('<text x="12" y="22" font-size="14" font-weight="bold" fill="#263238" ' +
        'font-family="Segoe UI, Microsoft YaHei, sans-serif">' + esc(opts.title) + "</text>");
    }
    var g = function (arr) {
      var out = [];
      arr.forEach(function (it) { var s = itemToSvg(it); if (s) out.push(s); });
      return out.join("\n");
    };
    /* T4：axes 与 data 合并后按深度排序，SVG 中后绘制的元素覆盖先绘制的，
     * 因此深度升序排列即可保证被遮挡的轴/标签被曲面覆盖。 */
    var all = (frame.axes || []).concat(frame.data || []);
    all.sort(function (a, b) { return (a.depth || 0) - (b.depth || 0); });
    parts.push(g(all));

    // 图例（右上）
    if (opts.labels) {
      var items = [
        { c: C3D.COLOR.green.hex, t: opts.labels.green },
        { c: C3D.COLOR.yellow.hex, t: opts.labels.yellow },
        { c: C3D.COLOR.red.hex, t: opts.labels.red }
      ];
      // 估算宽度
      var lh = 18, pad = 8, box = 12, bw = 132, bh = items.length * lh + pad * 1.4;
      var x = W - bw - 10, y = 10;
      parts.push('<rect x="' + x + '" y="' + y + '" width="' + bw + '" height="' + bh +
        '" rx="6" fill="rgba(255,255,255,0.92)" stroke="rgba(0,0,0,0.12)"/>');
      items.forEach(function (it, i) {
        var yy = y + pad + i * lh + 2;
        parts.push('<rect x="' + (x + pad) + '" y="' + (yy - 9) + '" width="' + box +
          '" height="' + box + '" fill="' + it.c + '" stroke="rgba(0,0,0,0.2)"/>');
        parts.push('<text x="' + (x + pad + box + 6) + '" y="' + (yy - 3) +
          '" font-size="11" fill="#37474f" dominant-baseline="middle" ' +
          'font-family="Segoe UI, Microsoft YaHei, sans-serif">' + esc(it.t) + "</text>");
      });
    }
    // T4：平滑模式强制橙色标识
    if (opts.banner) {
      var bW = Math.max(120, opts.banner.length * 12 + 18);
      parts.push('<rect x="10" y="' + (H - 26) + '" width="' + bW + '" height="20" rx="5" ' +
        'fill="rgba(255,243,224,0.94)" stroke="#e65100" stroke-width="1"/>');
      parts.push('<text x="18" y="' + (H - 16) + '" font-size="12" font-weight="bold" ' +
        'fill="#e65100" dominant-baseline="middle" ' +
        'font-family="Segoe UI, Microsoft YaHei, sans-serif">' + esc(opts.banner) + "</text>");
    }
    parts.push("</svg>");
    return parts.join("\n");
  };
})(typeof window !== "undefined" ? window : globalThis);
