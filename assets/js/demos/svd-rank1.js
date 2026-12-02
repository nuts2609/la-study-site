/* Rank-one (and rank-k) models of a small data table.
   <div class="demo demo-rank1"></div>
   Panels: the table (raw or column-centered), the rank-k model, and the residuals.
   Bars: row scores u1 and column scores v1. Data sets are those of E1.2, E1.3 and E1.4. */
(function () {
  "use strict";
  var LA = window.LA;
  var SALES = [[12, 7, 18, 3, 9], [20, 10, 29, 6, 15], [8, 4, 13, 2, 6], [16, 8, 24, 4, 11]];
  var OFFER = SALES.map(function (r) { return r.slice(); }); OFFER[2][1] = 14;
  var TEMPS = [[8, 10, 14, 18, 16, 11], [6, 9, 13, 17, 15, 9], [0, 6, 15, 24, 18, 5], [-3, 3, 12, 21, 14, 2]];
  var SETS = {
    sales: { A: SALES, rows: ["shop 1", "shop 2", "shop 3", "shop 4"], cols: ["p1", "p2", "p3", "p4", "p5"], label: "Shop sales (E1.2)" },
    offer: { A: OFFER, rows: ["shop 1", "shop 2", "shop 3", "shop 4"], cols: ["p1", "p2", "p3", "p4", "p5"], label: "Shop sales with one special offer (E1.3)" },
    temps: { A: TEMPS, rows: ["A coast", "B coast", "C inland", "D inland"], cols: ["Jan", "Mar", "May", "Jul", "Sep", "Nov"], label: "Station temperatures (E1.4)" }
  };

  function build(root) {
    var title = "Rank-one models of a table";
    var help = "Left: the table. Middle: the model built from the first k SVD layers (k = 1 is “row score × column score”). Right: the residuals (red = table above model, blue = below). Bars: the row scores u₁ and column scores v₁. Try the special-offer table, and try centering the temperatures.";
    var opts = Object.keys(SETS).map(function (k) { return '<option value="' + k + '">' + SETS[k].label + "</option>"; }).join("");
    root.innerHTML = '<p class="demo-title">' + title + '</p><p class="demo-help">' + help + '</p>' +
      '<canvas aria-label="' + title + '"></canvas><div class="demo-controls">' +
      '<label>table <select data-k="set">' + opts + "</select></label>" +
      '<label><input type="checkbox" data-k="center"> center the columns</label>' +
      '<label>layers k <input type="range" min="1" max="3" step="1" value="1" data-k="k"><span data-o="k"></span></label>' +
      '<button type="button" data-k="flip">Flip signs of u₁, v₁</button>' +
      '<button type="button" data-k="reset">Reset</button></div><div class="demo-readout" aria-live="polite"></div>';
    var canvas = root.querySelector("canvas"), out = root.querySelector(".demo-readout");
    function el(k) { return root.querySelector('[data-k="' + k + '"]'); }
    var flip = 1;

    function heat(ctx, B, x0, y0, w, h, diverging, scale, T, digits) {
      var m = B.length, n = B[0].length, cw = w / n, ch = h / m;
      for (var i = 0; i < m; i++) for (var j = 0; j < n; j++) {
        var v = B[i][j], col;
        if (diverging) {
          var t = Math.max(-1, Math.min(1, v / scale));
          col = t >= 0 ? "rgba(214,69,65," + (0.08 + 0.8 * t).toFixed(3) + ")" : "rgba(52,120,200," + (0.08 - 0.8 * t).toFixed(3) + ")";
        } else {
          col = "rgba(46,125,90," + (0.08 + 0.8 * Math.max(0, Math.min(1, v / scale))).toFixed(3) + ")";
        }
        ctx.fillStyle = col; ctx.fillRect(x0 + j * cw, y0 + i * ch, cw, ch);
        if (cw >= 26 && ch >= 15) {
          ctx.fillStyle = T.fg; ctx.textAlign = "center";
          ctx.fillText(LA.fmt(v, digits), x0 + (j + 0.5) * cw, y0 + (i + 0.5) * ch + 4);
        }
      }
      ctx.strokeStyle = T.border; ctx.lineWidth = 1; ctx.strokeRect(x0, y0, w, h);
    }

    function bars(ctx, vals, labels, x0, y0, w, h, T, title) {
      var n = vals.length, bw = w / n, mx = 0, allPos = vals.every(function (v) { return v >= -1e-12; });
      var mid = allPos ? y0 + h - 12 : y0 + h / 2, room = allPos ? h - 14 : h / 2 - 12;
      vals.forEach(function (v) { mx = Math.max(mx, Math.abs(v)); });
      ctx.strokeStyle = T.grid; ctx.beginPath(); ctx.moveTo(x0, mid); ctx.lineTo(x0 + w, mid); ctx.stroke();
      ctx.fillStyle = T.muted; ctx.textAlign = "left"; ctx.fillText(title, x0, y0 - 4);
      vals.forEach(function (v, i) {
        var hh = room * Math.abs(v) / (mx || 1);
        ctx.fillStyle = v >= 0 ? T.accent : T.bad;
        ctx.fillRect(x0 + i * bw + 3, v >= 0 ? mid - hh : mid, bw - 6, hh);
        ctx.fillStyle = T.muted; ctx.textAlign = "center";
        ctx.fillText(labels[i], x0 + (i + 0.5) * bw, y0 + h + 2);
      });
    }

    function draw() {
      var S = SETS[el("set").value], k = +el("k").value, center = el("center").checked;
      root.querySelector('[data-o="k"]').textContent = " " + k;
      var A = S.A.map(function (r) { return r.slice(); }), m = A.length, n = A[0].length, mu = new Array(n).fill(0);
      if (center) {
        for (var j = 0; j < n; j++) { for (var i = 0; i < m; i++) mu[j] += A[i][j] / m; for (i = 0; i < m; i++) A[i][j] -= mu[j]; }
      }
      var D = LA.svd(A), s = D.s.map(function (x) { return x < 1e-9 * (D.s[0] || 1) ? 0 : x; });
      // sign rule: the largest entry of u1 (in size) is positive; then the user's flip
      var u1 = D.U.map(function (r) { return r[0]; }), v1 = D.V.map(function (r) { return r[0]; }), big = 0;
      u1.forEach(function (x) { if (Math.abs(x) > Math.abs(big)) big = x; });
      var sg = (big < 0 ? -1 : 1) * flip;
      u1 = u1.map(function (x) { return sg * x; }); v1 = v1.map(function (x) { return sg * x; });
      var Mk = [], R = [], total = 0, kept = 0, rmax = 0, ri = 0, rj = 0, rF = 0;
      for (i = 0; i < m; i++) {
        Mk.push([]); R.push([]);
        for (j = 0; j < n; j++) {
          var v = 0;
          for (var t = 0; t < k && t < s.length; t++) v += s[t] * D.U[i][t] * D.V[j][t];
          Mk[i].push(v); R[i].push(A[i][j] - v);
          rF += (A[i][j] - v) * (A[i][j] - v);
          if (Math.abs(A[i][j] - v) > rmax) { rmax = Math.abs(A[i][j] - v); ri = i; rj = j; }
        }
      }
      s.forEach(function (x, t) { total += x * x; if (t < k) kept += x * x; });

      var T = LA.theme(), f = LA.fitCanvas(canvas, (canvas.clientWidth || 600) < 520 ? 0.95 : 0.62, 440), ctx = f.ctx;
      ctx.clearRect(0, 0, f.w, f.h);
      ctx.font = "11px system-ui, sans-serif";
      var gap = 10, pw = (f.w - 2 * gap) / 3, ph = Math.min(pw * m / n, f.h * 0.42), ytop = 18;
      var amax = 0; A.forEach(function (r) { r.forEach(function (x) { amax = Math.max(amax, Math.abs(x)); }); });
      var rsc = Math.max(rmax, amax * 0.02, 1e-9);
      heat(ctx, A, 0, ytop, pw, ph, center, amax, T, center ? 2 : 0);
      heat(ctx, Mk, pw + gap, ytop, pw, ph, center, amax, T, 1);
      heat(ctx, R, 2 * (pw + gap), ytop, pw, ph, true, rsc, T, 2);
      ctx.fillStyle = T.muted; ctx.textAlign = "left";
      ctx.fillText(center ? "centered table" : "table", 0, 12);
      ctx.fillText("model, k = " + k, pw + gap, 12);
      ctx.fillText("residuals", 2 * (pw + gap), 12);
      var by = ytop + ph + 30, bh = f.h - by - 16, bw2 = (f.w - gap) / 2;
      bars(ctx, u1, S.rows.map(function (x, i) { return String(i + 1); }), 0, by, bw2 * 0.8, bh, T, "row scores u₁");
      bars(ctx, v1, S.cols, bw2 + gap, by, bw2, bh, T, "column scores v₁");

      var lines = [
        "σ = " + s.map(function (x) { return LA.fmt(x, 4); }).join(", "),
        "share explained by " + k + " layer" + (k > 1 ? "s" : "") + ": " + (100 * kept / total).toFixed(2) + "%",
        "‖residual‖_F = " + LA.fmt(Math.sqrt(rF), 4) + "   largest |residual| = " + LA.fmt(rmax, 2) + " at " + S.rows[ri] + ", " + S.cols[rj],
        "u₁ = (" + u1.map(function (x) { return LA.fmt(x, 3); }).join(", ") + ")",
        "v₁ = (" + v1.map(function (x) { return LA.fmt(x, 3); }).join(", ") + ")"
      ];
      if (center) lines.push("column means removed: (" + mu.map(function (x) { return LA.fmt(x, 2); }).join(", ") + ")");
      else {
        var sv = v1.reduce(function (a, b) { return a + b; }, 0);
        if (Math.abs(sv) > 1e-9) lines.push("shares q = v₁/Σv₁ = (" + v1.map(function (x) { return LA.fmt(x / sv, 3); }).join(", ") + ")");
      }
      if (flip < 0) lines.push("signs flipped: u₁ and v₁ both changed sign, the model did not");
      out.textContent = lines.join("\n");
    }
    ["set", "center", "k"].forEach(function (k) { el(k).addEventListener("input", draw); el(k).addEventListener("change", draw); });
    el("flip").addEventListener("click", function () { flip = -flip; draw(); });
    el("reset").addEventListener("click", function () { el("set").value = "sales"; el("center").checked = false; el("k").value = 1; flip = 1; draw(); });
    var rt; window.addEventListener("resize", function () { clearTimeout(rt); rt = setTimeout(draw, 80); });
    LA.onThemeChange(draw);
    draw();
  }

  document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll(".demo-rank1").forEach(build);
  });
})();
