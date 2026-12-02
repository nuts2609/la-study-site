/* SVD of a 2x2 matrix as geometry: the unit circle (left) is mapped by A to an ellipse (right).
   <div class="demo demo-svd2" data-mode="geom"></div>  edit the four entries of A
   <div class="demo demo-svd2" data-mode="orth"></div>  A has orthogonal columns a1, a2
   Right singular vectors v_i (left panel) are sent to sigma_i u_i (right panel). */
(function () {
  "use strict";
  var LA = window.LA;
  var PRESETS = {
    e11: { A: [[4, 0], [3, -5]], label: "E1.1" },
    e14: { A: [[1, 2], [2, -2]], label: "E1.4 (symmetric, indefinite)" },
    rank1: { A: [[2, 1], [4, 2]], label: "rank one" },
    rot: { A: [[0, -3], [3, 0]], label: "3 × rotation (equal σ's)" }
  };

  function svd2(A) {
    var G = [[A[0][0] * A[0][0] + A[1][0] * A[1][0], A[0][0] * A[0][1] + A[1][0] * A[1][1]],
             [0, A[0][1] * A[0][1] + A[1][1] * A[1][1]]];
    G[1][0] = G[0][1];
    var E = LA.eigSym2(G), s1 = Math.sqrt(Math.max(E.l1, 0)), s2 = Math.sqrt(Math.max(E.l2, 0));
    var v1 = E.v1, v2 = E.v2;
    var Av1 = [A[0][0] * v1[0] + A[0][1] * v1[1], A[1][0] * v1[0] + A[1][1] * v1[1]];
    var u1 = s1 > 1e-12 ? [Av1[0] / s1, Av1[1] / s1] : [1, 0];
    if (u1[0] < 0 || (Math.abs(u1[0]) < 1e-12 && u1[1] < 0)) { u1 = [-u1[0], -u1[1]]; v1 = [-v1[0], -v1[1]]; }
    var Av2 = [A[0][0] * v2[0] + A[0][1] * v2[1], A[1][0] * v2[0] + A[1][1] * v2[1]];
    var u2 = s2 > 1e-9 * Math.max(s1, 1) ? [Av2[0] / s2, Av2[1] / s2] : [-u1[1], u1[0]];
    return { s1: s1, s2: s2, u1: u1, u2: u2, v1: v1, v2: v2 };
  }
  function v2s(v) { return "(" + LA.fmt(v[0], 3) + ", " + LA.fmt(v[1], 3) + ")"; }

  function build(root, mode) {
    var orth = mode === "orth";
    var title = orth ? "Orthogonal columns: the SVD can be read off" : "The SVD as geometry: circle → ellipse";
    var help = orth
      ? "A = [a₁ a₂] with a₁ ⟂ a₂. Turn the pair and change their lengths. The singular values are the column lengths, sorted; u₁, u₂ point along the columns. When ‖a₂‖ > ‖a₁‖ the columns swap places, and V becomes a permutation."
      : "Left: the unit circle, with the right singular vectors v₁, v₂ and a test vector x. Right: its image under A, an ellipse with semi-axes σ₁u₁ and σ₂u₂. Change the entries of A or pick a preset; turn x to see Av₁ = σ₁u₁ and Av₂ = σ₂u₂ as special cases of x ↦ Ax.";
    var c = "";
    if (orth) {
      c += '<label>angle <input type="range" min="0" max="179" step="1" data-k="th"><span data-o="th"></span></label>' +
           '<label>‖a₁‖ <input type="range" min="0.5" max="4" step="0.1" data-k="l1"><span data-o="l1"></span></label>' +
           '<label>‖a₂‖ <input type="range" min="0.5" max="4" step="0.1" data-k="l2"><span data-o="l2"></span></label>';
    } else {
      c += '<label>preset <select data-k="pre">' + Object.keys(PRESETS).map(function (k) {
        return '<option value="' + k + '">' + PRESETS[k].label + "</option>"; }).join("") + "</select></label>";
      ["a11", "a12", "a21", "a22"].forEach(function (k) {
        c += '<label>' + k.replace("a", "a<sub>").concat("</sub>") + ' <input type="range" min="-6" max="6" step="0.5" data-k="' + k + '"><span data-o="' + k + '"></span></label>';
      });
    }
    c += '<label>x angle <input type="range" min="0" max="359" step="1" data-k="xa"><span data-o="xa"></span></label>';
    c += '<button type="button" data-k="reset">Reset</button>';
    root.innerHTML = '<p class="demo-title">' + title + '</p><p class="demo-help">' + help + '</p>' +
      '<canvas aria-label="' + title + '"></canvas><div class="demo-controls">' + c + '</div>' +
      '<div class="demo-readout" aria-live="polite"></div>';
    var canvas = root.querySelector("canvas"), out = root.querySelector(".demo-readout");
    function el(k) { return root.querySelector('[data-k="' + k + '"]'); }
    function setO(k, t) { var o = root.querySelector('[data-o="' + k + '"]'); if (o) o.textContent = " " + t; }

    function matrix() {
      if (orth) {
        var th = +el("th").value * Math.PI / 180, l1 = +el("l1").value, l2 = +el("l2").value;
        var cth = Math.cos(th), sth = Math.sin(th);
        return [[l1 * cth, -l2 * sth], [l1 * sth, l2 * cth]];
      }
      return [[+el("a11").value, +el("a12").value], [+el("a21").value, +el("a22").value]];
    }
    function reset() {
      if (orth) { el("th").value = 25; el("l1").value = 1.5; el("l2").value = 3; }
      else { load("e11"); }
      el("xa").value = 60;
      draw();
    }
    function load(k) {
      var A = PRESETS[k].A;
      el("pre").value = k;
      el("a11").value = A[0][0]; el("a12").value = A[0][1]; el("a21").value = A[1][0]; el("a22").value = A[1][1];
    }

    function panel(ctx, x0, y0, w, h, R, T) {
      var s = Math.min(w, h) / (2 * R), cx = x0 + w / 2, cy = y0 + h / 2;
      var to = function (p) { return [cx + p[0] * s, cy - p[1] * s]; };
      ctx.save(); ctx.beginPath(); ctx.rect(x0, y0, w, h); ctx.clip();
      ctx.strokeStyle = T.grid; ctx.lineWidth = 1;
      var step = R > 4 ? 2 : 1;
      for (var g = -Math.floor(R / step) * step; g <= R; g += step) {
        var a = to([g, -R * 2]), b = to([g, R * 2]), c2 = to([-R * 2, g]), d = to([R * 2, g]);
        ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); ctx.moveTo(c2[0], c2[1]); ctx.lineTo(d[0], d[1]); ctx.stroke();
      }
      ctx.strokeStyle = T.muted; ctx.beginPath();
      var o = to([0, 0]); ctx.moveTo(x0, o[1]); ctx.lineTo(x0 + w, o[1]); ctx.moveTo(o[0], y0); ctx.lineTo(o[0], y0 + h); ctx.stroke();
      ctx.restore();
      return to;
    }
    function lab(ctx, p, t, col) { ctx.fillStyle = col; ctx.font = "12px system-ui, sans-serif"; ctx.fillText(t, p[0] + 5, p[1] - 5); }

    function draw() {
      var T = LA.theme(), wide = (canvas.clientWidth || 600) >= 560;
      var f = LA.fitCanvas(canvas, wide ? 0.5 : 1.7, wide ? 380 : 680), ctx = f.ctx;
      ctx.clearRect(0, 0, f.w, f.h);
      var A = matrix(), S = svd2(A), xa = +el("xa").value * Math.PI / 180, x = [Math.cos(xa), Math.sin(xa)];
      var Ax = [A[0][0] * x[0] + A[0][1] * x[1], A[1][0] * x[0] + A[1][1] * x[1]];
      var pw = wide ? f.w / 2 : f.w, ph = wide ? f.h : f.h / 2;
      var L = panel(ctx, 0, 0, pw, ph, 1.6, T);
      var R = Math.max(1.6, 1.15 * S.s1);
      var Rt = panel(ctx, wide ? pw : 0, wide ? 0 : ph, pw, ph, R, T);
      ctx.strokeStyle = T.border; ctx.lineWidth = 1;
      ctx.beginPath(); if (wide) { ctx.moveTo(pw, 0); ctx.lineTo(pw, f.h); } else { ctx.moveTo(0, ph); ctx.lineTo(f.w, ph); } ctx.stroke();
      ctx.fillStyle = T.muted; ctx.font = "12px system-ui, sans-serif";
      ctx.fillText("input: unit circle", 8, 16); ctx.fillText("output: A · (circle)", (wide ? pw : 0) + 8, (wide ? 0 : ph) + 16);
      // circle and ellipse
      ctx.strokeStyle = T.fg; ctx.lineWidth = 1.6; ctx.beginPath();
      for (var k = 0; k <= 120; k++) { var t = 2 * Math.PI * k / 120, p = L([Math.cos(t), Math.sin(t)]); if (k) ctx.lineTo(p[0], p[1]); else ctx.moveTo(p[0], p[1]); }
      ctx.stroke();
      ctx.beginPath();
      for (k = 0; k <= 120; k++) {
        t = 2 * Math.PI * k / 120;
        var q = Rt([A[0][0] * Math.cos(t) + A[0][1] * Math.sin(t), A[1][0] * Math.cos(t) + A[1][1] * Math.sin(t)]);
        if (k) ctx.lineTo(q[0], q[1]); else ctx.moveTo(q[0], q[1]);
      }
      ctx.stroke();
      var o1 = L([0, 0]), o2 = Rt([0, 0]);
      LA.arrow(ctx, o1, L(S.v1), T.accent, 2.4); lab(ctx, L(S.v1), "v₁", T.accent);
      LA.arrow(ctx, o1, L(S.v2), T.accent2, 2.4); lab(ctx, L(S.v2), "v₂", T.accent2);
      LA.arrow(ctx, o1, L(x), T.muted, 1.6); lab(ctx, L(x), "x", T.muted);
      var p1 = [S.s1 * S.u1[0], S.s1 * S.u1[1]], p2 = [S.s2 * S.u2[0], S.s2 * S.u2[1]];
      LA.arrow(ctx, o2, Rt(p1), T.accent, 2.4); lab(ctx, Rt(p1), "σ₁u₁", T.accent);
      if (S.s2 > 1e-6) { LA.arrow(ctx, o2, Rt(p2), T.accent2, 2.4); lab(ctx, Rt(p2), "σ₂u₂", T.accent2); }
      LA.arrow(ctx, o2, Rt(Ax), T.muted, 1.6); lab(ctx, Rt(Ax), "Ax", T.muted);
      if (orth) {
        var cols = [[A[0][0], A[1][0]], [A[0][1], A[1][1]]];
        ctx.setLineDash([4, 4]); ctx.strokeStyle = T.star; ctx.lineWidth = 1.4;
        cols.forEach(function (cv, i) { var e = Rt(cv); ctx.beginPath(); ctx.moveTo(o2[0], o2[1]); ctx.lineTo(e[0], e[1]); ctx.stroke(); lab(ctx, e, "a" + (i ? "₂" : "₁"), T.star); });
        ctx.setLineDash([]);
        setO("th", el("th").value + "°"); setO("l1", (+el("l1").value).toFixed(1)); setO("l2", (+el("l2").value).toFixed(1));
      } else {
        ["a11", "a12", "a21", "a22"].forEach(function (k2) { setO(k2, (+el(k2).value).toFixed(1)); });
      }
      setO("xa", el("xa").value + "°");
      var det = A[0][0] * A[1][1] - A[0][1] * A[1][0];
      var lines = ["A = [" + LA.fmt(A[0][0], 2) + "  " + LA.fmt(A[0][1], 2) + " ; " + LA.fmt(A[1][0], 2) + "  " + LA.fmt(A[1][1], 2) + "]",
        "σ₁ = " + LA.fmt(S.s1, 4) + "   σ₂ = " + LA.fmt(S.s2, 4) + "   (σ₁² + σ₂² = " + LA.fmt(S.s1 * S.s1 + S.s2 * S.s2, 3) + " = sum of squared entries)",
        "v₁ = " + v2s(S.v1) + "  v₂ = " + v2s(S.v2) + "   u₁ = " + v2s(S.u1) + "  u₂ = " + v2s(S.u2),
        "|det A| = " + LA.fmt(Math.abs(det), 3) + " = σ₁σ₂ = " + LA.fmt(S.s1 * S.s2, 3) + "   (area of ellipse = π σ₁σ₂)"];
      if (orth) {
        var n1 = +el("l1").value, n2 = +el("l2").value;
        lines.push(n1 >= n2 ? "‖a₁‖ ≥ ‖a₂‖: u₁ = a₁/‖a₁‖, u₂ = a₂/‖a₂‖, V = I"
                            : "‖a₂‖ > ‖a₁‖: u₁ = a₂/‖a₂‖, u₂ = a₁/‖a₁‖, V = [e₂ e₁] (columns swapped)");
      } else if (S.s2 < 1e-9 * Math.max(S.s1, 1)) {
        lines.push("rank 1: the ellipse collapses to a segment; σ₂ = 0 and v₂ spans the null space.");
      } else if (Math.abs(S.s1 - S.s2) < 1e-9) {
        lines.push("σ₁ = σ₂: the image is a circle, so ANY orthonormal pair can serve as v₁, v₂ (the SVD is not unique).");
      } else {
        lines.push("condition number σ₁/σ₂ = " + LA.fmt(S.s1 / S.s2, 3));
      }
      out.textContent = lines.join("\n");
    }

    root.querySelectorAll("input").forEach(function (i) { i.addEventListener("input", draw); });
    if (!orth) el("pre").addEventListener("change", function () { load(el("pre").value); draw(); });
    el("reset").addEventListener("click", reset);
    var rt; window.addEventListener("resize", function () { clearTimeout(rt); rt = setTimeout(draw, 80); });
    LA.onThemeChange(draw);
    reset();
  }

  document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll(".demo-svd2").forEach(function (r) { build(r, r.getAttribute("data-mode") || "geom"); });
  });
})();
