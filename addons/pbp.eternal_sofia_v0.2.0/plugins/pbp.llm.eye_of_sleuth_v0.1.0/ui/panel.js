/* Eye-Of-Sleuth 侦探之眼子面板：VLM 拍照阅卷批处理 */
(function () {
  "use strict";
  var root = document.querySelector("#esPluginBody [data-plugin-root]");
  if (!root) return;
  var HOST = root.dataset.host, PID = root.dataset.plugin;
  function $(id) { return root.querySelector("#" + id); }
  function invoke(method, args, plugin) {
    return window.PBPAddon.invoke(HOST, method, args || [], {}, plugin || null).then(function (r) {
      if (!r) throw new Error("no response");
      if (!r.ok) throw new Error(r.error || "request failed");
      return r.result;
    });
  }

  var images = [];          // {b64, name, thumb}
  var jobId = null, pollTimer = null, results = [];
  var jobStatus = "idle";   // idle / running / paused / stopped / done
  function isBusy() { return jobStatus === "running" || jobStatus === "paused"; }

  function renderFileList() {
    var box = $("eyeFileList");
    if (!box) return;
    var busy = isBusy();
    if (!images.length) {
      box.innerHTML = "";
      $("eyeFileCount").textContent = "未选择文件";
      $("eyeClear").disabled = true;
      return;
    }
    box.innerHTML = images.map(function (it, idx) {
      var nm = String(it.name || ("#" + (idx + 1))).replace(/[&<>"]/g, "");
      return '<div class="eye-thumb"><img src="' + it.thumb + '" alt=""><button type="button" class="x" data-rm="' + idx +
        '" title="删除 Remove">✕</button><div class="nm">' + nm + '</div></div>';
    }).join("");
    $("eyeFileCount").textContent = "已选择 " + images.length + " 张照片";
    $("eyeClear").disabled = busy;
    Array.prototype.forEach.call(box.querySelectorAll("button[data-rm]"), function (btn) {
      btn.disabled = busy;
      btn.addEventListener("click", function () {
        if (isBusy()) return;
        images.splice(+btn.dataset.rm, 1);
        renderFileList();
        $("eyeStart").disabled = images.length === 0;
      });
    });
  }

  function renderTaskOutcome(recs, transportErrors) {
    var box = $("eyeErrors");
    if (!box) return;
    var lines = [];
    (transportErrors || []).forEach(function (e) {
      lines.push("图 #" + (((e && e.index) || 0) + 1) + " 推理失败：\n" +
                 String((e && e.error) || "未知错误").slice(0, 600));
    });
    (recs || []).forEach(function (rec, k) {
      var i = (rec && rec.index != null) ? rec.index : k;
      var v = rec.validated || {};
      var data = v.data || null;
      var label = "图 #" + (i + 1);
      if (!v.ok || !data) {
        var errs = (v.errors && v.errors.length) ? v.errors
                   : ["模型未返回可解析的结构化结果（JSON）"];
        lines.push(label + " 校验失败：\n" + errs.join("；") +
          "\n提示：这通常不是已批改卷面（教材 / PPT / 纯题目截图）。请展开下方「⑤ 模型原始输出」确认。");
      } else if (!(data.answers || []).length) {
        lines.push(label + " 未检测到答题卡 / 批改痕迹：模型未找到任何题位或红勾红叉。\n" +
          "请确认上传的是「已批改卷面」；教材、PPT、题目截图不属于本插件用途。");
      } else if ((data.warnings || []).length) {
        lines.push(label + " 警告：\n" + (data.warnings || []).join("；"));
      }
    });
    if (!lines.length) {
      box.textContent = "无错误。";
      box.style.color = "#86efac";
    } else {
      box.style.color = "#fca5a5";
      box.textContent = lines.join("\n\n——————————————\n\n");
    }
  }

  function renderRaw(recs) {
    var box = $("eyeRaw");
    if (!box) return;
    if (!recs || !recs.length) {
      box.textContent = "尚无模型原始输出。完成一次识别后，可在此查看未校验的完整模型文本。";
      return;
    }
    box.textContent = recs.map(function (rec, k) {
      var i = (rec && rec.index != null) ? rec.index : k;
      var sid = ((rec.validated || {}).data || {}).student_id;
      var head = "===== 图 #" + (i + 1) + (sid ? " · 学号 " + sid : "") + " =====";
      return head + "\n" + (rec.raw || "（模型未返回文本内容）");
    }).join("\n\n\n");
  }

  function refreshModels() {
    return invoke("list_models", [], null).then(function (r) {
      // list_models 的 result 直接是模型数组；兼容 {models:[...]} 两种形态
      var models = (r && r.models) ? r.models : (Array.isArray(r) ? r : []);
      var sel = $("eyeModel");
      var prev = sel.value;
      sel.innerHTML = '<option value="">-- 请选择视觉模型 --</option>' + models
        .filter(function (m) { return m.supports_vision; })
        .map(function (m) {
          var label = (m.display_name || m.plugin_id) + (m.found ? "" : "（缺 GGUF/mmproj）");
          return '<option value="' + m.plugin_id + '"' + (m.found ? "" : " disabled") + '>' + label + '</option>';
        }).join("");
      if (prev) sel.value = prev;
    }).catch(function () {});
  }

  function refreshCap() {
    return invoke("get_status", [], null).then(function (s) {
      var badge = $("eyeCap");
      // get_status.models 直接是数组；兼容 {models:[...]} 两种形态
      var list = Array.isArray(s && s.models) ? s.models : ((s && s.models && s.models.models) || []);
      var cur = (s && s.current_model) || (s && s.server && s.server.current_model);
      var curm = list.filter(function (m) { return m.plugin_id === cur; })[0];
      var running = !!(s && s.server && s.server.running);
      var vision = running && curm && curm.supports_vision;
      var ul = $("eyeUnload"), lb = $("eyeLoad");
      if (vision) {
        badge.textContent = "视觉已就绪";
        badge.className = "tag vis";
        $("eyeStart").disabled = images.length === 0;
        if (lb) { lb.disabled = false; lb.textContent = "重新加载 / 切换"; }
        if (ul) ul.disabled = false;
      } else if (running) {
        badge.textContent = "当前为纯文本模型";
        badge.className = "tag off";
        if (lb) { lb.disabled = false; lb.textContent = "重新加载 / 切换"; }
        if (ul) ul.disabled = false;
      } else {
        badge.textContent = "未加载";
        badge.className = "tag off";
        $("eyeStart").disabled = true;
        if (lb) { lb.disabled = false; lb.textContent = "加载视觉模型"; }
        if (ul) ul.disabled = true;
      }
    }).catch(function () {});
  }

  $("eyeLoad").addEventListener("click", function () {
    var id = $("eyeModel").value;
    if (!id) { $("eyeProg").textContent = "请先选择视觉模型。"; return; }
    var btn = $("eyeLoad"); btn.disabled = true; btn.textContent = "加载中…";
    invoke("load_model", [id], null).then(function (r) {
      if (!r || r.ok === false) throw new Error((r && r.error) || "加载失败");
      btn.disabled = false; btn.textContent = "重新加载 / 切换";
      var ul = $("eyeUnload"); if (ul) ul.disabled = false;
      return refreshCap();
    }).catch(function (e) {
      btn.disabled = false; btn.textContent = "加载视觉模型";
      $("eyeProg").textContent = "加载失败：" + e.message;
    });
  });

  $("eyeFiles").addEventListener("change", function (e) {
    var files = Array.prototype.slice.call(e.target.files || []);
    if (!files.length) return;
    var pending = files.length;
    files.forEach(function (f) {
      var fr = new FileReader();
      fr.onload = function () {
        var full = String(fr.result);
        images.push({ b64: full.split(",")[1] || "", name: f.name, thumb: full });
        pending--;
        if (pending === 0) {
          renderFileList();
          refreshCap();
        }
      };
      fr.readAsDataURL(f);
    });
    e.target.value = ""; // 允许再次选择同一文件
  });

  $("eyeClear").addEventListener("click", function () {
    if (isBusy()) return;
    if (!images.length) return;
    var n = images.length;
    var ok = window.confirm(
      "确定清空全部已上传照片（共 " + n + " 张）吗？此操作不可撤销。\n\n" +
      "Clear all uploaded photos (" + n + ")? This cannot be undone."
    );
    if (!ok) return;
    images = [];
    renderFileList();
    $("eyeStart").disabled = true;
  });

  $("eyeUnload").addEventListener("click", function () {
    var btn = $("eyeUnload");
    btn.disabled = true; btn.textContent = "卸载中…";
    invoke("unload_model", [], null).then(function () {
      btn.textContent = "卸载模型";
      var lb = $("eyeLoad");
      if (lb) { lb.disabled = false; lb.textContent = "加载视觉模型"; }
      return refreshCap();
    }).catch(function (err) {
      btn.textContent = "卸载模型"; btn.disabled = false;
      $("eyeProg").textContent = "卸载失败：" + err.message;
    });
  });

  function itemIds() {
    var t = ($("eyeItems").value || "").trim();
    if (!t) return [];
    return t.split(/[,，\s]+/).filter(Boolean);
  }

  function setBtns(running) {
    $("eyeStart").disabled = running || images.length === 0;
    $("eyePause").disabled = !running;
    $("eyeResume").disabled = running;
    $("eyeStop").disabled = !running;
  }

  function startBatch(imgs) {
    // 正在运行/暂停时禁止重复启动（防止 1 张图被多线程重复计数）；
    // 已结束（done/stopped）时点“开始识别”重新开始一批新任务。
    if (jobStatus === "running" || jobStatus === "paused") return;
    var b64 = imgs.map(function (x) { return x.b64; });
    jobId = null;
    results = [];
    var eb = $("eyeErrors");
    if (eb) { eb.textContent = "任务进行中…"; eb.style.color = "#f5d98a"; }
    var rb = $("eyeRaw"); if (rb) rb.textContent = "任务进行中…";
    invoke("start_batch", [b64, { item_ids: itemIds() }], PID).then(function (r) {
      if (!r || r.ok === false) throw new Error((r && r.error) || "启动失败");
      jobId = r.job_id;
      jobStatus = "running";
      setBtns(true);
      poll();
    }).catch(function (e) {
      jobStatus = "idle";
      $("eyeProg").textContent = "启动失败：" + e.message;
      if (eb) { eb.textContent = "启动失败：" + e.message; eb.style.color = "#fca5a5"; }
      setBtns(false);
    });
  }

  function poll() {
    clearInterval(pollTimer);
    pollTimer = setInterval(function () {
      if (!jobId) { clearInterval(pollTimer); return; }
      invoke("get_progress", [jobId], PID).then(function (p) {
        var pct = p.progress || 0;
        jobStatus = p.status;
        $("eyePfill").style.width = pct + "%";
        $("eyeProg").textContent = "进度 " + (p.done || 0) + "/" + (p.total || 0) +
          "（错误 " + (p.errors || 0) + "）· " + p.status;
        var running = p.status === "running", paused = p.status === "paused";
        var ended = p.status === "done" || p.status === "stopped";
        // 按状态精确控制按钮：只有暂停态才能“继续”，结束后只能重新开始
        $("eyeStart").disabled = running || paused || images.length === 0;
        $("eyePause").disabled = !running;
        $("eyeResume").disabled = !paused;
        $("eyeStop").disabled = !running && !paused;
        if (paused) { return; }
        if (ended) {
          clearInterval(pollTimer);
          finish();
        }
      }).catch(function () {});
    }, 1000);
  }

  function scoreClass(s) { return s === 1 ? "s1" : (s === 0 ? "s0" : "sn"); }
  function nextScore(s) { return s === 1 ? 0 : (s === 0 ? null : 1); }

  function finish() {
    invoke("get_results", [jobId], PID).then(function (r) {
      results = (r && r.results) || [];
      var transportErrors = (r && r.errors) || [];
      renderTaskOutcome(results, transportErrors);
      renderRaw(results);
      var low = 0;
      var validRows = 0;
      var html = '<table><tr><th>图片</th><th>学号</th><th>题号 / 判定（置信度）</th></tr>';
      results.forEach(function (rec, i) {
        var v = rec.validated || {};
        var data = (v && v.data) || {};
        var answers = data.answers || [];
        if (!v.ok || !data) {
          html += '<tr><td>#' + (i + 1) + '</td><td>?</td><td style="text-align:left;color:#fca5a5;">未识别到批改痕迹（见④）</td></tr>';
          return;
        }
        if (!answers.length) {
          html += '<tr><td>#' + (i + 1) + '</td><td>' + (data.student_id || "?") + '</td><td style="text-align:left;color:#f5d98a;">未检测到答题卡 / 批改痕迹</td></tr>';
          return;
        }
        answers.forEach(function (a) {
          if ((a.confidence || 0) < 0.7) low++;
          if (a.score === 0 || a.score === 1) validRows++;
        });
        var cells = answers.map(function (a, j) {
          var cls = "cell " + scoreClass(a.score) + ((a.confidence || 0) < 0.7 ? " low" : "");
          return '<td class="' + cls + '" data-i="' + i + '" data-j="' + j + '">' +
            (a.item_id || "?") + "：" + (a.score === null || a.score === undefined ? "空" : a.score) +
            "<br><small>" + Math.round((a.confidence || 0) * 100) + "%</small></td>";
        }).join("");
        html += '<tr><td>#' + (i + 1) + '</td><td>' + (data.student_id || "?") + '</td><td style="text-align:left">' + cells + '</td></tr>';
      });
      if (transportErrors.length) {
        html += '<tr><td colspan="3" style="color:#fca5a5;">推理失败 ' + transportErrors.length + ' 张（明细见下方「④ 任务输出」）</td></tr>';
      }
      html += "</table>";
      $("eyePreview").innerHTML = html;
      $("eyeConfirm").disabled = validRows === 0;
      $("eyeRerun").disabled = low === 0;
      Array.prototype.forEach.call(root.querySelectorAll("td.cell"), function (td) {
        td.addEventListener("click", function () {
          var i = +td.dataset.i, j = +td.dataset.j;
          var a = results[i].validated.data.answers[j];
          a.score = nextScore(a.score);
          a.confidence = 1; // 人工确认
          td.className = "cell " + scoreClass(a.score);
          td.innerHTML = (a.item_id || "?") + "：" + (a.score === null ? "空" : a.score) + "<br><small>100%</small>";
        });
      });
    });
  }

  function download(blob, name) {
    var url = URL.createObjectURL(blob), a = document.createElement("a");
    a.href = url; a.download = name; document.body.appendChild(a); a.click();
    setTimeout(function () { URL.revokeObjectURL(url); a.remove(); }, 1000);
  }

  $("eyeStart").addEventListener("click", function () { startBatch(images); });
  $("eyePause").addEventListener("click", function () { if (jobId) invoke("pause_batch", [jobId], PID); });
  $("eyeResume").addEventListener("click", function () {
    if (!jobId) return;
    invoke("resume_batch", [jobId], PID).then(function (r) {
      if (!r || r.ok === false) { $("eyeProg").textContent = "无法继续：" + ((r && r.error) || "请重新开始"); return; }
      jobStatus = "running";
      setBtns(true);
      poll();
    });
  });
  $("eyeStop").addEventListener("click", function () { if (jobId) invoke("stop_batch", [jobId], PID); });
  $("eyeRerun").addEventListener("click", function () {
    // 收集仍为低置信的图片，重跑这些图片
    var lowIdx = {};
    results.forEach(function (rec, i) {
      var ans = ((rec.validated || {}).data || {}).answers || [];
      if (ans.some(function (a) { return (a.confidence || 0) < 0.7; })) lowIdx[i] = 1;
    });
    var subset = images.filter(function (_, i) { return lowIdx[i]; });
    if (!subset.length) { $("eyeRerun").disabled = true; return; }
    jobId = null; clearInterval(pollTimer);
    startBatch(subset);
  });

  $("eyeConfirm").addEventListener("click", function () {
    var rows = [];
    results.forEach(function (rec) {
      var data = ((rec.validated || {}).data) || {};
      (data.answers || []).forEach(function (a) {
        if (a.score === 0 || a.score === 1)
          rows.push({ student_id: data.student_id || "unknown", item_id: a.item_id,
                      score: a.score, confidence: a.confidence, source: "vlm_eye_of_sleuth" });
      });
    });
    var csv = "student_id,item_id,score,confidence,source\n" +
      rows.map(function (r) { return [r.student_id, r.item_id, r.score, r.confidence, r.source].join(","); }).join("\n");
    download(new Blob([JSON.stringify(rows, null, 2)], { type: "application/json" }), "eye_grading_records.json");
    download(new Blob(["\ufeff" + csv], { type: "text/csv" }), "eye_grading_records.csv");
  });

  refreshModels();
  refreshCap();
  renderFileList();
})();
