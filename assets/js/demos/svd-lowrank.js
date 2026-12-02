/* Best rank-k approximation (Eckart–Young) of a small synthetic image.
   <div class="demo demo-lowrank"></div>
   Shows the original, the truncated SVD A_k and the error A - A_k, the singular values,
   and checks ||A - A_k||_2 = sigma_{k+1} and ||A - A_k||_F = sqrt(sum_{i>k} sigma_i^2) live. */
(function () {
  "use strict";
  var LA = window.LA;
  var M = 24, N = 32;

  function image() {
    var A = [];
    for (var i = 0; i < M; i++) {
      var row = [];
      for (var j = 0; j < N; j++) {
        var v = 0.75 * Math.exp(-((i - 8) * (i - 8) + (j - 22) * (j - 22)) / 28);          // soft blob
        v += (i >= 15 && i <= 19 && j >= 3 && j <= 26) ? 0.55 : 0;                       // horizontal bar
        v += (j >= 5 && j <= 8 && i >= 2 && i <= 21) ? 0.45 : 0;                          // vertical bar
        v += 0.18 * Math.sin(j / 2.2) * Math.cos(i / 4.0);                                // texture
        v += 0.04 * Math.sin(37 * i + 11 * j);                                            // fine "noise"
        row.push(v);
      }
      A.push(row);
    }
    return A;
  }

  function build(root) {
    var title = "Best rank-k approximation of an image";
    var help = "A 24 × 32 grey-scale picture is a matrix. Slide k: the middle panel is the truncated SVD Aₖ = σ₁u₁v₁ᵀ + … + σₖuₖvₖᵀ, the right panel the error A − Aₖ. The bars are the singular values; the ones used are coloured. The readout checks the two Eckart–Young error formulas against a direct computation.";
    root.innerHTML = '<p class="demo-title">' + title + '</p><p class="demo-help">' + help + '</p>' +
      '<canvas aria-label="' + title + '"></canvas><div class="demo-controls">' +
      '<label>rank k <input type="range" min="0" max="' + M + '" step="1" value="3" data-k="k"><span data-o="k"></span></label>' +
      '<button type="button" data-k="reset">Reset</button></div><div class="demo-readout" aria-live="polite"></div>';
    var canvas = root.querySelector("canvas"), out = root.querySelector(".demo-readout"), sl = root.querySelector('[data-k="k"]');
    var A = image(), S = LA.svd(A), s = S.s, total = 0, lo = Infinity, hi = -Infinity;
    s.forEach(function (x) { total += x * x; });
    A.forEach(function (r) { r.forEach(function (v) { lo = Math.min(lo, v); hi = Math.max(hi, v); }); });

    function approx(k) {
      var B = [];
      for (var i = 0; i < M; i++) {
        var row = new Array(N).fill(0);
        for (var t = 0; t < k; t++) { var a = s[t] * S.U[i][t]; for (var j = 0; j < N; j++) row[j] += a * S.V[j][t]; }
        B.push(row);
      }
      return B;
    }
    function heat(ctx, B, x0, y0, w, h, diverging, T) {
      var cw = w / N, ch = h / M, em = 0;
      if (diverging) B.forEach(function (r) { r.forEach(function (v) { em = Math.max(em, Math.abs(v)); }); });
      for (var i = 0; i < M; i++) for (var j = 0; j < N; j++) {
        var v = B[i][j], col;
        if (diverging) {
          var t = em > 0 ? Math.max(-1, Math.min(1, v / Math.max(em, 0.15))) : 0;
          col = t >= 0 ? "rgba(214,69,65," + t.toFixed(3) + ")" : "rgba(52,120,200," + (-t).toFixed(3) + ")";
        } else {
          var g = Math.round(255 * Math.max(0, Math.min(1, (v - lo) / (hi - lo))));
          col = "rgb(" + g + "," + g + "," + g + ")";
        }
        ctx.fillStyle = col; ctx.fillRect(x0 + j * cw, y0 + i * ch, Math.ceil(cw), Math.ceil(ch));
      }
      ctx.strokeStyle = T.border; ctx.lineWidth = 1; ctx.strokeRect(x0, y0, w, h);
    }
    function norm2(R) {      // largest singular value via power iteration on R^T R
      var G = [];
      for (var p = 0; p < N; p++) { G.push(new Array(N).fill(0)); }
      for (var i = 0; i < M; i++) for (p = 0; p < N; p++) { var a = R[i][p]; if (a) for (var q = 0; q < N; q++) G[p][q] += a * R[i][q]; }
      return Math.sqrt(Math.max(LA.lambdaMax(G), 0));
    }

    function draw() {
      var T = LA.theme(), k = +sl.value, f = LA.fitCanvas(canvas, 0.55, 420), ctx = f.ctx;
      root.querySelector('[data-o="k"]').textContent = " " + k;
      ctx.clearRect(0, 0, f.w, f.h);
      var gap = 10, pw = (f.w - 2 * gap) / 3, ph = Math.min(pw * M / N, f.h * 0.58);
      pw = ph * N / M;
      var x0 = (f.w - 3 * pw - 2 * gap) / 2, ytop = 16;
      var Ak = approx(k), R = A.map(function (r, i) { return r.map(function (v, j) { return v - Ak[i][j]; }); });
      heat(ctx, A, x0, ytop, pw, ph, false, T);
      heat(ctx, Ak, x0 + pw + gap, ytop, pw, ph, false, T);
      heat(ctx, R, x0 + 2 * (pw + gap), ytop, pw, ph, true, T);
      ctx.fillStyle = T.muted; ctx.font = "11px system-ui, sans-serif"; ctx.textAlign = "left";
      ctx.fillText("A", x0, 12); ctx.fillText("Aₖ (k = " + k + ")", x0 + pw + gap, 12); ctx.fillText("A − Aₖ", x0 + 2 * (pw + gap), 12);
      // singular value bars
      var by = ytop + ph + 22, bh = f.h - by - 18, bw = (f.w - 40) / s.length;
      ctx.fillText("σᵢ", 4, by + 10);
      s.forEach(function (x, i) {
        var h = bh * x / s[0];
        ctx.fillStyle = i < k ? T.accent : T.grid;
        ctx.fillRect(30 + i * bw + 1, by + bh - h, bw - 2, Math.max(h, 1));
      });
      ctx.fillStyle = T.muted; ctx.fillText("1", 30 + bw * 0.3, f.h - 4); ctx.fillText(String(s.length), 30 + (s.length - 1) * bw, f.h - 4);
      var eF = 0; R.forEach(function (r) { r.forEach(function (v) { eF += v * v; }); }); eF = Math.sqrt(eF);
      if (eF < 1e-9) eF = 0;                                                            // round-off at full rank
      var tail = 0; for (var t = k; t < s.length; t++) tail += s[t] * s[t];
      var e2 = k < s.length ? norm2(R) : 0;
      out.textContent = [
        "σ₁ … σ₆ = " + s.slice(0, 6).map(function (x) { return LA.fmt(x, 3); }).join(", ") + ", …",
        "‖A − Aₖ‖₂ (direct) = " + LA.fmt(e2, 4) + "    σₖ₊₁ = " + (k < s.length ? LA.fmt(s[k], 4) : "0"),
        "‖A − Aₖ‖_F (direct) = " + LA.fmt(eF, 4) + "    √(σₖ₊₁² + … ) = " + LA.fmt(Math.sqrt(tail), 4),
        "share of ‖A‖_F² captured = " + (100 * (1 - tail / total)).toFixed(1) + "%",
        "storage: k(m + n + 1) = " + k * (M + N + 1) + " numbers vs mn = " + M * N
      ].join("\n");
    }
    sl.addEventListener("input", draw);
    root.querySelector('[data-k="reset"]').addEventListener("click", function () { sl.value = 3; draw(); });
    var rt; window.addEventListener("resize", function () { clearTimeout(rt); rt = setTimeout(draw, 80); });
    LA.onThemeChange(draw);
    draw();
  }

  document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll(".demo-lowrank").forEach(build);
  });
})();
