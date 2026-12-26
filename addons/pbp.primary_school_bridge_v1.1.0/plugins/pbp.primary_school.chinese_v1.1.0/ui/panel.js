/*
 * panel.js —— 小学学科 BKT 插件独立面板（v1.1.0，五学科通用渲染器）
 * 由宿主「小学课标学科配置」统一面板注入。
 *  - 知识组块 / 学科预警：带 plugin_id 调用本学科插件后端；
 *  - 核心素养维度 / 灰箱置信度：调用宿主桥接（不带 plugin_id）：
 *      evaluate_literacy(subject, bkt_result) / get_grey_box_confidence()
 * 只通过 window.PBPAddon 调用，不直接触碰主程序内部。
 */
(function () {
  "use strict";

  function escH(x) {
    return String(x == null ? "" : x).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }

  function setStatus(root, text, isErr) {
    var box = root.querySelector('[data-ps="state"]');
    if (!box) return;
    box.textContent = text || "";
    box.className = "ps-state addon-state" + (isErr ? " err" : " ok");
  }

  function latestResult() {
    try {
      if (window.state && window.state.lastResult) return window.state.lastResult;
      if (typeof state !== "undefined" && state.lastResult) return state.lastResult;
    } catch (e) {}
    return null;
  }

  function pct(v) {
    if (v == null || isNaN(v)) return "—";
    return Math.round(v * 100) + "%";
  }

  function gradeColor(score) {
    if (score == null) return "#9aa7b4";
    if (score >= 0.8) return "#197a45";
    if (score >= 0.4) return "#a86a10";
    return "#c0392b";
  }

  // 雷达轴短标签（按完整维度名）。数学三长名缩为 2 字；科学“态度责任”在展示层用
  // 中性短标签“责任意愿”；其余维度名本身 ≤4 字，直接使用。
  var SHORT_LABEL = {
    "会用数学眼光观察": "观察",
    "会用数学思维思考": "思维",
    "会用数学语言表达": "表达",
    "态度责任": "责任意愿"
  };
  function shortLabel(d) {
    if (SHORT_LABEL[d.name_cn]) return SHORT_LABEL[d.name_cn];
    return d.name_cn;
  }

  // 核心素养雷达（含蒙特卡洛 σ 误差带）
  function literacyRadar(dims) {
    var W = 260, H = 236, cx = 130, cy = 112, R = 72, n = dims.length;
    function pt(i, r) {
      var ang = -Math.PI / 2 + i * 2 * Math.PI / n;
      return [cx + Math.cos(ang) * r * R, cy + Math.sin(ang) * r * R];
    }
    function poly(vals) {
      return vals.map(function (v, i) {
        var p = pt(i, v);
        return p[0].toFixed(1) + "," + p[1].toFixed(1);
      }).join(" ");
    }
    var s = '<svg class="ps-radar" viewBox="0 0 ' + W + " " + H +
      '" width="100%" height="' + H + '" role="img" aria-label="核心素养雷达图">';
    // 网格环
    [0.25, 0.5, 0.75, 1].forEach(function (ring) {
      s += '<polygon points="' + poly(dims.map(function () { return ring; })) +
        '" fill="none" stroke="#dfe6f0" stroke-width="1"/>';
    });
    // 轴与标签
    dims.forEach(function (d, i) {
      var tip = pt(i, 1), lp = pt(i, 1.3);
      s += '<line x1="' + cx + '" y1="' + cy + '" x2="' + tip[0].toFixed(1) +
        '" y2="' + tip[1].toFixed(1) + '" stroke="#dfe6f0"/>';
      var anchor = "middle";
      if (lp[0] > cx + 8) anchor = "start";
      else if (lp[0] < cx - 8) anchor = "end";
      var short = shortLabel(d);
      s += '<text x="' + lp[0].toFixed(1) + '" y="' + lp[1].toFixed(1) +
        '" text-anchor="' + anchor + '" dominant-baseline="middle" font-size="10.5" fill="#27406b">' +
        escH(short) + "</text>";
    });
    // 误差带（score ± σ，半透明）
    var outer = dims.map(function (d) {
      return d.score == null ? 0 : Math.min(1, Math.max(0, d.score) + (d.std || 0));
    });
    s += '<polygon points="' + poly(outer) + '" fill="#4c8bd6" fill-opacity="0.18" stroke="none"/>';
    var vals = dims.map(function (d) {
      return d.score == null ? 0 : Math.max(0, Math.min(1, d.score));
    });
    // 未覆盖维度（无对应组块）：顶点画空心灰点，已覆盖画实心点
    s += '<polygon points="' + poly(vals) + '" fill="#2f6fb0" fill-opacity="0.34" stroke="#2f6fb0" stroke-width="1.6"/>';
    dims.forEach(function (d, i) {
      if (d.score == null) return;
      var p = pt(i, d.score);
      s += '<circle cx="' + p[0].toFixed(1) + '" cy="' + p[1].toFixed(1) +
        '" r="2.6" fill="#2f6fb0"/>';
    });
    s += "</svg>";
    return s;
  }

  // 五档学生学情分布（按学生跨组块平均掌握概率分档）。
  // v1.1.0 修订：点击任一档位条可展开该档具体学生名单（编号 + 平均 + 各知识组块得分）。
  function renderDistribution(root, res) {
    var box = root.querySelector('[data-ps="dist"]');
    if (!box) return;
    if (!res || !res.scores || !res.scores.length) {
      box.innerHTML = '<span class="ps-en">请先完成一轮 BKT 计算。</span>';
      return;
    }
    var perStu = {}; // uid -> { bySkill:{skill:final}, vals:[], avg }
    res.scores.forEach(function (r) {
      var p = (r.final != null) ? r.final : (r.score != null ? r.score / 100 : null);
      if (p == null) return;
      var rec = perStu[r.user_id] || (perStu[r.user_id] = { bySkill: {}, vals: [] });
      rec.bySkill[r.skill] = p;
      rec.vals.push(p);
    });
    var tiers = [
      { label: "已稳固掌握", min: 0.90, color: "#197a45" },
      { label: "基本掌握", min: 0.70, color: "#4c9a6b" },
      { label: "正在形成", min: 0.50, color: "#d9922b" },
      { label: "初步接触", min: 0.30, color: "#d2712a" },
      { label: "未建立", min: -1, color: "#c0392b" }
    ];
    var rosters = tiers.map(function () { return []; });
    Object.keys(perStu).forEach(function (uid) {
      var rec = perStu[uid];
      var avg = rec.vals.reduce(function (a, b) { return a + b; }, 0) / rec.vals.length;
      rec.avg = avg;
      for (var i = 0; i < tiers.length; i++) {
        if (avg >= tiers[i].min) { rosters[i].push(uid); break; }
      }
    });
    var total = Object.keys(perStu).length || 1;
    var maxN = Math.max.apply(null, rosters.map(function (r) { return r.length; }).concat([1]));
    var html = '<div class="ps-hint" style="margin:0 0 6px;">点击档位条可查看具体学生 / Click a tier to list students.</div>';
    tiers.forEach(function (t, i) {
      var list = rosters[i];
      var n = list.length;
      var w = Math.round(n / maxN * 100);
      var pp = Math.round(n / total * 100);
      html += '<div class="ps-dist-tier" data-tier="' + i + '">' +
        '<div class="ps-dist-row ps-dist-toggle"' + (n ? "" : ' style="cursor:default"') + '>' +
        '<div class="ps-dist-name" style="color:' + t.color + '"><span class="ps-dist-arrow">▶</span>' + t.label + "</div>" +
        '<div class="ps-dist-bar"><div class="ps-dist-fill" style="width:' + w +
        "%;background:" + t.color + ';"></div></div>' +
        '<div class="ps-dist-val">' + n + " <span class='ps-en'>人 · " + pp + "%</span></div></div>";
      if (n) {
        list.sort(function (a, b) { return perStu[b].avg - perStu[a].avg; });
        var rows = list.map(function (uid) {
          var rec = perStu[uid];
          var skills = Object.keys(rec.bySkill).map(function (sk) {
            return '<span class="ps-dist-sk">' + escH(sk) + " " + Math.round(rec.bySkill[sk] * 100) + "%</span>";
          }).join("");
          return '<div class="ps-dist-stu"><span class="ps-dist-stu-id">' + escH(uid) + "</span>" +
            '<span class="ps-dist-stu-avg" style="color:' + t.color + '">平均 ' + Math.round(rec.avg * 100) + "%</span>" +
            '<span class="ps-dist-stu-skills">' + skills + "</span></div>";
        }).join("");
        html += '<div class="ps-dist-roster">' + rows + "</div>";
      } else {
        html += '<div class="ps-dist-roster"><div class="ps-dist-empty">本档暂无学生 / No students in this tier.</div></div>';
      }
      html += "</div>";
    });
    box.innerHTML = html;
    // 绑定按档位展开/收起（空档位不响应）
    box.querySelectorAll(".ps-dist-tier").forEach(function (tierEl) {
      var toggle = tierEl.querySelector(".ps-dist-toggle");
      var idx = Number(tierEl.dataset.tier);
      if (!toggle || !rosters[idx].length) return;
      toggle.addEventListener("click", function () { tierEl.classList.toggle("open"); });
    });
  }

  // 素养维度雷达 + 数值/置信度图例
  function renderLiteracy(root, host, plugin) {
    var subject = plugin.split(".").pop();
    var box = root.querySelector('[data-ps="literacy"]');
    if (!box) return;
    var res = latestResult();
    if (!res || !res.scores) {
      box.innerHTML = '<span class="ps-en">请先在主界面完成一轮 BKT 计算，再查看核心素养评估。</span>';
      return;
    }
    box.innerHTML = '<span class="ps-en">评估中…</span>';
    window.PBPAddon.invoke(host, "evaluate_literacy", [subject, res, true], {})
      .then(function (r) {
        if (!r || !r.ok) { box.innerHTML = escH((r && r.error) || "素养评估失败"); return; }
        var ev = r.result || {};
        if (!ev.ok) { box.innerHTML = escH(ev.error || "素养评估失败"); return; }
        var dims = ev.dimensions || [];
        var html = literacyRadar(dims);
        dims.forEach(function (d) {
          var has = d.score != null;
          var w = has ? Math.round(d.score * 100) : 0;
          var conf = "";
          if (d.confidence) {
            conf = ' · <span style="color:' +
                   (d.confidence.key === "high" ? "#197a45" : d.confidence.key === "mid" ? "#a86a10" : "#c0392b") +
                   ';">σ ' + (d.std != null ? d.std.toFixed(3) : "—") + " " + escH(d.confidence.label_cn) + "</span>";
          }
          var label = has ? (d.grade ? escH(d.grade.grade_label) : "—") : "无对应组块";
          html += '<div class="ps-lit-row">' +
            '<div class="ps-lit-name">' + escH(d.name_cn) +
            '<span class="ps-en"> ' + escH(d.name_en) + "</span>" + conf + "</div>" +
            '<div class="ps-lit-bar"><div class="ps-lit-fill" style="width:' + w +
            '%;background:' + gradeColor(d.score) + ';"></div></div>' +
            '<div class="ps-lit-val" style="color:' + gradeColor(d.score) + ';">' +
            (has ? pct(d.score) : "—") + "</div>" +
            '<div class="ps-lit-grade">' + label + "</div></div>";
        });
        var overall = ev.overall_avg == null ? "—" : pct(ev.overall_avg);
        html += '<div class="ps-lit-overall">学科总体掌握：<b>' + overall + "</b>" +
          (ev.overall_grade ? "（" + escH(ev.overall_grade.grade_label) + "）" : "") + "</div>";
        if (ev.unmatched_items && ev.unmatched_items.length) {
          html += '<div class="ps-en" style="margin-top:4px;">未归入素养维度的组块：' +
            escH(ev.unmatched_items.join("、")) + "</div>";
        }
        box.innerHTML = html;
        renderGreyBox(root, host, ev);
      })
      .catch(function (e) { box.innerHTML = "素养评估异常：" + escH(e); });
  }

  // 灰箱联动状态栏
  function renderGreyBox(root, host, litEv) {
    var section = root.querySelector('[data-ps="gbSection"]');
    var box = root.querySelector('[data-ps="greybox"]');
    if (!section || !box) return;
    window.PBPAddon.invoke(host, "get_grey_box_confidence", [], {})
      .then(function (r) {
        if (!r || !r.ok) { section.style.display = "none"; return; }
        var c = r.result || {};
        if (!c.available) { section.style.display = "none"; return; }
        var html = "";
        if (!c.active) {
          section.style.display = "block";
          box.innerHTML = '<div style="color:#197a45;">当前为白箱模式，结果与标准 BKT 一致，无置信区间数据。</div>';
          return;
        }
        section.style.display = "block";
        html += "<div>当前模式：灰箱（α=" + Math.round((c.alpha || 0) * 100) + "%）。" +
          "本会话" + (c.ran_in_session ? "已执行过灰箱计算" : "尚未执行灰箱计算（点击灰箱面板“运行”）") + "。</div>";
        var mc = c.monte_carlo;
        if (mc && mc.available) {
          html += "<div>蒙特卡洛采样：" + escH(mc.n_samples) + " 次已完成。</div>";
          var nLow = (litEv && litEv.grey_box && litEv.grey_box.low_confidence_count) || 0;
          if (nLow > 0) {
            html += '<div style="color:#c0392b;">⚠️ 有 ' + nLow + " 个学生·组块掌握状态不稳定（σ&gt;0.10），建议再做 2~3 次练习后重评。</div>";
          } else {
            html += '<div style="color:#197a45;">各素养维度掌握状态较稳定。</div>';
          }
        } else {
          html += '<div class="ps-en">尚未生成蒙特卡洛置信度（可在灰箱面板运行采样）。</div>';
        }
        box.innerHTML = html;
      })
      .catch(function () { section.style.display = "none"; });
  }

  function render() {
    var root = document.querySelector("#psSubjectBody [data-plugin-root]");
    if (!root) return;
    var host = root.dataset.host;
    var plugin = root.dataset.plugin;
    if (!host || !plugin || !window.PBPAddon) return;
    var blocksBox = root.querySelector('[data-ps="blocks"]');
    var alertsBox = root.querySelector('[data-ps="alerts"]');

    // 知识组块（本学科插件）
    window.PBPAddon.invoke(host, "get_knowledge_blocks", [], {}, plugin)
      .then(function (r) {
        if (!r || !r.ok) { setStatus(root, "知识组块读取失败：" + ((r && r.error) || "?"), true); return; }
        var list = r.result || [];
        if (blocksBox) {
          blocksBox.innerHTML = list.map(function (b) {
            var chips = (b.children || []).map(function (c) {
              return '<span class="ps-chip">' + escH(c) + "</span>";
            }).join("");
            return '<div class="ps-block"><div class="ps-block-name">' + escH(b.name) +
                   '</div><div class="ps-chips">' + chips + "</div></div>";
          }).join("");
        }
      }).catch(function (e) { setStatus(root, "知识组块请求异常：" + e, true); });

    // 学科预警规则（本学科插件）
    window.PBPAddon.invoke(host, "check_alert", [{}], {}, plugin)
      .then(function (r) {
        if (!r || !r.ok) { return; }
        var list = r.result || [];
        if (alertsBox) {
          alertsBox.innerHTML = list.map(function (a) {
            return '<div class="ps-alert"><div class="ps-alert-rule">' + escH(a.rule) +
                   '</div><div class="ps-alert-msg">' + escH(a.msg) + "</div></div>";
          }).join("");
        }
      }).catch(function () { /* 预警失败不阻塞知识组块展示 */ });

    // v1.1.0：五档学情分布（纯前端由 BKT 结果统计）
    renderDistribution(root, latestResult());

    // v1.1.0：核心素养维度 + 灰箱置信度（宿主桥接）
    renderLiteracy(root, host, plugin);
  }

  // 主界面重新计算后，宿主若派发刷新事件，本面板同步刷新素养
  window.__psRefreshSubject = render;

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", render);
  } else {
    render();
  }
})();
