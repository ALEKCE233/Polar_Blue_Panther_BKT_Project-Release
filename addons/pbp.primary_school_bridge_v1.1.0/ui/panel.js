/*
 * panel.js —— 小学课标 BKT 桥接模组「统一学科面板」控制器（v1.1.0 修订）
 * ------------------------------------------------------------------
 * 1. 学科清单只来自 window.PBPAddon.currentMeta().plugins（真实安装、带面板的学科插件），
 *    不做任何关键词猜测；勾选/活动状态再与后端 get_enabled_subjects 对齐。
 * 2. 勾选卡片 = set_subject_enabled(sid, bool)，开启即置为活动学科（Sofia 读取其提示词）。
 * 3. 点卡片空白处 = 展开/收起该学科插件自带 ui/panel.html + ui/panel.js。
 * 4. 学科面板内部的后端调用由插件自己的 panel.js 完成（带 plugin_id）。
 */
(function () {
  "use strict";
  var HOST = "pbp.primary_school_bridge";

  // 卡片展示顺序与图标（仅用于排序/图标；是否存在完全以插件清单为准）
  var ORDER = ["chinese", "math", "english", "science", "art", "steam", "stem"];
  var ICON = {
    chinese: "📖", math: "🔢", english: "🔤", science: "🔬",
    art: "🎨", steam: "🧪", stem: "🔧"
  };

  var statusMap = {};   // sid -> {installed, user_enabled, active, subject_cn, subject_en}
  var expandedSid = null; // 当前展开面板的学科

  function escH(x) {
    return String(x == null ? "" : x).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }

  function loadScript(src) {
    return new Promise(function (resolve) {
      var sc = document.createElement("script");
      sc.src = src;
      sc.onload = function () { resolve(); };
      sc.onerror = function () { resolve(); };
      document.body.appendChild(sc);
    });
  }

  function hostMeta() {
    if (window.PBPAddon && typeof window.PBPAddon.currentMeta === "function") {
      return window.PBPAddon.currentMeta() || {};
    }
    return {};
  }

  function invoke(method, args) {
    return window.PBPAddon.invoke(HOST, method, args || [], {});
  }

  /* 真实安装、带面板的学科插件（按 ORDER 排序） */
  function installedPlugins() {
    var plugins = hostMeta().plugins || [];
    return plugins.slice().sort(function (a, b) {
      var sa = (a.plugin_id || "").split(".").pop();
      var sb = (b.plugin_id || "").split(".").pop();
      var ia = ORDER.indexOf(sa), ib = ORDER.indexOf(sb);
      if (ia === -1) ia = 99;
      if (ib === -1) ib = 99;
      return ia - ib;
    });
  }

  async function fetchStatus() {
    statusMap = {};
    try {
      var r = await invoke("get_enabled_subjects");
      if (r && r.ok) {
        (r.result || []).forEach(function (s) {
          statusMap[s.subject] = s;
        });
      }
    } catch (e) { /* 状态拉取失败则按默认勾选渲染 */ }
  }

  function renderCards() {
    var box = document.getElementById("psSubjectCards");
    if (!box) return;
    var plugins = installedPlugins();
    if (!plugins.length) {
      box.innerHTML = '<span class="ps-cards-empty">未识别到已安装的学科插件 / No subject plugins detected.</span>';
      return;
    }
    var html = "";
    plugins.forEach(function (p) {
      var sid = (p.plugin_id || "").split(".").pop();
      var st = statusMap[sid] || {};
      var checked = st.user_enabled === true;   // 严格 opt-in：未显式勾选即不勾选
      var cross = !!st.cross_disciplinary;
      var cn = st.subject_cn || p.ui_name || sid;
      var en = st.subject_en || "";
      var cls = "ps-card" + (cross ? " cross" : "");
      // STEAM/STEM 跨学科主题不显示 AI 角标
      var aiBadge = "";
      html += '<div class="' + cls +
        '" data-sid="' + escH(sid) + '" data-pid="' + escH(p.plugin_id) + '">' +
        '<label style="display:flex;align-items:center;gap:8px;cursor:pointer;">' +
        '<input type="checkbox" data-role="chk" ' + (checked ? "checked" : "") + ' aria-label="' + escH(cn) + '">' +
        '<span class="ps-card-ico">' + (ICON[sid] || "📘") + "</span>" +
        '<span class="ps-card-txt"><span class="ps-card-name">' + escH(cn) +
        '</span><br><span class="ps-card-en">' + escH(en) + "</span></span>" +
        '</label>' +

        '<span class="ps-card-badge">' + (p.official ? "⭐" : "") + "</span>" +
        "</div>";
    });
    box.innerHTML = html;

    // 勾选：开关学科
    box.querySelectorAll(".ps-card").forEach(function (card) {
      var chk = card.querySelector('[data-role="chk"]');
      var viewBtn = card.querySelector('[data-role="view"]');
      var sid = card.dataset.sid;
      chk.addEventListener("change", function (ev) {
        onToggle(sid, chk.checked);
      });

    });

    // 渲染查看详情下拉菜单（所有已安装学科）
    renderViewSubjectDropdown();
  }


  // 渲染查看详情下拉菜单（所有已安装学科都可查看）
  function renderViewSubjectDropdown() {
    var sel = document.getElementById("psViewSubjectSel");
    if (!sel) return;
    var options = ['<option value="">— 不查看 —</option>'];
    Object.keys(statusMap).forEach(function (sid) {
      var st = statusMap[sid];
      if (!st) return;
      var cn = st.subject_cn || sid;
      options.push('<option value="' + escH(sid) + '"' + (sid === expandedSid ? " selected" : "") + '>' + escH(cn) + '</option>');
    });
    sel.innerHTML = options.join("");
    sel.onchange = function () {
      if (sel.value) {
        onView(sel.value);
      } else {
        collapseSubject();
      }
    };
  }

  async function onToggle(sid, enable) {
    try {
      var r = await invoke("set_subject_enabled", [sid, enable]);
      await fetchStatus();
      renderCards();
      if (r && r.ok) {
        if (enable) {
          await showSubject(sid);
        } else if (expandedSid === sid) {
          // 收起刚被取消勾选的学科；若后端有回退活动学科则展开它
          var fb = r.active_subject || null;
          if (fb) { await showSubject(fb); } else { collapseSubject(); }
        }
      }
    } catch (e) { /* 失败仅刷新状态 */ await fetchStatus(); renderCards(); }
  }

  async function onView(sid) {
    var st = statusMap[sid];
    if (st && st.user_enabled === false) {
      // 未勾选：不展开，仅给提示（避免把未启用学科置为活动）
      var body = document.getElementById("psSubjectBody");
      if (body) body.innerHTML = '<div class="ps-hint">请先勾选该学科卡片后再查看其面板。<br><span class="ps-en">Check this subject card before opening its panel.</span></div>';
      return;
    }
    if (expandedSid === sid) { collapseSubject(); return; }
    await showSubject(sid);
  }

  function defaultHint() {
    return '<div class="ps-hint">请勾选上方任一想追踪的学科卡片；首个勾选的学科将作为 AI 学情报告的活动学科。未勾选时系统保持学科中立。<br>' +
      '<span class="ps-en">Check a subject card to start. Until a subject is checked, AI reports stay subject-neutral.</span></div>';
  }

  function collapseSubject() {
    var body = document.getElementById("psSubjectBody");
    if (body) body.innerHTML = defaultHint();
    expandedSid = null;
    markActiveCard();
  }

  // 同步卡片视觉态：active = AI 活动学科（提示词来源）；viewing = 当前展开查看的卡片。
  // 二者解耦：勾 a、b 后回看 a，a 立即出现选中蓝框，b 仍保留 AI 角标。
  function markCardStates() {
    var box = document.getElementById("psSubjectCards");
    if (!box) return;
    box.querySelectorAll(".ps-card").forEach(function (c) {
      var st = statusMap[c.dataset.sid] || {};
      c.classList.toggle("active", !!st.active);
      c.classList.toggle("viewing", c.dataset.sid === expandedSid);
    });
  }
  var markActiveCard = markCardStates; // 向后兼容别名

  async function showSubject(sid) {
    var body = document.getElementById("psSubjectBody");
    if (!body) return;
    var plugins = hostMeta().plugins || [];
    var info = null;
    for (var i = 0; i < plugins.length; i++) {
      if ((plugins[i].plugin_id || "").split(".").pop() === sid) { info = plugins[i]; break; }
    }
    if (!info || !info.ui_panel) {
      body.textContent = "该学科插件未声明可用面板 / Subject panel missing";
      return;
    }
    // 注意：仅展开/查看面板，不写入“活动学科”。
    // 活动学科只由勾选动作（set_subject_enabled）改变，避免“打开面板就被默认成数学”。
    body.innerHTML = '<div class="ps-hint">加载中…</div>';
    var html;
    try {
      html = await fetch(window.PBPAddon.assetUrl(HOST, info.ui_panel)).then(function (r) { return r.text(); });
    } catch (e) {
      body.textContent = "面板加载失败 / Panel load failed: " + e;
      return;
    }
    body.innerHTML = html;
    var root = body.querySelector("[data-plugin-root]");
    if (root) { root.dataset.host = HOST; root.dataset.plugin = info.plugin_id; }
    var scripts = info.ui_scripts || [];
    for (var j = 0; j < scripts.length; j++) {
      await loadScript(window.PBPAddon.assetUrl(HOST, scripts[j]));
    }
    expandedSid = sid;
    await fetchStatus();
    markActiveCard();
  }

  async function bind() {
    if (!window.PBPAddon) return;
    await fetchStatus();
    renderCards();
    // 初始展开：活动学科，否则第一个已勾选学科
    var initial = null;
    Object.keys(statusMap).forEach(function (sid) {
      if (statusMap[sid].active) initial = sid;
    });
    if (!initial) {
      // 严格 opt-in：首屏不自动展开任何学科，仅当教师已显式勾选时展开第一个；
      // 未勾选任何学科时保持空白，AI 报告保持学科中立。
      var first = installedPlugins().map(function (p) { return (p.plugin_id || "").split(".").pop(); })
        .find(function (sid) { var st = statusMap[sid]; return !!(st && st.user_enabled === true); });
      initial = first || null;
    }
    if (initial) {
      // 首屏仅展开一个学科面板供查看，绝不写入活动学科；
      // 只有用户显式勾选（onToggle）才置活动学科，保证 Sofia 默认学科中立。
      var body = document.getElementById("psSubjectBody");
      if (body) {
        await showSubject(initial);
      }
    }
  }

  // 主程序重算后可调用 window.__psRefreshSubjects() 刷新勾选状态/活动卡片
  window.__psRefreshSubjects = function () {
    fetchStatus().then(function () {
      renderCards();
      markActiveCard();
    });
  };

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", bind);
  } else {
    bind();
  }
})();
