"""Module 02 (vector spaces and subspaces) — number verification.

Every number printed on modules/02-vector-spaces.html is computed here.
Run:  .venv/bin/python scripts/verify/m02_check.py
Exit code 0 = every value in EXPECTED matches (to the shown precision) and every
identity check passes.
"""
import math
import sys

import numpy as np

np.set_printoptions(precision=4, suppress=True, linewidth=140)
RESULTS = {}
FAILS = []


def show(key, val):
    RESULTS[key] = val
    print(f"{key:48s} {np.array2string(np.asarray(val, dtype=float), precision=6) if np.ndim(val) else f'{float(val):.6g}'}")


def check(cond, msg):
    if not cond:
        FAILS.append(msg)
        print("  CHECK FAILED:", msg)


def pv(p, t):  # ascending coefficients
    return float(np.polynomial.polynomial.polyval(t, p))


# =========================================================================== §1
# E1.1 positive reals with x (+) y = xy and c (.) x = x^c
add = lambda x, y: x * y
smul = lambda c, x: x ** c
show("E1.1 2 (+) 3", add(2, 3))
show("E1.1 3 (.) 2", smul(3, 2))
show("E1.1 zero vector", 1)
show("E1.1 negative of 4", 1 / 4)
show("E1.1 2 (.) (3 (+) 5)", smul(2, add(3, 5)))
show("E1.1 (2 (.) 3) (+) (2 (.) 5)", add(smul(2, 3), smul(2, 5)))
show("E1.1 9 * 25", 9 * 25)
rng = np.random.default_rng(2)
for _ in range(200):
    x, y = rng.uniform(0.1, 5, 2)
    c, d = rng.uniform(-3, 3, 2)
    check(math.isclose(smul(c, add(x, y)), add(smul(c, x), smul(c, y))), "E1.1 distributive 1")
    check(math.isclose(smul(c + d, x), add(smul(c, x), smul(d, x))), "E1.1 distributive 2")
    check(math.isclose(smul(c, smul(d, x)), smul(c * d, x)), "E1.1 compatibility")

# E1.2 R^2 with c (.) (x, y) = (c x, 0)
show("E1.2 1 (.) (3, 4)", [1 * 3, 0])

# E1.3 shifted R^2: u (+) v = u + v - (1,1), c (.) u = c(u - (1,1)) + (1,1)
one = np.array([1, 1])
sadd = lambda u, v: np.array(u) + np.array(v) - one
ssm = lambda c, u: c * (np.array(u) - one) + one
show("E1.3 (2,5) + (0,3) ordinary", np.array([2, 5]) + np.array([0, 3]))
show("E1.3 (2,5) (+) (0,3)", sadd([2, 5], [0, 3]))
show("E1.3 zero vector", one)
show("E1.3 negative of (4,-2)", 2 * one - np.array([4, -2]))
check(np.allclose(sadd([4, -2], 2 * one - np.array([4, -2])), one), "E1.3 negative")
show("E1.3 4,0 minus origin", np.array([4, 0]) - one)
show("E1.3 3 * that", 3 * (np.array([4, 0]) - one))
show("E1.3 3 (.) (4,0)", ssm(3, [4, 0]))
show("E1.3 0 (.) (2,5)", ssm(0, [2, 5]))

show("Q1 zero of positive reals", 1)
show("Q1 negative of 5 in positive reals", 1 / 5)
show("Q1 2 (.) 3 in positive reals", smul(2, 3))

# =========================================================================== §2
# E2.1 p in P_3 with p(-1) = p(1)
p21 = [1, 2, 1, -2]
q21 = [3, -1, 0, 1]
show("E2.1 p(1), p(-1)", [pv(p21, 1), pv(p21, -1)])
show("E2.1 q(1), q(-1)", [pv(q21, 1), pv(q21, -1)])
r21 = np.array(p21) + 2 * np.array(q21)
show("E2.1 p + 2q", r21)
show("E2.1 (p+2q)(1), (p+2q)(-1)", [pv(r21, 1), pv(r21, -1)])
show("E2.1 p(1) - p(-1) for 1, t, t^2, t^3", [pv(np.eye(4)[k], 1) - pv(np.eye(4)[k], -1) for k in range(4)])

# E2.2 2x3 matrices with A x0 = 0, x0 = (1, -1, 2)
x0 = np.array([1, -1, 2])
A22 = np.array([[1, 1, 0], [2, 0, -1]])
B22 = np.array([[0, 2, 1], [3, 1, -1]])
show("E2.2 A x0", A22 @ x0)
show("E2.2 B x0", B22 @ x0)
show("E2.2 A + 3B", A22 + 3 * B22)
show("E2.2 (A + 3B) x0", (A22 + 3 * B22) @ x0)

# E2.3 functions on [0,1] with f(0) = 2 f(1)
f23 = lambda x: 2 - x
g23 = lambda x: 4 - 2 * x ** 2
show("E2.3 f(0), f(1)", [f23(0), f23(1)])
show("E2.3 g(0), g(1)", [g23(0), g23(1)])
show("E2.3 (f+g)(0), (f+g)(1)", [f23(0) + g23(0), f23(1) + g23(1)])


# =========================================================================== §3
# E3.1 affine sets
pa, qa = [1, 1, 0], [1, 0, -1]
show("E3.1 (p+q)(0)", pa[0] + qa[0])
pl1, pl2 = np.array([4, 0, 0]), np.array([0, -2, 0])
n31 = np.array([1, -2, 1])
show("E3.1 plane values", [n31 @ pl1, n31 @ pl2, n31 @ (pl1 + pl2)])
show("E3.1 sum", pl1 + pl2)

# E3.2 unions
g1, g2 = np.array([2, 2]), np.array([3, -3])
show("E3.2 glued sum", g1 + g2)
show("E3.2 x^2 - y^2 at sum", (g1 + g2)[0] ** 2 - (g1 + g2)[1] ** 2)
show("E3.2 det E11, det E22, det I", [np.linalg.det(np.diag([1, 0])), np.linalg.det(np.diag([0, 1])), np.linalg.det(np.eye(2))])

# E3.3 one-sided and bounded sets
show("E3.3 disk: |(0.6,0.8)|, |2(0.6,0.8)|", [math.hypot(0.6, 0.8), math.hypot(1.2, 1.6)])
show("E3.3 2 (0.6, 0.8)", 2 * np.array([0.6, 0.8]))
show("E3.3 lattice half (1,0)", [0.5, 0])

show("Q3 x - 2y + z = 4 at 0", 0)

# =========================================================================== review / practice
show("R dim of a line in R^2", 1)
ra, rb = np.array([4, 0]), np.array([-1, -3])
check(rb[1] == 3 * rb[0], "R (-1,-3) on y = 3x")
show("R union sum", ra + rb)
show("R 3x at sum", 3 * (ra + rb)[0])
show("PP2 p(0) for t^2 + 2t", pv([0, 2, 1], 0))
a3, b3 = np.array([2, 8]), np.array([-1, 2])
check(a3[1] == 2 * a3[0] + 4 and b3[1] == 2 * b3[0] + 4, "PP3 points on line")
show("PP3 sum", a3 + b3)
show("PP3 2x + 4 at sum", 2 * (a3 + b3)[0] + 4)
N1, N2 = np.array([[0, 1], [0, 0]]), np.array([[0, 0], [1, 0]])
check(not (N1 @ N1).any() and not (N2 @ N2).any(), "PP4 nilpotent")
show("PP4 (N1+N2)^2", (N1 + N2) @ (N1 + N2))

# =========================================================================== EXPECTED
EXPECTED = {
    "E1.1 2 (+) 3": (6, 0),
    "E1.1 3 (.) 2": (8, 0),
    "E1.1 zero vector": (1, 0),
    "E1.1 negative of 4": (0.25, 2),
    "E1.1 2 (.) (3 (+) 5)": (225, 0),
    "E1.1 (2 (.) 3) (+) (2 (.) 5)": (225, 0),
    "E1.2 1 (.) (3, 4)": ([3, 0], 0),
    "E1.3 (2,5) + (0,3) ordinary": ([2, 8], 0),
    "E1.3 (2,5) (+) (0,3)": ([1, 7], 0),
    "E1.3 zero vector": ([1, 1], 0),
    "E1.3 negative of (4,-2)": ([-2, 4], 0),
    "E1.3 4,0 minus origin": ([3, -1], 0),
    "E1.3 3 * that": ([9, -3], 0),
    "E1.3 3 (.) (4,0)": ([10, -2], 0),
    "E1.3 0 (.) (2,5)": ([1, 1], 0),
    "Q1 zero of positive reals": (1, 0),
    "Q1 negative of 5 in positive reals": (0.2, 1),
    "Q1 2 (.) 3 in positive reals": (9, 0),
    "E2.1 p(1), p(-1)": ([2, 2], 0),
    "E2.1 q(1), q(-1)": ([3, 3], 0),
    "E2.1 p + 2q": ([7, 0, 1, 0], 0),
    "E2.1 (p+2q)(1), (p+2q)(-1)": ([8, 8], 0),
    "E2.1 p(1) - p(-1) for 1, t, t^2, t^3": ([0, 2, 0, 2], 0),
    "E2.2 A x0": ([0, 0], 0),
    "E2.2 B x0": ([0, 0], 0),
    "E2.2 A + 3B": ([[1, 7, 3], [11, 3, -4]], 0),
    "E2.2 (A + 3B) x0": ([0, 0], 0),
    "E2.3 f(0), f(1)": ([2, 1], 0),
    "E2.3 g(0), g(1)": ([4, 2], 0),
    "E2.3 (f+g)(0), (f+g)(1)": ([6, 3], 0),
    "E3.1 (p+q)(0)": (2, 0),
    "E3.1 plane values": ([4, 4, 8], 0),
    "E3.1 sum": ([4, -2, 0], 0),
    "E3.2 glued sum": ([5, -1], 0),
    "E3.2 x^2 - y^2 at sum": (24, 0),
    "E3.2 det E11, det E22, det I": ([0, 0, 1], 0),
    "E3.3 disk: |(0.6,0.8)|, |2(0.6,0.8)|": ([1, 2], 0),
    "E3.3 2 (0.6, 0.8)": ([1.2, 1.6], 1),
    "E3.3 lattice half (1,0)": ([0.5, 0], 1),
    "Q3 x - 2y + z = 4 at 0": (0, 0),
    "R dim of a line in R^2": (1, 0),
    "R union sum": ([3, -3], 0),
    "PP2 p(0) for t^2 + 2t": (0, 0),
    "PP3 sum": ([1, 10], 0),
    "PP3 2x + 4 at sum": (6, 0),
    "PP4 (N1+N2)^2": ([[1, 0], [0, 1]], 0),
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
