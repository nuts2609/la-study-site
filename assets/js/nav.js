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

  document.addEventListener("DOMContentLoaded", function () {
    var body = document.body;
    var root = body.getAttribute("data-root") || "./";
    var cur = body.getAttribute("data-module");
    var isSummary = body.getAttribute("data-page") === "summary";
    var idx = -1;
    for (var i = 0; i < MODULES.length; i++) if (MODULES[i].n === cur) idx = i;

    var mainEl = document.querySelector("main");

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
      if (links.length) {
        var ticking = false;
        var update = function () {
          ticking = false;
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
