/* Shared navigation: header, in-page section TOC, prev/next pager.
   Single source of truth for the module list. Works from file:// (no fetch).
   Pages set <body data-root="../" data-module="06"> (index uses data-root="./").
   Exam-summary pages (modules/NN-summary.html) also set data-page="summary". */
(function () {
  "use strict";

  var MODULES = [
    { n: "01", slug: "01-linear-systems", title: "Linear Systems & Matrices", desc: "Row and column pictures, elimination, solution sets, matrix products and inverses.", ready: true },
    { n: "02", slug: "02-vector-spaces", title: "Vector Spaces & Subspaces", desc: "The vector-space axioms, the subspace test, and the common ways a set fails to be a subspace.", ready: true },
    { n: "03", slug: "03-basis-dimension", title: "Basis & Dimension", desc: "Span and independence, bases and the counting theorems, sums and intersections, the Grassmann formula, and direct sums.", ready: true },
    { n: "04", slug: "04-linear-maps-determinants", title: "Linear Maps & Determinants", desc: "Linear maps and their matrices, kernel and range, rank–nullity, determinants, recurrences for banded matrices.", ready: true },
    { n: "05", slug: "05-orthogonality-projections", title: "Orthogonality & Projections", desc: "Inner products and orthogonal complements, projection onto a subspace, projection matrices, and Gram–Schmidt with QR.", ready: true },
    { n: "06", slug: "06-least-squares", title: "Least Squares", desc: "Normal equations, data fitting, model selection, ridge, multi-objective LS.", ready: true },
    { n: "07", slug: "07-ls-classification", title: "Least-Squares Classification", desc: "Two-class regularized LS classifiers, one-vs-all for many classes, and how LS compares with logistic regression and SVMs.", ready: true },
    { n: "08", slug: "08-constrained-ls", title: "Constrained Least Squares", desc: "KKT systems, nonnegativity and complementary slackness, budgets and portfolios, projected gradient.", ready: true },
    { n: "09", slug: "09-svd", title: "Singular Value Decomposition", desc: "What U, Σ and V mean (from scratch), computing the SVD by hand, orthogonal columns, augmented matrices and ridge stability, Eckart–Young.", ready: true },
    { n: "10", slug: "10-svd-applications", title: "SVD Applications", desc: "Rank-one models of data tables, latent semantic indexing for search, Procrustes alignment of point sets.", ready: true }
  ];
  window.SITE_MODULES = MODULES;

  // Template-step headings (h3 text) → icon style in style.css
  var STEP_KIND = {
    "Intuition": "intuition",
    "Definitions & theorems": "defs",
    "Guided proofs": "proofs", "Guided proof": "proofs", "Proofs to reproduce": "proofs", "Verbal-proof drill": "proofs",
    "Worked examples": "examples",
    "Interactive demo": "demo",
    "Quiz": "quiz", "Mixed quiz": "quiz",
    "Explain it out loud": "explain",
    "Common mistakes": "mistakes",
    "Key formulas & recipes": "formulas"
  };

  // Logo: two vectors and their sum on a rounded tile
  var LOGO = '<svg viewBox="0 0 32 32" width="32" height="32" aria-hidden="true"><defs><linearGradient id="la-logo-g" x1="0" y1="0" x2="1" y2="1">' +
    '<stop offset="0" stop-color="#4152d9"/><stop offset="1" stop-color="#9a45c9"/></linearGradient></defs>' +
    '<rect width="32" height="32" rx="9" fill="url(#la-logo-g)"/>' +
    '<g fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">' +
    '<path d="M8 24L23 9"/><path d="M16.5 9H23v6.5"/></g>' +
    '<g fill="none" stroke="#fff" stroke-opacity="0.6" stroke-width="2" stroke-linecap="round" stroke-dasharray="0.1 4">' +
    '<path d="M8 24h15V11"/></g><circle cx="8" cy="24" r="2.2" fill="#fff"/></svg>';

  function el(tag, attrs, text) {
    var e = document.createElement(tag);
    if (attrs) for (var k in attrs) e.setAttribute(k, attrs[k]);
    if (text != null) e.textContent = text;
    return e;
  }

  /* ==========================================================================
     One-topic-at-a-time view for module pages.
     The page markup stays one long document (it is what prints, and what the
     summary generator reads). At load time this regroups it:
       main > details.module-intro         the "how this module is organised" note
       main > section.topic                one per h2[id] (s1, s2, …, review, practice)
              > .topic-meta                "Topic 2 of 8 · 4 of 7 steps done · ~25 min"
              > .stepbox                   one per h3 (Intuition, Quiz, …), folded
                  > h3 (header, clickable) + .step-body + .step-next
              > .topic-nav                 previous / next topic
     body.focus-view shows only the current topic and only the open steps;
     body.full-view shows everything (the classic long page). The choice, the
     last topic and the finished steps are saved through window.LAStore.
     ========================================================================== */
  var STEP_UNITS = {
    defs: [".callout", "box", "boxes"],
    proofs: [".proof, .outlines > li, .prompts > li", "proof", "proofs"],
    examples: [".example", "example", "examples"],
    quiz: [".q", "question", "questions"],
    explain: [".prompts > li", "prompt", "prompts"],
    mistakes: [".mistakes > li", "mistake", "mistakes"]
  };

  function words(node) {
    var t = (node.textContent || "").replace(/\\[a-zA-Z]+/g, " ").trim();
    return t ? t.split(/\s+/).length : 0;
  }
  // Rough study time: maths prose reads slowly, and worked items take extra time to
  // follow on paper. Deliberately generous, so a step is never "longer than it said".
  function minutes(body, kind) {
    var m = words(body) / 110;
    m += 1.5 * body.querySelectorAll(".example").length;
    m += 2 * body.querySelectorAll(".proof").length;
    m += 0.75 * body.querySelectorAll(".q").length;
    m += 1 * body.querySelectorAll(".prompts > li").length;
    if (kind === "demo") m += 3;
    return Math.max(1, Math.round(m));
  }

  function buildFocusView(mainEl, n, tocLinks) {
    var S = window.LAStore || { get: function () { return null; }, set: function () {} };
    var body = document.body;
    var pager = document.getElementById("pager");
    var heads = Array.prototype.slice.call(mainEl.querySelectorAll(":scope > h2[id]"));
    if (!heads.length) return;

    // ---- intro note: fold it away (it stays one click from the top)
    var kids = Array.prototype.slice.call(mainEl.children);
    var introNodes = [];
    for (var i = 0; i < kids.length && kids[i] !== heads[0]; i++) {
      if (kids[i].tagName !== "NOSCRIPT") introNodes.push(kids[i]);
    }
    if (introNodes.length) {
      var intro = el("details", { class: "module-intro" });
      intro.appendChild(el("summary", null, "Before you start: how this module works and what you need"));
      introNodes.forEach(function (x) { intro.appendChild(x); });
      mainEl.insertBefore(intro, heads[0]);
      window.addEventListener("beforeprint", function () { intro.open = true; });
    }

    // ---- wrap each h2 and what follows it (up to the next h2 / the pager) in a section
    var topics = [];
    var cur = null;
    Array.prototype.slice.call(mainEl.children).forEach(function (k) {
      if (k.tagName === "H2" && k.id) {
        cur = el("section", { class: "topic", "data-topic": k.id });
        mainEl.insertBefore(cur, k);
        cur.appendChild(k);
        topics.push(cur);
      } else if (k === pager || k.tagName === "NOSCRIPT" || (k.classList && k.classList.contains("module-intro"))) {
        if (k === pager) cur = null;
      } else if (cur) {
        cur.appendChild(k);
      }
    });

    var done = S.get("steps:" + n) || {};
    function saveDone() { S.set("steps:" + n, done); }

    var numbered = topics.filter(function (t) { return /^s[1-9]\d*$/.test(t.getAttribute("data-topic")); }).length;

    topics.forEach(function (topic, ti) {
      var tid = topic.getAttribute("data-topic");
      var h2 = topic.querySelector(":scope > h2");

      // ---- steps: each h3 and what follows it becomes a folded card
      var steps = [];
      var box = null;
      Array.prototype.slice.call(topic.children).forEach(function (k) {
        if (k === h2) return;
        if (k.tagName === "H3") {
          var kind = STEP_KIND[k.textContent.trim()] || "other";
          box = el("div", { class: "stepbox", "data-kind": kind });
          topic.insertBefore(box, k);
          box.appendChild(k);
          box._body = el("div", { class: "step-body" });
          box.appendChild(box._body);
          box._h3 = k;
          box._kind = kind;
          box._key = tid + ":" + steps.length;
          steps.push(box);
        } else if (box) {
          box._body.appendChild(k);
        }
      });
      topic._steps = steps;

      steps.forEach(function (b, si) {
        var h3 = b._h3;
        if (!h3.classList.contains("step")) h3.classList.add("step", "step-" + b._kind);
        var name = h3.textContent.trim();
        // header: name, what is inside, rough time, done mark
        var meta = [];
        var u = STEP_UNITS[b._kind];
        if (u) {
          var c = b._body.querySelectorAll(u[0]).length;
          if (c) meta.push(c + " " + (c === 1 ? u[1] : u[2]));
        }
        if (b._kind === "demo") meta.push("hands-on");
        meta.push("~" + minutes(b._body, b._kind) + " min");
        h3.textContent = "";
        var btn = el("button", { type: "button", class: "step-toggle", "aria-expanded": "false" });
        var lab = el("span", { class: "step-label" });
        lab.appendChild(el("span", { class: "step-name" }, name));
        lab.appendChild(el("span", { class: "step-meta" }, meta.join(" · ")));
        btn.appendChild(lab);
        btn.appendChild(el("span", { class: "step-state", "aria-hidden": "true" }));
        h3.appendChild(btn);
        btn.addEventListener("click", function () {
          if (b.classList.contains("open")) closeStep(b); else openStep(b);
        });

        // footer: finish this step and open the next one
        var next = steps[si + 1];
        var nx = el("div", { class: "step-next" });
        var nb = el("button", { type: "button", class: "primary" },
          next ? "Got it — next: " + next._h3.textContent.trim() + " →" : "Got it — finish this topic ✓");
        nx.appendChild(nb);
        b.appendChild(nx);
        nb.addEventListener("click", function () {
          markDone(b, true);
          closeStep(b);
          if (next) { openStep(next); scrollToEl(next); }
          else scrollToEl(topic.querySelector(".topic-nav") || topic);
        });
        if (done[b._key]) b.classList.add("done");
      });

      // ---- topic header line and previous / next topic buttons
      var label = h2.getAttribute("data-toc") || h2.textContent;
      var mt = label.match(/^\s*(\d+)\s*·\s*([\s\S]*)$/);
      topic._label = mt ? mt[2] : label;
      var tm = el("div", { class: "topic-meta" });
      var total = 0;
      steps.forEach(function (b) { total += minutes(b._body, b._kind); });
      // "Topic k of N" counts s1, s2, …; module 09's s0 is a "Start here" primer
      var where = tid === "s0" ? "Start here"
        : /^s\d+$/.test(tid) ? "Topic " + tid.slice(1) + " of " + numbered
        : tid === "review" ? "Module review" : tid === "practice" ? "Extra practice" : "";
      tm.appendChild(el("span", { class: "tm-where" }, where));
      if (steps.length) {
        topic._count = el("span", { class: "tm-count" });
        tm.appendChild(topic._count);
        topic._bar = el("span", { class: "tm-bar", "aria-hidden": "true" });
        topic._bar.appendChild(el("span"));
      }
      tm.appendChild(el("span", { class: "tm-time" }, "~" + Math.max(total, minutes(topic, "")) + " min"));
      var vt = el("button", { type: "button", class: "view-toggle" });
      vt.addEventListener("click", function () { setView(body.classList.contains("focus-view") ? "full" : "focus"); });
      tm.appendChild(vt);
      if (topic._bar) tm.appendChild(topic._bar);
      h2.parentNode.insertBefore(tm, h2.nextSibling);

      var nav = el("div", { class: "topic-nav" });
      var prevT = topics[ti - 1], nextT = topics[ti + 1];
      if (prevT) {
        var pa = el("a", { href: "#" + prevT.getAttribute("data-topic"), class: "tn-prev" });
        pa.appendChild(el("span", { class: "pg-dir" }, "← Previous topic"));
        pa.appendChild(el("span", { class: "pg-ttl" }, prevT._label || prevT.getAttribute("data-topic")));
        nav.appendChild(pa);
      } else nav.appendChild(el("span"));
      if (nextT) {
        var na = el("a", { href: "#" + nextT.getAttribute("data-topic"), class: "tn-next" });
        na.appendChild(el("span", { class: "pg-dir" }, "Next topic →"));
        var nh2 = nextT.querySelector(":scope > h2");
        var nl = nh2.getAttribute("data-toc") || nh2.textContent;
        var nm = nl.match(/^\s*\d+\s*·\s*([\s\S]*)$/);
        na.appendChild(el("span", { class: "pg-ttl" }, nm ? nm[1] : nl));
        nav.appendChild(na);
      } else nav.appendChild(el("span"));
      topic.appendChild(nav);
    });

    // ---- state helpers
    function refreshTopic(topic) {
      var st = topic._steps;
      if (!st.length) return;
      var d = st.filter(function (b) { return b.classList.contains("done"); }).length;
      topic._count.textContent = d + " of " + st.length + " steps done";
      topic._bar.firstChild.style.width = Math.round(100 * d / st.length) + "%";
      topic.classList.toggle("complete", d === st.length);
      tocLinks.forEach(function (l) {
        if (l.h.id === topic.getAttribute("data-topic")) l.a.classList.toggle("done", d === st.length);
      });
    }
    function markDone(b, on) {
      b.classList.toggle("done", on);
      if (on) done[b._key] = 1; else delete done[b._key];
      saveDone();
      refreshTopic(b.closest(".topic"));
    }
    function nudgeDemos() {
      // demos size their canvases from the layout; redraw once they are visible
      window.requestAnimationFrame(function () { window.dispatchEvent(new Event("resize")); });
    }
    function openStep(b) {
      b.classList.add("open");
      b._h3.querySelector(".step-toggle").setAttribute("aria-expanded", "true");
      if (b.querySelector(".demo")) nudgeDemos();
    }
    function closeStep(b) {
      b.classList.remove("open");
      b._h3.querySelector(".step-toggle").setAttribute("aria-expanded", "false");
    }
    function scrollToEl(x, instant) {
      var smooth = !instant && !window.matchMedia("(prefers-reduced-motion: reduce)").matches;
      var y = x.getBoundingClientRect().top + window.pageYOffset - 84;
      window.scrollTo({ top: Math.max(0, y), behavior: smooth ? "smooth" : "auto" });
    }
    var current = null;
    function showTopic(topic) {
      if (current === topic) return;
      if (current) current.classList.remove("current");
      current = topic;
      topic.classList.add("current");
      S.set("topic:" + n, topic.getAttribute("data-topic"));
      tocLinks.forEach(function (l) { l.a.classList.toggle("active", l.h.id === topic.getAttribute("data-topic")); });
      // open the first unfinished step if none is open yet
      var st = topic._steps;
      if (st.length && !st.some(function (b) { return b.classList.contains("open"); })) {
        var first = st.filter(function (b) { return !b.classList.contains("done"); })[0];
        if (first) openStep(first);
      }
      nudgeDemos();
    }
    function setView(v) {
      body.classList.toggle("focus-view", v === "focus");
      body.classList.toggle("full-view", v !== "focus");
      S.set("view", v);
      document.querySelectorAll(".view-toggle").forEach(function (t) {
        t.textContent = v === "focus" ? "Show whole page" : "One topic at a time";
      });
      if (v !== "focus") nudgeDemos();
      if (current) scrollToEl(current, true);
      window.dispatchEvent(new Event("scroll"));
    }

    // ---- jumping to an anchor shows its topic and opens its step
    function goTo(hash, instant) {
      if (!hash || hash.length < 2) return false;
      var t = document.getElementById(decodeURIComponent(hash.slice(1)));
      if (!t || !mainEl.contains(t)) return false;
      var topic = t.closest(".topic");
      if (topic) showTopic(topic);
      var b = t.closest(".stepbox");
      if (b && !b.classList.contains("open")) openStep(b);
      for (var p = t.parentElement; p && p !== mainEl; p = p.parentElement) {
        if (p.tagName === "DETAILS" && !p.classList.contains("module-intro")) p.open = true;
      }
      var target = t === (topic && topic.querySelector(":scope > h2")) ? topic : t;
      window.requestAnimationFrame(function () { scrollToEl(target, instant); });
      return true;
    }
    document.addEventListener("click", function (e) {
      var a = e.target.closest && e.target.closest("a[href^='#']");
      if (!a || e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey) return;
      var h = a.getAttribute("href");
      if (goTo(h)) {
        e.preventDefault();
        if (location.hash !== h) history.pushState(null, "", h);
      }
    });
    window.addEventListener("hashchange", function () { goTo(location.hash, true); });
    window.addEventListener("popstate", function () { goTo(location.hash, true); });

    topics.forEach(refreshTopic);
    setView(S.get("view") === "full" ? "full" : "focus");
    if (!goTo(location.hash, true)) {
      var last = S.get("topic:" + n);
      var lt = topics.filter(function (t) { return t.getAttribute("data-topic") === last; })[0];
      showTopic(lt || topics[0]);
    }
  }

  document.addEventListener("DOMContentLoaded", function () {
    var body = document.body;
    var root = body.getAttribute("data-root") || "./";
    var cur = body.getAttribute("data-module");
    var isSummary = body.getAttribute("data-page") === "summary";
    var idx = -1;
    for (var i = 0; i < MODULES.length; i++) if (MODULES[i].n === cur) idx = i;

    var mainEl = document.querySelector("main");
    var tocLinks = [];

    // ---- header
    var header = el("header", { class: "site-header" });
    var inner = el("div", { class: "inner" });
    var brand = el("a", { class: "brand", href: root + "index.html" });
    brand.innerHTML = LOGO;
    brand.appendChild(el("span", { class: "brand-text" }, "Linear Algebra Study"));
    inner.appendChild(brand);
    if (idx >= 0) {
      // "Module NN · title"; the title part is hidden on narrow screens (style.css)
      var label = isSummary ? "Exam summary" : MODULES[idx].title;
      var crumb = el("span", { class: "crumb", title: "Module " + MODULES[idx].n + " · " + label });
      crumb.appendChild(el("span", { class: "crumb-num" }, "Module " + MODULES[idx].n));
      crumb.appendChild(el("span", { class: "crumb-title" }, " · " + label));
      inner.appendChild(crumb);
    }
    inner.appendChild(el("span", { class: "spacer" }));
    if (idx >= 0) {
      var m0 = MODULES[idx];
      if (isSummary) inner.appendChild(el("a", { class: "hdr-link extra", href: root + "modules/" + m0.slug + ".html" }, "Full module"));
      else inner.appendChild(el("a", { class: "hdr-link extra", href: root + "modules/" + m0.n + "-summary.html" }, "Exam summary"));
    }
    inner.appendChild(el("a", { class: "hdr-link primary", href: root + "index.html#modules" }, "All modules"));
    header.appendChild(inner);
    body.insertBefore(header, body.firstChild);

    // ---- section TOC (from h2[id] inside main); entries "N · title" get a number circle
    var toc = document.getElementById("toc");
    if (toc && mainEl) {
      var heads = mainEl.querySelectorAll("h2[id]");
      var det = el("details");
      det.open = window.matchMedia("(min-width: 901px)").matches;
      det.appendChild(el("summary", null, idx >= 0 ? "Module " + MODULES[idx].n + (isSummary ? " summary" : " contents") : "On this page"));
      var ol = el("ol");
      var links = [];
      heads.forEach(function (h) {
        var li = el("li");
        var text = h.getAttribute("data-toc") || h.textContent;
        var mt = text.match(/^\s*(\d+)\s*·\s*([\s\S]*)$/);
        var a = el("a", { href: "#" + h.id });
        if (mt) a.setAttribute("aria-label", mt[1] + " · " + mt[2]);
        a.appendChild(el("span", { class: "toc-num" + (mt ? "" : " dot"), "aria-hidden": "true" }, mt ? mt[1] : ""));
        a.appendChild(el("span", { class: "toc-text" }, mt ? mt[2] : text));
        li.appendChild(a);
        ol.appendChild(li);
        links.push({ a: a, h: h });
      });
      det.appendChild(ol);
      toc.appendChild(det);

      // highlight the current section while scrolling
      // (scroll listener rather than IntersectionObserver: a jump into the middle of a
      // section crosses no heading, so an observer would never fire)
      tocLinks = links;
      if (links.length) {
        var ticking = false;
        var update = function () {
          ticking = false;
          // in the one-topic view the active entry is the topic on screen (set by showTopic)
          if (document.body.classList.contains("focus-view")) return;
          var active = links[0];
          links.forEach(function (l) { if (l.h.getBoundingClientRect().top <= 140) active = l; });
          links.forEach(function (l) { l.a.classList.toggle("active", l === active); });
        };
        window.addEventListener("scroll", function () {
          if (!ticking) { ticking = true; window.requestAnimationFrame(update); }
        }, { passive: true });
        window.addEventListener("hashchange", update);
        update();
      }
    }

    if (idx >= 0 && mainEl) {
      // ---- coloured banner: move the kicker, title, lead and summary link out of the
      // main column into a full-width band above the layout
      var layout = document.querySelector(".layout");
      var h1 = mainEl.querySelector(":scope > h1");
      if (layout && h1) {
        var hero = el("section", { class: "hero" });
        var hin = el("div", { class: "hero-inner" });
        var badge = el("div", { class: "hero-badge", "aria-hidden": "true" });
        badge.appendChild(el("span", { class: "hb-label" }, isSummary ? "Summary" : "Module"));
        badge.appendChild(el("span", { class: "hb-num" }, MODULES[idx].n));
        var txt = el("div", { class: "hero-text" });
        [":scope > .module-kicker", ":scope > h1", ":scope > .lead", ":scope > .summary-link"].forEach(function (sel) {
          var n = mainEl.querySelector(sel);
          if (n) txt.appendChild(n);
        });
        // a bare "Module NN" kicker repeats the badge, so it is shown only in print
        var kick = txt.querySelector(".module-kicker");
        if (kick && /^\s*Module \d+\s*$/.test(kick.textContent)) kick.classList.add("kicker-dup");
        hin.appendChild(badge);
        hin.appendChild(txt);
        hero.appendChild(hin);
        layout.parentNode.insertBefore(hero, layout);
      }

      // ---- section headings "N · title": the number becomes a coloured badge
      mainEl.querySelectorAll("h2").forEach(function (h) {
        var t = h.firstChild;
        if (!t || t.nodeType !== 3) return;
        var mt = t.nodeValue.match(/^\s*(\d+)\s*·\s*/);
        if (!mt) return;
        t.nodeValue = t.nodeValue.slice(mt[0].length);
        h.insertBefore(el("span", { class: "sec-num" }, mt[1]), t);
      });

      // ---- template-step headings get an icon chip (module pages only)
      if (!isSummary) {
        mainEl.querySelectorAll("h3").forEach(function (h) {
          var kind = STEP_KIND[h.textContent.trim()];
          if (kind) h.classList.add("step", "step-" + kind);
        });
      }
    }

    // ---- prev / next (summary pages step through the summaries)
    var pager = document.getElementById("pager");
    if (pager && idx >= 0) {
      function side(j, dir) {
        if (j < 0 || j >= MODULES.length) return el("span");
        var m = MODULES[j];
        var dirText = dir < 0 ? "← Previous" : "Next →";
        var href = isSummary ? root + "modules/" + m.n + "-summary.html"
          : m.ready ? root + "modules/" + m.slug + ".html" : null;
        var ttl = isSummary ? "Module " + m.n + " summary" : "Module " + m.n + ": " + m.title;
        var a = el(href ? "a" : "span", href ? { href: href, "data-mod": m.n } : { class: "dis" });
        a.appendChild(el("span", { class: "pg-dir" }, dirText));
        a.appendChild(el("span", { class: "pg-ttl" }, ttl + (href ? "" : " (coming soon)")));
        return a;
      }
      pager.appendChild(side(idx - 1, -1));
      pager.appendChild(side(idx + 1, 1));
    }

    // ---- footer
    var layoutEl = document.querySelector(".layout");
    if (layoutEl) {
      var foot = el("footer", { class: "site-footer" });
      var fin = el("div", { class: "inner" });
      fin.appendChild(el("span", { class: "brand-mini" }, "Linear Algebra Study"));
      fin.appendChild(el("span", null, "Self-study course · Quiz progress is saved in this browser only."));
      foot.appendChild(fin);
      layoutEl.parentNode.insertBefore(foot, layoutEl.nextSibling);
    }

    // ---- one topic at a time (module pages only)
    if (idx >= 0 && !isSummary && mainEl) buildFocusView(mainEl, MODULES[idx].n, tocLinks);

    // ---- module cards on the index page
    // Progress comes from the quiz data saved by quiz.js (via window.LAStore in site.js):
    // "quizcount:<n>" = number of quizzes on module n, "quiz:<n>:<title>" = one quiz's answers.
    function progress(n) {
      var S = window.LAStore;
      if (!S) return null;
      var count = S.get("quizcount:" + n);
      var done = 0, started = 0;
      S.keys("quiz:" + n + ":").forEach(function (k) {
        var q = S.get(k);
        if (!q || !q.total) return;
        var answered = q.answers ? Object.keys(q.answers).length : 0;
        if (answered > 0) started++;
        if (answered >= q.total) done++;
      });
      if (!started) return { text: "Not started", cls: "", frac: 0, state: 0 };
      if (count && done >= count) return { text: "All " + count + " quizzes done ✓", cls: " done", frac: 1, state: 2 };
      return { text: done + "/" + (count || "?") + " quizzes done", cls: " active",
               frac: count ? Math.max(0.04, done / count) : 0.04, state: 1 };
    }
    var list = document.getElementById("module-list");
    if (list) {
      var firstOpen = null, finished = 0, anyStarted = false;
      MODULES.forEach(function (m) {
        // The card holds two links (module, exam summary), so it is a div, not one big link.
        var card = el("div", { class: "card" + (m.ready ? "" : " soon"), "data-mod": m.n });
        var cm = el(m.ready ? "a" : "div", m.ready ? { class: "card-main", href: "modules/" + m.slug + ".html" } : { class: "card-main" });
        cm.appendChild(el("div", { class: "card-icon", "aria-hidden": "true" }, m.n));
        var cb = el("div", { class: "card-body" });
        cb.appendChild(el("div", { class: "num" }, "Module " + m.n));
        cb.appendChild(el("div", { class: "ttl" }, m.title));
        cb.appendChild(el("p", { class: "desc" }, m.desc));
        cm.appendChild(cb);
        card.appendChild(cm);
        var p = m.ready ? progress(m.n) : null;
        var status = !m.ready ? { text: "Coming soon", cls: "", frac: 0, state: 0 } : p || { text: "Not started", cls: "", frac: 0, state: 0 };
        if (status.state === 2) finished++;
        if (status.state >= 1) anyStarted = true;
        if (m.ready && status.state < 2 && !firstOpen) firstOpen = { m: m, state: status.state };
        var bar = el("div", { class: "card-progress", "aria-hidden": "true" });
        var fill = el("span");
        fill.style.width = Math.round(status.frac * 100) + "%";
        bar.appendChild(fill);
        card.appendChild(bar);
        var cf = el("div", { class: "card-foot" });
        cf.appendChild(el("div", { class: "status" + status.cls }, status.text));
        if (m.ready) cf.appendChild(el("a", { class: "card-sum", href: "modules/" + m.n + "-summary.html" }, "Exam summary →"));
        card.appendChild(cf);
        list.appendChild(card);
      });

      // call to action in the home banner: continue where you left off
      var cta = document.getElementById("home-cta");
      if (cta) {
        var target = firstOpen ? firstOpen.m : MODULES[0];
        var verb = !anyStarted ? "Start learning" : firstOpen && firstOpen.state === 1 ? "Continue" : firstOpen ? "Next up" : "Review";
        var btnA = el("a", { class: "btn-hero", href: "modules/" + target.slug + ".html" },
          verb + ": Module " + target.n + " →");
        cta.appendChild(btnA);
        var ov = el("div", { class: "overall" });
        ov.appendChild(el("span", null, finished + " of " + MODULES.length + " modules completed"));
        var ob = el("span", { class: "bar" });
        var of = el("span");
        of.style.width = Math.round(100 * finished / MODULES.length) + "%";
        ob.appendChild(of);
        ov.appendChild(ob);
        cta.appendChild(ov);
      }
    }
  });
})();
