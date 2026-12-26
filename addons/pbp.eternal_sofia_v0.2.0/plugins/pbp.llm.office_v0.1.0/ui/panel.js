/* 办公导出子面板 */
(function () {
  "use strict";
  var root = document.querySelector("#esPluginBody [data-plugin-root]");
  if (!root) return;
  var HOST = root.dataset.host, PID = root.dataset.plugin;
  function $ (id) { return root.querySelector("#" + id); }
  function invoke(method, args, plugin) {
    return window.PBPAddon.invoke(HOST, method, args || [], {}, plugin || null).then(function (r) {
      if (!r) throw new Error("no response");
      if (!r.ok) throw new Error(r.error || "request failed");
      return r.result;
    });
  }
  function latestResult() {
    try {
      if (window.state && window.state.lastResult) return window.state.lastResult;
      if (typeof state !== "undefined" && state.lastResult) return state.lastResult;
    } catch (e) {}
    return null;
  }
  function b64ToBlob(b64, type) {
    var bin = atob(b64), u8 = new Uint8Array(bin.length);
    for (var i = 0; i < bin.length; i++) u8[i] = bin.charCodeAt(i);
    return new Blob([u8], { type: type });
  }
  function download(blob, name) {
    var url = URL.createObjectURL(blob), a = document.createElement("a");
    a.href = url; a.download = name; document.body.appendChild(a); a.click();
    setTimeout(function () { URL.revokeObjectURL(url); a.remove(); }, 1000);
  }
  $("ofGen").addEventListener("click", function () {
    var res = latestResult();
    if (!res) { $("ofSt").textContent = "请先在主界面完成一轮 BKT 计算。"; return; }
    var fmt = $("ofFmt").value, name = $("ofName").value.trim(), withAI = $("ofAI").checked;
    $("ofSt").textContent = "生成中……";
    function doWrite(analysis) {
      invoke("write_file", [res, fmt, name || null, analysis, true], PID).then(function (r) {
        if (!r.ok) { $("ofSt").textContent = "生成失败：" + (r.error || "?"); return; }
        download(b64ToBlob(r.b64, r.media_type), r.filename);
        $("ofSt").textContent = "已生成：" + r.filename;
      }).catch(function (e) { $("ofSt").textContent = "生成异常：" + e.message; });
    }
    if (withAI) {
      invoke("analyze", [res, "class", null, null, true], null).then(function (a) {
        doWrite(a.final_text);
      }).catch(function () { doWrite(null); });
    } else { doWrite(null); }
  });
})();
