/* 匿名电子阅卷台子通道面板 */
(function () {
  "use strict";
  var root = document.querySelector("#pawPluginBody [data-plugin-root]");
  if (!root) return;
  var HOST = root.dataset.host, PID = root.dataset.plugin;
  var AID = null, cur = null, count = { total: 0, graded: 0 };
  function $(id) { return root.querySelector("#" + id); }
  function invoke(method, args) {
    return window.PBPAddon.invoke(HOST, method, args || [], {}, PID).then(function (r) {
      if (!r || !r.ok) throw new Error((r && r.error) || "请求失败");
      return r.result;
    });
  }
  function showCard() {
    invoke("next_item", [AID]).then(function (r) {
      if (!r.ok) {
        $("blCard").textContent = "没有待阅卷项。"; cur = null; prog(); return;
      }
      cur = r.item;
      var reference = cur.reference_only === true || cur.sub_type === "judge_line" ||
        (cur.full_score === 0 && !(cur.is_dispute));
      var rub = r.rubric, full = rub ? rub.full_score : (cur.full_score == null ? 10 : cur.full_score);
      var img = "";
      if (cur.image_b64) {
        img = '<div style="margin:6px 0;"><img src="data:image/jpeg;base64,' + cur.image_b64 +
          '" style="max-width:100%;border:1px solid #d6e0ec;border-radius:6px;background:#fff;"></div>';
      } else if (cur.image_path) {
        img = '<div class="hint">题块文件：' + cur.image_path + '</div>';
      }
      var tag = cur.is_dispute ? '<span class="warn">【争议复核 · ' + (cur.dispute_type || "") + '】</span>' : '';
      var mod = cur.module_id ? '　组块 ' + cur.module_id : '';
      var head = '<div class="b">匿名编号 <b>' + cur.anon_id + '</b>　题块 <b>' + cur.region_id + '</b>' + tag +
        '　页 ' + cur.page_no + mod +
        (reference ? '（参考，不计分）' : '（满分 ' + full + '）');
      var hint = reference
        ? '<div class="hint">身份已隐藏。此为判断题后横线的书写内容，仅供阅卷参考，不单独计分（√× 已由客观题判分）。</div>'
        : '<div class="hint">身份已隐藏。下图为 OMR 裁切的作答区（' + (cur.is_dispute ? "争议客观题，请核对涂卡" : "主观题") + '）。</div>';
      var body = reference
        ? '<div style="margin-top:6px;">查看备注 <input type="text" id="blComment" style="width:280px;" placeholder="可选"></div>' +
          '<div><button class="primary" id="blSubmit">确认查看（不计分）</button></div></div>'
        : '<div style="margin-top:6px;">给分 <input type="number" id="blScore" value="" min="0" max="' + full + '" style="width:80px;">' +
          ' 评语 <input type="text" id="blComment" style="width:240px;" placeholder="可选"></div>' +
          '<div><button class="primary" id="blSubmit">提交评分</button></div></div>';
      $("blCard").innerHTML = head + hint + img + body;
      $("blSubmit").addEventListener("click", function () {
        if (reference) {
          invoke("submit_score", [AID, cur.anon_id, null, ($("blComment") || {}).value || ""]).then(function () {
            count.graded++; prog(); showCard();
          });
        } else {
          var sc = parseFloat($("blScore").value);
          if (isNaN(sc)) { alert("请输入分数"); return; }
          invoke("submit_score", [AID, cur.anon_id, sc, $("blComment").value]).then(function () {
            count.graded++; prog(); showCard();
          });
        }
      });
    });
  }
  function prog() {
    if (!AID) return;
    invoke("list_queues", [AID]).then(function (r) {
      $("blProg").textContent = "已评 " + (r.graded_count || 0) + " / 待评 " + r.subjective_queue_count;
    }).catch(function () {});
  }
  $("blInit").addEventListener("click", function () {
    if (!window.PawStation) { $("blOut").textContent = "采集台未就绪。"; return; }
    var blocks = window.PawStation.getGrading();
    if (!blocks.length) { $("blOut").textContent = "暂无主观题/争议块。请先在 OMR 通道识别并“转阅卷台”。"; return; }
    AID = $("blAssess").value.trim() || "assessment";
    var regions = {};
    blocks.forEach(function (b) {
      // 保留显式 0（判断题书写线，参考不计分）；仅缺省才按 10 兜底
      if (b.region_id) regions[b.region_id] = { region_id: b.region_id, full_score: (b.full_score == null ? 10 : b.full_score) };
    });
    var regs = Object.keys(regions).map(function (k) { return regions[k]; });
    invoke("init_queue", [AID, blocks, regs, 42]).then(function (r) {
      count.total = r.total; count.graded = 0;
      $("blOut").textContent = "已建立匿名队列，共 " + r.total + " 题块，顺序已随机。";
      showCard();
    }).catch(function (e) { $("blOut").textContent = "建队失败：" + e.message; });
  });
  $("blNext").addEventListener("click", showCard);
  $("blFinish").addEventListener("click", function () {
    if (!AID) return;
    invoke("finalize_queue", [AID]).then(function (r) {
      var rows = (r.results || []).filter(function (x) {
        // 判断题书写线等“参考不计分”块不产生 BKT 0/1 记录
        return !(x.reference_only === true || x.binary === null);
      }).map(function (x) {
        var bin = (x.binary != null) ? x.binary : (((parseFloat(x.score) || 0) / (x.full_score || 10)) >= 0.6 ? 1 : 0);
        // 争议块 region_id 为题号；书写线 region 形如 Q3:line 已在上一步过滤
        return { student_id: x.student_id, item_id: (x.item_id || x.region_id), score: bin, source: "blind_grading", confidence: 1.0, module_id: x.module_id || "" };
      });
      var n = window.PawStation ? window.PawStation.addRows(rows) : 0;
      if (window.PawStation) window.PawStation.clearGrading();
      $("blOut").textContent = "完成阅卷 " + (r.total_graded || 0) + " 题，已汇入 " + rows.length + " 条（采集台累计 " + n + "）。";
      $("blCard").textContent = "";
    });
  });
})();
