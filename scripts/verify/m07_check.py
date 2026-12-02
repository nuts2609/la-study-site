"""Module 07 (least-squares classification) — number verification.

Every number printed on modules/07-ls-classification.html is computed here.
Run:  .venv/bin/python scripts/verify/m07_check.py
Exit code 0 = every value in EXPECTED matches (to the shown precision) and every
identity check passes.
"""
import itertools
import math
import sys

import numpy as np

np.set_printoptions(precision=4, suppress=True, linewidth=140)
RESULTS = {}
FAILS = []


def show(key, val):
    RESULTS[key] = val
    print(f"{key:44s} {np.array2string(np.asarray(val, dtype=float), precision=6) if np.ndim(val) else f'{float(val):.6g}'}")


def check(cond, msg):
    if not cond:
        FAILS.append(msg)
        print("  CHECK FAILED:", msg)


def rls(X, y, lam, pen_b=False):
    """Regularized LS classifier: min ||Xw + b1 - y||^2 + lam ||w||^2 (+ lam b^2 if pen_b).
    Returns (w, b). y may be a matrix (one column per class)."""
    X = np.atleast_2d(np.asarray(X, float))
    n, d = X.shape
    A = np.hstack([X, np.ones((n, 1))])
    D = np.eye(d + 1)
    if not pen_b:
        D[-1, -1] = 0
    th = np.linalg.solve(A.T @ A + lam * D, A.T @ np.asarray(y, float))
    return th[:d], th[d]


def logistic(X, y, lam, iters=100):
    """Logistic regression, min sum log(1+exp(-y f)) + lam ||w||^2, b unpenalized (Newton)."""
    X = np.atleast_2d(np.asarray(X, float))
    n, d = X.shape
    A = np.hstack([X, np.ones((n, 1))])
    D = np.eye(d + 1)
    D[-1, -1] = 0
    th = np.zeros(d + 1)
    for _ in range(iters):
        z = y * (A @ th)
        p = 1 / (1 + np.exp(z))               # = sigma(-z)
        g = -A.T @ (y * p) + 2 * lam * D @ th
        H = A.T @ (A * (p * (1 - p))[:, None]) + 2 * lam * D
        step = np.linalg.solve(H, g)
        th -= step
        if np.max(np.abs(step)) < 1e-14:
            break
    return th[:d], th[d]


def svm_hard(X, y):
    """Hard-margin SVM by enumerating candidate support sets (tiny problems only)."""
    X = np.atleast_2d(np.asarray(X, float))
    n, d = X.shape
    best = None
    for k in range(2, d + 2):
        for S in itertools.combinations(range(n), k):
            if len(set(y[list(S)])) < 2:
                continue
            XS, yS = X[list(S)], y[list(S)]
            # KKT: w = sum a_i y_i x_i, sum a_i y_i = 0, y_i (w.x_i + b) = 1
            K = (yS[:, None] * XS) @ (yS[:, None] * XS).T
            M = np.block([[K, yS[:, None]], [yS[None, :], np.zeros((1, 1))]])
            rhs = np.r_[np.ones(k), 0]
            try:
                sol = np.linalg.solve(M, rhs)
            except np.linalg.LinAlgError:
                continue
            a, bb = sol[:k], sol[k]
            if np.any(a < -1e-10):
                continue
            w = (a * yS) @ XS
            if np.any(y * (X @ w + bb) < 1 - 1e-9):
                continue
            if best is None or w @ w < best[0] @ best[0] - 1e-12:
                best = (w, bb, S, a)
    return best


def angle(u, v):
    return math.degrees(math.acos(np.clip(u @ v / np.linalg.norm(u) / np.linalg.norm(v), -1, 1)))


def logloss(z):
    return np.log1p(np.exp(-z))


# =========================================================================== §1
# E1.1 one feature by hand: sugar reading, +1 = ripe
x11 = np.array([8, 10, 12, 15, 20.])
y11 = np.array([-1, -1, -1, 1, 1.])
xb, yb = x11.mean(), y11.mean()
S11 = np.sum((x11 - xb) ** 2)
g11 = np.sum((x11 - xb) * y11)
show("E1.1 xbar, ybar", [xb, yb])
show("E1.1 S, g", [S11, g11])
mup, mum = x11[y11 > 0].mean(), x11[y11 < 0].mean()
show("E1.1 mu+, mu-", [mup, mum])
show("E1.1 2 n+ n- / n", 2 * 2 * 3 / 5)
show("E1.1 sum x, mu+ - mu-", [x11.sum(), mup - mum])
show("E1.1 deviations, squares", np.r_[x11 - xb, (x11 - xb) ** 2])
check(abs(g11 - 2 * 2 * 3 / 5 * (mup - mum)) < 1e-12, "E1.1 g = (2n+n-/n)(mu+ - mu-)")
for lam in [0, 50, 200]:
    w, b = rls(x11[:, None], y11, lam)
    w = w[0]
    check(abs(w - g11 / (S11 + lam)) < 1e-12, f"E1.1 closed form w lam={lam}")
    check(abs(b - (yb - w * xb)) < 1e-12, f"E1.1 closed form b lam={lam}")
    show(f"E1.1 lam={lam} w, b, threshold", [w, b, -b / w])
    show(f"E1.1 lam={lam} errors", np.sum(np.sign(w * x11 + b) != y11))
    show(f"E1.1 lam={lam} score at 15", w * 15 + b)
show("E1.1 lam=200 0.2/w", 0.2 / (18 / 288))
# threshold t = 13 + 0.2 (S+lam)/18 = 15  ->  S + lam = 180  -> lam = 92
show("E1.1 lam at which threshold = 15", 2 * 18 / 0.2 - 88)

# E1.2 / E1.4 two features: machine monitoring, +1 = fault
Xn = np.array([[1.2, 1], [2, 1.6], [0.8, 4], [3, 2.2], [2.4, 0.5]])
Xf = np.array([[3.6, 3.4], [5, 3], [4.4, 5.6]])
X12 = np.vstack([Xn, Xf])
y12 = np.r_[-np.ones(5), np.ones(3)]
n12 = len(y12)
show("E1.2 X", X12)
A12 = np.hstack([X12, np.ones((n12, 1))])
show("E1.2 X^T X", X12.T @ X12)
show("E1.2 X^T 1", X12.sum(0))
show("E1.2 X^T y", X12.T @ y12)
show("E1.2 1^T y", y12.sum())
xbar12 = X12.mean(0)
show("E1.2 xbar", xbar12)
show("E1.2 ybar", y12.mean())
Xc = X12 - xbar12
show("E1.2 centred S", Xc.T @ Xc)
show("E1.2 centred g", Xc.T @ y12)
d12 = Xf.mean(0) - Xn.mean(0)
show("E1.2 mu+", Xf.mean(0))
show("E1.2 mu-", Xn.mean(0))
show("E1.2 mu+ - mu-", d12)
show("E1.2 2n+n-/n", 2 * 3 * 5 / 8)
check(np.allclose(Xc.T @ y12, 2 * 3 * 5 / 8 * d12), "E1.2 g = 3.75 d")
for lam in [0, 4, 40, 400]:
    w, b = rls(X12, y12, lam)
    f = X12 @ w + b
    show(f"E1.2 lam={lam} w", w)
    show(f"E1.2 lam={lam} b", b)
    show(f"E1.2 lam={lam} |w|", np.linalg.norm(w))
    show(f"E1.2 lam={lam} errors", np.sum(np.sign(f) != y12))
    show(f"E1.2 lam={lam} score (3.6,3.4)", f[5])
    show(f"E1.2 lam={lam} score (5,3)", f[6])
    show(f"E1.2 lam={lam} angle to d", angle(w, d12))
    show(f"E1.2 lam={lam} lam*w", lam * w)
    show(f"E1.2 lam={lam} scores", f)
    # solve via centred form too
    wc = np.linalg.solve(Xc.T @ Xc + lam * np.eye(2), Xc.T @ y12)
    check(np.allclose(wc, w), f"E1.2 centred form lam={lam}")
    check(abs(b - (y12.mean() - w @ xbar12)) < 1e-12, f"E1.2 b = ybar - w.xbar lam={lam}")
w0, b0 = rls(X12, y12, 0)
show("E1.2 lam=0 boundary slope x2 per x1", -w0[0] / w0[1])
# E1.4 limit
for lam in [4000]:
    w, b = rls(X12, y12, lam)
    show(f"E1.4 lam={lam} lam*w", lam * w)
    show(f"E1.4 lam={lam} angle to d", angle(w, d12))
    show(f"E1.4 lam={lam} scores range", [(X12 @ w + b).min(), (X12 @ w + b).max()])
show("E1.4 g", Xc.T @ y12)
# shrinkage: |w| decreasing (sample)
lams = np.r_[0, np.logspace(-2, 4, 200)]
norms = [np.linalg.norm(rls(X12, y12, l)[0]) for l in lams]
check(all(a >= b - 1e-12 for a, b in zip(norms, norms[1:])), "E1.2 |w| non-increasing in lambda")
# first lambda at which (3.6,3.4) flips: solve score = 0
lo, hi = 4.0, 40.0
for _ in range(80):
    mid = (lo + hi) / 2
    w, b = rls(X12, y12, mid)
    if w @ Xf[0] + b > 0:
        lo = mid
    else:
        hi = mid
show("E1.2 flip lambda (3.6,3.4)", lo)

# E1.3 penalizing the bias breaks shift invariance (shift by c = (10, 10))
c13 = np.array([10, 10.])
for pen in [False, True]:
    w, b = rls(X12, y12, 4, pen_b=pen)
    w2, b2 = rls(X12 + c13, y12, 4, pen_b=pen)
    tag = "pen" if pen else "free"
    show(f"E1.3 {tag} w, b", np.r_[w, b])
    show(f"E1.3 {tag} shifted w, b", np.r_[w2, b2])
    show(f"E1.3 {tag} errors original, shifted", [np.sum(np.sign(X12 @ w + b) != y12),
                                                  np.sum(np.sign((X12 + c13) @ w2 + b2) != y12)])
    if not pen:
        check(np.allclose(w, w2) and abs(b2 - (b - w @ c13)) < 1e-10, "E1.3 free bias: w same, b shifts")
wf, bf = rls(X12, y12, 4)
show("E1.3 free b - w.c", bf - wf @ c13)
wp, bp = rls(X12 + c13, y12, 4, pen_b=True)
show("E1.3 pen shifted scores", (X12 + c13) @ wp + bp)

# =========================================================================== §2
P = np.array([[1, 1], [1.5, 0.5], [2, 1.5], [0.5, 2]])     # plastic
G = np.array([[4, 1], [5, 0.5], [4.5, 2]])                  # glass
M = np.array([[3, 4], [4, 5], [2.5, 5], [3.5, 4.5]])        # metal
X21 = np.vstack([P, G, M])
lab = np.r_[[0] * 4, [1] * 3, [2] * 4]
Y21 = np.eye(3)[lab]
A21 = np.hstack([X21, np.ones((11, 1))])
Th = np.linalg.solve(A21.T @ A21, A21.T @ Y21)
show("E2.1 A^T A", A21.T @ A21)
show("E2.1 A^T Y", A21.T @ Y21)
show("E2.1 theta plastic (w1,w2,b)", Th[:, 0])
show("E2.1 theta glass", Th[:, 1])
show("E2.1 theta metal", Th[:, 2])
show("E2.1 sum of thetas", Th.sum(1))
check(np.allclose(Th.sum(1), [0, 0, 1]), "E2.1 thetas sum to (0,0,1)")
F21 = A21 @ Th
for i in range(11):
    show(f"E2.1 scores point {i + 1}", F21[i])
check(np.allclose(F21.sum(1), 1), "E2.1 scores sum to 1")
show("E2.1 training correct", np.sum(F21.argmax(1) == lab))
show("E2.1 smallest winning margin", np.min(np.sort(F21, 1)[:, -1] - np.sort(F21, 1)[:, -2]))
show("E2.1 lowest winning score", F21.max(1).min())
# E2.2 reasoning about a new item, then check
cP, cG, cM = P.mean(0), G.mean(0), M.mean(0)
show("E2.2 centroid plastic", cP)
show("E2.2 centroid glass", cG)
show("E2.2 centroid metal", cM)
xt = np.array([3.5, 2.5])
show("E2.2 dist to centroids", [np.linalg.norm(xt - cP), np.linalg.norm(xt - cG), np.linalg.norm(xt - cM)])
st = np.r_[xt, 1] @ Th
show("E2.2 scores at (3.5,2.5)", st)
xbar21 = X21.mean(0)
show("E2.2 overall centroid", xbar21)
show("E2.2 scores at centroid", np.r_[xbar21, 1] @ Th)
check(np.allclose(np.r_[xbar21, 1] @ Th, [4 / 11, 3 / 11, 4 / 11]), "E2.2 centroid scores = n_k/n")
show("E2.2 4/11, 3/11", [4 / 11, 3 / 11])
show("E2.2 glass - metal gap", st[1] - st[2])
dl = xt - xbar21
show("E2.2 move from centroid", dl)
show("E2.2 score changes", Th[:2, :].T @ dl)
check(np.allclose(np.r_[xbar21, 1] @ Th + Th[:2, :].T @ dl, st), "E2.2 centroid + change = scores")
# scores change linearly along the segment from overall centroid to the test point
show("E2.2 slope of each score along w (gradients)", Th[:2, :].T)
# E2.3 ties: triple point and plastic-glass boundary
Mx = np.array([[Th[0, 0] - Th[0, 1], Th[1, 0] - Th[1, 1]], [Th[0, 0] - Th[0, 2], Th[1, 0] - Th[1, 2]]])
rhs = -np.array([Th[2, 0] - Th[2, 1], Th[2, 0] - Th[2, 2]])
tp = np.linalg.solve(Mx, rhs)
show("E2.3 triple point", tp)
show("E2.3 scores at triple point", np.r_[tp, 1] @ Th)
dPG = Th[:, 0] - Th[:, 1]
show("E2.3 f_plastic - f_glass coefficients", dPG)
dGM = Th[:, 1] - Th[:, 2]
show("E2.3 f_glass - f_metal coefficients", dGM)
dPM = Th[:, 0] - Th[:, 2]
show("E2.3 f_plastic - f_metal coefficients", dPM)
# a point on the plastic/glass boundary below the triple point: x2 = 1
x1b = -(dPG[1] * 1 + dPG[2]) / dPG[0]
show("E2.3 plastic/glass boundary at x2=1: x1", x1b)
show("E2.3 scores there", np.r_[x1b, 1, 1] @ Th)
# E2.3 far point: scores leave [0, 1]
show("E2.3 scores at (6,6)", np.r_[6, 6, 1] @ Th)

# E2.4 masking in 1-D (temperatures), then a squared feature
t24 = np.array([-2, 1, 4, 11, 14, 17, 24, 27, 30.])
lab24 = np.r_[[0] * 3, [1] * 3, [2] * 3]
Y24 = np.eye(3)[lab24]
A1 = np.c_[t24, np.ones(9)]
Th1 = np.linalg.solve(A1.T @ A1, A1.T @ Y24)
show("E2.4 linear thetas (slope; intercept) cold", Th1[:, 0])
show("E2.4 linear thetas mild", Th1[:, 1])
show("E2.4 linear thetas hot", Th1[:, 2])
check(abs(Th1[0, 1]) < 1e-12 and abs(Th1[1, 1] - 1 / 3) < 1e-12, "E2.4 mild score is the constant 1/3")
F1 = A1 @ Th1
for tt, row in zip(t24, F1):
    show(f"E2.4 linear scores t={tt:g}", row)
show("E2.4 linear correct (strict)", sum(1 for i in range(9) if F1[i, lab24[i]] > np.max(np.delete(F1[i], lab24[i])) + 1e-9))
show("E2.4 mean temperature", t24.mean())
A2 = np.c_[t24, t24 ** 2, np.ones(9)]
Th2 = np.linalg.solve(A2.T @ A2, A2.T @ Y24)
F2 = A2 @ Th2
for tt, row in zip(t24, F2):
    show(f"E2.4 quad scores t={tt:g}", row)
show("E2.4 quad correct", np.sum(F2.argmax(1) == lab24))
show("E2.4 quad theta mild (t, t^2, 1)", Th2[:, 1])
check(np.allclose(F2.sum(1), 1), "E2.4 quad scores sum to 1")
# region boundaries with quadratic features: f_cold = f_mild and f_mild = f_hot
def roots(c):  # c = coefficients for (t, t^2, 1)
    r = np.roots([c[1], c[0], c[2]])
    return np.sort(r.real)
rc = roots(Th2[:, 0] - Th2[:, 1])
rh = roots(Th2[:, 1] - Th2[:, 2])
show("E2.4 quad roots cold=mild", rc)
show("E2.4 quad roots mild=hot", rh)
show("E2.4 mild interval", [rc[(rc > 0) & (rc < 28)][0], rh[(rh > 0) & (rh < 28)][0]])
# +-1 targets: same decisions, scores 2f - 1
Th21pm = np.linalg.solve(A21.T @ A21, A21.T @ (2 * Y21 - 1))
check(np.allclose(Th21pm, 2 * Th - np.r_[0, 0, 1][:, None]), "Thm 2.5: +-1 targets give 2f - 1")
show("E2.2 scores at (3.5,2.5) with +-1 targets", 2 * st - 1)
# ridge with free bias keeps the sum-to-one property
wr, br = rls(X21, Y21, 2.0)
check(np.allclose((X21 @ wr + br).sum(1), 1), "Thm 2.2 with ridge (free bias)")

# =========================================================================== §3
zs = np.array([-1, 0, 0.5, 1, 2, 3.])
show("E3.1 z", zs)
show("E3.1 squared", (1 - zs) ** 2)
show("E3.1 logistic", logloss(zs))
show("E3.1 hinge", np.maximum(0, 1 - zs))
show("E3.1 zero-one", (zs <= 0).astype(float))
show("E3.1 ln 2", math.log(2))

# E3.2 far correct points (sugar data plus two very sweet ripe fruits)
x32 = np.r_[x11, 30, 34]
y32 = np.r_[y11, 1, 1]
for tag, xx, yy in [("before", x11, y11), ("after", x32, y32)]:
    w, b = rls(xx[:, None], yy, 0)
    show(f"E3.2 LS {tag} w, b, threshold", [w[0], b, -b / w[0]])
    show(f"E3.2 LS {tag} errors", np.sum(np.sign(w[0] * xx + b) != yy))
    wl, bl = logistic(xx[:, None], yy, 0.05)
    show(f"E3.2 logistic {tag} w, b, threshold", [wl[0], bl, -bl / wl[0]])
    show(f"E3.2 logistic {tag} errors", np.sum(np.sign(wl[0] * xx + bl) != yy))
    sv = svm_hard(xx[:, None], yy)
    show(f"E3.2 SVM {tag} w, b, threshold", [sv[0][0], sv[1], -sv[1] / sv[0][0]])
    show(f"E3.2 SVM {tag} support", [xx[i] for i in sv[2]])
tl0 = -logistic(x11[:, None], y11, 0.05)[1] / logistic(x11[:, None], y11, 0.05)[0][0]
tl1 = -logistic(x32[:, None], y32, 0.05)[1] / logistic(x32[:, None], y32, 0.05)[0][0]
show("E3.2 logistic threshold change", abs(tl1 - tl0))
check(abs(tl1 - tl0) < 1e-4, "E3.2 logistic barely moves")
x_after = x32
w, b = rls(x_after[:, None], y32, 0)
show("E3.2 LS after score at 15", w[0] * 15 + b)
show("E3.2 LS after score at 34", w[0] * 34 + b)
show("E3.2 LS after mean, S, g", [x32.mean(), np.sum((x32 - x32.mean()) ** 2), np.sum((x32 - x32.mean()) * y32)])
show("E3.2 LS after ybar", y32.mean())

# E3.3 separable data: logistic loss keeps falling as the scores are scaled up
f0 = (x11 - 13.5) / 1.5
show("E3.3 margins of f0", y11 * f0)
for cc in [1, 2, 4, 8]:
    show(f"E3.3 loss c={cc}", np.sum(logloss(cc * y11 * f0)))
for lam in [0.05, 0.5]:
    wl, bl = logistic(x11[:, None], y11, lam)
    show(f"E3.3 ridge logistic lam={lam} w, b, threshold", [wl[0], bl, -bl / wl[0]])
    show(f"E3.3 ridge logistic lam={lam} p(+1) at 15", 1 / (1 + math.exp(-(wl[0] * 15 + bl))))
show("E3.3 sigma(2)", 1 / (1 + math.exp(-2)))

# E3.4 SVM vs LS on the machine data
sv = svm_hard(X12, y12)
wS, bS, SS, aS = sv
show("E3.4 SVM w", wS)
show("E3.4 SVM b", bS)
show("E3.4 SVM support points", X12[list(SS)])
show("E3.4 SVM alphas", aS)
show("E3.4 SVM |w|, margin width 2/|w|", [np.linalg.norm(wS), 2 / np.linalg.norm(wS)])
show("E3.4 SVM y f at support", y12[list(SS)] * (X12[list(SS)] @ wS + bS))
distS = np.abs(X12 @ wS + bS) / np.linalg.norm(wS)
show("E3.4 SVM distances", distS)
distL = np.abs(X12 @ w0 + b0) / np.linalg.norm(w0)
show("E3.4 LS distances", distL)
show("E3.4 LS min distance, at point", [distL.min(), distL.argmin() + 1])
show("E3.4 SVM min distance", distS.min())
show("E3.4 angle LS vs SVM normal", angle(w0, wS))
show("E3.4 SVM boundary slope", -wS[0] / wS[1])
show("E3.4 SVM boundary at x1=3: x2", -(wS[0] * 3 + bS) / wS[1])
show("E3.4 LS boundary at x1=3: x2", -(w0[0] * 3 + b0) / w0[1])
# far point added to the machine data: LS moves, SVM does not
Xfar = np.vstack([X12, [[9, 9]]])
yfar = np.r_[y12, 1]
wF, bF = rls(Xfar, yfar, 0)
show("E3.4 LS with (9,9) w, b", np.r_[wF, bF])
show("E3.4 LS with (9,9) errors", np.sum(np.sign(Xfar @ wF + bF) != yfar))
show("E3.4 LS with (9,9) score (3.6,3.4)", wF @ Xf[0] + bF)
svF = svm_hard(Xfar, yfar)
check(np.allclose(svF[0], wS) and abs(svF[1] - bS) < 1e-9, "E3.4 SVM unchanged by far point")

# =========================================================================== quizzes
# Q1
show("Q1 1D w lam: S=40 g=12 lam=20", 12 / 60)
show("Q1 b = ybar - w xbar: 0.5 - 0.2*5", 0.5 - 0.2 * 5)
show("Q1 threshold -b/w: b=-0.5 w=0.2", 2.5)
show("Q1 score w=(2,-1) b=0.5 at (1,3)", 2 * 1 - 3 + 0.5)
show("Q1 ybar 7 pos 3 neg", (7 - 3) / 10)
show("Q1 2n+n-/n 6,2", 2 * 6 * 2 / 8)
show("Q1 normal eq bottom-right n", 12)
# Q2
show("Q2 centroid score 5 of 20", 5 / 20)
show("Q2 third score 0.45, 0.35", 1 - 0.45 - 0.35)
show("Q2 +-1 score of 0.7", 2 * 0.7 - 1)
show("Q2 triple point K=4", 1 / 4)
show("Q2 number of classifiers K=5", 5)
show("Q2 half-planes K=4", 3)
# Q3
show("Q3 squared loss z=3", (1 - 3) ** 2)
show("Q3 hinge z=0.25", 0.75)
show("Q3 logistic z=0", math.log(2))
show("Q3 distance w=(6,8) b=-10 x=(3,1)", abs(6 * 3 + 8 * 1 - 10) / 10)
show("Q3 margin width |w|=0.5", 2 / 0.5)
show("Q3 sigma(0)", 0.5)
show("Q3 sigma(ln 3)", 1 / (1 + math.exp(-math.log(3))))
show("Q3 logistic slope z=3", -1 / (1 + math.exp(3)))
show("Q3 squared slope z=3", 2 * (3 - 1))

# =========================================================================== review
show("R ybar 2 pos 6 neg", (2 - 6) / 8)
show("R w 1D S=50 g=10 lam=0", 10 / 50)
show("R w 1D S=50 g=10 lam=50", 10 / 100)
show("R centroid 6 12 2", [6 / 20, 12 / 20, 2 / 20])
show("R missing score 0.2 0.5", 0.3)
show("R squared loss z=-2", 9)
show("R logistic z=1", math.log(1 + math.exp(-1)))
show("R distance w=(1,0) b=-2 x=(5,7)", 3)
show("R svm 1D -1 at 2, +1 at 6: w, b", [0.5, -2])
show("R 2n+n-/n 4,4", 4)

# =========================================================================== practice
# PP1: 1-D by hand
x1 = np.array([-3, -1, 2, 6.]); y1 = np.array([-1, -1, 1, 1.])
show("PP1 xbar, ybar", [x1.mean(), y1.mean()])
show("PP1 S, g", [np.sum((x1 - x1.mean()) ** 2), np.sum((x1 - x1.mean()) * y1)])
for lam in [0, 21]:
    w, b = rls(x1[:, None], y1, lam)
    show(f"PP1 lam={lam} w, b, threshold", [w[0], b, -b / w[0]])
# PP2: normal equations numbers for a 1-feature, 5-point set
x2 = np.array([0.5, 1.5, 2, 3.5, 4.5]); y2 = np.array([1, 1, -1, -1, -1.])
show("PP2 sum x^2, sum x, n, sum xy, sum y", [np.sum(x2 ** 2), np.sum(x2), 5, np.sum(x2 * y2), np.sum(y2)])
w, b = rls(x2[:, None], y2, 2)
show("PP2 lam=2 w, b", [w[0], b])
show("PP2 lam=2 threshold", -b / w[0])
check(abs(w - (-28 / 61)) < 1e-12 and abs(b - 55 / 61) < 1e-12, "PP2 exact fractions")
show("PP2 -28/61, 55/61", [-28 / 61, 55 / 61])
# PP3: balanced classes, large lambda
show("PP3 ybar balanced", 0)
# PP4: centroid scores, K = 4
show("PP4 shares", np.array([5, 3, 2, 10]) / 20)
# PP5: missing score
show("PP5 f3", 1 - 0.5 - 0.2)
# PP6: +-1 targets
show("PP6 scores", 2 * np.array([0.6, 0.3, 0.1]) - 1)
# PP7: losses at z = 4 and z = -0.5
show("PP7 z=4 sq, hinge, log", [(1 - 4) ** 2, 0, logloss(4.0)])
show("PP7 z=-0.5 sq, hinge, log", [(1 + 0.5) ** 2, 1.5, logloss(-0.5)])
# PP8: distance
show("PP8 f, distance", [3 * 2 + 4 * 1 - 5, (3 * 2 + 4 * 1 - 5) / 5])
# PP9: 1-D SVM
x9 = np.array([1, 2.5, 5.5, 7.]); y9 = np.array([-1, -1, 1, 1.])
sv9 = svm_hard(x9[:, None], y9)
show("PP9 w, b, threshold, width", [sv9[0][0], sv9[1], -sv9[1] / sv9[0][0], 2 / abs(sv9[0][0])])
# PP10: logistic probabilities
p10 = 0.9
show("PP10 sigma(2), ln 9", [1 / (1 + math.exp(-2)), math.log(p10 / (1 - p10))])

# =========================================================================== EXPECTED
EXPECTED = {
    # §1 E1.1
    "E1.1 xbar, ybar": ([13, -0.2], 1), "E1.1 S, g": ([88, 18], 0), "E1.1 mu+, mu-": ([17.5, 10], 1),
    "E1.1 2 n+ n- / n": (2.4, 1), "E1.1 sum x, mu+ - mu-": ([65, 7.5], 1),
    "E1.1 deviations, squares": ([-5, -3, -1, 2, 7, 25, 9, 1, 4, 49], 0),
    "E1.1 lam=0 w, b, threshold": ([0.2045, -2.8591, 13.98], [4, 4, 2]), "E1.1 lam=0 errors": (0, 0),
    "E1.1 lam=50 w, b, threshold": ([0.1304, -1.8957, 14.53], [4, 4, 2]), "E1.1 lam=50 errors": (0, 0),
    "E1.1 lam=200 w, b, threshold": ([0.0625, -1.0125, 16.20], [4, 4, 2]), "E1.1 lam=200 errors": (1, 0),
    "E1.1 lam=0 score at 15": (0.2091, 4), "E1.1 lam=50 score at 15": (0.0609, 4),
    "E1.1 lam=200 score at 15": (-0.0750, 4), "E1.1 lam at which threshold = 15": (92, 0),
    # E1.2
    "E1.2 X": ([[1.2, 1], [2, 1.6], [0.8, 4], [3, 2.2], [2.4, 0.5], [3.6, 3.4], [5, 3], [4.4, 5.6]], 1),
    "E1.2 X^T X": ([[78.16, 67.28], [67.28, 76.57]], 2), "E1.2 X^T 1": ([22.4, 21.3], 1),
    "E1.2 X^T y": ([3.6, 2.7], 1), "E1.2 1^T y": (-2, 0), "E1.2 ybar": (-0.25, 2),
    "E1.2 lam=0 w": ([0.4890, 0.2160], 4), "E1.2 lam=0 b": (-2.1942, 4), "E1.2 lam=0 |w|": (0.5346, 4),
    "E1.2 lam=0 score (3.6,3.4)": (0.3005, 4), "E1.2 lam=0 errors": (0, 0),
    "E1.2 lam=4 w": ([0.3902, 0.2114], 4), "E1.2 lam=4 b": (-1.9054, 4), "E1.2 lam=4 |w|": (0.4438, 4),
    "E1.2 lam=4 score (3.6,3.4)": (0.2181, 4), "E1.2 lam=4 errors": (0, 0),
    "E1.2 lam=40 w": ([0.1501, 0.1149], 4), "E1.2 lam=40 b": (-0.9762, 4), "E1.2 lam=40 |w|": (0.1890, 4),
    "E1.2 lam=40 score (3.6,3.4)": (-0.0452, 4), "E1.2 lam=40 errors": (1, 0),
    "E1.2 lam=400 w": ([0.0218, 0.0187], 4), "E1.2 lam=400 b": (-0.3609, 4), "E1.2 lam=400 |w|": (0.0287, 4),
    "E1.2 lam=400 score (3.6,3.4)": (-0.2188, 4), "E1.2 lam=400 errors": (3, 0),
    "E1.2 flip lambda (3.6,3.4)": (28.34, 2),
    # E1.3
    "E1.3 free w, b": ([0.3902, 0.2114, -1.9054], 4), "E1.3 free shifted w, b": ([0.3902, 0.2114, -7.9212], 4),
    "E1.3 free b - w.c": (-7.9212, 4), "E1.3 free errors original, shifted": ([0, 0], 0),
    "E1.3 pen w, b": ([0.1463, 0.0520, -0.5321], 4), "E1.3 pen shifted w, b": ([0.0386, -0.0386, -0.1708], 4),
    "E1.3 pen errors original, shifted": ([1, 3], 0),
    # E1.4
    "E1.2 mu+": ([4.3333, 4], 4), "E1.2 mu-": ([1.88, 1.86], 2), "E1.2 mu+ - mu-": ([2.4533, 2.14], 4),
    "E1.2 2n+n-/n": (3.75, 2), "E1.4 g": ([9.2, 8.025], 3), "E1.2 centred g": ([9.2, 8.025], 3),
    "E1.2 lam=0 angle to d": (17.27, 2), "E1.2 lam=4 angle to d": (12.65, 2), "E1.2 lam=40 angle to d": (3.66, 2),
    "E1.2 lam=400 angle to d": (0.45, 2), "E1.4 lam=4000 angle to d": (0.05, 2),
    "E1.2 lam=0 lam*w": ([0, 0], 0), "E1.2 lam=4 lam*w": ([1.5607, 0.8457], 4),
    "E1.2 lam=40 lam*w": ([6.0044, 4.5963], 4), "E1.2 lam=400 lam*w": ([8.7204, 7.4867], 4),
    "E1.4 lam=4000 lam*w": ([9.1495, 7.9680], 4), "E1.4 lam=4000 scores range": ([-0.2570, -0.2405], 4),
    # quiz 1
    "Q1 1D w lam: S=40 g=12 lam=20": (0.2, 4), "Q1 b = ybar - w xbar: 0.5 - 0.2*5": (-0.5, 4),
    "Q1 threshold -b/w: b=-0.5 w=0.2": (2.5, 4), "Q1 score w=(2,-1) b=0.5 at (1,3)": (-0.5, 4),
    "Q1 ybar 7 pos 3 neg": (0.4, 4), "Q1 2n+n-/n 6,2": (3, 4), "Q1 normal eq bottom-right n": (12, 0),
    # §2 E2.1
    "E2.1 A^T A": ([[112.25, 81.5, 31.5], [81.5, 99, 27], [31.5, 27, 11]], 2),
    "E2.1 A^T Y": ([[5, 13.5, 13], [5, 3.5, 18.5], [4, 3, 4]], 1),
    "E2.1 theta plastic (w1,w2,b)": ([-0.2714, -0.1125, 1.4172], 4),
    "E2.1 theta glass": ([0.2512, -0.1501, -0.0780], 4), "E2.1 theta metal": ([0.0203, 0.2627, -0.3392], 4),
    "E2.1 sum of thetas": ([0, 0, 1], 6),
    "E2.1 scores point 1": ([1.033, 0.023, -0.056], 3), "E2.1 scores point 2": ([0.954, 0.224, -0.177], 3),
    "E2.1 scores point 3": ([0.705, 0.199, 0.095], 3), "E2.1 scores point 4": ([1.056, -0.253, 0.196], 3),
    "E2.1 scores point 5": ([0.219, 0.777, 0.005], 3), "E2.1 scores point 6": ([0.004, 1.103, -0.106], 3),
    "E2.1 scores point 7": ([-0.029, 0.752, 0.277], 3), "E2.1 scores point 8": ([0.153, 0.075, 0.772], 3),
    "E2.1 scores point 9": ([-0.231, 0.176, 1.055], 3), "E2.1 scores point 10": ([0.176, -0.201, 1.025], 3),
    "E2.1 scores point 11": ([-0.039, 0.125, 0.914], 3), "E2.1 training correct": (11, 0),
    # E2.2
    "E2.2 centroid plastic": ([1.25, 1.25], 2), "E2.2 centroid glass": ([4.5, 1.1667], 4),
    "E2.2 centroid metal": ([3.25, 4.625], 3), "E2.2 dist to centroids": ([2.5739, 1.6667, 2.1397], 4),
    "E2.2 overall centroid": ([2.8636, 2.4545], 4), "E2.2 4/11, 3/11": ([0.3636, 0.2727], 4),
    "E2.2 scores at centroid": ([0.3636, 0.2727, 0.3636], 4),
    "E2.2 move from centroid": ([0.6364, 0.0455], 4), "E2.2 score changes": ([-0.1778, 0.1530, 0.0248], 4),
    "E2.2 scores at (3.5,2.5)": ([0.1858, 0.4257, 0.3885], 4), "E2.2 glass - metal gap": (0.04, 2),
    # E2.3
    "E2.3 f_plastic - f_glass coefficients": ([-0.5226, 0.0376, 1.4951], 4),
    "E2.3 f_glass - f_metal coefficients": ([0.2309, -0.4128, 0.2612], 4),
    "E2.3 f_plastic - f_metal coefficients": ([-0.2917, -0.3752, 1.7564], 4),
    "E2.3 triple point": ([3.0284, 2.3265], 4), "E2.3 scores at triple point": ([0.3333, 0.3333, 0.3333], 4),
    "E2.3 plastic/glass boundary at x2=1: x1": (2.9329, 4), "E2.3 scores there": ([0.5085, 0.5085, -0.0170], 4),
    # E2.4
    "E2.4 linear thetas (slope; intercept) cold": ([-0.0365, 0.8446], 4),
    "E2.4 linear thetas mild": ([0, 0.3333], 4), "E2.4 linear thetas hot": ([0.0365, -0.1779], 4),
    "E2.4 mean temperature": (14, 0), "E2.4 linear scores t=11": ([0.4429, 0.3333, 0.2238], 4),
    "E2.4 linear scores t=14": ([0.3333, 0.3333, 0.3333], 4), "E2.4 linear correct (strict)": (6, 0),
    "E2.4 quad theta mild (t, t^2, 1)": ([0.1160, -0.0041, 0.0131], 4),
    "E2.4 quad scores t=14": ([0.0876, 0.8247, 0.0876], 4), "E2.4 mild interval": ([5.66, 22.34], 2),
    "E2.4 quad correct": (9, 0),
    # quiz 2
    "Q2 centroid score 5 of 20": (0.25, 4), "Q2 third score 0.45, 0.35": (0.2, 4), "Q2 +-1 score of 0.7": (0.4, 4),
    "Q2 triple point K=4": (0.25, 4), "Q2 number of classifiers K=5": (5, 0), "Q2 half-planes K=4": (3, 0),
    # §3 E3.1
    "E3.1 z": ([-1, 0, 0.5, 1, 2, 3], 1), "E3.1 zero-one": ([1, 1, 0, 0, 0, 0], 0),
    "E3.1 squared": ([4, 1, 0.25, 0, 1, 4], 2),
    "E3.1 logistic": ([1.3133, 0.6931, 0.4741, 0.3133, 0.1269, 0.0486], 4),
    "E3.1 hinge": ([2, 1, 0.5, 0, 0, 0], 1), "E3.1 ln 2": (0.6931, 4),
    # E3.2
    "E3.2 LS before w, b, threshold": ([0.2045, -2.8591, 13.98], [4, 4, 2]), "E3.2 LS before errors": (0, 0),
    "E3.2 LS after mean, S, g": ([18.4286, 611.7143, 50.5714], 4), "E3.2 LS after ybar": (0.1429, 4),
    "E3.2 LS after w, b, threshold": ([0.0827, -1.3807, 16.70], [4, 4, 2]), "E3.2 LS after errors": (1, 0),
    "E3.2 LS after score at 15": (-0.1406, 4), "E3.2 LS after score at 34": (1.43, 2),
    "E3.2 SVM before w, b, threshold": ([0.6667, -9, 13.5], [4, 0, 1]),
    "E3.2 SVM after w, b, threshold": ([0.6667, -9, 13.5], [4, 0, 1]),
    "E3.2 SVM before support": ([12, 15], 0), "E3.2 SVM after support": ([12, 15], 0),
    "E3.2 logistic before w, b, threshold": ([1.8409, -24.8669, 13.51], [4, 4, 2]),
    "E3.2 logistic after w, b, threshold": ([1.8409, -24.8669, 13.51], [4, 4, 2]),
    # E3.3
    "E3.3 margins of f0": ([3.6667, 2.3333, 1, 1, 4.3333], 4),
    "E3.3 loss c=1": (0.7574, 4), "E3.3 loss c=2": (0.2640, 4), "E3.3 loss c=4": (0.0364, 4),
    "E3.3 loss c=8": (0.0007, 4),
    "E3.3 ridge logistic lam=0.05 w, b, threshold": ([1.8409, -24.8669, 13.51], [4, 4, 2]),
    "E3.3 ridge logistic lam=0.05 p(+1) at 15": (0.9397, 4),
    "E3.3 ridge logistic lam=0.5 w, b, threshold": ([0.8618, -11.7664, 13.65], [4, 4, 2]),
    "E3.3 ridge logistic lam=0.5 p(+1) at 15": (0.7615, 4),
    # E3.4
    "E3.4 SVM w": ([0.9677, 1.1828], 4), "E3.4 SVM b": (-6.5054, 4),
    "E3.4 SVM support points": ([[0.8, 4], [3, 2.2], [3.6, 3.4]], 1),
    "E3.4 SVM |w|, margin width 2/|w|": ([1.5282, 1.3087], 4), "E3.4 SVM min distance": (0.6543, 4),
    "E3.4 SVM y f at support": ([1, 1, 1], 4),
    "E3.4 LS min distance, at point": ([0.4716, 4], [4, 0]), "E3.4 angle LS vs SVM normal": (26.88, 2),
    "E3.4 LS with (9,9) w, b": ([0.2674, 0.0663, -1.2673], 4), "E3.4 LS with (9,9) errors": (1, 0),
    "E3.4 LS with (9,9) score (3.6,3.4)": (-0.0792, 4),
    # quiz 3
    "Q3 squared loss z=3": (4, 4), "Q3 hinge z=0.25": (0.75, 4), "Q3 logistic z=0": (0.6931, 4),
    "Q3 distance w=(6,8) b=-10 x=(3,1)": (1.6, 4), "Q3 margin width |w|=0.5": (4, 4), "Q3 sigma(0)": (0.5, 4),
    "Q3 sigma(ln 3)": (0.75, 4), "Q3 logistic slope z=3": (-0.047, 3), "Q3 squared slope z=3": (4, 0),
    # review
    "R ybar 2 pos 6 neg": (-0.5, 4), "R w 1D S=50 g=10 lam=0": (0.2, 4), "R w 1D S=50 g=10 lam=50": (0.1, 4),
    "R 2n+n-/n 4,4": (4, 4), "R centroid 6 12 2": ([0.3, 0.6, 0.1], 4), "R missing score 0.2 0.5": (0.3, 4),
    "R squared loss z=-2": (9, 4), "R logistic z=1": (0.3133, 4), "R distance w=(1,0) b=-2 x=(5,7)": (3, 4),
    "R svm 1D -1 at 2, +1 at 6: w, b": ([0.5, -2], 4),
    # practice
    "PP1 xbar, ybar": ([1, 0], 4), "PP1 S, g": ([46, 12], 0),
    "PP1 lam=0 w, b, threshold": ([0.2609, -0.2609, 1], 4), "PP1 lam=21 w, b, threshold": ([0.1791, -0.1791, 1], 4),
    "PP2 sum x^2, sum x, n, sum xy, sum y": ([39, 12, 5, -8, -1], 4), "PP2 lam=2 w, b": ([-0.4590, 0.9016], 4),
    "PP2 lam=2 threshold": (1.9643, 4), "PP2 -28/61, 55/61": ([-0.4590, 0.9016], 4),
    "PP3 ybar balanced": (0, 0), "PP4 shares": ([0.25, 0.15, 0.1, 0.5], 4), "PP5 f3": (0.3, 4),
    "PP6 scores": ([0.2, -0.4, -0.8], 4),
    "PP7 z=4 sq, hinge, log": ([9, 0, 0.0181], 4), "PP7 z=-0.5 sq, hinge, log": ([2.25, 1.5, 0.9741], 4),
    "PP8 f, distance": ([5, 1], 4), "PP9 w, b, threshold, width": ([0.6667, -2.6667, 4, 3], 4),
    "PP10 sigma(2), ln 9": ([0.8808, 2.1972], 4),
}

for key, (val, nd) in EXPECTED.items():
    if key not in RESULTS:
        FAILS.append(f"{key}: not computed by the script")
        continue
    got = np.asarray(RESULTS[key], dtype=float).ravel()
    want = np.asarray(val, dtype=float).ravel()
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
