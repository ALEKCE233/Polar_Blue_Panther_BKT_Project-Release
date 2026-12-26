/* 阅卷系统 Excel 子通道面板 */
(function () {
  "use strict";
  var root = document.querySelector("#pawPluginBody [data-plugin-root]");
  if (!root) return;
  var HOST = root.dataset.host, PID = root.dataset.plugin;
  function $(id) { return root.querySelector("#" + id); }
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
  $("venRun").addEventListener("click", function () {
    var f = ($("venFile").files || [])[0];
    if (!f) { $("venOut").textContent = "请先选择阅卷系统导出的 Excel/CSV。"; return; }
    var itemCols = $("venItems").value.split(/[,，\s]+/).filter(Boolean);
    var column_map = {
      auto_detect: true,
      student_id: $("venSid").value.trim() || null,
      name: null,
      items: itemCols
    };
    var score_rule = { type: $("venMode").value, full_score: 1, threshold_pct: +($("venTh").value || 60) };
    $("venOut").textContent = "正在解析…（依赖 pandas/openpyxl，需底座 Python）";
    fileB64(f).then(function (b64) {
      return invoke("parse_table", [b64, f.name, column_map, score_rule]);
    }).then(function (res) {
      if (!res.ok) { $("venOut").textContent = "解析失败：" + res.error; return; }
      var recs = (res.records || []).map(function (r) {
        return { student_id: r.student_id, item_id: r.item_id, score: r.score, source: "vendor_excel", confidence: r.confidence == null ? 1 : r.confidence };
      }).filter(function (r) { return r.score === 0 || r.score === 1; });
      var n = window.PawStation ? window.PawStation.addRows(recs) : 0;
      $("venInfo").textContent = "厂商:" + res.vendor + " 学生:" + res.total_students + " 记录:" + res.total_records;
      $("venOut").textContent = "已汇入 " + recs.length + " 条有效 0/1 记录（采集台累计 " + n + "）。";
    }).catch(function (e) { $("venOut").textContent = "失败：" + e.message; });
  });
})();
