/* Weights on the simplex {w >= 0, w1 + w2 + w3 = 1}, drawn as a triangle.
   <div class="demo demo-simplex" data-mode="kkt"></div>  budget-only vs budget + no-short solutions
   <div class="demo demo-simplex" data-mode="pgd"></div>  projected gradient iterations
   Objective f(w) = ||F w - g||^2. Points outside the triangle satisfy the budget but have a negative weight. */
(function () {
  "use strict";
  var LA = window.LA;
  var S3 = Math.sqrt(3);

  // Same data as the worked examples (E5.1 blend; twin assets used in §5).
  var R = [[1.2, 1.3, -0.4], [-0.5, -0.6, 0.9], [2.1, 2.0, 0.3], [0.4, 0.6, -0.2], [-1.1, -1.0, 0.8], [0.9, 0.7, 0.4]];
  var mean = [0, 1, 2].map(function (j) { return R.reduce(function (s, r) { return s + r[j]; }, 0) / R.length; });
  var Rc = R.map(function (r) { return r.map(function (v, j) { return (v - mean[j]) / Math.sqrt(R.length); }); });
  var SETS = {
    blend: { F: [[1.3, 2.0, 0.3], [0.7, 5.0, 0.1], [6.6, 2.0, 6.3], [1.0, 0.9, 0.7]], g: [1.6, 2.4, 5.0, 1.2],
             names: ["oats", "nuts", "dried fruit"], label: "blend (E5.1)", fname: "misfit ‖Fw − g‖²" },
    twins: { F: Rc, g: [0, 0, 0, 0, 0, 0], names: ["asset 1", "asset 2 (twin)", "asset 3"],
             label: "twin assets: minimum variance", fname: "variance" }
  };

  function setup(D) {
    var Q = LA.normal(D.F, D.g), m = D.F.length;
    var gg = LA.dot(D.g, D.g);
    var f = function (w) { var r = LA.matVec(D.F, w).map(function (v, i) { return v - D.g[i]; }); return LA.dot(r, r); };
    var grad = function (w) { var Qw = LA.matVec(Q.G, w); return Qw.map(function (v, i) { return 2 * (v - Q.g[i]); }); };
    // 2-D picture: w(u) = e1 + B u with u the point in the plane of the triangle
    var B = [[-1, -1 / S3], [1, -1 / S3], [0, 2 / S3]];
    var A2 = D.F.map(function (row) { return [0, 1].map(function (k) { return row[0] * B[0][k] + row[1] * B[1][k] + row[2] * B[2][k]; }); });
    var b2 = D.g.map(function (v, i) { return v - D.F[i][0]; });
    var N2 = LA.normal(A2, b2), c2 = LA.solve(N2.G, N2.g);
    var wb = wOf(c2);
    // exact budget + no-short optimum: best feasible support (at most 7 candidates)
    var best = null;
    for (var mask = 1; mask < 8; mask++) {
      var idx = [0, 1, 2].filter(function (i) { return mask & (1 << i); }), k = idx.length;
      var K = [], rhs = [];
      idx.forEach(function (i, a) {
        K.push(idx.map(function (j) { return 2 * Q.G[i][j]; }).concat([1])); rhs.push(2 * Q.g[i]);
      });
      K.push(new Array(k).fill(1).concat([0])); rhs.push(1);
      var s = LA.solve(K, rhs);
      if (!s) continue;
      var w = [0, 0, 0]; idx.forEach(function (i, a) { w[i] = s[a]; });
      if (w.some(function (v) { return v < -1e-12; })) continue;
      w = w.map(function (v) { return Math.max(v, 0); });
      if (!best || f(w) < best.f) best = { w: w, f: f(w), nu: s[k] };
    }
    return { D: D, Q: Q, f: f, grad: grad, G2: N2.G, c2: c2, wb: wb, fb: f(wb), ws: best.w, fs: best.f,
             L: 2 * LA.lambdaMax(Q.G), m: m, gg: gg };
  }
  function wOf(u) { var w3 = 2 * u[1] / S3, w2 = u[0] - u[1] / S3; return [1 - w2 - w3, w2, w3]; }
  function uOf(w) { return [w[1] + 0.5 * w[2], w[2] * S3 / 2]; }
  function f3(w) { return "(" + w.map(function (v) { return LA.fmt(v + 0, 4); }).join(", ") + ")"; }

  function view(f, pts) {
    var xs = pts.map(function (p) { return p[0]; }), ys = pts.map(function (p) { return p[1]; });
    var xr = [Math.min.apply(null, xs) - 0.25, Math.max.apply(null, xs) + 0.25];
    var yr = [Math.min.apply(null, ys) - 0.2, Math.max.apply(null, ys) + 0.2];
    var pad = 10, s = Math.min((f.w - 2 * pad) / (xr[1] - xr[0]), (f.h - 2 * pad) / (yr[1] - yr[0]));
    var xm = (xr[0] + xr[1]) / 2, ym = (yr[0] + yr[1]) / 2;
    return {
      s: s,
      to: function (p) { return [f.w / 2 + (p[0] - xm) * s, f.h / 2 - (p[1] - ym) * s]; },
      from: function (q) { return [xm + (q[0] - f.w / 2) / s, ym - (q[1] - f.h / 2) / s]; }
    };
  }

  function build(root, mode) {
    var pgd = mode === "pgd";
    var title = pgd ? "Projected gradient on the simplex" : "Budget only vs budget + no negative weights";
    var help = pgd
      ? "Each step moves downhill, w − t∇f(w), then projects back onto the triangle. Click inside the picture to choose a starting point. Try step sizes above 2/L to see the method fail."
      : "Every point of the plane satisfies w₁ + w₂ + w₃ = 1; the triangle is where all weights are also ≥ 0. Ellipses are level curves of the objective. The hollow circle is the budget-only optimum, the filled dot the optimum with w ≥ 0.";
    var c = '<label>data <select data-k="set"><option value="blend">' + SETS.blend.label + '</option><option value="twins">' + SETS.twins.label + "</option></select></label>";
    if (pgd) {
      c += '<label>step t·L <input type="range" min="0.1" max="4" step="0.1" value="1" data-k="t"><span data-o="t"></span></label>' +
           '<button type="button" data-k="step">Step</button><button type="button" data-k="run">Run 20</button>';
    }
    c += '<button type="button" data-k="reset">Reset</button>';
    root.innerHTML = '<p class="demo-title">' + title + '</p><p class="demo-help">' + help + '</p>' +
      '<canvas aria-label="' + title + '"></canvas><div class="demo-controls">' + c + '</div>' +
      '<div class="demo-readout" aria-live="polite"></div>';
    var canvas = root.querySelector("canvas"), out = root.querySelector(".demo-readout");
    var sel = root.querySelector('[data-k="set"]'), tl = root.querySelector('[data-k="t"]');
    var P, path, V;

    function restart(w0) { path = [w0 || LA.projSimplex(P.wb)]; }
    function load() { P = setup(SETS[sel.value]); restart(); draw(); }
    function step(n) {
      var t = (tl ? +tl.value : 1) / P.L;
      for (var i = 0; i < n; i++) {
        var w = path[path.length - 1], g = P.grad(w);
        var nw = LA.projSimplex(w.map(function (v, j) { return v - t * g[j]; }));
        if (!nw.every(isFinite) || path.length > 400) break;
        path.push(nw);
      }
      draw();
    }

    function draw() {
      var T = LA.theme(), f = LA.fitCanvas(canvas, 0.7, 420), ctx = f.ctx;
      ctx.clearRect(0, 0, f.w, f.h);
      var Vt = [[0, 0], [1, 0], [0.5, S3 / 2]], cb = uOf(P.wb);
      V = view(f, Vt.concat([cb]));
      // feasible triangle
      ctx.beginPath(); Vt.forEach(function (p, i) { var q = V.to(p); if (i) ctx.lineTo(q[0], q[1]); else ctx.moveTo(q[0], q[1]); });
      ctx.closePath(); ctx.fillStyle = T.accent; ctx.globalAlpha = 0.1; ctx.fill(); ctx.globalAlpha = 1;
      ctx.strokeStyle = T.muted; ctx.lineWidth = 1.5; ctx.stroke();
      // level curves of f restricted to the budget plane
      var E = LA.eigSym2(P.G2), roots = [];
      for (var k = 1; k <= 40; k++) roots.push(k * Math.sqrt(E.l1) * 0.12);
      LA.quadContours(ctx, P.G2, P.c2, roots, V.to, T.grid, 1.2);
      var us = uOf(P.ws), rs = Math.sqrt(Math.max(P.fs - P.fb, 0));
      LA.quadContours(ctx, P.G2, P.c2, [rs], V.to, T.accent, 2);
      // labels at the corners
      ctx.font = "12px system-ui, sans-serif"; ctx.fillStyle = T.fg;
      var nm = P.D.names;
      var a = V.to(Vt[0]), b = V.to(Vt[1]), t3 = V.to(Vt[2]);
      ctx.textAlign = "right"; ctx.fillText(nm[0], a[0] - 4, a[1] + 14);
      ctx.textAlign = "left"; ctx.fillText(nm[1], b[0] + 4, b[1] + 14);
      ctx.textAlign = "center"; ctx.fillText(nm[2], t3[0], t3[1] - 8);
      // points
      var pb = V.to(cb);
      ctx.beginPath(); ctx.arc(pb[0], pb[1], 7, 0, 2 * Math.PI); ctx.strokeStyle = T.fg; ctx.lineWidth = 2; ctx.stroke();
      ctx.fillStyle = T.muted; ctx.textAlign = "left"; ctx.fillText("budget only", pb[0] + 9, pb[1] + 14);
      if (pgd && path.length) {
        ctx.strokeStyle = T.bad; ctx.lineWidth = 1.8; ctx.beginPath();
        path.forEach(function (w, i) { var q = V.to(uOf(w)); if (i) ctx.lineTo(q[0], q[1]); else ctx.moveTo(q[0], q[1]); });
        ctx.stroke();
        path.forEach(function (w) { var q = V.to(uOf(w)); ctx.fillStyle = T.bad; ctx.beginPath(); ctx.arc(q[0], q[1], 3, 0, 2 * Math.PI); ctx.fill(); });
      }
      var ps = V.to(us);
      ctx.fillStyle = T.star; ctx.beginPath(); ctx.arc(ps[0], ps[1], 6, 0, 2 * Math.PI); ctx.fill();
      ctx.fillStyle = T.fg; ctx.fillText("w*", ps[0] + 8, ps[1] - 8);

      var lines = [];
      var act = P.ws.map(function (v, i) { return v <= 1e-12 ? "w" + (i + 1) + " = 0" : null; }).filter(Boolean);
      lines.push("budget only:  w = " + f3(P.wb) + "   " + P.D.fname + " = " + LA.fmt(P.fb, 4));
      lines.push("with w ≥ 0:   w* = " + f3(P.ws) + "   " + P.D.fname + " = " + LA.fmt(P.fs, 4) +
                 "   active: " + (act.length ? act.join(", ") : "none"));
      var g = P.grad(P.ws);
      lines.push("∇f(w*) = " + f3(g) + "  (equal on the support, larger where w = 0)");
      if (pgd) {
        var w = path[path.length - 1], fv = P.f(w);
        root.querySelector('[data-o="t"]').textContent = " " + (+tl.value).toFixed(1) + "  (t = " + LA.fmt(+tl.value / P.L, 4) + ", L = " + LA.fmt(P.L, 3) + ")";
        lines.push("iteration k = " + (path.length - 1) + ":  w = " + f3(w) + "   f = " + LA.fmt(fv, 6) +
                   "   f − f* = " + LA.fmt(fv - P.fs, 3));
        if (path.length > 2 && P.f(path[path.length - 1]) > P.f(path[path.length - 2]) + 1e-12)
          lines.push("f went UP on the last step: the step size is too large.");
      }
      out.textContent = lines.join("\n");
    }

    if (pgd) {
      canvas.addEventListener("pointerdown", function (e) {
        var r = canvas.getBoundingClientRect(), u = V.from([e.clientX - r.left, e.clientY - r.top]);
        restart(LA.projSimplex(wOf(u))); draw();
      });
      root.querySelector('[data-k="step"]').addEventListener("click", function () { step(1); });
      root.querySelector('[data-k="run"]').addEventListener("click", function () { step(20); });
      tl.addEventListener("input", function () { restart(path[0]); draw(); });
    }
    sel.addEventListener("change", load);
    root.querySelector('[data-k="reset"]').addEventListener("click", function () { sel.value = "blend"; if (tl) tl.value = 1; load(); });
    var rt; window.addEventListener("resize", function () { clearTimeout(rt); rt = setTimeout(draw, 80); });
    LA.onThemeChange(draw);
    load();
  }

  document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll(".demo-simplex").forEach(function (r) { build(r, r.getAttribute("data-mode") || "kkt"); });
  });
})();
