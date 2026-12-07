/* Site-wide behaviour: saved progress (localStorage helper), KaTeX rendering, and the
   scroll aids (reading-progress bar on module pages, back-to-top button).
   Loaded after nav.js / quiz.js / proof.js so math renders inside the DOM they build.
   All scripts are deferred, so window.LAStore below exists before any DOMContentLoaded
   handler runs, even though this file is loaded last. */
(function () {
  "use strict";

  /* ---- saved progress -----------------------------------------------------------
     A thin wrapper around localStorage. Every call is guarded: if storage is blocked
     (private mode, disabled cookies, file:// quirks) the page works as before and
     simply forgets progress on reload. Keys are namespaced and versioned. */
  var PREFIX = "la-study:v1:";
  function ls() { return window.localStorage; }   // the property access itself can throw
  window.LAStore = {
    get: function (key) {
      try {
        var s = ls().getItem(PREFIX + key);
        return s ? JSON.parse(s) : null;
      } catch (e) { return null; }
    },
    set: function (key, value) {
      try { ls().setItem(PREFIX + key, JSON.stringify(value)); return true; } catch (e) { return false; }
    },
    remove: function (key) {
      try { ls().removeItem(PREFIX + key); } catch (e) { /* storage unavailable */ }
    },
    keys: function (prefix) {               // stored keys starting with prefix (without PREFIX)
      var out = [];
      try {
        var store = ls();
        for (var i = 0; i < store.length; i++) {
          var k = store.key(i);
          if (k && k.indexOf(PREFIX + prefix) === 0) out.push(k.slice(PREFIX.length));
        }
      } catch (e) { /* storage unavailable */ }
      return out;
    }
  };

  /* ---- math --------------------------------------------------------------------- */
  function renderMath() {
    if (typeof window.renderMathInElement !== "function") return;
    window.renderMathInElement(document.body, {
      delimiters: [
        { left: "$$", right: "$$", display: true },
        { left: "\\[", right: "\\]", display: true },
        { left: "\\(", right: "\\)", display: false }
      ],
      throwOnError: false
    });
  }

  /* ---- reading progress bar (module pages) + back-to-top button (all pages) ---- */
  function scrollAids() {
    var body = document.body;
    var bar = null, fill = null;
    if (body.hasAttribute("data-module")) {
      bar = document.createElement("div");
      bar.className = "read-progress";
      bar.setAttribute("aria-hidden", "true");
      fill = document.createElement("span");
      bar.appendChild(fill);
      body.appendChild(bar);
    }
    var btn = document.createElement("button");
    btn.type = "button";
    btn.className = "to-top";
    btn.setAttribute("aria-label", "Back to top");
    btn.title = "Back to top";
    btn.textContent = "↑";
    btn.tabIndex = -1;                       // focusable only while visible
    btn.addEventListener("click", function () {
      var smooth = !window.matchMedia("(prefers-reduced-motion: reduce)").matches;
      window.scrollTo({ top: 0, behavior: smooth ? "smooth" : "auto" });
    });
    body.appendChild(btn);

    var ticking = false;
    function update() {
      ticking = false;
      var doc = document.documentElement;
      var y = window.pageYOffset || doc.scrollTop;
      var max = doc.scrollHeight - window.innerHeight;
      if (fill) fill.style.transform = "scaleX(" + (max > 0 ? Math.min(1, Math.max(0, y / max)) : 0) + ")";
      var show = y > window.innerHeight * 0.8;
      if (show !== btn.classList.contains("show")) {
        btn.classList.toggle("show", show);
        btn.tabIndex = show ? 0 : -1;
      }
    }
    function request() { if (!ticking) { ticking = true; window.requestAnimationFrame(update); } }
    window.addEventListener("scroll", request, { passive: true });
    window.addEventListener("resize", request);
    window.addEventListener("load", request);   // page height changes once KaTeX/fonts settle
    update();
  }

  document.addEventListener("DOMContentLoaded", renderMath);
  document.addEventListener("DOMContentLoaded", scrollAids);
})();
