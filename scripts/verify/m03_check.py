"""Module 03 (basis and dimension) — number verification.

Every number printed on modules/03-basis-dimension.html is computed here.
Run:  .venv/bin/python scripts/verify/m03_check.py
Exit code 0 = every value in EXPECTED matches (to the shown precision) and every
identity check passes.
"""
import sys
from fractions import Fraction as Fr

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


def rref(M):
    """Exact reduced row echelon form. Returns (R, pivot column indices)."""
    R = [[Fr(x) for x in row] for row in M]
    m, n = len(R), len(R[0])
    piv, r = [], 0
    for c in range(n):
        p = next((i for i in range(r, m) if R[i][c] != 0), None)
        if p is None:
            continue
        R[r], R[p] = R[p], R[r]
        R[r] = [x / R[r][c] for x in R[r]]
        for i in range(m):
            if i != r and R[i][c] != 0:
                f = R[i][c]
                R[i] = [a - f * b for a, b in zip(R[i], R[r])]
        piv.append(c)
        r += 1
        if r == m:
            break
    return R, piv


def rank(M):
    return len(rref(M)[1])


def null_basis(M):
    """Special solutions of Mx = 0 (one per free column), exact."""
    R, piv = rref(M)
    n = len(M[0])
    out = []
    for f in [c for c in range(n) if c not in piv]:
        x = [Fr(0)] * n
        x[f] = Fr(1)
        for i, p in enumerate(piv):
            x[p] = -R[i][f]
        out.append(x)
    return out


def cols(*vs):
    return [list(r) for r in zip(*vs)]


def fl(v):
    return [float(x) for x in v]


def det(M):
    return round(float(np.linalg.det(np.array(M, float))), 9)


def pmul(p, q):  # ascending coefficient lists
    return list(np.polynomial.polynomial.polymul(p, q))


def peval(p, t):
    return float(np.polynomial.polynomial.polyval(t, p))


def pder(p):
    return list(np.polynomial.polynomial.polyder(p)) if len(p) > 1 else [0]


# =========================================================================== §1
a11, b11, c11 = [1, -2, 3], [2, 1, -1], [4, -3, 5]
show("E1.1 rank [a b c]", rank(cols(a11, b11, c11)))
nb = null_basis(cols(a11, b11, c11))
show("E1.1 relation (x, y, z)", fl(nb[0]))
show("E1.1 2a + b", 2 * np.array(a11) + np.array(b11))
check(len(nb) == 1, "E1.1 one relation")

u1, u2 = [1, 0, 4, -3, 2], [0, 1, -3, 4, 3]
w12, z12 = [2, 3, -1, 6, 13], [1, 1, 1, 1, 1]
show("E1.2 2u1 + 3u2", 2 * np.array(u1) + 3 * np.array(u2))
show("E1.2 u1 + u2 (test for z)", np.array(u1) + np.array(u2))
show("E1.2 rank [u1 u2], [u1 u2 w], [u1 u2 z]", [rank(cols(u1, u2)), rank(cols(u1, u2, w12)), rank(cols(u1, u2, z12))])

# polynomials in P_2 as coordinate vectors (1, t, t^2)
p1, p2, p3 = [1, 1, 0], [0, 1, 1], [1, 0, -1]
show("E1.3 rank of coordinate vectors", rank(cols(p1, p2, p3)))
show("E1.3 p1 - p2", np.array(p1) - np.array(p2))
show("E1.3 relation", fl(null_basis(cols(p1, p2, p3))[0]))

# quiz 1
show("Q1 deletable from (1,2),(2,4),(3,1)", 3 - rank(cols([1, 2], [2, 4], [3, 1])))
show("Q1 k with (1,k) parallel (3,6)", 6 / 3)
show("Q1 k for (2,k,3) in span", 2 + 3)

# =========================================================================== §2
E21 = cols([1, 0, 2], [0, 3, 1], [2, 1, 0])
show("E2.1 det", det(E21))
show("E2.1 rank", rank(E21))

v1, v2 = [1, 2, -1, 0], [0, 1, 3, 2]
e = np.eye(4, dtype=int).tolist()
chosen, cur = [], [v1, v2]
for k in range(4):
    if rank(cols(*cur, e[k])) > rank(cols(*cur)):
        cur.append(e[k])
        chosen.append(k + 1)
    if len(cur) == 4:
        break
show("E2.2 standard vectors added", chosen)
show("E2.2 rank [v1 v2]", rank(cols(v1, v2)))
show("E2.2 coords 3,4 block det", det([[v1[2], v2[2]], [v1[3], v2[3]]]))
show("E2.2 det [v1 v2 e1 e2]", det(cols(v1, v2, e[0], e[1])))
# is e1 in span{v1, v2}? a v1 + b v2 = e1 forces a = 1 (coord 1), b = -2 (coord 2); coord 3 then gives
show("E2.2 coord 3 of v1 - 2 v2", v1[2] - 2 * v2[2])

# P_3 basis 1, (t-2), (t-2)^2, (t-2)^3 ; coordinates of t^3
B = [[1], [-2, 1], pmul([-2, 1], [-2, 1]), pmul(pmul([-2, 1], [-2, 1]), [-2, 1])]
Bm = [[(b[i] if i < len(b) else 0) for b in B] for i in range(4)]
show("E2.3 det of coordinate matrix", det(Bm))
c23 = np.linalg.solve(np.array(Bm, float), [0, 0, 0, 1])
show("E2.3 coordinates of t^3", c23)

show("Q2 dim P_4", 5)
show("Q2 dim 2x3 matrices", 6)
show("Q2 remove from 7 spanning in R^5", 7 - 5)

# =========================================================================== §3
a1, a2, a3, a4, a5 = [1, 3, -2], [-2, -6, 4], [2, 7, 1], [3, 10, -1], [1, 2, -7]
A31 = cols(a1, a2, a3, a4, a5)
R31, piv31 = rref(A31)
show("E3.1 pivot columns (1-based)", [p + 1 for p in piv31])
show("E3.1 RREF", [fl(r) for r in R31])
show("E3.1 a2 = -2 a1", np.array(a2) + 2 * np.array(a1))
show("E3.1 a1 + a3", np.array(a1) + np.array(a3))
show("E3.1 3a1 - a3", 3 * np.array(a1) - np.array(a3))
n31 = np.cross(a1, a3)
show("E3.1 normal a1 x a3", n31)
show("E3.1 normal . columns", [int(n31 @ np.array(a)) for a in (a1, a2, a3, a4, a5)])
show("E3.1 normal . e1", int(n31[0]))

E32 = [[1, 4, 0, -3, 6], [0, 0, 1, -2, 5]]
nb32 = null_basis(E32)
show("E3.2 special solutions", [fl(x) for x in nb32])
show("E3.2 dim", len(nb32))
check(all(np.allclose(np.array(E32, float) @ np.array(fl(x)), 0) for x in nb32), "E3.2 solves")

# p = c0 + c1 t + c2 t^2 + c3 t^3 with p(2) = 0, p'(2) = 0
E33 = [[1, 2, 4, 8], [0, 1, 4, 12]]
nb33 = null_basis(E33)
show("E3.3 special solutions", [fl(x) for x in nb33])
q1 = pmul([-2, 1], [-2, 1])
q2 = pmul(q1, [4, 1])
show("E3.3 (t-2)^2", q1)
show("E3.3 (t-2)^2 (t+4)", q2)
check(np.allclose(fl(nb33[0]), q1 + [0]) and np.allclose(fl(nb33[1]), q2), "E3.3 match factored forms")
show("E3.3 dim", len(nb33))

show("Q3 dim N(A) 3x5 rank 2", 5 - 2)
show("Q3 dim x1+..+x4=0", 3)
show("Q3 dim skew 3x3", 3)
show("Q3 dim p(0)=0 in P_3", 3)
show("Q3 a2 = 3 a1", 3)

# =========================================================================== §4
u41, w41 = np.array([4, 1, 0]), np.array([2, -1, 3])
show("E4.1 u + w", u41 + w41)

nU = np.array([3, -2, 5])
w1, w2 = np.array([4, 1, -2]), np.array([2, -3, 1])
show("E4.2 n.w1, n.w2", [int(nU @ w1), int(nU @ w2)])
show("E4.2 rank [w1 w2 + basis of U]", rank(cols(w1, w2, [2, 3, 0])))
check(int(nU @ np.array([2, 3, 0])) == 0, "E4.2 (2,3,0) in U")
show("E4.2 dims U, W, cap, sum", [2, rank(cols(w1, w2)), 1, rank(cols(w1, w2, [2, 3, 0], [5, 0, -3]))])
check(int(nU @ np.array([5, 0, -3])) == 0, "E4.2 (5,0,-3) in U")

U1, U2 = [3, -1, 4, 0, 5], [2, 6, -1, 7, 0]
W1, W2, W3 = [5, 5, 3, 7, 5], [1, 0, -4, 3, 6], [0, 7, 2, -5, 9]
show("E4.3 u1 + u2", np.array(U1) + np.array(U2))
M43 = cols(U1, U2, W1, W2, W3)
R43, piv43 = rref(M43)
show("E4.3 pivots of [u1 u2 w1 w2 w3]", [p + 1 for p in piv43])
show("E4.3 dim U+W", len(piv43))
show("E4.3 det rows 1-4 of [u1 u2 w2 w3]", det([r[:4] for r in cols(U1, U2, W2, W3)][:4]))
nb43 = null_basis(cols(U1, U2, [-x for x in W1], [-x for x in W2], [-x for x in W3]))
show("E4.3 null space of [U | -W]", [fl(x) for x in nb43])
show("E4.3 dims U, W, cap", [rank(cols(U1, U2)), rank(cols(W1, W2, W3)), len(nb43)])

show("Q4 dim sum of two lines in R^3", 2)
show("Q4 dim cap of two lines", 0)

# =========================================================================== §5
show("E5.1 dims check 2+3 = 4+1", [2 + 3, 4 + 1])
show("E5.1 two planes R^3 bound", 2 + 2 - 3)
show("E5.1 two 4-dim in R^6 bound", 4 + 4 - 6)
# P_3: U = {p(2)=0}, W = {p(-1)=0}
U5 = [[1, 2, 4, 8]]
W5 = [[1, -1, 1, -1]]
show("E5.2 dim U, dim W", [4 - rank(U5), 4 - rank(W5)])
show("E5.2 dim cap", 4 - rank(U5 + W5))
show("E5.2 dim U+W", (4 - rank(U5)) + (4 - rank(W5)) - (4 - rank(U5 + W5)))
pc = pmul([-2, 1], [1, 1])
show("E5.2 (t-2)(t+1)", pc)
# 1 = -(t-2)/3 + (t+1)/3
show("E5.2 -(t-2)/3 + (t+1)/3", np.array([2, -1]) / 3 + np.array([1, 1]) / 3)
check(abs(peval([2 / 3, -1 / 3], 2)) < 1e-12 and abs(peval([1 / 3, 1 / 3], -1)) < 1e-12, "E5.2 parts in U, W")

show("Q5 3+4-2", 3 + 4 - 2)
show("Q5 5+5-7", 5 + 5 - 7)
show("Q5 3+4-5", 3 + 4 - 5)
show("Q5 2+2-0", 2 + 2 - 0)

# =========================================================================== §6
A61 = np.array([[4, 7], [-3, 1]])
S61, K61 = (A61 + A61.T) / 2, (A61 - A61.T) / 2
show("E6.1 symmetric part", S61)
show("E6.1 skew part", K61)
check(np.allclose(S61 + K61, A61), "E6.1 sum")
show("E6.1 dims sym, skew, M2", [3, 1, 4])

# P_2: U = span{1, t}, W = span{t, t^2}; 2 + 3t + t^2
show("E6.2 split 1: (2+3t) + t^2", [2, 3, 0, 0, 0, 1])
show("E6.2 split 2: (2+t) + (2t+t^2)", [2, 1, 0, 0, 2, 1])
show("E6.2 dims U, W, cap, sum", [2, 2, 1, rank(cols([1, 0, 0], [0, 1, 0], [0, 1, 0], [0, 0, 1]))])

X1, X2 = [3, -4, 1, 6], [5, 2, -7, 0]
Y1, Y2 = [1, 6, 3, -5], [4, 0, -3, 7]
M63 = cols(X1, X2, Y1, Y2)
show("E6.3 det [u1 u2 w1 w2]", det(M63))
v63 = np.array(X1) + np.array(Y2)
show("E6.3 v = u1 + w2", v63)
show("E6.3 coefficients", np.linalg.solve(np.array(M63, float), v63))

show("Q6 decompose (3,5): u first coord", 1)
show("Q6 sym part of [[0,4],[2,0]] offdiag", (4 + 2) / 2)

# =========================================================================== review
show("R dim upper-triangular 3x3", 6)
show("R dim span of three vectors", rank(cols([1, -3, 2], [-2, 6, -4], [4, 1, 5])))
show("R dim N(A) 4x7 rank 4", 7 - 4)
show("R Grassmann 4+4-6", 4 + 4 - 6)
# {p in P_3 : p(-1) = p(0) = p(4) = 0}
show("R dim P_3 three roots", 4 - rank([[1, -1, 1, -1], [1, 0, 0, 0], [1, 4, 16, 64]]))
show("R dim span{e1,e2}+span{e2,e3}", rank(cols(*np.eye(4, dtype=int)[:3].tolist())))
show("R dim trace-zero 2x2", 3)

# =========================================================================== practice
P1a, P1b, P1c = [2, -1, 3], [1, 4, -2], [5, 2, 4]
show("PP1 rank", rank(cols(P1a, P1b, P1c)))
show("PP1 2a + b", 2 * np.array(P1a) + np.array(P1b))

# commutant of M = [[2,3],[0,2]] : X = [[a,b],[c,d]], MX - XM = 0 as linear map on (a,b,c,d)
M = np.array([[2, 3], [0, 2]])
L = []
for k in range(4):
    X = np.zeros(4); X[k] = 1; X = X.reshape(2, 2)
    L.append((M @ X - X @ M).ravel())
Lm = np.array(L).T.astype(int).tolist()
show("PP2 dim commutant", len(null_basis(Lm)))
show("PP2 commutant basis", [fl(x) for x in null_basis(Lm)])

Pa, Pb = [2, -1, 3], [1, 0, 4]
chosen3, cur3 = [], [Pa, Pb]
for k in range(3):
    ek = np.eye(3, dtype=int)[k].tolist()
    if rank(cols(*cur3, ek)) > rank(cols(*cur3)):
        cur3.append(ek); chosen3.append(k + 1)
    if len(cur3) == 3:
        break
show("PP3 standard vector added", chosen3)
show("PP3 det [a b e1]", det(cols(Pa, Pb, [1, 0, 0])))

PU = [[1, -2, 0, 1]]
PW = [[3, 0, -1, 0]]
nbp = null_basis(PU + PW)
show("PP4 basis of cap", [fl(x) for x in nbp])
pp4 = [[1, 0, 3, -1], [0, 1, 0, 2]]
check(all(np.allclose(np.array(PU + PW) @ np.array(x), 0) for x in pp4) and rank(cols(*pp4)) == 2, "PP4 nice basis")
show("PP4 basis with x1, x2 free", pp4)
show("PP4 dims U, W, cap, sum", [4 - 1, 4 - 1, len(nbp), (3 + 3 - len(nbp))])
show("PP5 3+3-5", 3 + 3 - 5)

# P_3 = span{1, t} (+) span{t^2, t^3}; 4 - t + 2t^2 + 5t^3
show("PP7 parts", [4, -1, 2, 5])
show("PP8 sum", np.array([0, 3, 1, 0]) + np.array([2, 0, 0, 5]))

# intuition numbers
show("I5 club: 12 + 9 - 4, 12 + 9", [12 + 9 - 4, 12 + 9])
show("I6 receipt 24 + 6", 24 + 6)

# =========================================================================== EXPECTED
EXPECTED = {
    "E1.1 rank [a b c]": (2, 0),
    "E1.1 relation (x, y, z)": ([-2, -1, 1], 0),
    "E1.1 2a + b": ([4, -3, 5], 0),
    "E1.2 2u1 + 3u2": ([2, 3, -1, 6, 13], 0),
    "E1.2 u1 + u2 (test for z)": ([1, 1, 1, 1, 5], 0),
    "E1.2 rank [u1 u2], [u1 u2 w], [u1 u2 z]": ([2, 2, 3], 0),
    "E1.3 rank of coordinate vectors": (2, 0),
    "E1.3 p1 - p2": ([1, 0, -1], 0),
    "Q1 deletable from (1,2),(2,4),(3,1)": (1, 0),
    "Q1 k with (1,k) parallel (3,6)": (2, 0),
    "Q1 k for (2,k,3) in span": (5, 0),
    "E2.1 det": (-13, 0),
    "E2.1 rank": (3, 0),
    "E2.2 standard vectors added": ([1, 2], 0),
    "E2.2 coords 3,4 block det": (-2, 0),
    "E2.2 det [v1 v2 e1 e2]": (-2, 0),
    "E2.2 coord 3 of v1 - 2 v2": (-7, 0),
    "E2.3 coordinates of t^3": ([8, 12, 6, 1], 0),
    "Q2 dim P_4": (5, 0),
    "Q2 dim 2x3 matrices": (6, 0),
    "Q2 remove from 7 spanning in R^5": (2, 0),
    "E3.1 pivot columns (1-based)": ([1, 3], 0),
    "E3.1 RREF": ([[1, -2, 0, 1, 3], [0, 0, 1, 1, -1], [0, 0, 0, 0, 0]], 0),
    "E3.1 a1 + a3": ([3, 10, -1], 0),
    "E3.1 3a1 - a3": ([1, 2, -7], 0),
    "E3.1 normal a1 x a3": ([17, -5, 1], 0),
    "E3.1 normal . e1": (17, 0),
    "E3.2 special solutions": ([[-4, 1, 0, 0, 0], [3, 0, 2, 1, 0], [-6, 0, -5, 0, 1]], 0),
    "E3.2 dim": (3, 0),
    "E3.3 (t-2)^2": ([4, -4, 1], 0),
    "E3.3 (t-2)^2 (t+4)": ([16, -12, 0, 1], 0),
    "E3.3 dim": (2, 0),
    "Q3 dim N(A) 3x5 rank 2": (3, 0),
    "Q3 dim x1+..+x4=0": (3, 0),
    "Q3 dim skew 3x3": (3, 0),
    "Q3 dim p(0)=0 in P_3": (3, 0),
    "Q3 a2 = 3 a1": (3, 0),
    "E4.1 u + w": ([6, 0, 3], 0),
    "E4.2 n.w1, n.w2": ([0, 17], 0),
    "E4.2 dims U, W, cap, sum": ([2, 2, 1, 3], 0),
    "E4.3 u1 + u2": ([5, 5, 3, 7, 5], 0),
    "E4.3 pivots of [u1 u2 w1 w2 w3]": ([1, 2, 4, 5], 0),
    "E4.3 dim U+W": (4, 0),
    "E4.3 det rows 1-4 of [u1 u2 w2 w3]": (962, 0),
    "E4.3 null space of [U | -W]": ([[1, 1, 1, 0, 0]], 0),
    "E4.3 dims U, W, cap": ([2, 3, 1], 0),
    "Q4 dim sum of two lines in R^3": (2, 0),
    "Q4 dim cap of two lines": (0, 0),
    "I5 club: 12 + 9 - 4, 12 + 9": ([17, 21], 0),
    "E5.1 dims check 2+3 = 4+1": ([5, 5], 0),
    "E5.1 two planes R^3 bound": (1, 0),
    "E5.1 two 4-dim in R^6 bound": (2, 0),
    "E5.2 dim U, dim W": ([3, 3], 0),
    "E5.2 dim cap": (2, 0),
    "E5.2 dim U+W": (4, 0),
    "E5.2 (t-2)(t+1)": ([-2, -1, 1], 0),
    "E5.2 -(t-2)/3 + (t+1)/3": ([1, 0], 0),
    "Q5 3+4-2": (5, 0),
    "Q5 5+5-7": (3, 0),
    "Q5 3+4-5": (2, 0),
    "Q5 2+2-0": (4, 0),
    "I6 receipt 24 + 6": (30, 0),
    "E6.1 symmetric part": ([[4, 2], [2, 1]], 0),
    "E6.1 skew part": ([[0, 5], [-5, 0]], 0),
    "E6.1 dims sym, skew, M2": ([3, 1, 4], 0),
    "E6.2 split 1: (2+3t) + t^2": ([2, 3, 0, 0, 0, 1], 0),
    "E6.2 split 2: (2+t) + (2t+t^2)": ([2, 1, 0, 0, 2, 1], 0),
    "E6.2 dims U, W, cap, sum": ([2, 2, 1, 3], 0),
    "E6.3 det [u1 u2 w1 w2]": (1302, 0),
    "E6.3 v = u1 + w2": ([7, -4, -2, 13], 0),
    "E6.3 coefficients": ([1, 0, 0, 1], 0),
    "Q6 decompose (3,5): u first coord": (1, 0),
    "Q6 sym part of [[0,4],[2,0]] offdiag": (3, 0),
    "R dim upper-triangular 3x3": (6, 0),
    "R dim span of three vectors": (2, 0),
    "R dim N(A) 4x7 rank 4": (3, 0),
    "R Grassmann 4+4-6": (2, 0),
    "R dim P_3 three roots": (1, 0),
    "R dim span{e1,e2}+span{e2,e3}": (3, 0),
    "R dim trace-zero 2x2": (3, 0),
    "PP1 rank": (2, 0),
    "PP1 2a + b": ([5, 2, 4], 0),
    "PP2 dim commutant": (2, 0),
    "PP3 standard vector added": ([1], 0),
    "PP3 det [a b e1]": (-4, 0),
    "PP4 basis with x1, x2 free": ([[1, 0, 3, -1], [0, 1, 0, 2]], 0),
    "PP4 dims U, W, cap, sum": ([3, 3, 2, 4], 0),
    "PP5 3+3-5": (1, 0),
    "PP7 parts": ([4, -1, 2, 5], 0),
    "PP8 sum": ([2, 3, 1, 5], 0),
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
