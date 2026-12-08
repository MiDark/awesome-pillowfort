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
      eyebrow: "Pillowfort 作品集合",
      heroSub: "在画面上圈一处、写一句话，模型就照着改。这里是 Pillowfort 上的游戏：Google 官方展示的作品，以及玩家自己做出来的。",
      cta1: "开始浏览",
      cta2: "随便打开一款",
      featTitle: "先看这一款",
      featNote: "最能说明这套工具可以做出什么",
      allTitle: "全部作品",
      empty: "没有匹配的作品，换个关键词试试。",
      peerTitle: "其他工具的作品",
      peerSub: "用别的 AI 工具做出来的，放在这里作参照",
      peerNote: "这些作品不是用 Pillowfort 做的。列在这里，是为了给“同类工具目前能把游戏做到什么程度”一个对照。",
      aboutTitle: "关于这里",
      a1t: "这里收什么",
      a1l1: "作者公开发布、点开就能玩的作品。",
      a1l2: "官方展示的作品全部收录，其余来自玩家的公开分享。",
      a1l3: "作者没有公开署名的，就写「未公开」。",
      a2t: "开始之前",
      a2p1: "Pillowfort 目前对美国、印度、日本、墨西哥、尼日利亚、巴基斯坦、菲律宾的 18 岁以上用户开放。",
      a2p2: "部分作品的链接需要相应地区的账号才能打开。",
      footLeft: "更新于",
      footMid: "作品版权归各作者所有",
      footRight: "本站不托管游戏，链接均指向原作者的页面。",
      s1: "款 Pillowfort 作品", s2: "款官方展示", s3: "款玩家作品", s4: "款其他工具",
      search: "搜索作品或作者",
      gAll: "全部", gShow: "官方展示", gComm: "玩家作品",
      sortDefault: "默认", sortHot: "按热度", sortName: "按名称",
      open: "打开", official: "官方展示", community: "玩家作品",
      likes: "赞", by: "作者", noAuthor: "未公开",
      countOf: function (n, tt) { return n + " / " + tt; }
    },
    en: {
      skip: "Skip to content",
      eyebrow: "Pillowfort, in one place",
      heroSub: "Circle a spot on screen, type one line, and the model edits it. These are games made with Pillowfort: what Google showed off, and what players built themselves.",
      cta1: "Start browsing",
      cta2: "Open a random one",
      featTitle: "Start here",
      featNote: "The clearest example of what this tool can make",
      allTitle: "All works",
      empty: "Nothing matches. Try another keyword.",
      peerTitle: "Made with other tools",
      peerSub: "Built with different AI tools, kept here for reference",
      peerNote: "None of these used Pillowfort. They sit here to show how far a comparable tool can take a game today.",
      aboutTitle: "About",
      a1t: "What is listed",
      a1l1: "Work the author published publicly, that opens and plays.",
      a1l2: "Every official showcase piece, plus games players shared themselves.",
      a1l3: "Where the author is not public, the row says uncredited.",
      a2t: "Before you start",
      a2p1: "Pillowfort is open to users 18+ in the US, India, Japan, Mexico, Nigeria, Pakistan and the Philippines.",
      a2p2: "Some links need an account in one of those regions to open.",
      footLeft: "Updated",
      footMid: "Each work stays with its author",
      footRight: "No games are hosted here. Links go to the original creator's page.",
      s1: "Pillowfort works", s2: "official", s3: "player-made", s4: "other tools",
      search: "Search works or authors",
      gAll: "All", gShow: "Official", gComm: "Player-made",
      sortDefault: "Default", sortHot: "By likes", sortName: "By name",
      open: "Open", official: "Official", community: "Player-made",
      likes: "likes", by: "by", noAuthor: "uncredited",
      countOf: function (n, tt) { return n + " / " + tt; }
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

  function authorName(w) {
    var a = w.author || "";
    var i = a.indexOf(" / ");
    if (i > -1) return state.lang === "zh" ? a.slice(0, i).trim() : a.slice(i + 3).trim();
    return a || t("noAuthor");
  }
  function authorLink(w) {
    var name = esc(authorName(w));
    return w.authorUrl && w.authorUrl.indexOf("http") === 0
      ? '<a href="' + esc(w.authorUrl) + '" target="_blank" rel="noopener">' + name + "</a>" : name;
  }

  /* 没有实拍图时，用分类色 + 首字母生成一个有设计感的封面 */
  function coverStyle(w) {
    var c = catOf(w).color, h = hash(w.id);
    var angle = (h % 8) * 45 + 12;
    var x1 = 18 + (h % 40), y1 = 22 + ((h >> 5) % 40);
    return "background:radial-gradient(80% 80% at " + x1 + "% " + y1 + "%, " + hexA(c, .46) +
      " 0%, transparent 62%),linear-gradient(" + angle + "deg,#131720 0%,#191d26 58%,#0f1218 100%)";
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
  function coverHTML(w, cls) {
    if (w.image) {
      return '<span class="' + cls + ' has-img"><img src="assets/' + esc(w.image) + '" alt="' +
        esc(txt(w.title)) + '" loading="lazy" decoding="async"></span>';
    }
    return '<span class="' + cls + '" style="' + coverStyle(w) + '">' +
      '<span class="glyph" aria-hidden="true">' + esc(initial(w)) + "</span>" +
      '<span class="cover-grid" aria-hidden="true"></span></span>';
  }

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
      { n: PF.length, l: t("s1") }, { n: c.showcase || 0, l: t("s2") },
      { n: c.community || 0, l: t("s3") }, { n: c.peer || 0, l: t("s4") }
    ];
    $("#stats").innerHTML = data.map(function (d) {
      return "<div><dd>" + d.n + "</dd><dt>" + esc(d.l) + "</dt></div>";
    }).join("");
  }

  function renderFeature() {
    var top = ALL.filter(function (w) { return w.id === "bloom"; })[0] || PF[0];
    if (!top) { $("#feature").hidden = true; return; }
    var c = catOf(top);
    $("#feature").innerHTML =
      '<a class="feature-cover' + (top.image ? " has-img" : "") + '" href="' + esc(top.playUrl) +
        '" target="_blank" rel="noopener"' + (top.image ? "" : ' style="' + coverStyle(top) + '"') + '>' +
        (top.image
          ? '<img src="assets/' + esc(top.image) + '" alt="' + esc(txt(top.title)) + '">'
          : '<span class="glyph" aria-hidden="true">' + esc(initial(top)) + "</span>" +
            '<span class="cover-grid" aria-hidden="true"></span>') +
      "</a>" +
      '<div class="feature-body">' +
        '<div class="feature-tool">' +
          '<span class="badge badge-pf">' + t("official") + "</span>" +
          '<span class="cat-tag"><i style="background:' + c.color + '"></i>' + esc(txt(c)) + "</span>" +
        "</div>" +
        "<h3>" + esc(txt(top.title)) + "</h3>" +
        '<p class="by">' + t("by") + " " + authorLink(top) + "</p>" +
        "<p>" + esc(txt(top.desc)) + "</p>" +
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
        '<i style="background:' + CATS[k].color + '"></i>' + esc(txt(CATS[k])) +
        ' <span class="n">' + counts[k] + "</span></button>";
    });
    $("#chips").innerHTML = html;
    $("#chips").querySelectorAll(".chip").forEach(function (b) {
      b.addEventListener("click", function () {
        state.cat = b.dataset.cat;
        syncPressed("#chips", "data-cat", state.cat);
        renderGrid();
      });
    });
  }

  function syncPressed(sel, dataAttr, val) {
    $(sel).querySelectorAll("button").forEach(function (b) {
      b.setAttribute("aria-pressed", String(b.getAttribute(dataAttr) === val));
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
        syncPressed("#groupSeg", "data-val", state.group);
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
        syncPressed("#sortSeg", "data-val", state.sort);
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
    var c = catOf(w), isShow = w.group === "showcase";
    return '<article class="card">' +
      '<a class="card-cover-link" href="' + esc(w.playUrl) + '" target="_blank" rel="noopener" aria-label="' + esc(txt(w.title)) + '">' +
        coverHTML(w, "card-cover") +
        '<span class="badge ' + (isShow ? "badge-pf" : "badge-cm") + '">' + t(isShow ? "official" : "community") + "</span>" +
      "</a>" +
      '<div class="card-body">' +
        "<h3><a href=\"" + esc(w.playUrl) + '" target="_blank" rel="noopener">' + esc(txt(w.title)) + "</a></h3>" +
        '<p class="by">' + authorLink(w) + " · " + esc(txt(c)) + "</p>" +
        "<p>" + esc(txt(w.desc)) + "</p>" +
        '<div class="card-foot">' +
          '<span class="likes">' + (w.likes ? t("likes") + " " + esc(w.likes) : "") + "</span>" +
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
        coverHTML(w, "peer-cover") +
        '<span class="peer-body"><span class="peer-name">' + esc(txt(w.title)) + "</span>" +
        '<span class="peer-by">' + esc(w.author) + " · " + esc(txt(c)) + "</span></span></a>";
    }).join("");
  }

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
      window.open(pool[Math.floor(Math.random() * pool.length)].playUrl, "_blank", "noopener");
    });

    renderStatic(); renderChips(); renderControls(); renderFeature(); renderGrid(); renderPeer();
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
