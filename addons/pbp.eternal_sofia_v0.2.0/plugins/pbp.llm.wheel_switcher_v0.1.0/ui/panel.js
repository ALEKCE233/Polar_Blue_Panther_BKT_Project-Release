/* Wheel 自动交换器子面板（pbp.llm.wheel_switcher）。 */
(function () {
  "use strict";
  var root = document.querySelector("#esPluginBody [data-plugin-root]");
  if (!root) return;
  var HOST = root.dataset.host, PID = root.dataset.plugin;
  function $(id) { return root.querySelector("#" + id); }
  function esc(x) {
    return String(x == null ? "" : x).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  // 该插件所有方法都在自身命名空间：invoke 时带 pluginId=PID
  function invoke(method, args) {
    return window.PBPAddon.invoke(HOST, method, args || [], {}, PID)
      .then(function (r) {
        if (!r) throw new Error("no response");
        if (!r.ok) throw new Error(r.error || "request failed");
        return r.result;
      });
  }

  var models = [];
  function curModelId() {
    var v = $("wsModel").value;
    return v === "__text__" ? null : v;
  }
  function includeOffice() { return $("wsOffice").checked; }

  function setLog(text) {
    var box = $("wsLog");
    if (!text) { box.style.display = "none"; box.textContent = ""; return; }
    box.style.display = "block";
    box.textContent = text;
  }

  function loadTargets() {
    return invoke("list_targets").then(function (d) {
      models = d.models || [];
      var sel = $("wsModel");
      var html = '<option value="__text__">纯文本需求（不含视觉）</option>';
      models.forEach(function (m) {
        html += '<option value="' + esc(m.plugin_id) + '">' +
          esc(m.display_name || m.plugin_id) +
          (m.supports_vision ? "（视觉）" : "") +
          (m.current ? " · 当前" : "") + '</option>';
      });
      sel.innerHTML = html;
      // 默认选中当前模型
      for (var i = 0; i < models.length; i++) {
        if (models[i].current) { sel.value = models[i].plugin_id; break; }
      }
      $("wsEnv").innerHTML = "<b>生效环境：</b>" + esc(d.environment) +
        (d.portable ? "（官方便携 Python，wheel 解压进 work/pylibs）" : "") +
        '<div style="color:#6f86ab;margin-top:3px;">' + esc(d.note || "") + "</div>";
    });
  }

  function capTag(cap) {
    var map = { text: ["text", "推理"], vision: ["vision", "视觉"], office: ["office", "文档"] };
    var c = map[cap] || ["text", cap];
    return '<span class="cap ' + c[0] + '">' + c[1] + "</span>";
  }

  function renderMatrix(mx) {
    var tb = $("wsTbody");
    var html = "";
    (mx.rows || []).forEach(function (r) {
      var wTag = r.wheel_local
        ? '<span class="tag ok">有</span>'
        : '<span class="tag miss">缺</span>';
      var iTag = r.importable
        ? '<span class="tag ok">✅ 可导入</span>'
        : '<span class="tag miss">❌ 不可用</span>';
      html += "<tr>" +
        "<td>" + capTag(r.capability) + "</td>" +
        "<td><b>" + esc(r.name_zh) + "</b><br><span style='color:#6f86ab;'>" +
          esc(r.project) + " / " + esc(r.module) +
          (r.wheel_file ? "<br>" + esc(r.wheel_file) : "") + "</span></td>" +
        "<td>" + esc(r.purpose) + "</td>" +
        "<td>" + wTag + "</td>" +
        "<td>" + iTag + "</td>" +
        "</tr>";
    });
    tb.innerHTML = html;
    $("wsTable").style.display = "table";
    var miss = mx.missing_import || [];
    if (miss.length) {
      $("wsEnv").innerHTML += '<div style="color:#ff8787;margin-top:4px;">缺失依赖：' +
        esc(miss.join(", ")) + "，可点击「一键补齐」。</div>";
    } else {
      $("wsEnv").innerHTML += '<div style="color:#4ade80;margin-top:4px;">所选模型所需 wheel 全部可用。</div>';
    }
    if (mx.probe_error) {
      $("wsEnv").innerHTML += '<div style="color:#f0d060;margin-top:4px;">探测提示：' +
        esc(mx.probe_error) + "</div>";
    }
  }

  function check() {
    setLog("");
    $("wsEnv").textContent = "正在检测（llama_cpp 真实导入可能需要数秒～数十秒）…";
    $("wsTable").style.display = "none";
    return invoke("get_matrix", [curModelId(), includeOffice()]).then(function (mx) {
      $("wsEnv").innerHTML = "<b>生效环境：</b>" + esc(mx.environment) +
        (mx.portable ? "（官方便携 Python）" : "");
      renderMatrix(mx);
    });
  }

  function fill() {
    setLog("正在补齐：本地优先；缺失时按 官网 → 清华 → 阿里 顺序下载，可能需要数分钟…\n");
    var btns = root.querySelectorAll("button");
    btns.forEach(function (b) { b.disabled = true; });
    invoke("fill_missing", [curModelId(), includeOffice()]).then(function (res) {
      btns.forEach(function (b) { b.disabled = false; });
      var lines = (res.logs || []).map(function (l) {
        return "• [" + (l.action || "") + "] " + (l.project ? l.project + " — " : "") + (l.detail || "");
      });
      lines.push("");
      lines.push(res.ok ? "✅ 所选模型依赖已全部可用。" : "⚠️ 仍有依赖未就绪，见上表（可能需要联网或本机 pip）。");
      setLog(lines.join("\n"));
      // 用补齐后的矩阵重渲染
      if (res.after) {
        $("wsEnv").innerHTML = "<b>生效环境：</b>" + esc(res.after.environment) +
          (res.after.portable ? "（官方便携 Python）" : "");
        renderMatrix(res.after);
      }
    }).catch(function (e) {
      btns.forEach(function (b) { b.disabled = false; });
      setLog("补齐失败：" + e.message);
    });
  }

  $("wsCheck").addEventListener("click", check);
  $("wsFill").addEventListener("click", fill);

  // ---------------- GPU 变体 ----------------
  function tf(b) { return b ? '<span class="tag ok">有</span>' : '<span class="tag miss">缺</span>'; }
  function setVariantLog(text) {
    var box = $("wsVariantLog");
    if (!text) { box.style.display = "none"; box.textContent = ""; return; }
    box.style.display = "block"; box.textContent = text;
  }
  function renderVariant(st) {
    var tier = st.cpu_tier || {};
    var hw = st.gpu_hardware || {};
    var tierTxt = "AVX " + (tier.avx ? "✔" : "✘") +
                  " / AVX2 " + (tier.avx2 ? "✔" : "✘") +
                  " / AVX-512 " + (tier.avx512 ? "✔" : "✘");
    var hwLine = hw.available
      ? ("<b>GPU：</b>" + esc(hw.gpu_name || "") + "（CUDA " + esc(hw.cuda_version || "?") + "，驱动 " + esc(hw.driver_version || "?") + "）")
      : "<b>GPU：</b>未检测到 NVIDIA 显卡（GPU 变体不可用，自动走 CPU）";
    var capLine = st.gpu_capable
      ? '<span class="tag ok">✅ 当前环境 GPU 可用（枚举到 ' + esc(st.cuda_devices) + ' 个 CUDA 设备）</span>'
      : '<span class="tag miss">⚠️ 当前环境 GPU 不可用（仍可 CPU 推理）</span>';
    var html =
      "<div>" + hwLine + "</div>" +
      "<div style='margin-top:4px;'><b>CPU 指令集（运行时自动选择）：</b>" + esc(tierTxt) + "</div>" +
      "<table style='margin-top:6px;'><tbody>" +
      "<tr><td>纯 CPU 变体 wheel（llama " + esc(st.llama_version) + "，LLAMAFILE）</td><td>" + tf(st.cpu_wheel_present) +
        (st.cpu_wheel_file ? "<br><span style='color:#6f86ab;'>" + esc(st.cpu_wheel_file) + "</span>" : "") + "</td></tr>" +
      "<tr><td>CUDA12 变体 wheel（GPU offload）</td><td>" + tf(st.cuda_wheel_present) +
        (st.cuda_wheel_file ? "<br><span style='color:#6f86ab;'>" + esc(st.cuda_wheel_file) + "</span>" : "") + "</td></tr>" +
      "<tr><td>cuBLAS / cudart 运行库（redist）</td><td>" + tf(st.redist_ok) +
        (st.redist_missing && st.redist_missing.length ? "<br><span style='color:#ff8787;'>缺：" + esc(st.redist_missing.join(", ")) + "</span>" : "") + "</td></tr>" +
      "<tr><td>hybrid 组装（CUDA + AVX2 安全 CPU 后端）</td><td>" + tf(st.hybrid_staged) + "</td></tr>" +
      "<tr><td>实证 GPU 可用性（真实导入 + 枚举设备）</td><td>" + capLine + "</td></tr>" +
      "</tbody></table>" +
      (st.probe_error ? "<div style='color:#f0d060;margin-top:4px;'>探测提示：" + esc(st.probe_error) + "</div>" : "");
    $("wsVariant").innerHTML = html;
  }
  function checkVariant() {
    $("wsVariant").textContent = "正在检测 GPU 变体（含真实导入，可能需数十秒）…";
    return invoke("get_variant_status", []).then(renderVariant).catch(function (e) {
      $("wsVariant").textContent = "GPU 变体检测失败：" + e.message;
    });
  }
  function fillVariant() {
    setVariantLog("正在补齐 GPU 变体：缺 CPU/CUDA wheel 时从 GitHub 下载，缺 cuBLAS/cudart 时按 官网→清华→阿里 下载，可能需要数分钟～十几分钟…\n");
    var btns = root.querySelectorAll("button");
    btns.forEach(function (b) { b.disabled = true; });
    invoke("fill_gpu_variant", []).then(function (res) {
      btns.forEach(function (b) { b.disabled = false; });
      var lines = (res.logs || []).map(function (l) {
        return "• [" + (l.action || "") + "] " + (l.variant ? l.variant + " — " : "") + (l.detail || "");
      });
      lines.push("");
      lines.push(res.ok ? "✅ GPU 变体就绪，可在「② 模型切换」勾选 GPU 并重新加载模型。"
                       : "⚠️ GPU 变体未就绪，见上方明细（可能仍可 CPU 推理）。");
      setVariantLog(lines.join("\n"));
      if (res.status) renderVariant(res.status);
    }).catch(function (e) {
      btns.forEach(function (b) { b.disabled = false; });
      setVariantLog("GPU 变体补齐失败：" + e.message);
    });
  }
  $("wsCheckVariant").addEventListener("click", checkVariant);
  $("wsFillVariant").addEventListener("click", fillVariant);

  $("wsRefresh").addEventListener("click", function () {
    loadTargets().then(function () { check(); checkVariant(); }).catch(function (e) {
      $("wsEnv").textContent = "读取失败：" + e.message;
    });
  });
  $("wsModel").addEventListener("change", function () { setLog(""); });
  $("wsOffice").addEventListener("change", function () { setLog(""); });

  loadTargets().then(function () {
    check();
    checkVariant();
  }).catch(function (e) {
    $("wsEnv").textContent = "初始化失败：" + e.message;
  });
})();
