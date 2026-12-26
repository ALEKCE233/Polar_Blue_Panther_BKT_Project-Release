/*
 * panel.js —— BKT 灰箱增强模组操作面板（v2.4.1 UI 桥接）
 * ------------------------------------------------------------------
 * 约定：
 *  1. 面板只通过主程序注入的 window.PBPAddon.invoke(addonId, method, args)
 *     调用后端，不直接 fetch 私有地址、不访问主程序状态。
 *  2. 所有 DOM id 以 gb_ / gb 前缀隔离，避免与主程序冲突。
 *  3. 本脚本可能被重复注入，统一用幂等绑定（先标记再绑定）。
 *  4. 中英双语：状态/提示文案随主程序语言选择器（#langSel）联动。
 */
(function () {
  "use strict";
  var ADDON_ID = "pbp.grey_box_addon";

  function $(id) { return document.getElementById(id); }

  // 双语文案：zh / en
  var I18N = {
    zh: {
      state: "当前状态：seed={seed}，alpha={alpha}，mode={mode}",
      readFail: "读取失败：{err}",
      seedInvalid: "种子必须是整数",
      alphaInvalid: "Alpha 必须在 0~1 之间",
      applyFail: "应用失败：{err}",
      noPayload: "无法读取控制台数据：请先在主界面完成学生数据配置。",
      running: "⏳ 灰箱计算中…（受控噪声注入）",
      runFail: "运行失败：{err}",
      resultHead: "灰箱结果（{mode} · seed={seed} · alpha={alpha} · 噪声 {noise}）",
      colSid: "学生",
      colSkill: "组块",
      colP: "掌握概率",
      colGrade: "等级",
      modified: "输出层修改评分：{n} 条",
      elapsed: "耗时：{ms} ms",
      empty: "结果中没有可显示的评分。",
      whiteNote: "白箱模式：结果与主程序标准 BKT 逐位一致。"
    },
    en: {
      state: "Current state: seed={seed}, alpha={alpha}, mode={mode}",
      readFail: "Read failed: {err}",
      seedInvalid: "Seed must be an integer",
      alphaInvalid: "Alpha must be between 0 and 1",
      applyFail: "Apply failed: {err}",
      noPayload: "Cannot read console data: configure students and answers in the main view first.",
      running: "⏳ Running grey-box computation… (controlled noise injection)",
      runFail: "Run failed: {err}",
      resultHead: "Grey-box result ({mode} · seed={seed} · alpha={alpha} · noise {noise})",
      colSid: "Student",
      colSkill: "Skill",
      colP: "Mastery P",
      colGrade: "Grade",
      modified: "Output-layer modified scores: {n}",
      elapsed: "Elapsed: {ms} ms",
      empty: "No scores in the result.",
      whiteNote: "White-box mode: results are bit-identical to the standard BKT engine."
    }
  };
  function fmt(tpl, kv) {
    return String(tpl).replace(/\{(\w+)\}/g, function (_, k) {
      return (kv && kv[k] != null) ? kv[k] : "";
    });
  }
  function lang() {
    var sel = $("langSel");
    var v = sel ? sel.value : "zh";
    return (v === "en") ? "en" : "zh";
  }
  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"]/g, function (ch) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[ch];
    });
  }
  function L(key, kv) { return fmt(I18N[lang()][key], kv); }

  function invoke(method, args) {
    if (!window.PBPAddon || typeof window.PBPAddon.invoke !== "function") {
      return Promise.resolve({ ok: false, error: "PBPAddon bridge unavailable" });
    }
    return window.PBPAddon.invoke(ADDON_ID, method, args || []);
  }

  function setStateText(text, isErr) {
    var box = $("gbState");
    if (!box) return;
    box.textContent = text;
    box.className = "addon-state" + (isErr ? " err" : " ok");
  }

  function refreshState() {
    invoke("get_state").then(function (r) {
      if (!r || !r.ok) { setStateText(L("readFail", { err: ((r && r.error) || "?") }), true); return; }
      var s = r.result || {};
      if ($("gbSeed")) $("gbSeed").value = s.seed;
      if ($("gbAlpha")) $("gbAlpha").value = s.alpha;
      if ($("gbAlphaVal")) $("gbAlphaVal").textContent = Number(s.alpha).toFixed(2);
      if ($("gbMode")) $("gbMode").value = s.mode || "grey_box";
      setStateText(L("state", { seed: s.seed, alpha: s.alpha, mode: s.mode }), false);
    }).catch(function (e) { setStateText(L("readFail", { err: e }), true); });
  }

  function applyParams() {
    var seedInput = $("gbSeed");
    var randomSeed = $("gbRandomSeed");
    var useRandom = randomSeed ? randomSeed.checked : false;
    var alpha = parseFloat(($("gbAlpha") || {}).value);
    var mode = ($("gbMode") || {}).value;
    
    if (!isFinite(alpha) || alpha < 0 || alpha > 1) { setStateText(L("alphaInvalid"), true); return; }

    var seedPromise;
    if (useRandom) {
      // 随机种子：调用后端生成
      seedPromise = invoke("randomize_seed", []);
    } else {
      var seed = parseInt((seedInput || {}).value, 10);
      if (!isFinite(seed)) { setStateText(L("seedInvalid"), true); return; }
      seedPromise = invoke("set_seed", [seed]);
    }

    Promise.all([
      seedPromise,
      invoke("set_alpha", [alpha]),
      invoke("set_mode", [mode])
    ]).then(function () { 
      refreshState(); 
    }).catch(function (e) { 
      setStateText(L("applyFail", { err: e }), true); 
    });
  }

  /* ---- 运行灰箱计算：读取控制台当前 payload，经桥接调用 run，渲染结果 ---- */
  function renderResult(res) {
    var box = $("gbResult");
    if (!box) return;
    var meta = res.grey_box_meta || {};
    var mode = meta.mode || "grey_box";
    var scores = res.scores || [];
    var head = L("resultHead", {
      mode: mode, seed: meta.seed, alpha: meta.alpha,
      noise: meta.noise_level || "0%"
    });
    var html = '<div style="font-weight:700;margin-bottom:6px;">' + esc(head) + "</div>";
    if (mode === "white_box") {
      html += '<div style="margin-bottom:6px;color:#197a45;">' + esc(L("whiteNote")) + "</div>";
    } else if (meta.output_injection) {
      html += '<div style="margin-bottom:6px;color:#a86a10;">'
        + esc(L("modified", { n: meta.output_injection.modified_scores || 0 })) + "</div>";
    }
    if (!scores.length) {
      html += '<div>' + esc(L("empty")) + "</div>";
    } else {
      html += '<table style="width:100%;border-collapse:collapse;font-size:12px;">'
        + '<tr><th style="text-align:left;">' + esc(L("colSid")) + '</th>'
        + '<th style="text-align:left;">' + esc(L("colSkill")) + '</th>'
        + '<th style="text-align:right;">' + esc(L("colP")) + '</th>'
        + '<th style="text-align:left;">' + esc(L("colGrade")) + '</th></tr>';
      scores.forEach(function (s) {
        var p = Number(s.final);
        var pct = (isFinite(p) ? (p * 100).toFixed(1) : "-") + "%";
        html += '<tr>'
          + '<td>' + esc(s.user_id) + '</td>'
          + '<td>' + esc(s.skill) + '</td>'
          + '<td style="text-align:right;">' + esc(pct) + '</td>'
          + '<td>' + esc(s.grade_label || s.grade || "") + '</td></tr>';
      });
      html += "</table>";
    }
    if (meta.timing_ms && meta.timing_ms.total != null) {
      html += '<div style="margin-top:6px;color:#7d8fa3;">'
        + esc(L("elapsed", { ms: meta.timing_ms.total })) + "</div>";
    }
    box.innerHTML = html;
    box.className = "addon-state ok";
  }

  function runGrey() {
    var box = $("gbResult");
    if (box) { box.textContent = L("running"); box.className = "addon-state"; }
    var payload = null;
    try {
      if (typeof window.buildPayload !== "function") { throw new Error("buildPayload unavailable"); }
      payload = window.buildPayload();
    } catch (e) {
      if (box) { box.textContent = L("noPayload"); box.className = "addon-state err"; }
      return;
    }
    invoke("run", [payload]).then(function (r) {
      if (!r || !r.ok) {
        if (box) { box.textContent = L("runFail", { err: (r && r.error) || "?" }); box.className = "addon-state err"; }
        return;
      }
      renderResult(r.result || {});
    }).catch(function (e) {
      if (box) { box.textContent = L("runFail", { err: String(e) }); box.className = "addon-state err"; }
    });
  }

  function bind() {
    var alpha = $("gbAlpha");
    var alphaVal = $("gbAlphaVal");
    if (alpha && alphaVal) {
      alpha.addEventListener("input", function () {
        alphaVal.textContent = Number(alpha.value).toFixed(2);
      });
    }
    var apply = $("gbApply");
    if (apply && !apply.dataset.gbBound) {
      apply.dataset.gbBound = "1";
      apply.addEventListener("click", applyParams);
    }
    var refresh = $("gbRefresh");
    if (refresh && !refresh.dataset.gbBound) {
      refresh.dataset.gbBound = "1";
      refresh.addEventListener("click", refreshState);
    }
    var run = $("gbRun");
    if (run && !run.dataset.gbBound) {
      run.dataset.gbBound = "1";
      run.addEventListener("click", runGrey);
    }
    // 随机种子勾选框：勾选后种子输入框变灰
    var randomSeed = $("gbRandomSeed");
    var seedInput = $("gbSeed");
    if (randomSeed && seedInput && !randomSeed.dataset.gbBound) {
      randomSeed.dataset.gbBound = "1";
      randomSeed.addEventListener("change", function () {
        seedInput.disabled = this.checked;
        seedInput.style.opacity = this.checked ? "0.5" : "1";
      });
    }
    // 主程序切换语言时同步刷新状态行。
    // 面板会被反复注入/销毁，用「最新面板覆盖全局刷新函数 + 全局仅绑定一次」
    // 的方式避免重复监听，且总能调到当前面板的刷新逻辑。
    window.__gbRefreshState = refreshState;
    var sel = $("langSel");
    if (sel && !window.__gbLangBound) {
      window.__gbLangBound = true;
      sel.addEventListener("change", function () {
        if (document.getElementById("gbState") && typeof window.__gbRefreshState === "function") {
          window.__gbRefreshState();
        }
      });
    }
    refreshState();
  }

  // DOM 已在脚本注入前就位，直接绑定
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", bind);
  } else {
    bind();
  }
})();
