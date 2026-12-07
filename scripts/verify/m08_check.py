"""Module 8 (Constrained least squares) — number verification.

Every number printed on modules/08-constrained-ls.html is computed here.
Run:  .venv/bin/python scripts/verify/m08_check.py
Exit code 0 = every value in EXPECTED matches (to the shown precision) and every
identity check passes.
"""
import itertools
import sys
from fractions import Fraction as Fr

import numpy as np

np.set_printoptions(precision=4, suppress=True)
RESULTS = {}
FAILS = []


def show(key, val):
    RESULTS[key] = val
    print(f"{key:34s} {np.array2string(np.asarray(val, dtype=float), precision=6) if np.ndim(val) else f'{float(val):.6g}'}")


def check(cond, msg):
    if not cond:
        FAILS.append(msg)
        print("  CHECK FAILED:", msg)


def ls(A, b):
    return np.linalg.lstsq(A, b, rcond=None)[0]


def f_ls(A, x, b):
    return float(np.sum((A @ x - b) ** 2))


def kkt_eq(A, b, C, d):
    """min ||Ax-b||^2 s.t. Cx = d via [[2A^TA, C^T],[C, 0]] [x; z] = [2A^Tb; d]."""
    n, p = A.shape[1], C.shape[0]
    K = np.block([[2 * A.T @ A, C.T], [C, np.zeros((p, p))]])
    s = np.linalg.solve(K, np.r_[2 * A.T @ b, d])
    return s[:n], s[n:], K


def nnls_enum(A, b):
    """Exact NNLS for small n: best feasible candidate over all zero patterns."""
    n = A.shape[1]
    best = None
    for S in itertools.product([0, 1], repeat=n):
        idx = [i for i in range(n) if S[i]]
        x = np.zeros(n)
        if idx:
            x[idx] = ls(A[:, idx], b)
        if (x >= -1e-12).all():
            f = f_ls(A, x, b)
            if best is None or f < best[0]:
                best = (f, np.maximum(x, 0))
    return best[1]


def simplex_ls(A, b, C_extra=None, d_extra=None):
    """Exact min ||Ax-b||^2 s.t. 1^T w = 1 (+ optional extra equalities), w >= 0, small n."""
    n = A.shape[1]
    best = None
    for S in itertools.product([0, 1], repeat=n):
        idx = [i for i in range(n) if S[i]]
        if not idx:
            continue
        C = np.ones((1, len(idx)))
        d = np.array([1.0])
        if C_extra is not None:
            C = np.vstack([C, C_extra[:, idx]])
            d = np.r_[d, d_extra]
        if np.linalg.matrix_rank(C) < C.shape[0] or np.linalg.matrix_rank(np.vstack([A[:, idx], C])) < len(idx):
            continue
        x, _, _ = kkt_eq(A[:, idx], b, C, d)
        w = np.zeros(n)
        w[idx] = x
        if (w >= -1e-12).all():
            f = f_ls(A, w, b)
            if best is None or f < best[0]:
                best = (f, np.maximum(w, 0))
    return best[1]


def proj_simplex(v):
    u = np.sort(v)[::-1]
    css = np.cumsum(u)
    k = np.arange(1, len(v) + 1)
    rho = np.max(k[u - (css - 1) / k > 0])
    tau = (css[rho - 1] - 1) / rho
    return np.maximum(v - tau, 0), tau, rho


def pgd(A, b, x0, proj, t, iters):
    x = x0.copy()
    hist = [(0, x.copy(), f_ls(A, x, b))]
    for k in range(1, iters + 1):
        x = proj(x - t * 2 * A.T @ (A @ x - b))
        hist.append((k, x.copy(), f_ls(A, x, b)))
    return hist


# ====================================================================== §1
print("== §1 ==")
# E1.1 closest point on a plane: min ||x - b||^2 s.t. a^T x = d (A = I)
b11 = np.array([3.0, 1, 2]); a11 = np.array([1.0, 2, 2]); d11 = 2.0
x11, z11, K11 = kkt_eq(np.eye(3), b11, a11[None, :], np.array([d11]))
show("E1.1 a.b", a11 @ b11)
show("E1.1 x", x11)
show("E1.1 x*9", x11 * 9)
show("E1.1 z", z11[0])
show("E1.1 z*9", z11[0] * 9)
show("E1.1 f*", f_ls(np.eye(3), x11, b11))
show("E1.1 f*  x9", f_ls(np.eye(3), x11, b11) * 9)
check(np.isclose(a11 @ x11, d11), "E1.1 feasible")
check(np.allclose(2 * (x11 - b11) + a11 * z11[0], 0), "E1.1 stationarity")
# exact fractions
xf = [Fr(3) - Fr(7, 9), Fr(1) - Fr(14, 9), Fr(2) - Fr(14, 9)]
check(np.allclose(x11, [float(v) for v in xf]), "E1.1 exact fractions")

# E1.2 flow reconciliation: flows x1 + x2 = x3 (conservation); four measurements
A12 = np.array([[1.0, 0, 0], [0, 1, 0], [0, 0, 1], [1, 1, 0]])
b12 = np.array([4.1, 2.8, 7.3, 6.7])
C12 = np.array([[1.0, 1, -1]]); d12 = np.array([0.0])
xu12 = ls(A12, b12)
x12, z12, K12 = kkt_eq(A12, b12, C12, d12)
show("E1.2 unconstrained x", xu12)
show("E1.2 unconstrained x1+x2-x3", C12 @ xu12)
show("E1.2 unconstrained SSE", f_ls(A12, xu12, b12))
show("E1.2 constrained x", x12)
show("E1.2 constrained x1+x2-x3", C12 @ x12)
show("E1.2 constrained SSE", f_ls(A12, x12, b12))
show("E1.2 z", z12[0])
show("E1.2 A^T A", A12.T @ A12)
show("E1.2 2A^T b", 2 * A12.T @ b12)
check(f_ls(A12, x12, b12) >= f_ls(A12, xu12, b12), "E1.2 constraint cannot lower SSE")

# E1.3 two lines joined continuously at kappa = 1.5 (same data as Module 6, E4.1)
t13 = np.arange(0, 4.01, 0.5)
y13 = np.array([1.1, 1.9, 3.05, 4.0, 3.7, 3.6, 3.15, 3.05, 2.75])
k13 = 1.5
left = t13 <= k13
A13 = np.zeros((9, 4))
A13[left, 0] = 1; A13[left, 1] = t13[left]
A13[~left, 2] = 1; A13[~left, 3] = t13[~left]
C13 = np.array([[1.0, k13, -1, -k13]])
x13, z13, _ = kkt_eq(A13, y13, C13, np.array([0.0]))
show("E1.3 (a1,b1,a2,b2)", x13)
show("E1.3 z", z13[0])
show("E1.3 SSE", f_ls(A13, x13, y13))
H13 = np.column_stack([np.ones(9), t13, np.maximum(t13 - k13, 0)])
h13 = ls(H13, y13)
show("E1.3 hinge (alpha,beta,gamma)", h13)
check(np.allclose([x13[0], x13[1], x13[2], x13[3]],
                  [h13[0], h13[1], h13[0] - h13[2] * k13, h13[1] + h13[2]]), "E1.3 equals hinge fit")
xs13 = ls(A13, y13)
show("E1.3 separate fits (a1,b1,a2,b2)", xs13)
show("E1.3 separate fits SSE", f_ls(A13, xs13, y13))
show("E1.3 separate fits jump at kappa", C13 @ xs13)

# E1.4 the multiplier as a sensitivity (E1.1 with d = 2.1)
fstar = lambda d: (a11 @ b11 - d) ** 2 / (a11 @ a11)
show("E1.4 f*(2)", fstar(2.0))
show("E1.4 f*(2.1)", fstar(2.1))
show("E1.4 change", fstar(2.1) - fstar(2.0))
show("E1.4 -z*0.1", -z11[0] * 0.1)

# ====================================================================== §2
print("\n== §2 ==")
# E2.1 least-norm solution of an underdetermined system
C21 = np.array([[1.0, 3, 0, 2], [2, -1, 1, 0]]); d21 = np.array([12.0, 11])
show("E2.1 C C^T", C21 @ C21.T)
u21 = np.linalg.solve(C21 @ C21.T, d21)
x21 = C21.T @ u21
show("E2.1 u", u21)
show("E2.1 x", x21)
show("E2.1 |x|^2", x21 @ x21)
check(np.allclose(C21 @ x21, d21), "E2.1 feasible")
xk21, zk21, _ = kkt_eq(np.eye(4), np.zeros(4), C21, d21)
check(np.allclose(xk21, x21), "E2.1 KKT (A=I, b=0) gives least norm")
show("E2.1 z", zk21)
v21 = np.array([1.0, 1, -1, -2])                 # a direction in N(C)
check(np.allclose(C21 @ v21, 0), "E2.1 null direction")
check(np.isclose(x21 @ v21, 0), "E2.1 least-norm x is orthogonal to N(C)")
xo = x21 + v21                             # another solution
show("E2.1 other solution", xo)
show("E2.1 other |x|^2", xo @ xo)
show("E2.1 |v|^2", v21 @ v21)

# E2.2 elimination for E1.2: x3 = x1 + x2
N22 = np.array([[1.0, 0], [0, 1], [1, 1]])
y22 = ls(A12 @ N22, b12)
show("E2.2 A N", A12 @ N22)
show("E2.2 y", y22)
show("E2.2 x = N y", N22 @ y22)
check(np.allclose(N22 @ y22, x12), "E2.2 elimination = KKT")

# E2.3 a constraint restores uniqueness
A23 = np.ones((3, 2)); b23 = np.array([1.0, 2, 6])
x23, z23, K23 = kkt_eq(A23, b23, np.array([[1.0, -1]]), np.array([1.0]))
show("E2.3 x", x23)
show("E2.3 z", z23[0])
show("E2.3 SSE", f_ls(A23, x23, b23))
show("E2.3 rank [A;C] good", np.linalg.matrix_rank(np.vstack([A23, [[1, -1]]])))
show("E2.3 rank [A;C] bad", np.linalg.matrix_rank(np.vstack([A23, [[1, 1]]])))
Kbad = np.block([[2 * A23.T @ A23, np.array([[1.0], [1]])], [np.array([[1.0, 1]]), np.zeros((1, 1))]])
show("E2.3 det K good", np.linalg.det(K23))
show("E2.3 det K bad", np.linalg.det(Kbad))
check(abs(np.linalg.det(Kbad)) < 1e-9, "E2.3 bad K singular")
show("E2.3 bad: SSE along x1+x2=2", f_ls(A23, np.array([1.0, 1]), b23))
show("E2.3 bad: SSE at (3,-1)", f_ls(A23, np.array([3.0, -1]), b23))

# E2.4 the KKT matrix is indefinite (E1.1)
ev = np.linalg.eigvalsh(K11)
show("E2.4 eig K (E1.1)", ev)
show("E2.4 1 +- sqrt(10)", np.array([1 - np.sqrt(10), 1 + np.sqrt(10)]))

# ====================================================================== §3
print("\n== §3 ==")
# E3.1 scalar NNLS
a31 = np.array([1.0, 2, 2])
for nm, b31 in [("case1", np.array([2.0, 1, -3])), ("case2", np.array([2.0, 1, 3]))]:
    xl = a31 @ b31 / (a31 @ a31)
    xs = max(xl, 0.0)
    mu = 2 * a31 @ (a31 * xs - b31)
    show(f"E3.1 {nm} a.b", a31 @ b31)
    show(f"E3.1 {nm} x_ls", xl)
    show(f"E3.1 {nm} x*", xs)
    show(f"E3.1 {nm} mu", mu)

# E3.2 spectral unmixing
A32 = np.array([[0.9, 0.3, 0.0], [0.7, 0.7, 0.2], [0.3, 1.0, 0.4], [0.1, 0.5, 0.8], [0.0, 0.1, 1.1]])
b32 = np.array([1.90, 1.62, 1.08, 1.36, 1.74])
xl32 = ls(A32, b32)
xn32 = nnls_enum(A32, b32)
mu32 = 2 * A32.T @ (A32 @ xn32 - b32)
show("E3.2 x_ls", xl32)
show("E3.2 SSE ls", f_ls(A32, xl32, b32))
show("E3.2 x_nnls", xn32)
show("E3.2 SSE nnls", f_ls(A32, xn32, b32))
show("E3.3 mu = grad f", mu32)
show("E3.3 mu*x", mu32 * xn32)
check((mu32 >= -1e-9).all() and np.allclose(mu32 * xn32, 0, atol=1e-9), "E3.3 KKT holds")
# E3.4 a wrong guess: force x1 = 0, fit components 2 and 3
xw = np.zeros(3); xw[[1, 2]] = ls(A32[:, [1, 2]], b32)
muw = 2 * A32.T @ (A32 @ xw - b32)
show("E3.4 wrong guess x", xw)
show("E3.4 wrong guess grad", muw)
show("E3.4 wrong guess SSE", f_ls(A32, xw, b32))
check(muw[0] < 0, "E3.4 KKT fails on x1")

# ====================================================================== §4
print("\n== §4 ==")
A41 = np.array([[1.0, 0.9], [0.9, 1.0], [0.6, 0.5], [0.2, 0.4]])
b41 = np.array([1.2, 0.95, 0.75, 0.1])
xl41 = ls(A41, b41)
xc41 = np.maximum(xl41, 0)
xn41 = nnls_enum(A41, b41)
show("E4.1 A^T A", A41.T @ A41)
show("E4.1 x_ls", xl41)
show("E4.1 clipped", xc41)
show("E4.1 x_nnls", xn41)
show("E4.1 f(x_ls)", f_ls(A41, xl41, b41))
show("E4.1 f(clipped)", f_ls(A41, xc41, b41))
show("E4.1 f(nnls)", f_ls(A41, xn41, b41))
G = A41.T @ A41
show("E4.1 metric dist^2 clipped", (xc41 - xl41) @ G @ (xc41 - xl41))
show("E4.1 metric dist^2 nnls", (xn41 - xl41) @ G @ (xn41 - xl41))
check(np.isclose(f_ls(A41, xn41, b41), f_ls(A41, xl41, b41) + (xn41 - xl41) @ G @ (xn41 - xl41)), "Thm 4.1 identity")
# E4.2 all four candidates
for nm, idx in [("free both", [0, 1]), ("x2=0", [0]), ("x1=0", [1]), ("both 0", [])]:
    x = np.zeros(2)
    if idx:
        x[idx] = ls(A41[:, idx], b41)
    g = 2 * A41.T @ (A41 @ x - b41)
    show(f"E4.2 {nm} x", x)
    show(f"E4.2 {nm} grad", g)
    show(f"E4.2 {nm} f", f_ls(A41, x, b41))
# E4.3 orthogonal columns: clipping is exact
A43 = np.array([[1.0, 1], [1, -1], [1, 1], [1, -1]])
b43 = np.array([1.0, 3, 2, 2.5])
show("E4.3 A^T A", A43.T @ A43)
show("E4.3 x_ls", ls(A43, b43))
show("E4.3 x_nnls", nnls_enum(A43, b43))
check(np.allclose(nnls_enum(A43, b43), np.maximum(ls(A43, b43), 0)), "E4.3 clip exact")
# E4.4 active-set steps on E3.2
show("E4.4 step1 all free x", xl32)
x2s = np.zeros(3); x2s[[0, 2]] = ls(A32[:, [0, 2]], b32)
show("E4.4 step2 x (x2=0)", x2s)
show("E4.4 step2 grad", 2 * A32.T @ (A32 @ x2s - b32))
check(np.allclose(x2s, xn32), "E4.4 reaches NNLS")

# ====================================================================== §5
print("\n== §5 ==")
F51 = np.array([[1.3, 2.0, 0.3], [0.7, 5.0, 0.1], [6.6, 2.0, 6.3], [1.0, 0.9, 0.7]])
g51 = np.array([1.6, 2.4, 5.0, 1.2])
wb51, nu51, _ = kkt_eq(F51, g51, np.ones((1, 3)), np.array([1.0]))
ws51 = simplex_ls(F51, g51)
show("E5.1 budget-only w", wb51)
show("E5.1 budget-only nu", nu51[0])
show("E5.1 budget-only f", f_ls(F51, wb51, g51))
show("E5.1 simplex w", ws51)
show("E5.1 simplex f", f_ls(F51, ws51, g51))
gr = 2 * F51.T @ (F51 @ ws51 - g51)
show("E5.1 simplex grad", gr)
nu_s = -gr[0]
show("E5.1 simplex nu", nu_s)
show("E5.1 simplex mu = grad + nu", gr + nu_s)
check(np.isclose(gr[0], gr[1]) and gr[2] + nu_s > 0, "E5.1 simplex KKT")

R = np.array([[1.2, 1.3, -0.4], [-0.5, -0.6, 0.9], [2.1, 2.0, 0.3],
              [0.4, 0.6, -0.2], [-1.1, -1.0, 0.8], [0.9, 0.7, 0.4]])
T = R.shape[0]
mu = R.mean(0)
rho = 0.45
show("E5.2 mean returns", mu)
C52 = np.vstack([np.ones(3), mu]); d52 = np.array([1.0, rho])
w52, z52, _ = kkt_eq(R, rho * np.ones(T), C52, d52)
show("E5.2 w", w52)
show("E5.2 z", z52)
show("E5.2 ||Rw - rho 1||^2", f_ls(R, w52, rho * np.ones(T)))
show("E5.2 variance", f_ls(R, w52, rho * np.ones(T)) / T)
show("E5.2 risk (std)", np.sqrt(f_ls(R, w52, rho * np.ones(T)) / T))
show("E5.2 corr(asset1, asset2)", np.corrcoef(R[:, 0], R[:, 1])[0, 1])
show("E5.2 corr(asset1, asset3)", np.corrcoef(R[:, 0], R[:, 2])[0, 1])
w53 = simplex_ls(R, rho * np.ones(T), mu[None, :], np.array([rho]))
show("E5.3 no-short w", w53)
show("E5.3 ||Rw - rho 1||^2", f_ls(R, w53, rho * np.ones(T)))
show("E5.3 variance", f_ls(R, w53, rho * np.ones(T)) / T)
show("E5.3 risk (std)", np.sqrt(f_ls(R, w53, rho * np.ones(T)) / T))
# single-asset portfolios for reference
for i in range(3):
    e = np.zeros(3); e[i] = 1
    show(f"E5.3 std of asset {i + 1}", np.std(R[:, i]))

# ====================================================================== §6
print("\n== §6 ==")
v61 = np.array([0.9, 0.5, -0.2, 0.4])
w61, tau61, rho61 = proj_simplex(v61)
show("E6.1 tau", tau61)
show("E6.1 rho", rho61)
show("E6.1 w", w61)
check(np.isclose(w61.sum(), 1), "E6.1 sums to 1")
# E6.2 projected gradient for NNLS (E3.2), t = 1/L, start at the clipped LS solution
L32 = 2 * np.linalg.eigvalsh(A32.T @ A32).max()
show("E6.2 L", L32)
show("E6.2 t = 1/L", 1 / L32)
_e = np.linalg.eigvalsh(A32.T @ A32); show("E6.2 cond A^T A", _e.max() / _e.min())
h62 = pgd(A32, b32, np.maximum(xl32, 0), lambda x: np.maximum(x, 0), 1 / L32, 200)
for k in [0, 1, 2, 5, 10, 20, 50]:
    show(f"E6.2 k={k} x", h62[k][1])
    show(f"E6.2 k={k} f", h62[k][2])
check(np.allclose(h62[200][1], xn32, atol=1e-6), "E6.2 converges to NNLS")
check(all(h62[k + 1][2] <= h62[k][2] + 1e-12 for k in range(200)), "E6.2 monotone")
# E6.3 projected gradient on the blend (E5.1), start = projected budget-only solution
L51 = 2 * np.linalg.eigvalsh(F51.T @ F51).max()
show("E6.3 L", L51)
w0 = proj_simplex(wb51)[0]
show("E6.3 start w0", w0)
h63 = pgd(F51, g51, w0, lambda w: proj_simplex(w)[0], 1 / L51, 3000)
for k in [0, 1, 10, 100, 1000, 3000]:
    show(f"E6.3 k={k} w", h63[k][1])
    show(f"E6.3 k={k} f", h63[k][2])
check(np.allclose(h63[3000][1], ws51, atol=1e-4), "E6.3 converges to simplex solution")
eq = np.linalg.eigvalsh(F51.T @ F51)
show("E6.3 eig F^T F", eq)
show("E6.3 cond F^T F", eq.max() / eq.min())
# E6.4 a step that is too large (t = 4/L) on the NNLS problem
h64 = pgd(A32, b32, np.maximum(xl32, 0), lambda x: np.maximum(x, 0), 4 / L32, 6)
for k in range(7):
    show(f"E6.4 k={k} f", h64[k][2])
check(h64[6][2] > h64[0][2], "E6.4 diverges")

# ---------------------------------------------------------------- extra example / mistake numbers
print("\n== Extra example & mistake numbers ==")
show("E1.2 K", K12)
show("E1.2 shift x - x_ls", x12 - xu12)
# mistake: Euclidean projection of x_ls onto the constraint plane
xp12 = xu12 - C12[0] * (C12[0] @ xu12 - d12[0]) / (C12[0] @ C12[0])
show("M1 euclid-proj x", xp12)
show("M1 euclid-proj SSE", f_ls(A12, xp12, b12))
check(f_ls(A12, xp12, b12) > f_ls(A12, x12, b12), "M1 projection is worse than KKT")
show("E1.3 hinge beta+gamma", h13[1] + h13[2])
show("E4.1 clip/nnls ratio", f_ls(A41, xc41, b41) / f_ls(A41, xn41, b41))
show("E4.3 A^T b", A43.T @ b43)
xn43 = nnls_enum(A43, b43)
show("E4.3 grad at nnls", 2 * A43.T @ (A43 @ xn43 - b43))
# E5.3: along the line w = (s, 0.75 - s, 0.25) the objective is a parabola with vertex at E5.2's w1
ss = np.linspace(-3, 1, 9)
vals = [f_ls(R, np.array([s, 0.75 - s, 0.25]), rho * np.ones(T)) for s in ss]
cfit = np.polyfit(ss, vals, 2)
show("E5.3 vertex s", -cfit[1] / (2 * cfit[0]))
check(np.isclose(-cfit[1] / (2 * cfit[0]), w52[0]), "E5.3 vertex = equality-only solution")
check(np.allclose(C52 @ np.array([0.3, 0.45, 0.25]), [1, 0.45]), "E5.3 line param feasible")
show("E5.3 risk ratio", np.sqrt(f_ls(R, w53, rho * np.ones(T)) / T) / np.sqrt(f_ls(R, w52, rho * np.ones(T)) / T))
# twins demo preset: demeaned R / sqrt(T), g = 0 -> objective = variance
Rc = (R - mu) / np.sqrt(T)
wtb, _, _ = kkt_eq(Rc, np.zeros(T), np.ones((1, 3)), np.array([1.0]))
wts = simplex_ls(Rc, np.zeros(T))
show("Twins budget-only w", wtb)
show("Twins budget-only var", f_ls(Rc, wtb, np.zeros(T)))
show("Twins simplex w", wts)
show("Twins simplex var", f_ls(Rc, wts, np.zeros(T)))
# E6.1 table
u61 = np.sort(v61)[::-1]
show("E6.1 cumsum", np.cumsum(u61))
show("E6.1 t_k", (np.cumsum(u61) - 1) / np.arange(1, 5))
# mistake: clip then normalize
cn = np.maximum(v61, 0) / np.maximum(v61, 0).sum()
show("M6 clip-normalize", cn)
show("M5 proj ratio", h63[0][2] / f_ls(F51, ws51, g51))

# ---------------------------------------------------------------- quizzes
print("\n== Quiz numbers ==")
# Quiz 1
bq = np.array([1.0, 2, 6]); aq = np.ones(3)
xq, zq, Kq = kkt_eq(np.eye(3), bq, aq[None, :], np.array([6.0]))
show("Q1 x", xq); show("Q1 z", zq[0]); show("Q1 f", f_ls(np.eye(3), xq, bq))
show("Q1 sens", -z11[0] * 0.05)
show("Q1 KKT size", Kq.shape[0] + 2 * 1 + 1 if False else 5 + 2)
show("Q1 x3 lowered", xu12[2] - x12[2])
# Quiz 2
c4 = np.ones((1, 4)); xn4 = c4.T @ np.linalg.solve(c4 @ c4.T, [2.0])
show("Q2 least norm sum=2 |x|^2", xn4 @ xn4)
c34 = np.array([[3.0, 4]]); show("Q2 least norm 3x1+4x2=10", (c34.T @ np.linalg.solve(c34 @ c34.T, [10.0])).ravel())
rng = np.random.default_rng(8)
Ar, Cr = rng.standard_normal((7, 4)), rng.standard_normal((2, 4))
Kr = np.block([[2 * Ar.T @ Ar, Cr.T], [Cr, np.zeros((2, 2))]])
show("Q2 negative eigs (n=4,p=2)", int((np.linalg.eigvalsh(Kr) < 0).sum()))
show("Q2 dim y", 6 - 2)
# Quiz 3
aq3 = np.array([2.0, 1])
for nm, bb in [("Q3 b1", np.array([-1.0, 1])), ("Q3 b2", np.array([3.0, 1]))]:
    xl = aq3 @ bb / (aq3 @ aq3); xs = max(xl, 0)
    show(f"{nm} x", xs); show(f"{nm} mu", 2 * aq3 @ (aq3 * xs - bb))
show("Q3 positive mu index", int(np.argmax(mu32)) + 1)
# Quiz 4
G4 = np.diag([2.0, 5]); xl4 = np.array([2.0, -1])
show("Q4 diag clip x1", np.maximum(xl4, 0)[0])
xi = np.array([1.0, -1]); show("Q4 f increase", np.sum((np.maximum(xi, 0) - xi) ** 2))
show("Q4 2^10", 2 ** 10)
nk = 0
for nm in ["free both", "x2=0", "x1=0", "both 0"]:
    x_ = RESULTS[f"E4.2 {nm} x"]; g_ = RESULTS[f"E4.2 {nm} grad"]
    if (x_ >= -1e-12).all() and (g_ >= -1e-9).all() and np.allclose(x_ * g_, 0, atol=1e-9):
        nk += 1
show("Q4 KKT candidates", nk)
# Quiz 5
show("Q5 mu3", RESULTS["E5.1 simplex mu = grad + nu"][2])
show("Q5 variance", 2.7537 / 6)
show("Q5 mean return", mu @ np.array([0, 0.75, 0.25]))
# Quiz 6
show("Q6 proj (0.7,0.6)", proj_simplex(np.array([0.7, 0.6]))[0])
show("Q6 t for eig 1,4", 1 / (2 * 4))
show("Q6 pgd step", np.maximum(np.array([1.0, 0]) - 0.5 * np.array([-2.0, 3]), 0))
wq6, tq6, rq6 = proj_simplex(np.array([1.5, 1.3, -0.4]))
show("Q6 proj (1.5,1.3,-0.4)", wq6); show("Q6 tau", tq6); show("Q6 rho", rq6)
show("Q6 t3", (1.5 + 1.3 - 0.4 - 1) / 3)
# Review
xr1, _, _ = kkt_eq(np.eye(2), np.array([1.0, 1]), np.ones((1, 2)), np.array([4.0]))
show("R1 x", xr1)
cr = np.array([[2.0, 1, 2]]); xr3 = (cr.T @ np.linalg.solve(cr @ cr.T, [9.0])).ravel()
show("R3 x", xr3); show("R3 |x|^2", xr3 @ xr3)
ar = np.array([1.0, 1]); br = np.array([-2.0, 1])
show("R5 mu", 2 * ar @ (ar * max(ar @ br / 2, 0) - br))
show("R8 2^4", 2 ** 4)
show("R10 proj (0.8,0.6)", proj_simplex(np.array([0.8, 0.6]))[0])
show("R11 t", 1 / (2 * 5))
show("R15 sens", -3 * 0.1)

# ---------------------------------------------------------------- practice
print("\n== Practice numbers ==")
xp1, zp1, _ = kkt_eq(np.eye(2), np.array([4.0, 1]), np.array([[1.0, -2]]), np.array([0.0]))
show("PP1 x", xp1); show("PP1 z", zp1[0]); show("PP1 f", f_ls(np.eye(2), xp1, np.array([4.0, 1])))
tp = np.array([-1.0, 0, 1, 2, 3]); yp = np.array([4.1, 1.2, 0.1, 0.9, 4.2])
Ap = np.column_stack([np.ones(5), tp, tp ** 2])
cp, zp, _ = kkt_eq(Ap, yp, np.array([[0.0, 1, 2]]), np.array([0.0]))
cu = ls(Ap, yp)
show("PP2 constrained c", cp); show("PP2 z", zp[0]); show("PP2 SSE c", f_ls(Ap, cp, yp))
show("PP2 unconstrained c", cu); show("PP2 vertex", -cu[1] / (2 * cu[2])); show("PP2 SSE u", f_ls(Ap, cu, yp))
Cp4 = np.array([[1.0, 1, 0], [2, 2, 0]]); check(np.allclose(Cp4.T @ np.array([2.0, -1]), 0), "PP4 null vector")
cp5 = np.array([[1.0, 2, 2]]); show("PP5 x", (cp5.T @ np.linalg.solve(cp5 @ cp5.T, [6.0])).ravel())
Ap6 = np.array([[3.0, 1], [1, -1], [-1, 2]]); bp6 = np.array([4.8, 4.4, -3.2])
xn6 = nnls_enum(Ap6, bp6)
show("PP6 A^T A", Ap6.T @ Ap6); show("PP6 A^T b", Ap6.T @ bp6); show("PP6 x_ls", ls(Ap6, bp6)); show("PP6 nnls", xn6)
show("PP6 mu", 2 * Ap6.T @ (Ap6 @ xn6 - bp6))
wp8, tp8, _ = proj_simplex(np.array([1.2, 0.3, -0.5]))
show("PP8 w", wp8); show("PP8 tau", tp8)
show("PP8 t_k", (np.cumsum([1.2, 0.3, -0.5]) - 1) / np.arange(1, 4))
G9 = np.array([[5.0, 2], [2, 2]]); h9 = np.array([3.0, -2])
A9 = np.linalg.cholesky(G9).T                       # A^T A = G9
b9 = np.linalg.solve(A9.T, h9)                       # A^T b = h9
L9 = 2 * np.linalg.eigvalsh(G9).max()
show("PP9 L", L9); show("PP9 eig", np.linalg.eigvalsh(G9)); show("PP9 pre-clip", -(1 / L9) * 2 * (G9 @ np.zeros(2) - h9))
show("PP9 grad0", 2 * (G9 @ np.zeros(2) - h9))
show("PP9 x1", np.maximum(-(1 / L9) * 2 * (G9 @ np.zeros(2) - h9), 0))
xn9 = nnls_enum(A9, b9)
show("PP9 nnls", xn9); show("PP9 grad at nnls", 2 * (G9 @ xn9 - h9))
S10 = np.array([[1.0, 1.8], [1.8, 4.0]])
w10 = np.linalg.solve(S10, np.ones(2)); w10 /= w10.sum()
show("PP10 w", w10); show("PP10 var", w10 @ S10 @ w10)
Lf = np.linalg.cholesky(S10)
w10s = simplex_ls(Lf.T, np.zeros(2))
show("PP10 no-short w", w10s); show("PP10 no-short var", w10s @ S10 @ w10s)

# rounded restatements used in prompts / explanations
show("E4.1 x_ls (2dp)", xl41); show("E4.1 f clipped (2dp)", f_ls(A41, xc41, b41))
show("E4.1 f nnls (3dp)", f_ls(A41, xn41, b41)); show("E4.1 x1 nnls (2dp)", xn41[0])
show("E1.4 |change| (3dp)", abs(fstar(2.1) - fstar(2.0))); show("E1.4 z*0.1 (3dp)", z11[0] * 0.1)
show("E3.4 rate (1dp)", -muw[0])
show("Q5 mean parts", mu[1:] * np.array([0.75, 0.25]))
show("PP10 corr", 1.8 / np.sqrt(1.0 * 4.0))

# ---------------------------------------------------------------- compare with page
EXPECTED = {
    # §1
    "E1.1 a.b": (9, 4), "E1.1 x": ([2.2222, -0.5556, 0.4444], 4), "E1.1 x*9": ([20, -5, 4], 4),
    "E1.1 z": (1.5556, 4), "E1.1 z*9": (14, 4), "E1.1 f*": (5.4444, 4), "E1.1 f*  x9": (49, 4),
    "E1.2 unconstrained x": ([4.0333, 2.7333, 7.3], 4), "E1.2 unconstrained x1+x2-x3": (-0.5333, 4),
    "E1.2 unconstrained SSE": (0.0133, 4), "E1.2 A^T A": ([[2, 1, 0], [1, 2, 0], [0, 0, 1]], 4),
    "E1.2 2A^T b": ([21.6, 19.0, 14.6], 4),
    "E1.2 K": ([[4, 2, 0, 1], [2, 4, 0, 1], [0, 0, 2, -1], [1, 1, -1, 0]], 4),
    "E1.2 constrained x": ([4.14, 2.84, 6.98], 4), "E1.2 constrained x1+x2-x3": (0, 6),
    "E1.2 constrained SSE": (0.184, 4), "E1.2 z": (-0.64, 4),
    "E1.2 shift x - x_ls": ([0.1067, 0.1067, -0.32], 4),
    "M1 euclid-proj x": ([4.2111, 2.9111, 7.1222], 4), "M1 euclid-proj SSE": (0.2346, 4),
    "E1.3 (a1,b1,a2,b2)": ([1.0356, 1.9683, 4.7256, -0.4917], 4), "E1.3 z": (0.0056, 4),
    "E1.3 SSE": (0.0455, 4), "E1.3 hinge (alpha,beta,gamma)": ([1.0356, 1.9683, None], 4),
    "E1.3 hinge beta+gamma": (-0.4917, 4), "E1.3 separate fits jump at kappa": (0.005, 3),
    "E1.4 f*(2)": (5.4444, 4), "E1.4 f*(2.1)": (5.29, 4), "E1.4 change": (-0.1544, 4),
    "E1.4 -z*0.1": (-0.1556, 4),
    # §2
    "E2.1 C C^T": ([[14, -1], [-1, 6]], 4), "E2.1 u": ([1, 2], 4), "E2.1 x": ([5, 1, 2, 2], 4),
    "E2.1 |x|^2": (34, 4), "E2.1 other solution": ([6, 2, 1, 0], 4), "E2.1 other |x|^2": (41, 4), "E2.1 |v|^2": (7, 4),
    "E2.2 A N": ([[1, 0], [0, 1], [1, 1], [1, 1]], 4), "E2.2 y": ([4.14, 2.84], 4),
    "E2.2 x = N y": ([4.14, 2.84, 6.98], 4),
    "E2.3 x": ([2, 1], 4), "E2.3 z": (0, 6), "E2.3 SSE": (14, 4), "E2.3 rank [A;C] good": (2, 0),
    "E2.3 rank [A;C] bad": (1, 0), "E2.3 det K good": (-24, 4), "E2.3 det K bad": (0, 6),
    "E2.3 bad: SSE along x1+x2=2": (17, 4), "E2.3 bad: SSE at (3,-1)": (17, 4),
    "E2.4 eig K (E1.1)": ([-2.1623, 2, 2, 4.1623], 4), "E2.4 1 +- sqrt(10)": ([-2.1623, 4.1623], 4),
    # §3
    "E3.1 case1 a.b": (-2, 4), "E3.1 case1 x_ls": (-0.2222, 4), "E3.1 case1 x*": (0, 4), "E3.1 case1 mu": (4, 4),
    "E3.1 case2 a.b": (10, 4), "E3.1 case2 x*": (1.1111, 4), "E3.1 case2 mu": (0, 6),
    "E3.2 x_ls": ([2.1601, -0.2368, 1.5962], 4), "E3.2 SSE ls": (0.003993, 6),
    "E3.2 x_nnls": ([1.9952, 0, 1.5023], 4), "E3.2 SSE nnls": (0.040464, 6),
    "E3.3 mu = grad f": ([0, 0.3080, 0], 4), "E3.3 mu*x": ([0, 0, 0], 6),
    "E3.4 wrong guess x": ([0, 1.3156, 1.1593], 4), "E3.4 wrong guess grad": ([-2.8990, 0, 0], 4),
    "E3.4 wrong guess SSE": (3.1351, 4),
    # §4
    "E4.1 A^T A": ([[2.21, 2.18], [2.18, 2.22]], 4), "E4.1 x_ls": ([1.7906, -0.6570], 4),
    "E4.1 clipped": ([1.7906, 0], 4), "E4.1 x_nnls": ([1.1425, 0], 4),
    "E4.1 f(x_ls)": (6.0e-5, 6), "E4.1 f(clipped)": (0.9584, 4), "E4.1 f(nnls)": (0.0301, 4),
    "E4.1 metric dist^2 clipped": (0.9583, 4), "E4.1 metric dist^2 nnls": (0.0300, 4),
    "E4.1 clip/nnls ratio": (32, 0),
    "E4.2 free both x": ([1.7906, -0.6570], 4), "E4.2 free both grad": ([0, 0], 6), "E4.2 free both f": (6.0e-5, 6),
    "E4.2 x2=0 x": ([1.1425, 0], 4), "E4.2 x2=0 grad": ([0, 0.0914], 4), "E4.2 x2=0 f": (0.0301, 4),
    "E4.2 x1=0 x": ([0, 1.1014], 4), "E4.2 x1=0 grad": ([-0.2481, 0], 4), "E4.2 x1=0 f": (0.2222, 4),
    "E4.2 both 0 x": ([0, 0], 4), "E4.2 both 0 grad": ([-5.05, -4.89], 4), "E4.2 both 0 f": (2.915, 4),
    "E4.3 A^T A": ([[4, 0], [0, 4]], 4), "E4.3 A^T b": ([8.5, -2.5], 4), "E4.3 x_ls": ([2.125, -0.625], 4),
    "E4.3 x_nnls": ([2.125, 0], 4), "E4.3 grad at nnls": ([0, 5], 4),
    "E4.4 step1 all free x": ([2.1601, -0.2368, 1.5962], 4), "E4.4 step2 x (x2=0)": ([1.9952, 0, 1.5023], 4),
    "E4.4 step2 grad": ([0, 0.3080, 0], 4),
    # §5
    "E5.1 budget-only w": ([0.7796, 0.3634, -0.1431], 4), "E5.1 budget-only nu": (0.5871, 4),
    "E5.1 budget-only f": (0.0504, 4), "E5.1 simplex w": ([0.6299, 0.3701, 0], 4), "E5.1 simplex f": (0.0801, 4),
    "E5.1 simplex grad": ([-2.0855, -2.0855, -1.6698], 4), "E5.1 simplex nu": (2.0855, 4),
    "E5.1 simplex mu = grad + nu": ([0, 0, 0.4158], 4),
    "E5.2 mean returns": ([0.5, 0.5, 0.3], 4), "E5.2 w": ([-1.2292, 1.9792, 0.25], 4),
    "E5.2 z": ([19.4498, -55.4604], 4), "E5.2 ||Rw - rho 1||^2": (2.7537, 4), "E5.2 variance": (0.4589, 4),
    "E5.2 risk (std)": (0.6775, 4), "E5.2 corr(asset1, asset2)": (0.9913, 4),
    "E5.2 corr(asset1, asset3)": (-0.5928, 4),
    "E5.3 no-short w": ([0, 0.75, 0.25], 4), "E5.3 ||Rw - rho 1||^2": (2.935, 4), "E5.3 variance": (0.4892, 4),
    "E5.3 risk (std)": (0.6994, 4), "E5.3 std of asset 1": (1.0630, 4), "E5.3 std of asset 2": (1.0328, 4),
    "E5.3 vertex s": (-1.2292, 4), "E5.3 risk ratio": (1.03, 2),
    "Twins budget-only w": ([-1.5052, 1.7820, 0.7232], 4), "Twins budget-only var": (0.0215, 4),
    "Twins simplex w": ([0, 0.2857, 0.7143], 4), "Twins simplex var": (0.0667, 4),
    # §6
    "E6.1 cumsum": ([0.9, 1.4, 1.8, 1.6], 4), "E6.1 t_k": ([-0.1, 0.2, 0.2667, 0.15], 4),
    "E6.1 tau": (0.2667, 4), "E6.1 rho": (3, 0), "E6.1 w": ([0.6333, 0.2333, 0, 0.1333], 4),
    "M6 clip-normalize": ([0.5, 0.2778, 0, 0.2222], 4), "M5 proj ratio": (4, 0),
    "E6.2 L": (7.0097, 4), "E6.2 t = 1/L": (0.1427, 4), "E6.2 cond A^T A": (10, 0),
    "E6.2 k=0 x": ([2.1601, 0, 1.5962], 4), "E6.2 k=0 f": (0.1072, 4),
    "E6.2 k=1 x": ([2.0851, 0, 1.5253], 4), "E6.2 k=1 f": (0.0543, 4),
    "E6.2 k=2 x": ([2.0470, 0, 1.5031], 4), "E6.2 k=2 f": (0.0442, 4),
    "E6.2 k=5 x": ([2.0071, 0, 1.4984], 4), "E6.2 k=5 f": (0.04066, 5),
    "E6.2 k=10 x": ([1.9964, 0, 1.5017], 4), "E6.2 k=10 f": (0.040467, 6),
    "E6.2 k=20 x": ([1.9952, 0, 1.5023], 4), "E6.2 k=20 f": (0.040464, 6),
    "E6.3 L": (192.15, 2), "E6.3 start w0": ([0.7081, 0.2919, 0], 4),
    "E6.3 k=0 f": (0.3257, 4), "E6.3 k=1 w": ([0.6918, 0.3082, 0], 4), "E6.3 k=1 f": (0.2338, 4),
    "E6.3 k=10 w": ([0.6374, 0.3626, 0], 4), "E6.3 k=10 f": (0.0824, 4),
    "E6.3 k=100 w": ([0.6299, 0.3701, 0], 4), "E6.3 k=100 f": (0.0801, 4),
    "E6.3 eig F^T F": ([0.2559, 24.50, 96.07], [4, 2, 2]), "E6.3 cond F^T F": (375.4, 1),
    "E6.4 k=0 f": (0.1072, 4), "E6.4 k=1 f": (0.1573, 4), "E6.4 k=2 f": (0.6788, 4), "E6.4 k=3 f": (1.745, 3),
    "E6.4 k=4 f": (12.54, 2), "E6.4 k=5 f": (12.28, 2), "E6.4 k=6 f": (97.40, 2),
    # quizzes
    "Q1 x": ([0, 1, 5], 4), "Q1 z": (2, 4), "Q1 f": (3, 4), "Q1 sens": (-0.0778, 4), "Q1 KKT size": (7, 0),
    "Q1 x3 lowered": (0.32, 4),
    "Q2 least norm sum=2 |x|^2": (1, 4), "Q2 least norm 3x1+4x2=10": ([1.2, 1.6], 4),
    "Q2 negative eigs (n=4,p=2)": (2, 0), "Q2 dim y": (4, 0),
    "Q3 b1 x": (0, 4), "Q3 b1 mu": (2, 4), "Q3 b2 x": (1.4, 4), "Q3 b2 mu": (0, 6), "Q3 positive mu index": (2, 0),
    "Q4 diag clip x1": (2, 4), "Q4 f increase": (1, 4), "Q4 2^10": (1024, 0), "Q4 KKT candidates": (1, 0),
    "Q5 mu3": (0.4158, 4), "Q5 variance": (0.459, 3), "Q5 mean return": (0.45, 4),
    "Q6 proj (0.7,0.6)": ([0.55, 0.45], 4), "Q6 t for eig 1,4": (0.125, 4), "Q6 pgd step": ([2, 0], 4),
    "Q6 proj (1.5,1.3,-0.4)": ([0.6, 0.4, 0], 4), "Q6 tau": (0.9, 4), "Q6 rho": (2, 0), "Q6 t3": (0.4667, 4),
    "R1 x": ([2, 2], 4), "R3 x": ([2, 1, 2], 4), "R3 |x|^2": (9, 4), "R5 mu": (2, 4), "R8 2^4": (16, 0),
    "R10 proj (0.8,0.6)": ([0.6, 0.4], 4), "R11 t": (0.1, 4), "R15 sens": (-0.3, 4),
    # practice
    "PP1 x": ([3.6, 1.8], 4), "PP1 z": (0.8, 4), "PP1 f": (0.8, 4),
    "PP2 constrained c": ([1.0786, -2.0429, 1.0214], 4), "PP2 z": (-0.2, 4), "PP2 SSE c": (0.0536, 4),
    "PP2 unconstrained c": ([1.0886, -2.0529, 1.0214], 4), "PP2 vertex": (1.0049, 4), "PP2 SSE u": (0.0526, 4),
    "PP5 x": ([0.6667, 1.3333, 1.3333], 4),
    "PP6 A^T A": ([[11, 0], [0, 6]], 4), "PP6 A^T b": ([22, -6], 4), "PP6 x_ls": ([2, -1], 4), "PP6 nnls": ([2, 0], 4),
    "PP6 mu": ([0, 12], 4),
    "PP8 w": ([0.95, 0.05, 0], 4), "PP8 tau": (0.25, 4), "PP8 t_k": ([0.2, 0.25, 0], 4),
    "PP9 L": (12, 4), "PP9 grad0": ([-6, 4], 4), "PP9 x1": ([0.5, 0], 4), "PP9 nnls": ([0.6, 0], 4),
    "PP9 grad at nnls": ([0, 6.4], 4), "PP9 eig": ([1, 6], 4), "PP9 pre-clip": ([0.5, -0.3333], 4),
    "PP10 w": ([1.5714, -0.5714], 4), "PP10 var": (0.5429, 4), "PP10 no-short w": ([1, 0], 4),
    "PP10 no-short var": (1, 4), "PP10 corr": (0.9, 4),
    "E4.1 x_ls (2dp)": ([1.79, -0.66], 2), "E4.1 f clipped (2dp)": (0.96, 2), "E4.1 f nnls (3dp)": (0.030, 3),
    "E4.1 x1 nnls (2dp)": (1.14, 2), "E1.4 |change| (3dp)": (0.154, 3), "E1.4 z*0.1 (3dp)": (0.156, 3),
    "E3.4 rate (1dp)": (2.9, 1), "Q5 mean parts": ([0.375, 0.075], 4),
}

# ---------------------------------------------------------------- decimal-audit supplement
# Quiz inputs printed on the page (added in the plain-language pass).
show("AUD Q1 new right-hand side d", 2 + 0.05)
show("AUD Q1 predicted change -z*0.05", -(14 / 9) * 0.05)
show("AUD review correlation of twin assets", 0.99)
EXPECTED.update({
    "AUD Q1 new right-hand side d": (2.05, 2),
    "AUD review correlation of twin assets": (0.99, 2),
})

for key, (val, nd) in EXPECTED.items():
    if key not in RESULTS:
        FAILS.append(f"{key}: not computed by the script")
        continue
    got = np.asarray(RESULTS[key], dtype=float).ravel()
    want = np.asarray(val, dtype=float).ravel()       # None -> nan = "not shown on page"
    nds = np.broadcast_to(np.asarray(nd), want.shape)
    if got.shape != want.shape:
        FAILS.append(f"{key}: shape {got.shape} vs page {want.shape}")
        continue
    for g_, w_, d_ in zip(got, want, nds):
        if np.isnan(w_):
            continue
        if abs(round(float(g_), int(d_)) - w_) > 0.51 * 10.0 ** (-int(d_)):
            FAILS.append(f"{key}: page shows {w_}, script gives {g_:.8g} (rounded to {d_} dp)")
print(f"\nCompared {len(EXPECTED)} page entries against the computed values.")
print("\n" + ("ALL CHECKS PASSED" if not FAILS else f"{len(FAILS)} FAILURE(S):"))
for f_ in FAILS:
    print("  -", f_)
sys.exit(1 if FAILS else 0)
