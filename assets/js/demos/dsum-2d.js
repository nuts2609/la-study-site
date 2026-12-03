/* Direct sums in the plane (§6): two lines U and W through the origin.
   <div class="demo demo-dsum"></div>
   Drag the point b. When the lines differ, b splits uniquely as u + w (a parallelogram).
   When they coincide, the sum is only a line: splits are either impossible or not unique. */
(function () {
  "use strict";
  var LA = window.LA;
  var VIEW = 5;

  function build(root) {
    var title = "Splitting a vector along two lines";
    var help = "Drag the point b. Turn the two lines with the sliders. When the lines are different, b splits into a U-piece plus a W-piece in exactly one way. Set the angles equal to see the split break down.";
    root.innerHTML = '<p class="demo-title">' + title + '</p><p class="demo-help">' + help + '</p>' +
      '<canvas aria-label="' + title + '"></canvas><div class="demo-controls">' +
      '<label>angle of U <input type="range" min="0" max="175" step="5" value="20" data-k="al"><span data-o="al"></span></label>' +
      '<label>angle of W <input type="range" min="0" max="175" step="5" value="75" data-k="be"><span data-o="be"></span></label>' +
      '<button type="button" data-k="same">Make W = U</button><button type="button" data-k="reset">Reset</button></div>' +
      '<div class="demo-readout" aria-live="polite"></div>';
    var canvas = root.querySelector("canvas"), out = root.querySelector(".demo-readout");
    function el(k) { return root.querySelector('[data-k="' + k + '"]'); }
    function f2(v) { return LA.fmt(Math.abs(v) < 5e-3 ? 0 : v, 2); }
    var b = [3, 2.5], geo = null, drag = false;

    function draw() {
      var al = +el("al").value, be = +el("be").value;
      root.querySelector('[data-o="al"]').textContent = " " + al + "°";
      root.querySelector('[data-o="be"]').textContent = " " + be + "°";
      var u = [Math.cos(al * Math.PI / 180), Math.sin(al * Math.PI / 180)];
      var w = [Math.cos(be * Math.PI / 180), Math.sin(be * Math.PI / 180)];
      var det = u[0] * w[1] - u[1] * w[0], same = Math.abs(det) < 1e-9;

      var T = LA.theme(), f = LA.fitCanvas(canvas, (canvas.clientWidth || 600) < 520 ? 0.95 : 0.6, 420), ctx = f.ctx;
      ctx.clearRect(0, 0, f.w, f.h); ctx.font = "11px system-ui, sans-serif";
      var sc = Math.min(f.w, f.h) / (2 * VIEW + 1), ox = f.w / 2, oy = f.h / 2;
      geo = { sc: sc, ox: ox, oy: oy };
      function px(p) { return [ox + p[0] * sc, oy - p[1] * sc]; }
      ctx.strokeStyle = T.grid; ctx.lineWidth = 1; ctx.beginPath();
      ctx.moveTo(0, oy); ctx.lineTo(f.w, oy); ctx.moveTo(ox, 0); ctx.lineTo(ox, f.h); ctx.stroke();
      function line(d, col, lab, off) {
        var L = 2 * VIEW, p0 = px([-L * d[0], -L * d[1]]), p1 = px([L * d[0], L * d[1]]);
        ctx.save(); ctx.globalAlpha = 0.4; ctx.strokeStyle = col; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(p0[0], p0[1]); ctx.lineTo(p1[0], p1[1]); ctx.stroke(); ctx.restore();
        var q = px([-4.3 * d[0] - off * d[1], -4.3 * d[1] + off * d[0]]);
        ctx.fillStyle = col; ctx.fillText(lab, q[0] - 4, q[1] + 4);
      }
      line(u, T.accent, "U", 0.45);
      if (!same) line(w, T.accent2, "W", -0.45);
      else { ctx.fillStyle = T.accent2; var q2 = px([-4.3 * u[0] + 0.45 * u[1], -4.3 * u[1] - 0.45 * u[0]]); ctx.fillText("W = U", q2[0] - 10, q2[1] + 4); }

      var B = px(b), O = px([0, 0]), lines = [];
      if (!same) {
        // b = s u + t w  (Cramer's rule)
        var s = (b[0] * w[1] - b[1] * w[0]) / det, t = (u[0] * b[1] - u[1] * b[0]) / det;
        var pu = [s * u[0], s * u[1]], pw = [t * w[0], t * w[1]];
        var PU = px(pu), PW = px(pw);
        ctx.save(); ctx.setLineDash([4, 4]); ctx.strokeStyle = T.muted; ctx.lineWidth = 1;
        ctx.beginPath(); ctx.moveTo(PU[0], PU[1]); ctx.lineTo(B[0], B[1]); ctx.lineTo(PW[0], PW[1]); ctx.stroke(); ctx.restore();
        LA.arrow(ctx, O, PU, T.accent, 3.5); LA.arrow(ctx, O, PW, T.accent2, 3.5);
        ctx.fillStyle = T.accent; ctx.fillText("u", PU[0] + 6, PU[1] + 12);
        ctx.fillStyle = T.accent2; ctx.fillText("w", PW[0] + 6, PW[1] - 6);
        lines = [
          "dim U = 1, dim W = 1, dim(U ∩ W) = 0, so dim(U + W) = 1 + 1 − 0 = 2",
          "U + W is the whole plane and U ∩ W = {0}: the plane is U ⊕ W",
          "b = (" + f2(b[0]) + ", " + f2(b[1]) + ") = u + w with u = (" + f2(pu[0]) + ", " + f2(pu[1]) + ") and w = (" + f2(pw[0]) + ", " + f2(pw[1]) + ")",
          "this is the only split: any other would need a nonzero shared vector"
        ];
      } else {
        var dist = Math.abs(b[0] * u[1] - b[1] * u[0]);
        var onLine = dist < 0.15;
        lines = [
          "dim U = 1, dim W = 1, dim(U ∩ W) = 1, so dim(U + W) = 1 + 1 − 1 = 1",
          "U + W is only the line, and U ∩ W is the whole line: not a direct sum",
          onLine ? "b lies on the line, so it splits in infinitely many ways: (b + z) + (−z) for any z on the line"
                 : "b is off the line (distance " + LA.fmt(dist, 2) + "), so it is not in U + W: no split at all"
        ];
      }
      ctx.fillStyle = T.star; ctx.beginPath(); ctx.arc(B[0], B[1], 7, 0, 2 * Math.PI); ctx.fill();
      ctx.fillStyle = T.fg; ctx.fillText("b", B[0] + 9, B[1] - 8);
      out.textContent = lines.join("\n");
    }
    function pos(e) {
      var r = canvas.getBoundingClientRect();
      return [(e.clientX - r.left - geo.ox) / geo.sc, (geo.oy - (e.clientY - r.top)) / geo.sc];
    }
    function setB(e) {
      var p = pos(e); b = [Math.max(-VIEW, Math.min(VIEW, p[0])), Math.max(-VIEW, Math.min(VIEW, p[1]))]; draw();
    }
    canvas.addEventListener("pointerdown", function (e) {
      if (!geo) return; drag = true;
      try { canvas.setPointerCapture(e.pointerId); } catch (err) { /* capture is optional */ }
      setB(e);
    });
    canvas.addEventListener("pointermove", function (e) { if (drag) setB(e); });
    function end() { drag = false; }
    canvas.addEventListener("pointerup", end); canvas.addEventListener("pointercancel", end);
    canvas.style.touchAction = "none";
    ["al", "be"].forEach(function (k) { el(k).addEventListener("input", draw); });
    el("same").addEventListener("click", function () { el("be").value = el("al").value; draw(); });
    el("reset").addEventListener("click", function () { el("al").value = 20; el("be").value = 75; b = [3, 2.5]; draw(); });
    var rt; window.addEventListener("resize", function () { clearTimeout(rt); rt = setTimeout(draw, 80); });
    LA.onThemeChange(draw);
    draw();
  }

  document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll(".demo-dsum").forEach(build);
  });
})();
