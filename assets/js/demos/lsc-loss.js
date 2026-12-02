/* Loss functions and far points (§3, E3.1–E3.3).
   <div class="demo demo-loss"></div>
   Left: the four losses against the margin z. Right: the fruit data of E1.1 on a line, plus two
   extra ripe fruits you can move. Vertical lines: cut-offs of least squares, logistic
   regression (penalty 0.05 on w) and the hard-margin SVM. */
(function () {
  "use strict";
  var LA = window.LA;
  var BASE = [[8, -1], [10, -1], [12, -1], [15, 1], [20, 1]];
  var LAM_LOG = 0.05;

  function lsCut(P) {
    var n = P.length, xb = 0, yb = 0, S = 0, g = 0;
    P.forEach(function (p) { xb += p[0] / n; yb += p[1] / n; });
    P.forEach(function (p) { S += (p[0] - xb) * (p[0] - xb); g += (p[0] - xb) * p[1]; });
    var w = g / S, b = yb - w * xb;
    return { w: w, b: b, t: -b / w };
  }
  function logCut(P, lam) {
    var w = 0, b = 0;
    for (var it = 0; it < 100; it++) {
      var gw = 2 * lam * w, gb = 0, hww = 2 * lam, hwb = 0, hbb = 0;
      P.forEach(function (p) {
        var z = p[1] * (w * p[0] + b), q = 1 / (1 + Math.exp(z)), r = q * (1 - q);
        gw -= p[1] * q * p[0]; gb -= p[1] * q;
        hww += r * p[0] * p[0]; hwb += r * p[0]; hbb += r;
      });
      var det = hww * hbb - hwb * hwb;
      if (Math.abs(det) < 1e-300) break;
      var dw = (hbb * gw - hwb * gb) / det, db = (hww * gb - hwb * gw) / det;
      w -= dw; b -= db;
      if (Math.abs(dw) + Math.abs(db) < 1e-13) break;
    }
    return { w: w, b: b, t: -b / w };
  }
  function svmCut(P) {
    var lo = -Infinity, hi = Infinity;
    P.forEach(function (p) { if (p[1] < 0) lo = Math.max(lo, p[0]); else hi = Math.min(hi, p[0]); });
    var w = 2 / (hi - lo), t = (lo + hi) / 2;
    return { w: w, b: -w * t, t: t, sv: [lo, hi] };
  }

  function build(root) {
    var title = "Losses, and what far points do to the cut-off";
    var help = "Left: the cost each method charges a point with margin z. Right: sugar readings (squares = unripe, dots = ripe). Drag the slider to move the two extra ripe fruits further out, or untick them. Watch which cut-off moves.";
    root.innerHTML = '<p class="demo-title">' + title + '</p><p class="demo-help">' + help + '</p>' +
      '<div class="demo-canvas-row two"><canvas aria-label="' + title + ': losses"></canvas><canvas aria-label="' + title + ': cut-offs"></canvas></div>' +
      '<div class="demo-controls"><label><input type="checkbox" data-k="extra" checked> two extra ripe fruits</label>' +
      '<label>at <input type="range" min="16" max="60" step="1" value="30" data-k="pos"><span data-o="pos"></span></label>' +
      '<button type="button" data-k="reset">Reset</button></div><div class="demo-readout" aria-live="polite"></div>';
    var cv = root.querySelectorAll("canvas"), out = root.querySelector(".demo-readout");
    function el(k) { return root.querySelector('[data-k="' + k + '"]'); }

    function drawLosses(T) {
      var f = LA.fitCanvas(cv[0], 0.8, 360), ctx = f.ctx;
      ctx.clearRect(0, 0, f.w, f.h); ctx.font = "11px system-ui, sans-serif";
      var z0 = -2, z1 = 4, L1 = 6, pad = 26;
      function px(z, l) { return [pad + (z - z0) / (z1 - z0) * (f.w - 2 * pad), f.h - pad - l / L1 * (f.h - 2 * pad)]; }
      ctx.strokeStyle = T.grid; ctx.lineWidth = 1; ctx.beginPath();
      var a = px(z0, 0), b = px(z1, 0); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]);
      a = px(0, 0); b = px(0, L1); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]);
      a = px(1, 0); b = px(1, L1); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); ctx.stroke();
      ctx.fillStyle = T.muted; ctx.textAlign = "center";
      [-2, -1, 0, 1, 2, 3, 4].forEach(function (z) { var p = px(z, 0); ctx.fillText(String(z), p[0], p[1] + 13); });
      ctx.textAlign = "right"; ctx.fillText("margin z →", f.w - 4, f.h - pad - 4);
      var curves = [
        { name: "squared", col: T.bad, fn: function (z) { return (1 - z) * (1 - z); } },
        { name: "logistic", col: T.accent, fn: function (z) { return Math.log(1 + Math.exp(-z)); } },
        { name: "hinge", col: T.good, fn: function (z) { return Math.max(0, 1 - z); } },
        { name: "0–1", col: T.muted, fn: null }
      ];
      curves.forEach(function (c, k) {
        ctx.save(); ctx.beginPath(); ctx.rect(pad, 0, f.w - 2 * pad, f.h - pad); ctx.clip();
        ctx.strokeStyle = c.col; ctx.lineWidth = k === 3 ? 1.5 : 2.2; ctx.beginPath();
        if (k === 3) {                                   // step: 1 up to z = 0, then 0
          var s0 = px(z0, 1), s1 = px(0, 1), s2 = px(0, 0), s3 = px(z1, 0);
          ctx.moveTo(s0[0], s0[1]); ctx.lineTo(s1[0], s1[1]); ctx.lineTo(s2[0], s2[1]); ctx.lineTo(s3[0], s3[1]);
        } else {
          for (var i = 0; i <= 300; i++) {
            var z = z0 + (z1 - z0) * i / 300, p = px(z, c.fn(z));
            if (i === 0) ctx.moveTo(p[0], p[1]); else ctx.lineTo(p[0], p[1]);
          }
        }
        ctx.stroke(); ctx.restore();
        ctx.fillStyle = c.col; ctx.textAlign = "left"; ctx.fillText(c.name, pad + 6, 14 + 14 * k);
      });
    }

    function drawLine(T, P, cuts) {
      var f = LA.fitCanvas(cv[1], 0.8, 360), ctx = f.ctx;
      ctx.clearRect(0, 0, f.w, f.h); ctx.font = "11px system-ui, sans-serif";
      var x0 = 5, x1 = 65, pad = 18, ymid = f.h * 0.62;
      function px(x) { return pad + (x - x0) / (x1 - x0) * (f.w - 2 * pad); }
      ctx.strokeStyle = T.border; ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(px(x0), ymid); ctx.lineTo(px(x1), ymid); ctx.stroke();
      ctx.fillStyle = T.muted; ctx.textAlign = "center";
      for (var t = 10; t <= 60; t += 10) { ctx.fillText(String(t), px(t), ymid + 30); ctx.beginPath(); ctx.moveTo(px(t), ymid - 3); ctx.lineTo(px(t), ymid + 3); ctx.stroke(); }
      ctx.fillText("sugar reading", f.w / 2, ymid + 46);
      var marks = [["LS", cuts.ls.t, T.bad, 0], ["logistic", cuts.lg.t, T.accent, 1], ["SVM", cuts.sv.t, T.good, 2]];
      marks.forEach(function (m) {
        if (!isFinite(m[1])) return;
        var x = px(Math.max(x0, Math.min(x1, m[1])));
        ctx.strokeStyle = m[2]; ctx.lineWidth = 2; ctx.setLineDash(m[3] === 1 ? [5, 4] : m[3] === 2 ? [2, 3] : []);
        ctx.beginPath(); ctx.moveTo(x, 18 + 14 * m[3]); ctx.lineTo(x, ymid + 14); ctx.stroke(); ctx.setLineDash([]);
        ctx.fillStyle = m[2]; ctx.textAlign = "left"; ctx.fillText(m[0] + " " + LA.fmt(m[1], 2), x + 4, 14 + 14 * m[3]);
      });
      P.forEach(function (p, i) {
        var x = px(p[0]), wrong = (cuts.ls.w * p[0] + cuts.ls.b > 0 ? 1 : -1) !== p[1];
        ctx.fillStyle = p[1] > 0 ? T.bad : T.accent2;
        ctx.beginPath();
        if (p[1] > 0) ctx.arc(x, ymid, 6, 0, 2 * Math.PI); else ctx.rect(x - 5.5, ymid - 5.5, 11, 11);
        ctx.fill();
        if (i >= BASE.length) { ctx.strokeStyle = T.fg; ctx.lineWidth = 1; ctx.beginPath(); ctx.arc(x, ymid, 8.5, 0, 2 * Math.PI); ctx.stroke(); }
        if (wrong) { ctx.fillStyle = T.bad; ctx.textAlign = "center"; ctx.fillText("LS wrong", x, ymid - 14); }
      });
    }

    function draw() {
      var T = LA.theme(), pos = +el("pos").value, extra = el("extra").checked;
      root.querySelector('[data-o="pos"]').textContent = " " + pos + " and " + (pos + 4);
      el("pos").disabled = !extra;
      var P = BASE.slice();
      if (extra) P = P.concat([[pos, 1], [pos + 4, 1]]);
      var cuts = { ls: lsCut(P), lg: logCut(P, LAM_LOG), sv: svmCut(P) };
      drawLosses(T); drawLine(T, P, cuts);
      function errs(c) { return P.filter(function (p) { return (c.w * p[0] + c.b > 0 ? 1 : -1) !== p[1]; }).length; }
      var lines = [
        "least squares: cut-off " + LA.fmt(cuts.ls.t, 2) + "   (w = " + LA.fmt(cuts.ls.w, 4) + ", b = " + LA.fmt(cuts.ls.b, 4) + ")   errors " + errs(cuts.ls),
        "logistic (penalty 0.05): cut-off " + LA.fmt(cuts.lg.t, 2) + "   (w = " + LA.fmt(cuts.lg.w, 4) + ")   errors " + errs(cuts.lg),
        "SVM: cut-off " + LA.fmt(cuts.sv.t, 2) + ", support vectors " + cuts.sv.sv[0] + " and " + cuts.sv.sv[1] + "   errors " + errs(cuts.sv)
      ];
      if (extra) {
        var zf = cuts.ls.w * (pos + 4) + cuts.ls.b;
        lines.push("LS score of the fruit at " + (pos + 4) + ": " + LA.fmt(zf, 2) + "  →  squared loss " + LA.fmt((1 - zf) * (1 - zf), 3) + " for a correct, easy point");
      }
      out.textContent = lines.join("\n");
    }
    el("extra").addEventListener("change", draw);
    el("pos").addEventListener("input", draw);
    el("reset").addEventListener("click", function () { el("extra").checked = true; el("pos").value = 30; draw(); });
    var rt; window.addEventListener("resize", function () { clearTimeout(rt); rt = setTimeout(draw, 80); });
    LA.onThemeChange(draw);
    draw();
  }

  document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll(".demo-loss").forEach(build);
  });
})();
