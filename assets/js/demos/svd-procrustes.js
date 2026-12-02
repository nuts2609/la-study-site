/* Orthogonal Procrustes in the plane.
   <div class="demo demo-procrustes"></div>
   A target point set is made from a fixed source shape by a turn, a shift, optional small
   noise and an optional mirror flip. You choose a turn angle; the shift is always the best
   one for that angle (centroids matched, Theorem 3.1). The right panel plots the total
   squared gap against the angle, using Theorems 3.2 and 3.5. */
(function () {
  "use strict";
  var LA = window.LA;
  var SRC = [[-2, -2.5], [-2, 1.5], [-2, 3], [1, 3], [1.8, 1.6], [-0.5, 1]];
  var JIT = [[0.7, -0.4], [-0.5, 0.9], [0.2, 0.6], [-0.9, -0.3], [0.8, 0.5], [-0.3, -1]];   // fixed "noise" pattern
  var SHIFT = [1.5, -0.5];

  function rot(th) { var c = Math.cos(th), s = Math.sin(th); return [[c, -s], [s, c]]; }
  function mul(Q, p) { return [Q[0][0] * p[0] + Q[0][1] * p[1], Q[1][0] * p[0] + Q[1][1] * p[1]]; }
  function mean(P) { var m = [0, 0]; P.forEach(function (p) { m[0] += p[0] / P.length; m[1] += p[1] / P.length; }); return m; }

  function build(root) {
    var title = "Procrustes: the best turn and shift";
    var help = "Filled dots: target points. Hollow dots: the source after your turn and the best shift for that turn; grey lines are the gaps. Right: total squared gap for every angle (it is a shifted cosine curve). Mirror the target to see why the determinant fix is needed.";
    root.innerHTML = '<p class="demo-title">' + title + '</p><p class="demo-help">' + help + '</p>' +
      '<div class="demo-canvas-row two"><canvas aria-label="' + title + ': points"></canvas><canvas aria-label="' + title + ': gap against angle"></canvas></div>' +
      '<div class="demo-controls">' +
      '<label>target made with turn <input type="range" min="-180" max="180" step="1" value="-50" data-k="alpha"><span data-o="alpha"></span></label>' +
      '<label>noise <input type="range" min="0" max="0.6" step="0.05" value="0.15" data-k="noise"><span data-o="noise"></span></label>' +
      '<label><input type="checkbox" data-k="mirror"> mirror the target</label></div>' +
      '<div class="demo-controls"><label>your turn θ <input type="range" min="-180" max="180" step="1" value="0" data-k="theta"><span data-o="theta"></span></label>' +
      '<button type="button" data-k="best">Snap to best rotation</button>' +
      '<button type="button" data-k="reset">Reset</button></div><div class="demo-readout" aria-live="polite"></div>';
    var cv = root.querySelectorAll("canvas"), out = root.querySelector(".demo-readout");
    function el(k) { return root.querySelector('[data-k="' + k + '"]'); }
    function setO(k, t) { root.querySelector('[data-o="' + k + '"]').textContent = " " + t; }
    var cur = {};

    function compute() {
      var al = +el("alpha").value * Math.PI / 180, nz = +el("noise").value, mir = el("mirror").checked, R = rot(al);
      var Y = SRC.map(function (p, i) {
        var q = mir ? [-p[0], p[1]] : p, r = mul(R, q);
        return [r[0] + SHIFT[0] + nz * JIT[i][0], r[1] + SHIFT[1] + nz * JIT[i][1]];
      });
      var xb = mean(SRC), yb = mean(Y);
      var Xc = SRC.map(function (p) { return [p[0] - xb[0], p[1] - xb[1]]; }), Yc = Y.map(function (p) { return [p[0] - yb[0], p[1] - yb[1]]; });
      var M = [[0, 0], [0, 0]], nx = 0, ny = 0;
      Xc.forEach(function (x, i) {
        var y = Yc[i];
        M[0][0] += y[0] * x[0]; M[0][1] += y[0] * x[1]; M[1][0] += y[1] * x[0]; M[1][1] += y[1] * x[1];
        nx += x[0] * x[0] + x[1] * x[1]; ny += y[0] * y[0] + y[1] * y[1];
      });
      var a = M[0][0] + M[1][1], b = M[1][0] - M[0][1];          // rotations: a cos + b sin
      var ar = M[0][0] - M[1][1], br = M[0][1] + M[1][0];        // reflections: ar cos + br sin
      var S = LA.svd(M), detM = M[0][0] * M[1][1] - M[0][1] * M[1][0];
      return { Y: Y, xb: xb, yb: yb, M: M, nx: nx, ny: ny, a: a, b: b, rho: Math.hypot(a, b), rhoR: Math.hypot(ar, br),
               best: Math.atan2(b, a), s: S.s, detM: detM };
    }
    function clean(v) { return Math.abs(v) < 1e-9 ? 0 : v; }
    function gap(C, th) { return Math.max(0, clean(C.nx + C.ny - 2 * (C.a * Math.cos(th) + C.b * Math.sin(th)))); }

    function draw() {
      var C = compute(), th = +el("theta").value * Math.PI / 180, Q = rot(th);
      cur = C;
      setO("alpha", el("alpha").value + "°"); setO("noise", (+el("noise").value).toFixed(2)); setO("theta", el("theta").value + "°");
      var qx = mul(Q, C.xb), t = [C.yb[0] - qx[0], C.yb[1] - qx[1]];
      var moved = SRC.map(function (p) { var r = mul(Q, p); return [r[0] + t[0], r[1] + t[1]]; });
      var direct = 0; moved.forEach(function (p, i) { direct += Math.pow(p[0] - C.Y[i][0], 2) + Math.pow(p[1] - C.Y[i][1], 2); });
      direct = clean(direct);

      // ---- left: points
      var T = LA.theme(), f = LA.fitCanvas(cv[0], 0.8, 380), ctx = f.ctx;
      ctx.clearRect(0, 0, f.w, f.h); ctx.font = "11px system-ui, sans-serif";
      var all = C.Y.concat(moved), lo = [Infinity, Infinity], hi = [-Infinity, -Infinity];
      all.forEach(function (p) { lo[0] = Math.min(lo[0], p[0]); lo[1] = Math.min(lo[1], p[1]); hi[0] = Math.max(hi[0], p[0]); hi[1] = Math.max(hi[1], p[1]); });
      var cxm = (lo[0] + hi[0]) / 2, cym = (lo[1] + hi[1]) / 2, span = Math.max(hi[0] - lo[0], hi[1] - lo[1], 1) * 1.25;
      var sc = Math.min(f.w, f.h) / span;
      function px(p) { return [f.w / 2 + (p[0] - cxm) * sc, f.h / 2 - (p[1] - cym) * sc]; }
      function poly(P, col, w, dash) {
        ctx.strokeStyle = col; ctx.lineWidth = w; ctx.setLineDash(dash || []); ctx.beginPath();
        P.forEach(function (p, i) { var a = px(p); if (i) ctx.lineTo(a[0], a[1]); else ctx.moveTo(a[0], a[1]); });
        ctx.stroke(); ctx.setLineDash([]);
      }
      poly(C.Y, T.accent, 1.5); poly(moved, T.star, 1.5, [5, 4]);
      C.Y.forEach(function (p, i) {
        var a = px(p), b = px(moved[i]);
        ctx.strokeStyle = T.muted; ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); ctx.stroke();
        ctx.fillStyle = T.accent; ctx.beginPath(); ctx.arc(a[0], a[1], 4.5, 0, 2 * Math.PI); ctx.fill();
        ctx.strokeStyle = T.star; ctx.lineWidth = 2; ctx.beginPath(); ctx.arc(b[0], b[1], 5, 0, 2 * Math.PI); ctx.stroke();
        ctx.fillStyle = T.fg; ctx.fillText(String(i + 1), a[0] + 6, a[1] - 6);
      });
      var cyb = px(C.yb); ctx.fillStyle = T.fg; ctx.fillText("+", cyb[0] - 4, cyb[1] + 4); ctx.fillStyle = T.muted; ctx.fillText("target centroid", cyb[0] + 6, cyb[1] + 16);

      // ---- right: gap against angle
      var g = LA.fitCanvas(cv[1], 0.8, 380), c2 = g.ctx;
      c2.clearRect(0, 0, g.w, g.h); c2.font = "11px system-ui, sans-serif";
      var padL = 36, padB = 22, padT = 10, W = g.w - padL - 8, H = g.h - padT - padB, gmax = C.nx + C.ny + 2 * C.rho;
      function X(deg) { return padL + (deg + 180) / 360 * W; }
      function Yp(v) { return padT + H - v / gmax * H; }
      c2.strokeStyle = T.grid; c2.lineWidth = 1; c2.fillStyle = T.muted; c2.textAlign = "center";
      [-180, -90, 0, 90, 180].forEach(function (d) { c2.beginPath(); c2.moveTo(X(d), padT); c2.lineTo(X(d), padT + H); c2.stroke(); c2.fillText(d + "°", X(d), g.h - 6); });
      c2.textAlign = "right"; c2.fillText("0", padL - 4, Yp(0) + 4); c2.fillText(LA.fmt(gmax, 0), padL - 4, padT + 8);
      c2.textAlign = "left"; c2.fillText("total squared gap", padL + 4, padT + 10);
      c2.strokeStyle = T.accent; c2.lineWidth = 2; c2.beginPath();
      for (var k = 0; k <= 360; k++) { var d = -180 + k, x = X(d), y = Yp(gap(C, d * Math.PI / 180)); if (k) c2.lineTo(x, y); else c2.moveTo(x, y); }
      c2.stroke();
      var bd = C.best * 180 / Math.PI;
      c2.fillStyle = T.good; c2.beginPath(); c2.arc(X(bd), Yp(gap(C, C.best)), 5, 0, 2 * Math.PI); c2.fill();
      c2.fillStyle = T.star; c2.beginPath(); c2.arc(X(+el("theta").value), Yp(gap(C, th)), 5, 0, 2 * Math.PI); c2.fill();
      if (C.detM < 0) {
        var gr = C.nx + C.ny - 2 * C.rhoR;
        c2.setLineDash([4, 4]); c2.strokeStyle = T.bad; c2.beginPath(); c2.moveTo(padL, Yp(gr)); c2.lineTo(padL + W, Yp(gr)); c2.stroke(); c2.setLineDash([]);
        c2.fillStyle = T.bad; c2.fillText("best reflection", padL + 4, Yp(gr) - 4);
      }

      var lines = [
        "centroids: source (" + LA.fmt(C.xb[0], 3) + ", " + LA.fmt(C.xb[1], 3) + ")   target (" + LA.fmt(C.yb[0], 3) + ", " + LA.fmt(C.yb[1], 3) + ")",
        "M = [[" + LA.fmt(C.M[0][0], 2) + ", " + LA.fmt(C.M[0][1], 2) + "], [" + LA.fmt(C.M[1][0], 2) + ", " + LA.fmt(C.M[1][1], 2) + "]]   σ = " + LA.fmt(C.s[0], 3) + ", " + LA.fmt(C.s[1], 3) + "   det(UVᵀ) = " + (C.detM < 0 ? "−1 (reflection)" : "+1 (rotation)"),
        "your turn θ = " + el("theta").value + "°: total gap " + LA.fmt(direct, 4) + " (direct)  = " + LA.fmt(gap(C, th), 4) + " (formula)",
        "best rotation θ* = " + LA.fmt(bd, 2) + "°: total gap " + LA.fmt(gap(C, C.best), 4) + "   [‖X̃‖² + ‖Ỹ‖² − 2·" + (C.detM < 0 ? "(σ₁ − σ₂)" : "(σ₁ + σ₂)") + "]"
      ];
      if (C.detM < 0) lines.push("UVᵀ is a mirror flip: with flips allowed the gap would be " + LA.fmt(Math.max(0, C.nx + C.ny - 2 * C.rhoR), 4) + ". No rotation can do that well.");
      out.textContent = lines.join("\n");
    }
    root.querySelectorAll("input").forEach(function (inp) { inp.addEventListener("input", draw); inp.addEventListener("change", draw); });
    el("best").addEventListener("click", function () { el("theta").value = Math.round(cur.best * 180 / Math.PI); draw(); });
    el("reset").addEventListener("click", function () { el("alpha").value = -50; el("noise").value = 0.15; el("mirror").checked = false; el("theta").value = 0; draw(); });
    var rt; window.addEventListener("resize", function () { clearTimeout(rt); rt = setTimeout(draw, 80); });
    LA.onThemeChange(draw);
    draw();
  }

  document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll(".demo-procrustes").forEach(build);
  });
})();
