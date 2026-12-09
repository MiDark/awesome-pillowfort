/* Pillowfort Arcade — 中英双语，无依赖 */
(function () {
  "use strict";

  var ALL = window.WORKS || [];
  var CATS = window.CATS || {};
  var META = window.WORKS_META || { updated: "", total: 0, counts: {} };
  var GH_URL = "https://github.com/MiDark/awesome-pillowfort";

  var PF = ALL.filter(function (w) { return w.group !== "peer"; });
  var PEER = ALL.filter(function (w) { return w.group === "peer"; });
  var WITH_IMG = PF.filter(function (w) { return w.image; });

  var I18N = {
    zh: {
      skip: "跳到作品", brandSub: "作品集",
      navGames: "作品", navOfficial: "官方展示", navWeek: "精选", navGithub: "GitHub",
      pill: "Pillowfort 作品集",
      h1a: "圈一处画面，", h1b: "改一个游戏。",
      heroSub: "在运行中的游戏上圈出不对的地方，写一句话，模型照着改。这里收录 Pillowfort 上的作品——官方展示与玩家自制，注明作者，点开就能玩。",
      cta1: "开始逛 ↓", cta2: "随便来一个", randomSm: "随便来一个",
      weekTitle: "本周精选", allTitle: "全部作品", aboutTitle: "关于这里",
      empty: "没有匹配的作品。",
      peerTitle: "其他工具的作品", peerSub: "用别的 AI 工具做出来的，放在这里作参照",
      peerNote: "这些作品不是用 Pillowfort 做的。列在这里，只为对照同类工具目前能把游戏做到什么程度。",
      a1t: "这里收什么", a1l1: "作者公开发布、点开就能玩的作品。",
      a1l2: "官方展示的作品全部收录，其余来自玩家的公开分享。",
      a1l3: "作者没有公开署名的，就写「未公开」。",
      a2t: "开始之前",
      a2p1: "Pillowfort 目前对美国、印度、日本、墨西哥、尼日利亚、巴基斯坦、菲律宾的 18 岁以上用户开放。",
      a2p2: "部分作品的链接需要相应地区的账号才能打开。",
      footLeft: "更新于", footMid: "作品版权归各作者所有",
      sGames: "款作品", sOfficial: "款官方展示", sPlay: "款玩家作品", sUpd: "最近更新",
      search: "标题或作者", all: "全部", official: "官方展示", player: "玩家作品",
      gAll: "全部", gShow: "只看官方", gComm: "只看玩家",
      sortHot: "最多点赞", sortNew: "最新", sortName: "按名称",
      live: "正在播放", openPlay: "立即游玩", openPost: "查看原帖", openOfficial: "在官方展示中查看",
      likes: "赞", by: "作者", noAuthor: "未公开",
      weekKick: "精选 · ", countOf: function (n, t) { return "显示 " + n + " / " + t; }
    },
    en: {
      skip: "Skip to works", brandSub: "an arcade",
      navGames: "Works", navOfficial: "Showcase", navWeek: "Picks", navGithub: "GitHub",
      pill: "Pillowfort, collected",
      h1a: "Circle one spot,", h1b: "change one game.",
      heroSub: "Circle what looks wrong in a running game, type one line, and the model edits it. This is a collection of Pillowfort work — what Google showed off and what players made, credited, playable in one click.",
      cta1: "Start browsing ↓", cta2: "Open a random one", randomSm: "Random",
      weekTitle: "This week's picks", allTitle: "All works", aboutTitle: "About",
      empty: "Nothing matches.",
      peerTitle: "Made with other tools", peerSub: "Built with different AI tools, kept for reference",
      peerNote: "None of these used Pillowfort. They sit here to show how far a comparable tool can take a game today.",
      a1t: "What is listed", a1l1: "Work the author published publicly, that opens and plays.",
      a1l2: "Every official showcase piece, plus games players shared themselves.",
      a1l3: "Where the author is not public, the row says uncredited.",
      a2t: "Before you start",
      a2p1: "Pillowfort is open to users 18+ in the US, India, Japan, Mexico, Nigeria, Pakistan and the Philippines.",
      a2p2: "Some links need an account in one of those regions to open.",
      footLeft: "Updated", footMid: "Each work stays with its author",
      sGames: "works", sOfficial: "official", sPlay: "player-made", sUpd: "updated",
      search: "Title or author", all: "All", official: "Official", player: "Player-made",
      gAll: "All", gShow: "Official only", gComm: "Player-made",
      sortHot: "Most liked", sortNew: "Newest", sortName: "By name",
      live: "Now playing", openPlay: "Play now", openPost: "View post", openOfficial: "Open showcase",
      likes: "likes", by: "by", noAuthor: "uncredited",
      weekKick: "Pick · ", countOf: function (n, t) { return "Showing " + n + " / " + t; }
    }
  };

  var CAT_COLOR = {
    puzzle: "#4285F4", action: "#EA4335", shooter: "#EA4335", racing: "#FBBC05",
    explore: "#34A853", sandbox: "#FBBC05", sim: "#4285F4", world: "#34A853", other: "#9AA0A6"
  };

  var state = { lang: "zh", cat: "all", group: "all", sort: "hot", q: "", slide: 0, week: 0, timer: null };

  function $(s, r) { return (r || document).querySelector(s); }
  function t(k) { return I18N[state.lang][k]; }
  function txt(v) { return (typeof v === "object" && v !== null) ? (v[state.lang] || v.zh || v.en) : v; }
  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  function color(w) { return CAT_COLOR[w.category] || "#9AA0A6"; }
  function catName(w) {
    var c = CATS[w.category];
    return c ? txt(c) : (state.lang === "zh" ? "其他" : "Other");
  }
  function authorName(w) {
    var a = w.author || "";
    var i = a.indexOf(" / ");
    if (i > -1) return state.lang === "zh" ? a.slice(0, i).trim() : a.slice(i + 3).trim();
    return a || t("noAuthor");
  }
  function parseLikes(s) {
    if (!s) return -1;
    var m = String(s).trim().toLowerCase();
    if (/k$/.test(m)) return parseFloat(m) * 1000;
    var n = parseFloat(m.replace(/,/g, ""));
    return isNaN(n) ? -1 : n;
  }
  function initial(w) {
    var s = String(w.title.en || w.title.zh || "?").trim();
    var m = s.match(/[A-Za-z0-9]/);
    return (m ? m[0] : s.charAt(0)).toUpperCase();
  }
  function fmtDate(d) {
    if (!d) return "—";
    var m = String(d).match(/^(\d{4})-(\d{2})-(\d{2})$/);
    if (!m) return d;
    if (state.lang === "zh") return (+m[2]) + "月" + (+m[3]) + "日";
    var M = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];
    return M[+m[2] - 1] + " " + (+m[3]) + ", " + m[1];
  }

  function actionLabel(w) {
    if (w.kind === "play") return t("openPlay");
    if (w.kind === "official") return t("openOfficial");
    return t("openPost");
  }

  function mediaHTML(w, cls) {
    if (w.image) return '<img src="assets/' + esc(w.image) + '" alt="' + esc(txt(w.title)) + '" loading="lazy">';
    return '<span class="ph">' + esc(initial(w)) + "</span>";
  }

  /* ---------- 静态文案 ---------- */
  function renderStatic() {
    document.querySelectorAll("[data-i18n]").forEach(function (el) {
      var k = el.getAttribute("data-i18n");
      if (I18N[state.lang][k]) el.textContent = I18N[state.lang][k];
    });
    document.documentElement.lang = state.lang === "zh" ? "zh-CN" : "en";
    document.title = state.lang === "zh"
      ? "Pillowfort Arcade — 用 Google Pillowfort 做出来的游戏"
      : "Pillowfort Arcade — Games made with Google Pillowfort";
    $("#q").placeholder = t("search");
    $("#updated").textContent = META.updated || "—";
    $(".lang-cur").textContent = state.lang === "zh" ? "简体中文" : "English";
    renderStats();
  }

  function renderStats() {
    var c = META.counts || {};
    $("#stageStats").innerHTML = [
      "<span><b>" + PF.length + "</b>" + t("sGames") + "</span>",
      "<span><b>" + (c.showcase || 0) + "</b>" + t("sOfficial") + "</span>",
      "<span><b>" + (c.community || 0) + "</b>" + t("sPlay") + "</span>",
      "<span>" + t("sUpd") + " <b style=\"font-size:13.5px\">" + fmtDate(META.updated) + "</b></span>"
    ].join("");
  }

  /* ---------- 轮播 ---------- */
  function renderCarousel() {
    var slides = WITH_IMG.length ? WITH_IMG : PF.slice(0, 6);
    $("#carTrack").innerHTML = slides.map(function (w, i) {
      return '<div class="car-slide' + (i === 0 ? " on" : "") + '" data-i="' + i + '">' +
        mediaHTML(w) +
        '<div class="car-shade"></div>' +
        '<div class="car-tags">' +
          '<span class="tag-live"><i class="d"></i>' + t("live") + "</span>" +
          '<span class="cat-pill" style="background:' + color(w) + '">' + esc(catName(w)) + "</span>" +
        "</div>" +
        '<div class="car-info">' +
          "<div>" +
            '<h3 class="car-title">' + esc(txt(w.title)) + "</h3>" +
            '<p class="car-meta">' + esc(authorName(w)) + " · " + esc(catName(w)) + "</p>" +
          "</div>" +
          '<div class="car-actions">' +
            '<a class="btn btn-solid" href="' + esc(w.playUrl) + '" target="_blank" rel="noopener">' + actionLabel(w) + " ↗</a>" +
          "</div>" +
        "</div>" +
      "</div>";
    }).join("");
    $("#carDots").innerHTML = slides.map(function (_, i) {
      return '<button data-i="' + i + '" class="' + (i === 0 ? "on" : "") + '" aria-label="' + (i + 1) + '"></button>';
    }).join("");
    state.slide = 0;
    $("#carDots").querySelectorAll("button").forEach(function (b) {
      b.addEventListener("click", function () { goSlide(+b.dataset.i, true); });
    });
    startTimer();
  }
  function goSlide(i, manual) {
    var slides = $("#carTrack").children;
    if (!slides.length) return;
    i = (i + slides.length) % slides.length;
    state.slide = i;
    for (var k = 0; k < slides.length; k++) slides[k].classList.toggle("on", k === i);
    $("#carDots").querySelectorAll("button").forEach(function (b, k) { b.classList.toggle("on", k === i); });
    if (manual) startTimer();
  }
  function startTimer() {
    clearInterval(state.timer);
    state.timer = setInterval(function () { goSlide(state.slide + 1); }, 5200);
  }

  /* ---------- 跑马灯 ---------- */
  function renderTicker() {
    var names = PF.map(function (w) { return esc(txt(w.title)); });
    var one = names.map(function (n) { return '<span class="ticker-item">' + n + "<i></i></span>"; }).join("");
    $("#ticker").innerHTML = one + one;
  }

  /* ---------- 本周精选 ---------- */
  var WEEK_IDS = ["bloom", "hoard", "gravity-lift"];
  function renderWeek() {
    var picks = WEEK_IDS.map(function (id) {
      return PF.filter(function (w) { return w.id === id; })[0];
    }).filter(Boolean);
    if (!picks.length) picks = PF.slice(0, 3);
    $("#weekTabs").innerHTML = picks.map(function (w, i) {
      return '<button class="week-tab" data-i="' + i + '" aria-pressed="' + (i === state.week) + '">' +
        (w.image ? '<img src="assets/' + esc(w.image) + '" alt="">' : "") +
        '<span class="n">0' + (i + 1) + "</span>" + esc(txt(w.title)) + "</button>";
    }).join("");
    $("#weekTabs").querySelectorAll(".week-tab").forEach(function (b) {
      b.addEventListener("click", function () { state.week = +b.dataset.i; renderWeek(); });
    });
    var w = picks[state.week] || picks[0];
    $("#weekCard").innerHTML =
      '<div class="week-media">' + mediaHTML(w) +
        '<div class="week-tags"><span class="cat-pill" style="background:' + color(w) + '">' + esc(catName(w)) + "</span></div>" +
      "</div>" +
      '<div class="week-body">' +
        '<p class="week-kicker">' + t("weekKick") + "0" + (state.week + 1) + " / 0" + picks.length + "</p>" +
        '<h3 class="week-h3">' + esc(txt(w.title)) + "</h3>" +
        '<p class="week-by">' + esc(authorName(w)) + " · " + esc(w.group === "showcase" ? t("official") : t("player")) + "</p>" +
        '<p class="week-desc">' + esc(txt(w.desc)) + "</p>" +
        '<div class="week-nums">' +
          "<div><b>" + esc(catName(w)) + "</b><span>" + (state.lang === "zh" ? "类型" : "Type") + "</span></div>" +
          "<div><b>" + (w.group === "showcase" ? t("official") : t("player")) + "</b><span>" + (state.lang === "zh" ? "来源" : "Source") + "</span></div>" +
          "<div><b>" + fmtDate(META.updated) + "</b><span>" + (state.lang === "zh" ? "收录" : "Listed") + "</span></div>" +
        "</div>" +
        '<div class="week-actions">' +
          '<a class="btn btn-solid" href="' + esc(w.playUrl) + '" target="_blank" rel="noopener">' + actionLabel(w) + " ↗</a>" +
          '<a class="btn btn-line" href="' + esc(w.playUrl) + '" target="_blank" rel="noopener">' + t("detail") + "</a>" +
        "</div>" +
      "</div>";
  }

  /* ---------- 筛选 ---------- */
  function renderControls() {
    var opts = [["all", t("gAll")], ["showcase", t("gShow")], ["community", t("gComm")]];
    $("#groupSeg").innerHTML = opts.map(function (o) {
      return '<button type="button" data-val="' + o[0] + '" aria-pressed="' + (state.group === o[0]) + '">' + esc(o[1]) + "</button>";
    }).join("");
    $("#groupSeg").querySelectorAll("button").forEach(function (b) {
      b.addEventListener("click", function () {
        state.group = b.dataset.val;
        $("#groupSeg").querySelectorAll("button").forEach(function (x) {
          x.setAttribute("aria-pressed", String(x.dataset.val === state.group));
        });
        renderGrid();
      });
    });

    var sorts = [["hot", t("sortHot")], ["new", t("sortNew")], ["name", t("sortName")]];
    $("#sortSeg").innerHTML = sorts.map(function (s) {
      return '<button type="button" data-val="' + s[0] + '" aria-pressed="' + (state.sort === s[0]) + '">' + esc(s[1]) + "</button>";
    }).join("");
    $("#sortSeg").querySelectorAll("button").forEach(function (b) {
      b.addEventListener("click", function () {
        state.sort = b.dataset.val;
        $("#sortSeg").querySelectorAll("button").forEach(function (x) {
          x.setAttribute("aria-pressed", String(x.dataset.val === state.sort));
        });
        renderGrid();
      });
    });
  }

  function renderChips() {
    var counts = {};
    PF.forEach(function (w) { counts[w.category] = (counts[w.category] || 0) + 1; });
    var keys = Object.keys(CATS).filter(function (k) { return counts[k]; });
    var html = '<button class="chip" type="button" data-cat="all" aria-pressed="' + (state.cat === "all") + '">' +
      t("gAll") + ' <span class="n">' + PF.length + "</span></button>";
    keys.forEach(function (k) {
      html += '<button class="chip" type="button" data-cat="' + k + '" aria-pressed="' + (state.cat === k) + '">' +
        '<i style="background:' + (CAT_COLOR[k] || "#9AA0A6") + '"></i>' + esc(txt(CATS[k])) +
        ' <span class="n">' + counts[k] + "</span></button>";
    });
    $("#chips").innerHTML = html;
    $("#chips").querySelectorAll(".chip").forEach(function (b) {
      b.addEventListener("click", function () {
        state.cat = b.dataset.cat;
        $("#chips").querySelectorAll(".chip").forEach(function (x) {
          x.setAttribute("aria-pressed", String(x.dataset.cat === state.cat));
        });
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

  function renderGrid() {
    var list = filtered();
    $("#countNote").textContent = t("countOf")(list.length, PF.length);
    $("#empty").hidden = list.length > 0;
    $("#grid").innerHTML = list.map(function (w, i) {
      return '<article class="card">' +
        '<a class="card-media" href="' + esc(w.playUrl) + '" target="_blank" rel="noopener">' +
          mediaHTML(w) +
          '<span class="card-tag" style="background:' + color(w) + '">' + esc(catName(w)) + "</span>" +
          '<span class="card-no">#' + String(i + 1).padStart(2, "0") + "</span>" +
        "</a>" +
        '<div class="card-body">' +
          '<h3 class="card-h3"><a href="' + esc(w.playUrl) + '" target="_blank" rel="noopener">' + esc(txt(w.title)) + "</a></h3>" +
          '<p class="card-by">' + esc(authorName(w)) + " · " + esc(w.group === "showcase" ? t("official") : t("player")) + "</p>" +
          '<p class="card-desc">' + esc(txt(w.desc)) + "</p>" +
          '<div class="card-foot">' +
            '<span class="card-likes">' + (w.likes ? "♥ <b>" + esc(w.likes) + "</b>" : "") + "</span>" +
            '<a class="play-btn" href="' + esc(w.playUrl) + '" target="_blank" rel="noopener">' + actionLabel(w) +
              ' <svg viewBox="0 0 10 10" width="9" height="9"><path d="M2 8L8 2M8 2H3.4M8 2v4.6" fill="none" stroke="currentColor" stroke-width="1.4"/></svg></a>' +
          "</div>" +
        "</div>" +
      "</article>";
    }).join("");
  }

  function renderPeer() {
    $("#peerGrid").innerHTML = PEER.map(function (w) {
      return '<a class="peer-card" href="' + esc(w.playUrl) + '" target="_blank" rel="noopener">' +
        '<span class="peer-thumb">' + mediaHTML(w) + "</span>" +
        '<span class="peer-body"><span class="peer-name">' + esc(txt(w.title)) + "</span>" +
        '<span class="peer-by">' + esc(w.author) + " · " + esc(catName(w)) + "</span></span></a>";
    }).join("");
  }

  /* ---------- 交互 ---------- */
  function setLang(lang) {
    state.lang = lang;
    try { localStorage.setItem("ap-lang", lang); } catch (e) {}
    renderStatic(); renderCarousel(); renderTicker(); renderWeek();
    renderControls(); renderChips(); renderGrid(); renderPeer();
  }

  function init() {
    try {
      var saved = localStorage.getItem("ap-lang");
      if (saved === "zh" || saved === "en") state.lang = saved;
    } catch (e) {}

    $("#langBtn").addEventListener("click", function () { setLang(state.lang === "zh" ? "en" : "zh"); });
    $("#carPrev").addEventListener("click", function () { goSlide(state.slide - 1, true); });
    $("#carNext").addEventListener("click", function () { goSlide(state.slide + 1, true); });
    var car = $("#carousel");
    car.addEventListener("mouseenter", function () { clearInterval(state.timer); });
    car.addEventListener("mouseleave", startTimer);


    var q = $("#q"), tm;
    q.addEventListener("input", function () {
      clearTimeout(tm);
      tm = setTimeout(function () { state.q = q.value; renderGrid(); }, 110);
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "/" && document.activeElement !== q) { e.preventDefault(); q.focus(); }
      if (e.key === "Escape" && document.activeElement === q) { q.value = ""; state.q = ""; renderGrid(); }
    });

    function randomOpen() {
      var pool = filtered();
      if (!pool.length) pool = PF;
      window.open(pool[Math.floor(Math.random() * pool.length)].playUrl, "_blank", "noopener");
    }
    $("#randomBtn").addEventListener("click", randomOpen);
    $("#randomBtn2").addEventListener("click", randomOpen);

    document.querySelectorAll("[data-filter]").forEach(function (a) {
      a.addEventListener("click", function () {
        state.group = a.getAttribute("data-filter");
        $("#groupSeg").querySelectorAll("button").forEach(function (x) {
          x.setAttribute("aria-pressed", String(x.dataset.val === state.group));
        });
        renderGrid();
      });
    });

    var top = $("#toTop");
    window.addEventListener("scroll", function () {
      top.classList.toggle("on", window.scrollY > 600);
    }, { passive: true });
    top.addEventListener("click", function () { window.scrollTo({ top: 0, behavior: "smooth" }); });

    renderStatic(); renderCarousel(); renderTicker(); renderWeek();
    renderControls(); renderChips(); renderGrid(); renderPeer();
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
