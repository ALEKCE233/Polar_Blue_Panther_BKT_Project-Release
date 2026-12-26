/*
 * panel.js — Panther-Paw 采集台（宿主） v2
 * 只通过 window.PBPAddon.invoke 调用后端；名册/模板/手动网格在前端维护，
 * 归一化与导出交给宿主后端；子通道（OMR/Excel/阅卷台）通过 window.PawStation 汇入。
 * v2：白底黑字；新增学生自动延续学号；答题卡模板移入独立编辑窗口，
 *     支持选择/填空/判断/简答/写作五类题型并仿通用答题卡形制实时预览、打印。
 */
(function () {
  "use strict";
  var HOST = "pbp.panther_paw";
  var ROOT_SEL = '[data-addon="pbp.panther_paw"]';
  var root = null;
  var LS = "pbp_paw_station_v2";

  function $(id) { return root ? root.querySelector("#" + id) : null; }
  function esc(x) {
    return String(x == null ? "" : x).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  function meta() { return (window.PBPAddon && window.PBPAddon.currentMeta()) || {}; }
  function invoke(method, args, plugin) {
    return window.PBPAddon.invoke(HOST, method, args || [], {}, plugin || null).then(function (r) {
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

  /* ---------- 题型元数据 ---------- */
  var TYPES = [
    { v: "choice", zh: "选择题", en: "Choice" },
    { v: "blank", zh: "填空题", en: "Blank" },
    { v: "judge", zh: "判断题", en: "Judge" },
    { v: "short", zh: "简答题", en: "Short" },
    { v: "write", zh: "写作题", en: "Writing" }
  ];
  var TYPE_ZH = { choice: "选择", blank: "填空", judge: "判断", short: "简答", write: "写作" };
  function clamp(n, lo, hi, d) {
    n = parseInt(n, 10); if (isNaN(n)) n = d; return Math.max(lo, Math.min(hi, n));
  }
  function makeItem(type, item_id) {
    var it = {
      item_id: item_id || "",
      type: type, score: 2,
      options: [], choice_mode: "single", answer: "",
      blank_count: 1, line_len: 18, judge_line: false, judge_line_len: 18,
      answer_rows: 4, images: [],
      paper: "square", paper_rows: 12, paper_cols: 20, note: "",
      module_id: ""
    };
    if (type === "choice") { it.options = ["A", "B", "C", "D"]; it.score = 2; }
    if (type === "judge") { it.options = ["√", "×"]; it.score = 1; }
    if (type === "blank") { it.score = 2; }
    if (type === "short") { it.score = 6; }
    if (type === "write") { it.score = 25; }
    return it;
  }
  /* 旧 v1 题目（opts 字符串/kind）迁移 */
  function convertItem(old) {
    var opts = String(old.opts || "").split(/[,，\s]+/).filter(Boolean);
    var isJudge = opts.length === 2 && opts.indexOf("√") >= 0 && opts.indexOf("×") >= 0;
    var type = old.kind === "subjective" ? "short" : (isJudge ? "judge" : "choice");
    var it = makeItem(type, old.item_id);
    if (type === "choice") it.options = opts.length ? opts : ["A", "B", "C", "D"];
    it.answer = old.answer || "";
    return it;
  }

  /* ---------- 共享状态（挂到 window，切通道不丢） ---------- */
  var st = null;
  function defaultHdr() {
    return { subject: "考试通用答题卡", test_name: "", class_name: "", date: "",
      columns: 4, blank_per_row: 1, sid_digits: 2 };
  }
  function loadState() {
    if (window.PawStation && window.PawStation._state) return window.PawStation._state;
    var base = {
      hdr: defaultHdr(),
      roster: [], items: [], manual: {}, rows: [], grading: [], assessment: "assessment"
    };
    function apply(raw) {
      try {
        var x = JSON.parse(raw);
        ["roster", "manual", "rows", "grading", "assessment"].forEach(function (k) { if (k in x) base[k] = x[k]; });
        if (x.hdr) Object.keys(base.hdr).forEach(function (k) { if (k in x.hdr) base.hdr[k] = x.hdr[k]; });
        if (x.items && x.items.length) {
          base.items = x.items.map(function (it, i) {
            if (it.type) return Object.assign(makeItem(it.type, it.item_id), it);
            return convertItem(Object.assign({ item_id: "Q" + (i + 1) }, it));
          });
        }
      } catch (e) {}
    }
    try {
      var raw2 = localStorage.getItem(LS);
      if (raw2) apply(raw2);
      else {
        var old = localStorage.getItem("pbp_paw_station_v1");
        if (old) apply(old);
      }
    } catch (e) {}
    return base;
  }
  function saveState() {
    try {
      // 图片为 dataURL，可能超出 localStorage 配额：超限则剥离图片再存
      var payload = {
        hdr: st.hdr, roster: st.roster, items: st.items, manual: st.manual,
        rows: st.rows, grading: st.grading, assessment: st.assessment
      };
      try { localStorage.setItem(LS, JSON.stringify(payload)); }
      catch (e) {
        var slim = JSON.parse(JSON.stringify(payload));
        slim.items.forEach(function (it) { it.images = []; });
        localStorage.setItem(LS, JSON.stringify(slim));
      }
    } catch (e) {}
  }

  /* ---------- 学号自动顺延 ---------- */
  function nextSid(roster) {
    var re = /^([A-Za-z]*)(\d+)$/;
    var pref = null, nums = {}, width = 2;
    var parsed = roster.map(function (s) { var m = re.exec(String(s || "").trim()); return m ? { p: m[1], n: +m[2], w: m[2].length } : null; });
    for (var i = parsed.length - 1; i >= 0; i--) { if (parsed[i]) { pref = parsed[i].p; break; } }
    if (pref === null) {
      var pc = {};
      parsed.forEach(function (o) { if (o) pc[o.p] = (pc[o.p] || 0) + 1; });
      var ks = Object.keys(pc);
      pref = ks.length ? ks.sort(function (a, b) { return pc[b] - pc[a]; })[0] : "";
    }
    parsed.forEach(function (o) { if (o && o.p === pref) { nums[o.n] = 1; if (o.w > width) width = o.w; } });
    for (var j = parsed.length - 1; j >= 0; j--) { if (parsed[j] && parsed[j].p === pref) { width = parsed[j].w; break; } }
    var v = 1;
    while (nums[v]) v++;
    var s = String(v);
    if (s.length < width) while (s.length < width) s = "0" + s;
    var sid = pref + s;
    while (roster.indexOf(sid) >= 0) { v++; sid = pref + String(v); }
    return sid;
  }

  /* ---------- 名册 ---------- */
  function renderRoster() {
    var box = $("pwRoster"); if (!box) return;
    var html = st.roster.map(function (sid, i) {
      return '<div class="row" data-r="' + i + '"><span style="width:22px;color:#8a97ab;">' + (i + 1) + '</span>' +
        '<input type="text" class="rsid" value="' + esc(sid) + '" placeholder="学号，如 01 / A01 / 1024" style="flex:1;min-width:180px;">' +
        '<button data-del="' + i + '">删除</button></div>';
    }).join("");
    box.innerHTML = html || '<div class="hint">尚未添加学生，点击“新增学生行”会自动延续编号，或按数量生成。</div>';
    Array.prototype.forEach.call(box.querySelectorAll("input.rsid"), function (inp) {
      inp.addEventListener("input", function () {
        var i = +inp.closest(".row").dataset.r; st.roster[i] = inp.value.trim(); saveState(); renderGrid();
      });
    });
    Array.prototype.forEach.call(box.querySelectorAll("button[data-del]"), function (btn) {
      btn.addEventListener("click", function () {
        var i = +btn.dataset.del; st.roster.splice(i, 1); saveState(); renderRoster(); renderGrid();
      });
    });
  }
  function genRoster(n) {
    var digits = clamp(st.hdr.sid_digits || 2, 1, 4, 2);
    var arr = [];
    for (var i = 1; i <= n; i++) { var s = String(i); while (s.length < digits) s = "0" + s; arr.push(s); }
    st.roster = arr; saveState(); renderRoster(); renderGrid();
  }

  /* ---------- 前端 profile ---------- */
  function rawProfile() {
    return {
      subject: st.hdr.subject, test_name: st.hdr.test_name, class_name: st.hdr.class_name,
      date: st.hdr.date, sid_digits: st.hdr.sid_digits, columns: st.hdr.columns,
      blank_per_row: st.hdr.blank_per_row,
      options_per_item: 4,
      items: st.items.map(function (it) { return JSON.parse(JSON.stringify(it)); })
    };
  }
  function getProfile() {
    return invoke("normalize_profile", [rawProfile()]).then(function (r) { return r.profile; });
  }

  /* ---------- 手动录入网格（仅客观题可点） ---------- */
  function isObjective(it) { return it.type === "choice" || it.type === "judge"; }
  function renderGrid() {
    var box = $("pwGrid"); if (!box) return;
    if (!st.roster.length || !st.items.length) {
      box.innerHTML = '<div class="hint">请先在上面建立名册，并在独立窗口编辑答题卡模板，这里会自动生成录入网格。</div>';
      return;
    }
    var head = '<tr><th style="position:sticky;left:0;background:#fbfdff;">学号</th>' +
      st.items.map(function (it) {
        return '<th>' + esc(it.item_id) + (isObjective(it) ? "" : "<br><span style='font-weight:400;color:#9aa7b5;'>" + TYPE_ZH[it.type] + "</span>") + '</th>';
      }).join("") + '</tr>';
    var body = st.roster.map(function (sid, r) {
      var cells = st.items.map(function (it, c) {
        if (!isObjective(it)) return '<td class="gsub">—</td>';
        var key = sid + "|" + it.item_id, v = st.manual[key];
        var cls = v === 1 ? "g1" : (v === 0 ? "g0" : "gn");
        var txt = v === 1 ? "1" : (v === 0 ? "0" : "·");
        return '<td class="gcell ' + cls + '" data-r="' + r + '" data-c="' + c + '">' + txt + '</td>';
      }).join("");
      return '<tr><td style="position:sticky;left:0;background:#fbfdff;">' + esc(sid) + '</td>' + cells + '</tr>';
    }).join("");
    box.innerHTML = '<table style="border-collapse:separate;"><thead>' + head + '</thead><tbody>' + body + '</tbody></table>';
    Array.prototype.forEach.call(box.querySelectorAll("td.gcell"), function (td) {
      td.addEventListener("click", function () {
        var sid = st.roster[+td.dataset.r], iid = st.items[+td.dataset.c].item_id, key = sid + "|" + iid;
        var v = st.manual[key];
        st.manual[key] = (v === undefined ? 1 : (v === 1 ? 0 : (v === 0 ? null : 1)));
        if (st.manual[key] === null) delete st.manual[key];
        saveState(); renderGrid();
      });
    });
  }

  /* ---------- 模板摘要 ---------- */
  function renderSummary() {
    var box = $("pwProfileSummary"); if (!box) return;
    var counts = {};
    st.items.forEach(function (it) { counts[it.type] = (counts[it.type] || 0) + 1; });
    var tags = TYPES.filter(function (t) { return counts[t.v]; })
      .map(function (t) { return '<span class="pw-tag">' + t.zh + ' × ' + counts[t.v] + '</span>'; }).join("");
    box.innerHTML = '<b>' + esc(st.hdr.subject || "未命名") + '</b>　共 ' + st.items.length + ' 题。' +
      (tags || '<span class="hint">尚无题目</span>');
  }

  /* =====================================================================
   * 独立模板编辑窗口
   * ===================================================================== */
  var imgTarget = -1;
  function openModal() {
    $("pwMSubject").value = st.hdr.subject;
    $("pwMTestName").value = st.hdr.test_name;
    $("pwMClass").value = st.hdr.class_name;
    $("pwMDate").value = st.hdr.date;
    $("pwMCols").value = st.hdr.columns;
    $("pwMBlankPerRow").value = st.hdr.blank_per_row;
    $("pwMSidDigits").value = st.hdr.sid_digits;
    renderMItems();
    renderCardPreview();
    $("pwMask").classList.add("open");
    $("pwModal").classList.add("open");
    profileList();
  }
  function closeModal() {
    $("pwMask").classList.remove("open");
    $("pwModal").classList.remove("open");
    renderSummary(); renderGrid(); saveState();
  }

  function typeOptions(sel) {
    return TYPES.map(function (t) {
      return '<option value="' + t.v + '"' + (t.v === sel ? " selected" : "") + '>' + t.zh + ' ' + t.en + '</option>';
    }).join("");
  }
  function modeOptions(sel) {
    return [["single", "单选"], ["multi", "多选"], ["indef", "不定项"]].map(function (m) {
      return '<option value="' + m[0] + '"' + (m[0] === sel ? " selected" : "") + '>' + m[1] + '</option>';
    }).join("");
  }
  /* 主程序当前知识组块（module）名单，只读，供每题选择对应追踪组块 */
  function moduleNames() {
    try {
      if (window.buildPayload) {
        var mods = window.buildPayload().modules || [];
        return mods.map(function (m) { return m && m.name != null ? String(m.name) : String(m); })
          .filter(function (n) { return n; });
      }
    } catch (e) {}
    return [];
  }
  function moduleSelectHtml(it, i) {
    var cur = it.module_id || "";
    var names = moduleNames();
    if (names.indexOf(cur) < 0 && cur) names = [cur].concat(names);
    var opts = '<option value="">（未指定组块）</option>' +
      names.map(function (n) {
        return '<option value="' + esc(n) + '"' + (n === cur ? " selected" : "") + '>' + esc(n) + '</option>';
      }).join("");
    return '<label>对应知识组块 <select class="mi-module" data-i="' + i + '" title="该题追踪的 BKT 组块，OMR 判卷据此匹配">' + opts + '</select></label>';
  }
  function scaleBar(i, j, scale) {
    scale = clamp(scale, 1, 1000, 100);
    return '<div class="mi-imgscale" title="图片缩放 1~1000%，100%=原大小">' +
      '<button type="button" data-imgscale="down" data-i="' + i + '" data-j="' + j + '">−</button>' +
      '<input type="number" class="mi-scaleval" data-i="' + i + '" data-j="' + j + '" min="1" max="1000" value="' + scale + '">' +
      '<span class="mi-scpct">%</span>' +
      '<button type="button" data-imgscale="up" data-i="' + i + '" data-j="' + j + '">+</button></div>';
  }
  function thumbHtml(it, i) {
    if (!it.images || !it.images.length) return "";
    return '<div class="pw-thumbs">' + it.images.map(function (im, j) {
      return '<div class="pw-thumbwrap"><div class="pw-thumb"><img src="' + esc(im.data) + '" title="' + esc(im.name) + '">' +
        '<div class="tb"><span data-img="up" data-i="' + i + '" data-j="' + j + '">↑</span>' +
        '<span data-img="down" data-i="' + i + '" data-j="' + j + '">↓</span>' +
        '<span data-img="del" data-i="' + i + '" data-j="' + j + '">✕</span></div></div>' +
        scaleBar(i, j, im.scale) + '</div>';
    }).join("") + '</div>';
  }
  function itemBodyHtml(it, i) {
    var h = '<div class="pw-mini">';
    if (it.type === "choice") {
      h += '<label>选项数 <input type="number" class="mi-opts" data-i="' + i + '" min="2" max="8" value="' + it.options.length + '"></label>';
      h += '<label>类型 <select class="mi-mode" data-i="' + i + '">' + modeOptions(it.choice_mode) + '</select></label>';
      h += '</div>';
      // 每个选项：可编辑标签 + 正确答案勾选（单选 radio；多选/不定项 checkbox）
      var sel = choiceSelIndices(it);
      var inpType = (it.choice_mode === "single") ? "radio" : "checkbox";
      h += '<div class="pw-fld"><label>选项标签可改，并勾选正确答案（单选/多选/不定项）</label><div class="pw-opts">';
      it.options.forEach(function (o, k) {
        var checked = sel.indexOf(k) >= 0 ? " checked" : "";
        h += '<span class="pw-opt"><input type="' + inpType + '" class="mi-optcorrect" name="mi-correct-' + i + '" data-i="' + i + '" data-k="' + k + '" title="标记为正确答案"' + checked + '>' +
          '<input type="text" class="mi-optlbl" data-i="' + i + '" data-k="' + k + '" maxlength="3" value="' + esc(o) + '" title="选项标签（可改）"></span>';
      });
      h += '</div></div>';
    } else if (it.type === "judge") {
      h += '<label><input type="checkbox" class="mi-jline" data-i="' + i + '"' + (it.judge_line ? " checked" : "") + '> 题后加横线</label>';
      h += '<label>横线长度 <input type="number" class="mi-jlinelen" data-i="' + i + '" min="4" max="60" value="' + clamp(it.judge_line_len, 4, 60, 18) + '"></label>';
      h += '</div><div class="pw-fld"><label>正确答案</label><select class="mi-answer" data-i="' + i + '" style="width:100%;">' +
        '<option value=""' + (!it.answer ? " selected" : "") + '>（留空）</option>' +
        '<option value="√"' + (it.answer === "√" ? " selected" : "") + '>√ 正确</option>' +
        '<option value="×"' + (it.answer === "×" ? " selected" : "") + '>× 错误</option></select></div>';
    } else if (it.type === "blank") {
      h += '<label>空数 <input type="number" class="mi-bcount" data-i="' + i + '" min="1" max="10" value="' + it.blank_count + '"></label>';
      h += '<label>横线长度 <input type="number" class="mi-linelen" data-i="' + i + '" min="4" max="60" value="' + it.line_len + '"></label>';
    } else if (it.type === "short") {
      h += '<label>作答行数 <input type="number" class="mi-rows" data-i="' + i + '" min="1" max="40" value="' + it.answer_rows + '"></label>';
      h += '<button data-imgadd="' + i + '" class="ghost">插入图片</button>';
      h += '</div>' + thumbHtml(it, i);
    } else if (it.type === "write") {
      h += '<label>纸张 <select class="mi-paper" data-i="' + i + '">' +
        '<option value="square"' + (it.paper === "square" ? " selected" : "") + '>中文方格纸</option>' +
        '<option value="lined"' + (it.paper === "lined" ? " selected" : "") + '>英文横线纸</option></select></label>';
      h += '<label>行数 <input type="number" class="mi-prows" data-i="' + i + '" min="1" max="40" value="' + it.paper_rows + '"></label>';
      h += '<label>列数 <input type="number" class="mi-pcols" data-i="' + i + '" min="5" max="40" value="' + it.paper_cols + '"></label>';
    }
    h += '</div>';
    h += '<div class="pw-fld">' + moduleSelectHtml(it, i) + '</div>';
    h += '<div class="pw-fld"><label>备注（可空）</label><input type="text" class="mi-note" data-i="' + i + '" value="' + esc(it.note || "") + '" style="width:100%;"></div>';
    return h;
  }
  function renderMItems() {
    var box = $("pwMItems"); if (!box) return;
    box.innerHTML = st.items.map(function (it, i) {
      return '<div class="pw-q">' +
        '<div class="pw-q-hd">' +
          '<button data-act="up" data-i="' + i + '">↑</button>' +
          '<button data-act="down" data-i="' + i + '">↓</button>' +
          '<input type="text" class="mi-id" data-i="' + i + '" value="' + esc(it.item_id) + '" style="width:64px;">' +
          '<select class="mi-type" data-i="' + i + '">' + typeOptions(it.type) + '</select>' +
          '<input type="number" class="mi-score" data-i="' + i + '" min="0" max="100" value="' + it.score + '" title="分值">' +
          '<span style="font-size:11px;color:#8a97ab;">分</span>' +
          '<button data-act="del" data-i="' + i + '">删</button>' +
        '</div>' +
        '<div class="pw-q-body">' + itemBodyHtml(it, i) + '</div>' +
      '</div>';
    }).join("") || '<div class="hint">用上方按钮添加题目。</div>';
  }

  function onAddType(type) {
    // 题号默认纯数字递增：取所有题号末位数字的最大值 +1（兼容 Q1 等旧编号）
    var max = 0;
    st.items.forEach(function (x) {
      var m = /(\d+)\s*$/.exec(String(x.item_id || ""));
      if (m) max = Math.max(max, +m[1]);
    });
    var it = makeItem(type, String(max + 1));
    st.items.push(it); saveState(); renderMItems(); renderCardPreview(); renderSummary();
  }
  function moveItem(i, d) {
    var j = i + d;
    if (j < 0 || j >= st.items.length) return;
    var t = st.items[i]; st.items[i] = st.items[j]; st.items[j] = t;
    saveState(); renderMItems(); renderCardPreview();
  }
  /* ---- 选择题：选项标签可自由编辑；正确答案按"选项下标"记忆，改标签不丢选中 ---- */
  function choiceSelIndices(it) {
    var ans = String(it.answer || "");
    var opts = it.options || [];
    var tokens = [];
    if (ans.indexOf(",") >= 0 || ans.indexOf("，") >= 0) {
      tokens = ans.split(/[,，]/).map(function (s) { return s.trim(); }).filter(Boolean);
    } else if (opts.every(function (o) { return String(o).length <= 1; })) {
      tokens = ans.replace(/\s/g, "").toUpperCase().split("").filter(Boolean);
    } else if (ans) {
      tokens = [ans.trim()];
    }
    var set = [];
    tokens.forEach(function (tk) {
      var idx = opts.indexOf(tk);
      if (idx >= 0 && set.indexOf(idx) < 0) set.push(idx);
    });
    return set;
  }
  function choiceAnswerFromIndices(it, idxs) {
    var opts = it.options || [];
    var labels = idxs.filter(function (k) { return k >= 0 && k < opts.length; })
      .map(function (k) { return String(opts[k]); });
    if (opts.every(function (o) { return String(o).length <= 1; })) return labels.join("");
    return labels.join(",");
  }
  function answerFromDomToggles(i) {
    var it = st.items[i];
    var idxs = [];
    Array.prototype.forEach.call(root.querySelectorAll('.mi-optcorrect[data-i="' + i + '"]'), function (ck) {
      if (ck.checked) idxs.push(+ck.dataset.k);
    });
    idxs.sort(function (a, b) { return a - b; });
    return choiceAnswerFromIndices(it, idxs);
  }
  function changeOptions(i, n) {
    n = clamp(n, 2, 8, 4);
    var it = st.items[i];
    var old = (it.options || []).slice();
    var sel = choiceSelIndices(it);
    var arr = [];
    for (var k = 0; k < n; k++) {
      arr[k] = (old[k] != null && String(old[k]).trim()) ? String(old[k]).trim()
        : String.fromCharCode(65 + k);
    }
    it.options = arr;
    // 选中下标保留在范围内；正确答案文本由标签重算
    it.answer = choiceAnswerFromIndices(it, sel.filter(function (k) { return k < n; }));
  }

  /* ---------- 答题卡渲染（预览 + 打印共用） ---------- */
  // 简答题素材图的设计基准：打印窗口固定 760px 卡面（内容宽 684），与 PIL(layout.py) 对齐；
  // 屏幕预览卡面随预览窗流式缩放（.pw-sheet width:100%），故按实测内容宽等比缩放，
  // 不再写死 684，否则窄预览窗里图片会溢出作答框。
  var DESIGN_CW = 684;
  var VIEW_CW = DESIGN_CW;
  function buildCardHTML(p, cw) {
    var items = p.items || [];
    var cols = clamp(p.columns, 1, 6, 4);
    var bpr = clamp(p.blank_per_row, 1, 5, 1);
    var subj = p.subject || p.test_name || "考试通用答题卡";
    cw = (typeof cw === "number" && cw > 40) ? cw : DESIGN_CW;
    var H = [];
    H.push('<div class="pw-sheet">');
    H.push('<div class="pwc-subj">' + esc(subj) + '</div>');
    var digits = clamp(p.sid_digits, 1, 4, 2);
    H.push('<div class="pwc-info"><span>姓名：<span class="u"></span></span>' +
      '<span>班级：<span class="u"></span></span>' +
      '<span>学号：<span class="u" style="min-width:' + (digits * 14 + 20) + 'px;"></span></span>' +
      '<span>日期：<span class="u" style="min-width:90px;"></span></span></div>');
    if (p.test_name) H.push('<div style="text-align:center;font-size:13px;margin-bottom:4px;">' + esc(p.test_name) + '</div>');
    H.push('<hr class="pwc-sep">');

    var buf = [];
    function modeTag(it) {
      if (it.type === "choice" && it.choice_mode === "multi") return '<span class="pwc-mode">（多选）</span>';
      if (it.type === "choice" && it.choice_mode === "indef") return '<span class="pwc-mode">（不定项）</span>';
      return "";
    }
    function objCell(it) {
      // 客观题密集填涂行不印分值（分值在编辑器/answer_key 中保留，主观题显示分值）
      var c = '<span class="pwc-qn">' + esc(it.item_id) + '</span>';
      if (it.type === "judge") {
        c += '<span class="pwc-bb">√</span><span class="pwc-bb">×</span>';
        if (it.judge_line) c += '<span class="pwc-judge-line" style="width:' + (clamp(it.judge_line_len, 4, 60, 18) * 0.85) + 'em;"></span>';
      } else {
        c += (it.options || []).map(function (o) { return '<span class="pwc-bb">' + esc(o) + '</span>'; }).join("");
        c += modeTag(it);
      }
      return '<td>' + c + '</td>';
    }
    function flushObj() {
      if (!buf.length) return;
      H.push('<table class="pwc-grid">');
      for (var i = 0; i < buf.length; i += cols) {
        H.push('<tr>');
        for (var k = 0; k < cols; k++) {
          if (buf[i + k]) H.push(objCell(buf[i + k]));
          else H.push('<td></td>');
        }
        H.push('</tr>');
      }
      H.push('</table>');
      buf = [];
    }
    var bbuf = [];
    function blankLineChars(it) {
      // 横线目标字符数：尊重 line_len，但夹到每行每格可容纳宽（与 PIL layout 夹 cell 对齐）
      var want = clamp(it.line_len, 4, 60, 18);
      var capChars = Math.floor((cw / bpr - 14) / 10.2);  // 每字符约 10.2px（12px 字 × 0.85em）
      return Math.max(3, Math.min(want, capChars));
    }
    function blankCell(it) {
      var ch = blankLineChars(it);
      var c = '<span class="pwc-qn">' + esc(it.item_id) + '</span><span class="pwc-sc">(' + it.score + '分)</span>';
      for (var k = 0; k < clamp(it.blank_count, 1, 10, 1); k++) {
        c += '<div style="margin:3px 0;"><span class="pwc-uline" style="width:' + (ch * 0.85) + 'em;"></span></div>';
      }
      return '<td>' + c + '</td>';
    }
    function flushBlank() {
      if (!bbuf.length) return;
      for (var i = 0; i < bbuf.length; i += bpr) {
        H.push('<table class="pwc-grid pwc-blankrow"><tr>');
        for (var k = 0; k < bpr; k++) {
          if (bbuf[i + k]) H.push(blankCell(bbuf[i + k]));
          else H.push('<td></td>');
        }
        H.push('</tr></table>');
      }
      bbuf = [];
    }
    /* 简答题素材图：打印为 760px 卡面（内容宽 684，与 PIL layout.py 同一套几何）；
       屏幕预览为流式宽度，按实测内容宽 cw 等比缩放，避免窄窗里图片溢出作答框。 */
    var SCALE = cw / DESIGN_CW;
    var SH = { CW: cw, PAD: Math.max(2, Math.round(7 * SCALE)), GAP: Math.max(2, Math.round(5 * SCALE)),
               WFRAC: 0.36, MAXH: 120 * SCALE, ROW: 26 };
    function numf(v, d, lo, hi) {
      var n = parseFloat(v);
      if (isNaN(n)) n = d;
      return Math.max(lo, Math.min(hi, n));
    }
    function shortGeom(it) {
      // 作答框 box-sizing:border-box，左右各 1px 边框，再留 PAD 内边距
      var innerW = SH.CW - 2 - 2 * SH.PAD;
      var rows = clamp(it.answer_rows, 1, 40, 4);
      var specs = [];
      (it.images || []).forEach(function (im) {
        if (!im.data) return;
        var fw = numf(im.fw, SH.WFRAC, 0.10, 0.95);
        var ar = numf(im.ar, 1.8, 0.3, 6.0);
        var sc = clamp(im.scale, 1, 1000, 100) / 100;
        var fx = parseFloat(im.fx), fy = parseFloat(im.fy);
        var auto = isNaN(fx) || isNaN(fy) || fx < 0 || fy < 0;
        if (auto) { fx = -1; fy = -1; }
        var iw = innerW * fw * sc, ih = iw / ar;
        // 自动堆叠图：放大后超高则回缩（防堆叠带无限高）；手动图尊重缩放，超出部分由作答框裁剪、可拖动查看
        if (auto && SH.MAXH > 0 && ih > SH.MAXH) { ih = SH.MAXH; iw = ih * ar; }
        specs.push({ im: im, fw: fw, ar: ar, fx: fx, fy: fy, iw: iw, ih: ih, auto: auto });
      });
      var band = 0;
      var autoS = specs.filter(function (s) { return s.auto; });
      if (autoS.length) {
        band = SH.PAD;
        autoS.forEach(function (s) { band += s.ih + SH.GAP; });
        band = band - SH.GAP + SH.PAD;
      }
      var writeH = rows * SH.ROW;
      return { specs: specs, band: band, blockH: Math.max(writeH, band), rows: rows, innerW: innerW };
    }
    function shortHtml(it, idx) {
      var g = shortGeom(it);
      var h = '<div style="margin:10px 0 4px;"><span class="pwc-qn">' + esc(it.item_id) + '</span><span class="pwc-sc">(' + it.score + '分) 简答</span>' +
        (it.note ? '<span style="font-size:12px;">' + esc(it.note) + '</span>' : "") +
        '<div class="pwc-drag-hint">素材图可在作答框内拖动定位 / Drag images inside the box</div></div>';
      h += '<div class="pwc-block" style="height:' + g.blockH + 'px;">';
      // 简答题：一整个空白矩形作答框，不画书写横格；图片在框内（自动堆叠在顶部或手动定位）
      var autoY = SH.PAD;
      g.specs.forEach(function (s, j) {
        var px, py, w = s.iw, hh = s.ih;
        if (s.auto) { px = SH.PAD; py = autoY; autoY += s.ih + SH.GAP; }
        else {
          var innerH = g.blockH - 2 * SH.PAD;
          w = s.iw; hh = s.ih;
          // 不缩回放大图：图比框大时 (inner-w) 为负，可向负方向拖动查看各部分；比框小时在框内拖动
          px = SH.PAD + s.fx * (g.innerW - w);
          py = SH.PAD + s.fy * (innerH - hh);
        }
        h += '<img class="pwc-qimg-drag" data-i="' + idx + '" data-j="' + j + '" src="' + esc(s.im.data) + '"' +
          ' style="left:' + Math.round(px) + 'px;top:' + Math.round(py) + 'px;width:' + Math.round(w) + 'px;height:' + Math.round(hh) + 'px;"' +
          ' draggable="false" title="拖动以调整位置 / Drag to move">';
      });
      h += '</div>';
      return h;
    }
    function writeHtml(it) {
      var h = '<div class="pwc-paper-label"><span class="pwc-qn">' + esc(it.item_id) + '</span><span class="pwc-sc">(' + it.score + '分) ' +
        (it.paper === "lined" ? "English Writing（横线纸）" : "书面表达（方格纸）") + '</span></div>';
      if (it.paper === "lined") {
        for (var r = 0; r < clamp(it.paper_rows, 1, 40, 12); r++) h += '<div class="pwc-lined"></div>';
      } else {
        var cc = clamp(it.paper_cols, 5, 40, 20), rr = clamp(it.paper_rows, 1, 40, 12);
        h += '<table class="pwc-square">';
        for (var x = 0; x < rr; x++) {
          h += '<tr>';
          for (var c2 = 0; c2 < cc; c2++) h += '<td></td>';
          h += '</tr>';
        }
        h += '</table>';
      }
      return h;
    }

    items.forEach(function (it, idx) {
      if (it.type === "choice" || it.type === "judge") {
        flushBlank();
        buf.push(it);
      } else if (it.type === "blank") {
        flushObj();
        bbuf.push(it);
      } else {
        flushObj();
        flushBlank();
        if (it.type === "short") H.push(shortHtml(it, idx));
        else if (it.type === "write") H.push(writeHtml(it));
      }
    });
    flushObj();
    flushBlank();
    H.push('</div>');
    return H.join("");
  }

  var CARD_CSS = "";
  function cardCss() {
    // 与 panel.html 中 .pw-sheet 规则保持一致，供打印窗口使用
    return ".pw-sheet{background:#fff;color:#000;width:760px;min-height:1000px;margin:0 auto;padding:34px 38px;font-family:'SimSun','Songti SC','Microsoft YaHei',serif;}" +
      ".pw-sheet .pwc-subj{text-align:center;font-size:26px;font-weight:700;letter-spacing:2px;margin:2px 0 10px;}" +
      ".pw-sheet .pwc-info{display:flex;justify-content:space-between;font-size:13px;margin-bottom:6px;}" +
      ".pw-sheet .pwc-info .u{display:inline-block;border-bottom:1px solid #000;min-width:120px;}" +
      ".pw-sheet .pwc-sep{border:0;border-top:1px solid #000;margin:8px 0 12px;}" +
      ".pw-sheet table.pwc-grid{border-collapse:collapse;width:100%;margin-bottom:8px;table-layout:fixed;}" +
      ".pw-sheet table.pwc-grid td{border:1px solid #555;padding:5px 4px;font-size:12px;vertical-align:top;width:25%;white-space:nowrap;overflow:hidden;}" +
      ".pw-sheet .pwc-qn{font-weight:700;margin-right:3px;}" +
      ".pw-sheet .pwc-sc{font-size:11px;color:#333;margin-right:6px;}" +
      ".pw-sheet .pwc-bb{display:inline-block;min-width:16px;padding:0 3px;box-sizing:border-box;height:16px;border:1.4px solid #000;text-align:center;line-height:15px;font-size:11px;margin-right:3px;white-space:nowrap;}" +
      ".pw-sheet .pwc-mode{font-size:10px;color:#444;margin-left:4px;}" +
      ".pw-sheet .pwc-blank{margin:6px 0;}" +
      ".pw-sheet .pwc-uline{display:inline-block;border-bottom:1px solid #000;height:20px;margin:0 4px;}" +
      ".pw-sheet .pwc-judge-line{display:inline-block;border-bottom:1px solid #000;width:10em;height:16px;margin-left:6px;}" +
      ".pw-sheet .pwc-block{position:relative;border:1px solid #555;margin-top:4px;overflow:hidden;box-sizing:border-box;}" +
      ".pw-sheet .pwc-slines{position:absolute;left:1px;right:1px;pointer-events:none;background:repeating-linear-gradient(to bottom,transparent 0,transparent 25px,#bbb 25px,#bbb 26px);}" +
      ".pw-sheet .pwc-qimg-drag{position:absolute;border:1px solid #888;background:#fff;padding:2px;box-sizing:border-box;}" +
      ".pw-sheet .pwc-drag-hint{font-size:10px;color:#8a97ab;margin:1px 0 0;}" +
      ".pw-sheet table.pwc-square{border-collapse:collapse;table-layout:fixed;width:100%;margin-top:4px;}" +
      ".pw-sheet table.pwc-square td{border:1px solid #777;height:24px;padding:0;}" +
      ".pw-sheet .pwc-lined{border-bottom:1px solid #777;height:30px;}" +
      ".pw-sheet .pwc-paper-label{font-size:12px;color:#333;margin:8px 0 2px;}" +
      ".pw-sheet table.pwc-blankrow td{vertical-align:top;white-space:normal;overflow:hidden;}" +
      ".pw-sheet table.pwc-blankrow .pwc-uline{max-width:96%;}";
  }
  function renderCardPreview() {
    var view = $("pwMView"); if (!view) return;
    view.innerHTML = buildCardHTML(rawProfile(), VIEW_CW);
    // 屏幕预览卡面是流式宽度：首帧建好后实测 .pw-sheet 内容宽，若与当前 VIEW_CW
    // 不符则按实测宽度重建一帧（同一同步执行内连续两次 innerHTML，只渲染最终结果，
    // 不会看到闪烁）。打印窗口走固定 760 卡面，不受这里影响。
    var sheet = view.querySelector(".pw-sheet");
    if (sheet) {
      var cs = getComputedStyle(sheet);
      var cw = sheet.clientWidth - (parseFloat(cs.paddingLeft) || 0) - (parseFloat(cs.paddingRight) || 0);
      if (cw > 40 && Math.abs(cw - VIEW_CW) > 1) {
        VIEW_CW = cw;
        view.innerHTML = buildCardHTML(rawProfile(), VIEW_CW);
      }
    }
  }
  var previewTimer = null;
  function schedulePreview() {
    if (previewTimer) clearTimeout(previewTimer);
    previewTimer = setTimeout(renderCardPreview, 180);
  }

  function printCard(profile) {
    // 用隐藏 iframe 打印，避免 window.open 被弹窗拦截或在嵌入式浏览器中替换当前页
    var iframe = document.getElementById("pwPrintFrame");
    if (!iframe) {
      iframe = document.createElement("iframe");
      iframe.id = "pwPrintFrame";
      iframe.setAttribute("aria-hidden", "true");
      iframe.style.cssText = "position:fixed;right:0;bottom:0;width:0;height:0;border:0;";
      document.body.appendChild(iframe);
    }
    var doc = iframe.contentWindow.document;
    var html = '<!doctype html><html><head><meta charset="utf-8"><title>答题卡</title><style>' +
      'body{margin:0;}' +
      '@media print{body{margin:0;}.pw-sheet{box-shadow:none;border:0;width:auto;min-height:auto;margin:0;padding:0 6px;}}' +
      cardCss() + '</style></head><body>' + buildCardHTML(profile, DESIGN_CW) + '</body></html>';
    doc.open(); doc.write(html); doc.close();
    setTimeout(function () {
      try { iframe.contentWindow.focus(); iframe.contentWindow.print(); }
      catch (e) { alert("无法调起打印，请使用浏览器打印（Ctrl+P）。"); }
    }, 500);
  }

  /* ---------- 模板 CRUD ---------- */
  function profileList() {
    return invoke("list_profiles", []).then(function (r) {
      var sel = $("pwProfileList");
      var names = r.profiles || [];
      sel.innerHTML = '<option value="">— 已存模板 —</option>' + names.map(function (n) { return '<option>' + esc(n) + '</option>'; }).join("");
    });
  }
  function loadProfileInto(name) {
    return invoke("load_profile", [name]).then(function (r) {
      var p = r.profile;
      st.hdr.subject = p.subject || p.test_name || "考试通用答题卡";
      st.hdr.test_name = p.test_name || "";
      st.hdr.class_name = p.class_name || "";
      st.hdr.date = p.date || "";
      st.hdr.columns = p.columns || 4;
      st.hdr.blank_per_row = clamp(p.blank_per_row, 1, 5, 1);
      st.hdr.sid_digits = p.sid_digits || 2;
      st.items = (p.items || []).map(function (it) {
        var base = makeItem(it.type || (it.kind === "subjective" ? "short" : "choice"), it.item_id);
        return Object.assign(base, it);
      });
      saveState();
      if ($("pwModal").classList.contains("open")) {
        $("pwMSubject").value = st.hdr.subject; $("pwMTestName").value = st.hdr.test_name;
        $("pwMClass").value = st.hdr.class_name; $("pwMDate").value = st.hdr.date;
        $("pwMCols").value = st.hdr.columns; $("pwMBlankPerRow").value = st.hdr.blank_per_row; $("pwMSidDigits").value = st.hdr.sid_digits;
        renderMItems(); renderCardPreview();
      }
      renderSummary(); renderGrid();
    });
  }

  /* ---------- 汇总 / 导出 ---------- */
  function tapRows() {
    var out = [];
    Object.keys(st.manual).forEach(function (k) {
      var parts = k.split("|");
      out.push({ student_id: parts[0], item_id: parts.slice(1).join("|"), score: st.manual[k], source: "tap", confidence: 1.0 });
    });
    return out;
  }
  var lastPayload = null;
  function refreshPreview() {
    var all = tapRows().concat(st.rows || []);
    return invoke("build_normalized", [st.assessment, all]).then(function (r) {
      lastPayload = r.payload;
      var rows = r.payload.rows || [];
      var students = {}, items = {};
      rows.forEach(function (x) { students[x.student_id] = 1; items[x.item_id] = 1; });
      $("pwCollectCount").textContent = "共 " + rows.length + " 条记录，覆盖 " +
        Object.keys(students).length + " 名学生、" + Object.keys(items).length + " 道题；采集通道汇总行 " + (st.rows || []).length + " 条。";
      var head = ['<tr><th>学号</th><th>题</th><th>分</th><th>来源</th><th>置信</th></tr>'];
      var shown = rows.slice(0, 300);
      var body = shown.map(function (x) {
        return '<tr><td>' + esc(x.student_id) + '</td><td>' + esc(x.item_id) + '</td>' +
          '<td class="' + (x.score === 1 ? "ok" : "bad") + '">' + x.score + '</td><td>' + esc(x.source) +
          '<td>' + Math.round((x.confidence || 0) * 100) + '%</td></tr>';
      }).join("");
      $("pwPreview").innerHTML = '<table>' + head.join("") + body + '</table>' +
        (rows.length > 300 ? '<div class="hint">仅预览前 300 条，导出包含全部。</div>' : "");
    });
  }

  /* ---------- 子通道插件面板加载 ---------- */
  function loadScript(src) {
    return new Promise(function (resolve) {
      var sc = document.createElement("script");
      sc.src = src; sc.onload = function () { resolve(); }; sc.onerror = function () { console.error("[Paw] plugin script missing:", src); resolve(); };
      document.body.appendChild(sc);
    });
  }
  function selectPlugin(pid) {
    var body = $("pawPluginBody"); body.innerHTML = "";
    if (!pid) return;
    var plugins = meta().plugins || [], info = null;
    for (var i = 0; i < plugins.length; i++) if (plugins[i].plugin_id === pid) { info = plugins[i]; break; }
    if (!info || !info.ui_panel) { body.textContent = "该子插件未声明面板。"; return; }
    fetch(window.PBPAddon.assetUrl(HOST, info.ui_panel)).then(function (r) { return r.text(); }).then(function (html) {
      body.innerHTML = html;
      var r2 = body.querySelector("[data-plugin-root]");
      if (r2) { r2.dataset.host = HOST; r2.dataset.plugin = pid; }
      var scripts = info.ui_scripts || [];
      return scripts.reduce(function (p, sc) { return p.then(function () { return loadScript(window.PBPAddon.assetUrl(HOST, sc)); }); }, Promise.resolve());
    }).catch(function (e) { body.textContent = "子面板加载失败：" + e; });
  }

  /* ---------- 绑定 ---------- */
  function bind() {
    root = document.querySelector(ROOT_SEL);
    if (!root || root.dataset.bound === "1") return;
    root.dataset.bound = "1";
    st = loadState();

    // 名册
    $("pwRosterAdd").addEventListener("click", function () {
      st.roster.push(nextSid(st.roster)); saveState(); renderRoster(); renderGrid();
    });
    $("pwRosterGen").addEventListener("click", function () {
      var n = clamp($("pwRosterN").value, 1, 1024, 40); genRoster(n);
    });
    $("pwRosterCheck").addEventListener("click", function () {
      invoke("validate_student_ids", [st.roster]).then(function (r) {
        st.roster = r.student_ids; saveState(); renderRoster(); renderGrid();
        $("pwRosterMsg").textContent = r.bad && r.bad.length ? ("⚠ 非法/重复学号：" + r.bad.join(", ")) : "✅ 学号合法，去重后 " + r.student_ids.length + " 人";
        $("pwRosterMsg").className = "hint " + (r.bad && r.bad.length ? "bad" : "ok");
      });
    });

    // 打开/关闭独立模板窗口
    $("pwOpenEditor").addEventListener("click", openModal);
    $("pwMClose").addEventListener("click", closeModal);
    $("pwMask").addEventListener("click", closeModal);
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && $("pwModal") && $("pwModal").classList.contains("open")) closeModal();
    });

    // 顶部表头
    ["pwMSubject", "pwMTestName", "pwMClass", "pwMDate"].forEach(function (id) {
      var map = { pwMSubject: "subject", pwMTestName: "test_name", pwMClass: "class_name", pwMDate: "date" };
      $(id).addEventListener("input", function () { st.hdr[map[id]] = this.value; saveState(); schedulePreview(); renderSummary(); });
    });
    $("pwMCols").addEventListener("input", function () { st.hdr.columns = clamp(this.value, 1, 6, 4); saveState(); schedulePreview(); });
    $("pwMBlankPerRow").addEventListener("input", function () { st.hdr.blank_per_row = clamp(this.value, 1, 5, 1); saveState(); schedulePreview(); });
    $("pwMSidDigits").addEventListener("change", function () { st.hdr.sid_digits = clamp(this.value, 1, 4, 2); saveState(); });

    // 新增题型按钮
    Array.prototype.forEach.call(root.querySelectorAll("[data-add]"), function (b) {
      b.addEventListener("click", function () { onAddType(b.dataset.add); });
    });

    // 题目列表事件委托
    var mbox = $("pwMItems");
    mbox.addEventListener("click", function (e) {
      var t = e.target;
      if (t.dataset.act) {
        var i = +t.dataset.i;
        if (t.dataset.act === "del") { st.items.splice(i, 1); }
        else if (t.dataset.act === "up") moveItem(i, -1);
        else if (t.dataset.act === "down") moveItem(i, 1);
        saveState(); renderMItems(); renderCardPreview(); renderSummary();
      } else if (t.dataset.img === "up" || t.dataset.img === "down") {
        var ii = +t.dataset.i, j = +t.dataset.j, arr = st.items[ii].images, d = t.dataset.img === "up" ? -1 : 1;
        var nj = j + d;
        if (arr[nj]) { var x = arr[j]; arr[j] = arr[nj]; arr[nj] = x; }
        saveState(); renderMItems(); renderCardPreview();
      } else if (t.dataset.img === "del") {
        st.items[+t.dataset.i].images.splice(+t.dataset.j, 1);
        saveState(); renderMItems(); renderCardPreview();
      } else if (t.dataset.imgscale === "up" || t.dataset.imgscale === "down") {
        var si = +t.dataset.i, sj = +t.dataset.j, simg = st.items[si].images[sj];
        var istep = t.dataset.imgscale === "up" ? 5 : -5;
        simg.scale = clamp((simg.scale || 100) + istep, 1, 1000, 100);
        saveState(); renderMItems(); renderCardPreview();
      } else if (t.dataset.imgadd != null) {
        imgTarget = +t.dataset.imgadd; $("pwMImgFile").click();
      }
    });
    mbox.addEventListener("input", function (e) {
      var t = e.target, i = +t.dataset.i;
      if (isNaN(i)) return;
      var it = st.items[i];
      switch (true) {
        case t.classList.contains("mi-id"): it.item_id = t.value.trim(); break;
        case t.classList.contains("mi-score"): it.score = clamp(t.value, 0, 100, 2); break;
        case t.classList.contains("mi-answer"): it.answer = t.value; break;
        case t.classList.contains("mi-note"): it.note = t.value; break;
        case t.classList.contains("mi-bcount"): it.blank_count = clamp(t.value, 1, 10, 1); break;
        case t.classList.contains("mi-linelen"): it.line_len = clamp(t.value, 4, 60, 18); break;
        case t.classList.contains("mi-jlinelen"): it.judge_line_len = clamp(t.value, 4, 60, 18); break;
        case t.classList.contains("mi-module"): it.module_id = t.value; break;
        case t.classList.contains("mi-scaleval"):
          it.images[+t.dataset.j].scale = clamp(t.value, 1, 1000, 100);
          break;
        case t.classList.contains("mi-rows"): it.answer_rows = clamp(t.value, 1, 40, 4); break;
        case t.classList.contains("mi-prows"): it.paper_rows = clamp(t.value, 1, 40, 12); break;
        case t.classList.contains("mi-pcols"): it.paper_cols = clamp(t.value, 5, 40, 20); break;
        case t.classList.contains("mi-opts"): changeOptions(i, t.value); break;
        case t.classList.contains("mi-optlbl"):
          (function () {
            var k = +t.dataset.k;
            var v = t.value.trim();
            it.options[k] = v || String.fromCharCode(65 + k);
            // 选中态按选项下标维护，标签改了正确答案随之更新
            it.answer = answerFromDomToggles(i);
          })();
          break;
        default: return;
      }
      saveState(); schedulePreview();
    });
    mbox.addEventListener("change", function (e) {
      var t = e.target, i = +t.dataset.i;
      if (isNaN(i)) return;
      var it = st.items[i];
      if (t.classList.contains("mi-type")) {
        var old = it.type;
        var fresh = makeItem(t.value, it.item_id);
        st.items[i] = Object.assign(fresh, { item_id: it.item_id, note: it.note, module_id: it.module_id || "" });
        if (old === "choice" && t.value === "choice") st.items[i].options = it.options;
        saveState(); renderMItems(); renderCardPreview();
      } else if (t.classList.contains("mi-module")) {
        it.module_id = t.value; saveState(); schedulePreview();
      } else if (t.classList.contains("mi-mode")) {
        it.choice_mode = t.value;
        // 切到单选时只保留第一个选中；radio/checkbox 形态需重渲染
        var sel = choiceSelIndices(it);
        if (it.choice_mode === "single" && sel.length > 1) sel = sel.slice(0, 1);
        it.answer = choiceAnswerFromIndices(it, sel);
        saveState(); renderMItems(); renderCardPreview();
      } else if (t.classList.contains("mi-paper")) {
        it.paper = t.value; saveState(); schedulePreview();
      } else if (t.classList.contains("mi-jline")) {
        it.judge_line = t.checked; saveState(); schedulePreview();
      } else if (t.classList.contains("mi-optcorrect")) {
        it.answer = answerFromDomToggles(i);
        saveState(); schedulePreview();
      } else if (t.classList.contains("mi-opts")) {
        // input 已更新数据，change（提交）时重建选项行，让选项数与标签行同步
        changeOptions(i, t.value); saveState(); renderMItems(); renderCardPreview();
      }
    });

    // 图片上传（隐藏 input）
    var imgFile = document.createElement("input");
    imgFile.type = "file"; imgFile.id = "pwMImgFile"; imgFile.accept = "image/*";
    imgFile.multiple = true; imgFile.style.display = "none";
    $("pwModal").appendChild(imgFile);
    imgFile.addEventListener("change", function () {
      var files = Array.prototype.slice.call(imgFile.files || []);
      if (!files.length || imgTarget < 0 || !st.items[imgTarget]) return;
      var it = st.items[imgTarget];
      var jobs = files.map(function (f) {
        return new Promise(function (res) {
          var fr = new FileReader();
          fr.onload = function () {
            var data = fr.result;
            if (data.length > 4_000_000) { res(null); return; }
            var uid = "im" + Date.now() + "_" + Math.floor(Math.random() * 1e4);
            var pushEntry = function (ar) {
              // fw=占框内宽比例；ar=自然宽高比；fx/fy=-1 表示自动堆叠（未手动拖过）
              it.images.push({ id: uid, name: f.name, data: data, fw: 0.36, ar: ar, scale: 100, fx: -1, fy: -1 });
              res(true);
            };
            // 读取自然宽高比，供 OMR 端按真实比例缩放
            var probe = new Image();
            probe.onload = function () {
              var ar = (probe.naturalWidth && probe.naturalHeight)
                ? (probe.naturalWidth / probe.naturalHeight) : 1.8;
              pushEntry(ar);
            };
            probe.onerror = function () { pushEntry(1.8); };
            probe.src = data;
          };
          fr.readAsDataURL(f);
        });
      });
      Promise.all(jobs).then(function (res) {
        if (res.indexOf(null) >= 0) alert("部分图片超过约 3MB 已跳过（避免模板过大）。");
        imgFile.value = ""; saveState(); renderMItems(); renderCardPreview();
      });
    });

    // 简答题素材图：在预览作答框内指针拖动定位（把实时像素位移换算成归一化 fx/fy 存档）
    var view = $("pwMView");
    if (view) {
      view.addEventListener("pointerdown", function (e) {
        var imEl = e.target.closest ? e.target.closest(".pwc-qimg-drag") : null;
        if (!imEl) return;
        var block = imEl.closest(".pwc-block");
        if (!block) return;
        var i = +imEl.dataset.i, j = +imEl.dataset.j;
        if (!st.items[i] || !st.items[i].images[j]) return;
        var im = st.items[i].images[j];
        var br = block.getBoundingClientRect();
        var PAD = 2; // 与流式预览的图片内边距一致（打印重建按归一化 fx/fy 定位，不依赖此像素值）
        var innerW = br.width - 2 - 2 * PAD, innerH = br.height - 2 - 2 * PAD;
        var iw = imEl.offsetWidth, ih = imEl.offsetHeight;
        var startX = e.clientX, startY = e.clientY;
        var startLeft = imEl.offsetLeft, startTop = imEl.offsetTop;
        var moved = false;
        e.preventDefault();
        try { imEl.setPointerCapture(e.pointerId); } catch (err) {}
        imEl.style.zIndex = 5;
        function onMove(ev) {
          var dx = ev.clientX - startX, dy = ev.clientY - startY;
          if (Math.abs(dx) + Math.abs(dy) > 2) moved = true;
          var nl = Math.max(PAD, Math.min(PAD + Math.max(0, innerW - iw), startLeft + dx));
          var nt = Math.max(PAD, Math.min(PAD + Math.max(0, innerH - ih), startTop + dy));
          imEl.style.left = nl + "px";
          imEl.style.top = nt + "px";
        }
        function onUp(ev) {
          document.removeEventListener("pointermove", onMove);
          document.removeEventListener("pointerup", onUp);
          imEl.style.zIndex = "";
          var left = parseFloat(imEl.style.left) || 0, top = parseFloat(imEl.style.top) || 0;
          // 归一化坐标（0~1，相对框内可移动范围）；一旦拖动即转为手动定位
          im.fx = Math.max(0, Math.min(1, (left - PAD) / Math.max(1, innerW - iw)));
          im.fy = Math.max(0, Math.min(1, (top - PAD) / Math.max(1, innerH - ih)));
          if (moved) { saveState(); renderCardPreview(); }
        }
        document.addEventListener("pointermove", onMove);
        document.addEventListener("pointerup", onUp);
      });
    }

    // 模板 CRUD
    $("pwProfileSave").addEventListener("click", function () {
      var name = $("pwProfileName").value.trim();
      if (!name) { $("pwProfileMsg").textContent = "请先填写模板名称"; return; }
      invoke("save_profile", [name, rawProfile()]).then(function (r) {
        $("pwProfileMsg").textContent = "已保存：" + r.name + ((r.errors && r.errors.length) ? ("（" + r.errors.join("；") + "）") : "");
        profileList();
      }).catch(function (e) { $("pwProfileMsg").textContent = "保存失败：" + e.message; });
    });
    $("pwProfileLoad").addEventListener("click", function () {
      var name = $("pwProfileList").value; if (!name) return;
      loadProfileInto(name).then(function () { $("pwProfileMsg").textContent = "已载入：" + name; }).catch(function (e) { $("pwProfileMsg").textContent = "载入失败：" + e.message; });
    });
    $("pwProfileDel").addEventListener("click", function () {
      var name = $("pwProfileList").value; if (!name) return;
      invoke("delete_profile", [name]).then(function () { $("pwProfileMsg").textContent = "已删除"; profileList(); });
    });

    // 打印
    $("pwPrint").addEventListener("click", function () { getProfile().then(printCard); });
    $("pwMPrint").addEventListener("click", function () { getProfile().then(printCard); });

    // 汇总/导出
    $("pwRefresh").addEventListener("click", function () { refreshPreview(); });
    $("pwExportJson").addEventListener("click", function () {
      refreshPreview().then(function () { download(new Blob([JSON.stringify(lastPayload, null, 2)], { type: "application/json" }), "paw_collected_" + st.assessment + ".json"); });
    });
    $("pwExportCsv").addEventListener("click", function () {
      refreshPreview().then(function () {
        var cols = lastPayload.columns;
        var csv = cols.join(",") + "\n" + lastPayload.rows.map(function (x) { return cols.map(function (c) { return x[c]; }).join(","); }).join("\n");
        download(new Blob(["﻿" + csv], { type: "text/csv" }), "paw_collected_" + st.assessment + ".csv");
      });
    });

    // 子通道下拉
    var plugins = meta().plugins || [];
    var sel = $("pawPlugin");
    sel.innerHTML = '<option value="">— 选择采集通道 Plugin —</option>' +
      plugins.map(function (p) { return '<option value="' + esc(p.plugin_id) + '">' + esc(p.ui_name || p.plugin_id) + '</option>'; }).join("");
    sel.addEventListener("change", function () { selectPlugin(sel.value); });

    if (!st.items.length) {
      for (var i = 1; i <= 10; i++) st.items.push(makeItem("choice", String(i)));
      saveState();
    }
    renderRoster(); renderGrid(); renderSummary(); refreshPreview();
  }

  /* 暴露给子通道插件的共享桥（契约保持不变） */
  window.PawStation = {
    _state: null,
    state: function () { if (!this._state) this._state = (root && st) || loadState(); return this._state; },
    getRoster: function () { return (st ? st.roster : loadState().roster).slice(); },
    getProfile: getProfile,
    addRows: function (rows) {
      var target = st || loadState();
      (rows || []).forEach(function (r) { target.rows.push(r); });
      if (st) saveState();
      if (root) refreshPreview();
      return target.rows.length;
    },
    pushGrading: function (blocks) {
      var target = st || loadState();
      (blocks || []).forEach(function (b) { target.grading.push(b); });
      if (st) saveState();
      return target.grading.length;
    },
    getGrading: function () { return (st ? st.grading : loadState().grading).slice(); },
    clearGrading: function () { var t = st || loadState(); t.grading = []; if (st) saveState(); },
    refresh: function () { if (root && st) refreshPreview(); }
  };
  if (st) window.PawStation._state = st;

  bind();
})();
