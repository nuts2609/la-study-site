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

  // General square solve M x = v by Gaussian elimination with partial pivoting.
  // Returns null when M is (numerically) singular.
  function solve(M, v) {
    var n = M.length, A = M.map(function (r, i) { return r.slice().concat([v[i]]); }), i, j, k;
    var scale = 0;
    for (i = 0; i < n; i++) for (j = 0; j < n; j++) scale = Math.max(scale, Math.abs(M[i][j]));
    for (k = 0; k < n; k++) {
      var p = k;
      for (i = k + 1; i < n; i++) if (Math.abs(A[i][k]) > Math.abs(A[p][k])) p = i;
      if (Math.abs(A[p][k]) <= 1e-10 * (scale || 1)) return null;
      var t = A[k]; A[k] = A[p]; A[p] = t;
      for (i = k + 1; i < n; i++) {
        var f = A[i][k] / A[k][k];
        for (j = k; j <= n; j++) A[i][j] -= f * A[k][j];
      }
    }
    var x = new Array(n);
    for (i = n - 1; i >= 0; i--) {
      var s = A[i][n];
      for (j = i + 1; j < n; j++) s -= A[i][j] * x[j];
      x[i] = s / A[i][i];
    }
    return x;
  }

  // Eigen-decomposition of a symmetric 2x2 matrix: l1 >= l2, unit eigenvectors v1, v2.
  function eigSym2(G) {
    var a = G[0][0], b = G[0][1], d = G[1][1];
    var tr = a + d, det = a * d - b * b, disc = Math.sqrt(Math.max(tr * tr / 4 - det, 0));
    var l1 = tr / 2 + disc, l2 = tr / 2 - disc, v1;
    if (Math.abs(b) > 1e-14) v1 = [l1 - d, b]; else v1 = a >= d ? [1, 0] : [0, 1];
    var nv = Math.hypot(v1[0], v1[1]); v1 = [v1[0] / nv, v1[1] / nv];
    return { l1: l1, l2: l2, v1: v1, v2: [-v1[1], v1[0]] };
  }

  // Contours of q(x) = (x - c)^T G (x - c) at the given values of sqrt(q).
  // toPx maps a point [x, y] to canvas pixels. A (near-)singular G gives parallel lines.
  function quadContours(ctx, G, c, roots, toPx, color, width) {
    var E = eigSym2(G);
    ctx.strokeStyle = color; ctx.lineWidth = width || 1;
    roots.forEach(function (r) {
      ctx.beginPath();
      if (E.l2 > 1e-9 * Math.max(E.l1, 1e-12)) {
        for (var k = 0; k <= 96; k++) {
          var th = 2 * Math.PI * k / 96, a1 = r * Math.cos(th) / Math.sqrt(E.l1), a2 = r * Math.sin(th) / Math.sqrt(E.l2);
          var p = toPx([c[0] + a1 * E.v1[0] + a2 * E.v2[0], c[1] + a1 * E.v1[1] + a2 * E.v2[1]]);
          if (k === 0) ctx.moveTo(p[0], p[1]); else ctx.lineTo(p[0], p[1]);
        }
      } else {
        [-1, 1].forEach(function (sg) {
          var off = sg * r / Math.sqrt(E.l1), p0 = [c[0] + off * E.v1[0], c[1] + off * E.v1[1]];
          var a = toPx([p0[0] - 100 * E.v2[0], p0[1] - 100 * E.v2[1]]), b = toPx([p0[0] + 100 * E.v2[0], p0[1] + 100 * E.v2[1]]);
          ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]);
        });
      }
      ctx.stroke();
    });
  }

  // Euclidean projection onto the probability simplex {w >= 0, sum w = 1}.
  function projSimplex(v) {
    var u = v.slice().sort(function (a, b) { return b - a; }), css = 0, tau = 0;
    for (var k = 0; k < u.length; k++) {
      css += u[k];
      var t = (css - 1) / (k + 1);
      if (u[k] - t > 0) tau = t;
    }
    return v.map(function (x) { return Math.max(x - tau, 0); });
  }

  // Largest eigenvalue of a symmetric positive semidefinite matrix (power iteration).
  function lambdaMax(Q) {
    var n = Q.length, x = new Array(n).fill(1), l = 0;
    for (var it = 0; it < 200; it++) {
      var y = matVec(Q, x), ny = Math.sqrt(dot(y, y));
      if (ny === 0) return 0;
      l = ny / Math.sqrt(dot(x, x));
      x = y.map(function (v) { return v / ny; });
    }
    return l;
  }

  // Draw an arrow from p to q (pixel coordinates).
  function arrow(ctx, p, q, color, width) {
    var dx = q[0] - p[0], dy = q[1] - p[1], L = Math.hypot(dx, dy);
    if (L < 1) return;
    var ux = dx / L, uy = dy / L, h = Math.min(9, L * 0.4);
    ctx.strokeStyle = color; ctx.fillStyle = color; ctx.lineWidth = width || 2;
    ctx.beginPath(); ctx.moveTo(p[0], p[1]); ctx.lineTo(q[0] - ux * h * 0.8, q[1] - uy * h * 0.8); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(q[0], q[1]);
    ctx.lineTo(q[0] - ux * h - uy * h * 0.5, q[1] - uy * h + ux * h * 0.5);
    ctx.lineTo(q[0] - ux * h + uy * h * 0.5, q[1] - uy * h - ux * h * 0.5);
    ctx.closePath(); ctx.fill();
  }


  function transpose(A) { return A[0].map(function (_, j) { return A.map(function (r) { return r[j]; }); }); }

  // Thin SVD by one-sided Jacobi (Hestenes) rotations. Small dense matrices only.
  // Returns { U: m x r, s: r (descending), V: n x r } with r = min(m, n) and A = U diag(s) V^T.
  function svd(A) {
    var m = A.length, n = A[0].length, i, j, p, q, k;
    if (m < n) { var r = svd(transpose(A)); return { U: r.V, s: r.s, V: r.U }; }
    var W = A.map(function (row) { return row.slice(); }), V = [];
    for (i = 0; i < n; i++) { V.push(new Array(n).fill(0)); V[i][i] = 1; }
    for (var sweep = 0; sweep < 80; sweep++) {
      var rotated = false;
      for (p = 0; p < n - 1; p++) for (q = p + 1; q < n; q++) {
        var al = 0, be = 0, ga = 0;
        for (i = 0; i < m; i++) { al += W[i][p] * W[i][p]; be += W[i][q] * W[i][q]; ga += W[i][p] * W[i][q]; }
        if (Math.abs(ga) <= 1e-15 * Math.sqrt(al * be) || ga === 0) continue;
        rotated = true;
        var ze = (be - al) / (2 * ga), t = (ze >= 0 ? 1 : -1) / (Math.abs(ze) + Math.sqrt(1 + ze * ze));
        var c = 1 / Math.sqrt(1 + t * t), sn = c * t;
        for (i = 0; i < m; i++) { var wp = W[i][p], wq = W[i][q]; W[i][p] = c * wp - sn * wq; W[i][q] = sn * wp + c * wq; }
        for (i = 0; i < n; i++) { var vp = V[i][p], vq = V[i][q]; V[i][p] = c * vp - sn * vq; V[i][q] = sn * vp + c * vq; }
      }
      if (!rotated) break;
    }
    var sv = [];
    for (j = 0; j < n; j++) { var nn = 0; for (i = 0; i < m; i++) nn += W[i][j] * W[i][j]; sv.push(Math.sqrt(nn)); }
    var order = sv.map(function (_, j) { return j; }).sort(function (a, b) { return sv[b] - sv[a]; });
    var U = [], Vs = [], ss = order.map(function (j) { return sv[j]; });
    for (i = 0; i < m; i++) U.push(order.map(function (j) { return sv[j] > 1e-300 ? W[i][j] / sv[j] : 0; }));
    for (i = 0; i < n; i++) Vs.push(order.map(function (j) { return V[i][j]; }));
    return { U: U, s: ss, V: Vs };
  }

  window.LA = { cholSolve: cholSolve, normal: normal, rls: rls, leverage: leverage, dot: dot,
                matVec: matVec, theme: theme, fitCanvas: fitCanvas, fmt: fmt, onThemeChange: onThemeChange,
                solve: solve, eigSym2: eigSym2, quadContours: quadContours, projSimplex: projSimplex,
                lambdaMax: lambdaMax, arrow: arrow, transpose: transpose, svd: svd };
})();
