"""Module 6 (Least squares) — number verification.

Every number printed on modules/06-least-squares.html is computed here.
Run:  .venv/bin/python scripts/verify/m06_check.py
Exit code 0 = every value in EXPECTED matches (to the shown precision) and every
identity check passes.
"""
import sys
import numpy as np

np.set_printoptions(precision=4, suppress=True)
RESULTS = {}
FAILS = []


def show(key, val):
    RESULTS[key] = val
    print(f"{key:28s} {np.array2string(np.asarray(val), precision=6) if np.ndim(val) else f'{val:.6g}'}")


def check(cond, msg):
    if not cond:
        FAILS.append(msg)
        print("  CHECK FAILED:", msg)


def ls(A, b):
    return np.linalg.lstsq(A, b, rcond=None)[0]


def hinge(t, k):
    return np.maximum(t - k, 0.0)


# ---------------------------------------------------------------- §1 geometry
print("\n== §1 ==")
A = np.array([[1.0, 0], [0, 1], [1, 1]])
b = np.array([2.0, 1, 6])
x = np.linalg.solve(A.T @ A, A.T @ b)
r = b - A @ x
show("E1.1 x", x)
show("E1.1 p", A @ x)
show("E1.1 r", r)
show("E1.1 |r|^2", r @ r)
check(np.allclose(A.T @ r, 0), "E1.1 A^T r = 0")
a1 = A[:, 0]
c = a1 @ b / (a1 @ a1)
r1 = b - c * a1
show("E1.2 c", c)
show("E1.2 r", r1)
show("E1.2 |r|^2", r1 @ r1)

# ---------------------------------------------------------------- §2 normal eqs
print("\n== §2 ==")
t = np.array([0, np.pi / 2, np.pi, 3 * np.pi / 2])
A = np.column_stack([np.ones(4), np.cos(t)])
y = np.array([5.0, 2, 1, 4])
x = np.linalg.solve(A.T @ A, A.T @ y)
r = y - A @ x
show("E2.1 AtA", A.T @ A)
show("E2.1 Aty", A.T @ y)
show("E2.1 x", x)
show("E2.1 r", r)
show("E2.1 |r|^2", r @ r)
check(np.allclose(A.T @ r, 0), "E2.1 orthogonality")

a = np.array([1.0, 2, 2])
P = np.outer(a, a) / (a @ a)
bb = np.array([3.0, 0, 3])
show("E2.2 9P", 9 * P)
show("E2.2 Pb", P @ bb)
show("E2.2 r", bb - P @ bb)
check(np.allclose(P @ P, P) and np.allclose(P, P.T), "E2.2 P idempotent/symmetric")

A = np.array([[1.0, 2], [2, 4], [1, 2]])
b = np.array([1.0, 1, 4])
show("E2.3 det AtA", np.linalg.det(A.T @ A))
xmin = ls(A, b)
show("E2.3 min-norm x", xmin)
show("E2.3 p", A @ xmin)
check(np.isclose(xmin[0] + 2 * xmin[1], 7 / 6), "E2.3 line x1+2x2=7/6")

# ---------------------------------------------------------------- §3 line fitting
print("\n== §3 ==")
t3 = np.array([-2.0, -1, 0, 1, 2])
y3 = np.array([0.8, 2.1, 2.9, 4.2, 5.0])
A = np.column_stack([np.ones(5), t3])
x = np.linalg.solve(A.T @ A, A.T @ y3)
r = y3 - A @ x
show("E3.1 AtA", A.T @ A)
show("E3.1 Aty", A.T @ y3)
show("E3.1 x", x)
show("E3.1 r", r)
show("E3.1 |r|^2", r @ r)
check(np.isclose(r.sum(), 0) and np.isclose(r @ t3, 0), "E3.1 residual orthogonal")

t32 = np.append(t3, 8.0)
y32 = np.append(y3, 6.0)
A2 = np.column_stack([np.ones(6), t32])
x2 = ls(A2, y32)
show("E3.2 x", x2)
H = A2 @ np.linalg.solve(A2.T @ A2, A2.T)
show("E3.2 leverage", np.diag(H))
show("E3.2 trace H", np.trace(H))

for i, lab in [(2, "center"), (4, "end")]:
    yp = y3.copy()
    yp[i] += 1.0
    show(f"E3.3 x (+1 at {lab})", ls(A, yp))

years = t3 + 2023
Ay = np.column_stack([np.ones(5), years])
show("E3.4 x (years)", ls(Ay, y3))
show("E3.4 cond(AtA) centered", np.linalg.cond(A.T @ A))
show("E3.4 cond(AtA) years", np.linalg.cond(Ay.T @ Ay))

# ---------------------------------------------------------------- §4 hinge
print("\n== §4 ==")
t41 = np.arange(0, 4.01, 0.5)
y41 = np.array([1.1, 1.9, 3.05, 4.0, 3.7, 3.6, 3.15, 3.05, 2.75])
A = np.column_stack([np.ones_like(t41), t41, hinge(t41, 1.5)])
x = ls(A, y41)
r = y41 - A @ x
show("E4.1 x (alpha,beta,gamma)", x)
show("E4.1 slope after", x[1] + x[2])
show("E4.1 SSE", r @ r)
# naive two separate lines (no continuity), for comparison
L = t41 <= 1.5
xl = ls(np.column_stack([np.ones(L.sum()), t41[L]]), y41[L])
xr = ls(np.column_stack([np.ones((~L).sum()), t41[~L]]), y41[~L])
show("E4.1 left line", xl)
show("E4.1 right line", xr)
show("E4.1 jump at 1.5", (xr[0] + xr[1] * 1.5) - (xl[0] + xl[1] * 1.5))

t42 = np.arange(0, 11.0)
y42 = np.array([2.2, 3.4, 5.1, 6.3, 7.35, 7.25, 7.15, 7.45, 6.15, 5.35, 4.15])
A = np.column_stack([np.ones(11), t42, hinge(t42, 3.5), hinge(t42, 7.0)])
x = ls(A, y42)
r = y42 - A @ x
show("E4.2 x", x)
show("E4.2 slopes", np.array([x[1], x[1] + x[2], x[1] + x[2] + x[3]]))
show("E4.2 SSE", r @ r)
Aline = np.column_stack([np.ones(11), t42])
rl = y42 - Aline @ ls(Aline, y42)
show("E4.2 SSE single line", rl @ rl)

kappas = np.arange(0.5, 3.51, 0.5)
sses = []
for k in kappas:
    A = np.column_stack([np.ones_like(t41), t41, hinge(t41, k)])
    rr = y41 - A @ ls(A, y41)
    sses.append(rr @ rr)
show("E4.3 kappas", kappas)
show("E4.3 SSE", np.array(sses))

t44 = np.arange(6.0)
y44 = np.array([12.0, 19, 33, 52, 90, 148])
A = np.column_stack([np.ones(6), t44])
z = ls(A, np.log(y44))
show("E4.4 [ln c, k]", z)
show("E4.4 c", np.exp(z[0]))
show("E4.4 doubling time", np.log(2) / z[1])
show("E4.4 pred t=6", np.exp(z[0] + 6 * z[1]))

# ---------------------------------------------------------------- §5 model selection
print("\n== §5 ==")
x5 = np.round(np.arange(15) * 0.1, 10)
y5 = np.array([0.08, 0.31, 0.76, 0.84, 1.04, 0.87, 0.54, 0.38, -0.13, -0.37,
               -0.84, -0.89, -0.98, -0.93, -0.55])
val = np.arange(15) % 3 == 1
tr = ~val
show("E5 val x", x5[val])
tr_err, va_err = [], []
for d in range(10):
    V = np.vander(x5[tr], d + 1, increasing=True)
    w = ls(V, y5[tr])
    Vv = np.vander(x5[val], d + 1, increasing=True)
    tr_err.append(np.mean((V @ w - y5[tr]) ** 2))
    va_err.append(np.mean((Vv @ w - y5[val]) ** 2))
tr_err, va_err = np.array(tr_err), np.array(va_err)
show("E5.1 train MSE d=0..9", tr_err)
show("E5.1 val MSE d=0..9", va_err)
best = int(np.argmin(va_err))
show("E5.3 best degree", best)
check(np.all(np.diff(tr_err) <= 1e-12), "E5 train error non-increasing (P5.2)")
Vall = np.vander(x5, best + 1, increasing=True)
show("E5.3 refit coefs (all data)", ls(Vall, y5))

nodes = np.linspace(-1, 1, 11)
f = lambda s: 1 / (1 + 25 * s ** 2)
coef = np.linalg.solve(np.vander(nodes, 11, increasing=True), f(nodes))
grid = np.linspace(-1, 1, 2001)
err = np.abs(np.vander(grid, 11, increasing=True) @ coef - f(grid))
show("E5.2 max |p-f|", err.max())
show("E5.2 at x", grid[err.argmax()])
show("E5.2 p(0.95)", np.vander([0.95], 11, increasing=True) @ coef)
show("E5.2 f(0.95)", f(0.95))
show("E5.4 cond vander(train,10)", np.linalg.cond(np.vander(x5[tr], 10, increasing=True)))

# ---------------------------------------------------------------- §6 ridge
print("\n== §6 ==")
x61 = np.array([1.0, 2, 3, 4, 5, 6])
x62 = x61 + np.array([0.01, -0.02, 0.01, 0.02, -0.01, -0.01])
A6 = np.column_stack([x61, x62])
y6 = np.array([2.1, 3.9, 6.2, 7.8, 10.1, 11.9])


def ridge(A, y, lam):
    n = A.shape[1]
    return np.linalg.solve(A.T @ A + lam * np.eye(n), A.T @ y)


w0 = ridge(A6, y6, 0.0)
show("E6.1 w (lam=0)", w0)
yp = y6.copy()
yp[0] += 0.1
show("E6.1 w (lam=0, perturbed)", ridge(A6, yp, 0.0))
show("E6.1 w (lam=0.1)", ridge(A6, y6, 0.1))
show("E6.1 w (lam=0.1, perturbed)", ridge(A6, yp, 0.1))
lams = [0.0, 0.001, 0.01, 0.1, 0.5, 5.0, 50.0, 500.0]
norms_prev = np.inf
for lam in lams:
    w = ridge(A6, y6, lam)
    rr = y6 - A6 @ w
    show(f"E6.2 lam={lam:g} w", w)
    show(f"E6.2 lam={lam:g} |w|", np.linalg.norm(w))
    show(f"E6.2 lam={lam:g} |r|^2", rr @ rr)
    check(np.linalg.norm(w) <= norms_prev + 1e-12, "P6.3 |w| non-increasing")
    norms_prev = np.linalg.norm(w)
    show(f"E6.3 lam={lam:g} cond", np.linalg.cond(A6.T @ A6 + lam * np.eye(2)))
show("E6 eig AtA", np.linalg.eigvalsh(A6.T @ A6))
lam = 0.5
stacked = ls(np.vstack([A6, np.sqrt(lam) * np.eye(2)]), np.concatenate([y6, np.zeros(2)]))
show("E6.4 stacked lam=0.5", stacked)
check(np.allclose(stacked, ridge(A6, y6, lam)), "E6.4 stacked == ridge")

# ---------------------------------------------------------------- §7 multi-objective
print("\n== §7 ==")
y71 = np.array([1.0, 1.6, 1.1, 2.0, 2.4, 2.1, 3.0, 2.7, 3.4, 3.2])
n = len(y71)
D = np.diff(np.eye(n), axis=0)
show("E7.1 D shape", np.array(D.shape))
for lam in [0.0, 0.5, 2.0, 5.0, 50.0]:
    xs = np.linalg.solve(np.eye(n) + lam * D.T @ D, y71)
    J1 = np.sum((xs - y71) ** 2)
    J2 = np.sum((D @ xs) ** 2)
    show(f"E7.2 lam={lam:g} J1", J1)
    show(f"E7.2 lam={lam:g} J2", J2)
    if lam == 2.0:
        show("E7.1 x (lam=2)", xs)
show("E7.1 mean y", y71.mean())
show("E7.2 lam=inf J1", np.sum((y71 - y71.mean()) ** 2))
check(np.allclose(np.linalg.solve(np.eye(n) + 1e8 * D.T @ D, y71), y71.mean(), atol=1e-5),
      "E7.1 lam->inf gives the constant mean")

s1 = np.array([20.1, 19.9, 20.2])
s2 = np.array([21.0, 19.0, 20.6])
w1, w2 = 1 / 0.1 ** 2, 1 / 0.5 ** 2
est = (w1 * s1.sum() + w2 * s2.sum()) / (3 * w1 + 3 * w2)
show("E7.3 weights", np.array([w1, w2]))
show("E7.3 unweighted mean", np.concatenate([s1, s2]).mean())
show("E7.3 weighted estimate", est)
show("E7.3 lambda = s1^2/s2^2", 0.1 ** 2 / 0.5 ** 2)
Aw = np.ones((6, 1))
Wh = np.diag(np.sqrt([w1] * 3 + [w2] * 3))
check(np.isclose(ls(Wh @ Aw, Wh @ np.concatenate([s1, s2]))[0], est), "E7.3 weighted LS")

A1 = np.array([[1.0, 0], [0, 1], [1, 1]])
b1 = np.array([2.0, 1, 6])
g = np.array([1.0, 1])
for lam in [0.001, 0.1, 5.0, 1000.0]:
    xs = np.linalg.solve(A1.T @ A1 + lam * np.eye(2), A1.T @ b1 + lam * g)
    show(f"E7.4 lam={lam:g} x", xs)

# ---------------------------------------------------------------- §8 numerics
print("\n== §8 ==")
from fractions import Fraction as Fr
eps = 1e-7
A = np.array([[1, 1], [eps, 0], [0, eps]])
b = np.array([1, 1e-3, -1e-3])
x_ne = np.linalg.solve(A.T @ A, A.T @ b)
Q, R = np.linalg.qr(A)
x_qr = np.linalg.solve(R, Q.T @ b)
# exact solution in rational arithmetic (2x2 normal equations solved by Cramer's rule)
E, bf = Fr(eps), [Fr(1), Fr(1e-3), Fr(-1e-3)]
M = [[1 + E * E, Fr(1)], [Fr(1), 1 + E * E]]
v = [bf[0] + E * bf[1], bf[0] + E * bf[2]]
det = M[0][0] * M[1][1] - M[0][1] * M[1][0]
x_ex = np.array([float((v[0] * M[1][1] - M[0][1] * v[1]) / det),
                 float((M[0][0] * v[1] - M[1][0] * v[0]) / det)])
show("E8.1 cond(A)", np.linalg.cond(A))
show("E8.1 cond(AtA)", np.linalg.cond(A.T @ A))
show("E8.1 x exact", x_ex)
show("E8.1 x normal eq", x_ne)
show("E8.1 x QR", x_qr)
show("E8.1 relerr NE", np.linalg.norm(x_ne - x_ex) / np.linalg.norm(x_ex))
show("E8.1 relerr QR", np.linalg.norm(x_qr - x_ex) / np.linalg.norm(x_ex))
check(np.linalg.norm(x_qr - x_ex) < np.linalg.norm(x_ne - x_ex), "E8.1 QR beats NE")
xv = np.linspace(0, 1, 20)
V = np.vander(xv, 13, increasing=True)
show("E8.2 cond(V)", np.linalg.cond(V))
show("E8.2 cond(VtV)", np.linalg.cond(V.T @ V))
show("E8.2 cond(V)^2 (true cond of VtV)", np.linalg.cond(V) ** 2)
show("E8.2 1/machine eps", 1 / np.finfo(float).eps)
show("E8.1 cond(A)^2 (true cond of AtA)", np.linalg.cond(A) ** 2)
Mw = np.random.default_rng(2).standard_normal((6, 3))
check(np.isclose(np.linalg.cond(Mw) ** 2, np.linalg.cond(Mw.T @ Mw), rtol=1e-8),
      "cond(AtA) = cond(A)^2 for a well-conditioned A")

# ---------------------------------------------------------------- quizzes
print("\n== Quiz numbers ==")
# §1 Q: project (2,4) onto (1,1) -> 3,3, residual (-1,1)
show("Q1 proj", np.array([2.0, 4]) @ np.array([1, 1]) / 2)
# §2 Q: A=[1;1;1], b=(1,2,6) -> xhat = mean = 3
show("Q2 xhat", np.mean([1, 2, 6]))
# §2 Q: trace of P = rank
show("Q2 trace P (E2.2)", np.trace(P))
# §3 Q: slope for t=(-1,0,1), y=(1,2,6)
Aq = np.column_stack([np.ones(3), [-1, 0, 1]])
show("Q3 line", ls(Aq, np.array([1.0, 2, 6])))
# §3 Q: leverage of t=3 among t=(-1,0,1,3)
tq = np.array([-1.0, 0, 1, 3])
Aq = np.column_stack([np.ones(4), tq])
show("Q3 leverage", np.diag(Aq @ np.linalg.solve(Aq.T @ Aq, Aq.T)))
# §4 Q: hinge value f(4) with alpha=1,beta=2,gamma=-3,kappa=2.5
show("Q4 f(4)", 1 + 2 * 4 - 3 * (4 - 2.5))
show("Q2 c (E2.3 line x1+2x2=c)", np.array([1.0, 2, 1]) @ np.array([1.0, 1, 4]) / 6)
show("Q3 slope change (+0.5 at t=-2)", 0.5 * (-2 - 0) / 10)
show("Q4 slope after 2.5", 2 + (-3))
show("Q4 alpha2", 1 + (2 - (-0.5)) * 2)
# §4 Q: number of params: 3 knots -> 5
# §6 Q: scalar ridge: a=(1,1), y=(2,4): w=(a.y)/(a.a+lam), lam=2 -> 6/4=1.5
show("Q6 scalar ridge", 6 / (2 + 2))
# §7 Q: J1 = (x-3)^2, J2=(x-0)^2 -> x = 3/(1+lam); lam=2 -> 1
show("Q7 x", 3 / (1 + 2))
# §7 Q: weights sigma 0.2 vs 0.4 -> weight ratio 4
show("Q7 weight ratio", (1 / 0.2 ** 2) / (1 / 0.4 ** 2))
# §8 Q: cond(A)=1e3 -> cond(AtA)=1e6; digits left with cond(A)=1e6 via normal eqs ~ 16-12 = 4
show("Q8 cond(AtA)", (1e3) ** 2)
show("Q8 digits left", 16 - 2 * 6)
# Review quiz
show("R2 xhat", np.array([1.0, 2]) @ np.array([3.0, 1]) / 5)
show("R4 trace P", np.trace((lambda M: M @ np.linalg.solve(M.T @ M, M.T))(
    np.random.default_rng(0).standard_normal((10, 3)))))
show("R6 slope after knot", 0.5 + 1.5)
show("R7 params 2 knots", 2 + 2)
show("R9 points for degree 5", 5 + 1)
show("R11 scalar ridge", (np.array([1.0, 2]) @ np.array([2.0, 1])) / (5 + 3))
show("R13 weight sigma=0.5", 1 / 0.5 ** 2)
show("R14 cond(AtA)", (1e4) ** 2)

# ---------------------------------------------------------------- practice
print("\n== Practice ==")
pts = np.array([[3.0, 2.1], [1.1, 4.0], [-1.0, 1.9], [0.9, 0.0], [2.4, 3.4]])
Ac = np.column_stack([pts[:, 0], pts[:, 1], np.ones(5)])
DEF = ls(Ac, -(pts ** 2).sum(1))
ctr = -DEF[:2] / 2
show("PP1 D,E,F", DEF)
show("PP1 center", ctr)
show("PP1 radius", np.sqrt(ctr @ ctr - DEF[2]))
pl = np.array([[0, 0, 1.0], [1, 0, 3], [0, 1, 0], [1, 1, 2.2], [2, 1, 4.1]])
Ap = np.column_stack([np.ones(5), pl[:, 0], pl[:, 1]])
show("PP2 a,b,c", ls(Ap, pl[:, 2]))
show("PP4 weighted c", (4 * 2 + 1 * 4 + 1 * 9) / 6)
show("PP10 min-norm", ls(np.ones((3, 2)), np.array([1.0, 2, 6])))
# PP6: data exactly on the V-shaped broken line through (0,4), (1.5,2.5), (3.5,3.5); knot at 1.5
t6 = np.arange(0, 3.51, 0.5)
y6 = np.interp(t6, [0, 1.5, 3.5], [4, 2.5, 3.5])
A6 = np.column_stack([np.ones(len(t6)), t6, hinge(t6, 1.5)])
c6 = ls(A6, y6)
show("PP6 y", y6)
show("PP6 alpha,beta,gamma", c6)
show("PP6 SSE", np.sum((A6 @ c6 - y6) ** 2))
# PP7: a given (invented) error table; choose by validation error
tr7 = np.array([4.10, 1.62, 0.88, 0.85, 0.61, 0.32])
va7 = np.array([4.35, 1.90, 1.02, 1.15, 1.87, 3.40])
show("PP7 best degree by validation", np.argmin(va7) + 1)
show("PP7 best degree by training", np.argmin(tr7) + 1)
# PP9: slope sensitivity d(slope)/d(y_i) = (t_i - tbar) / sum (t - tbar)^2
t9 = np.array([-2.0, -1, 0, 1, 2, 7])
sens = (t9 - t9.mean()) / np.sum((t9 - t9.mean()) ** 2)
show("PP9 tbar", t9.mean())
show("PP9 Sxx", np.sum((t9 - t9.mean()) ** 2))
show("PP9 sensitivities", sens)
A9 = np.column_stack([np.ones(6), t9])
y9 = np.random.default_rng(1).standard_normal(6)
e = np.zeros(6); e[5] = 1
check(np.isclose(ls(A9, y9 + e)[1] - ls(A9, y9)[1], sens[5]), "PP9 sensitivity formula")

# ---------------------------------------------------------------- compare with page
# key: (value as printed on the page, decimals shown). Negative decimals = rounding to
# 10^-nd, used for values the page shows in scientific notation (e.g. 8.4e12 -> -11).
EXPECTED = {
    # §1
    "E1.1 x": ([3, 2], 4), "E1.1 p": ([3, 2, 5], 4), "E1.1 r": ([-1, -1, 1], 4),
    "E1.1 |r|^2": (3, 4), "E1.2 c": (4, 4), "E1.2 r": ([-2, 1, 2], 4), "E1.2 |r|^2": (9, 4),
    # §2
    "E2.1 AtA": ([[4, 0], [0, 2]], 4), "E2.1 Aty": ([12, 4], 4), "E2.1 x": ([3, 2], 4),
    "E2.1 r": ([0, -1, 0, 1], 4), "E2.1 |r|^2": (2, 4),
    "E2.2 9P": ([[1, 2, 2], [2, 4, 4], [2, 4, 4]], 4), "E2.2 Pb": ([1, 2, 2], 4),
    "E2.2 r": ([2, -2, 1], 4), "E2.3 det AtA": (0, 6),
    "E2.3 min-norm x": ([0.2333, 0.4667], 4), "E2.3 p": ([1.1667, 2.3333, 1.1667], 4),
    # §3
    "E3.1 AtA": ([[5, 0], [0, 10]], 4), "E3.1 Aty": ([15, 10.5], 4), "E3.1 x": ([3, 1.05], 4),
    "E3.1 r": ([-0.1, 0.15, -0.1, 0.15, -0.1], 4), "E3.1 |r|^2": (0.075, 4),
    "E3.2 x": ([2.8579, 0.4816], 4),
    "E3.2 leverage": ([0.342, 0.253, 0.195, 0.168, 0.174, 0.868], 3), "E3.2 trace H": (2, 4),
    "E3.3 x (+1 at center)": ([3.2, 1.05], 4), "E3.3 x (+1 at end)": ([3.2, 1.25], 4),
    "E3.4 x (years)": ([-2121.15, 1.05], 2), "E3.4 cond(AtA) centered": (2, 4),
    "E3.4 cond(AtA) years": (8.4e12, -11),
    # §4
    "E4.1 x (alpha,beta,gamma)": ([1.0356, 1.9683, -2.46], 4), "E4.1 slope after": (-0.4917, 4),
    "E4.1 SSE": (0.0455, 4), "E4.1 left line": ([1.035, 1.97], 3),
    "E4.1 right line": ([4.72, -0.49], 3), "E4.1 jump at 1.5": (-0.005, 3),
    "E4.2 x": ([2.1121, 1.4433, -1.3950, -1.0982], 4),
    "E4.2 slopes": ([1.4433, 0.0484, -1.0499], 4), "E4.2 SSE": (0.1531, 4),
    "E4.2 SSE single line": (26.4860, 4),
    "E4.3 SSE": ([2.9052, 0.9619, 0.0455, 0.7718, 1.7884, 3.0261, 3.9843], 4),
    "E4.4 [ln c, k]": ([2.4660, 0.5052], 4), "E4.4 c": (11.775, 3),
    "E4.4 doubling time": (1.372, 3), "E4.4 pred t=6": (244, 0),
    # §5
    "E5.1 train MSE d=0..9": ([0.45440, 0.17160, 0.14118, 0.00450, 0.00188, 0.00152,
                               0.00142, 0.00108, 0.00001, 0.00000], 5),
    "E5.1 val MSE d=0..9": ([0.57908, 0.20869, 0.15247, 0.02689, 0.01863, 0.01481,
                             0.01284, 0.02284, 0.10281, 0.11765], 5),
    "E5.3 best degree": (6, 0),
    "E5.3 refit coefs (all data)": ([0.072, 1.668, 16.474, -59.914, 69.483, -35.762, 7.247], 3),
    "E5.2 max |p-f|": (1.9156, 4), "E5.2 at x": (0.94, 2), "E5.2 p(0.95)": (1.924, 3),
    "E5.2 f(0.95)": (0.042, 3), "E5.4 cond vander(train,10)": (2.1e7, -6),
    # §6
    "E6.1 w (lam=0)": ([1.2664, 0.7295], 4), "E6.1 w (lam=0, perturbed)": ([0.3998, 1.5974], 4),
    "E6.1 w (lam=0.1)": ([0.9992, 0.9957], 4),
    "E6.1 w (lam=0.1, perturbed)": ([0.9946, 1.0014], 4),
    "E6.2 lam=0 w": ([1.2664, 0.7295], 4), "E6.2 lam=0 |w|": (1.4615, 4),
    "E6.2 lam=0 |r|^2": (0.1176, 4),
    "E6.2 lam=0.001 w": ([1.0982, 0.8977], 4), "E6.2 lam=0.001 |w|": (1.4184, 4),
    "E6.2 lam=0.001 |r|^2": (0.1176, 4),
    "E6.2 lam=0.01 w": ([1.0131, 0.9827], 4), "E6.2 lam=0.01 |w|": (1.4114, 4),
    "E6.2 lam=0.01 |r|^2": (0.1177, 4),
    "E6.2 lam=0.1 w": ([0.9992, 0.9957], 4), "E6.2 lam=0.1 |w|": (1.4106, 4),
    "E6.2 lam=0.1 |r|^2": (0.1178, 4),
    "E6.2 lam=0.5 w": ([0.9957, 0.9948], 4), "E6.2 lam=0.5 |w|": (1.4075, 4),
    "E6.2 lam=0.5 |r|^2": (0.1204, 4),
    "E6.2 lam=5 w": ([0.9715, 0.9711], 4), "E6.2 lam=5 |w|": (1.3736, 4),
    "E6.2 lam=5 |r|^2": (0.3769, 4),
    "E6.2 lam=50 w": ([0.7830, 0.7827], 4), "E6.2 lam=50 |w|": (1.1071, 4),
    "E6.2 lam=50 |r|^2": (16.9591, 4),
    "E6.2 lam=500 w": ([0.2663, 0.2662], 4), "E6.2 lam=500 |w|": (0.3765, 4),
    "E6.2 lam=500 |r|^2": (194.94, 2),
    "E6.3 lam=0 cond": (3.06e5, -3), "E6.3 lam=0.001 cond": (1.14e5, -3),
    "E6.3 lam=0.01 cond": (1.72e4, -2), "E6.3 lam=0.1 cond": (1810, 0),
    "E6.3 lam=0.5 cond": (364.4, 1), "E6.3 lam=5 cond": (37.4, 1),
    "E6.3 lam=50 cond": (4.64, 2), "E6.3 lam=500 cond": (1.36, 2),
    "E6 eig AtA": ([0.000595, 181.94], [6, 2]), "E6.4 stacked lam=0.5": ([0.9957, 0.9948], 4),
    # §7
    "E7.1 x (lam=2)": ([1.317, 1.476, 1.572, 1.904, 2.189, 2.368, 2.681, 2.834, 3.055, 3.103], 3),
    "E7.1 mean y": (2.25, 4),
    "E7.2 lam=0 J1": (0, 4), "E7.2 lam=0 J2": (3.1, 4),
    "E7.2 lam=0.5 J1": (0.3055, 4), "E7.2 lam=0.5 J2": (0.8477, 4),
    "E7.2 lam=2 J1": (0.7124, 4), "E7.2 lam=2 J2": (0.4305, 4),
    "E7.2 lam=5 J1": (1.2732, 4), "E7.2 lam=5 J2": (0.2580, 4),
    "E7.2 lam=50 J1": (4.6399, 4), "E7.2 lam=50 J2": (0.0160, 4),
    "E7.2 lam=inf J1": (6.405, 3),
    "E7.3 weights": ([100, 4], 4), "E7.3 unweighted mean": (20.1333, 4),
    "E7.3 weighted estimate": (20.0718, 4), "E7.3 lambda = s1^2/s2^2": (0.04, 4),
    "E7.4 lam=0.001 x": ([2.9990, 2.0000], 4), "E7.4 lam=0.1 x": ([2.9062, 1.9971], 4),
    "E7.4 lam=5 x": ([1.6458, 1.4792], 4), "E7.4 lam=1000 x": ([1.0050, 1.0040], 4),
    # §8
    "E8.1 cond(A)": (1.41e7, -5), "E8.1 cond(AtA)": (1.98e14, -12),
    "E8.1 cond(A)^2 (true cond of AtA)": (2.0e14, -13),
    "E8.1 x exact": ([10000.5, -9999.5], 1), "E8.1 x normal eq": ([10008.5, -10007.5], 1),
    "E8.1 x QR": ([10000.5, -9999.5], 1), "E8.1 relerr NE": (8e-4, 4),
    "E8.1 relerr QR": (5e-16, 16),
    "E8.2 cond(V)": (1.08e9, -7), "E8.2 cond(V)^2 (true cond of VtV)": (1.16e18, -16),
    "E8.2 1/machine eps": (4.5e15, -14),
    # quizzes
    "Q1 proj": (3, 4), "Q2 xhat": (3, 4), "Q2 trace P (E2.2)": (1, 4),
    "Q2 c (E2.3 line x1+2x2=c)": (7 / 6, 6),
    "Q3 line": ([3, 2.5], 4), "Q3 leverage": ([None, None, None, 0.8286], 4),
    "Q3 slope change (+0.5 at t=-2)": (-0.1, 4),
    "Q4 f(4)": (4.5, 4), "Q4 slope after 2.5": (-1, 4), "Q4 alpha2": (6, 4),
    "Q6 scalar ridge": (1.5, 4), "Q7 x": (1, 4), "Q7 weight ratio": (4, 4),
    "Q8 cond(AtA)": (1e6, 0), "Q8 digits left": (4, 0),
    "R2 xhat": (1, 4), "R4 trace P": (3, 4), "R6 slope after knot": (2, 4),
    "R7 params 2 knots": (4, 0), "R9 points for degree 5": (6, 0),
    "R11 scalar ridge": (0.5, 4), "R13 weight sigma=0.5": (4, 4), "R14 cond(AtA)": (1e8, 0),
    # practice
    "PP1 D,E,F": ([-1.9916, -3.9916, 0.9780], 4), "PP1 center": ([0.9958, 1.9958], 4),
    "PP1 radius": (1.9992, 4), "PP2 a,b,c": ([0.98, 2.04, -0.92], 4),
    "PP4 weighted c": (3.5, 4), "PP10 min-norm": ([1.5, 1.5], 4),
    "PP6 y": ([4, 3.5, 3, 2.5, 2.75, 3, 3.25, 3.5], 4),
    "PP6 alpha,beta,gamma": ([4, -1, 1.5], 4), "PP6 SSE": (0, 6),
    "PP7 best degree by validation": (3, 0), "PP7 best degree by training": (6, 0),
    "PP9 tbar": (1.1667, 4), "PP9 Sxx": (50.8333, 4),
    "PP9 sensitivities": ([-0.0623, -0.0426, -0.0230, -0.0033, 0.0164, 0.1148], 4),
}

# ---------------------------------------------------------------- decimal-audit supplement
# Intermediate values printed on the page (sums, rounded neighbours, mantissas of
# values shown as a.bc x 10^k, data literals). Added in the plain-language pass.
A31 = np.column_stack([np.ones(5), t3])
r31 = y3 - A31 @ ls(A31, y3)
show("AUD E3.1 fitted", A31 @ ls(A31, y3))
show("AUD E3.1 residual sums (neg, pos)", [r31[r31 < 0].sum(), r31[r31 > 0].sum()])
show("AUD E3.2 old line at t=8", 3 + 1.05 * 8)
show("AUD E3.2 Stt", np.sum((t32 - t32.mean()) ** 2))
show("AUD E3.4 cond years / 1e12", RESULTS["E3.4 cond(AtA) years"] / 1e12)
sse_k = []
for kk in (1.0, 2.0):
    Ak = np.column_stack([np.ones_like(t41), t41, hinge(t41, kk)])
    rk = y41 - Ak @ ls(Ak, y41)
    sse_k.append(rk @ rk)
show("AUD E4.3 SSE neighbours (k=1, k=2)", sse_k)
show("AUD E5.1 validation t", x5[val])
show("AUD E5.3 val MSE spread d=4..6", va_err[4:7].max() - va_err[4:7].min())
A6r = np.column_stack([x61, x62])   # the §6 ridge design (A6 is reused for a practice problem above)
show("AUD E6 x2 data", A6r[:, 1])
c6 = [np.linalg.cond(A6r.T @ A6r + l_ * np.eye(2)) for l_ in (0.0, 0.001, 0.01)]
show("AUD E6.3 cond mantissas (e5, e5, e4)", [c6[0] / 1e5, c6[1] / 1e5, c6[2] / 1e4])
ev = np.linalg.eigvalsh(A6r.T @ A6r)
show("AUD Q6 cond pieces lam=0.5", [ev[1] + 0.5, ev[0] + 0.5])
show("AUD E7.3 sums and numerator", [20.1 + 19.9 + 20.2, 21.0 + 19.0 + 20.6, 100 * 60.2 + 4 * 60.6])
show("AUD Q7 variance and weight sigma=0.4", [0.4 ** 2, 1 / 0.4 ** 2])
show("AUD E8.1 cond(A)/1e7, computed cond(AtA)/1e14", [RESULTS["E8.1 cond(A)"] / 1e7, RESULTS["E8.1 cond(AtA)"] / 1e14])
show("AUD E8.2 cond(V)/1e9, cond(V)^2/1e18", [RESULTS["E8.2 cond(V)"] / 1e9, RESULTS["E8.2 cond(V)"] ** 2 / 1e18])
show("AUD Q4 ln 2", np.log(2))
tq = np.array([-1.0, 0, 1, 3])
show("AUD Q3 leverage quiz: mean, |devs|, Stt, second term, h",
     [tq.mean(), *np.abs(tq - tq.mean()), np.sum((tq - tq.mean()) ** 2),
      (3 - tq.mean()) ** 2 / np.sum((tq - tq.mean()) ** 2), 0.25])
show("AUD PP9 tbar, Stt (2 dp)", [t9.mean(), np.sum((t9 - t9.mean()) ** 2)])
EXPECTED.update({
    "AUD E3.1 fitted": ([0.9, 1.95, 3, 4.05, 5.1], 2),
    "AUD E3.1 residual sums (neg, pos)": ([-0.3, 0.3], 1),
    "AUD E3.2 old line at t=8": (11.4, 1),
    "AUD E3.2 Stt": (63.33, 2),
    "AUD E3.4 cond years / 1e12": (8.4, 1),
    "AUD E4.3 SSE neighbours (k=1, k=2)": ([0.96, 0.77], 2),
    "AUD E5.1 validation t": ([0.1, 0.4, 0.7, 1.0, 1.3], 1),
    "AUD E5.3 val MSE spread d=4..6": (0.006, 3),
    "AUD E6 x2 data": ([1.01, 1.98, 3.01, 4.02, 4.99, 5.99], 2),
    "AUD E6.3 cond mantissas (e5, e5, e4)": ([3.06, 1.14, 1.72], 2),
    "AUD Q6 cond pieces lam=0.5": ([182.44, 0.500595], [2, 6]),
    "AUD E7.3 sums and numerator": ([60.2, 60.6, 6262.4], 1),
    "AUD Q7 variance and weight sigma=0.4": ([0.16, 6.25], 2),
    "AUD E8.1 cond(A)/1e7, computed cond(AtA)/1e14": ([1.41, 1.98], 2),
    "AUD E8.2 cond(V)/1e9, cond(V)^2/1e18": ([1.08, 1.16], 2),
    "AUD Q4 ln 2": (0.6931, 4),
    "AUD Q3 leverage quiz: mean, |devs|, Stt, second term, h": ([0.75, 1.75, 0.75, 0.25, 2.25, 8.75, 0.5786, 0.25], [2, 2, 2, 2, 2, 2, 4, 2]),
    "AUD PP9 tbar, Stt (2 dp)": ([1.167, 50.83], [3, 2]),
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
    for g, w, d in zip(got, want, nds):
        if np.isnan(w):
            continue
        if abs(round(float(g), int(d)) - w) > 0.51 * 10.0 ** (-int(d)):
            FAILS.append(f"{key}: page shows {w}, script gives {g:.8g} (rounded to {d} dp)")
print(f"\nCompared {len(EXPECTED)} page entries against the computed values.")

print("\n" + ("ALL CHECKS PASSED" if not FAILS else f"{len(FAILS)} FAILURE(S):"))
for f_ in FAILS:
    print("  -", f_)
sys.exit(1 if FAILS else 0)
