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

    // ---- header
    var header = el("header", { class: "site-header" });
    var inner = el("div", { class: "inner" });
    inner.appendChild(el("a", { class: "brand", href: root + "index.html" }, "Linear Algebra Study"));
    if (idx >= 0) {
      // "Module NN · title"; the title part is hidden on narrow screens (style.css)
      var label = isSummary ? "Exam summary" : MODULES[idx].title;
      var crumb = el("span", { class: "crumb", title: "Module " + MODULES[idx].n + " · " + label }, "Module " + MODULES[idx].n);
      crumb.appendChild(el("span", { class: "crumb-title" }, " · " + label));
      inner.appendChild(crumb);
    }
    inner.appendChild(el("span", { class: "spacer" }));
    inner.appendChild(el("a", { class: "hdr-link", href: root + "index.html#modules" }, "All modules"));
    header.appendChild(inner);
    body.insertBefore(header, body.firstChild);

    // ---- section TOC (from h2[id] inside main)
    var toc = document.getElementById("toc");
    var main = document.querySelector("main");
    if (toc && main) {
      var heads = main.querySelectorAll("h2[id]");
      var det = el("details");
      det.open = window.matchMedia("(min-width: 861px)").matches;
      det.appendChild(el("summary", null, "On this page"));
      var ol = el("ol");
      var links = [];
      heads.forEach(function (h) {
        var li = el("li");
        var a = el("a", { href: "#" + h.id }, h.getAttribute("data-toc") || h.textContent);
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
          links.forEach(function (l) { if (l.h.getBoundingClientRect().top <= 120) active = l; });
          links.forEach(function (l) { l.a.classList.toggle("active", l === active); });
        };
        window.addEventListener("scroll", function () {
          if (!ticking) { ticking = true; window.requestAnimationFrame(update); }
        }, { passive: true });
        window.addEventListener("hashchange", update);
        update();
      }
    }

    // ---- prev / next (summary pages step through the summaries)
    var pager = document.getElementById("pager");
    if (pager && idx >= 0) {
      function side(j, label) {
        if (j < 0 || j >= MODULES.length) return el("span");
        var m = MODULES[j];
        if (isSummary) return el("a", { href: root + "modules/" + m.n + "-summary.html" }, label + " Module " + m.n + " summary");
        var text = label + " Module " + m.n + ": " + m.title;
        if (m.ready) return el("a", { href: root + "modules/" + m.slug + ".html" }, text);
        return el("span", { class: "dis" }, text + " (coming soon)");
      }
      pager.appendChild(side(idx - 1, "←"));
      pager.appendChild(side(idx + 1, "→"));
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
      if (!started) return { text: "Not started", cls: "" };
      if (count && done >= count) return { text: "All " + count + " quizzes done ✓", cls: " done" };
      return { text: done + "/" + (count || "?") + " quizzes done", cls: " active" };
    }
    var list = document.getElementById("module-list");
    if (list) {
      MODULES.forEach(function (m) {
        // The card holds two links (module, exam summary), so it is a div, not one big link.
        var card = el("div", { class: "card" + (m.ready ? "" : " soon") });
        var main = el(m.ready ? "a" : "div", m.ready ? { class: "card-main", href: "modules/" + m.slug + ".html" } : { class: "card-main" });
        main.appendChild(el("div", { class: "num" }, "Module " + m.n));
        main.appendChild(el("div", { class: "ttl" }, m.title));
        main.appendChild(el("p", { class: "desc" }, m.desc));
        card.appendChild(main);
        var p = m.ready ? progress(m.n) : null;
        var status = !m.ready ? { text: "Coming soon", cls: "" } : p || { text: "Not started", cls: "" };
        var foot = el("div", { class: "card-foot" });
        foot.appendChild(el("div", { class: "status" + status.cls }, status.text));
        if (m.ready) foot.appendChild(el("a", { class: "card-sum", href: "modules/" + m.n + "-summary.html" }, "Exam summary →"));
        card.appendChild(foot);
        list.appendChild(card);
      });
    }
  });
})();
