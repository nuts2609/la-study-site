/* Two-class regularized least-squares classifier in the plane (§1, E1.2–E1.4).
   <div class="demo demo-lscb"></div>
   Choose lambda, optionally penalize the bias too, click to add points. The solid line is the
   boundary for the chosen lambda, the dashed line the boundary for lambda = 0. The arrow joins
   the two class means. */
(function () {
  "use strict";
  var LA = window.LA;
  var MACH = [[1.2, 1, -1], [2, 1.6, -1], [0.8, 4, -1], [3, 2.2, -1], [2.4, 0.5, -1],
              [3.6, 3.4, 1], [5, 3, 1], [4.4, 5.6, 1]];
  var EQUAL = [[1.2, 1, -1], [2, 1.6, -1], [0.8, 4, -1], [3, 2.2, -1],
               [3.6, 3.4, 1], [5, 3, 1], [4.4, 5.6, 1], [4.6, 1.8, 1]];
  var SETS = { mach: { P: MACH, label: "Machines (E1.2): 5 fine, 3 faulty" },
               equal: { P: EQUAL, label: "Equal classes: 4 fine, 4 faulty" } };
  var VIEW = [-0.5, 6.5, -0.5, 6.5];

  function lamOf(pos) { return pos <= 0 ? 0 : Math.pow(10, -2 + 6 * (pos - 1) / 99); }
  function posOf(lam) { return lam <= 0 ? 0 : Math.round(1 + 99 * (Math.log(lam) / Math.LN10 + 2) / 6); }

  function fit(P, lam, penB) {
    var M = [[0, 0, 0], [0, 0, 0], [0, 0, 0]], v = [0, 0, 0];
    P.forEach(function (p) {
      var a = [p[0], p[1], 1];
      for (var i = 0; i < 3; i++) { v[i] += a[i] * p[2]; for (var j = 0; j < 3; j++) M[i][j] += a[i] * a[j]; }
    });
    M[0][0] += lam; M[1][1] += lam; if (penB) M[2][2] += lam;
    var th = LA.solve(M, v);
    return th ? { w: [th[0], th[1]], b: th[2] } : null;
  }

  function build(root) {
    var title = "Regularized least-squares classifier";
    var help = "Solid line: the boundary for the chosen λ (shaded side = predicted faulty). Dashed: the boundary for λ = 0. The arrow runs from the mean of the fine machines to the mean of the faulty ones. Ringed points are misclassified. Click the plot to add a point of the chosen class.";
    var opts = Object.keys(SETS).map(function (k) { return '<option value="' + k + '">' + SETS[k].label + "</option>"; }).join("");
    root.innerHTML = '<p class="demo-title">' + title + '</p><p class="demo-help">' + help + '</p>' +
      '<canvas aria-label="' + title + '"></canvas>' +
      '<div class="demo-controls"><label>data <select data-k="set">' + opts + '</select></label>' +
      '<label>λ <input type="range" min="0" max="100" step="1" value="0" data-k="lam"><span data-o="lam"></span></label>' +
      '<button type="button" data-l="0">λ = 0</button><button type="button" data-l="4">λ = 4</button>' +
      '<button type="button" data-l="40">λ = 40</button><button type="button" data-l="400">λ = 400</button></div>' +
      '<div class="demo-controls"><label><input type="checkbox" data-k="penb"> penalize b too</label>' +
      '<label>click adds <select data-k="cls"><option value="1">faulty (+1)</option><option value="-1">fine (−1)</option></select></label>' +
      '<button type="button" data-k="reset">Reset</button></div><div class="demo-readout" aria-live="polite"></div>';
    var canvas = root.querySelector("canvas"), out = root.querySelector(".demo-readout");
    function el(k) { return root.querySelector('[data-k="' + k + '"]'); }
    var pts = MACH.map(function (p) { return p.slice(); }), lamExact = null, geo = null;

    function lam() { return lamExact != null ? lamExact : lamOf(+el("lam").value); }

    function draw() {
      var L = lam(), penB = el("penb").checked;
      root.querySelector('[data-o="lam"]').textContent = " " + (L === 0 ? "0" : (L < 0.1 ? L.toFixed(3) : L < 10 ? L.toFixed(2) : L.toFixed(L < 100 ? 1 : 0)));
      var F = fit(pts, L, penB), F0 = fit(pts, 0, false);
      var T = LA.theme(), f = LA.fitCanvas(canvas, (canvas.clientWidth || 600) < 520 ? 0.95 : 0.62, 440), ctx = f.ctx;
      ctx.clearRect(0, 0, f.w, f.h);
      ctx.font = "11px system-ui, sans-serif";
      var pad = 26, sc = Math.min((f.w - 2 * pad) / (VIEW[1] - VIEW[0]), (f.h - 2 * pad) / (VIEW[3] - VIEW[2]));
      var ox = (f.w - sc * (VIEW[1] - VIEW[0])) / 2 - sc * VIEW[0], oy = (f.h + sc * (VIEW[3] - VIEW[2])) / 2 + sc * VIEW[2];
      geo = { sc: sc, ox: ox, oy: oy };
      function px(x, y) { return [ox + x * sc, oy - y * sc]; }
      // shading of the predicted-faulty side
      if (F) {
        var step = 4, c0 = px(VIEW[0], VIEW[3]), c1 = px(VIEW[1], VIEW[2]);
        ctx.fillStyle = T.bad; ctx.globalAlpha = 0.1;
        for (var gx = c0[0]; gx < c1[0]; gx += step) for (var gy = c0[1]; gy < c1[1]; gy += step) {
          var x = (gx + step / 2 - ox) / sc, y = (oy - gy - step / 2) / sc;
          if (F.w[0] * x + F.w[1] * y + F.b > 0) ctx.fillRect(gx, gy, step, step);
        }
        ctx.globalAlpha = 1;
        ctx.strokeStyle = T.border; ctx.lineWidth = 1; ctx.strokeRect(c0[0], c0[1], c1[0] - c0[0], c1[1] - c0[1]);
      }
      // axes
      ctx.strokeStyle = T.grid; ctx.lineWidth = 1; ctx.beginPath();
      var o = px(0, 0), e0 = px(VIEW[0], VIEW[3]), e1 = px(VIEW[1], VIEW[2]);
      ctx.moveTo(e0[0], o[1]); ctx.lineTo(e1[0], o[1]); ctx.moveTo(o[0], e0[1]); ctx.lineTo(o[0], e1[1]); ctx.stroke();
      ctx.fillStyle = T.muted; ctx.textAlign = "right"; ctx.fillText("vibration x₁ →", e1[0] - 4, o[1] - 6);
      ctx.textAlign = "left"; ctx.fillText("↑ temperature x₂", o[0] + 6, e0[1] + 12);
      function line(Fx, color, dash, width) {
        if (!Fx || (Math.abs(Fx.w[0]) < 1e-12 && Math.abs(Fx.w[1]) < 1e-12)) return;
        var a = Fx.w[0], bb = Fx.w[1], c = Fx.b, ends = [];
        // intersect a x + bb y + c = 0 with the view box
        [[VIEW[0], null], [VIEW[1], null], [null, VIEW[2]], [null, VIEW[3]]].forEach(function (e) {
          var x, y;
          if (e[0] != null) { if (Math.abs(bb) < 1e-12) return; x = e[0]; y = -(a * x + c) / bb; }
          else { if (Math.abs(a) < 1e-12) return; y = e[1]; x = -(bb * y + c) / a; }
          if (x >= VIEW[0] - 1e-9 && x <= VIEW[1] + 1e-9 && y >= VIEW[2] - 1e-9 && y <= VIEW[3] + 1e-9) ends.push([x, y]);
        });
        if (ends.length < 2) return;
        var p = px(ends[0][0], ends[0][1]), q = px(ends[1][0], ends[1][1]);
        ctx.save(); ctx.strokeStyle = color; ctx.lineWidth = width; ctx.setLineDash(dash);
        ctx.beginPath(); ctx.moveTo(p[0], p[1]); ctx.lineTo(q[0], q[1]); ctx.stroke(); ctx.restore();
      }
      line(F0, T.muted, [6, 5], 1.5);
      line(F, T.accent, [], 2.5);
      // class means
      var mp = [0, 0], mm = [0, 0], np = 0, nm = 0;
      pts.forEach(function (p) { if (p[2] > 0) { mp[0] += p[0]; mp[1] += p[1]; np++; } else { mm[0] += p[0]; mm[1] += p[1]; nm++; } });
      if (np && nm) {
        mp = [mp[0] / np, mp[1] / np]; mm = [mm[0] / nm, mm[1] / nm];
        LA.arrow(ctx, px(mm[0], mm[1]), px(mp[0], mp[1]), T.star, 2);
      }
      // points
      var errs = 0, flips = [];
      pts.forEach(function (p, i) {
        var a = px(p[0], p[1]);
        var s = F ? F.w[0] * p[0] + F.w[1] * p[1] + F.b : 0, s0 = F0 ? F0.w[0] * p[0] + F0.w[1] * p[1] + F0.b : 0;
        var wrong = F && (s > 0 ? 1 : -1) !== p[2];
        if (wrong) errs++;
        if (F && F0 && (s > 0) !== (s0 > 0)) flips.push(i + 1);
        ctx.fillStyle = p[2] > 0 ? T.bad : T.accent2;
        ctx.beginPath();
        if (p[2] > 0) ctx.arc(a[0], a[1], 5.5, 0, 2 * Math.PI); else ctx.rect(a[0] - 5, a[1] - 5, 10, 10);
        ctx.fill();
        if (wrong) { ctx.strokeStyle = T.fg; ctx.lineWidth = 1.5; ctx.beginPath(); ctx.arc(a[0], a[1], 10, 0, 2 * Math.PI); ctx.stroke(); }
        ctx.fillStyle = T.fg; ctx.textAlign = "left"; ctx.fillText(String(i + 1), a[0] + 7, a[1] - 6);
      });

      var lines = [];
      if (!F) lines.push("The system is singular for this data and λ = 0. Increase λ.");
      else {
        var nw = Math.hypot(F.w[0], F.w[1]), ybar = (np - nm) / pts.length, ang = NaN;
        if (np && nm) {
          var d = [mp[0] - mm[0], mp[1] - mm[1]], nd = Math.hypot(d[0], d[1]);
          if (nw > 0 && nd > 0) ang = Math.acos(Math.max(-1, Math.min(1, (F.w[0] * d[0] + F.w[1] * d[1]) / (nw * nd)))) * 180 / Math.PI;
        }
        lines.push("λ = " + LA.fmt(L, 4) + (penB ? "  (bias penalized too)" : "") + "   w = (" + LA.fmt(F.w[0], 4) + ", " + LA.fmt(F.w[1], 4) + ")   b = " + LA.fmt(F.b, 4));
        lines.push("‖w‖ = " + LA.fmt(nw, 4) + "   angle between w and (mean faulty − mean fine) = " + LA.fmt(ang, 2) + "°");
        lines.push("training errors: " + errs + " of " + pts.length + "   ȳ = " + LA.fmt(ybar, 4) + (Math.abs(ybar) < 1e-12 ? " (equal classes)" : ybar < 0 ? " (more fine machines)" : " (more faulty machines)"));
        lines.push(flips.length ? "decisions changed from λ = 0: point" + (flips.length > 1 ? "s " : " ") + flips.join(", ") : "same decisions as λ = 0");
      }
      out.textContent = lines.join("\n");
    }

    el("lam").addEventListener("input", function () { lamExact = null; draw(); });
    root.querySelectorAll("[data-l]").forEach(function (bt) {
      bt.addEventListener("click", function () { lamExact = +bt.getAttribute("data-l"); el("lam").value = posOf(lamExact); draw(); });
    });
    el("penb").addEventListener("change", draw);
    el("set").addEventListener("change", function () { pts = SETS[el("set").value].P.map(function (p) { return p.slice(); }); draw(); });
    el("reset").addEventListener("click", function () {
      el("set").value = "mach"; pts = MACH.map(function (p) { return p.slice(); });
      el("penb").checked = false; lamExact = 0; el("lam").value = 0; draw();
    });
    canvas.addEventListener("click", function (e) {
      if (!geo) return;
      var r = canvas.getBoundingClientRect(), x = (e.clientX - r.left - geo.ox) / geo.sc, y = (geo.oy - (e.clientY - r.top)) / geo.sc;
      if (x < VIEW[0] || x > VIEW[1] || y < VIEW[2] || y > VIEW[3]) return;
      pts.push([Math.round(x * 10) / 10, Math.round(y * 10) / 10, +el("cls").value]);
      draw();
    });
    var rt; window.addEventListener("resize", function () { clearTimeout(rt); rt = setTimeout(draw, 80); });
    LA.onThemeChange(draw);
    draw();
  }

  document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll(".demo-lscb").forEach(build);
  });
})();
