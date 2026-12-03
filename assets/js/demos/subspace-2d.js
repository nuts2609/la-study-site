/* Subspace tester in the plane (§3).
   <div class="demo demo-subsp"></div>
   Choose a set S. Drag u and v (they snap onto S when S is a curve or a grid).
   The demo shows u + v and c·u and reports whether each stays in S. */
(function () {
  "use strict";
  var LA = window.LA;
  var VIEW = 5, TOL = 1e-6;

  var SETS = {
    line: { label: "line y = 2x (through 0)", has: function (p) { return Math.abs(p[1] - 2 * p[0]) < TOL; },
      snap: function (p) { var t = (p[0] + 2 * p[1]) / 5; return [t, 2 * t]; }, ex: null },
    shifted: { label: "line y = 2x + 1 (shifted)", has: function (p) { return Math.abs(p[1] - 2 * p[0] - 1) < TOL; },
      snap: function (p) { var t = (p[0] + 2 * (p[1] - 1)) / 5; return [t, 2 * t + 1]; }, ex: [[0, 1], [1, 3], 2] },
    glued: { label: "two lines y = x or y = −x (glued)", has: function (p) { return Math.abs(Math.abs(p[1]) - Math.abs(p[0])) < TOL; },
      snap: function (p) { var a = (p[0] + p[1]) / 2, b = (p[0] - p[1]) / 2; return Math.abs(p[0] - p[1]) < Math.abs(p[0] + p[1]) ? [a, a] : [b, -b]; }, ex: [[1, 1], [2, -2], 1] },
    quadrant: { label: "first quadrant x ≥ 0, y ≥ 0 (one-sided)", has: function (p) { return p[0] >= -TOL && p[1] >= -TOL; }, snap: null, ex: [[2, 1], [1, 3], -1] },
    disk: { label: "disk of radius 2 (bounded)", has: function (p) { return p[0] * p[0] + p[1] * p[1] <= 4 + TOL; }, snap: null, ex: [[1.2, 1.6], [0, -1], 2] },
    parabola: { label: "parabola y = x²/2 (curved)", has: function (p) { return Math.abs(p[1] - p[0] * p[0] / 2) < TOL; },
      snap: function (p) { return [p[0], p[0] * p[0] / 2]; }, ex: [[2, 2], [-2, 2], 2] },
    lattice: { label: "integer points (separated)", has: function (p) { return Math.abs(p[0] - Math.round(p[0])) < TOL && Math.abs(p[1] - Math.round(p[1])) < TOL; },
      snap: function (p) { return [Math.round(p[0]), Math.round(p[1])]; }, ex: [[1, 2], [-1, 1], 0.5] }
  };
  var ORDER = ["line", "shifted", "glued", "quadrant", "disk", "parabola", "lattice"];
  var START = { line: [[1, 2], [-1.5, -3]], shifted: [[0, 1], [-1, -1]], glued: [[2, 2], [1, 1]], quadrant: [[1, 2], [3, 1]],
    disk: [[1, 1], [-0.5, 0.5]], parabola: [[1, 0.5], [-1, 0.5]], lattice: [[1, 1], [2, -1]] };

  function build(root) {
    var title = "Subspace tester: try to break the set";
    var help = "Pick a set. Drag u and v; on curves and grids they snap onto the set. The demo adds them and scales u by c, and says whether the results stay in the set. Look for a pair, or a scalar, that breaks it.";
    var opts = ORDER.map(function (k) { return '<option value="' + k + '">' + SETS[k].label + '</option>'; }).join("");
    root.innerHTML = '<p class="demo-title">' + title + '</p><p class="demo-help">' + help + '</p>' +
      '<canvas aria-label="' + title + '"></canvas><div class="demo-controls">' +
      '<label>set <select data-k="set">' + opts + '</select></label>' +
      '<label>scalar c <input type="range" min="-3" max="3" step="0.5" value="2" data-k="c"><span data-o="c"></span></label>' +
      '<button type="button" data-k="ex">Show a counterexample</button><button type="button" data-k="reset">Reset</button></div>' +
      '<div class="demo-readout" aria-live="polite"></div>';
    var canvas = root.querySelector("canvas"), out = root.querySelector(".demo-readout");
    function el(k) { return root.querySelector('[data-k="' + k + '"]'); }
    var S = SETS.line, key = "line", u, v, geo = null, drag = null;

    function place(p) {
      p = [Math.max(-VIEW, Math.min(VIEW, p[0])), Math.max(-VIEW, Math.min(VIEW, p[1]))];
      return S.snap ? S.snap(p) : p;
    }
    function load(k) { key = k; S = SETS[k]; u = place(START[k][0]); v = place(START[k][1]); }
    function f2(x) { return LA.fmt(Math.abs(x) < 5e-3 ? 0 : x, 2); }
    function pt(p) { return "(" + f2(p[0]) + ", " + f2(p[1]) + ")"; }

    function drawSet(ctx, T, px, f) {
      ctx.save(); ctx.strokeStyle = T.accent; ctx.fillStyle = T.accent; ctx.lineWidth = 2.5;
      function seg(a, b) { var A = px(a), B = px(b); ctx.beginPath(); ctx.moveTo(A[0], A[1]); ctx.lineTo(B[0], B[1]); ctx.stroke(); }
      var L = 2 * VIEW;
      if (key === "line") seg([-L, -2 * L], [L, 2 * L]);
      else if (key === "shifted") seg([-L, -2 * L + 1], [L, 2 * L + 1]);
      else if (key === "glued") { seg([-L, -L], [L, L]); seg([-L, L], [L, -L]); }
      else if (key === "quadrant") { ctx.globalAlpha = 0.18; var o = px([0, 0]); ctx.fillRect(o[0], 0, f.w - o[0], o[1]); }
      else if (key === "disk") { ctx.globalAlpha = 0.18; var c = px([0, 0]); ctx.beginPath(); ctx.arc(c[0], c[1], 2 * geo.sc, 0, 2 * Math.PI); ctx.fill(); }
      else if (key === "parabola") { ctx.beginPath(); for (var x = -VIEW; x <= VIEW + 1e-9; x += 0.05) { var q = px([x, x * x / 2]); if (x === -VIEW) ctx.moveTo(q[0], q[1]); else ctx.lineTo(q[0], q[1]); } ctx.stroke(); }
      else if (key === "lattice") { for (var i = -VIEW; i <= VIEW; i++) for (var j = -VIEW; j <= VIEW; j++) { var g = px([i, j]); ctx.beginPath(); ctx.arc(g[0], g[1], 2.2, 0, 2 * Math.PI); ctx.fill(); } }
      ctx.restore();
    }

    function draw() {
      var c = +el("c").value;
      root.querySelector('[data-o="c"]').textContent = " " + c;
      var T = LA.theme(), f = LA.fitCanvas(canvas, (canvas.clientWidth || 600) < 520 ? 0.95 : 0.6, 420), ctx = f.ctx;
      ctx.clearRect(0, 0, f.w, f.h); ctx.font = "11px system-ui, sans-serif";
      var sc = Math.min(f.w, f.h) / (2 * VIEW + 1), ox = f.w / 2, oy = f.h / 2;
      geo = { sc: sc, ox: ox, oy: oy };
      function px(p) { return [ox + p[0] * sc, oy - p[1] * sc]; }
      ctx.strokeStyle = T.grid; ctx.lineWidth = 1; ctx.beginPath();
      ctx.moveTo(0, oy); ctx.lineTo(f.w, oy); ctx.moveTo(ox, 0); ctx.lineTo(ox, f.h); ctx.stroke();
      drawSet(ctx, T, px, f);

      var s = [u[0] + v[0], u[1] + v[1]], m = [c * u[0], c * u[1]];
      var inU = S.has(u), inV = S.has(v), inS = S.has(s), inM = S.has(m), in0 = S.has([0, 0]);
      var O = px([0, 0]);
      ctx.save(); ctx.setLineDash([4, 4]); ctx.strokeStyle = T.muted; ctx.lineWidth = 1;
      var U = px(u), Vp = px(v), Sp = px(s), Mp = px(m);
      ctx.beginPath(); ctx.moveTo(U[0], U[1]); ctx.lineTo(Sp[0], Sp[1]); ctx.lineTo(Vp[0], Vp[1]); ctx.stroke(); ctx.restore();
      LA.arrow(ctx, O, Sp, inS ? T.good : T.bad, 2.5);
      LA.arrow(ctx, O, Mp, inM ? T.good : T.bad, 2.5);
      function dot(P, col, r, lab, dx, dy) { ctx.fillStyle = col; ctx.beginPath(); ctx.arc(P[0], P[1], r, 0, 2 * Math.PI); ctx.fill(); ctx.fillStyle = T.fg; ctx.fillText(lab, P[0] + dx, P[1] + dy); }
      dot(Sp, inS ? T.good : T.bad, 5, "u + v", 8, -6);
      dot(Mp, inM ? T.good : T.bad, 5, "c·u", 8, 14);
      dot(U, T.star, 7, "u", 9, -8);
      dot(Vp, T.star, 7, "v", 9, -8);
      ctx.strokeStyle = in0 ? T.good : T.bad; ctx.lineWidth = 2; ctx.beginPath(); ctx.arc(O[0], O[1], 6, 0, 2 * Math.PI); ctx.stroke();

      function yn(b) { return b ? "yes" : "NO"; }
      var msgs = [];
      if (!in0) msgs.push("0 is not in the set: the zero check fails.");
      if (inU && inV && !inS) msgs.push("Counterexample: u and v are in the set, but u + v is not. Not closed under addition.");
      if (inU && !inM) msgs.push("Counterexample: u is in the set, but c·u is not. Not closed under scaling.");
      if (!msgs.length) {
        if (!(inU && inV)) msgs.push("Move u and v into the set first: a counterexample must start from members.");
        else if (key === "line") msgs.push("No failure: this set is a subspace, so no choice of u, v, c can break it.");
        else msgs.push("No failure with these choices. This set is not a subspace: try other vectors or another c.");
      }
      var verdict = msgs.join("\n");
      out.textContent = [
        "0 in set: " + yn(in0) + "   u = " + pt(u) + " in set: " + yn(inU) + "   v = " + pt(v) + " in set: " + yn(inV),
        "u + v = " + pt(s) + " in set: " + yn(inS) + "   c·u = " + pt(m) + " (c = " + c + ") in set: " + yn(inM),
        verdict
      ].join("\n");
    }
    function pos(e) {
      var r = canvas.getBoundingClientRect();
      return [(e.clientX - r.left - geo.ox) / geo.sc, (geo.oy - (e.clientY - r.top)) / geo.sc];
    }
    canvas.addEventListener("pointerdown", function (e) {
      if (!geo) return;
      var p = pos(e), du = Math.hypot(p[0] - u[0], p[1] - u[1]), dv = Math.hypot(p[0] - v[0], p[1] - v[1]);
      drag = du <= dv ? "u" : "v";
      try { canvas.setPointerCapture(e.pointerId); } catch (err) { /* capture is optional */ }
      if (drag === "u") u = place(p); else v = place(p);
      draw();
    });
    canvas.addEventListener("pointermove", function (e) {
      if (!drag) return; var p = pos(e);
      if (drag === "u") u = place(p); else v = place(p);
      draw();
    });
    function end() { drag = null; }
    canvas.addEventListener("pointerup", end); canvas.addEventListener("pointercancel", end);
    canvas.style.touchAction = "none";
    el("set").addEventListener("change", function () { load(el("set").value); draw(); });
    el("c").addEventListener("input", draw);
    el("ex").addEventListener("click", function () {
      var ex = S.ex;
      if (!ex) { out.textContent += "\nThere is no counterexample: the line through 0 is a subspace."; return; }
      u = ex[0].slice(); v = ex[1].slice(); el("c").value = ex[2]; draw();
    });
    el("reset").addEventListener("click", function () { el("set").value = "line"; el("c").value = 2; load("line"); draw(); });
    var rt; window.addEventListener("resize", function () { clearTimeout(rt); rt = setTimeout(draw, 80); });
    LA.onThemeChange(draw);
    load("line");
    draw();
  }

  document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll(".demo-subsp").forEach(build);
  });
})();
