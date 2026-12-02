/* Guided proof walkthroughs. Markup:

   <div class="proof" id="P2-1">
     <div class="proof-claim"><span class="proof-id">P2.1</span> Claim …</div>
     <div class="proof-strategy">Strategy hint …</div>
     <ol class="proof-steps">
       <li>Step text … <div class="why">Justification …</div></li>
     </ol>
     <p class="qed">∎</p>
     <details class="verbal"><summary>60-second verbal version</summary>…</details>
   </div>

   Without JS everything is visible. With JS: strategy behind a button, steps revealed one
   at a time, each "why" behind its own toggle. */
(function () {
  "use strict";

  function btn(label, cls) {
    var b = document.createElement("button");
    b.type = "button";
    b.textContent = label;
    if (cls) b.className = cls;
    return b;
  }

  function setup(proof) {
    var strategy = proof.querySelector(".proof-strategy");
    var steps = Array.prototype.slice.call(proof.querySelectorAll(".proof-steps > li"));
    var qed = proof.querySelector(".qed");
    if (!steps.length) return;

    var controls = document.createElement("div");
    controls.className = "proof-controls";
    var bStrat = strategy ? btn("Show strategy") : null;
    var bNext = btn("Reveal step 1", "primary");
    var bAll = btn("Show all steps");
    var bReset = btn("Reset");
    if (bStrat) controls.appendChild(bStrat);
    controls.appendChild(bNext);
    controls.appendChild(bAll);
    controls.appendChild(bReset);

    var list = proof.querySelector(".proof-steps");
    list.parentNode.insertBefore(controls, list);

    // "why" toggles
    steps.forEach(function (li) {
      var why = li.querySelector(".why");
      if (!why) return;
      var t = btn("Why?", "why-toggle");
      t.setAttribute("aria-expanded", "false");
      why.parentNode.insertBefore(t, why);
      t.addEventListener("click", function () {
        why.hidden = !why.hidden;
        t.setAttribute("aria-expanded", String(!why.hidden));
        t.textContent = why.hidden ? "Why?" : "Hide why";
      });
      li._why = why;
      li._whyBtn = t;
    });

    var shown = 0;
    function render() {
      steps.forEach(function (li, k) { li.hidden = k >= shown; });
      if (qed) qed.hidden = shown < steps.length;
      bNext.disabled = shown >= steps.length;
      bNext.textContent = shown >= steps.length ? "All steps shown" : "Reveal step " + (shown + 1);
    }
    function reset() {
      shown = 0;
      if (strategy) { strategy.hidden = true; bStrat.textContent = "Show strategy"; }
      steps.forEach(function (li) {
        if (li._why) { li._why.hidden = true; li._whyBtn.textContent = "Why?"; li._whyBtn.setAttribute("aria-expanded", "false"); }
      });
      render();
    }

    if (bStrat) bStrat.addEventListener("click", function () {
      strategy.hidden = !strategy.hidden;
      bStrat.textContent = strategy.hidden ? "Show strategy" : "Hide strategy";
    });
    bNext.addEventListener("click", function () { if (shown < steps.length) { shown++; render(); } });
    bAll.addEventListener("click", function () { shown = steps.length; render(); });
    bReset.addEventListener("click", reset);

    if (strategy) strategy.parentNode.insertBefore(strategy, controls.nextSibling);
    reset();
  }

  document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll(".proof").forEach(setup);
  });
})();
