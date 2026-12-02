/* Site-wide behaviour: KaTeX rendering.
   Loaded after nav.js / quiz.js / proof.js so math renders inside the DOM they build. */
(function () {
  "use strict";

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

  document.addEventListener("DOMContentLoaded", renderMath);
})();
