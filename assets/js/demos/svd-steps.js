/* Turn, stretch, turn: A = U Σ Vᵀ applied one factor at a time (Module 09 §0).
   <div class="demo demo-svdsteps"></div>
   Four panels: the unit circle, then after Vᵀ, after Σ Vᵀ, and after U Σ Vᵀ = A.
   The arrows v₁ (accent), v₂ (accent-2) and a test vector x are followed through every step.
   V is always chosen as a pure turn, so the sign of a pair (vᵢ, uᵢ) may differ from the worked examples. */
(function () {
  "use strict";
  var LA = window.LA;
  var PRESETS = {
    e03: { A: [[2, -2], [5, 5]], label: "E0.3: turn 45°, stretch, turn 90°" },
    e01: { A: [[-2, 0], [0, 5]], label: "E0.1: a diagonal matrix" },
    e02: { A: [[10, 3], [3, 2]], label: "E0.2: symmetric" },
    shear: { A: [[1, 0], [2, 1]], label: "E0.4: shear" },
    turn: { A: [[0, -1], [1, 0]], label: "E0.4: quarter turn" }
  };

  function mm(X, Y) {
    return [[X[0][0] * Y[0][0] + X[0][1] * Y[1][0], X[0][0] * Y[0][1] + X[0][1] * Y[1][1]],
            [X[1][0] * Y[0][0] + X[1][1] * Y[1][0], X[1][0] * Y[0][1] + X[1][1] * Y[1][1]]];
  }
  function mv(M, x) { return [M[0][0] * x[0] + M[0][1] * x[1], M[1][0] * x[0] + M[1][1] * x[1]]; }
  function snap(x) { return Math.abs(x) < 5e-10 ? 0 : x; }

  // SVD of a 2x2 with V a rotation (det V = +1).
  function svd2(A) {
    var G = [[A[0][0] * A[0][0] + A[1][0] * A[1][0], A[0][0] * A[0][1] + A[1][0] * A[1][1]], [0, 0]];
    G[1][0] = G[0][1]; G[1][1] = A[0][1] * A[0][1] + A[1][1] * A[1][1];
    var E = LA.eigSym2(G), s1 = Math.sqrt(Math.max(E.l1, 0)), s2 = Math.sqrt(Math.max(E.l2, 0));
    var v1 = E.v1, v2 = E.v2;                       // v2 = v1 turned by +90°, so V is a turn
    var Av1 = mv(A, v1), Av2 = mv(A, v2);
    var u1 = s1 > 1e-12 ? [Av1[0] / s1, Av1[1] / s1] : [1, 0];
    var flip = A[0][0] * A[1][1] - A[0][1] * A[1][0] < 0;
    var u2 = s2 > 1e-9 * Math.max(s1, 1) ? [Av2[0] / s2, Av2[1] / s2] : (flip ? [u1[1], -u1[0]] : [-u1[1], u1[0]]);
    return { s1: s1, s2: s2, u1: u1, u2: u2, v1: v1, v2: v2 };
  }
  function ang(v) { var a = Math.atan2(v[1], v[0]) * 180 / Math.PI; a = Math.round(a * 10) / 10; if (a <= -180) a += 360; return a; }
  function f(x, d) { return LA.fmt(snap(x), d == null ? 2 : d); }
  function pt(p) { return "(" + f(p[0]) + ", " + f(p[1]) + ")"; }

  function build(root) {
    var title = "Turn, stretch, turn: A = UΣVᵀ one step at a time";
    var help = "Read the panels in order 1 → 2 → 3 → 4. Panel 1 is the unit circle with the two special input directions v₁, v₂ and a test vector x. " +
      "Vᵀ turns the picture so v₁, v₂ lie on the axes. Σ stretches the axes by σ₁ and σ₂. U turns (or flips) the result into place. " +
      "Panel 4 is exactly what A does. Pick a preset or change the entries. " +
      "The demo always picks V as a pure turn, so a pair (vᵢ, uᵢ) may have the opposite sign from a worked example. Both are correct.";
    var c = '<label>preset <select data-k="pre">' + Object.keys(PRESETS).map(function (k) {
      return '<option value="' + k + '">' + PRESETS[k].label + "</option>"; }).join("") + "</select></label>";
    ["a11", "a12", "a21", "a22"].forEach(function (k) {
      c += '<label>' + k.replace("a", "a<sub>").concat("</sub>") + ' <input type="range" min="-10" max="10" step="0.5" data-k="' + k + '"><span data-o="' + k + '"></span></label>';
    });
    c += '<label>x angle <input type="range" min="0" max="359" step="1" data-k="xa"><span data-o="xa"></span></label>';
    c += '<button type="button" data-k="reset">Reset</button>';
    root.innerHTML = '<p class="demo-title">' + title + '</p><p class="demo-help">' + help + '</p>' +
      '<canvas aria-label="' + title + '"></canvas><div class="demo-controls">' + c + '</div>' +
      '<div class="demo-readout" aria-live="polite"></div>';
    var canvas = root.querySelector("canvas"), out = root.querySelector(".demo-readout");
    function el(k) { return root.querySelector('[data-k="' + k + '"]'); }
    function setO(k, t) { var o = root.querySelector('[data-o="' + k + '"]'); if (o) o.textContent = " " + t; }
    function load(k) {
      var A = PRESETS[k].A; el("pre").value = k;
      el("a11").value = A[0][0]; el("a12").value = A[0][1]; el("a21").value = A[1][0]; el("a22").value = A[1][1];
    }
    function reset() { load("e03"); el("xa").value = 0; draw(); }

    function panel(ctx, x0, y0, w, h, R, T, name) {
      var top = 22, s = Math.min(w, h - top) / (2 * R), cx = x0 + w / 2, cy = y0 + top + (h - top) / 2;
      var to = function (p) { return [cx + p[0] * s, cy - p[1] * s]; };
      ctx.save(); ctx.beginPath(); ctx.rect(x0, y0, w, h); ctx.clip();
      ctx.strokeStyle = T.grid; ctx.lineWidth = 1;
      var step = R > 8 ? 4 : R > 4 ? 2 : 1;
      for (var g = -Math.ceil(2 * R / step) * step; g <= 2 * R; g += step) {
        var a = to([g, -R * 2]), b = to([g, R * 2]), c2 = to([-R * 2, g]), d = to([R * 2, g]);
        ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); ctx.moveTo(c2[0], c2[1]); ctx.lineTo(d[0], d[1]); ctx.stroke();
      }
      ctx.strokeStyle = T.muted; ctx.beginPath();
      var o = to([0, 0]); ctx.moveTo(x0, o[1]); ctx.lineTo(x0 + w, o[1]); ctx.moveTo(o[0], y0); ctx.lineTo(o[0], y0 + h); ctx.stroke();
      ctx.fillStyle = T.fg; ctx.font = "bold 12px system-ui, sans-serif"; ctx.fillText(name, x0 + 8, y0 + 16);
      ctx.fillStyle = T.muted; ctx.font = "11px system-ui, sans-serif"; ctx.fillText("grid step " + step, x0 + 8, y0 + h - 8);
      ctx.restore();
      return to;
    }
    function lab(ctx, p, t, col) { ctx.fillStyle = col; ctx.font = "12px system-ui, sans-serif"; ctx.fillText(t, p[0] + 5, p[1] - 5); }

    function draw() {
      var T = LA.theme(), wide = (canvas.clientWidth || 600) >= 560;
      var fc = LA.fitCanvas(canvas, wide ? 0.72 : 1.05, 620), ctx = fc.ctx;
      ctx.clearRect(0, 0, fc.w, fc.h);
      var A = [[+el("a11").value, +el("a12").value], [+el("a21").value, +el("a22").value]];
      var S = svd2(A), xa = +el("xa").value * Math.PI / 180, x = [Math.cos(xa), Math.sin(xa)];
      var V = [[S.v1[0], S.v2[0]], [S.v1[1], S.v2[1]]], Vt = [[V[0][0], V[1][0]], [V[0][1], V[1][1]]];
      var Sg = [[S.s1, 0], [0, S.s2]], U = [[S.u1[0], S.u2[0]], [S.u1[1], S.u2[1]]];
      var M = [[[1, 0], [0, 1]], Vt, mm(Sg, Vt), mm(U, mm(Sg, Vt))];
      var names = ["1 · input: unit circle", "2 · after Vᵀ (turn)", "3 · after Σ (stretch)", "4 · after U (turn) = A"];
      var pw = fc.w / 2, ph = fc.h / 2, Rbig = Math.max(1.5, 1.2 * S.s1);
      for (var k = 0; k < 4; k++) {
        var x0 = (k % 2) * pw, y0 = Math.floor(k / 2) * ph, R = k < 2 ? 1.5 : Rbig;
        var to = panel(ctx, x0, y0, pw, ph, R, T, names[k]), Mk = M[k], o = to([0, 0]);
        ctx.strokeStyle = T.fg; ctx.lineWidth = 1.6; ctx.beginPath();
        for (var j = 0; j <= 120; j++) {
          var t = 2 * Math.PI * j / 120, p = to(mv(Mk, [Math.cos(t), Math.sin(t)]));
          if (j) ctx.lineTo(p[0], p[1]); else ctx.moveTo(p[0], p[1]);
        }
        ctx.stroke();
        var a1 = mv(Mk, S.v1), a2 = mv(Mk, S.v2), ax = mv(Mk, x);
        var n1 = ["v₁", "e₁", "σ₁e₁", "σ₁u₁"][k], n2 = ["v₂", "e₂", "σ₂e₂", "σ₂u₂"][k], nx = ["x", "Vᵀx", "ΣVᵀx", "Ax"][k];
        LA.arrow(ctx, o, to(ax), T.muted, 1.6); lab(ctx, to(ax), nx, T.muted);
        LA.arrow(ctx, o, to(a1), T.accent, 2.6); lab(ctx, to(a1), n1, T.accent);
        if (Math.hypot(a2[0], a2[1]) > 1e-6) { LA.arrow(ctx, o, to(a2), T.accent2, 2.6); lab(ctx, to(a2), n2, T.accent2); }
      }
      ctx.strokeStyle = T.border; ctx.lineWidth = 1; ctx.beginPath();
      ctx.moveTo(pw, 0); ctx.lineTo(pw, fc.h); ctx.moveTo(0, ph); ctx.lineTo(fc.w, ph); ctx.stroke();

      ["a11", "a12", "a21", "a22"].forEach(function (k2) { setO(k2, (+el(k2).value).toFixed(1)); });
      setO("xa", el("xa").value + "°");
      var det = A[0][0] * A[1][1] - A[0][1] * A[1][0], tr = A[0][0] + A[1][1], disc = tr * tr / 4 - det;
      var eig = disc < -1e-12 ? "none (no direction keeps its line)"
        : f(tr / 2 + Math.sqrt(Math.max(disc, 0)), 3) + " and " + f(tr / 2 - Math.sqrt(Math.max(disc, 0)), 3);
      var Ustep = S.s1 < 1e-12 ? "U: not needed (A = 0)"
        : det < -1e-12 ? "U: a mirror flip, then a turn (det A < 0, so a flip is needed)" : "U: turn by " + f(ang(S.u1), 1) + "° (it sends e₁ to u₁)";
      out.textContent = [
        "A = [" + f(A[0][0]) + "  " + f(A[0][1]) + " ; " + f(A[1][0]) + "  " + f(A[1][1]) + "]",
        "Vᵀ: turn by " + f(-ang(S.v1), 1) + "° (it sends v₁ = " + pt(S.v1) + " to e₁)",
        "Σ: stretch the first axis by σ₁ = " + f(S.s1, 4) + " and the second by σ₂ = " + f(S.s2, 4),
        Ustep + "   u₁ = " + pt(S.u1) + "  u₂ = " + pt(S.u2),
        "x = " + pt(x) + " → Vᵀx = " + pt(mv(Vt, x)) + " → ΣVᵀx = " + pt(mv(M[2], x)) + " → Ax = " + pt(mv(A, x)),
        "eigenvalues of A: " + eig + "   singular values: " + f(S.s1, 3) + " and " + f(S.s2, 3)
      ].join("\n");
    }

    root.querySelectorAll("input").forEach(function (i) { i.addEventListener("input", draw); });
    el("pre").addEventListener("change", function () { load(el("pre").value); draw(); });
    el("reset").addEventListener("click", reset);
    var rt; window.addEventListener("resize", function () { clearTimeout(rt); rt = setTimeout(draw, 80); });
    LA.onThemeChange(draw);
    reset();
  }

  document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll(".demo-svdsteps").forEach(build);
  });
})();
