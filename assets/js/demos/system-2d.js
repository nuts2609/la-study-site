/* Two pictures of a 2x2 system Ax = b (Module 01).
   <div class="demo demo-system2d"></div>
   Left (row picture): each equation is a line; the current guess (x, y) is a dot.
   Right (column picture): x copies of column 1 plus y copies of column 2, drawn tip to tail, aimed at b.
   Both pictures hit the target at the same weights. */
(function () {
  "use strict";
  var LA = window.LA;
  var PRESETS = {
    one: { A: [[4, -3], [2, 5]], b: [7, 23], label: "one solution", start: [1, 1], R: 26 },
    none: { A: [[3, -5], [6, -10]], b: [4, 7], label: "parallel lines (no solution)", start: [1, 0], R: 14 },
    many: { A: [[3, -5], [-9, 15]], b: [4, -12], label: "same line (infinitely many)", start: [0, 0], R: 16 }
  };
  var TOL = 1e-9;

  function build(root) {
    var c = '<label>system <select data-k="pre">' + Object.keys(PRESETS).map(function (k) {
      return '<option value="' + k + '">' + PRESETS[k].label + "</option>"; }).join("") + "</select></label>";
    c += '<label>x <input type="range" min="-5" max="5" step="0.5" data-k="x"><span data-o="x"></span></label>';
    c += '<label>y <input type="range" min="-5" max="5" step="0.5" data-k="y"><span data-o="y"></span></label>';
    c += '<button type="button" data-k="reset">Reset</button>';
    var title = "Row picture and column picture of a 2×2 system";
    root.innerHTML = '<p class="demo-title">' + title + '</p><p class="demo-help">Move the sliders to choose a guess (x, y). Left: the dot is your guess; it solves the system when it sits on both lines. Right: x copies of column 1 (blue) plus y copies of column 2 (orange), placed tip to tail. The guess solves the system when the arrows end exactly at b. Try x = 4, y = 3 for the first system.</p>' +
      '<canvas aria-label="' + title + '"></canvas><div class="demo-controls">' + c + '</div>' +
      '<div class="demo-readout" aria-live="polite"></div>';
    var canvas = root.querySelector("canvas"), out = root.querySelector(".demo-readout");
    var cur = "one", colR = 10;
    function el(k) { return root.querySelector('[data-k="' + k + '"]'); }
    function setO(k, t) { var o = root.querySelector('[data-o="' + k + '"]'); if (o) o.textContent = " " + t; }
    function f(v) {
      var r = Math.round(v * 100) / 100; if (Math.abs(r) < 5e-10) r = 0;
      var t = Number.isInteger(r) ? String(r) : r.toFixed(Math.round(r * 10) === r * 10 ? 1 : 2);
      return t.replace("-", "−");
    }
    function eq(a, b) {
      var s1 = (a[0] === 1 ? "" : a[0] === -1 ? "−" : f(a[0])) + "x";
      var s2 = (a[1] < 0 ? " − " : " + ") + (Math.abs(a[1]) === 1 ? "" : f(Math.abs(a[1]))) + "y";
      return s1 + s2 + " = " + f(b);
    }
    function pt(p) { return "(" + f(p[0]) + ", " + f(p[1]) + ")"; }
    function load(k) {
      var P = PRESETS[k]; cur = k; el("pre").value = k;
      el("x").value = P.start[0]; el("y").value = P.start[1];
      colR = P.R;
    }

    function panel(ctx, x0, y0, w, h, R, T, name, step) {
      var top = 20, s = Math.min(w, h - top) / (2 * R), cx = x0 + w / 2, cy = y0 + top + (h - top) / 2;
      var to = function (p) { return [cx + p[0] * s, cy - p[1] * s]; };
      ctx.save(); ctx.beginPath(); ctx.rect(x0, y0, w, h); ctx.clip();
      ctx.strokeStyle = T.grid; ctx.lineWidth = 1;
      var G = Math.ceil(2 * R / step) * step;
      for (var g = -G; g <= G; g += step) {
        var a = to([g, -2 * R]), b = to([g, 2 * R]), c2 = to([-2 * R, g]), d = to([2 * R, g]);
        ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); ctx.moveTo(c2[0], c2[1]); ctx.lineTo(d[0], d[1]); ctx.stroke();
      }
      ctx.strokeStyle = T.muted; ctx.beginPath();
      var o = to([0, 0]); ctx.moveTo(x0, o[1]); ctx.lineTo(x0 + w, o[1]); ctx.moveTo(o[0], y0); ctx.lineTo(o[0], y0 + h); ctx.stroke();
      ctx.restore();
      ctx.fillStyle = T.fg; ctx.font = "bold 12px system-ui, sans-serif"; ctx.fillText(name, x0 + 8, y0 + 15);
      to.rect = [x0, y0 + top, w, h - top];
      return to;
    }
    function eqLine(ctx, to, a, b, R, col, dash) {
      /* the line a[0] x + a[1] y = b, drawn across the panel */
      var n = Math.hypot(a[0], a[1]); if (n < TOL) return;
      var p0 = [a[0] * b / (n * n), a[1] * b / (n * n)], d = [-a[1] / n, a[0] / n];
      var p = to([p0[0] - 4 * R * d[0], p0[1] - 4 * R * d[1]]), q = to([p0[0] + 4 * R * d[0], p0[1] + 4 * R * d[1]]);
      ctx.save(); ctx.beginPath(); ctx.rect.apply(ctx, to.rect); ctx.clip();
      ctx.strokeStyle = col; ctx.lineWidth = 2.6; if (dash) ctx.setLineDash([9, 7]);
      ctx.beginPath(); ctx.moveTo(p[0], p[1]); ctx.lineTo(q[0], q[1]); ctx.stroke(); ctx.restore();
    }
    function clipArrow(ctx, to, p, q, col, w) {
      ctx.save(); ctx.beginPath(); ctx.rect.apply(ctx, to.rect); ctx.clip();
      if (Math.hypot(q[0] - p[0], q[1] - p[1]) > 1e-6) LA.arrow(ctx, to(p), to(q), col, w);
      ctx.restore();
    }
    function lab(ctx, p, t, col) { ctx.fillStyle = col; ctx.font = "12px system-ui, sans-serif"; ctx.fillText(t, p[0] + 6, p[1] - 6); }
    function dot(ctx, p, r, col) { ctx.fillStyle = col; ctx.beginPath(); ctx.arc(p[0], p[1], r, 0, 2 * Math.PI); ctx.fill(); }

    function draw() {
      var T = LA.theme(), wide = (canvas.clientWidth || 600) >= 560;
      var fc = LA.fitCanvas(canvas, wide ? 0.5 : 1.9, 720), ctx = fc.ctx;
      ctx.clearRect(0, 0, fc.w, fc.h);
      var P = PRESETS[cur], A = P.A, b = P.b;
      var x = +el("x").value, y = +el("y").value;
      var a1 = [A[0][0], A[1][0]], a2 = [A[0][1], A[1][1]];
      var Ax = [A[0][0] * x + A[0][1] * y, A[1][0] * x + A[1][1] * y];
      var hit = Math.abs(Ax[0] - b[0]) < 1e-9 && Math.abs(Ax[1] - b[1]) < 1e-9;
      var pw = wide ? fc.w / 2 : fc.w, ph = wide ? fc.h : fc.h / 2, rowR = 7;

      var L = panel(ctx, 0, 0, pw, ph, rowR, T, "row picture: two lines", 1);
      var Rt = panel(ctx, wide ? pw : 0, wide ? 0 : ph, pw, ph, colR, T, "column picture: x·a₁ + y·a₂", colR > 12 ? 5 : 2);
      ctx.strokeStyle = T.border; ctx.lineWidth = 1; ctx.beginPath();
      if (wide) { ctx.moveTo(pw, 0); ctx.lineTo(pw, fc.h); } else { ctx.moveTo(0, ph); ctx.lineTo(fc.w, ph); } ctx.stroke();

      /* row picture */
      eqLine(ctx, L, A[0], b[0], rowR, T.accent, false);
      eqLine(ctx, L, A[1], b[1], rowR, T.accent2, cur === "many");
      var g = L([x, y]);
      dot(ctx, g, 6, hit ? T.good : T.fg);
      lab(ctx, g, "(" + f(x) + ", " + f(y) + ")", hit ? T.good : T.fg);
      ctx.font = "12px system-ui, sans-serif";
      ctx.fillStyle = T.accent; ctx.fillText("equation 1", 8, (wide ? fc.h : ph) - 26);
      ctx.fillStyle = T.accent2; ctx.fillText("equation 2" + (cur === "many" ? " (same line)" : ""), 8, (wide ? fc.h : ph) - 10);

      /* column picture */
      var o = [0, 0], m = [x * a1[0], x * a1[1]];
      var bp = Rt(b); dot(ctx, bp, 6, T.bad); lab(ctx, bp, "b = " + pt(b), T.bad);
      clipArrow(ctx, Rt, o, a1, T.muted, 1.4); clipArrow(ctx, Rt, o, a2, T.muted, 1.4);
      clipArrow(ctx, Rt, o, m, T.accent, 3);
      clipArrow(ctx, Rt, m, Ax, T.accent2, 3);
      var q1 = Rt(a1), q2 = Rt(a2);
      lab(ctx, [q1[0] + 4, q1[1] + 18], "a₁", T.fg); lab(ctx, [q2[0] - 22, q2[1]], "a₂", T.fg);
      dot(ctx, Rt(Ax), 4.5, hit ? T.good : T.fg);

      setO("x", f(x)); setO("y", f(y));
      var lines = [
        "equation 1: " + eq(A[0], b[0]) + "    equation 2: " + eq(A[1], b[1]),
        "columns a₁ = " + pt(a1) + ", a₂ = " + pt(a2),
        "your guess (x, y) = (" + f(x) + ", " + f(y) + ") gives Ax = " + f(x) + "·a₁ + " + f(y) + "·a₂ = " + pt(Ax) + "   target b = " + pt(b),
        hit ? "✓ both pictures agree: the dot is on both lines, and the arrows end at b"
            : "gap b − Ax = " + pt([b[0] - Ax[0], b[1] - Ax[1]]) + "   (not a solution yet)"
      ];
      if (cur === "none") lines.push("a₁ and a₂ point along one line, and b is off it: no weights reach b, and the lines never meet");
      if (cur === "many") lines.push("a₁, a₂ and b all lie on one line: many weight pairs reach b, e.g. (3, 1) and (−2, −2)");
      out.textContent = lines.join("\n");
    }

    root.querySelectorAll("input").forEach(function (i) { i.addEventListener("input", draw); });
    el("pre").addEventListener("change", function () { load(el("pre").value); draw(); });
    el("reset").addEventListener("click", function () { load(cur); draw(); });
    var rt; window.addEventListener("resize", function () { clearTimeout(rt); rt = setTimeout(draw, 80); });
    LA.onThemeChange(draw);
    load("one"); draw();
  }

  document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll(".demo-system2d").forEach(build);
  });
})();
