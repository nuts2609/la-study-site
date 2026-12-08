/* Quiz engine. Markup (all inline in the page; works without fetch):

   <div class="quiz" data-title="Quiz: Line fitting">
     <div class="q" data-type="mcq" data-answer="1">        <!-- 0-based index in the markup order -->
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
   The first attempt on each question counts toward the score.

   Option order: multiple-choice options are shuffled on render with a seeded shuffle
   (seed = module + quiz title + question number), so the order is the same on every
   reload. Each option button keeps its markup index in data-k, and grading compares
   data-k with data-answer. Add data-noshuffle to a .q whose text refers to options by
   position ("the last option").

   Saved progress: answers and the score are stored with window.LAStore (site.js) under
   "quiz:<module>:<quiz title>" and restored on load; Reset clears them. The number of
   quizzes on the page is stored under "quizcount:<module>" for the home-page progress. */
(function () {
  "use strict";

  // window.LAStore is defined by site.js, which runs after this file, so look it up at
  // call time. Without it (site.js missing), progress is simply not saved.
  function S() { return window.LAStore; }
  var store = {
    get: function (k) { return S() ? S().get(k) : null; },
    set: function (k, v) { if (S()) S().set(k, v); },
    remove: function (k) { if (S()) S().remove(k); }
  };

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

  // Deterministic shuffle: FNV-1a string hash -> mulberry32 PRNG -> Fisher–Yates.
  function hash(str) {
    var h = 2166136261;
    for (var i = 0; i < str.length; i++) { h ^= str.charCodeAt(i); h = Math.imul(h, 16777619); }
    return h >>> 0;
  }
  function rng(seed) {
    return function () {
      seed = (seed + 0x6D2B79F5) | 0;
      var t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  function permutation(n, seedText) {
    var p = [], rand = rng(hash(seedText));
    for (var i = 0; i < n; i++) p.push(i);
    for (var j = n - 1; j > 0; j--) {
      var k = Math.floor(rand() * (j + 1));
      var t = p[j]; p[j] = p[k]; p[k] = t;
    }
    return p;
  }

  function setup(quiz, quizIndex, moduleId) {
    var qs = Array.prototype.slice.call(quiz.querySelectorAll(".q"));
    var title = quiz.getAttribute("data-title") || "Quiz " + (quizIndex + 1);
    var key = "quiz:" + moduleId + ":" + title;
    var state = { answered: 0, correct: 0, total: qs.length };
    var saved = { v: 1, total: qs.length, answers: {} };

    var head = document.createElement("div");
    head.className = "quiz-head";
    var ttl = document.createElement("span");
    ttl.className = "ttl";
    ttl.textContent = title;
    var score = document.createElement("span");
    score.className = "quiz-score";
    var reset = document.createElement("button");
    reset.type = "button";
    reset.textContent = "Reset";
    reset.title = "Clear your answers for this quiz (also clears the saved progress)";
    var right = document.createElement("span");
    right.style.display = "flex";
    right.style.gap = "0.6rem";
    right.style.alignItems = "center";
    right.appendChild(score);
    right.appendChild(reset);
    var bar = document.createElement("span");
    bar.className = "quiz-bar";
    bar.setAttribute("aria-hidden", "true");
    var barFill = document.createElement("span");
    bar.appendChild(barFill);
    head.appendChild(ttl);
    head.appendChild(right);
    head.appendChild(bar);
    quiz.insertBefore(head, quiz.firstChild);

    function updateScore() {
      score.textContent = state.correct + " correct · " + state.answered + "/" + state.total + " answered";
      barFill.style.width = (state.total ? Math.round(100 * state.answered / state.total) : 0) + "%";
    }
    function save() {
      saved.total = state.total;
      saved.answered = state.answered;
      saved.correct = state.correct;
      store.set(key, saved);
    }

    var resets = [], restorers = [];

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

      // First answer to a question counts toward the score (and is saved).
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
        var opts = q.querySelector(".opts");
        var lis = Array.prototype.slice.call(opts.querySelectorAll(":scope > li"));
        var byK = [];                         // buttons indexed by markup position
        lis.forEach(function (li, k) {
          var b = document.createElement("button");
          b.type = "button";
          b.className = "opt-btn";
          b.setAttribute("data-k", String(k));
          while (li.firstChild) b.appendChild(li.firstChild);
          li.appendChild(b);
          byK.push(b);
        });
        // Reorder the <li>s; data-k still records each option's markup index.
        var order = q.hasAttribute("data-noshuffle") ? lis.map(function (_, k) { return k; })
          : permutation(lis.length, moduleId + "|" + title + "|" + i);
        order.forEach(function (k) { opts.appendChild(lis[k]); });

        var choose = function (k) {
          var ok = k === ans;
          byK[k].classList.add(ok ? "correct" : "wrong");
          if (byK[ans]) byK[ans].classList.add("correct");
          byK.forEach(function (x) { x.disabled = true; });
          fb.textContent = ok ? "Correct." : "Not quite — the highlighted option is correct.";
          record(ok);
          return ok;
        };
        byK.forEach(function (b, k) {
          b.addEventListener("click", function () {
            if (done) return;
            var ok = choose(k);
            saved.answers[i] = { t: "mcq", k: k, ok: ok };
            save();
          });
        });
        opts.parentNode.insertBefore(fb, opts.nextSibling);
        restorers[i] = function (a) {
          if (a.t === "mcq" && a.k >= 0 && a.k < byK.length) choose(a.k);
        };
        resets.push(function () {
          done = false;
          byK.forEach(function (x) { x.disabled = false; x.classList.remove("correct", "wrong"); });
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

        // Save the first-attempt result plus what is currently shown.
        var remember = function (firstOk) {
          var prev = saved.answers[i];
          saved.answers[i] = {
            t: "num", ok: prev ? prev.ok : firstOk,
            val: input.value, fb: fb.textContent, cls: fb.className
          };
          save();
        };
        var doCheck = function () {
          var v = parseNum(input.value);
          if (isNaN(v)) { fb.hidden = false; fb.className = "feedback no"; fb.textContent = "Enter a number (decimals, fractions like 7/6, or 1e-3)."; return; }
          var ok = Math.abs(v - target) <= tol;
          fb.textContent = ok ? "Correct." : "Not quite. Expected ≈ " + q.getAttribute("data-answer") + ".";
          record(ok);
          remember(ok);
        };
        check.addEventListener("click", doCheck);
        input.addEventListener("keydown", function (e) { if (e.key === "Enter") doCheck(); });
        reveal.addEventListener("click", function () {
          fb.textContent = "Answer: " + q.getAttribute("data-answer");
          record(false);
          fb.className = "feedback";
          remember(false);
        });
        restorers[i] = function (a) {
          if (a.t !== "num") return;
          input.value = a.val || "";
          record(!!a.ok);                      // counts the saved first attempt once
          fb.textContent = a.fb || "";
          fb.className = a.cls || "feedback";
        };
        resets.push(function () {
          done = false;
          input.value = "";
          fb.hidden = true;
          if (explain) explain.hidden = true;
        });
      }
    });

    // Restore saved answers (ignored if the quiz has changed length since saving).
    var prev = store.get(key);
    if (prev && prev.answers && prev.total === qs.length) {
      Object.keys(prev.answers).forEach(function (i) {
        var a = prev.answers[i];
        if (a && restorers[i]) { restorers[i](a); saved.answers[i] = a; }
      });
    }
    updateScore();

    reset.addEventListener("click", function () {
      state.answered = 0;
      state.correct = 0;
      saved.answers = {};
      resets.forEach(function (f) { f(); });
      updateScore();
      store.remove(key);
    });
  }

  document.addEventListener("DOMContentLoaded", function () {
    var moduleId = document.body.getAttribute("data-module") || "page";
    var quizzes = document.querySelectorAll(".quiz");
    quizzes.forEach(function (quiz, n) { setup(quiz, n, moduleId); });
    if (quizzes.length && moduleId !== "page") store.set("quizcount:" + moduleId, quizzes.length);
  });
})();
