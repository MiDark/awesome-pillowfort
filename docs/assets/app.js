/* Awesome Pillowfort — 中英双语前端，无依赖 */
(function () {
  "use strict";

  var ALL = window.WORKS || [];
  var CATS = window.CATS || {};
  var META = window.WORKS_META || { updated: "", total: 0, counts: {} };
  var GH_URL = "https://github.com/MiDark/awesome-pillowfort";

  var PF = ALL.filter(function (w) { return w.group !== "peer"; });
  var PEER = ALL.filter(function (w) { return w.group === "peer"; });

  var I18N = {
    zh: {
      skip: "跳到正文",
      eyebrow: "Pillowfort 作品索引",
      heroSub: "在运行中的画面上圈一处，写一句话，模型就照着改。这份清单收录 Google Pillowfort 官方 showcase 全部 8 款，以及 X 上作者自己贴出来的 8 款自制作品，逐条标注作者与原帖。",
      cta1: "开始浏览",
      cta2: "随机打开一款",
      featTitle: "先看这一款",
      featNote: "官方展示里最能说明这套工具能力的一款",
      allTitle: "Pillowfort 作品",
      empty: "没有匹配的作品，换个关键词试试。",
      peerTitle: "同类工具对照",
      peerSub: "不是 Pillowfort 做的，仅用于对照能力上限",
      peerNote: "下面这些用 Claude Fable 5.2 完成，不属于 Pillowfort。放在最后只为回答一个问题：同类工具目前能把作品做到什么程度。",
      aboutTitle: "关于这份清单",
      a1t: "收录标准",
      a1l1: "官方组只收 showcase 里真实存在的作品。",
      a1l2: "社区组只收 X 上能点到的原帖，作者名按页面原文。",
      a1l3: "官方未公布作者就写「未公开」，未取到固定链接就注明指向主页。",
      a2t: "使用前提",
      a2p1: "Pillowfort 仅对 7 个国家 18 岁以上用户开放，中国大陆直连入口返回 HTTP 000。",
      a2p2: "单款作品有 /pillowfort/title/<id> 形式的地址，但官方未公布完整映射，官方组因此指向 showcase 入口。",
      a3t: "数据来源",
      a3p1: "Pillowfort 事实来自 TechCrunch（含其更正）与 Google 官方口径的多家转述。",
      a3p2: "社区作品于 2026-12-08 在 X 搜索「Pillowfort」时实抓，全部未实机试玩。",
      footLeft: "整理于",
      footMid: "清单内容 CC0-1.0，作品版权归各作者",
      footRight: "本站不托管任何游戏，所有链接指向原作者页面或官方入口。",
      s1: "Pillowfort 作品", s2: "官方 showcase", s3: "社区自制", s4: "同类对照",
      search: "搜索作品或作者",
      gAll: "全部", gShow: "官方策展", gComm: "社区自制",
      sortDefault: "默认", sortHot: "按互动", sortName: "按名称",
      open: "打开", official: "官方", community: "社区",
      likes: "赞", by: "作者", noAuthor: "未公开",
      countOf: function (n, tt) { return "显示 " + n + " / " + tt + " 款"; }
    },
    en: {
      skip: "Skip to content",
      eyebrow: "A Pillowfort index",
      heroSub: "Circle something in a running game, type one line, and the model edits that spot. This list records all eight works in Google Pillowfort's official showcase plus eight self-made games authors posted on X, each with its author and original post.",
      cta1: "Start browsing",
      cta2: "Open a random one",
      featTitle: "Start here",
      featNote: "The official piece that best shows what this tool can do",
      allTitle: "Pillowfort works",
      empty: "Nothing matches. Try another keyword.",
      peerTitle: "Comparable tool, for reference",
      peerSub: "Not made with Pillowfort; here only to show the ceiling",
      peerNote: "These were built with Claude Fable 5.2 and are not Pillowfort work. They sit at the end to answer one question: how far can a tool of this class take a game today.",
      aboutTitle: "About this list",
      a1t: "Inclusion rules",
      a1l1: "Official rows must exist in the showcase.",
      a1l2: "Community rows must point to a live post on X, with the author name as displayed.",
      a1l3: "Uncredited stays uncredited; a missing permalink is stated.",
      a2t: "Before you try",
      a2p1: "Pillowfort is open to users 18+ in seven countries. The entry point returns HTTP 000 from mainland China.",
      a2p2: "Individual games live at /pillowfort/title/<id>, but Google publishes no full mapping, so official rows link to the showcase entry.",
      a3t: "Sources",
      a3p1: "Pillowfort facts come from TechCrunch (including its correction) and multiple relays of Google's announcement.",
      a3p2: "Community work was captured on 2026-12-08 from an X search for Pillowfort. None of it has been play-tested by us.",
      footLeft: "Compiled",
      footMid: "List content is CC0-1.0; each work stays with its author",
      footRight: "No games are hosted here. Links point to the original creator's page or the official entry.",
      s1: "Pillowfort works", s2: "official showcase", s3: "community", s4: "for reference",
      search: "Search works or authors",
      gAll: "All", gShow: "Official", gComm: "Community",
      sortDefault: "Default", sortHot: "By likes", sortName: "By name",
      open: "Open", official: "Official", community: "Community",
      likes: "likes", by: "by", noAuthor: "uncredited",
      countOf: function (n, tt) { return "Showing " + n + " / " + tt; }
    }
  };

  var state = { lang: "zh", cat: "all", group: "all", sort: "default", q: "" };

  function $(s, r) { return (r || document).querySelector(s); }
  function t(k) { return I18N[state.lang][k]; }
  function txt(v) { return (typeof v === "object" && v !== null) ? (v[state.lang] || v.zh || v.en) : v; }

  function hash(str) {
    var h = 2166136261;
    for (var i = 0; i < str.length; i++) { h ^= str.charCodeAt(i); h = Math.imul(h, 16777619); }
    return Math.abs(h);
  }
  function parseLikes(s) {
    if (!s) return -1;
    var m = String(s).trim().toLowerCase();
    if (/k$/.test(m)) return parseFloat(m) * 1000;
    var n = parseFloat(m.replace(/,/g, ""));
    return isNaN(n) ? -1 : n;
  }
  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  function catOf(w) { return CATS[w.category] || { zh: "未分类", en: "Unclassified", color: "#9AA0A6" }; }
  function isPF(w) { return w.group !== "peer"; }

  /* 程序化封面：分类色光斑 + 细网格 + 首字，不依赖任何外部图片 */
  function coverStyle(w) {
    var c = catOf(w).color;
    var h = hash(w.id);
    var angle = (h % 8) * 45 + 12;
    var x1 = 18 + (h % 40), y1 = 22 + ((h >> 5) % 40);
    return "background:" +
      "radial-gradient(78% 78% at " + x1 + "% " + y1 + "%, " + hexA(c, .46) + " 0%, transparent 62%)," +
      "linear-gradient(" + angle + "deg, #101319 0%, #15181f 58%, #0d0f13 100%);";
  }
  function hexA(hex, a) {
    var r = parseInt(hex.slice(1, 3), 16), g = parseInt(hex.slice(3, 5), 16), b = parseInt(hex.slice(5, 7), 16);
    return "rgba(" + r + "," + g + "," + b + "," + a + ")";
  }
  function initial(w) {
    var s = String(w.title.en || w.title.zh || "?").trim();
    var m = s.match(/[A-Za-z0-9]/);
    return (m ? m[0] : s.charAt(0)).toUpperCase();
  }

  /* ---------- 渲染 ---------- */
  function renderStatic() {
    document.querySelectorAll("[data-i18n]").forEach(function (el) {
      var k = el.getAttribute("data-i18n");
      if (I18N[state.lang][k]) el.textContent = I18N[state.lang][k];
    });
    document.documentElement.lang = state.lang === "zh" ? "zh-CN" : "en";
    document.title = state.lang === "zh"
      ? "Awesome Pillowfort — 用 Google Pillowfort 做出来的游戏"
      : "Awesome Pillowfort — Games made with Google Pillowfort";
    $("#q").placeholder = t("search");
    $("#updated").textContent = META.updated || "—";
    $("#ghLink").href = GH_URL;
    $(".lang-cur").textContent = state.lang === "zh" ? "中文" : "EN";
    $(".lang-alt").textContent = state.lang === "zh" ? "EN" : "中文";
    renderStats();
  }

  function renderStats() {
    var c = META.counts || {};
    var data = [
      { n: PF.length, l: t("s1") },
      { n: c.showcase || 0, l: t("s2") },
      { n: c.community || 0, l: t("s3") },
      { n: c.peer || 0, l: t("s4") }
    ];
    $("#stats").innerHTML = data.map(function (d) {
      return "<div><dt>" + esc(d.l) + "</dt><dd>" + d.n + "</dd></div>";
    }).join("");
  }

  /* 作者名若写成「中文 / English」，按当前语言取对应一段 */
  function authorName(w) {
    var a = w.author || "";
    var i = a.indexOf(" / ");
    if (i > -1) {
      var zh = a.slice(0, i).trim(), en = a.slice(i + 3).trim();
      return state.lang === "zh" ? zh : en;
    }
    return a || t("noAuthor");
  }

  function authorLink(w) {
    var name = authorName(w);
    return w.authorUrl && w.authorUrl.indexOf("http") === 0
      ? '<a href="' + esc(w.authorUrl) + '" target="_blank" rel="noopener">' + esc(name) + "</a>"
      : esc(name);
  }

  function renderFeature() {
    var top = ALL.filter(function (w) { return w.id === "bloom"; })[0] || PF[0];
    if (!top) { $("#feature").hidden = true; return; }
    var c = catOf(top);
    $("#feature").innerHTML =
      '<a class="feature-cover" href="' + esc(top.playUrl) + '" target="_blank" rel="noopener" style="' + coverStyle(top) + '">' +
        '<span class="glyph" aria-hidden="true">' + esc(initial(top)) + "</span>" +
        '<span class="cover-grid" aria-hidden="true"></span>' +
      "</a>" +
      '<div class="feature-body">' +
        '<div class="feature-tool">' +
          '<span class="badge badge-pf">' + t("official") + "</span>" +
          '<span class="cat-tag"><i style="background:' + c.color + '"></i>' + esc(txt(c)) + "</span>" +
        "</div>" +
        "<h3>" + esc(txt(top.title)) + "</h3>" +
        '<p class="by">' + t("by") + " " + authorLink(top) + "</p>" +
        "<p>" + esc(txt(top.desc)) + "</p>" +
        '<p class="feat-note">' + esc(txt(top.note)) + "</p>" +
        '<div class="feature-actions">' +
          '<a class="btn btn-primary" href="' + esc(top.playUrl) + '" target="_blank" rel="noopener">' + t("open") + " ↗</a>" +
        "</div>" +
      "</div>";
  }

  function renderChips() {
    var counts = {};
    PF.forEach(function (w) { counts[w.category] = (counts[w.category] || 0) + 1; });
    var keys = Object.keys(CATS).filter(function (k) { return counts[k]; });
    var html = '<button class="chip" type="button" data-cat="all" aria-pressed="' + (state.cat === "all") + '">' +
      esc(t("gAll")) + ' <span class="n">' + PF.length + "</span></button>";
    keys.forEach(function (k) {
      html += '<button class="chip" type="button" data-cat="' + k + '" aria-pressed="' + (state.cat === k) + '">' +
        '<i style="width:6px;height:6px;border-radius:50%;background:' + CATS[k].color + ';display:block"></i>' +
        esc(txt(CATS[k])) + ' <span class="n">' + counts[k] + "</span></button>";
    });
    $("#chips").innerHTML = html;
    $("#chips").querySelectorAll(".chip").forEach(function (b) {
      b.addEventListener("click", function () {
        state.cat = b.dataset.cat;
        syncPressed("#chips", "cat", state.cat, "data-cat");
        renderGrid();
      });
    });
  }

  function syncPressed(sel, attr, val, dataAttr) {
    $(sel).querySelectorAll("button").forEach(function (b) {
      var v = dataAttr ? b.getAttribute(dataAttr) : b.dataset[attr];
      b.setAttribute("aria-pressed", String(v === val));
    });
  }

  function renderControls() {
    var groups = [["all", t("gAll")], ["showcase", t("gShow")], ["community", t("gComm")]];
    $("#groupSeg").innerHTML = groups.map(function (g) {
      return '<button type="button" data-val="' + g[0] + '" aria-pressed="' + (state.group === g[0]) + '">' + esc(g[1]) + "</button>";
    }).join("");
    $("#groupSeg").querySelectorAll("button").forEach(function (b) {
      b.addEventListener("click", function () {
        state.group = b.dataset.val;
        syncPressed("#groupSeg", "val", state.group);
        renderGrid();
      });
    });

    var sorts = [["default", t("sortDefault")], ["hot", t("sortHot")], ["name", t("sortName")]];
    $("#sortSeg").innerHTML = sorts.map(function (s) {
      return '<button type="button" data-val="' + s[0] + '" aria-pressed="' + (state.sort === s[0]) + '">' + esc(s[1]) + "</button>";
    }).join("");
    $("#sortSeg").querySelectorAll("button").forEach(function (b) {
      b.addEventListener("click", function () {
        state.sort = b.dataset.val;
        syncPressed("#sortSeg", "val", state.sort);
        renderGrid();
      });
    });
  }

  function filtered() {
    var q = state.q.trim().toLowerCase();
    var out = PF.filter(function (w) {
      if (state.cat !== "all" && w.category !== state.cat) return false;
      if (state.group !== "all" && w.group !== state.group) return false;
      if (!q) return true;
      return [w.title.zh, w.title.en, w.author, w.desc.zh, w.desc.en, (w.tags || []).join(" ")]
        .join(" ").toLowerCase().indexOf(q) > -1;
    });
    if (state.sort === "hot") out = out.slice().sort(function (a, b) { return parseLikes(b.likes) - parseLikes(a.likes); });
    if (state.sort === "name") out = out.slice().sort(function (a, b) { return txt(a.title).localeCompare(txt(b.title)); });
    return out;
  }

  function card(w) {
    var c = catOf(w);
    var isShow = w.group === "showcase";
    return '<article class="card">' +
      '<a class="card-cover" href="' + esc(w.playUrl) + '" target="_blank" rel="noopener" style="' + coverStyle(w) + '" aria-label="' + esc(txt(w.title)) + '">' +
        '<span class="glyph" aria-hidden="true">' + esc(initial(w)) + "</span>" +
        '<span class="cover-grid" aria-hidden="true"></span>' +
      "</a>" +
      '<div class="card-body">' +
        '<div class="card-top">' +
          '<span class="badge ' + (isShow ? "badge-pf" : "badge-cm") + '">' + t(isShow ? "official" : "community") + "</span>" +
          '<span class="cat-tag"><i style="background:' + c.color + '"></i>' + esc(txt(c)) + "</span>" +
        "</div>" +
        "<h3><a href=\"" + esc(w.playUrl) + '" target="_blank" rel="noopener">' + esc(txt(w.title)) + "</a></h3>" +
        '<p class="by">' + t("by") + " " + authorLink(w) + "</p>" +
        "<p>" + esc(txt(w.desc)) + "</p>" +
        '<div class="card-foot">' +
          '<span class="likes">' + (w.likes ? t("likes") + " <b>" + esc(w.likes) + "</b>" : "&nbsp;") + "</span>" +
          '<a class="go" href="' + esc(w.playUrl) + '" target="_blank" rel="noopener">' + t("open") + " ↗</a>" +
        "</div>" +
      "</div>" +
    "</article>";
  }

  function renderGrid() {
    var list = filtered();
    $("#countNote").textContent = t("countOf")(list.length, PF.length);
    $("#empty").hidden = list.length > 0;
    $("#grid").innerHTML = list.map(card).join("");
  }

  function renderPeer() {
    $("#peerGrid").innerHTML = PEER.map(function (w) {
      var c = catOf(w);
      return '<a class="peer-card" href="' + esc(w.playUrl) + '" target="_blank" rel="noopener">' +
        '<span class="peer-cover" style="' + coverStyle(w) + '"><span class="glyph" aria-hidden="true">' + esc(initial(w)) + "</span></span>" +
        '<span class="peer-body">' +
          '<span class="peer-name">' + esc(txt(w.title)) + "</span>" +
          '<span class="peer-by">' + esc(w.author) + " · " + esc(txt(c)) + "</span>" +
        "</span></a>";
    }).join("");
  }

  /* ---------- 交互 ---------- */
  function setLang(lang) {
    state.lang = lang;
    try { localStorage.setItem("ap-lang", lang); } catch (e) {}
    renderStatic(); renderChips(); renderControls(); renderFeature(); renderGrid(); renderPeer();
  }

  function init() {
    try {
      var saved = localStorage.getItem("ap-lang");
      if (saved === "zh" || saved === "en") state.lang = saved;
    } catch (e) {}

    $("#langBtn").addEventListener("click", function () { setLang(state.lang === "zh" ? "en" : "zh"); });

    var q = $("#q"), timer;
    q.addEventListener("input", function () {
      clearTimeout(timer);
      timer = setTimeout(function () { state.q = q.value; renderGrid(); }, 110);
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "/" && document.activeElement !== q) { e.preventDefault(); q.focus(); }
      if (e.key === "Escape" && document.activeElement === q) { q.value = ""; state.q = ""; renderGrid(); }
    });

    $("#randomBtn").addEventListener("click", function () {
      var pool = filtered();
      if (!pool.length) pool = PF;
      var w = pool[Math.floor(Math.random() * pool.length)];
      window.open(w.playUrl, "_blank", "noopener");
    });

    renderStatic(); renderChips(); renderControls(); renderFeature(); renderGrid(); renderPeer();
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
