/* OMR 子通道面板：打印卡生成 + 扫描识别三态分流 */
(function () {
  "use strict";
  var root = document.querySelector("#pawPluginBody [data-plugin-root]");
  if (!root) return;
  var HOST = root.dataset.host, PID = root.dataset.plugin;
  function $(id) { return root.querySelector("#" + id); }
  function out() { return $("omrOut"); }
  function invoke(method, args) {
    return window.PBPAddon.invoke(HOST, method, args || [], {}, PID).then(function (r) {
      if (!r || !r.ok) throw new Error((r && r.error) || "请求失败");
      return r.result;
    });
  }
  function fileB64(f) {
    return new Promise(function (res) {
      var fr = new FileReader();
      fr.onload = function () { var s = fr.result; res(s.indexOf(",") >= 0 ? s.split(",")[1] : s); };
      fr.readAsDataURL(f);
    });
  }
  function downloadB64(b64, mime, name) {
    try {
      var bin = atob(b64); var len = bin.length; var bytes = new Uint8Array(len);
      for (var i = 0; i < len; i++) bytes[i] = bin.charCodeAt(i);
      var blob = new Blob([bytes], { type: mime });
      var url = URL.createObjectURL(blob), a = document.createElement("a");
      a.href = url; a.download = name; document.body.appendChild(a); a.click();
      setTimeout(function () { URL.revokeObjectURL(url); a.remove(); }, 1200);
    } catch (e) {
      out().textContent = "下载失败：" + e.message;
    }
  }
  function safeName(s) { return String(s || "答题卡").replace(/[\\/:*?"<>|]/g, "_"); }

  /* ---------- 打印卡 ---------- */
  function renderPdf(roster, tag) {
    if (!window.PawStation || !window.PawStation.getProfile) { out().textContent = "采集台未就绪。"; return; }
    out().textContent = "正在渲染答题卡（" + roster.length + " 人）…";
    window.PawStation.getProfile().then(function (profile) {
      return invoke("render_sheet_pdf", [profile, roster]);
    }).then(function (r) {
      if (!r || !r.ok) { out().textContent = "渲染失败：" + (r && r.error); return; }
      downloadB64(r.data_b64, r.mime, "OMR_" + tag + "_" + (r.count || roster.length) + "sheets.pdf");
      out().textContent = "已生成 PDF（" + (r.count || roster.length) + " 名学生，多页）。";
    }).catch(function (e) { out().textContent = "渲染失败：" + e.message; });
  }
  $("omrPrintPdf").addEventListener("click", function () {
    var roster = (window.PawStation && window.PawStation.getRoster()) || [];
    if (!roster.length) { out().textContent = "名册为空：请先在采集台建立学生名册，再生成全员打印卡。"; return; }
    renderPdf(roster, "全员");
  });
  $("omrPrintBlank").addEventListener("click", function () {
    renderPdf([""], "空白样张");
  });

  /* ---------- 识别 ---------- */
  var last = null;
  function render() {
    if (!last) return;
    var o = out(), lines = [];
    lines.push("成功 " + last.success + " / 失败 " + last.failed + " / 共 " + last.total);
    (last.results || []).forEach(function (c, i) {
      var disp = (c.answers || []).filter(function (a) { return a.dispute_type !== "none"; })
        .map(function (a) { return a.item_id + "(" + a.dispute_type + ")"; });
      var tag = "• 卡" + (i + 1) + " 学号=" + (c.student_id || "未确认") +
        " 客观自动判=" + (c.auto_judged || []).length +
        " 争议=" + (c.dispute_queue || []).length +
        " 主观题块=" + (c.subjective_blocks || []).length;
      lines.push(tag);
      if (disp.length) lines.push("   黄标: " + disp.join(", "));
      if (c.match && c.match.matched === false) {
        lines.push("   ⚠ 身份/科目不匹配：" + (c.match.reasons || []).join("；"));
      }
    });
    (last.errors || []).forEach(function (e) { lines.push("✗ 图" + (e.index + 1) + ": " + e.error); });
    o.textContent = lines.join("\n");
  }
  $("omrRun").addEventListener("click", function () {
    var files = Array.prototype.slice.call($("omrFiles").files || []);
    if (!files.length) { out().textContent = "请先选择扫描图。"; return; }
    if (!window.PawStation || !window.PawStation.getProfile) { out().textContent = "采集台未就绪。"; return; }
    out().textContent = "正在读取模板并识别…";
    Promise.all(files.map(fileB64)).then(function (imgs) {
      return window.PawStation.getProfile().then(function (profile) {
        return invoke("recognize_batch", [profile, imgs]);
      });
    }).then(function (res) { last = res; render(); })
      .catch(function (e) { out().textContent = "识别失败：" + e.message; });
  });
  $("omrCollect").addEventListener("click", function () {
    if (!last || !window.PawStation) { out().textContent = "请先完成识别。"; return; }
    var rows = [];
    (last.results || []).forEach(function (c) {
      if (!c.student_id) return;
      (c.answers || []).forEach(function (a) {
        if (a.score === 0 || a.score === 1) {
          rows.push({ student_id: c.student_id, item_id: a.item_id, score: a.score,
            source: "omr", confidence: a.confidence, module_id: a.module_id || "" });
        }
      });
    });
    var n = window.PawStation.addRows(rows);
    out().textContent += "\n已汇入 " + rows.length + " 条客观题记录（采集台累计 " + n + "）。";
  });
  $("omrToGrading").addEventListener("click", function () {
    if (!last || !window.PawStation) { out().textContent = "请先完成识别。"; return; }
    var blocks = [];
    (last.results || []).forEach(function (c) {
      (c.subjective_blocks || []).forEach(function (b) {
        blocks.push(Object.assign({ student_id: c.student_id, page_no: c.page_no }, b));
      });
      (c.dispute_queue || []).forEach(function (d) {
        blocks.push({
          student_id: c.student_id, page_no: c.page_no,
          region_id: d.item_id || d.region_id, item_id: d.item_id,
          module_id: d.module_id || "", is_dispute: true,
          full_score: d.full_score,
          dispute_type: d.dispute_type, image_b64: d.image_b64, status: "pending"
        });
      });
    });
    var n = window.PawStation.pushGrading(blocks);
    out().textContent += "\n已转 " + blocks.length + " 个主观题/争议块到阅卷台（累计 " + n + "）。";
  });
})();
