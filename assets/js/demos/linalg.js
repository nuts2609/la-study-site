/* Tiny dense linear-algebra helpers for the demos (small sizes only). */
(function () {
  "use strict";

  // Cholesky solve of symmetric positive definite M x = v. Returns null if M is not SPD.
  function cholSolve(M, v) {
    var n = M.length, L = [], i, j, k, s;
    for (i = 0; i < n; i++) L.push(new Array(n).fill(0));
    var scale = 0;
    for (i = 0; i < n; i++) scale = Math.max(scale, Math.abs(M[i][i]));
    var tiny = 1e-12 * (scale || 1);
    for (i = 0; i < n; i++) {
      for (j = 0; j <= i; j++) {
        s = M[i][j];
        for (k = 0; k < j; k++) s -= L[i][k] * L[j][k];
        if (i === j) {
          if (s <= tiny) return null;
          L[i][i] = Math.sqrt(s);
        } else {
          L[i][j] = s / L[j][j];
        }
      }
    }
    var y = new Array(n), x = new Array(n);
    for (i = 0; i < n; i++) { s = v[i]; for (k = 0; k < i; k++) s -= L[i][k] * y[k]; y[i] = s / L[i][i]; }
    for (i = n - 1; i >= 0; i--) { s = y[i]; for (k = i + 1; k < n; k++) s -= L[k][i] * x[k]; x[i] = s / L[i][i]; }
    return x;
  }

  // Normal matrix A^T A + diag(pen) and A^T y.
  function normal(A, y, pen) {
    var m = A.length, n = m ? A[0].length : 0, G = [], g = new Array(n).fill(0), i, j, k;
    for (i = 0; i < n; i++) G.push(new Array(n).fill(0));
    for (k = 0; k < m; k++) {
      for (i = 0; i < n; i++) {
        g[i] += A[k][i] * y[k];
        for (j = 0; j <= i; j++) G[i][j] += A[k][i] * A[k][j];
      }
    }
    for (i = 0; i < n; i++) for (j = 0; j < i; j++) G[j][i] = G[i][j];
    if (pen) for (i = 0; i < n; i++) G[i][i] += pen[i];
    return { G: G, g: g };
  }

  // Regularized least squares: minimize ||A x - y||^2 + sum pen_i x_i^2.
  function rls(A, y, pen) {
    var N = normal(A, y, pen);
    var x = cholSolve(N.G, N.g);
    return x ? { x: x, G: N.G } : null;
  }

  // Leverage h_i = a_i^T G^{-1} a_i for each row of A.
  function leverage(A, G) {
    return A.map(function (row) {
      var z = cholSolve(G, row);
      if (!z) return NaN;
      var s = 0;
      for (var i = 0; i < row.length; i++) s += row[i] * z[i];
      return s;
    });
  }

  function dot(a, b) { var s = 0; for (var i = 0; i < a.length; i++) s += a[i] * b[i]; return s; }
  function matVec(A, x) { return A.map(function (r) { return dot(r, x); }); }

  // Read theme colours from CSS custom properties.
  function theme() {
    var cs = getComputedStyle(document.documentElement);
    function v(n) { return cs.getPropertyValue(n).trim(); }
    return { bg: v("--bg"), fg: v("--fg"), muted: v("--muted"), grid: v("--grid"), border: v("--border"),
             accent: v("--accent"), accent2: v("--accent-2"), good: v("--good"), bad: v("--bad"), star: v("--star") };
  }

  // Size a canvas for crisp HiDPI drawing; returns 2D context in CSS pixels.
  function fitCanvas(canvas, aspect, maxH) {
    var w = canvas.clientWidth || canvas.parentElement.clientWidth || 600;
    var h = Math.min(maxH || 400, Math.round(w * aspect));
    var dpr = window.devicePixelRatio || 1;
    canvas.style.height = h + "px";
    canvas.width = Math.round(w * dpr);
    canvas.height = Math.round(h * dpr);
    var ctx = canvas.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    return { ctx: ctx, w: w, h: h };
  }

  function fmt(x, d) {
    if (x == null || isNaN(x)) return "—";
    if (d == null) d = 3;
    var a = Math.abs(x);
    if (a !== 0 && (a >= 1e5 || a < 1e-3)) return x.toExponential(2);
    return x.toFixed(d);
  }

  function onThemeChange(fn) {
    if (window.matchMedia) {
      var mq = window.matchMedia("(prefers-color-scheme: dark)");
      if (mq.addEventListener) mq.addEventListener("change", fn);
    }
  }

  window.LA = { cholSolve: cholSolve, normal: normal, rls: rls, leverage: leverage, dot: dot,
                matVec: matVec, theme: theme, fitCanvas: fitCanvas, fmt: fmt, onThemeChange: onThemeChange };
})();
