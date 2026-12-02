/* Regularization demos.
   <div class="demo demo-ridge" data-mode="path"></div>    ridge coefficient paths vs log10 λ
   <div class="demo demo-ridge" data-mode="smooth"></div>  smoothing: ||x−y||² + λ||Dx||², with trade-off curve */
(function () {
  "use strict";
  var LA = window.LA;

  // Same data as the worked examples (two nearly identical sensors; a noisy signal).
  var X1 = [1, 2, 3, 4, 5, 6];
  var X2 = [1.01, 1.98, 3.01, 4.02, 4.99, 5.99];
  var Y6 = [2.1, 3.9, 6.2, 7.8, 10.1, 11.9];
  var SIG = [1.0, 1.6, 1.1, 2.0, 2.4, 2.1, 3.0, 2.7, 3.4, 3.2];

  function axes(ctx, f, pad, xr, yr, T, xlab, ylab, xticks) {
    ctx.font = "11px system-ui, sans-serif";
    ctx.strokeStyle = T.grid; ctx.fillStyle = T.muted; ctx.lineWidth = 1;
    var X = function (x) { return pad.l + (x - xr[0]) / (xr[1] - xr[0]) * (f.w - pad.l - pad.r); };
    var Y = function (y) { return pad.t + (yr[1] - y) / (yr[1] - yr[0]) * (f.h - pad.t - pad.b); };
    (xticks || []).forEach(function (t) {
      ctx.beginPath(); ctx.moveTo(X(t.v), pad.t); ctx.lineTo(X(t.v), f.h - pad.b); ctx.stroke();
      ctx.textAlign = "center"; ctx.fillText(t.s, X(t.v), f.h - pad.b + 14);
    });
    var step = niceStep(yr[1] - yr[0], 5);
    for (var v = Math.ceil(yr[0] / step) * step; v <= yr[1] + 1e-9; v += step) {
      ctx.beginPath(); ctx.moveTo(pad.l, Y(v)); ctx.lineTo(f.w - pad.r, Y(v)); ctx.stroke();
      ctx.textAlign = "right"; ctx.fillText(+v.toFixed(4) + "", pad.l - 4, Y(v) + 4);
    }
    ctx.fillStyle = T.muted; ctx.textAlign = "center";
    if (xlab) ctx.fillText(xlab, (pad.l + f.w - pad.r) / 2, f.h - 4);
    if (ylab) { ctx.save(); ctx.translate(11, (pad.t + f.h - pad.b) / 2); ctx.rotate(-Math.PI / 2); ctx.fillText(ylab, 0, 0); ctx.restore(); }
    return { X: X, Y: Y };
  }
  function niceStep(range, target) {
    var raw = range / target, p = Math.pow(10, Math.floor(Math.log10(raw))), m = raw / p;
    return (m < 1.5 ? 1 : m < 3.5 ? 2 : m < 7.5 ? 5 : 10) * p;
  }
  function polyline(ctx, pts, color, width, dash) {
    ctx.strokeStyle = color; ctx.lineWidth = width || 2; ctx.setLineDash(dash || []);
    ctx.beginPath();
    pts.forEach(function (p, i) { if (i === 0) ctx.moveTo(p[0], p[1]); else ctx.lineTo(p[0], p[1]); });
    ctx.stroke(); ctx.setLineDash([]);
  }

  // ---------------------------------------------------------------- ridge path
  function pathDemo(root) {
    root.innerHTML =
      '<p class="demo-title">Ridge coefficient paths (two nearly identical sensors)</p>' +
      '<p class="demo-help">Model y ≈ w₁x₁ + w₂x₂ with x₂ ≈ x₁. Slide λ. Tick “perturb” to add 0.1 to the first measurement and see how much the coefficients jump at small λ compared with moderate λ.</p>' +
      '<canvas aria-label="Ridge coefficient paths"></canvas>' +
      '<div class="demo-controls"><label>log₁₀ λ <input type="range" min="-4" max="3" step="0.05" value="-1" data-k="l"><span data-o="l"></span></label>' +
      '<label><input type="checkbox" data-k="p"> perturb y₁ by +0.1</label></div>' +
      '<div class="demo-readout" aria-live="polite"></div>';
    var canvas = root.querySelector("canvas"), out = root.querySelector(".demo-readout");
    var sl = root.querySelector('[data-k="l"]'), pc = root.querySelector('[data-k="p"]');
    var A = X1.map(function (v, i) { return [v, X2[i]]; });

    function solve(lam, y) {
      var r = LA.rls(A, y, [lam, lam]);
      return r ? r.x : [NaN, NaN];
    }
    function draw() {
      var y = Y6.slice(); if (pc.checked) y[0] += 0.1;
      var f = LA.fitCanvas(canvas, 0.5, 340), ctx = f.ctx, T = LA.theme();
      ctx.clearRect(0, 0, f.w, f.h);
      var pad = { l: 40, r: 12, t: 10, b: 32 };
      var ticks = []; for (var e = -4; e <= 3; e++) ticks.push({ v: e, s: "1e" + e });
      var ax = axes(ctx, f, pad, [-4, 3], [-0.6, 2.6], T, "λ (log scale)", "coefficient", ticks);
      var p1 = [], p2 = [];
      for (var i = 0; i <= 280; i++) {
        var le = -4 + 7 * i / 280, w = solve(Math.pow(10, le), y);
        p1.push([ax.X(le), ax.Y(w[0])]); p2.push([ax.X(le), ax.Y(w[1])]);
      }
      ctx.save(); ctx.beginPath(); ctx.rect(pad.l, pad.t, f.w - pad.l - pad.r, f.h - pad.t - pad.b); ctx.clip();
      polyline(ctx, p1, T.accent, 2.5);
      polyline(ctx, p2, T.accent2, 2.5, [6, 4]);
      var le0 = +sl.value;
      ctx.strokeStyle = T.star; ctx.lineWidth = 1.5;
      ctx.beginPath(); ctx.moveTo(ax.X(le0), pad.t); ctx.lineTo(ax.X(le0), f.h - pad.b); ctx.stroke();
      ctx.restore();
      ctx.font = "12px system-ui, sans-serif"; ctx.textAlign = "left";
      ctx.fillStyle = T.accent; ctx.fillText("— w₁", f.w - 70, 24);
      ctx.fillStyle = T.accent2; ctx.fillText("- - w₂", f.w - 70, 40);

      var lam = Math.pow(10, le0), w0 = solve(lam, y), r2 = 0;
      A.forEach(function (row, k) { var e2 = y[k] - LA.dot(row, w0); r2 += e2 * e2; });
      var G = LA.normal(A, y, [lam, lam]).G;
      var tr = G[0][0] + G[1][1], det = G[0][0] * G[1][1] - G[0][1] * G[1][0];
      var disc = Math.sqrt(Math.max(tr * tr / 4 - det, 0)), cond = (tr / 2 + disc) / (tr / 2 - disc);
      root.querySelector('[data-o="l"]').textContent = " λ = " + LA.fmt(lam, 4);
      out.textContent = "w = (" + LA.fmt(w0[0], 4) + ", " + LA.fmt(w0[1], 4) + ")   ‖w‖ = " + LA.fmt(Math.hypot(w0[0], w0[1]), 4) +
        "\n‖r‖² = " + LA.fmt(r2, 4) + "   cond(AᵀA + λI) = " + LA.fmt(cond, 1);
    }
    sl.addEventListener("input", draw); pc.addEventListener("change", draw);
    var rt; window.addEventListener("resize", function () { clearTimeout(rt); rt = setTimeout(draw, 80); });
    LA.onThemeChange(draw);
    draw();
  }

  // ---------------------------------------------------------------- smoothing
  function smoothDemo(root) {
    root.innerHTML =
      '<p class="demo-title">Multi-objective smoothing: fit vs roughness</p>' +
      '<p class="demo-help">Minimize ‖x − y‖² + λ‖Dx‖², where D takes first differences. Left: data (dots) and the smoothed signal. Right: the trade-off curve of (J₂, J₁) as λ varies; the dot is the current λ.</p>' +
      '<div class="demo-canvas-row two"><canvas aria-label="Signal and smoothed fit"></canvas><canvas aria-label="Trade-off curve"></canvas></div>' +
      '<div class="demo-controls"><label>log₁₀ λ <input type="range" min="-2" max="3" step="any" value="0.30103" data-k="l"><span data-o="l"></span></label></div>' +
      '<div class="demo-readout" aria-live="polite"></div>';
    var cs = root.querySelectorAll("canvas"), out = root.querySelector(".demo-readout"), sl = root.querySelector('[data-k="l"]');
    var n = SIG.length;

    function smooth(lam) {
      // (I + λ DᵀD) x = y ; DᵀD is tridiagonal [1 -1; -1 2 -1; ...; -1 1]
      var M = [], i, j;
      for (i = 0; i < n; i++) { M.push(new Array(n).fill(0)); M[i][i] = 1; }
      for (i = 0; i < n - 1; i++) { M[i][i] += lam; M[i + 1][i + 1] += lam; M[i][i + 1] -= lam; M[i + 1][i] -= lam; }
      var x = LA.cholSolve(M, SIG);
      var J1 = 0, J2 = 0;
      for (i = 0; i < n; i++) J1 += (x[i] - SIG[i]) * (x[i] - SIG[i]);
      for (j = 0; j < n - 1; j++) J2 += (x[j + 1] - x[j]) * (x[j + 1] - x[j]);
      return { x: x, J1: J1, J2: J2 };
    }
    var curve = [];
    for (var k = 0; k <= 200; k++) { var s = smooth(Math.pow(10, -3 + 7 * k / 200)); curve.push([s.J2, s.J1]); }

    function draw() {
      var T = LA.theme(), lam = Math.pow(10, +sl.value), s = smooth(lam);
      var f = LA.fitCanvas(cs[0], 0.62, 320), ctx = f.ctx;
      ctx.clearRect(0, 0, f.w, f.h);
      var pad = { l: 34, r: 10, t: 10, b: 30 };
      var ticks = []; for (var i = 0; i < n; i++) ticks.push({ v: i + 1, s: String(i + 1) });
      var ax = axes(ctx, f, pad, [0.5, n + 0.5], [0.5, 3.8], T, "index i", "", ticks);
      polyline(ctx, s.x.map(function (v, i) { return [ax.X(i + 1), ax.Y(v)]; }), T.accent, 2.5);
      ctx.fillStyle = T.fg;
      SIG.forEach(function (v, i) { ctx.beginPath(); ctx.arc(ax.X(i + 1), ax.Y(v), 4.5, 0, 2 * Math.PI); ctx.fill(); });

      var g = LA.fitCanvas(cs[1], 0.93, 320), c2 = g.ctx;
      c2.clearRect(0, 0, g.w, g.h);
      var pad2 = { l: 34, r: 10, t: 10, b: 30 };
      var t2 = [0, 1, 2, 3].map(function (v) { return { v: v, s: String(v) }; });
      var ax2 = axes(c2, g, pad2, [0, 3.2], [0, 6.6], T, "J₂ = ‖Dx‖²", "J₁ = ‖x − y‖²", t2);
      polyline(c2, curve.map(function (p) { return [ax2.X(p[0]), ax2.Y(p[1])]; }), T.muted, 2);
      c2.fillStyle = T.star; c2.beginPath(); c2.arc(ax2.X(s.J2), ax2.Y(s.J1), 6, 0, 2 * Math.PI); c2.fill();

      root.querySelector('[data-o="l"]').textContent = " λ = " + LA.fmt(lam, 3);
      out.textContent = "J₁ = ‖x − y‖² = " + LA.fmt(s.J1, 4) + "   J₂ = ‖Dx‖² = " + LA.fmt(s.J2, 4) +
        "   J₁ + λJ₂ = " + LA.fmt(s.J1 + lam * s.J2, 4) +
        "\nAs λ → 0, x → y (J₁ → 0). As λ → ∞, x → constant " + LA.fmt(SIG.reduce(function (a, b) { return a + b; }, 0) / n, 3) + " (J₂ → 0).";
    }
    sl.addEventListener("input", draw);
    var rt; window.addEventListener("resize", function () { clearTimeout(rt); rt = setTimeout(draw, 80); });
    LA.onThemeChange(draw);
    draw();
  }

  document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll(".demo-ridge").forEach(function (r) {
      (r.getAttribute("data-mode") === "smooth" ? smoothDemo : pathDemo)(r);
    });
  });
})();
