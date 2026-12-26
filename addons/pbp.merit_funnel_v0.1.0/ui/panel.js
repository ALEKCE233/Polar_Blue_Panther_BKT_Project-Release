/*
 * panel.js —— 卓越漏斗 Merit-Funnel 操作面板（v2.4.2 UI 桥接）
 * ------------------------------------------------------------------
 * 约定：
 *  1. 只通过主程序注入的 window.PBPAddon 桥接：
 *       invoke(...) 调后端校验/物化；hostConsole() 读主控底稿；
 *       importToBkt(snapshot) 受控写入主控。
 *     不直接 fetch 私有地址、不直接改主程序 state、不操作其它模组 UI。
 *  2. 所有 DOM id 以 mf 前缀隔离；脚本可能被重复注入，统一幂等绑定。
 *  3. 中英双语：随主程序语言选择器（#langSel）联动。
 */
(function () {
  "use strict";
  // 脚本被重复注入时，复用已存活闭包（同一模型/监听器），只重渲染，不重复绑定
  if (window.__MF_PANEL__) { window.__MF_PANEL__.refresh(); return; }
  window.__MF_PANEL_BOOTED__ = true;

  var ADDON_ID = "pbp.merit_funnel";
  var DIM_CAP = 256;
  var LS_KEY = "pbp_merit_funnel_plan_v010";

  var I18N = {
    zh: {
      baseNot: "尚未导入主控底稿。",
      baseOk: "已读取主控底稿：{n} 名学生，{m} 个组块：{names}",
      baseFail: "读取主控底稿失败：{err}",
      noBridge: "主程序桥接不可用（hostConsole/importToBkt 缺失），请确认主程序为 v2.4.2+。",
      groupPh: "新增组块名称",
      groups: "组块目录（{n}）",
      groupUsed: "（已被维度引用，删除会使相关维度变为未挂组块）",
      qTitle: "大题 {i}",
      qno: "题号",
      qtitlePh: "大题标题（可选）",
      dimLabel: "维度",
      qtype: "题型",
      score: "分值",
      opts: "选项数",
      mode: "选择类型",
      group: "挂组块",
      groupPick: "— 选择组块 —",
      addDim: "＋ 维度",
      delDim: "✕",
      delQ: "删除大题",
      addQ: "＋ 添加大题",
      dimCount: "维度 {n}/256",
      capReached: "已达每题 256 维度上限",
      typeChoice: "选择", typeBlank: "填空", typeJudge: "判断", typeShort: "简答", typeWriting: "写作",
      modeSingle: "单选", modeMulti: "多选", modeIndef: "不定项",
      previewNone: "尚未生成预览。",
      errorsTitle: "⛔ 校验错误：",
      warnsTitle: "⚠️ 提醒：",
      projA: "投影 A · 教师视图（纵向对齐，●=考 / —=不考）",
      projB: "投影 B · BKT 视图（每组块连续观测序列，按题号顺序）",
      seqEmpty: "（无）",
      importNone: "尚未导入。",
      chooseMode: "导入模式",
      importBtn: "⤒ 一键导入 BKT",
      append: "追加", replace: "覆盖",
      confirmReplace: "覆盖模式将清空主控现有全部组块/项，仅按本卷重建，且不可恢复。确定继续？",
      importOk: "✅ 已导入：{mode}，{mods} 个组块，共 {items} 个观测项，学生 {n} 名。请到主控“配置表”查看，随后录入 0/1 作答。",
      importFail: "导入失败：{err}",
      matFail: "物化失败：{err}",
      needFix: "请先修正校验错误再导入。",
      twoGroups: "请先建立至少一个知识组块。",
      emptyPlan: "请先添加大题与维度。",
      clearCfm: "确定清空整份拆题计划吗？"
    },
    en: {
      baseNot: "No console draft imported yet.",
      baseOk: "Console draft read: {n} students, {m} groups: {names}",
      baseFail: "Failed to read console draft: {err}",
      noBridge: "Host bridge unavailable (hostConsole/importToBkt missing). Need console v2.4.2+.",
      groupPh: "New group name",
      groups: "Skill groups ({n})",
      groupUsed: " (referenced by dimensions; removing leaves those dimensions unassigned)",
      qTitle: "Question {i}",
      qno: "No.",
      qtitlePh: "Question title (optional)",
      dimLabel: "Dim",
      qtype: "Type",
      score: "Score",
      opts: "Options",
      mode: "Choice",
      group: "Group",
      groupPick: "— pick group —",
      addDim: "＋ Dimension",
      delDim: "✕",
      delQ: "Delete",
      addQ: "＋ Add question",
      dimCount: "Dims {n}/256",
      capReached: "Reached 256 dimensions per question",
      typeChoice: "Choice", typeBlank: "Blank", typeJudge: "Judge", typeShort: "Short", typeWriting: "Writing",
      modeSingle: "Single", modeMulti: "Multi", modeIndef: "Any",
      previewNone: "No preview yet.",
      errorsTitle: "⛔ Validation errors:",
      warnsTitle: "⚠️ Warnings:",
      projA: "Projection A · Teacher view (aligned; ●=tested / —=not tested)",
      projB: "Projection B · BKT view (continuous observation sequence per group, by question order)",
      seqEmpty: "(none)",
      importNone: "Not imported yet.",
      chooseMode: "Import mode",
      importBtn: "⤒ Import into BKT",
      append: "Append", replace: "Replace",
      confirmReplace: "Replace mode will wipe ALL current groups/items and rebuild only from this paper. Continue?",
      importOk: "✅ Imported: {mode}, {mods} groups, {items} observation items, {n} students. Check the main Config sheet, then enter 0/1 answers.",
      importFail: "Import failed: {err}",
      matFail: "Materialize failed: {err}",
      needFix: "Fix validation errors before importing.",
      twoGroups: "Create at least one skill group first.",
      emptyPlan: "Add a question and dimensions first.",
      clearCfm: "Clear the whole funnel plan?"
    }
  };
  var QTYPE_KEYS = [
    ["choice", "typeChoice"], ["blank", "typeBlank"], ["judge", "typeJudge"],
    ["short", "typeShort"], ["writing", "typeWriting"]
  ];

  function $(id) { return document.getElementById(id); }
  function lang() { var s = $("langSel"); var v = s ? s.value : "zh"; return v === "en" ? "en" : "zh"; }
  function L(k, kv) {
    var t = (I18N[lang()] && I18N[lang()][k]) || I18N.zh[k] || "";
    return String(t).replace(/\{(\w+)\}/g, function (_, k) { return (kv && kv[k] != null) ? kv[k] : ""; });
  }
  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c];
    });
  }

  function invoke(method, args) {
    if (!window.PBPAddon || typeof window.PBPAddon.invoke !== "function") {
      return Promise.resolve({ ok: false, error: "PBPAddon bridge unavailable" });
    }
    return window.PBPAddon.invoke(ADDON_ID, method, args || []);
  }

  // 注入少量模组专用样式（幂等）
  (function injectStyle() {
    if (document.getElementById("mfStyle")) return;
    var st = document.createElement("style");
    st.id = "mfStyle";
    st.textContent =
      ".mf-chips{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0;}" +
      ".mf-chip{display:inline-flex;align-items:center;gap:6px;background:#eef3fb;border:1px solid #c7d6ee;" +
      "border-radius:14px;padding:2px 8px;font-size:12px;color:#1f3a68;}" +
      ".mf-chip b{font-weight:600;}" +
      ".mf-chip span.x{cursor:pointer;color:#b0403a;font-weight:700;}" +
      ".mf-q{border:1px solid #d7dfec;border-radius:8px;padding:8px;margin:8px 0;background:#fbfcfe;}" +
      ".mf-q-head{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-bottom:6px;}" +
      ".mf-q-head input[type=text]{flex:1;min-width:120px;}" +
      ".mf-dim{display:grid;grid-template-columns:54px 96px 64px 1fr 110px 26px;gap:6px;align-items:center;" +
      "padding:4px 0;border-top:1px dashed #e3e8f1;font-size:12px;}" +
      ".mf-dim-head{display:grid;grid-template-columns:54px 96px 64px 1fr 110px 26px;gap:6px;align-items:center;font-size:12px;color:#667;margin-top:2px;}" +
      ".mf-dim-head span{color:#667;}" +
      ".mf-dim select,.mf-dim input{width:100%;box-sizing:border-box;}" +
      ".mf-dim .mf-dim-extra{grid-column:1 / span 6;display:flex;gap:8px;align-items:center;}" +
      ".mf-dim .mf-bad{outline:2px solid #d9534f;}" +
      ".mf-addim{margin-top:6px;}" +
      ".mf-table{border-collapse:collapse;font-size:12px;max-width:100%;}" +
      ".mf-table th,.mf-table td{border:1px solid #d7dfec;padding:2px 6px;text-align:center;white-space:nowrap;}" +
      ".mf-table th{background:#f1f5fb;position:sticky;top:0;}" +
      ".mf-scroll{overflow:auto;max-height:260px;border:1px solid #e3e8f1;border-radius:6px;margin:4px 0;}" +
      ".mf-seq{margin:4px 0;font-size:12px;}" +
      ".mf-seq .g{font-weight:600;color:#1f3a68;}" +
      ".mf-step{display:inline-block;background:#eef3fb;border:1px solid #c7d6ee;border-radius:6px;" +
      "padding:1px 6px;margin:2px;color:#1f3a68;}" +
      ".mf-err{color:#b03a36;font-size:12px;}" +
      ".mf-warn{color:#8a5a12;font-size:12px;}";
    document.head.appendChild(st);
  })();

  // ---------------- 数据模型 ----------------
  var model = { groups: [], questions: [] };
  var cachedBase = null;

  function defaultDim() {
    return { label: "(1)", qtype: "choice", score: 2, group: "", options: 4, mode: "single" };
  }
  function newQuestion(i) {
    return { qno: String(i), title: "", dimensions: [defaultDim()] };
  }

  function saveLocal() {
    try { localStorage.setItem(LS_KEY, JSON.stringify(model)); } catch (e) {}
  }
  function loadLocal() {
    try {
      var raw = localStorage.getItem(LS_KEY);
      if (raw) {
        var d = JSON.parse(raw);
        if (d && Array.isArray(d.groups) && Array.isArray(d.questions)) {
          model = d;
          return true;
        }
      }
    } catch (e) {}
    return false;
  }

  // 从 DOM 回收所有输入到 model（在结构变更/预览前调用）
  function hydrate() {
    var qRoot = $("mfQuestions");
    if (!qRoot) return;
    var qs = qRoot.querySelectorAll(".mf-q");
    var out = [];
    qs.forEach(function (qel) {
      var qi = +qel.getAttribute("data-qi");
      var q = {
        qno: (qel.querySelector(".mf-qno") || {}).value || String(qi + 1),
        title: (qel.querySelector(".mf-qtitle") || {}).value || "",
        dimensions: []
      };
      qel.querySelectorAll(".mf-dim").forEach(function (drow) {
        if (!drow.querySelector(".mf-dlabel")) return;  // 跳过表头行
        var di = +drow.getAttribute("data-di");
        var d = {
          label: (drow.querySelector(".mf-dlabel") || {}).value || "",
          qtype: (drow.querySelector(".mf-dqtype") || {}).value || "choice",
          score: parseFloat((drow.querySelector(".mf-dscore") || {}).value) || 0,
          group: (drow.querySelector(".mf-dgroup") || {}).value || "",
          options: parseInt((drow.querySelector(".mf-dopts") || {}).value, 10) || 4,
          mode: (drow.querySelector(".mf-dmode") || {}).value || "single"
        };
        q.dimensions.push(d);
      });
      out.push(q);
    });
    model.questions = out;
  }

  // ---------------- 渲染 ----------------
  function renderGroups() {
    var box = $("mfGroupChips");
    if (!box) return;
    var used = {};
    model.questions.forEach(function (q) {
      q.dimensions.forEach(function (d) { if (d.group) used[d.group] = (used[d.group] || 0) + 1; });
    });
    box.innerHTML = model.groups.length
      ? model.groups.map(function (g, i) {
          var n = used[g] || 0;
          return '<span class="mf-chip" title="' + esc(L("groupUsed")) + '">' +
            '<b>' + esc(g) + '</b><i>' + n + '</i><span class="x" data-act="delgroup" data-i="' + i + '">✕</span></span>';
        }).join("")
      : '<span class="addon-hint" style="margin:0;">—</span>';
    var title = box.previousElementSibling;
  }

  function groupOptions(sel) {
    var h = '<option value="">' + esc(L("groupPick")) + '</option>';
    model.groups.forEach(function (g) {
      h += '<option value="' + esc(g) + '"' + (g === sel ? " selected" : "") + '>' + esc(g) + '</option>';
    });
    return h;
  }
  function qtypeOptions(sel) {
    return QTYPE_KEYS.map(function (p) {
      return '<option value="' + p[0] + '"' + (p[0] === sel ? " selected" : "") + '>' + esc(L(p[1])) + '</option>';
    }).join("");
  }

  function renderQuestions() {
    var root = $("mfQuestions");
    if (!root) return;
    root.innerHTML = model.questions.map(function (q, qi) {
      var dims = q.dimensions.map(function (d, di) {
        var extra = d.qtype === "choice"
          ? '<span class="mf-dim-extra">' +
              '<label>' + esc(L("opts")) + ' <input type="number" min="2" max="8" class="mf-dopts" value="' + esc(d.options) + '" style="width:64px;"></label>' +
              '<label>' + esc(L("mode")) + ' <select class="mf-dmode">' +
                ['single', 'multi', 'indef'].map(function (mm) {
                  return '<option value="' + mm + '"' + (mm === d.mode ? " selected" : "") + '>' + esc(L("mode" + mm.charAt(0).toUpperCase() + mm.slice(1))) + '</option>';
                }).join("") +
              '</select></label></span>'
          : "";
        var bad = d.group ? "" : " mf-bad";
        return '<div class="mf-dim" data-di="' + di + '">' +
          '<input type="text" class="mf-dlabel" value="' + esc(d.label) + '" title="' + esc(L("dimLabel")) + '">' +
          '<select class="mf-dqtype" title="' + esc(L("qtype")) + '">' + qtypeOptions(d.qtype) + '</select>' +
          '<input type="number" min="0" step="0.5" class="mf-dscore" value="' + esc(d.score) + '" title="' + esc(L("score")) + '">' +
          '<select class="mf-dgroup' + bad + '" title="' + esc(L("group")) + '">' + groupOptions(d.group) + '</select>' +
          '<span></span>' +
          '<span class="x" data-act="deldim" style="cursor:pointer;color:#b0403a;text-align:center;">' + esc(L("delDim")) + '</span>' +
          extra +
        '</div>';
      }).join("");
      var capReached = q.dimensions.length >= DIM_CAP;
      return '<div class="mf-q" data-qi="' + qi + '">' +
        '<div class="mf-q-head">' +
          '<label style="font-weight:600;">' + esc(L("qTitle", { i: qi + 1 })) + '</label>' +
          '<input type="text" class="mf-qno" value="' + esc(q.qno) + '" style="width:64px;" title="' + esc(L("qno")) + '">' +
          '<input type="text" class="mf-qtitle" value="' + esc(q.title) + '" placeholder="' + esc(L("qtitlePh")) + '">' +
          '<button type="button" class="btn cfg-btn" data-act="delq">' + esc(L("delQ")) + '</button>' +
        '</div>' +
        '<div class="mf-dim-head">' +
          '<span>' + esc(L("dimLabel")) + '</span><span>' + esc(L("qtype")) + '</span><span>' + esc(L("score")) + '</span>' +
          '<span>' + esc(L("group")) + '</span><span></span><span></span></div>' +
        dims +
        '<button type="button" class="btn cfg-btn mf-addim" data-act="adddim" ' + (capReached ? "disabled" : "") + '>' +
          (capReached ? esc(L("capReached")) : esc(L("addDim"))) +
          '　<span style="opacity:.7;">' + esc(L("dimCount", { n: q.dimensions.length })) + '</span></button>' +
      '</div>';
    }).join("");
  }

  function renderAll() {
    renderGroups();
    renderQuestions();
  }

  // ---------------- 预览（双投影） ----------------
  var previewTimer = null;
  function buildPlan() {
    hydrate();
    return {
      paper: { title: "", subject: "" },
      groups: model.groups.slice(),
      questions: model.questions
    };
  }
  function schedulePreview() {
    if (previewTimer) clearTimeout(previewTimer);
    previewTimer = setTimeout(runPreview, 280);
  }
  function runPreview() {
    // v2.4.3 fix：定时器回调时面板可能已被切换为其它 Addon，
    // 此时 mfValidateState 等元素已不在 DOM。先做归属校验，避免
    // TypeError: Cannot set properties of null (setting 'className')。
    var body = $("addonPaneBody");
    if (!body || body.dataset.rendered !== ADDON_ID || !$("mfValidateState")) return;
    var st = $("mfValidateState");
    if (!model.questions.length || model.questions.every(function (q) { return !q.dimensions.length; })) {
      st.className = "addon-state"; st.textContent = L("previewNone");
      $("mfProjA").innerHTML = ""; $("mfProjB").innerHTML = "";
      return;
    }
    var plan = buildPlan();
    var base = cachedBase || { nStudents: 80, modules: [] };
    invoke("materialize", [plan, base, "append"]).then(function (r) {
      // v2.4.3 fix：异步回调时面板可能已被切换为其它 Addon，
      // 此时 st/mfProjA/mfProjB 已不在 DOM，必须重新校验。
      var body2 = $("addonPaneBody");
      if (!body2 || body2.dataset.rendered !== ADDON_ID || !$("mfValidateState")) return;
      if (!r.ok) {
        st.className = "addon-state err";
        st.textContent = L("matFail", { err: r.error || "?" });
        return;
      }
      var res = r.result || {};
      if (!res.ok) {
        var errs = res.errors || [];
        var warns = res.summary ? res.summary.warnings : [];
        st.className = "addon-state err";
        st.innerHTML = '<div class="mf-err">' + esc(L("errorsTitle")) + '</div>' +
          errs.map(function (e) { return '<div class="mf-err">• ' + esc(e) + '</div>'; }).join("") +
          (warns && warns.length ? '<div class="mf-warn">' + esc(L("warnsTitle")) + '</div>' +
            warns.map(function (w) { return '<div class="mf-warn">• ' + esc(w) + '</div>'; }).join("") : "");
        $("mfProjA").innerHTML = ""; $("mfProjB").innerHTML = "";
        return;
      }
      var proj = res.projection || {};
      var groups = proj.group_order || [];
      var matrix = proj.matrix || [];
      var seqs = proj.sequences || {};
      var warnHtml = (res.summary && res.summary.warnings && res.summary.warnings.length)
        ? res.summary.warnings.map(function (w) { return '<div class="mf-warn">• ' + esc(w) + '</div>'; }).join("") : "";
      st.className = "addon-state ok";
      st.innerHTML = "✅ " + groups.length + " groups / " + matrix.length + " dims" + (lang() === "zh"
        ? "（组块/维度）" : "") + warnHtml;

      // 投影 A：维度行 × 组块列
      var a = '<div style="font-weight:600;margin:6px 0 2px;">' + esc(L("projA")) + '</div><div class="mf-scroll"><table class="mf-table"><thead><tr>' +
        '<th>' + esc(L("dimLabel")) + '</th>' + groups.map(function (g) { return '<th>' + esc(g) + '</th>'; }).join("") +
        '</tr></thead><tbody>';
      matrix.forEach(function (row) {
        a += '<tr><td title="' + esc(row.qtype) + '">Q' + esc(row.qno) + esc(row.label) + '</td>';
        groups.forEach(function (g) {
          a += '<td>' + (g === row.group ? "●" : "—") + '</td>';
        });
        a += '</tr>';
      });
      a += '</tbody></table></div>';
      $("mfProjA").innerHTML = a;

      // 投影 B：每组块连续观测序列
      var b = '<div style="font-weight:600;margin:8px 0 2px;">' + esc(L("projB")) + '</div>';
      groups.forEach(function (g) {
        var seq = seqs[g] || [];
        b += '<div class="mf-seq"><span class="g">' + esc(g) + '（' + seq.length + '）→</span> ' +
          (seq.length
            ? seq.map(function (s, i) {
                return '<span class="mf-step" title="' + esc(s.qtype) + '">' + esc(s.source) + '</span>' +
                  (i < seq.length - 1 ? " → " : "");
              }).join("")
            : esc(L("seqEmpty"))) +
        '</div>';
      });
      $("mfProjB").innerHTML = b;
    });
  }

  // ---------------- 主控底稿 / 导入 ----------------
  function importBase() {
    var st = $("mfBaseState");
    if (!window.PBPAddon || typeof window.PBPAddon.hostConsole !== "function") {
      st.className = "addon-state err"; st.textContent = L("noBridge"); return;
    }
    var base = window.PBPAddon.hostConsole();
    if (!base || !base.ok) {
      st.className = "addon-state err"; st.textContent = L("baseFail", { err: (base && base.error) || "?" }); return;
    }
    cachedBase = base;
    var added = 0;
    (base.modules || []).forEach(function (m) {
      if (m.name && model.groups.indexOf(m.name) < 0) { model.groups.push(m.name); added++; }
    });
    st.className = "addon-state ok";
    st.textContent = L("baseOk", { n: base.nStudents, m: (base.modules || []).length,
      names: (base.modules || []).map(function (m) { return m.name; }).join(", ") });
    saveLocal(); renderAll(); schedulePreview();
  }

  function doImport() {
    hydrate(); saveLocal();
    if (!window.PBPAddon || typeof window.PBPAddon.importToBkt !== "function") {
      var st0 = $("mfImportState"); st0.className = "addon-state err"; st0.textContent = L("noBridge"); return;
    }
    if (!model.groups.length) { alert(L("twoGroups")); return; }
    if (!model.questions.length || !model.questions.some(function (q) { return q.dimensions.length; })) {
      alert(L("emptyPlan")); return;
    }
    var mode = $("mfImportMode").value === "replace" ? "replace" : "append";
    // 取最新主控底稿
    var base = { nStudents: cachedBase ? cachedBase.nStudents : 80, modules: [] };
    if (window.PBPAddon.hostConsole) {
      var b = window.PBPAddon.hostConsole();
      if (b && b.ok) { cachedBase = b; base = b; }
    }
    var plan = buildPlan();
    invoke("materialize", [plan, base, mode]).then(function (r) {
      if (!r.ok) { setImportErr(L("matFail", { err: r.error || "?" })); return; }
      var res = r.result || {};
      if (!res.ok) { setImportErr(L("needFix") + " " + (res.errors || []).join("；")); return; }
      if (mode === "replace" && !confirm(L("confirmReplace"))) return;
      var applied = window.PBPAddon.importToBkt(res.snapshot);
      var st = $("mfImportState");
      if (!applied || !applied.ok) {
        st.className = "addon-state err";
        st.textContent = L("importFail", { err: (applied && applied.error) || "?" });
        return;
      }
      st.className = "addon-state ok";
      st.textContent = L("importOk", {
        mode: mode === "replace" ? L("replace") : L("append"),
        mods: applied.moduleCount, items: applied.itemCount, n: applied.nStudents
      });
    });
  }
  function setImportErr(msg) {
    var st = $("mfImportState"); st.className = "addon-state err"; st.textContent = msg;
  }

  // ---------------- 事件绑定（事件委托，幂等） ----------------
  function onClick(e) {
    var t = e.target.closest ? e.target.closest("[data-act]") : null;
    if (!t) return;
    var act = t.getAttribute("data-act");
    hydrate();
    if (act === "addgroup") {
      var inp = $("mfNewGroup");
      var name = (inp.value || "").trim();
      if (name && model.groups.indexOf(name) < 0) { model.groups.push(name); inp.value = ""; saveLocal(); renderAll(); schedulePreview(); }
    } else if (act === "delgroup") {
      var i = +t.getAttribute("data-i");
      model.groups.splice(i, 1); saveLocal(); renderAll(); schedulePreview();
    } else if (act === "addq") {
      model.questions.push(newQuestion(model.questions.length + 1)); saveLocal(); renderAll(); schedulePreview();
    } else if (act === "delq") {
      var qel = t.closest(".mf-q"); var qi = +qel.getAttribute("data-qi");
      model.questions.splice(qi, 1); saveLocal(); renderAll(); schedulePreview();
    } else if (act === "adddim") {
      var q2 = t.closest(".mf-q"); var qi2 = +q2.getAttribute("data-qi");
      if (model.questions[qi2].dimensions.length < DIM_CAP) {
        model.questions[qi2].dimensions.push(defaultDim());
        // 自动顺延维度标签
        var arr = model.questions[qi2].dimensions;
        arr[arr.length - 1].label = "(" + arr.length + ")";
        saveLocal(); renderAll(); schedulePreview();
      }
    } else if (act === "deldim") {
      var q3 = t.closest(".mf-q"); var qi3 = +q3.getAttribute("data-qi");
      var drow = t.closest(".mf-dim"); var di = +drow.getAttribute("data-di");
      model.questions[qi3].dimensions.splice(di, 1); saveLocal(); renderAll(); schedulePreview();
    } else if (act === "clear") {
      if (confirm(L("clearCfm"))) {
        model = { groups: model.groups, questions: [] };
        saveLocal(); renderAll(); schedulePreview();
      }
    } else if (act === "importbase") {
      importBase();
    } else if (act === "import") {
      doImport();
    }
  }
  function onInput() { hydrate(); saveLocal(); schedulePreview(); }

  // 把当前模型渲染到（已注入的）面板；面板未注入则返回 false
  function renderIntoPanel() {
    var body = $("addonPaneBody");
    if (!body || body.dataset.rendered !== ADDON_ID || !$("mfQuestions")) return false;
    if (!model.questions.length && !model.groups.length) {
      if (!loadLocal()) model = { groups: [], questions: [newQuestion(1)] };
    }
    renderAll();
    schedulePreview();
    var bs = $("mfBaseState"); if (bs) { bs.className = "addon-state"; bs.textContent = L("baseNot"); }
    var is = $("mfImportState"); if (is) { is.className = "addon-state"; is.textContent = L("importNone"); }
    return true;
  }

  // 全局 document 监听器只挂一次（面板重新注入时复用）
  if (!window.__MF_LISTENERS__) {
    window.__MF_LISTENERS__ = true;
    document.addEventListener("click", function (e) {
      var body = $("addonPaneBody");
      if (body && body.dataset.rendered === ADDON_ID) onClick(e);
    });
    document.addEventListener("input", function (e) {
      var body = $("addonPaneBody");
      if (body && body.dataset.rendered === ADDON_ID && body.contains(e.target)) onInput();
    });
    document.addEventListener("change", function (e) {
      var body = $("addonPaneBody");
      if (body && body.dataset.rendered === ADDON_ID && body.contains(e.target)) {
        hydrate(); saveLocal(); renderAll(); schedulePreview();
      }
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Enter" && e.target && e.target.id === "mfNewGroup") {
        e.preventDefault();
        var t = $("mfAddGroupBtn") || document.querySelector("[data-act=addgroup]");
        if (t) t.click();
      }
    });
    // 语言切换后重渲染动态内容（面板静态标题本身已是中英双语）
    var langSel = $("langSel");
    if (langSel) langSel.addEventListener("change", function () {
      var body = $("addonPaneBody");
      if (body && body.dataset.rendered === ADDON_ID) { hydrate(); renderAll(); schedulePreview(); }
    });
  }

  // 暴露给“脚本被重新注入”的场景：复用已存活闭包，重新渲染同一面板
  window.__MF_PANEL__ = {
    refresh: function () {
      if (renderIntoPanel()) return true;
      setTimeout(function () { renderIntoPanel(); }, 150);
      return true;
    }
  };

  // 面板注入是异步的，轮询直到渲染成功
  (function waitPanel() {
    if (!renderIntoPanel()) setTimeout(waitPanel, 120);
  })();
})();
