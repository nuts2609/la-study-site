/* Latent semantic indexing on the recipe collection of §2 (E2.1–E2.4).
   <div class="demo demo-lsi"></div>
   Tick query words, choose the number of topics k, and compare LSI cosines with plain
   word matching. The plot shows every document in the plane of topics 1 and 2. */
(function () {
  "use strict";
  var LA = window.LA;
  var TERMS = ["noodle", "pasta", "boil", "sauce", "bread", "dough", "bake", "oven"];
  var DOCS = [
    { t: "Weeknight noodles", w: { noodle: 1, boil: 1, sauce: 1 } },
    { t: "Fresh pasta", w: { pasta: 2, boil: 1, sauce: 1 } },
    { t: "Noodle soup", w: { noodle: 2, boil: 1 } },
    { t: "Pasta bake", w: { pasta: 1, sauce: 1, bake: 1, oven: 1 } },
    { t: "Quick loaf", w: { bread: 1, bake: 1, oven: 1 } },
    { t: "Pizza base", w: { dough: 1, bake: 1, oven: 1 } },
    { t: "Sourdough", w: { bread: 2, dough: 1, bake: 1 } }
  ];

  function build(root) {
    var title = "Latent semantic indexing: search by topic, not by word";
    var help = "Tick the words in your query. Each document d1–d7 is a dot in the plane of the first two topics; the star is the query. Scores are cosines using k topics. Plain matching scores a document 0 unless it contains a query word.";
    var boxes = TERMS.map(function (t) {
      return '<label><input type="checkbox" data-term="' + t + '"' + (t === "noodle" ? " checked" : "") + "> " + t + "</label>";
    }).join("");
    root.innerHTML = '<p class="demo-title">' + title + '</p><p class="demo-help">' + help + '</p>' +
      '<canvas aria-label="' + title + '"></canvas><div class="demo-controls">' + boxes + "</div>" +
      '<div class="demo-controls"><label>topics k <input type="range" min="1" max="7" step="1" value="2" data-k="k"><span data-o="k"></span></label>' +
      '<label><input type="checkbox" data-k="norm" checked> normalize documents</label>' +
      '<button type="button" data-k="reset">Reset</button></div><div class="demo-readout" aria-live="polite"></div>';
    var canvas = root.querySelector("canvas"), out = root.querySelector(".demo-readout");
    function el(k) { return root.querySelector('[data-k="' + k + '"]'); }

    function matrix(norm) {
      var A = TERMS.map(function (t) { return DOCS.map(function (d) { return d.w[t] || 0; }); });
      if (norm) {
        for (var j = 0; j < DOCS.length; j++) {
          var s = 0, i;
          for (i = 0; i < TERMS.length; i++) s += A[i][j] * A[i][j];
          s = Math.sqrt(s);
          for (i = 0; i < TERMS.length; i++) A[i][j] /= s;
        }
      }
      return A;
    }
    function cos(a, b) {
      var na = Math.sqrt(LA.dot(a, a)), nb = Math.sqrt(LA.dot(b, b));
      if (na < 1e-12 || nb < 1e-12) return NaN;
      var c = LA.dot(a, b) / (na * nb);
      return Math.abs(c) < 1e-9 ? 0 : c;
    }

    function draw() {
      var k = +el("k").value, norm = el("norm").checked;
      root.querySelector('[data-o="k"]').textContent = " " + k;
      var q = TERMS.map(function (t) { return root.querySelector('[data-term="' + t + '"]').checked ? 1 : 0; });
      var A = matrix(norm), S = LA.svd(A), s = S.s, nT = TERMS.length, nD = DOCS.length;
      // sign rule: each topic direction sums to a positive number (as in E2.2)
      var U = S.U.map(function (r) { return r.slice(); });
      for (var c = 0; c < s.length; c++) {
        var sum = 0, i;
        for (i = 0; i < nT; i++) sum += U[i][c];
        if (sum < 0) for (i = 0; i < nT; i++) U[i][c] = -U[i][c];
      }
      function coords(x, kk) { var r = []; for (var c2 = 0; c2 < kk; c2++) { var v = 0; for (var i2 = 0; i2 < nT; i2++) v += U[i2][c2] * x[i2]; r.push(v); } return r; }
      var docCols = DOCS.map(function (_, j) { return A.map(function (r) { return r[j]; }); });
      var qk = coords(q, k), lsi = docCols.map(function (d) { return cos(coords(d, k), qk); });
      var plain = docCols.map(function (d) { return cos(d, q); });

      var T = LA.theme(), f = LA.fitCanvas(canvas, 0.62, 380), ctx = f.ctx;
      ctx.clearRect(0, 0, f.w, f.h);
      ctx.font = "11px system-ui, sans-serif";
      var P = docCols.map(function (d) { return coords(d, 2); }), Q2 = coords(q, 2);
      var TP = TERMS.map(function (_, i) { return coords(q.map(function (_, j) { return j === i ? 1 : 0; }), 2); });
      var lo = [0, 0], hi = [0, 0];                    // the view always contains the origin
      P.concat([Q2], TP).forEach(function (p) { for (var a = 0; a < 2; a++) { lo[a] = Math.min(lo[a], p[a]); hi[a] = Math.max(hi[a], p[a]); } });
      var spanX = (hi[0] - lo[0]) || 1, spanY = (hi[1] - lo[1]) || 1, pad = 34;
      var sc = Math.min((f.w - 2 * pad) / spanX, (f.h - 2 * pad) / spanY);
      var ox = (f.w - sc * spanX) / 2 - sc * lo[0], oy = (f.h + sc * spanY) / 2 + sc * lo[1];
      var cx = ox, cy = oy;
      function px(p) { return [ox + p[0] * sc, oy - p[1] * sc]; }
      ctx.strokeStyle = T.grid; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(0, cy); ctx.lineTo(f.w, cy); ctx.moveTo(cx, 0); ctx.lineTo(cx, f.h); ctx.stroke();
      ctx.fillStyle = T.muted; ctx.textAlign = "right"; ctx.fillText("topic 1 →", f.w - 4, cy - 6);
      ctx.textAlign = "left"; ctx.fillText("↑ topic 2", cx + 6, 12);
      // terms (faint)
      TERMS.forEach(function (t, i) {
        var p = px(TP[i]);
        ctx.fillStyle = T.grid; ctx.beginPath(); ctx.arc(p[0], p[1], 2.5, 0, 2 * Math.PI); ctx.fill();
        ctx.fillStyle = T.muted; ctx.fillText(t, p[0] + 4, p[1] + 10);
      });
      // documents
      P.forEach(function (p, j) {
        var a = px(p), sc2 = lsi[j], col = isNaN(sc2) ? T.muted : (sc2 > 0.5 ? T.good : (sc2 > 0 ? T.accent : T.bad));
        ctx.strokeStyle = T.grid; ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(a[0], a[1]); ctx.stroke();
        ctx.fillStyle = col; ctx.beginPath(); ctx.arc(a[0], a[1], 5.5, 0, 2 * Math.PI); ctx.fill();
        ctx.fillStyle = T.fg; ctx.fillText("d" + (j + 1), a[0] + 7, a[1] - 5);
      });
      // query
      if (q.some(function (x) { return x; })) {
        var b = px(Q2);
        LA.arrow(ctx, [cx, cy], b, T.star, 2);
        ctx.fillStyle = T.star; ctx.font = "16px system-ui, sans-serif"; ctx.textAlign = "center"; ctx.fillText("★", b[0], b[1] + 6);
        ctx.font = "11px system-ui, sans-serif"; ctx.textAlign = "left";
      }

      var lines = [];
      if (!q.some(function (x) { return x; })) {
        lines.push("Tick at least one query word.");
      } else {
        var order = lsi.map(function (_, j) { return j; }).sort(function (a, b) { return lsi[b] - lsi[a]; });
        lines.push("LSI ranking (k = " + k + "): " + order.map(function (j) { return "d" + (j + 1) + " " + LA.fmt(lsi[j], 3); }).join(",  "));
        var po = plain.map(function (_, j) { return j; }).sort(function (a, b) { return plain[b] - plain[a]; });
        lines.push("plain matching:     " + po.map(function (j) { return "d" + (j + 1) + " " + LA.fmt(plain[j], 3); }).join(",  "));
        var found = order.slice(0, 3).filter(function (j) { return plain[j] < 1e-12; });
        if (found.length) lines.push("in LSI's top 3 without any query word: " + found.map(function (j) { return "d" + (j + 1) + " (" + DOCS[j].t + ")"; }).join(", "));
      }
      var tot = 0, kept = 0; s.forEach(function (x, t) { tot += x * x; if (t < k) kept += x * x; });
      lines.push("σ = " + s.map(function (x) { return LA.fmt(x, 4); }).join(", ") + "   share kept by k topics: " + LA.fmt(kept / tot, 3));
      lines.push("documents: " + DOCS.map(function (d, j) { return "d" + (j + 1) + " " + d.t; }).join(" · "));
      out.textContent = lines.join("\n");
    }
    root.querySelectorAll("input").forEach(function (inp) { inp.addEventListener("input", draw); inp.addEventListener("change", draw); });
    el("reset").addEventListener("click", function () {
      root.querySelectorAll("[data-term]").forEach(function (b) { b.checked = b.getAttribute("data-term") === "noodle"; });
      el("k").value = 2; el("norm").checked = true; draw();
    });
    var rt; window.addEventListener("resize", function () { clearTimeout(rt); rt = setTimeout(draw, 80); });
    LA.onThemeChange(draw);
    draw();
  }

  document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll(".demo-lsi").forEach(build);
  });
})();
