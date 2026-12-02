/* Quiz engine. Markup (all inline in the page; works without fetch):

   <div class="quiz" data-title="Quiz: Line fitting">
     <div class="q" data-type="mcq" data-answer="1">        <!-- 0-based index -->
       <p>Question text with \( math \)</p>
       <ol class="opts"><li>A</li><li>B</li><li>C</li></ol>
       <div class="explain">Why B is right.</div>
     </div>
     <div class="q" data-type="num" data-answer="1.05" data-tol="0.005">
       <p>Question text</p>
       <div class="explain">How to get 1.05.</div>
     </div>
   </div>

   Numeric answers accept decimals, fractions ("7/6") and scientific notation.
   The first attempt on each question counts toward the score. */
(function () {
  "use strict";

  function parseNum(s) {
    s = String(s).trim().replace(/\s+/g, "").replace(/−/g, "-");
    if (!s) return NaN;
    var p = s.match(/^([+-]?[\d.]+)?(?:\*|x|×)?10\^\(?([+-]?\d+)\)?$/i);   // 10^6, 2*10^-3, 2×10^(5)
    if (p) return (p[1] ? parseFloat(p[1]) : 1) * Math.pow(10, parseInt(p[2], 10));
    var m = s.match(/^([+-]?[\d.]+(?:e[+-]?\d+)?)\/([+-]?[\d.]+(?:e[+-]?\d+)?)$/i);
    if (m) return parseFloat(m[1]) / parseFloat(m[2]);
    if (!/^[+-]?(\d+\.?\d*|\.\d+)(e[+-]?\d+)?$/i.test(s)) return NaN;
    return parseFloat(s);
  }

  function setup(quiz) {
    var qs = Array.prototype.slice.call(quiz.querySelectorAll(".q"));
    var state = { answered: 0, correct: 0, total: qs.length };

    var head = document.createElement("div");
    head.className = "quiz-head";
    var ttl = document.createElement("span");
    ttl.className = "ttl";
    ttl.textContent = quiz.getAttribute("data-title") || "Quiz";
    var score = document.createElement("span");
    score.className = "quiz-score";
    var reset = document.createElement("button");
    reset.type = "button";
    reset.textContent = "Reset";
    var right = document.createElement("span");
    right.style.display = "flex";
    right.style.gap = "0.6rem";
    right.style.alignItems = "center";
    right.appendChild(score);
    right.appendChild(reset);
    head.appendChild(ttl);
    head.appendChild(right);
    quiz.insertBefore(head, quiz.firstChild);

    function updateScore() {
      score.textContent = state.correct + " correct · " + state.answered + "/" + state.total + " answered";
    }
    updateScore();

    var resets = [];

    qs.forEach(function (q, i) {
      var first = q.querySelector("p");
      if (first) {
        var num = document.createElement("span");
        num.className = "q-num";
        num.textContent = "Q" + (i + 1) + ".";
        first.insertBefore(num, first.firstChild);
      }
      var explain = q.querySelector(".explain");
      if (explain) explain.hidden = true;
      var fb = document.createElement("div");
      fb.className = "feedback";
      fb.setAttribute("aria-live", "polite");
      fb.hidden = true;
      var type = q.getAttribute("data-type");
      var done = false;

      function record(ok) {
        if (!done) {
          done = true;
          state.answered++;
          if (ok) state.correct++;
          updateScore();
        }
        fb.hidden = false;
        fb.className = "feedback " + (ok ? "ok" : "no");
        if (explain) explain.hidden = false;
      }

      if (type === "mcq") {
        var ans = parseInt(q.getAttribute("data-answer"), 10);
        var lis = q.querySelectorAll(".opts > li");
        var btns = [];
        lis.forEach(function (li, k) {
          var b = document.createElement("button");
          b.type = "button";
          b.className = "opt-btn";
          while (li.firstChild) b.appendChild(li.firstChild);
          li.appendChild(b);
          btns.push(b);
          b.addEventListener("click", function () {
            if (done) return;
            var ok = k === ans;
            b.classList.add(ok ? "correct" : "wrong");
            btns[ans].classList.add("correct");
            btns.forEach(function (x) { x.disabled = true; });
            fb.textContent = ok ? "Correct." : "Not quite — the highlighted option is correct.";
            record(ok);
          });
        });
        var opts = q.querySelector(".opts");
        opts.parentNode.insertBefore(fb, opts.nextSibling);
        resets.push(function () {
          done = false;
          btns.forEach(function (x) { x.disabled = false; x.classList.remove("correct", "wrong"); });
          fb.hidden = true;
          if (explain) explain.hidden = true;
        });
      } else if (type === "num") {
        var target = parseNum(q.getAttribute("data-answer"));
        var tol = parseFloat(q.getAttribute("data-tol") || "1e-6");
        var row = document.createElement("div");
        row.className = "num-row";
        var input = document.createElement("input");
        input.type = "text";
        input.inputMode = "decimal";
        input.placeholder = "your answer";
        input.setAttribute("aria-label", "Answer for question " + (i + 1));
        var check = document.createElement("button");
        check.type = "button";
        check.textContent = "Check";
        var reveal = document.createElement("button");
        reveal.type = "button";
        reveal.textContent = "Show answer";
        row.appendChild(input);
        row.appendChild(check);
        row.appendChild(reveal);
        var anchor = explain || null;
        q.insertBefore(row, anchor);
        q.insertBefore(fb, anchor);

        function doCheck() {
          var v = parseNum(input.value);
          if (isNaN(v)) { fb.hidden = false; fb.className = "feedback no"; fb.textContent = "Enter a number (decimals, fractions like 7/6, or 1e-3)."; return; }
          var ok = Math.abs(v - target) <= tol;
          fb.textContent = ok ? "Correct." : "Not quite. Expected ≈ " + q.getAttribute("data-answer") + ".";
          record(ok);
        }
        check.addEventListener("click", doCheck);
        input.addEventListener("keydown", function (e) { if (e.key === "Enter") doCheck(); });
        reveal.addEventListener("click", function () {
          fb.textContent = "Answer: " + q.getAttribute("data-answer");
          record(false);
          fb.className = "feedback";
        });
        resets.push(function () {
          done = false;
          input.value = "";
          fb.hidden = true;
          if (explain) explain.hidden = true;
        });
      }
    });

    reset.addEventListener("click", function () {
      state.answered = 0;
      state.correct = 0;
      resets.forEach(function (f) { f(); });
      updateScore();
    });
  }

  document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll(".quiz").forEach(setup);
  });
})();
