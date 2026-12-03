/* Orthogonal vs oblique projection onto a line in the plane (§3, E3.3).
   <div class="demo demo-proj2d"></div>
   Drag the point b. Choose the line's angle, and the direction the "light" comes from.
   Straight light (perpendicular to the line) gives the orthogonal projection: the closest point. */
(function () {
  "use strict";
  var LA = window.LA;
  var VIEW = 5;

  function build(root) {
    var title = "Shadows on a line: straight or slanted";
    var help = "Drag the point b. The shadow is cast along the light direction. Set the light to 90° from the line for the orthogonal projection, and compare the residual lengths. The matrix P of the current shadow is shown below.";
    root.innerHTML = '<p class="demo-title">' + title + '</p><p class="demo-help">' + help + '</p>' +
      '<canvas aria-label="' + title + '"></canvas><div class="demo-controls">' +
      '<label>line angle <input type="range" min="0" max="175" step="5" value="0" data-k="th"><span data-o="th"></span></label>' +
      '<label>light angle from the line <input type="range" min="20" max="160" step="5" value="135" data-k="ph"><span data-o="ph"></span></label>' +
      '<button type="button" data-k="straight">Straight light (90°)</button><button type="button" data-k="reset">Reset</button></div>' +
      '<div class="demo-readout" aria-live="polite"></div>';
    var canvas = root.querySelector("canvas"), out = root.querySelector(".demo-readout");
    function el(k) { return root.querySelector('[data-k="' + k + '"]'); }
    var b = [2, 3], geo = null, drag = false;

    function draw() {
      var th = +el("th").value * Math.PI / 180, ph = +el("ph").value * Math.PI / 180;
      root.querySelector('[data-o="th"]').textContent = " " + el("th").value + "°";
      root.querySelector('[data-o="ph"]').textContent = " " + el("ph").value + "°";
      var a = [Math.cos(th), Math.sin(th)], d = [Math.cos(th + ph), Math.sin(th + ph)];
      // oblique projection onto span{a} along d: P = a c^T with c^T a = 1, c^T d = 0
      var c = [d[1], -d[0]], s = c[0] * a[0] + c[1] * a[1];
      c = [c[0] / s, c[1] / s];
      var P = [[a[0] * c[0], a[0] * c[1]], [a[1] * c[0], a[1] * c[1]]];
      P = P.map(function (row) { return row.map(function (v) { return Math.abs(v) < 1e-12 ? 0 : v; }); });
      var pb = LA.matVec(P, b), po = LA.dot(a, b), pO = [po * a[0], po * a[1]];
      var r = [b[0] - pb[0], b[1] - pb[1]], rO = [b[0] - pO[0], b[1] - pO[1]];

      var T = LA.theme(), f = LA.fitCanvas(canvas, (canvas.clientWidth || 600) < 520 ? 0.95 : 0.6, 420), ctx = f.ctx;
      ctx.clearRect(0, 0, f.w, f.h); ctx.font = "11px system-ui, sans-serif";
      var sc = Math.min(f.w, f.h) / (2 * VIEW + 1), ox = f.w / 2, oy = f.h / 2;
      geo = { sc: sc, ox: ox, oy: oy };
      function px(p) { return [ox + p[0] * sc, oy - p[1] * sc]; }
      ctx.strokeStyle = T.grid; ctx.lineWidth = 1; ctx.beginPath();
      ctx.moveTo(0, oy); ctx.lineTo(f.w, oy); ctx.moveTo(ox, 0); ctx.lineTo(ox, f.h); ctx.stroke();
      // the line W
      var L = 2 * VIEW, e0 = px([-L * a[0], -L * a[1]]), e1 = px([L * a[0], L * a[1]]);
      ctx.strokeStyle = T.accent; ctx.lineWidth = 2.5; ctx.beginPath(); ctx.moveTo(e0[0], e0[1]); ctx.lineTo(e1[0], e1[1]); ctx.stroke();
      ctx.fillStyle = T.accent; var lab = px([-4.2 * a[0] - 0.45 * a[1], -4.2 * a[1] + 0.45 * a[0]]); ctx.fillText("W", lab[0] - 4, lab[1] + 4);
      // orthogonal projection (dashed, faint)
      var B = px(b), PO = px(pO), PB = px(pb);
      ctx.save(); ctx.setLineDash([4, 4]); ctx.strokeStyle = T.good; ctx.lineWidth = 1.5;
      ctx.beginPath(); ctx.moveTo(B[0], B[1]); ctx.lineTo(PO[0], PO[1]); ctx.stroke(); ctx.restore();
      ctx.fillStyle = T.good; ctx.beginPath(); ctx.arc(PO[0], PO[1], 4, 0, 2 * Math.PI); ctx.fill();
      // right-angle mark at the orthogonal foot
      var nn = Math.hypot(rO[0], rO[1]);
      if (nn > 0.2) {
        var u = [rO[0] / nn * 0.3, rO[1] / nn * 0.3], v = [a[0] * 0.3, a[1] * 0.3];
        var m1 = px([pO[0] + u[0], pO[1] + u[1]]), m2 = px([pO[0] + u[0] + v[0], pO[1] + u[1] + v[1]]), m3 = px([pO[0] + v[0], pO[1] + v[1]]);
        ctx.strokeStyle = T.good; ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(m1[0], m1[1]); ctx.lineTo(m2[0], m2[1]); ctx.lineTo(m3[0], m3[1]); ctx.stroke();
      }
      // current shadow
      LA.arrow(ctx, B, PB, T.bad, 2);
      ctx.fillStyle = T.bad; ctx.beginPath(); ctx.arc(PB[0], PB[1], 5, 0, 2 * Math.PI); ctx.fill();
      ctx.fillText("Pb", PB[0] + 7, PB[1] + 14);
      // b
      ctx.fillStyle = T.star; ctx.beginPath(); ctx.arc(B[0], B[1], 7, 0, 2 * Math.PI); ctx.fill();
      ctx.fillStyle = T.fg; ctx.fillText("b", B[0] + 9, B[1] - 8);

      var sym = Math.abs(P[0][1] - P[1][0]) < 1e-9;
      var P2 = [[P[0][0] * P[0][0] + P[0][1] * P[1][0], P[0][0] * P[0][1] + P[0][1] * P[1][1]], [P[1][0] * P[0][0] + P[1][1] * P[1][0], P[1][0] * P[0][1] + P[1][1] * P[1][1]]];
      var idem = Math.abs(P2[0][0] - P[0][0]) + Math.abs(P2[0][1] - P[0][1]) + Math.abs(P2[1][0] - P[1][0]) + Math.abs(P2[1][1] - P[1][1]) < 1e-9;
      var cosr = Math.hypot(r[0], r[1]) > 1e-9 ? (r[0] * a[0] + r[1] * a[1]) / Math.hypot(r[0], r[1]) : 0;
      out.textContent = [
        "b = (" + LA.fmt(b[0], 2) + ", " + LA.fmt(b[1], 2) + ")   P = [[" + LA.fmt(P[0][0], 3) + ", " + LA.fmt(P[0][1], 3) + "], [" + LA.fmt(P[1][0], 3) + ", " + LA.fmt(P[1][1], 3) + "]]",
        "P² = P: " + (idem ? "yes" : "no") + "   P symmetric: " + (sym ? "yes (orthogonal projection)" : "no (oblique)") + "   trace = " + LA.fmt(P[0][0] + P[1][1], 3),
        "this shadow: Pb = (" + LA.fmt(pb[0], 2) + ", " + LA.fmt(pb[1], 2) + "), residual length " + LA.fmt(Math.hypot(r[0], r[1]), 3) + ", angle between residual and W " + LA.fmt(Math.acos(Math.max(-1, Math.min(1, Math.abs(cosr)))) * 180 / Math.PI, 1) + "°",
        "straight-down shadow (green): (" + LA.fmt(pO[0], 2) + ", " + LA.fmt(pO[1], 2) + "), residual length " + LA.fmt(nn, 3) + " — never longer than any slanted one"
      ].join("\n");
    }
    function pos(e) {
      var r = canvas.getBoundingClientRect();
      return [(e.clientX - r.left - geo.ox) / geo.sc, (geo.oy - (e.clientY - r.top)) / geo.sc];
    }
    canvas.addEventListener("pointerdown", function (e) {
      if (!geo) return; drag = true; try { canvas.setPointerCapture(e.pointerId); } catch (err) { /* capture is optional */ }
      var p = pos(e); b = [Math.max(-VIEW, Math.min(VIEW, p[0])), Math.max(-VIEW, Math.min(VIEW, p[1]))]; draw();
    });
    canvas.addEventListener("pointermove", function (e) {
      if (!drag) return; var p = pos(e); b = [Math.max(-VIEW, Math.min(VIEW, p[0])), Math.max(-VIEW, Math.min(VIEW, p[1]))]; draw();
    });
    function end() { drag = false; }
    canvas.addEventListener("pointerup", end); canvas.addEventListener("pointercancel", end);
    canvas.style.touchAction = "none";
    ["th", "ph"].forEach(function (k) { el(k).addEventListener("input", draw); });
    el("straight").addEventListener("click", function () { el("ph").value = 90; draw(); });
    el("reset").addEventListener("click", function () { el("th").value = 0; el("ph").value = 135; b = [2, 3]; draw(); });
    var rt; window.addEventListener("resize", function () { clearTimeout(rt); rt = setTimeout(draw, 80); });
    LA.onThemeChange(draw);
    draw();
  }

  document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll(".demo-proj2d").forEach(build);
  });
})();
