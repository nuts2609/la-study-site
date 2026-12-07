/* What a 2x2 matrix does to the plane (Module 04).
   <div class="demo demo-linmap" data-mode="area"></div>  §3: determinant = signed area factor
   <div class="demo demo-linmap" data-mode="kr"></div>    §2: kernel and range, rank + nullity = 2
   Left: the input plane with the unit square (edges e1, e2). Right: the image under A.
   When A is singular the kernel (inputs sent to 0) and the range (all outputs) are drawn as lines. */
(function () {
  "use strict";
  var LA = window.LA;
  var PRESETS = {
    stretch: { A: [[2, 0], [0, 1.5]], label: "stretch" },
    shear: { A: [[1, 1.5], [0, 1]], label: "shear" },
    flip: { A: [[0, 1], [1, 0]], label: "mirror flip" },
    turn: { A: [[0, -1], [1, 0]], label: "quarter turn" },
    mixed: { A: [[2, -1], [1, 1.5]], label: "turn and stretch" },
    rank1: { A: [[1, 2], [0.5, 1]], label: "rank one (squashes)" },
    zero: { A: [[0, 0], [0, 0]], label: "zero map" }
  };
  var TOL = 1e-9;

  function build(root, mode) {
    var kr = mode === "kr";
    var title = kr ? "Kernel and range of a 2×2 matrix" : "The determinant as an area factor";
    var help = kr
      ? "Left: inputs. Right: outputs. Pick a preset or change the entries. When the matrix squashes the plane, the kernel (red line, left) is every input sent to 0. The range (green line, right) is every output you can reach. Watch rank + nullity stay equal to 2."
      : "The unit square (left) has area 1. The matrix sends it to a parallelogram (right). Its area is |det A|. If the two coloured edges swap their order, the matrix flips the plane and det A is negative. Try the rank-one preset: the square is squashed flat and det A = 0.";
    var c = '<label>preset <select data-k="pre">' + Object.keys(PRESETS).map(function (k) {
      return '<option value="' + k + '">' + PRESETS[k].label + "</option>"; }).join("") + "</select></label>";
    ["a11", "a12", "a21", "a22"].forEach(function (k) {
      c += '<label>' + k.replace("a", "a<sub>").concat("</sub>") + ' <input type="range" min="-3" max="3" step="0.5" data-k="' + k + '"><span data-o="' + k + '"></span></label>';
    });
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
    function reset() { load(kr ? "rank1" : "mixed"); draw(); }
    function f(x) { return LA.fmt(Math.abs(x) < 5e-10 ? 0 : x, 2); }
    function pt(p) { return "(" + f(p[0]) + ", " + f(p[1]) + ")"; }
    function unit(v) { var n = Math.hypot(v[0], v[1]); return [v[0] / n, v[1] / n]; }

    function panel(ctx, x0, y0, w, h, R, T, name) {
      var top = 20, s = Math.min(w, h - top) / (2 * R), cx = x0 + w / 2, cy = y0 + top + (h - top) / 2;
      var to = function (p) { return [cx + p[0] * s, cy - p[1] * s]; };
      ctx.save(); ctx.beginPath(); ctx.rect(x0, y0, w, h); ctx.clip();
      ctx.strokeStyle = T.grid; ctx.lineWidth = 1;
      for (var g = -Math.ceil(2 * R); g <= 2 * R; g++) {
        var a = to([g, -2 * R]), b = to([g, 2 * R]), c2 = to([-2 * R, g]), d = to([2 * R, g]);
        ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); ctx.moveTo(c2[0], c2[1]); ctx.lineTo(d[0], d[1]); ctx.stroke();
      }
      ctx.strokeStyle = T.muted; ctx.beginPath();
      var o = to([0, 0]); ctx.moveTo(x0, o[1]); ctx.lineTo(x0 + w, o[1]); ctx.moveTo(o[0], y0); ctx.lineTo(o[0], y0 + h); ctx.stroke();
      ctx.restore();
      ctx.fillStyle = T.fg; ctx.font = "bold 12px system-ui, sans-serif"; ctx.fillText(name, x0 + 8, y0 + 15);
      to.rect = [x0, y0, w, h];
      return to;
    }
    function line(ctx, to, dir, R, col) {
      var a = to([-3 * R * dir[0], -3 * R * dir[1]]), b = to([3 * R * dir[0], 3 * R * dir[1]]);
      ctx.save(); ctx.beginPath(); ctx.rect.apply(ctx, to.rect); ctx.clip(); ctx.strokeStyle = col; ctx.lineWidth = 3; ctx.globalAlpha = 0.75;
      ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); ctx.stroke(); ctx.restore();
    }
    function quad(ctx, to, P, col) {
      var q = P.map(to);
      ctx.save(); ctx.beginPath(); ctx.rect.apply(ctx, to.rect); ctx.clip(); ctx.fillStyle = col; ctx.globalAlpha = 0.22; ctx.beginPath();
      ctx.moveTo(q[0][0], q[0][1]); for (var i = 1; i < 4; i++) ctx.lineTo(q[i][0], q[i][1]); ctx.closePath(); ctx.fill(); ctx.restore();
    }
    function lab(ctx, p, t, col) { ctx.fillStyle = col; ctx.font = "12px system-ui, sans-serif"; ctx.fillText(t, p[0] + 5, p[1] - 5); }

    function draw() {
      var T = LA.theme(), wide = (canvas.clientWidth || 600) >= 560;
      var fc = LA.fitCanvas(canvas, wide ? 0.48 : 1.9, 720), ctx = fc.ctx;
      ctx.clearRect(0, 0, fc.w, fc.h);
      var A = [[+el("a11").value, +el("a12").value], [+el("a21").value, +el("a22").value]];
      var c1 = [A[0][0], A[1][0]], c2 = [A[0][1], A[1][1]];
      var det = A[0][0] * A[1][1] - A[0][1] * A[1][0];
      var zero = Math.max(Math.abs(A[0][0]), Math.abs(A[0][1]), Math.abs(A[1][0]), Math.abs(A[1][1])) < TOL;
      var rk = zero ? 0 : Math.abs(det) > TOL ? 2 : 1;
      var R = Math.max(1.6, 1.1 * Math.max(Math.hypot(c1[0], c1[1]) + Math.hypot(c2[0], c2[1]), 1.6) / 1.2);
      var pw = wide ? fc.w / 2 : fc.w, ph = wide ? fc.h : fc.h / 2;
      var L = panel(ctx, 0, 0, pw, ph, 1.6, T, "input: unit square");
      var Rt = panel(ctx, wide ? pw : 0, wide ? 0 : ph, pw, ph, R, T, "output: A · square");
      ctx.strokeStyle = T.border; ctx.lineWidth = 1; ctx.beginPath();
      if (wide) { ctx.moveTo(pw, 0); ctx.lineTo(pw, fc.h); } else { ctx.moveTo(0, ph); ctx.lineTo(fc.w, ph); } ctx.stroke();

      var ker = null, rng = null;
      if (rk === 1) {
        var r1 = Math.hypot(A[0][0], A[0][1]) > TOL ? A[0] : A[1];
        ker = unit([-r1[1], r1[0]]);
        rng = unit(Math.hypot(c1[0], c1[1]) > TOL ? c1 : c2);
        line(ctx, L, ker, 1.6, T.bad); lab(ctx, L([1.3 * ker[0], 1.3 * ker[1]]), "kernel", T.bad);
        line(ctx, Rt, rng, R, T.good); lab(ctx, Rt([-0.75 * R * rng[0], -0.75 * R * rng[1]]), "range", T.good);
      }
      quad(ctx, L, [[0, 0], [1, 0], [1, 1], [0, 1]], T.accent);
      quad(ctx, Rt, [[0, 0], c1, [c1[0] + c2[0], c1[1] + c2[1]], c2], det < -TOL ? T.bad : T.accent);
      var o1 = L([0, 0]), o2 = Rt([0, 0]);
      LA.arrow(ctx, o1, L([1, 0]), T.accent, 2.6); lab(ctx, L([1, 0]), "e₁", T.accent);
      LA.arrow(ctx, o1, L([0, 1]), T.accent2, 2.6); lab(ctx, L([0, 1]), "e₂", T.accent2);
      if (Math.hypot(c1[0], c1[1]) > TOL) { LA.arrow(ctx, o2, Rt(c1), T.accent, 2.6); lab(ctx, Rt(c1), "Ae₁", T.accent); }
      if (Math.hypot(c2[0], c2[1]) > TOL) { LA.arrow(ctx, o2, Rt(c2), T.accent2, 2.6); lab(ctx, Rt(c2), "Ae₂", T.accent2); }
      if (rk === 0) { ctx.fillStyle = T.bad; ctx.beginPath(); ctx.arc(o2[0], o2[1], 5, 0, 2 * Math.PI); ctx.fill(); }

      ["a11", "a12", "a21", "a22"].forEach(function (k2) { setO(k2, (+el(k2).value).toFixed(1)); });
      var lines = ["A = [" + f(A[0][0]) + "  " + f(A[0][1]) + " ; " + f(A[1][0]) + "  " + f(A[1][1]) + "]   columns Ae₁ = " + pt(c1) + ", Ae₂ = " + pt(c2),
        "det A = a₁₁a₂₂ − a₁₂a₂₁ = " + f(det) + "   area of the image = |det A| × 1 = " + f(Math.abs(det))];
      lines.push(det > TOL ? "orientation kept (det > 0): no flip"
        : det < -TOL ? "orientation flipped (det < 0): the plane has been mirrored" : "squashed flat (det = 0): A is not invertible");
      lines.push("rank = " + rk + "   nullity = " + (2 - rk) + "   rank + nullity = 2");
      if (rk === 1) lines.push("kernel = all multiples of " + pt(ker) + "   range = all multiples of " + pt(rng));
      else if (rk === 2) lines.push("kernel = {0} only; range = the whole plane; A is invertible");
      else lines.push("kernel = the whole plane; range = {0}");
      out.textContent = lines.join("\n");
    }

    root.querySelectorAll("input").forEach(function (i) { i.addEventListener("input", draw); });
    el("pre").addEventListener("change", function () { load(el("pre").value); draw(); });
    el("reset").addEventListener("click", reset);
    var rt; window.addEventListener("resize", function () { clearTimeout(rt); rt = setTimeout(draw, 80); });
    LA.onThemeChange(draw);
    reset();
  }

  document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll(".demo-linmap").forEach(function (r) { build(r, r.getAttribute("data-mode") || "area"); });
  });
})();
