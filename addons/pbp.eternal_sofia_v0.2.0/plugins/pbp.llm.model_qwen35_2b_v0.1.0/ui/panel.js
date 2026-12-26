/* 模型子面板（两个模型插件共用同一套逻辑，plugin id 取自 dataset.plugin）。 */
(function () {
  "use strict";
  var root = document.querySelector("#esPluginBody [data-plugin-root]");
  if (!root) return;
  var HOST = root.dataset.host, PID = root.dataset.plugin;
  function $ (id) { return root.querySelector("#" + id); }
  function esc(x) { return String(x == null ? "" : x).replace(/[&<>"']/g, function (c) {
    return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }
  function invoke(method, args, plugin) {
    return window.PBPAddon.invoke(HOST, method, args || [], {}, plugin || null)
      .then(function (r) {
        if (!r) throw new Error("no response");
        if (!r.ok) throw new Error(r.error || "request failed");
        return r.result;
      });
  }
  function render() {
    invoke("get_status").then(function (s) {
      var m = null;
      (s.models || []).forEach(function (x) { if (x.plugin_id === PID) m = x; });
      if (!m) { $("mpKv").innerHTML = "<b>状态</b><span>未找到该模型插件注册信息</span>"; return; }
      $("mpName").textContent = m.display_name || m.plugin_id;
      $("mpEn").textContent = m.display_name_en || "";
      var ftag = m.found ? '<span class="tag ok">GGUF 已就位</span>'
                         : '<span class="tag miss">GGUF 未放置</span>';
      var ctag = m.current ? '<span class="tag cur">当前加载</span>' : "";
      $("mpKv").innerHTML =
        "<b>GGUF</b><span>" + esc(m.gguf_filename) + " " + ftag + ctag + "</span>" +
        "<b>架构</b><span>" + esc(m.architecture) + "（native ctx " + esc(m.native_context) + "）</span>" +
        "<b>运行上下文</b><span>" + esc(m.context_length) + " 上下文 token</span>" +
        "<b>线程</b><span>" + esc(m.n_threads) + "；no_mtp=" + (m.no_mtp ? "true" : "false") + "</span>" +
        "<b>量化体积</b><span>" + esc(m.gguf_size_mb) + " MB</span>" +
        "<b>推荐内存</b><span>" + esc(m.recommended_memory_gb) + " GB</span>" +
        "<b>服务</b><span>" + (s.server && s.server.running ? "运行中 " + esc(s.server.mode) : "未运行") + "</span>";
      $("mpPath").textContent = m.found ? ("路径：" + m.resolved_path) : "请将 GGUF 放入 models/ 或模组父目录（见 README）。";
    }).catch(function (e) { $("mpSt").textContent = "状态读取失败：" + e.message; });
  }
  $("mpLoad").addEventListener("click", function () {
    $("mpSt").textContent = "加载中，首次可能需要数十秒……";
    $("mpLoad").disabled = true;
    invoke("load_model", [PID]).then(function (r) {
      $("mpLoad").disabled = false;
      $("mpSt").textContent = r.ok ? "模型已加载：" + (r.model || PID) : ("加载失败：" + r.error);
      render();
    }).catch(function (e) { $("mpLoad").disabled = false; $("mpSt").textContent = "加载失败：" + e.message; });
  });
  $("mpRefresh").addEventListener("click", render);
  render();
})();
