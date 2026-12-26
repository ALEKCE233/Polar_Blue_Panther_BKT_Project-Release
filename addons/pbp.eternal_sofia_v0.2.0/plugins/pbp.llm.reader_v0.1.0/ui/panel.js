/* 阅读器子面板 */
(function () {
  "use strict";
  var root = document.querySelector("#esPluginBody [data-plugin-root]");
  if (!root) return;
  var HOST = root.dataset.host, PID = root.dataset.plugin;
  var lastParsed = null;
  function $ (id) { return root.querySelector("#" + id); }
  function invoke(method, args) {
    return window.PBPAddon.invoke(HOST, method, args || [], {}, PID).then(function (r) {
      if (!r) throw new Error("no response");
      if (!r.ok) throw new Error(r.error || "request failed");
      return r.result;
    });
  }
  function download(blob, name) {
    var url = URL.createObjectURL(blob), a = document.createElement("a");
    a.href = url; a.download = name; document.body.appendChild(a); a.click();
    setTimeout(function () { URL.revokeObjectURL(url); a.remove(); }, 1000);
  }
  $("rdParse").addEventListener("click", function () {
    var inp = $("rdFile");
    if (!inp.files || !inp.files[0]) { $("rdOut").textContent = "请先选择文件。"; return; }
    var f = inp.files[0], fr = new FileReader();
    fr.onload = function () {
      var b64 = String(fr.result).split(",")[1] || "";
      $("rdOut").textContent = "解析中（首次可能在便携 Python 中初始化）……";
      invoke("read_file_b64", [f.name, b64, null]).then(function (r) {
        if (!r.ok) { $("rdOut").textContent = "解析失败：" + (r.error || "?"); return; }
        lastParsed = r;
        var lines = ["格式：" + r.format, r.summary || ""];
        if (r.students) lines.push("学生：" + r.students.join("、"));
        if (r.items) lines.push("知识点：" + r.items.join("、"));
        if (r.knowledge_items) lines.push("知识点候选：" + r.knowledge_items.join("、"));
        if (r.sheets) lines.push("工作表：" + r.sheets.map(function (x) { return x.name; }).join("、"));
        if (r.slides) lines.push("页数：" + r.slides);
        $("rdOut").textContent = lines.join("\n");
      }).catch(function (e) { $("rdOut").textContent = "解析异常：" + e.message; });
    };
    fr.readAsDataURL(f);
  });
  $("rdJson").addEventListener("click", function () {
    if (!lastParsed) { $("rdOut").textContent = "暂无解析结果。"; return; }
    download(new Blob([JSON.stringify(lastParsed, null, 2)], { type: "application/json" }), "parsed_bkt_data.json");
  });
})();
