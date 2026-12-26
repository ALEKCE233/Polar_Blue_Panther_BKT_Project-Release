/*
 * panel.js — Eternal-Sofia 引擎统一面板（宿主）
 * 只通过 window.PBPAddon.invoke 调用后端，不直接触碰主程序内部。
 */
(function () {
  "use strict";
  var HOST = "pbp.eternal_sofia";
  var ROOT_SEL = '[data-addon="pbp.eternal_sofia"]';
  var root = null;
  var lastParsed = null;
  var lastAnalysis = null;
  var thinkOn = false;       // 用户是否开启思考（仅对支持思考的模型生效）
  var streaming = false;     // 是否正在流式生成
  var streamCtl = null;      // 本次流的累积状态（供守卫整体回滚使用）

  function esc(x) {
    return String(x == null ? "" : x).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  function $ (id) { return root.querySelector("#" + id); }
  function meta() {
    return (window.PBPAddon && window.PBPAddon.currentMeta()) || {};
  }
  function invoke(method, args) {
    return window.PBPAddon.invoke(HOST, method, args || [], {}).then(function (r) {
      if (!r) throw new Error("no response");
      if (!r.ok) throw new Error(r.error || "request failed");
      return r.result;
    });
  }
  function setBox(id, text, isErr) {
    var b = $(id);
    if (!b) return;
    b.textContent = text || "";
    b.className = b.className.replace(/\s*err/g, "");
    if (isErr) b.className += " err";
  }
  function latestResult() {
    try {
      if (window.state && window.state.lastResult) return window.state.lastResult;
      if (typeof state !== "undefined" && state.lastResult) return state.lastResult;
    } catch (e) {}
    return null;
  }
  function b64ToBlob(b64, type) {
    var bin = atob(b64);
    var len = bin.length, u8 = new Uint8Array(len);
    for (var i = 0; i < len; i++) u8[i] = bin.charCodeAt(i);
    return new Blob([u8], { type: type || "application/octet-stream" });
  }
  function download(blob, name) {
    var url = URL.createObjectURL(blob);
    var a = document.createElement("a");
    a.href = url; a.download = name;
    document.body.appendChild(a); a.click();
    setTimeout(function () { URL.revokeObjectURL(url); a.remove(); }, 1000);
  }

  /* ---------- 状态 ---------- */
  function refresh() {
    invoke("get_status").then(function (s) {
      var dot = $("esDot");
      var running = s.server && s.server.running;
      dot.className = "dot" + (running ? " on" : "");
      var env = s.environment || {};
      var kv = $("esStatus");
      kv.innerHTML =
        "<b>版本 Version</b><span>" + esc(s.version) + "</span>" +
        "<b>Python</b><span>" + esc(env.python_source) + " · " +
          (env.llama_cpp_available ? "llama_cpp 可用" : "llama_cpp 缺失（模型润色降级）") + "</span>" +
        "<b>推理服务</b><span>" + (running ? "✅ 运行中 " + esc(s.server.host) + ":" + esc(s.server.port) +
          "（" + esc(s.server.mode) + "）" : "⏸ 未运行") + "</span>" +
        "<b>阅读器 Plugin</b><span>" + (s.reader_enabled ? "✅ 已启用" : "❌ 未启用") + "</span>" +
        "<b>导出 Plugin</b><span>" + (s.office_enabled ? "✅ 已启用" : "❌ 未启用") + "</span>";
      renderModels(s.models || []);
      window._esModels = s.models || [];
      renderEnvironment(s);
      fillStudents();
      updateThinkCapability();
    }).catch(function (e) { setBox("esSysState", "状态读取失败：" + e.message, true); });
  }

  /* ---------- 运行环境（三级 Python 探测 + GPU 开关） ---------- */
  function renderEnvironment(s) {
    var penv = s.python_env || {};
    var gpu = s.gpu || {};
    var gpuHw = s.gpu_hardware || {};
    var bar = $("esEnvBar");
    if (!bar) return;
    var cls = "es-envbar", zh, en;
    if (penv.selected && penv.source === "portable") {
      cls += " shield"; zh = penv.message_zh; en = penv.message_en;
    } else if (penv.selected) {
      cls += " ok"; zh = penv.message_zh; en = penv.message_en;
    } else {
      cls += " dead";
      zh = penv.message_zh || "❌️ 未检测到可用 Python 环境，GGUF 推理不可用";
      en = penv.message_en || "";
    }
    bar.className = cls;
    bar.textContent = zh;
    var barEn = $("esEnvBarEn");
    if (barEn) barEn.textContent = en || "";

    var cands = penv.candidates || [];
    var rows = cands.map(function (c) {
      var label = esc(c.label_zh || c.kind) + " " + esc(c.python_version || "");
      var note = c.inference_ready ? "" :
        ('<div class="es-en">' + esc((c.missing || []).join("；")) + "</div>");
      var gpuCell = c.gpu_capable ? '<td class="g">CUDA</td>' : '<td class="n">CPU</td>';
      return "<tr><td>" + label + note + "</td>" +
        '<td class="' + (c.inference_ready ? "y" : "n") + '">' + (c.inference_ready ? "✅" : "❌") + "</td>" +
        '<td class="' + (c.office_ready ? "y" : "n") + '">' + (c.office_ready ? "✅" : "❌") + "</td>" +
        gpuCell + "</tr>";
    }).join("");
    var ct = $("esEnvCands");
    if (ct) {
      ct.innerHTML = rows
        ? "<tr><th>候选环境 Candidate</th><th>推理</th><th>办公</th><th>GPU</th></tr>" + rows
        : "";
    }

    var chk = $("esGpuChk");
    var gst = $("esGpuState");
    var st = gpu.status || "detect_failed";
    var gpuUsable = st === "available";
    if (chk) {
      chk.disabled = !gpuUsable;
      chk.checked = !!s.gpu_pref && gpuUsable;
    }
    if (gst) {
      gst.textContent = gpu.message_zh || gpuHw.message_zh || "GPU 不可用，将使用 CPU 运行。";
      gst.className = "state" + (gpuUsable ? "" : " err");
    }

    // 无推理环境：锁定模型加载与模型润色（确定性报告不受影响）
    var infReady = !!penv.inference_ready;
    var loadBtn = $("esLoadSel");
    if (loadBtn) loadBtn.disabled = !infReady;
    var useLLM = $("esUseLLM");
    if (useLLM) {
      useLLM.disabled = !infReady;
      if (!infReady) useLLM.checked = false;
    }
  }

  function toggleGpu() {
    var chk = $("esGpuChk");
    var want = chk.checked;
    invoke("set_gpu_pref", [want]).then(function (res) {
      res = res || {};
      if (!res.ok) {
        chk.checked = false;
        setBox("esGpuState", res.error || "GPU 不可用", true);
      } else {
        setBox("esGpuState", (want ? "GPU 加速已开启；" : "已切换为 CPU；") + "请重新加载模型生效。", false);
      }
      refresh();
    }).catch(function (e) {
      chk.checked = false;
      setBox("esGpuState", "设置失败：" + e.message, true);
    });
  }

  function renderModels(models) {
    var sel = $("esModelSel");
    var box = $("esModels");
    if (!sel) return;
    if (!models.length) {
      sel.innerHTML = "";
      if (box) box.innerHTML = '<div class="hint">未发现模型 Plugin 或 GGUF，请确认模型插件已启用。</div>';
      return;
    }
    var prev = sel.value;
    sel.innerHTML = models.map(function (m) {
      var label = (m.display_name || m.plugin_id) +
        (m.current ? "  ✅ 当前" : "") +
        (m.found ? "" : "（GGUF 未放置）");
      return '<option value="' + esc(m.plugin_id) + '"' + (m.found ? "" : " disabled") +
        ">" + esc(label) + "</option>";
    }).join("");
    var cur = null;
    models.forEach(function (m) { if (m.current) cur = m.plugin_id; });
    sel.value = cur || prev || (models[0] && models[0].plugin_id) || "";
    if (box) {
      box.innerHTML = models.map(function (m) {
        var tag = m.current ? '<span class="tag cur">当前</span>' : "";
        var kind = m.generic ? '<span class="tag cur">自动识别</span>'
                            : '<span class="tag ok">Plugin</span>';
        var f = m.found ? '<span class="tag ok">GGUF 已就位</span>'
                        : '<span class="tag miss">GGUF 未放置</span>';
        // v2.4.1 视觉（图表识别）能力 + 思考能力标注
        var vis = m.supports_vision
          ? '<span class="tag vis">👁 可识别视觉绘图</span>'
          : '<span class="tag novis">📝 无法识别视觉绘图（纯文本）</span>';
        var thinkTag = m.supports_thinking
          ? '<span class="tag ok">💡 支持思考</span>'
          : '<span class="tag miss">💡 不支持思考</span>';
        return '<div class="es-model"><div class="meta"><div class="name">' +
          esc(m.display_name || m.plugin_id) + tag + kind + f + vis + thinkTag + '</div>' +
          '<div class="es-en">' + esc(m.display_name_en || "") + " · " +
          esc(m.gguf_filename) + " · " + esc(m.gguf_size_mb) + "MB · 推荐内存 " +
          esc(m.recommended_memory_gb) + "GB · ctx " + esc(m.context_length) +
          (m.no_mtp ? " · no_mtp" : "") + "</div>" +
          '<div class="es-en">' + esc(m.description || "") + "</div></div></div>";
      }).join("");
    }
  }

  function switchModel() {
    var sel = $("esModelSel");
    var id = sel && sel.value;
    if (!id) { setBox("esModelState", "请先选择一个模型。", true); return; }
    var btn = $("esLoadSel");
    btn.disabled = true;
    setBox("esModelState", "正在切换模型：旧模型将被卸载并释放 5010 端口，首次加载可能需要数十秒……", false);
    invoke("load_model", [id]).then(function (r) {
      btn.disabled = false;
      if (r && r.ok) {
        setBox("esModelState", (r.already ? "该模型已在运行：" : "模型已切换并加载：") + (r.model || id), false);
      } else {
        setBox("esModelState", "切换失败：" + ((r && r.error) || "未知错误"), true);
      }
      refresh();
    }).catch(function (e) {
      btn.disabled = false;
      setBox("esModelState", "切换失败：" + e.message, true);
      refresh();
    });
  }

  function unloadModel() {
    var btn = $("esUnloadSel");
    btn.disabled = true;
    setBox("esModelState", "正在卸载模型并释放端口……", false);
    invoke("stop_server").then(function (r) {
      btn.disabled = false;
      if (r && r.ok) setBox("esModelState", "模型已卸载，端口已释放。", false);
      else setBox("esModelState", "卸载失败：" + ((r && r.error) || "未知错误"), true);
      refresh();
    }).catch(function (e) {
      btn.disabled = false;
      setBox("esModelState", "卸载失败：" + e.message, true);
    });
  }

  function fillStudents() {
    var res = latestResult();
    var sel = $("esStudent");
    if (!sel) return;
    var names = [];
    if (res && res.scores) {
      res.scores.forEach(function (r) { if (r && names.indexOf(r.user_id) < 0) names.push(r.user_id); });
    } else if (res && res.students) {
      names = res.students.slice();
    }
    sel.innerHTML = names.map(function (n) { return "<option>" + esc(n) + "</option>"; }).join("");
  }

  /* ---------- 报告 ---------- */
  function setGenHint(on) {
    var h = $("esGenHint");
    if (h) h.style.display = on ? "block" : "none";
  }
  function renderRaw(a) {
    var rawBox = $("esRaw");
    var box = $("esRawBox");
    if (!rawBox) return;
    var raw = a.llm_raw || "";
    if (raw) {
      // 仅在“正文”被 token 上限截断时提示；思考过长被截断（已自动免思考补正文）
      // 不属于正文不完整，其提示走 guard_warnings（状态行），不在此误导。
      if (a.llm_finish_reason === "length") {
        rawBox.textContent = raw +
          "\n\n（提示：模型正文在 token 上限处被截断，可能不完整，可在模型设置中放宽篇幅要求。）";
      } else {
        rawBox.textContent = raw;
      }
    } else {
      rawBox.textContent = "本次无模型原始输出（可能未加载模型、未勾选“使用模型润色”，或调用已降级为确定性模板）。";
    }
    // 内部推理（v2.4.1 独立思考面板）：仅供调试，有内容才展示
    var thinkPanel = $("esThinkPanel");
    var thinkEl = $("esThinkOut");
    var think = a.llm_think || "";
    if (thinkPanel && thinkEl) {
      if (think) { thinkEl.textContent = think; thinkPanel.style.display = "block"; }
    }
    // 若后置校验拦截，自动展开原始输出，便于教师核对模型究竟写了什么
    if (box && a.source === "fallback_after_guard") box.open = true;
  }

  /* ---------- 思考能力门控（按模型 supports_thinking） ---------- */
  function selectedModel() {
    var sel = $("esModelSel");
    var id = sel && sel.value;
    var models = window._esModels || [];
    for (var i = 0; i < models.length; i++) {
      if (models[i].plugin_id === id) return models[i];
    }
    return null;
  }
  function updateThinkCapability() {
    var btn = $("esThinkBtn");
    if (!btn) return;
    var m = selectedModel();
    var supports = !!(m && m.supports_thinking);
    btn.disabled = !supports;
    btn.setAttribute("aria-pressed", supports && thinkOn ? "true" : "false");
    btn.classList.toggle("on", supports && thinkOn);
    if (supports) {
      btn.title = "开启/关闭模型思考 Toggle model thinking";
      btn.innerHTML = thinkOn
        ? "💡 思考：开 Thinking: ON"
        : "💡 思考 Thinking";
    } else {
      thinkOn = false;
      btn.title = "当前模型不支持思考，需选择支持思考的模型 / This model does not support thinking";
      btn.innerHTML = "💡 思考 Thinking <span class=\"es-en\">（当前模型不支持 / N/A）</span>";
    }
  }
  function toggleThink() {
    var btn = $("esThinkBtn");
    if (btn.disabled) return;
    thinkOn = !thinkOn;
    updateThinkCapability();
    var panel = $("esThinkPanel");
    if (thinkOn && panel) panel.style.display = "block";
  }
  function renderFacts(summary) {
    var s = summary || {};
    var rows = (s.item_stats || []).map(function (it) {
      return "<tr><td>" + esc(it.item) + "</td><td>" + (it.avg == null ? "—" : it.avg) +
        "</td><td>" + esc((it.grade || {}).grade_label || "—") + "</td>" +
        (it.weak ? '<td class="w">薄弱</td>' : "<td>正常</td>") + "</tr>";
    }).join("");
    var facts = $("esFacts");
    if (facts) facts.innerHTML = rows ?
      "<tr><th>知识点</th><th>班级平均</th><th>等级</th><th>状态</th></tr>" + rows : "";
  }
  /* v2.4.1 跨模组联动：渲染本次报告实际取到的数据来源 + 视觉口径说明 */
  function renderIntegration(avail, texts, supportsVision) {
    var box = $("esIntegration");
    var note = $("esIntegrationNote");
    if (!box) return;
    avail = avail || {};
    var srcs = [
      ["grey", "灰箱增强", "Grey-box"],
      ["subject", "学科素养", "Subject literacy"],
      ["chart2d", "2D 矢量图", "2D chart"],
      ["chart3d", "3D 矢量图", "3D chart"]
    ];
    var chips = srcs.map(function (s) {
      var on = !!avail[s[0]];
      return '<span class="chip ' + (on ? "on" : "off") + '">' +
        (on ? "✅ " : "— ") + esc(s[1]) + " · " + esc(s[2]) + "</span>";
    }).join("");
    box.innerHTML = chips;
    box.style.display = "flex";
    if (note) {
      // 视觉口径：能识别图像→直接读图；否则主程序转译成 LLM 可读映射表
      var hasChart = avail.chart2d || avail.chart3d;
      if (hasChart) {
        note.style.display = "block";
        note.textContent = supportsVision
          ? "📊 图表数据：当前模型支持视觉识别，可直接读取矢量绘图结果。 / Chart data: this model supports vision and can read the vector chart directly."
          : "📊 图表数据：当前模型为纯文本，已由主程序将图表结果转译为“LLM 可读映射表”后喂给模型（并非直接读图）。 / Text-only model: charts are translated into a readable mapping table for the model.";
      } else {
        note.style.display = "none";
        note.textContent = "";
      }
    }
  }

  function setSourceBadge(cls, txt) {
    var el = $("esSource");
    if (el) el.innerHTML = '<span class="badge ' + cls + '">' + esc(txt) + "</span>";
  }
  function setThinkStatus(msg) {
    var el = $("esThinkStatus");
    if (el) el.textContent = msg || "";
  }
  function applyFinal(a) {
    if (!a || !a.ok) {
      setBox("esGenState", (a && a.error) || "生成失败", true);
      setGenHint(false);
      return;
    }
    renderFacts(a.summary || {});
    renderRaw(a);
    if (a.integration) {
      var sm = selectedModel() || {};
      renderIntegration(a.integration, null, !!sm.supports_vision);
    }
    var src = a.source, cls = "det", txt = "确定性模板";
    if (src === "llm_guarded") { cls = "llm"; txt = "模型润色（已校验）"; }
    if (src === "fallback_after_guard") { cls = "fb"; txt = "越界已拦截→模板"; }
    // 流式未触发拦截时，正式框以最终权威文本为准（流末可能做过空格/规范化）
    if (src !== "fallback_after_guard") {
      $("esOut").textContent = a.final_text || "";
    }
    setSourceBadge(cls, txt);
    var g = a.guard || {};
    var warns = g.warnings || a.guard_warnings || [];
    var msg;
    if (g.ok) {
      msg = (g.reason || "完成") + (warns.length ? ("（提示：" + warns.join("；") + "）") : "");
    } else {
      msg = "后置校验：" + g.reason + "（已降级为确定性模板，可展开“查看模型原始输出”）";
    }
    setBox("esGenState", msg, src === "fallback_after_guard");
    lastAnalysis = a;
  }

  function generate() {
    var res = latestResult();
    if (!res) { setBox("esGenState", "请先在主界面完成一轮 BKT 计算。", true); return; }
    if (streaming) return;
    var type = (root.querySelector('input[name=esType]:checked') || {}).value || "class";
    var stu = type === "student" ? $("esStudent").value : null;
    var useLLM = $("esUseLLM").checked;
    var wantThink = thinkOn;
    // v1.2.0 新增：风格滑条与学科联动参数
    var styleLevel = parseInt((esStyleSlider || {}).value || 50, 10);
    var autoSubject = (esAutoSubject || {}).checked || false;
    var selectedSubjects = [];
    root.querySelectorAll(".es-subj-chk:checked").forEach(function (cb) {
      if (!cb.disabled) selectedSubjects.push(cb.value);
    });

    // 重置三块区域
    setBox("esGenState", "生成中……", false);
    setGenHint(true);
    setSourceBadge("det", "生成中…");
    $("esOut").textContent = "";
    $("esRaw").textContent = "等待模型输出……";
    var thinkPanel = $("esThinkPanel");
    var thinkOut = $("esThinkOut");
    if (thinkPanel) thinkPanel.style.display = "none";
    if (thinkOut) thinkOut.textContent = "";
    setThinkStatus("");
    var rawBox = $("esRawBox");
    if (rawBox) rawBox.open = false;
    var genBtn = $("esGen");
    genBtn.disabled = true;
    streaming = true;

    var ctl = { fallback: "", streamedAnswer: "", triggered: false, vision: false };
    streamCtl = ctl;
    // 重置联动徽章区
    var integBox = $("esIntegration");
    var integNote = $("esIntegrationNote");
    if (integBox) { integBox.innerHTML = ""; integBox.style.display = "none"; }
    if (integNote) { integNote.textContent = ""; integNote.style.display = "none"; }
    function finish() {
      streaming = false;
      genBtn.disabled = false;
      setGenHint(false);
    }

    // 宿主不支持流式时回退到非流式 analyze
    if (!window.PBPAddon || typeof window.PBPAddon.stream !== "function") {
      invoke("analyze", [res, type, null, stu, useLLM, false, styleLevel, autoSubject, selectedSubjects]).then(function (a) {
        applyFinal(a); finish();
      }).catch(function (e) { setBox("esGenState", "生成失败：" + e.message, true); finish(); });
      return;
    }

    window.PBPAddon.stream(
      HOST, "analyze_stream", [res, type, null, stu, useLLM, wantThink, styleLevel, autoSubject, selectedSubjects], {}, null,
      function (ev) {
        var t = ev.type;
        if (t === "facts") {
          var base = ev.result || {};
          var f = ev.facts || {};
          ctl.fallback = f.fallback || base.deterministic_text || "";
          renderFacts(f.summary || base.summary || {});
          $("esOut").textContent = useLLM
            ? "规则判定完成，等待模型生成… Rule-based result ready; waiting for model…"
            : (ctl.fallback || "");
        } else if (t === "integration") {
          // v2.4.1 跨模组联动数据来源（灰箱 / 学科 / 2D / 3D）
          ctl.vision = !!ev.supports_vision;
          renderIntegration(ev.available, {
            grey: ev.grey, subject: ev.subject,
            chart2d: ev.chart2d, chart3d: ev.chart3d
          }, ctl.vision);
        } else if (t === "capability") {
          ctl.vision = !!ev.supports_vision;
          if (ev.thinking) {
            if (thinkPanel) thinkPanel.style.display = "block";
            if (thinkOut) thinkOut.textContent = "";
            setThinkStatus("模型思考中… Model is thinking…");
          }
        } else if (t === "think_start") {
          if (thinkPanel) thinkPanel.style.display = "block";
          if (thinkOut) thinkOut.textContent = "";
          setThinkStatus("模型思考中… Model is thinking…");
        } else if (t === "think_chunk") {
          if (thinkOut) thinkOut.textContent += ev.text || "";
        } else if (t === "think_end") {
          setThinkStatus("思考结束 Reasoning done");
        } else if (t === "output_start") {
          if (!ctl.triggered) $("esOut").textContent = "";
        } else if (t === "output_chunk") {
          if (!ctl.triggered) {
            if ($("esOut").textContent.indexOf("等待模型") >= 0) $("esOut").textContent = "";
            ctl.streamedAnswer += ev.text || "";
            $("esOut").textContent += ev.text || "";
          }
        } else if (t === "guard_triggered") {
          // 随流守卫：正式输出违规 → 立即清空已流文本，整体换模板（禁止半 AI 半模板）
          ctl.triggered = true;
          $("esOut").textContent = ctl.fallback;
          setSourceBadge("fb", "越界已拦截→模板");
          if (rawBox) rawBox.open = true;
          $("esRaw").textContent = ctl.streamedAnswer;
          setBox("esGenState", "后置校验：" + (ev.reason || "输出越界") +
            "（已整体替换为确定性模板，模型原文继续在下方写入）", true);
        } else if (t === "output_raw_chunk") {
          var rawEl = $("esRaw");
          if (rawEl.textContent === "等待模型输出……") rawEl.textContent = ctl.streamedAnswer;
          rawEl.textContent += ev.text || "";
        } else if (t === "output_end") {
          applyFinal(ev.result || {});
          finish();
        } else if (t === "error") {
          setBox("esGenState", "生成失败：" + (ev.error || "未知错误"), true);
          finish();
        }
      }
    ).then(function () { finish(); }).catch(function (e) {
      setBox("esGenState", "生成失败：" + e.message, true);
      finish();
    });
  }

  /* ---------- 导入 ---------- */
  function parseFile() {
    var inp = $("esFile");
    if (!inp.files || !inp.files[0]) { setBox("esImportOut", "请先选择文件。", true); return; }
    var f = inp.files[0];
    var fr = new FileReader();
    fr.onload = function () {
      var b64 = String(fr.result).split(",")[1] || "";
      setBox("esImportOut", "解析中（首次可能在便携 Python 中初始化）……", false);
      invoke("read_file_b64", [f.name, b64, null]).then(function (r) {
        if (!r.ok) { setBox("esImportOut", "解析失败：" + (r.error || "?"), true); return; }
        lastParsed = r;
        var preview = "格式：" + r.format + "\n" + (r.summary || "") +
          "\n学生：" + (r.students || []).join("、") +
          "\n知识点：" + (r.items || r.knowledge_items || []).join("、");
        setBox("esImportOut", preview, false);
      }).catch(function (e) { setBox("esImportOut", "解析异常：" + e.message, true); });
    };
    fr.readAsDataURL(f);
  }
  function downloadParsed() {
    if (!lastParsed) { setBox("esImportOut", "暂无解析结果。", true); return; }
    download(new Blob([JSON.stringify(lastParsed, null, 2)], { type: "application/json" }),
      "parsed_bkt_data.json");
  }

  /* ---------- 导出 ---------- */
  function exportDoc() {
    var res = latestResult();
    if (!res) { setBox("esExportState", "请先完成一轮 BKT 计算。", true); return; }
    var fmt = $("esFmt").value, fname = $("esFname").value.trim();
    var withAI = $("esWithAI").checked;
    setBox("esExportState", "生成中……", false);
    function doWrite(analysis) {
      invoke("write_file", [res, fmt, fname || null, analysis, true]).then(function (r) {
        if (!r.ok) { setBox("esExportState", "生成失败：" + (r.error || "?"), true); return; }
        download(b64ToBlob(r.b64, r.media_type), r.filename);
        setBox("esExportState", "已生成：" + r.filename, false);
      }).catch(function (e) { setBox("esExportState", "生成异常：" + e.message, true); });
    }
    if (withAI) {
      invoke("analyze", [res, "class", null, null, true]).then(function (a) {
        doWrite(a.final_text);
      }).catch(function () { doWrite(null); });
    } else { doWrite(null); }
  }

  /* ---------- 自检 ---------- */
  function selfCheck() {
    setBox("esSysState", "自检中……", false);
    invoke("self_check").then(function (sc) {
      var lines = sc.checks.map(function (c) { return (c.ok ? "✅" : "❌") + " " + c.name; });
      lines.push("");
      (sc.warnings || []).forEach(function (w) {
        lines.push("⚠️ " + w.name + "：" + (w.detail || ""));
      });
      setBox("esSysState", lines.join("\n"), !sc.ok);
    }).catch(function (e) { setBox("esSysState", "自检失败：" + e.message, true); });
  }

  /* ---------- 子面板加载（仿小学桥接） ---------- */
  function loadScript(src) {
    return new Promise(function (resolve) {
      var sc = document.createElement("script");
      sc.src = src; sc.onload = function () { resolve(); };
      sc.onerror = function () { resolve(); };
      document.body.appendChild(sc);
    });
  }
  async function selectPlugin(pluginId) {
    var body = $("esPluginBody");
    body.innerHTML = "";
    if (!pluginId) return;
    var plugins = meta().plugins || [];
    var info = null;
    for (var i = 0; i < plugins.length; i++) {
      if (plugins[i].plugin_id === pluginId) { info = plugins[i]; break; }
    }
    if (!info || !info.ui_panel) { body.textContent = "该子插件未声明面板。"; return; }
    try {
      var html = await fetch(window.PBPAddon.assetUrl(HOST, info.ui_panel)).then(function (r) { return r.text(); });
      body.innerHTML = html;
      var r2 = body.querySelector("[data-plugin-root]");
      if (r2) { r2.dataset.host = HOST; r2.dataset.plugin = pluginId; }
      var scripts = info.ui_scripts || [];
      for (var j = 0; j < scripts.length; j++) {
        await loadScript(window.PBPAddon.assetUrl(HOST, scripts[j]));
      }
    } catch (e) { body.textContent = "子面板加载失败：" + e; }
  }

  function bind() {
    root = document.querySelector(ROOT_SEL);
    if (!root) return;
    if (root.dataset.bound === "1") return;
    root.dataset.bound = "1";
    var logo = $("esLogo");
    if (logo) logo.src = window.PBPAddon.assetUrl(HOST, "assets/Eternal-Sofia.png");
    $("esRefresh").addEventListener("click", refresh);
    $("esCheck").addEventListener("click", selfCheck);
    $("esLoadSel").addEventListener("click", switchModel);
    $("esUnloadSel").addEventListener("click", unloadModel);
    $("esModelSel").addEventListener("change", function () {
      var id = $("esModelSel").value;
      var models = window._esModels || [];
      for (var i = 0; i < models.length; i++) {
        if (models[i].plugin_id === id) {
          setBox("esModelState",
            models[i].current ? "该模型为当前运行模型。" : "已选择：" + (models[i].display_name || id) + "，点击「加载 / 切换模型」。",
            false);
          break;
        }
      }
      updateThinkCapability();
    });
    $("esThinkBtn").addEventListener("click", toggleThink);
    $("esGen").addEventListener("click", generate);
    $("esParse").addEventListener("click", parseFile);
    $("esDownloadJson").addEventListener("click", downloadParsed);
    $("esExport").addEventListener("click", exportDoc);
    $("esStop").addEventListener("click", function () {
      invoke("stop_server").then(function () { setBox("esSysState", "服务已停止，端口已释放。", false); refresh(); });
    });
    $("esMock").addEventListener("click", function () {
      setBox("esSysState", "启动协议自检服务（mock）……", false);
      invoke("start_mock_server").then(function (r) {
        setBox("esSysState", r.ok ? "协议自检服务已启动（mock，5010）" : ("启动失败：" + r.error), !r.ok);
        refresh();
      }).catch(function (e) { setBox("esSysState", "启动失败：" + e.message, true); });
    });
    $("esGpuChk").addEventListener("change", toggleGpu);
    $("esPlugin").addEventListener("change", function () { selectPlugin($("esPlugin").value); });

    // ===== 风格滑条实时更新 =====
    var styleSlider = $("esStyleSlider");
    var styleVal = $("esStyleVal");
    if (styleSlider && styleVal) {
      styleSlider.addEventListener("input", function () {
        styleVal.textContent = styleSlider.value;
      });
    }
    // ===== 双滑块三色分段阈值组件 =====
    var basicThumb = $("esBasicThumb");
    var masterThumb = $("esMasterThumb");
    var redSeg = $("esRedSeg");
    var yellowSeg = $("esYellowSeg");
    var greenSeg = $("esGreenSeg");
    var basicVal = $("esBasicVal");
    var masterVal = $("esMasterVal");
    var sliderContainer = $("esDualSlider");
    var MIN_GAP_PCT = 5;  // 最小间距 5%

    var basicPct = 40;   // 默认基本阈值 40%
    var masterPct = 80;  // 默认熟练阈值 80%

    // 从后端读取当前阈值
    invoke("get_thresholds", []).then(function (cfg) {
      if (!cfg || !cfg.bands) return;
      var mastered = cfg.bands.find(function (b) { return b.grade_key === "mastered"; });
      var basic = cfg.bands.find(function (b) { return b.grade_key === "proficient"; });
      if (mastered) masterPct = Math.round(mastered.min * 100);
      if (basic) basicPct = Math.round(basic.min * 100);
      updateSliderUI();
    }).catch(function () {});

    // 更新整个滑块 UI 位置和染色
    function updateSliderUI() {
      if (!basicThumb || !masterThumb) return;
      basicThumb.style.left = basicPct + "%";
      masterThumb.style.left = masterPct + "%";
      // 三段染色宽度
      redSeg.style.width = basicPct + "%";
      yellowSeg.style.left = basicPct + "%";
      yellowSeg.style.width = (masterPct - basicPct) + "%";
      greenSeg.style.left = masterPct + "%";
      // 数值标签
      basicVal.textContent = basicPct + "%";
      masterVal.textContent = masterPct + "%";
    }

    // 拖动逻辑
    var dragging = null;  // "basic" 或 "master"

    function getPctFromEvent(e) {
      var rect = sliderContainer.getBoundingClientRect();
      var x = (e.touches ? e.touches[0].clientX : e.clientX) - rect.left;
      var pct = Math.round((x / rect.width) * 100);
      return Math.max(0, Math.min(100, pct));
    }

    function onMouseDown(which) {
      return function (e) {
        dragging = which;
        e.preventDefault();
      };
    }

    function onMouseMove(e) {
      if (!dragging) return;
      var pct = getPctFromEvent(e);
      if (dragging === "basic") {
        // 基本滑块不能超过熟练滑块 - MIN_GAP
        basicPct = Math.min(pct, masterPct - MIN_GAP_PCT);
        basicPct = Math.max(0, basicPct);
      } else if (dragging === "master") {
        // 熟练滑块不能小于基本滑块 + MIN_GAP
        masterPct = Math.max(pct, basicPct + MIN_GAP_PCT);
        masterPct = Math.min(100, masterPct);
      }
      updateSliderUI();
    }

    function onMouseUp() {
      if (dragging) {
        saveThresholds();
      }
      dragging = null;
    }

    // 绑定事件
    if (basicThumb) {
      basicThumb.addEventListener("mousedown", onMouseDown("basic"));
      basicThumb.addEventListener("touchstart", onMouseDown("basic"));
    }
    if (masterThumb) {
      masterThumb.addEventListener("mousedown", onMouseDown("master"));
      masterThumb.addEventListener("touchstart", onMouseDown("master"));
    }
    document.addEventListener("mousemove", onMouseMove);
    document.addEventListener("touchmove", onMouseMove);
    document.addEventListener("mouseup", onMouseUp);
    document.addEventListener("touchend", onMouseUp);

    function saveThresholds() {
      invoke("save_thresholds", [{
        mastered: masterPct / 100,
        basic: basicPct / 100
      }]).catch(function (e) {
        console.warn("保存阈值失败:", e);
      });
    }



    // ===== 学科联动面板：Auto-detect 与手动勾选联动 =====
    var autoSubject = $("esAutoSubject");
    var subjChks = root.querySelectorAll(".es-subj-chk");
    function updateSubjectChkState() {
      var auto = autoSubject ? autoSubject.checked : false;
      subjChks.forEach(function (cb) {
        cb.disabled = auto;
        var lbl = cb.parentElement;
        if (lbl) {
          if (auto) {
            lbl.style.opacity = ".6";
            lbl.style.cursor = "not-allowed";
            cb.checked = false;  // 自动模式下清空手动选择
          } else {
            lbl.style.opacity = "1";
            lbl.style.cursor = "pointer";
          }
        }
      });
    }
    if (autoSubject) {
      autoSubject.addEventListener("change", updateSubjectChkState);
      updateSubjectChkState();  // 初始化状态
    }
    // 填子面板下拉
    var plugins = meta().plugins || [];
    $("esPlugin").innerHTML = '<option value="">— 选择子面板 Plugin —</option>' +
      plugins.map(function (p) { return '<option value="' + esc(p.plugin_id) + '">' + esc(p.ui_name || p.plugin_id) + '</option>'; }).join("");
    refresh();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", bind);
  } else { bind(); }
})();
