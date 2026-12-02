/* Augmenting A with beta*I: singular values, conditioning and ridge filter factors.
   <div class="demo demo-svdaug"></div>
   Uses the near-collinear data of E3.1. The plot shows how a component of b along u_i is
   amplified into x: 1/sigma for least squares, sigma/(sigma^2 + beta^2) for ridge. */
(function () {
  "use strict";
  var LA = window.LA;
  var A = [[2.0, 2.1], [1.0, 0.9], [3.0, 3.1], [1.5, 1.4]], b = [4.0, 2.1, 6.1, 2.8];

  function build(root) {
    var title = "Augmenting with βI: singular values, conditioning, filter factors";
    var help = "Data of E3.1 (σ₁ ≈ 5.75, σ₂ ≈ 0.133). Curves: how much a unit component of b along a left singular vector with singular value σ is amplified in x — 1/σ for plain least squares (grey) and σ/(σ² + β²) for ridge with λ = β² (coloured). Dots mark σ₁ and σ₂ of A. The dashed line is the ridge ceiling 1/(2β). Move β.";
    root.innerHTML = '<p class="demo-title">' + title + '</p><p class="demo-help">' + help + '</p>' +
      '<canvas aria-label="' + title + '"></canvas><div class="demo-controls">' +
      '<label>β <input type="range" min="0" max="1.5" step="0.01" value="0.3" data-k="beta"><span data-o="beta"></span></label>' +
      '<button type="button" data-k="reset">Reset</button></div><div class="demo-readout" aria-live="polite"></div>';
    var canvas = root.querySelector("canvas"), out = root.querySelector(".demo-readout"), sl = root.querySelector('[data-k="beta"]');
    var S = LA.svd(A), s = S.s, U = S.U, V = S.V;
    var c = [0, 1].map(function (i) { var t = 0; for (var r = 0; r < 4; r++) t += U[r][i] * b[r]; return t; });
    // sign convention u_i^T b >= 0
    [0, 1].forEach(function (i) { if (c[i] < 0) { c[i] = -c[i]; for (var r = 0; r < 2; r++) V[r][i] = -V[r][i]; } });

    function draw() {
      var T = LA.theme(), f = LA.fitCanvas(canvas, 0.55, 360), ctx = f.ctx, beta = +sl.value;
      root.querySelector('[data-o="beta"]').textContent = " " + beta.toFixed(2) + "  (λ = β² = " + (beta * beta).toFixed(3) + ")";
      ctx.clearRect(0, 0, f.w, f.h);
      var padL = 40, padB = 26, padT = 10, padR = 10, W = f.w - padL - padR, H = f.h - padT - padB;
      var lx0 = -2, lx1 = 1, ymax = 10;
      function X(sg) { return padL + (Math.log10(sg) - lx0) / (lx1 - lx0) * W; }
      function Y(v) { return padT + H - Math.min(v, ymax) / ymax * H; }
      ctx.strokeStyle = T.grid; ctx.lineWidth = 1; ctx.fillStyle = T.muted; ctx.font = "11px system-ui, sans-serif";
      [0.01, 0.1, 1, 10].forEach(function (g) { var x = X(g); ctx.beginPath(); ctx.moveTo(x, padT); ctx.lineTo(x, padT + H); ctx.stroke(); ctx.textAlign = "center"; ctx.fillText(String(g), x, f.h - 8); });
      [0, 2, 4, 6, 8, 10].forEach(function (g) { var y = Y(g); ctx.beginPath(); ctx.moveTo(padL, y); ctx.lineTo(padL + W, y); ctx.stroke(); ctx.textAlign = "right"; ctx.fillText(String(g), padL - 6, y + 4); });
      ctx.textAlign = "right"; ctx.fillText("σ (log scale) →", padL + W - 4, padT + 12); ctx.textAlign = "left";
      ctx.fillText("amplification", padL + 4, padT + 12);
      function curve(fn, col, w) {
        ctx.strokeStyle = col; ctx.lineWidth = w; ctx.beginPath();
        for (var k = 0; k <= 300; k++) { var sg = Math.pow(10, lx0 + (lx1 - lx0) * k / 300), x = X(sg), y = Y(fn(sg)); if (k) ctx.lineTo(x, y); else ctx.moveTo(x, y); }
        ctx.stroke();
      }
      curve(function (sg) { return 1 / sg; }, T.muted, 1.6);
      if (beta > 0) {
        curve(function (sg) { return sg / (sg * sg + beta * beta); }, T.accent, 2.4);
        ctx.setLineDash([5, 4]); ctx.strokeStyle = T.star; ctx.lineWidth = 1.4;
        ctx.beginPath(); ctx.moveTo(padL, Y(1 / (2 * beta))); ctx.lineTo(padL + W, Y(1 / (2 * beta))); ctx.stroke(); ctx.setLineDash([]);
      }
      s.forEach(function (sg, i) {
        var x = X(sg);
        ctx.fillStyle = T.muted; ctx.beginPath(); ctx.arc(x, Y(1 / sg), 4.5, 0, 2 * Math.PI); ctx.fill();
        var g = beta > 0 ? sg / (sg * sg + beta * beta) : 1 / sg;
        ctx.fillStyle = T.accent; ctx.beginPath(); ctx.arc(x, Y(g), 5.5, 0, 2 * Math.PI); ctx.fill();
        ctx.fillStyle = T.fg; ctx.textAlign = "left"; ctx.fillText("σ" + (i ? "₂" : "₁"), x + 7, Y(g) - 7);
      });
      var st = s.map(function (sg) { return Math.sqrt(sg * sg + beta * beta); });
      var amp = s.map(function (sg) { return beta > 0 || sg > 0 ? sg / (sg * sg + beta * beta) : 0; });
      var phi = s.map(function (sg) { return sg * sg / (sg * sg + beta * beta); });
      var x = [0, 1].map(function (r) { return V[r][0] * amp[0] * c[0] + V[r][1] * amp[1] * c[1]; });
      out.textContent = [
        "singular values of A: " + LA.fmt(s[0], 4) + ", " + LA.fmt(s[1], 4) + "    of [A; βI]: " + LA.fmt(st[0], 4) + ", " + LA.fmt(st[1], 4),
        "cond(A) = " + LA.fmt(s[0] / s[1], 2) + "    cond([A; βI]) = " + LA.fmt(st[0] / st[1], 2) + "    smallest singular value ≥ β = " + beta.toFixed(2),
        "filter factors φᵢ = σᵢ²/(σᵢ² + β²): " + LA.fmt(phi[0], 4) + ", " + LA.fmt(phi[1], 4),
        "amplification along u₂: least squares " + LA.fmt(1 / s[1], 3) + "   ridge " + LA.fmt(amp[1], 3) + (beta > 0 ? "   (ceiling 1/(2β) = " + LA.fmt(1 / (2 * beta), 3) + ")" : ""),
        "x(β) = (" + LA.fmt(x[0], 4) + ", " + LA.fmt(x[1], 4) + ")" + (beta === 0 ? "   = least-squares solution" : "")
      ].join("\n");
    }
    sl.addEventListener("input", draw);
    root.querySelector('[data-k="reset"]').addEventListener("click", function () { sl.value = 0.3; draw(); });
    var rt; window.addEventListener("resize", function () { clearTimeout(rt); rt = setTimeout(draw, 80); });
    LA.onThemeChange(draw);
    draw();
  }

  document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll(".demo-svdaug").forEach(build);
  });
})();
