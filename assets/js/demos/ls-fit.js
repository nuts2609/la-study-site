/* Interactive least-squares fitting demo.
   <div class="demo demo-ls" data-preset="line|hinge|validation"></div>
   Drag points, click empty space to add, double-click (or right-click) a point to remove.
   Models: polynomial (degree 0–8) or continuous piecewise-linear via hinge features.
   Optional ridge penalty λ (intercept never penalised), residual segments, leverage
   highlight, and a train/validation split (every third point held out). */
(function () {
  "use strict";
  var LA = window.LA;

  var PRESETS = {
    line: {
      title: "Line fitting, residuals and leverage",
      help: "Drag points. Click empty space to add a point — try adding one far to the right and watch the slope and its leverage. Double-click (or right-click) a point to delete it.",
      view: [-3, 10, -1, 9],
      pts: [[-2, 0.8], [-1, 2.1], [0, 2.9], [1, 4.2], [2, 5.0]],
      model: "poly", deg: 1, knots: [], lam: 0, res: true, lev: true, split: false
    },
    hinge: {
      title: "Piecewise-linear fits with movable knots",
      help: "Drag the dashed knot handles along the bottom edge and watch the SSE. Where is it smallest? Add knots with the selector; drag points to change the data.",
      view: [-0.3, 4.3, 0, 5],
      pts: [[0, 1.1], [0.5, 1.9], [1, 3.05], [1.5, 4.0], [2, 3.7], [2.5, 3.6], [3, 3.15], [3.5, 3.05], [4, 2.75]],
      model: "hinge", deg: 1, knots: [1.0], lam: 0, res: true, lev: false, split: false
    },
    validation: {
      title: "Training vs validation error as the degree grows",
      help: "Hollow points are held out for validation (every third point). Raise the degree and compare the two errors. Then turn on a small λ at high degree.",
      view: [-0.05, 1.45, -1.7, 1.7],
      pts: [[0, 0.08], [0.1, 0.31], [0.2, 0.76], [0.3, 0.84], [0.4, 1.04], [0.5, 0.87], [0.6, 0.54], [0.7, 0.38],
            [0.8, -0.13], [0.9, -0.37], [1.0, -0.84], [1.1, -0.89], [1.2, -0.98], [1.3, -0.93], [1.4, -0.55]],
      model: "poly", deg: 3, knots: [], lam: 0, res: false, lev: false, split: true
    }
  };

  function lamFromSlider(v) { return v <= 0 ? 0 : Math.pow(10, -3 + 6 * v / 100); }

  function niceStep(range, target) {
    var raw = range / target, p = Math.pow(10, Math.floor(Math.log10(raw))), m = raw / p;
    return (m < 1.5 ? 1 : m < 3.5 ? 2 : m < 7.5 ? 5 : 10) * p;
  }

  function make(root) {
    var P = PRESETS[root.getAttribute("data-preset")] || PRESETS.line;
    var S;
    function resetState() {
      S = { pts: P.pts.map(function (p) { return { x: p[0], y: p[1] }; }), model: P.model, deg: P.deg,
            knots: P.knots.slice(), lamV: 0, res: P.res, lev: P.lev, split: P.split };
    }
    resetState();
    var view = P.view;

    root.innerHTML =
      '<p class="demo-title"></p><p class="demo-help"></p>' +
      '<canvas aria-label="Interactive least-squares plot"></canvas>' +
      '<div class="demo-controls">' +
      '<label>Model <select data-k="model"><option value="poly">Polynomial</option><option value="hinge">Piecewise linear (hinge)</option></select></label>' +
      '<label data-show="poly">Degree <select data-k="deg"></select></label>' +
      '<label data-show="hinge">Knots <select data-k="nk"><option>1</option><option>2</option><option>3</option></select></label>' +
      '<label>λ <input type="range" min="0" max="100" step="1" data-k="lam"><span data-o="lam"></span></label>' +
      '<label><input type="checkbox" data-k="res"> residuals</label>' +
      '<label><input type="checkbox" data-k="lev"> leverage</label>' +
      '<label><input type="checkbox" data-k="split"> validation split</label>' +
      '<button type="button" data-k="reset">Reset</button>' +
      '</div><div class="demo-readout" aria-live="polite"></div>';
    root.querySelector(".demo-title").textContent = P.title;
    root.querySelector(".demo-help").textContent = P.help;
    var canvas = root.querySelector("canvas");
    var readout = root.querySelector(".demo-readout");
    var q = function (k) { return root.querySelector('[data-k="' + k + '"]'); };
    var degSel = q("deg");
    for (var d = 0; d <= 8; d++) { var o = document.createElement("option"); o.value = o.textContent = d; degSel.appendChild(o); }

    function syncControls() {
      q("model").value = S.model;
      degSel.value = S.deg;
      q("nk").value = Math.max(1, S.knots.length);
      q("lam").value = S.lamV;
      root.querySelector('[data-o="lam"]').textContent = " " + (S.lamV ? LA.fmt(lamFromSlider(S.lamV), 3) : "0");
      q("res").checked = S.res; q("lev").checked = S.lev; q("split").checked = S.split;
      root.querySelectorAll("[data-show]").forEach(function (e) { e.hidden = e.getAttribute("data-show") !== S.model; });
    }

    // ----- model
    var cx = (view[0] + view[1]) / 2, hx = (view[1] - view[0]) / 2;
    function features(x) {
      var f = [];
      if (S.model === "poly") {
        var s = (x - cx) / hx, v = 1;
        for (var k = 0; k <= S.deg; k++) { f.push(v); v *= s; }
      } else {
        f.push(1, x);
        S.knots.forEach(function (kn) { f.push(Math.max(x - kn, 0)); });
      }
      return f;
    }
    function isVal(i) { return S.split && i % 3 === 1; }

    var fit = null;
    function compute() {
      var tr = [], va = [];
      S.pts.forEach(function (p, i) { (isVal(i) ? va : tr).push(i); });
      var A = tr.map(function (i) { return features(S.pts[i].x); });
      var y = tr.map(function (i) { return S.pts[i].y; });
      var p = features(0).length, lam = lamFromSlider(S.lamV);
      var pen = []; for (var k = 0; k < p; k++) pen.push(k === 0 ? 0 : lam);
      var r = tr.length ? LA.rls(A, y, pen) : null;
      fit = { ok: !!r, tr: tr, va: va, p: p, lam: lam };
      if (!r) return;
      fit.x = r.x;
      fit.f = function (x) { return LA.dot(features(x), r.x); };
      var sse = 0;
      tr.forEach(function (i) { var e = S.pts[i].y - fit.f(S.pts[i].x); sse += e * e; });
      fit.sse = sse;
      fit.mseTr = sse / tr.length;
      if (va.length) {
        var sv = 0;
        va.forEach(function (i) { var e = S.pts[i].y - fit.f(S.pts[i].x); sv += e * e; });
        fit.mseVa = sv / va.length;
      }
      var h = LA.leverage(A, r.G), best = 0;
      h.forEach(function (v, k) { if (v > h[best]) best = k; });
      fit.lev = h; fit.levMax = tr[best]; fit.levVal = h[best];
      var nrm = 0; for (k = 1; k < p; k++) nrm += r.x[k] * r.x[k];
      fit.norm = Math.sqrt(nrm);
    }

    // ----- drawing
    var dims, ctx, pad = { l: 36, r: 10, t: 10, b: 26 };
    function X(x) { return pad.l + (x - view[0]) / (view[1] - view[0]) * (dims.w - pad.l - pad.r); }
    function Y(y) { return pad.t + (view[3] - y) / (view[3] - view[2]) * (dims.h - pad.t - pad.b); }
    function invX(px) { return view[0] + (px - pad.l) / (dims.w - pad.l - pad.r) * (view[1] - view[0]); }
    function invY(py) { return view[3] - (py - pad.t) / (dims.h - pad.t - pad.b) * (view[3] - view[2]); }

    function draw() {
      var f = LA.fitCanvas(canvas, 0.58, 420);
      dims = f; ctx = f.ctx;
      var T = LA.theme();
      ctx.clearRect(0, 0, f.w, f.h);
      ctx.font = "11px system-ui, sans-serif";
      // grid
      var sx = niceStep(view[1] - view[0], 8), sy = niceStep(view[3] - view[2], 6), v;
      ctx.strokeStyle = T.grid; ctx.fillStyle = T.muted; ctx.lineWidth = 1;
      for (v = Math.ceil(view[0] / sx) * sx; v <= view[1] + 1e-9; v += sx) {
        ctx.beginPath(); ctx.moveTo(X(v), pad.t); ctx.lineTo(X(v), f.h - pad.b); ctx.stroke();
        ctx.textAlign = "center"; ctx.fillText(+v.toFixed(6) + "", X(v), f.h - 8);
      }
      for (v = Math.ceil(view[2] / sy) * sy; v <= view[3] + 1e-9; v += sy) {
        ctx.beginPath(); ctx.moveTo(pad.l, Y(v)); ctx.lineTo(f.w - pad.r, Y(v)); ctx.stroke();
        ctx.textAlign = "right"; ctx.fillText(+v.toFixed(6) + "", pad.l - 4, Y(v) + 4);
      }
      ctx.strokeStyle = T.muted;
      if (view[2] < 0 && view[3] > 0) { ctx.beginPath(); ctx.moveTo(pad.l, Y(0)); ctx.lineTo(f.w - pad.r, Y(0)); ctx.stroke(); }
      if (view[0] < 0 && view[1] > 0) { ctx.beginPath(); ctx.moveTo(X(0), pad.t); ctx.lineTo(X(0), f.h - pad.b); ctx.stroke(); }

      ctx.save();
      ctx.beginPath(); ctx.rect(pad.l, pad.t, f.w - pad.l - pad.r, f.h - pad.t - pad.b); ctx.clip();
      // knots
      if (S.model === "hinge") {
        ctx.setLineDash([5, 4]); ctx.strokeStyle = T.star; ctx.lineWidth = 1.5;
        S.knots.forEach(function (k) { ctx.beginPath(); ctx.moveTo(X(k), pad.t); ctx.lineTo(X(k), f.h - pad.b); ctx.stroke(); });
        ctx.setLineDash([]);
      }
      if (fit && fit.ok) {
        // residuals
        if (S.res) {
          ctx.strokeStyle = T.accent2; ctx.lineWidth = 2;
          S.pts.forEach(function (p, i) {
            if (isVal(i)) return;
            ctx.beginPath(); ctx.moveTo(X(p.x), Y(p.y)); ctx.lineTo(X(p.x), Y(fit.f(p.x))); ctx.stroke();
          });
        }
        // curve
        ctx.strokeStyle = T.accent; ctx.lineWidth = 2.5; ctx.beginPath();
        for (var i = 0; i <= 400; i++) {
          var xx = view[0] + (view[1] - view[0]) * i / 400, yy = fit.f(xx);
          if (i === 0) ctx.moveTo(X(xx), Y(yy)); else ctx.lineTo(X(xx), Y(yy));
        }
        ctx.stroke();
      }
      // points
      S.pts.forEach(function (p, i) {
        ctx.beginPath(); ctx.arc(X(p.x), Y(p.y), 5, 0, 2 * Math.PI);
        if (isVal(i)) { ctx.fillStyle = T.bg; ctx.fill(); ctx.strokeStyle = T.fg; ctx.lineWidth = 2; ctx.stroke(); }
        else { ctx.fillStyle = T.fg; ctx.fill(); }
      });
      // leverage
      if (S.lev && fit && fit.ok && fit.levMax != null) {
        var pm = S.pts[fit.levMax];
        ctx.strokeStyle = T.star; ctx.lineWidth = 2.5;
        ctx.beginPath(); ctx.arc(X(pm.x), Y(pm.y), 11, 0, 2 * Math.PI); ctx.stroke();
        ctx.fillStyle = T.star; ctx.textAlign = "left"; ctx.font = "bold 12px system-ui, sans-serif";
        ctx.fillText("h = " + fit.levVal.toFixed(2), X(pm.x) + 14, Y(pm.y) - 8);
      }
      ctx.restore();
      // knot handles (outside clip so they're grabbable at the bottom edge)
      if (S.model === "hinge") {
        ctx.fillStyle = T.star;
        S.knots.forEach(function (k) {
          var px = X(k), py = f.h - pad.b;
          ctx.beginPath(); ctx.moveTo(px, py - 12); ctx.lineTo(px - 7, py); ctx.lineTo(px + 7, py); ctx.closePath(); ctx.fill();
        });
      }
      writeReadout();
    }

    function writeReadout() {
      var L = [];
      if (!fit || !fit.ok) {
        readout.innerHTML = '<span class="warn">No unique fit: you need more (distinct) training points than parameters, or λ &gt; 0.</span>';
        return;
      }
      var lam = fit.lam;
      L.push("parameters p = " + fit.p + "   training points n = " + fit.tr.length + (fit.va.length ? "   validation points = " + fit.va.length : ""));
      if (S.model === "poly" && S.deg === 1) {
        var slope = fit.x[1] / hx, icpt = fit.x[0] - fit.x[1] * cx / hx;
        L.push("fitted line: y = " + LA.fmt(icpt) + " + " + LA.fmt(slope) + " t");
      } else if (S.model === "hinge") {
        var sl = [fit.x[1]];
        for (var k = 2; k < fit.x.length; k++) sl.push(sl[sl.length - 1] + fit.x[k]);
        L.push("α = " + LA.fmt(fit.x[0]) + "   β = " + LA.fmt(fit.x[1]) + "   γ = [" + fit.x.slice(2).map(function (g) { return LA.fmt(g); }).join(", ") + "]");
        L.push("segment slopes: " + sl.map(function (s) { return LA.fmt(s); }).join(" → ") +
               "   knots at " + S.knots.map(function (k) { return k.toFixed(2); }).join(", "));
      } else if (S.model === "poly") {
        L.push("coefficients use the scaled variable s = (t − " + LA.fmt(cx, 2) + ") / " + LA.fmt(hx, 2));
      }
      L.push("SSE (train) = " + LA.fmt(fit.sse, 4) + "   MSE train = " + LA.fmt(fit.mseTr, 4) +
             (fit.mseVa != null ? "   MSE validation = " + LA.fmt(fit.mseVa, 4) : ""));
      L.push("λ = " + (lam ? LA.fmt(lam, 3) : "0") + "   ‖coefficients except intercept‖ = " + LA.fmt(fit.norm, 4));
      if (S.lev) L.push("max leverage h = " + LA.fmt(fit.levVal, 3) + " at t = " + LA.fmt(S.pts[fit.levMax].x, 2) +
                         "   (leverages sum to p = " + fit.p + " when λ = 0)");
      readout.textContent = L.join("\n");
    }

    function update() { syncControls(); compute(); draw(); }

    // ----- interaction
    var drag = null;
    function pos(e) { var r = canvas.getBoundingClientRect(); return { x: e.clientX - r.left, y: e.clientY - r.top }; }
    function nearestPoint(m) {
      var best = -1, bd = 12;
      S.pts.forEach(function (p, i) { var d = Math.hypot(X(p.x) - m.x, Y(p.y) - m.y); if (d < bd) { bd = d; best = i; } });
      return best;
    }
    function nearestKnot(m) {
      if (S.model !== "hinge") return -1;
      var best = -1, bd = 9;
      S.knots.forEach(function (k, i) { var d = Math.abs(X(k) - m.x); if (d < bd && m.y > dims.h - pad.b - 18) { bd = d; best = i; } });
      if (best < 0) S.knots.forEach(function (k, i) { var d = Math.abs(X(k) - m.x); if (d < 5) best = i; });
      return best;
    }
    canvas.addEventListener("pointerdown", function (e) {
      if (e.button === 2) return;
      var m = pos(e), i = nearestPoint(m), k = nearestKnot(m);
      if (k >= 0 && (i < 0 || m.y > dims.h - pad.b - 18)) drag = { knot: k };
      else if (i >= 0) drag = { pt: i };
      else {
        if (m.x < pad.l || m.x > dims.w - pad.r || m.y < pad.t || m.y > dims.h - pad.b) return;
        S.pts.push({ x: invX(m.x), y: invY(m.y) });
        drag = { pt: S.pts.length - 1 };
        compute(); draw();
      }
      canvas.setPointerCapture(e.pointerId);
      e.preventDefault();
    });
    canvas.addEventListener("pointermove", function (e) {
      if (!drag) return;
      var m = pos(e);
      var x = Math.min(view[1], Math.max(view[0], invX(m.x)));
      if (drag.knot != null) S.knots[drag.knot] = x;
      else { S.pts[drag.pt].x = x; S.pts[drag.pt].y = Math.min(view[3], Math.max(view[2], invY(m.y))); }
      compute(); draw();
    });
    function end() { drag = null; }
    canvas.addEventListener("pointerup", end);
    canvas.addEventListener("pointercancel", end);
    function removeAt(e) {
      var i = nearestPoint(pos(e));
      if (i >= 0) { S.pts.splice(i, 1); compute(); draw(); }
    }
    canvas.addEventListener("dblclick", removeAt);
    canvas.addEventListener("contextmenu", function (e) { e.preventDefault(); removeAt(e); });

    root.addEventListener("input", function (e) {
      var k = e.target.getAttribute("data-k");
      if (!k) return;
      if (k === "model") {
        S.model = e.target.value;
        if (S.model === "hinge" && !S.knots.length) S.knots = [(view[0] + view[1]) / 2];
      } else if (k === "deg") S.deg = +e.target.value;
      else if (k === "nk") {
        var n = +e.target.value, a = view[0], b = view[1];
        S.knots = [];
        for (var j = 1; j <= n; j++) S.knots.push(a + (b - a) * j / (n + 1));
      } else if (k === "lam") S.lamV = +e.target.value;
      else if (k === "res" || k === "lev" || k === "split") S[k] = e.target.checked;
      update();
    });
    q("reset").addEventListener("click", function () { resetState(); update(); });

    var rt;
    window.addEventListener("resize", function () { clearTimeout(rt); rt = setTimeout(draw, 80); });
    LA.onThemeChange(draw);
    update();
  }

  document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll(".demo-ls").forEach(make);
  });
})();
