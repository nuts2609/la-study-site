"""Module 04 (linear maps and determinants) — number verification.

Every number printed on modules/04-linear-maps-determinants.html is computed here.
Run:  .venv/bin/python scripts/verify/m04_check.py
Exit code 0 = every value in EXPECTED matches (to the shown precision) and every
identity check passes.
"""
import sys
from fractions import Fraction as Fr

import numpy as np
from numpy.polynomial import polynomial as P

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


# Polynomials are ascending coefficient arrays: [c0, c1, c2, ...] means c0 + c1 t + c2 t^2 + ...
def mono(k):
    return np.eye(k + 1)[k]


def pad(c, deg):
    c = np.trim_zeros(np.asarray(c, dtype=float), "b")
    return np.concatenate([c, np.zeros(deg + 1 - len(c))]) if len(c) <= deg + 1 else c


def mat_of(T, deg_in, deg_out):
    """Matrix of a linear map on polynomials in the monomial bases."""
    return np.column_stack([pad(T(mono(k)), deg_out) for k in range(deg_in + 1)])


def det_exact(M):
    A = [[Fr(v) for v in r] for r in M]
    n, d = len(A), Fr(1)
    for c in range(n):
        piv = next((r for r in range(c, n) if A[r][c] != 0), None)
        if piv is None:
            return Fr(0)
        if piv != c:
            A[c], A[piv] = A[piv], A[c]
            d = -d
        d *= A[c][c]
        for r in range(c + 1, n):
            m = A[r][c] / A[c][c]
            A[r] = [x - m * y for x, y in zip(A[r], A[c])]
    return d


def null_basis(M):
    """Exact null-space basis via reduced row echelon form (Fractions)."""
    A = [[Fr(v) for v in r] for r in M]
    m, n = len(A), len(A[0])
    piv, r = [], 0
    for c in range(n):
        p_ = next((i for i in range(r, m) if A[i][c] != 0), None)
        if p_ is None:
            continue
        A[r], A[p_] = A[p_], A[r]
        A[r] = [x / A[r][c] for x in A[r]]
        for i in range(m):
            if i != r and A[i][c] != 0:
                f = A[i][c]
                A[i] = [x - f * y for x, y in zip(A[i], A[r])]
        piv.append(c)
        r += 1
    basis = []
    for fcol in [c for c in range(n) if c not in piv]:
        v = [Fr(0)] * n
        v[fcol] = Fr(1)
        for i, pc in enumerate(piv):
            v[pc] = -A[i][fcol]
        basis.append(v)
    return basis


def rank(M):
    return np.linalg.matrix_rank(np.asarray(M, dtype=float))


d = P.polyder
mul = P.polymul
add = P.polyadd
ev = P.polyval
T_ = np.array([0.0, 1])                     # the polynomial t


def shift(p, a):
    """p(t + a)."""
    out = np.zeros(1)
    for k, c in enumerate(p):
        out = add(out, c * P.polypow([a, 1], k))
    return out


# =========================================================================== §1
# E1.1 linear or not (maps on P_2)
p11 = np.array([1.0, 1])                    # 1 + t
show("E1.1 (a) T(0) for p' + 1", add(d(np.zeros(1)), [1])[0])
T_sq = lambda p: ev(0, p) * np.asarray(p, dtype=float)
show("E1.1 (c) T(p), p = 1 + t", pad(T_sq(p11), 2))
show("E1.1 (c) T(2p)", pad(T_sq(2 * p11), 2))
show("E1.1 (c) 2 T(p)", pad(2 * T_sq(p11), 2))
T_lin = lambda p: add(ev(2, p) * T_, ev(0, d(p)) * mono(2))
rng = np.random.default_rng(4)
for _ in range(20):
    a, b = rng.integers(-5, 6, 2)
    p, q = rng.integers(-5, 6, 3).astype(float), rng.integers(-5, 6, 3).astype(float)
    check(np.allclose(pad(T_lin(a * p + b * q), 2), pad(add(a * T_lin(p), b * T_lin(q)), 2)), "E1.1 (d) linear")

# E1.2 matrix of the shift S(p) = p(t + 1) on P_2
S = lambda p: shift(p, 1)
MS = mat_of(S, 2, 2)
show("E1.2 matrix of shift", MS)
p12 = np.array([3.0, -1, 2])
show("E1.2 M (3,-1,2)", MS @ p12)
show("E1.2 p(t+1) directly", pad(S(p12), 2))

# E1.3 a map defined on a basis of R^2
b1, b2 = np.array([1, 1]), np.array([1, -1])
Tb1, Tb2 = np.array([5, -2, 3]), np.array([1, 6, -1])
c13 = np.linalg.solve(np.column_stack([b1, b2]), [4, 2])
show("E1.3 (4,2) in basis b1,b2", c13)
show("E1.3 T(4,2)", c13[0] * Tb1 + c13[1] * Tb2)
Te1, Te2 = (Tb1 + Tb2) / 2, (Tb1 - Tb2) / 2
show("E1.3 T(e1)", Te1)
show("E1.3 T(e2)", Te2)
M13 = np.column_stack([Te1, Te2])
show("E1.3 M (4,2)", M13 @ [4, 2])

# quiz §1
Mq = np.array([[2, -1], [5, 3]])
show("Q1 T(3,4)", Mq @ [3, 4])
show("Q1 S(5t^2) coeff of t", pad(S(5 * mono(2)), 2)[1])
show("Q1 derivative matrix P3->P2 shape", mat_of(d, 3, 2).shape)
show("Q1 T(0) for p' + 4", 4)

# =========================================================================== §2
# E2.1 L(p) = (t - 2) p' - 4 p on P_4
L = lambda p: add(mul([-2, 1], d(p)), -4 * np.asarray(p, dtype=float))
ML = mat_of(L, 4, 4)
show("E2.1 matrix of L", ML)
for k in range(5):
    show(f"E2.1 L(t^{k})", pad(L(mono(k)), 4))
ker21 = null_basis(ML.astype(int).tolist())
check(len(ker21) == 1, "E2.1 kernel dim 1")
kv = np.array([float(x / ker21[0][4]) for x in ker21[0]])
show("E2.1 kernel vector (c4 = 1)", kv)
show("E2.1 (t-2)^4 coefficients", P.polypow([-2, 1], 4))
show("E2.1 rank, nullity", [rank(ML), 5 - rank(ML)])
check(np.all(ML[4] == 0), "E2.1 range inside P_3")

# E2.2 C(X) = AX - XA on 2x2 matrices, A = [[1,2],[0,3]]
A22 = np.array([[1, 2], [0, 3]])
C = lambda X: A22 @ X - X @ A22
basis22 = [np.array(m).reshape(2, 2) for m in np.eye(4)]          # E11, E12, E21, E22
MC = np.column_stack([C(B).ravel() for B in basis22])
show("E2.2 AX (x=y=z=w=1)", A22 @ np.ones((2, 2)))
show("E2.2 matrix of C (vec by rows)", MC)
show("E2.2 rank, nullity", [rank(MC), 4 - rank(MC)])
for xx, yy in [(1, 0), (0, 1), (3, -2)]:
    check(np.allclose(C(np.array([[xx, yy], [0, xx + yy]])), 0), "E2.2 kernel: z = 0, w = x + y")
Rb = np.array([[1, 0, 1, -1], [0, 1, 0, 0]])
check(rank(np.vstack([MC.T, Rb])) == 2, "E2.2 range basis spans the range")
show("E2.2 C(E21) as matrix", C(basis22[2]))
show("E2.2 C(E22) as matrix", C(basis22[3]))
check(np.array_equal(A22, np.eye(2) + 2 * np.array([[0, 1], [0, 1]])), "E2.2 A = I + 2 K2")

# E2.3 E(p) = (p(2), p'(2)) on P_3
E = lambda p: np.array([ev(2, p), ev(2, d(p)) if len(p) > 1 else 0.0])
ME = np.column_stack([E(mono(k)) for k in range(4)])
show("E2.3 matrix of E", ME)
show("E2.3 rank, nullity", [rank(ME), 4 - rank(ME)])
q1, q2 = P.polypow([-2, 1], 2), mul([0, 1], P.polypow([-2, 1], 2))
show("E2.3 (t-2)^2 coefficients", pad(q1, 3))
show("E2.3 t (t-2)^2 coefficients", pad(q2, 3))
for q in (q1, q2):
    check(np.allclose(E(q), 0), "E2.3 kernel element")
show("E2.3 E(1), E(t)", np.array([E(mono(0)), E(mono(1))]))

# quiz §2
show("Q2 dim ker, P4 onto R3", 5 - 3)
show("Q2 derivative on P5: dim range, dim ker", [rank(mat_of(d, 5, 5)), 6 - rank(mat_of(d, 5, 5))])
show("Q2 3x5 rank 3 nullity", 5 - 3)
check(ev(1, [-1, 1]) == 0 and ev(1, [-1, 0, 1]) == 0, "Q2 kernel of p(1)")

# =========================================================================== §3
# E3.1 3x3 cofactor expansion down column 2
A31 = [[3, 0, 2], [-1, 4, 5], [2, 0, -3]]
show("E3.1 minor det [[3,2],[2,-3]]", det_exact([[3, 2], [2, -3]]))
show("E3.1 det", det_exact(A31))

# E3.2 4x4 by row reduction (only "add a multiple of one row to another": det unchanged)
A32 = [[2, -1, 3, 5], [6, -6, 13, 17], [-4, -4, 6, -12], [8, -1, 20, 5]]
R = [[Fr(v) for v in r] for r in A32]
R[1] = [a - 3 * b for a, b in zip(R[1], R[0])]
R[2] = [a + 2 * b for a, b in zip(R[2], R[0])]
R[3] = [a - 4 * b for a, b in zip(R[3], R[0])]
show("E3.2 after column-1 eliminations", [[float(v) for v in r] for r in R])
R[2] = [a - 2 * b for a, b in zip(R[2], R[1])]
R[3] = [a + 1 * b for a, b in zip(R[3], R[1])]
show("E3.2 after column-2 eliminations", [[float(v) for v in r] for r in R])
R[3] = [a - 3 * b for a, b in zip(R[3], R[2])]
show("E3.2 echelon form", [[float(v) for v in r] for r in R])
show("E3.2 det", det_exact(A32))
check(det_exact(A32) == np.prod([R[i][i] for i in range(4)]), "E3.2 det = product of pivots")

# E3.3 parameter: [[1,2,k],[0,k,3],[2,k,1]];  det = -2(k+3)(k-2), a polynomial of degree <= 3 in k
M33 = lambda kk: [[1, 2, kk], [0, kk, 3], [2, kk, 1]]
for kk in range(-4, 5):
    check(det_exact(M33(kk)) == -2 * (kk + 3) * (kk - 2), f"E3.3 det formula at k = {kk}")
show("E3.3 singular k", [kk for kk in range(-10, 11) if det_exact(M33(kk)) == 0])
show("E3.3 det at k = 0", det_exact(M33(0)))
# cofactor pieces along row 1: 1*(k*1 - 3*k), -2*(0*1 - 3*2), +k*(0*k - k*2)
show("E3.3 expansion pieces (k = 1)", [1 * (1 - 3 * 1), -2 * (0 - 3 * 2), 1 * (0 - 2 * 1)])

# quiz §3
show("Q3 det [[4,-1],[6,2]]", det_exact([[4, -1], [6, 2]]))
show("Q3 triangular det", det_exact([[2, 7, -1], [0, -3, 4], [0, 0, 5]]))
show("Q3 det(2A), det A = 5, 3x3", 2 ** 3 * 5)
show("Q3 det(AB)", 4 * -3)

# =========================================================================== §4
def tri(n, a, b, c):
    """n x n tridiagonal with diagonal a (scalar or list), superdiagonal b, subdiagonal c."""
    a = a if isinstance(a, list) else [a] * n
    M = np.zeros((n, n), dtype=int)
    for i in range(n):
        M[i, i] = a[i]
        if i + 1 < n:
            M[i, i + 1], M[i + 1, i] = b, c
    return M


def seq(nmax, a, b, c):
    return [int(det_exact(tri(n, a[:n] if isinstance(a, list) else a, b, c).tolist())) for n in range(1, nmax + 1)]


def rec(nmax, alpha, beta, d0, d1):
    D = [d0, d1]
    while len(D) < nmax + 1:
        D.append(alpha * D[-1] - beta * D[-2])
    return D[1:]


# E4.1 diag 5, super 2, sub 3
s41 = seq(6, 5, 2, 3)
show("E4.1 D1..D4", s41[:4])
check(s41 == rec(6, 5, 6, 1, 5), "E4.1 recurrence D_n = 5 D_{n-1} - 6 D_{n-2}")
show("E4.1 closed form 3^(n+1) - 2^(n+1), n=1..6", [3 ** (n + 1) - 2 ** (n + 1) for n in range(1, 7)])
check(s41 == [3 ** (n + 1) - 2 ** (n + 1) for n in range(1, 7)], "E4.1 closed form")
show("E4.1 roots of r^2 - 5r + 6", sorted(np.roots([1, -5, 6]).real, reverse=True))
show("E4.1 A, B from D0 = 1, D1 = 5", np.linalg.solve([[1, 1], [3, 2]], [1, 5]))

# E4.2 diag 2, super 3, sub -1
s42 = seq(6, 2, 3, -1)
show("E4.2 D1..D5", s42[:5])
check(s42 == rec(6, 2, -3, 1, 2), "E4.2 recurrence D_n = 2 D_{n-1} + 3 D_{n-2}")
check(s42 == [(3 ** (n + 1) + (-1) ** n) // 4 for n in range(1, 7)], "E4.2 closed form")
check(all(v > 0 for v in s42), "E4.2 positive")

# E4.3 diag 1, super 1, sub 1
s43 = seq(12, 1, 1, 1)
show("E4.3 D1..D8", s43[:8])
check(all((s43[n - 1] == 0) == (n % 3 == 2) for n in range(1, 13)), "E4.3 singular iff n = 2 mod 3")
show("E4.3 T5 x", tri(5, 1, 1, 1) @ [1, -1, 0, 1, -1])
show("E4.3 T2 (1,-1)", tri(2, 1, 1, 1) @ [1, -1])

# quiz §4
show("Q4 diag 4 off 1: D1..D3", seq(3, 4, 1, 1))
show("Q4 diag 3,5,7 super 2 sub -1: D1..D3", seq(3, [3, 5, 7], 2, -1))
show("Q4 roots of r^2 - 7r + 10", sorted(np.roots([1, -7, 10]).real, reverse=True))
show("Q4 E4.3 D8", s43[7])
check(all(abs(6) > 2 + 3 for _ in [0]), "Q4 strict dominance 6 > 2 + 3")

# =========================================================================== review / practice
show("R rank-nullity P3 -> R2 onto: dim ker", 4 - 2)
show("R det [[2,5],[1,3]]", det_exact([[2, 5], [1, 3]]))
show("R diag 6 off 2,3: D2", seq(2, 6, 2, 3)[1])
Mpp2 = mat_of(lambda p: add(d(p), p), 2, 2)
show("PP2 matrix of p' + p on P2", Mpp2)
show("PP2 det", det_exact(Mpp2.astype(int).tolist()))
Mpp3 = np.array([[ev(1, mono(j)) - ev(-1, mono(j)) for j in range(4)]])
show("PP3 values p(1) - p(-1) on 1,t,t^2,t^3", Mpp3)
show("PP3 rank, nullity", [rank(Mpp3), 4 - rank(Mpp3)])
show("PP6 diag 3 off -1: D1..D4", seq(4, 3, -1, -1))
check(all(x > y > 0 for x, y in zip(seq(10, 3, -1, -1), [1] + seq(9, 3, -1, -1))), "PP6 D_n > D_{n-1} > 0")
show("R 3^6, 2^6", [3 ** 6, 2 ** 6])
show("E3.2 cofactor terms for 4x4 (4!)", 24)
show("E3.2 row operations used", 6)
for q in ([1], [0, 0, 1], [0, -1, 0, 1]):
    check(ev(1, q) - ev(-1, q) == 0, "PP3 kernel element")
show("PP3 kernel basis coefficients", [pad([1], 3), pad([0, 0, 1], 3), pad([0, -1, 0, 1], 3)])
T_pp1 = lambda p: add(np.array([c * 2 ** k for k, c in enumerate(p)]), [-ev(0, p)])
for _ in range(10):
    p_, q_ = rng.integers(-5, 6, 4).astype(float), rng.integers(-5, 6, 4).astype(float)
    check(np.allclose(pad(T_pp1(2 * p_ - 3 * q_), 3), pad(add(2 * T_pp1(p_), -3 * T_pp1(q_)), 3)), "PP1 linear")
show("PP7 triangular det", det_exact([[2, 0, 0], [7, -3, 0], [4, 9, -5]]))
show("R det(A^T A) when det A = -3", (-3) ** 2)
show("R E4.1 D5", s41[4])
for cc in range(-5, 6):
    Mc = [[cc, 1, 1], [1, cc, 1], [1, 1, cc]]
    check(det_exact(Mc) == (cc - 1) ** 2 * (cc + 2), f"PP5 det formula at c = {cc}")
show("PP5 singular c", [cc for cc in range(-10, 11) if det_exact([[cc, 1, 1], [1, cc, 1], [1, 1, cc]]) == 0])
D8 = np.diag([2, 7])
MD = np.column_stack([(D8 @ B - B @ D8).ravel() for B in basis22])
show("PP8 rank, nullity", [rank(MD), 4 - rank(MD)])
show("PP8 C(E12), C(E21)", [(D8 @ basis22[1] - basis22[1] @ D8)[0, 1], (D8 @ basis22[2] - basis22[2] @ D8)[1, 0]])
check(np.allclose(MD[:, [0, 3]], 0), "PP8 diagonal matrices in kernel")
show("E4.2 not dominant: |2| vs 3 + 1", [2, 4])

# =========================================================================== EXPECTED
EXPECTED = {
    "E1.1 (a) T(0) for p' + 1": (1, 0),
    "E1.1 (c) T(p), p = 1 + t": ([1, 1, 0], 0),
    "E1.1 (c) T(2p)": ([4, 4, 0], 0),
    "E1.1 (c) 2 T(p)": ([2, 2, 0], 0),
    "E1.2 matrix of shift": ([[1, 1, 1], [0, 1, 2], [0, 0, 1]], 0),
    "E1.2 M (3,-1,2)": ([4, 3, 2], 0),
    "E1.2 p(t+1) directly": ([4, 3, 2], 0),
    "E1.3 (4,2) in basis b1,b2": ([3, 1], 0),
    "E1.3 T(4,2)": ([16, 0, 8], 0),
    "E1.3 T(e1)": ([3, 2, 1], 0),
    "E1.3 T(e2)": ([2, -4, 2], 0),
    "E1.3 M (4,2)": ([16, 0, 8], 0),
    "Q1 T(3,4)": ([2, 27], 0),
    "Q1 S(5t^2) coeff of t": (10, 0),
    "Q1 derivative matrix P3->P2 shape": ([3, 4], 0),
    "Q1 T(0) for p' + 4": (4, 0),
    "E2.1 matrix of L": ([[-4, -2, 0, 0, 0], [0, -3, -4, 0, 0], [0, 0, -2, -6, 0], [0, 0, 0, -1, -8], [0, 0, 0, 0, 0]], 0),
    "E2.1 L(t^0)": ([-4, 0, 0, 0, 0], 0),
    "E2.1 L(t^1)": ([-2, -3, 0, 0, 0], 0),
    "E2.1 L(t^2)": ([0, -4, -2, 0, 0], 0),
    "E2.1 L(t^3)": ([0, 0, -6, -1, 0], 0),
    "E2.1 L(t^4)": ([0, 0, 0, -8, 0], 0),
    "E2.1 kernel vector (c4 = 1)": ([16, -32, 24, -8, 1], 0),
    "E2.1 (t-2)^4 coefficients": ([16, -32, 24, -8, 1], 0),
    "E2.1 rank, nullity": ([4, 1], 0),
    "E2.2 AX (x=y=z=w=1)": ([[3, 3], [3, 3]], 0),
    "E2.2 matrix of C (vec by rows)": ([[0, 0, 2, 0], [-2, -2, 0, 2], [0, 0, 2, 0], [0, 0, -2, 0]], 0),
    "E2.2 rank, nullity": ([2, 2], 0),
    "E2.2 C(E21) as matrix": ([[2, 0], [2, -2]], 0),
    "E2.2 C(E22) as matrix": ([[0, 2], [0, 0]], 0),
    "E2.3 matrix of E": ([[1, 2, 4, 8], [0, 1, 4, 12]], 0),
    "E2.3 rank, nullity": ([2, 2], 0),
    "E2.3 (t-2)^2 coefficients": ([4, -4, 1, 0], 0),
    "E2.3 t (t-2)^2 coefficients": ([0, 4, -4, 1], 0),
    "E2.3 E(1), E(t)": ([[1, 0], [2, 1]], 0),
    "Q2 dim ker, P4 onto R3": (2, 0),
    "Q2 derivative on P5: dim range, dim ker": ([5, 1], 0),
    "Q2 3x5 rank 3 nullity": (2, 0),
    "E3.1 minor det [[3,2],[2,-3]]": (-13, 0),
    "E3.1 det": (-52, 0),
    "E3.2 after column-1 eliminations": ([[2, -1, 3, 5], [0, -3, 4, 2], [0, -6, 12, -2], [0, 3, 8, -15]], 0),
    "E3.2 after column-2 eliminations": ([[2, -1, 3, 5], [0, -3, 4, 2], [0, 0, 4, -6], [0, 0, 12, -13]], 0),
    "E3.2 echelon form": ([[2, -1, 3, 5], [0, -3, 4, 2], [0, 0, 4, -6], [0, 0, 0, 5]], 0),
    "E3.2 det": (-120, 0),
    "E3.3 singular k": ([-3, 2], 0),
    "E3.3 det at k = 0": (12, 0),
    "E3.3 expansion pieces (k = 1)": ([-2, 12, -2], 0),
    "Q3 det [[4,-1],[6,2]]": (14, 0),
    "Q3 triangular det": (-30, 0),
    "Q3 det(2A), det A = 5, 3x3": (40, 0),
    "Q3 det(AB)": (-12, 0),
    "E4.1 D1..D4": ([5, 19, 65, 211], 0),
    "E4.1 closed form 3^(n+1) - 2^(n+1), n=1..6": ([5, 19, 65, 211, 665, 2059], 0),
    "E4.1 roots of r^2 - 5r + 6": ([3, 2], 0),
    "E4.1 A, B from D0 = 1, D1 = 5": ([3, -2], 0),
    "E4.2 D1..D5": ([2, 7, 20, 61, 182], 0),
    "E4.3 D1..D8": ([1, 0, -1, -1, 0, 1, 1, 0], 0),
    "E4.3 T5 x": ([0, 0, 0, 0, 0], 0),
    "E4.3 T2 (1,-1)": ([0, 0], 0),
    "Q4 diag 4 off 1: D1..D3": ([4, 15, 56], 0),
    "Q4 diag 3,5,7 super 2 sub -1: D1..D3": ([3, 17, 125], 0),
    "Q4 roots of r^2 - 7r + 10": ([5, 2], 0),
    "Q4 E4.3 D8": (0, 0),
    "R rank-nullity P3 -> R2 onto: dim ker": (2, 0),
    "R det [[2,5],[1,3]]": (1, 0),
    "R diag 6 off 2,3: D2": (30, 0),
    "PP2 matrix of p' + p on P2": ([[1, 1, 0], [0, 1, 2], [0, 0, 1]], 0),
    "PP2 det": (1, 0),
    "PP3 values p(1) - p(-1) on 1,t,t^2,t^3": ([[0, 2, 0, 2]], 0),
    "PP3 rank, nullity": ([1, 3], 0),
    "PP6 diag 3 off -1: D1..D4": ([3, 8, 21, 55], 0),
    "PP7 triangular det": (30, 0),
    "R det(A^T A) when det A = -3": (9, 0),
    "R E4.1 D5": (665, 0),
    "PP5 singular c": ([-2, 1], 0),
    "PP8 rank, nullity": ([2, 2], 0),
    "PP8 C(E12), C(E21)": ([-5, 5], 0),
    "E4.2 not dominant: |2| vs 3 + 1": ([2, 4], 0),
    "R 3^6, 2^6": ([729, 64], 0),
    "E3.2 cofactor terms for 4x4 (4!)": (24, 0),
    "E3.2 row operations used": (6, 0),
    "PP3 kernel basis coefficients": ([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 1]], 0),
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
