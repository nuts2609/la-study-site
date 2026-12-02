/* One-vs-all least squares in the plane (§2, E2.1–E2.4).
   <div class="demo demo-ova"></div>
   Colours show which class has the largest score. Click to move the test point (star);
   the readout lists its scores. Options: squared features (unmasking), ±1 targets. */
(function () {
  "use strict";
  var LA = window.LA;
  var SETS = {
    sorter: {
      label: "Sorter (E2.1): plastic, glass, metal", names: ["plastic", "glass", "metal"],
      P: [[1, 1, 0], [1.5, 0.5, 0], [2, 1.5, 0], [0.5, 2, 0], [4, 1, 1], [5, 0.5, 1], [4.5, 2, 1],
          [3, 4, 2], [4, 5, 2], [2.5, 5, 2], [3.5, 4.5, 2]],
      test: [3.5, 2.5], view: [-0.5, 6.5, -0.5, 6.5]
    },
    row: {
      label: "Three groups in a row (masking)", names: ["low", "middle", "high"],
      P: [[0.6, 1.1, 0], [1.2, 0.5, 0], [1.4, 1.5, 0], [2.7, 3.2, 1], [3.3, 2.6, 1], [3.1, 3.6, 1],
          [4.8, 5.4, 2], [5.6, 4.9, 2], [5.3, 5.8, 2]],
      test: [3, 3], view: [-0.5, 6.5, -0.5, 6.5]
    },
    four: {
      label: "Four classes", names: ["A", "B", "C", "D"],
      P: [[1, 1.2, 0], [1.6, 0.6, 0], [0.7, 0.4, 0], [4.8, 1.1, 1], [5.5, 0.7, 1], [5.2, 1.8, 1],
          [1.1, 5.1, 2], [0.6, 4.4, 2], [1.7, 5.6, 2], [5, 5.2, 3], [4.4, 5.8, 3], [5.7, 4.6, 3]],
      test: [3, 3], view: [-0.5, 6.5, -0.5, 6.5]
    }
  };
  var COLS = ["#2f7ed8", "#d9822b", "#2e9d5b", "#a05bc4"];

  function feats(x, y, quad) { return quad ? [x, y, x * x, y * y, x * y, 1] : [x, y, 1]; }

  function fit(S, quad, pm) {
    var K = S.names.length, m = quad ? 6 : 3;
    var M = [], R = [], i, j, k;
    for (i = 0; i < m; i++) { M.push(new Array(m).fill(0)); R.push(new Array(K).fill(0)); }
    S.P.forEach(function (p) {
      var a = feats(p[0], p[1], quad);
      for (i = 0; i < m; i++) {
        for (j = 0; j < m; j++) M[i][j] += a[i] * a[j];
        for (k = 0; k < K; k++) R[i][k] += a[i] * (p[2] === k ? 1 : (pm ? -1 : 0));
      }
    });
    for (i = 0; i < m; i++) M[i][i] += 1e-10;          // guards exact ties in the Gram matrix
    var Th = [];
    for (k = 0; k < K; k++) {
      var th = LA.solve(M, R.map(function (r) { return r[k]; }));
      if (!th) return null;
      Th.push(th);
    }
    return Th;
  }
  function scores(Th, x, y, quad) { var a = feats(x, y, quad); return Th.map(function (th) { return LA.dot(th, a); }); }
  function argmax(s) { var b = 0; for (var i = 1; i < s.length; i++) if (s[i] > s[b]) b = i; return b; }

  function build(root) {
    var title = "One-vs-all least squares: who wins where";
    var help = "Each colour shows where that class has the largest score. Dots are training points; ringed dots are misclassified. Click anywhere to move the star and read its scores. Try the three-in-a-row data, then tick squared features.";
    var opts = Object.keys(SETS).map(function (k) { return '<option value="' + k + '">' + SETS[k].label + "</option>"; }).join("");
    root.innerHTML = '<p class="demo-title">' + title + '</p><p class="demo-help">' + help + '</p>' +
      '<canvas aria-label="' + title + '"></canvas><div class="demo-controls">' +
      '<label>data <select data-k="set">' + opts + '</select></label>' +
      '<label><input type="checkbox" data-k="quad"> squared features (x₁², x₂², x₁x₂)</label>' +
      '<label><input type="checkbox" data-k="pm"> ±1 targets</label>' +
      '<button type="button" data-k="reset">Reset</button></div><div class="demo-readout" aria-live="polite"></div>';
    var canvas = root.querySelector("canvas"), out = root.querySelector(".demo-readout");
    function el(k) { return root.querySelector('[data-k="' + k + '"]'); }
    var test = SETS.sorter.test.slice(), geo = null;

    function draw() {
      var S = SETS[el("set").value], quad = el("quad").checked, pm = el("pm").checked, V = S.view;
      var Th = fit(S, quad, pm);
      var T = LA.theme(), f = LA.fitCanvas(canvas, (canvas.clientWidth || 600) < 520 ? 0.95 : 0.62, 440), ctx = f.ctx;
      ctx.clearRect(0, 0, f.w, f.h);
      ctx.font = "11px system-ui, sans-serif";
      var pad = 22, sc = Math.min((f.w - 2 * pad) / (V[1] - V[0]), (f.h - 2 * pad) / (V[3] - V[2]));
      var ox = (f.w - sc * (V[1] - V[0])) / 2 - sc * V[0], oy = (f.h + sc * (V[3] - V[2])) / 2 + sc * V[2];
      geo = { sc: sc, ox: ox, oy: oy, V: V };
      function px(x, y) { return [ox + x * sc, oy - y * sc]; }
      if (!Th) { out.textContent = "The system is singular for these features."; return; }
      // regions
      var step = 3, x0 = px(V[0], V[3]), x1 = px(V[1], V[2]);
      ctx.globalAlpha = 0.16;
      for (var gx = x0[0]; gx < x1[0]; gx += step) for (var gy = x0[1]; gy < x1[1]; gy += step) {
        var x = (gx + step / 2 - ox) / sc, y = (oy - gy - step / 2) / sc;
        ctx.fillStyle = COLS[argmax(scores(Th, x, y, quad))];
        ctx.fillRect(gx, gy, step, step);
      }
      ctx.globalAlpha = 1;
      ctx.strokeStyle = T.border; ctx.lineWidth = 1; ctx.strokeRect(x0[0], x0[1], x1[0] - x0[0], x1[1] - x0[1]);
      // training points
      var correct = 0;
      S.P.forEach(function (p) {
        var a = px(p[0], p[1]), win = argmax(scores(Th, p[0], p[1], quad));
        if (win === p[2]) correct++;
        ctx.fillStyle = COLS[p[2]]; ctx.beginPath(); ctx.arc(a[0], a[1], 5.5, 0, 2 * Math.PI); ctx.fill();
        ctx.strokeStyle = T.bg; ctx.lineWidth = 1; ctx.stroke();
        if (win !== p[2]) { ctx.strokeStyle = T.fg; ctx.lineWidth = 1.5; ctx.beginPath(); ctx.arc(a[0], a[1], 10, 0, 2 * Math.PI); ctx.stroke(); }
      });
      // test point
      var b = px(test[0], test[1]);
      ctx.fillStyle = T.star; ctx.font = "18px system-ui, sans-serif"; ctx.textAlign = "center"; ctx.fillText("★", b[0], b[1] + 6);
      ctx.font = "11px system-ui, sans-serif";
      // legend
      ctx.textAlign = "left";
      S.names.forEach(function (nm, k) {
        var lx = x0[0] + 6 + k * 70, ly = x0[1] + 14;
        if (lx + 60 > x1[0]) { lx = x0[0] + 6; ly += 14 * k; }
        ctx.fillStyle = COLS[k]; ctx.fillRect(lx, ly - 8, 9, 9); ctx.fillStyle = T.fg; ctx.fillText(nm, lx + 13, ly);
      });

      var s = scores(Th, test[0], test[1], quad), w = argmax(s), sum = s.reduce(function (a, c) { return a + c; }, 0);
      var sorted = s.slice().sort(function (a, c) { return c - a; });
      var lines = [];
      lines.push("star at (" + LA.fmt(test[0], 2) + ", " + LA.fmt(test[1], 2) + "): " +
        S.names.map(function (nm, k) { return nm + " " + LA.fmt(s[k], 4); }).join(",  "));
      lines.push("winner: " + S.names[w] + "  (lead over second: " + LA.fmt(sorted[0] - sorted[1], 4) + ")   sum of scores = " + LA.fmt(sum, 4) +
        (pm ? "  (±1 targets: sum = 2 − K = " + (2 - S.names.length) + ")" : ""));
      lines.push("training points correct: " + correct + " of " + S.P.length + (quad ? "   features: x₁, x₂, x₁², x₂², x₁x₂" : "   features: x₁, x₂"));
      var counts = S.names.map(function (_, k) { return S.P.filter(function (p) { return p[2] === k; }).length; });
      if (!pm) lines.push("scores at the centre of all points = class fractions: " + counts.map(function (c) { return c + "/" + S.P.length; }).join(", "));
      out.textContent = lines.join("\n");
    }

    ["quad", "pm"].forEach(function (k) { el(k).addEventListener("change", draw); });
    el("set").addEventListener("change", function () { test = SETS[el("set").value].test.slice(); draw(); });
    el("reset").addEventListener("click", function () { el("set").value = "sorter"; el("quad").checked = false; el("pm").checked = false; test = SETS.sorter.test.slice(); draw(); });
    canvas.addEventListener("click", function (e) {
      if (!geo) return;
      var r = canvas.getBoundingClientRect(), x = (e.clientX - r.left - geo.ox) / geo.sc, y = (geo.oy - (e.clientY - r.top)) / geo.sc;
      if (x < geo.V[0] || x > geo.V[1] || y < geo.V[2] || y > geo.V[3]) return;
      test = [x, y]; draw();
    });
    var rt; window.addEventListener("resize", function () { clearTimeout(rt); rt = setTimeout(draw, 80); });
    LA.onThemeChange(draw);
    draw();
  }

  document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll(".demo-ova").forEach(build);
  });
})();
