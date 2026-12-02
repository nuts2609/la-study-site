/* Two-variable constrained least-squares explorer.
   <div class="demo demo-cls" data-mode="eq"></div>      one equality constraint n·x = d (KKT, multiplier)
   <div class="demo demo-cls" data-mode="flat"></div>    equal columns: when is the KKT system singular?
   <div class="demo demo-cls" data-mode="nnls"></div>    x >= 0: KKT, complementary slackness, clipping vs NNLS
     optional data-set="orth" makes the orthogonal-columns data the default (nnls mode)
   The objective is f(x) = ||Ax - b||^2 = (x - c)^T G (x - c) + f_min with G = A^T A and c a minimizer. */
(function () {
  "use strict";
  var LA = window.LA;

  // Same data as the worked examples on the page.
  var DATA = {
    corr: { A: [[1, 0.9], [0.9, 1], [0.6, 0.5], [0.2, 0.4]], b: [1.2, 0.95, 0.75, 0.1], label: "correlated columns (E4.1)" },
    orth: { A: [[1, 1], [1, -1], [1, 1], [1, -1]], b: [1, 3, 2, 2.5], label: "orthogonal columns (E4.3)" },
    flat: { A: [[1, 1], [1, 1], [1, 1]], b: [1, 2, 6], c: [1.5, 1.5], label: "equal columns (E2.3)" }
  };

  function quad(d) {
    var N = LA.normal(d.A, d.b);
    var c = d.c ? d.c.slice() : LA.solve(N.G, N.g);
    var r = LA.matVec(d.A, c).map(function (v, i) { return v - d.b[i]; });
    return { G: N.G, c: c, r0: LA.dot(r, r) };
  }
  function fval(Q, x) {
    var e0 = x[0] - Q.c[0], e1 = x[1] - Q.c[1];
    return Q.G[0][0] * e0 * e0 + 2 * Q.G[0][1] * e0 * e1 + Q.G[1][1] * e1 * e1 + Q.r0;
  }
  function grad(Q, x) {
    var e0 = x[0] - Q.c[0], e1 = x[1] - Q.c[1];
    return [2 * (Q.G[0][0] * e0 + Q.G[0][1] * e1), 2 * (Q.G[0][1] * e0 + Q.G[1][1] * e1)];
  }
  function f2(v, d) { return "(" + LA.fmt(v[0], d == null ? 4 : d) + ", " + LA.fmt(v[1], d == null ? 4 : d) + ")"; }

  // Equal-scale view so that right angles look like right angles.
  function view(f, xr, yr) {
    var pad = 14, s = Math.min((f.w - 2 * pad) / (xr[1] - xr[0]), (f.h - 2 * pad) / (yr[1] - yr[0]));
    var xm = (xr[0] + xr[1]) / 2, ym = (yr[0] + yr[1]) / 2, cx = f.w / 2, cy = f.h / 2;
    return {
      s: s,
      to: function (p) { return [cx + (p[0] - xm) * s, cy - (p[1] - ym) * s]; },
      from: function (q) { return [xm + (q[0] - cx) / s, ym - (q[1] - cy) / s]; },
      xr: [xm - cx / s, xm + cx / s], yr: [ym - cy / s, ym + cy / s]
    };
  }
  function axes(ctx, V, f, T) {
    ctx.lineWidth = 1; ctx.strokeStyle = T.grid; ctx.fillStyle = T.muted; ctx.font = "11px system-ui, sans-serif";
    for (var gx = Math.ceil(V.xr[0]); gx <= V.xr[1]; gx++) {
      var p = V.to([gx, 0]); ctx.beginPath(); ctx.moveTo(p[0], 0); ctx.lineTo(p[0], f.h); ctx.stroke();
    }
    for (var gy = Math.ceil(V.yr[0]); gy <= V.yr[1]; gy++) {
      var q = V.to([0, gy]); ctx.beginPath(); ctx.moveTo(0, q[1]); ctx.lineTo(f.w, q[1]); ctx.stroke();
    }
    ctx.strokeStyle = T.muted; ctx.lineWidth = 1.2;
    var o = V.to([0, 0]);
    ctx.beginPath(); ctx.moveTo(0, o[1]); ctx.lineTo(f.w, o[1]); ctx.moveTo(o[0], 0); ctx.lineTo(o[0], f.h); ctx.stroke();
    ctx.textAlign = "left"; ctx.fillText("x₁", f.w - 18, o[1] - 6); ctx.fillText("x₂", o[0] + 6, 12);
    for (gx = Math.ceil(V.xr[0]); gx <= V.xr[1]; gx++) if (gx) { p = V.to([gx, 0]); ctx.fillText(String(gx), p[0] + 3, o[1] + 13); }
    for (gy = Math.ceil(V.yr[0]); gy <= V.yr[1]; gy++) if (gy) { q = V.to([0, gy]); ctx.fillText(String(gy), o[0] + 4, q[1] - 3); }
  }
  function dot(ctx, p, r, fill, stroke) {
    ctx.beginPath(); ctx.arc(p[0], p[1], r, 0, 2 * Math.PI);
    if (fill) { ctx.fillStyle = fill; ctx.fill(); }
    if (stroke) { ctx.strokeStyle = stroke; ctx.lineWidth = 2; ctx.stroke(); }
  }
  function label(ctx, p, text, color, dx, dy) {
    ctx.font = "12px system-ui, sans-serif"; ctx.fillStyle = color; ctx.textAlign = "left";
    ctx.fillText(text, p[0] + (dx || 8), p[1] + (dy || -8));
  }
  function contours(ctx, Q, V, T) {
    var E = LA.eigSym2(Q.G), span = V.xr[1] - V.xr[0], step = Math.sqrt(E.l1) * span / 18, roots = [];
    for (var k = 1; k <= 40; k++) roots.push(k * step);
    LA.quadContours(ctx, Q.G, Q.c, roots, V.to, T.grid, 1.2);
  }

  function build(root, mode) {
    var key = mode === "flat" ? "flat" : "corr";
    var ranges = { eq: [[-0.6, 2.6], [-1.5, 1.6]], flat: [[-1, 4], [-1.4, 3.4]], nnls: [[-0.6, 2.6], [-1.3, 1.6]] }[mode];
    var title = { eq: "One equality constraint: tangency and the multiplier",
                  flat: "When does the constraint pin down a unique solution?",
                  nnls: "Nonnegativity: KKT conditions and why clipping is not enough" }[mode];
    var help = {
      eq: "Ellipses are level curves of f(x) = ‖Ax − b‖². Turn and shift the constraint line. The optimum is where a level curve just touches the line, so ∇f(x*) is parallel to the line's normal n: ∇f(x*) = −z·n. Drag the hollow circle (the unconstrained minimizer) to change the data.",
      flat: "The two columns of A are equal, so f only depends on x₁ + x₂: its level sets are parallel lines and every point of the valley x₁ + x₂ = 3 is an unconstrained minimizer. Turn the constraint line. Only when it is parallel to the valley does the KKT matrix become singular.",
      nnls: "The shaded quadrant is the feasible set x ≥ 0. Drag the hollow circle x_ls (the unconstrained minimizer) into other quadrants. Compare simply clipping negative entries (square) with the true NNLS solution (filled dot), and watch the multipliers μ = ∇f(x*)."
    }[mode];
    var controls = "";
    if (mode === "eq" || mode === "flat") {
      controls += '<label>normal angle <input type="range" min="0" max="179" step="1" data-k="ang"><span data-o="ang"></span></label>' +
                  '<label>offset d <input type="range" min="-2" max="2" step="0.01" data-k="off"><span data-o="off"></span></label>';
    }
    if (mode === "nnls") {
      controls += '<label>data <select data-k="set"><option value="corr">' + DATA.corr.label + '</option><option value="orth">' + DATA.orth.label + "</option></select></label>";
    }
    controls += '<button type="button" data-k="reset">Reset</button>';
    root.innerHTML = '<p class="demo-title">' + title + '</p><p class="demo-help">' + help + '</p>' +
      '<canvas aria-label="' + title + '"></canvas><div class="demo-controls">' + controls + '</div>' +
      '<div class="demo-readout" aria-live="polite"></div>';

    var canvas = root.querySelector("canvas"), out = root.querySelector(".demo-readout");
    var ang = root.querySelector('[data-k="ang"]'), off = root.querySelector('[data-k="off"]'), sel = root.querySelector('[data-k="set"]');
    var S = {};
    function reset() {
      if (sel) sel.value = (root.getAttribute("data-set") === "orth") ? "orth" : "corr";
      S.Q = quad(DATA[sel ? sel.value : key]);
      if (mode === "eq") { ang.value = 63; off.value = 0.45; }      // roughly x1 + 2 x2 = 1
      if (mode === "flat") { ang.value = 135; off.value = -0.71; }  // roughly x1 - x2 = 1
      draw();
    }
    var V = null, drag = false;

    function draw() {
      var T = LA.theme(), f = LA.fitCanvas(canvas, 0.72, 420), ctx = f.ctx;
      ctx.clearRect(0, 0, f.w, f.h);
      V = view(f, ranges[0], ranges[1]);
      var Q = S.Q, lines = [];
      if (mode === "nnls") {
        var o = V.to([0, 0]);
        ctx.fillStyle = T.accent; ctx.globalAlpha = 0.09; ctx.fillRect(o[0], 0, f.w - o[0], o[1]); ctx.globalAlpha = 1;
      }
      axes(ctx, V, f, T);
      contours(ctx, Q, V, T);
      var cpx = V.to(Q.c);

      if (mode === "eq" || mode === "flat") {
        var phi = +ang.value * Math.PI / 180, d = +off.value, n = [Math.cos(phi), Math.sin(phi)];
        root.querySelector('[data-o="ang"]').textContent = " " + ang.value + "°";
        root.querySelector('[data-o="off"]').textContent = " " + d.toFixed(2);
        var p0 = [d * n[0], d * n[1]], dir = [-n[1], n[0]];
        var la = V.to([p0[0] - 50 * dir[0], p0[1] - 50 * dir[1]]), lb = V.to([p0[0] + 50 * dir[0], p0[1] + 50 * dir[1]]);
        var G = Q.G, Gc = [G[0][0] * Q.c[0] + G[0][1] * Q.c[1], G[0][1] * Q.c[0] + G[1][1] * Q.c[1]];
        var K = [[2 * G[0][0], 2 * G[0][1], n[0]], [2 * G[0][1], 2 * G[1][1], n[1]], [n[0], n[1], 0]];
        var sol = LA.solve(K, [2 * Gc[0], 2 * Gc[1], d]);
        ctx.strokeStyle = sol ? T.accent2 : T.star; ctx.lineWidth = sol ? 2.5 : 5;
        ctx.beginPath(); ctx.moveTo(la[0], la[1]); ctx.lineTo(lb[0], lb[1]); ctx.stroke();
        lines.push("constraint: " + LA.fmt(n[0], 3) + "·x₁ + " + LA.fmt(n[1], 3) + "·x₂ = " + d.toFixed(2) + "   (n is a unit normal)");
        lines.push("unconstrained minimum f = " + LA.fmt(Q.r0, 4) + (mode === "flat" ? " (whole valley x₁ + x₂ = 3)" : " at x_ls = " + f2(Q.c)));
        if (sol) {
          var xs = [sol[0], sol[1]], z = sol[2], gx = grad(Q, xs), xp = V.to(xs);
          var r = Math.sqrt(Math.max(fval(Q, xs) - Q.r0, 0));
          LA.quadContours(ctx, Q.G, Q.c, [r], V.to, T.accent, 2);
          var gl = Math.hypot(gx[0], gx[1]), sc = gl > 1e-9 ? 0.6 / gl : 0;
          LA.arrow(ctx, xp, V.to([xs[0] + sc * gx[0], xs[1] + sc * gx[1]]), T.bad, 2.2);
          LA.arrow(ctx, xp, V.to([xs[0] + 0.45 * n[0], xs[1] + 0.45 * n[1]]), T.muted, 1.6);
          dot(ctx, xp, 6, T.star);
          label(ctx, xp, "x*", T.fg);
          label(ctx, V.to([xs[0] + sc * gx[0], xs[1] + sc * gx[1]]), "∇f", T.bad, 4, 4);
          lines.push("constrained optimum x* = " + f2(xs) + "   f(x*) = " + LA.fmt(fval(Q, xs), 4));
          lines.push("multiplier z = " + LA.fmt(z, 4) + "   check ∇f(x*) + z·n = " + f2([gx[0] + z * n[0], gx[1] + z * n[1]], 6));
          if (mode === "flat") lines.push("KKT matrix invertible: the line crosses the valley once, so x* is unique.");
        } else {
          var fl = fval(Q, p0);
          lines.push("KKT matrix SINGULAR: the line is parallel to the valley. f = " + LA.fmt(fl, 4) +
                     " at every point of the line, so every feasible point is optimal (no unique x*).");
        }
      } else {
        // NNLS: best feasible candidate among the four zero patterns
        var G2 = Q.G, c = Q.c, cand = [];
        if (c[0] >= 0 && c[1] >= 0) cand.push({ x: c.slice(), act: "none" });
        var x1only = c[0] + G2[0][1] * c[1] / G2[0][0];
        if (x1only >= 0) cand.push({ x: [x1only, 0], act: "x₂ = 0" });
        var x2only = c[1] + G2[0][1] * c[0] / G2[1][1];
        if (x2only >= 0) cand.push({ x: [0, x2only], act: "x₁ = 0" });
        cand.push({ x: [0, 0], act: "x₁ = 0 and x₂ = 0" });
        var best = cand[0];
        cand.forEach(function (q) { if (fval(Q, q.x) < fval(Q, best.x) - 1e-15) best = q; });
        var xs2 = best.x, mu = grad(Q, xs2), clip = [Math.max(c[0], 0), Math.max(c[1], 0)];
        var rr = Math.sqrt(Math.max(fval(Q, xs2) - Q.r0, 0));
        LA.quadContours(ctx, Q.G, Q.c, [rr], V.to, T.accent, 2);
        var xp2 = V.to(xs2), ml = Math.hypot(mu[0], mu[1]);
        if (ml > 1e-6) LA.arrow(ctx, xp2, V.to([xs2[0] - 0.5 * mu[0] / ml, xs2[1] - 0.5 * mu[1] / ml]), T.bad, 2.2);
        var cp = V.to(clip);
        ctx.strokeStyle = T.accent2; ctx.lineWidth = 2; ctx.strokeRect(cp[0] - 5, cp[1] - 5, 10, 10);
        label(ctx, cp, "clip", T.accent2, 8, 14);
        dot(ctx, xp2, 6, T.star);
        label(ctx, xp2, "x*", T.fg);
        lines.push("x_ls (unconstrained) = " + f2(c) + "   f = " + LA.fmt(fval(Q, c), 4));
        lines.push("clipped max(x_ls, 0) = " + f2(clip) + "   f = " + LA.fmt(fval(Q, clip), 4) + "   (Euclidean projection)");
        lines.push("NNLS x*              = " + f2(xs2) + "   f = " + LA.fmt(fval(Q, xs2), 4) + "   (projection in the ‖A·‖ metric)");
        lines.push("μ = ∇f(x*) = " + f2(mu) + "   active constraints: " + best.act);
        lines.push("checks: x* ≥ 0 ✓   μ ≥ 0 " + (mu[0] > -1e-9 && mu[1] > -1e-9 ? "✓" : "✗") +
                   "   μ₁x₁ = " + LA.fmt(mu[0] * xs2[0] + 0, 4) + ", μ₂x₂ = " + LA.fmt(mu[1] * xs2[1] + 0, 4));
        if (ml > 1e-6) lines.push("red arrow: steepest descent −∇f(x*) points out of the feasible set, so it is blocked.");
      }
      dot(ctx, cpx, 7, null, T.fg);
      label(ctx, cpx, mode === "flat" ? "drag" : "x_ls", T.muted, 9, 14);
      out.textContent = lines.join("\n");
    }

    function pos(e) { var r = canvas.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; }
    canvas.addEventListener("pointerdown", function (e) {
      if (!V) return;
      var p = pos(e), c = V.to(S.Q.c);
      if (Math.hypot(p[0] - c[0], p[1] - c[1]) < 18) { drag = true; canvas.setPointerCapture(e.pointerId); e.preventDefault(); }
    });
    canvas.addEventListener("pointermove", function (e) {
      if (!drag) return;
      S.Q.c = V.from(pos(e));      // moving the minimizer = changing b (f_min unchanged)
      draw();
    });
    function up() { drag = false; }
    canvas.addEventListener("pointerup", up);
    canvas.addEventListener("pointercancel", up);
    if (ang) ang.addEventListener("input", draw);
    if (off) off.addEventListener("input", draw);
    if (sel) sel.addEventListener("change", function () { S.Q = quad(DATA[sel.value]); draw(); });
    root.querySelector('[data-k="reset"]').addEventListener("click", reset);
    var rt; window.addEventListener("resize", function () { clearTimeout(rt); rt = setTimeout(draw, 80); });
    LA.onThemeChange(draw);
    reset();
  }

  document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll(".demo-cls").forEach(function (r) { build(r, r.getAttribute("data-mode") || "eq"); });
  });
})();
