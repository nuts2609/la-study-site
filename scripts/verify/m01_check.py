"""Module 01 (linear systems and matrices) — number verification.

Every number printed on modules/01-linear-systems.html is computed here.
Run:  .venv/bin/python scripts/verify/m01_check.py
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


def F(M):
    return [[Fr(v) for v in r] for r in M]


def fl(M):
    return [[float(v) for v in r] for r in M]


def addrow(M, i, c, j):
    """R_i <- R_i + c R_j (in place)."""
    M[i] = [a + c * b for a, b in zip(M[i], M[j])]


def scale(M, i, c):
    M[i] = [c * a for a in M[i]]


def rref(M):
    """Exact reduced row echelon form; returns (R, pivot columns)."""
    A = [r[:] for r in F(M)]
    m, n = len(A), len(A[0])
    piv, r = [], 0
    for c in range(n):
        p = next((i for i in range(r, m) if A[i][c] != 0), None)
        if p is None:
            continue
        A[r], A[p] = A[p], A[r]
        A[r] = [x / A[r][c] for x in A[r]]
        for i in range(m):
            if i != r and A[i][c] != 0:
                f = A[i][c]
                A[i] = [x - f * y for x, y in zip(A[i], A[r])]
        piv.append(c)
        r += 1
        if r == m:
            break
    return A, piv


def rank(M):
    return len(rref(M)[1])


# =========================================================================== §1
# E1.1 row and column pictures: 4x - 3y = 7, 2x + 5y = 23
A11 = np.array([[4, -3], [2, 5]])
b11 = np.array([7, 23])
x11 = np.linalg.solve(A11, b11)
show("E1.1 solution", x11)
show("E1.1 2*eq2", 2 * np.array([2, 5, 23]))
show("E1.1 2*eq2 - eq1: 13y = 39", [13, 39])
show("E1.1 x = (7 + 3*3)/4", (7 + 3 * 3) / 4)
check(np.allclose(2 * np.array([2, 5, 23]) - np.array([4, -3, 7]), [0, 13, 39]), "E1.1 2 eq2 - eq1")
show("E1.1 column picture 4*(4,2)", 4 * A11[:, 0])
show("E1.1 column picture 3*(-3,5)", 3 * A11[:, 1])
show("E1.1 column picture sum", 4 * A11[:, 0] + 3 * A11[:, 1])

# E1.2 matrix-vector product two ways
A12 = np.array([[5, -2, 3], [-1, 4, 6]])
x12 = np.array([3, -2, 2])
show("E1.2 rows: dot products", A12 @ x12)
show("E1.2 columns: 3*a1, -2*a2, 2*a3", np.array([3 * A12[:, 0], -2 * A12[:, 1], 2 * A12[:, 2]]))

# E1.3 no solution / infinitely many
check(np.linalg.matrix_rank(np.array([[3, -5], [6, -10]])) == 1, "E1.3 parallel")
show("E1.3 2*(3x - 5y) vs 7", [8, 7])
show("E1.3 -3*(3x - 5y = 4)", [-9, 15, -12])
show("E1.3 a point on the shared line (3, 1)", [3 * 3 - 5 * 1])
for t in (-2, 1, 4):
    pt_ = np.array([3 + 5 * t, 1 + 3 * t])
    check(3 * pt_[0] - 5 * pt_[1] == 4 and -9 * pt_[0] + 15 * pt_[1] == -12, "E1.3 line points")
show("E1.3 direction along the line", [5, 3])
show("demo: another point on the shared line (t = -1)", [3 - 5, 1 - 3])
# intro picture: 4 coins per tea, 3 per juice, 18 coins, 5 drinks
show("intro cafe: teas, juices", np.linalg.solve(np.array([[4, 3], [1, 1]]), [18, 5]))
show("Q1 c1 by elimination 7 c1 = 21", [7, 21])
check(np.allclose(3 * np.array([2, 1, 5]) + np.array([1, -3, 6]), [7, 0, 21]), "Q1 elimination")

# quiz §1
show("Q1 [[3,-2],[1,4]] (6,5)", np.array([[3, -2], [1, 4]]) @ [6, 5])
show("Q1 column picture c", np.linalg.solve(np.array([[2, 1], [1, -3]]), [5, 6]))

# =========================================================================== §2
# E2.1 forward elimination + back substitution
A21 = [[2, 1, -3, -1], [6, 7, -4, -5], [-4, 6, 9, -16]]
M = F(A21)
addrow(M, 1, -3, 0)
addrow(M, 2, 2, 0)
show("E2.1 after column 1", fl(M))
addrow(M, 2, -2, 1)
show("E2.1 echelon form", fl(M))
z = M[2][3] / M[2][2]
y = (M[1][3] - M[1][2] * z) / M[1][1]
x = (M[0][3] - M[0][1] * y - M[0][2] * z) / M[0][0]
show("E2.1 back substitution x, y, z", [x, y, z])
check(np.allclose(np.array(A21)[:, :3] @ [4, -3, 2], np.array(A21)[:, 3]), "E2.1 check")

# E2.2 a row swap and Gauss-Jordan to RREF
A22 = [[0, 3, -6, -15], [2, 4, 2, 8], [1, 1, 4, 11]]
M = F(A22)
M[0], M[2] = M[2], M[0]
show("E2.2 after swap R1<->R3", fl(M))
addrow(M, 1, -2, 0)
show("E2.2 R2 - 2R1", fl(M)[1])
scale(M, 1, Fr(1, 2))
show("E2.2 R2 / 2", fl(M)[1])
addrow(M, 2, -3, 1)
show("E2.2 R3 - 3R2", fl(M)[2])
scale(M, 2, Fr(1, 3))
show("E2.2 R3 / 3", fl(M)[2])
addrow(M, 1, 3, 2)
addrow(M, 0, -4, 2)
show("E2.2 clear column 3 (rows 1,2)", [fl(M)[0], fl(M)[1]])
addrow(M, 0, -1, 1)
show("E2.2 RREF", fl(M))
check(fl(M) == fl(rref(A22)[0]), "E2.2 RREF matches")

# E2.3 an inconsistent system
A23 = [[1, -2, 4, 3], [3, -5, 7, 10], [2, -3, 3, 9]]
M = F(A23)
addrow(M, 1, -3, 0)
addrow(M, 2, -2, 0)
show("E2.3 after column 1", fl(M))
addrow(M, 2, -1, 1)
show("E2.3 echelon form", fl(M))
check(rank([r[:3] for r in A23]) == 2 and rank(A23) == 3, "E2.3 inconsistent")

# quiz §2
M = F([[1, 3, 5], [4, 9, 11]])
addrow(M, 1, -4, 0)
show("Q2 new R2", fl(M)[1])
show("Q2 y, x", [M[1][2] / M[1][1], M[0][2] - 3 * (M[1][2] / M[1][1])])
show("Q2 back substitution y", 11 - 3 * 2)

# =========================================================================== §3
# E3.1 parametric solution
A31 = [[1, 3, 2, 1, 15], [2, 6, -3, 16, 2], [3, 9, -1, 17, 17]]
M = F(A31)
addrow(M, 1, -2, 0)
addrow(M, 2, -3, 0)
show("E3.1 after column 1", fl(M))
addrow(M, 2, -1, 1)
scale(M, 1, Fr(-1, 7))
show("E3.1 R2 / (-7)", fl(M)[1])
addrow(M, 0, -2, 1)
show("E3.1 R1 - 2R2", fl(M)[0])
R31, piv31 = rref(A31)
show("E3.1 RREF", fl(R31))
show("E3.1 pivot columns (1-based)", [p + 1 for p in piv31])
xp = np.array([7, 0, 4, 0])
n1, n2 = np.array([-3, 1, 0, 0]), np.array([-5, 0, 2, 1])
A31n = np.array(A31)[:, :4]
check(np.allclose(A31n @ xp, np.array(A31)[:, 4]), "E3.1 particular")
check(np.allclose(A31n @ n1, 0) and np.allclose(A31n @ n2, 0), "E3.1 null vectors")
show("E3.1 x_p, n1, n2", np.array([xp, n1, n2]))
show("E3.1 s = 1, t = 1 solution", xp + n1 + n2)
check(np.allclose(A31n @ (xp + n1 + n2), np.array(A31)[:, 4]), "E3.1 s = t = 1")
show("E3.1 rank, free variables", [rank(A31n.tolist()), 4 - rank(A31n.tolist())])

# E3.2 null space of a wide matrix
B32 = [[2, -1, 3, 0], [4, 1, 0, 6]]
R32, piv32 = rref(B32)
show("E3.2 RREF", fl(R32))
for v in ([-1, 4, 2, 0], [-1, -2, 0, 1]):
    check(np.allclose(np.array(B32) @ v, 0), "E3.2 null vector")
show("E3.2 null basis", [[-1, 4, 2, 0], [-1, -2, 0, 1]])
M = F(B32)
addrow(M, 1, -2, 0)
show("E3.2 R2 - 2R1", fl(M)[1])
scale(M, 1, Fr(1, 3))
show("E3.2 R2 / 3", fl(M)[1])
addrow(M, 0, 1, 1)
show("E3.2 R1 + R2", fl(M)[0])

# E3.3 which b are reachable
A33 = np.array([[1, 2], [3, 7], [2, 1]])
show("E3.3 condition coefficients (b1, b2, b3)", [-11, 3, 1])
for bb in ([1, 4, -1], [1, 0, 0], [0, 1, -3]):
    sol, res, rk, _ = np.linalg.lstsq(A33, bb, rcond=None)
    check(np.allclose(A33 @ sol, bb) == (-11 * bb[0] + 3 * bb[1] + bb[2] == 0), f"E3.3 condition at {bb}")
show("E3.3 condition at (1,4,-1), (1,0,0)", [-11 + 12 - 1, -11])
show("E3.3 solution for b = (1,4,-1)", np.linalg.lstsq(A33, [1, 4, -1], rcond=None)[0])
# track b symbolically: augment with I so the last 3 entries are the coefficients of b1, b2, b3
M = F([[1, 2, 1, 0, 0], [3, 7, 0, 1, 0], [2, 1, 0, 0, 1]])
addrow(M, 1, -3, 0)
addrow(M, 2, -2, 0)
show("E3.3 after column 1 (row 2, row 3)", [fl(M)[1], fl(M)[2]])
addrow(M, 2, 3, 1)
show("E3.3 last row", fl(M)[2])

# quiz §3
show("Q3 free variables 3x5 rank 3", 5 - 3)
show("Q3 x1 at t = 1", 2 - 4 * 1)
show("Q3 nullity, 3x3 with 2 pivots", 3 - 2)

# =========================================================================== §4
A41 = np.array([[1, 2], [3, -1]])
B41 = np.array([[0, 4], [2, 1]])
show("E4.1 AB", A41 @ B41)
show("E4.1 BA", B41 @ A41)

C42 = [[1, -2, 5], [3, -5, 12], [-2, 8, -21]]
aug = [r + [1 if i == j else 0 for j in range(3)] for i, r in enumerate(C42)]
M = F(aug)
addrow(M, 1, -3, 0)
addrow(M, 2, 2, 0)
show("E4.2 after column 1", fl(M))
addrow(M, 2, -4, 1)
show("E4.2 after column 2", fl(M))
addrow(M, 1, 3, 2)
addrow(M, 0, -5, 2)
show("E4.2 after column 3", fl(M))
addrow(M, 0, 2, 1)
show("E4.2 final row 1", fl(M)[0])
Cinv = np.array(fl([r[3:] for r in M]))
show("E4.2 inverse", Cinv)
check(np.allclose(np.array(C42) @ Cinv, np.eye(3)), "E4.2 C C^-1 = I")
show("E4.2 det", round(np.linalg.det(C42)))
show("E4.2 check products row by row", [9 - 78 + 70, 27 - 195 + 168, -18 + 312 - 294])

M43 = np.array([[4, 3], [3, 2]])
show("E4.3 det", round(np.linalg.det(M43)))
show("E4.3 inverse", np.linalg.inv(M43))
show("E4.3 x = M^-1 (1,2)", np.linalg.inv(M43) @ [1, 2])
show("E4.3 check M x", M43 @ (np.linalg.inv(M43) @ [1, 2]))

# quiz §4
show("Q4 (2,1) entry of product", (np.array([[2, 1], [-3, 4]]) @ np.array([[5, 0], [2, -1]]))[1, 0])
show("Q4 inverse of [[5,2],[7,3]]", np.linalg.inv(np.array([[5, 2], [7, 3]])))
show("Q4 transpose entry", 8)

# =========================================================================== review / practice
show("R product shape 3x4 times 4x2", [3, 2])
show("R 2x2 det [[6,-1],[4,3]]", round(np.linalg.det(np.array([[6, -1], [4, 3]]))))
show("R free vars 4 unknowns rank 1", 4 - 1)
show("R free vars 5x3 rank 3", 3 - 3)
show("R det pieces 6*3, 1*4", [6 * 3, 1 * 4])
show("E2.1 4y = -12, 2x = 8", [-2 - 10, -1 + 3 + 6])
show("E4.1 (AB)^T = B^T A^T", B41.T @ A41.T)
check(np.allclose((A41 @ B41).T, B41.T @ A41.T), "E4.1 transpose rule")
show("E4.2 C times first column of inverse", np.array(C42) @ Cinv[:, 0])
show("PP1 column check", 2 * np.array([3, 5]) + 3 * np.array([4, -2]))
show("PP1 solution", np.linalg.solve(np.array([[3, 4], [5, -2]]), [18, 4]))
A_pp2 = [[1, -1, 2, 9], [3, -2, 5, 23], [-2, 4, -3, -17]]
show("PP2 solution", [float(r[3]) for r in rref(A_pp2)[0]])
M = F(A_pp2)
addrow(M, 1, -3, 0)
addrow(M, 2, 2, 0)
addrow(M, 2, -2, 1)
show("PP2 echelon form", fl(M))
A_pp3 = [[1, 4, -2, 3, 6], [-2, -8, 5, -4, -9]]
R3, p3 = rref(A_pp3)
show("PP3 RREF", fl(R3))
xp3, m1, m2 = np.array([12, 0, 3, 0]), np.array([-4, 1, 0, 0]), np.array([-7, 0, -2, 1])
A3 = np.array(A_pp3)
check(np.allclose(A3[:, :4] @ xp3, A3[:, 4]) and np.allclose(A3[:, :4] @ m1, 0) and np.allclose(A3[:, :4] @ m2, 0), "PP3 general solution")
show("PP3 x_p, two null vectors", np.array([xp3, m1, m2]))
A_pp4 = np.array([[1, -3], [2, 5], [4, -1]])
y4 = np.array([2, 1, -1])
check(np.allclose(y4 @ A_pp4, 0), "PP4 left null vector")
show("PP4 condition coefficients", y4)
show("PP4 test (1,0,2) and (1,1,1)", [y4 @ [1, 0, 2], y4 @ [1, 1, 1]])
for k in (-5, -3, 0, 4):
    Mk = [[1, 2, k], [2, 5, 1], [1, 3, 4]]
    check(round(np.linalg.det(Mk)) == 3 + k, f"PP5 det at k = {k}")
for k in (-5, -3, 0, 4):
    M = F([[1, 2, k], [2, 5, 1], [1, 3, 4]])
    addrow(M, 1, -2, 0); addrow(M, 2, -1, 0); addrow(M, 2, -1, 1)
    check(fl(M)[1] == [0, 1, 1 - 2 * k] and fl(M)[2] == [0, 0, 3 + k], f"PP5 echelon at k = {k}")
show("PP5 det formula constant", 3)
show("PP5 singular k", -3)
show("PP6 inverse of [[2,7],[1,4]]", np.linalg.inv(np.array([[2, 7], [1, 4]])))
show("PP6 x for b = (3,1)", np.linalg.inv(np.array([[2, 7], [1, 4]])) @ [3, 1])
A8, B8 = np.array([[1, 2], [0, 3]]), np.array([[4, -1], [2, 5]])
show("PP8 AB", A8 @ B8)
show("PP8 (AB)^T", (A8 @ B8).T)
check(np.allclose((A8 @ B8).T, B8.T @ A8.T), "PP8 rule")
show("PP8 A^T B^T", A8.T @ B8.T)

# =========================================================================== EXPECTED
EXPECTED = {
    "E1.1 solution": ([4, 3], 0),
    "E1.1 2*eq2": ([4, 10, 46], 0),
    "E1.1 2*eq2 - eq1: 13y = 39": ([13, 39], 0),
    "E1.1 x = (7 + 3*3)/4": (4, 0),
    "E1.1 column picture 4*(4,2)": ([16, 8], 0),
    "E1.1 column picture 3*(-3,5)": ([-9, 15], 0),
    "E1.1 column picture sum": ([7, 23], 0),
    "E1.2 rows: dot products": ([25, 1], 0),
    "E1.2 columns: 3*a1, -2*a2, 2*a3": ([[15, -3], [4, -8], [6, 12]], 0),
    "E1.3 2*(3x - 5y) vs 7": ([8, 7], 0),
    "E1.3 -3*(3x - 5y = 4)": ([-9, 15, -12], 0),
    "E1.3 a point on the shared line (3, 1)": ([4], 0),
    "E1.3 direction along the line": ([5, 3], 0),
    "Q1 [[3,-2],[1,4]] (6,5)": ([8, 26], 0),
    "Q1 column picture c": ([3, -1], 0),
    "E2.1 after column 1": ([[2, 1, -3, -1], [0, 4, 5, -2], [0, 8, 3, -18]], 0),
    "E2.1 echelon form": ([[2, 1, -3, -1], [0, 4, 5, -2], [0, 0, -7, -14]], 0),
    "E2.1 back substitution x, y, z": ([4, -3, 2], 0),
    "E2.2 after swap R1<->R3": ([[1, 1, 4, 11], [2, 4, 2, 8], [0, 3, -6, -15]], 0),
    "E2.2 R2 - 2R1": ([0, 2, -6, -14], 0),
    "E2.2 R2 / 2": ([0, 1, -3, -7], 0),
    "E2.2 R3 - 3R2": ([0, 0, 3, 6], 0),
    "E2.2 R3 / 3": ([0, 0, 1, 2], 0),
    "E2.2 clear column 3 (rows 1,2)": ([[1, 1, 0, 3], [0, 1, 0, -1]], 0),
    "E2.2 RREF": ([[1, 0, 0, 4], [0, 1, 0, -1], [0, 0, 1, 2]], 0),
    "E2.3 after column 1": ([[1, -2, 4, 3], [0, 1, -5, 1], [0, 1, -5, 3]], 0),
    "E2.3 echelon form": ([[1, -2, 4, 3], [0, 1, -5, 1], [0, 0, 0, 2]], 0),
    "Q2 new R2": ([0, -3, -9], 0),
    "Q2 y, x": ([3, -4], 0),
    "Q2 back substitution y": (5, 0),
    "E3.1 after column 1": ([[1, 3, 2, 1, 15], [0, 0, -7, 14, -28], [0, 0, -7, 14, -28]], 0),
    "E3.1 R2 / (-7)": ([0, 0, 1, -2, 4], 0),
    "E3.1 R1 - 2R2": ([1, 3, 0, 5, 7], 0),
    "E3.1 RREF": ([[1, 3, 0, 5, 7], [0, 0, 1, -2, 4], [0, 0, 0, 0, 0]], 0),
    "E3.1 pivot columns (1-based)": ([1, 3], 0),
    "E3.1 x_p, n1, n2": ([[7, 0, 4, 0], [-3, 1, 0, 0], [-5, 0, 2, 1]], 0),
    "E3.1 s = 1, t = 1 solution": ([-1, 1, 6, 1], 0),
    "E3.1 rank, free variables": ([2, 2], 0),
    "E3.2 RREF": ([[1, 0, 0.5, 1], [0, 1, -2, 2]], 1),
    "E3.2 null basis": ([[-1, 4, 2, 0], [-1, -2, 0, 1]], 0),
    "E3.2 R2 - 2R1": ([0, 3, -6, 6], 0),
    "E3.2 R2 / 3": ([0, 1, -2, 2], 0),
    "E3.2 R1 + R2": ([2, 0, 1, 2], 0),
    "E3.3 condition coefficients (b1, b2, b3)": ([-11, 3, 1], 0),
    "E3.3 condition at (1,4,-1), (1,0,0)": ([0, -11], 0),
    "E3.3 solution for b = (1,4,-1)": ([-1, 1], 0),
    "E3.3 after column 1 (row 2, row 3)": ([[0, 1, -3, 1, 0], [0, -3, -2, 0, 1]], 0),
    "E3.3 last row": ([0, 0, -11, 3, 1], 0),
    "Q3 free variables 3x5 rank 3": (2, 0),
    "Q3 x1 at t = 1": (-2, 0),
    "Q3 nullity, 3x3 with 2 pivots": (1, 0),
    "E4.1 AB": ([[4, 6], [-2, 11]], 0),
    "E4.1 BA": ([[12, -4], [5, 3]], 0),
    "E4.2 after column 1": ([[1, -2, 5, 1, 0, 0], [0, 1, -3, -3, 1, 0], [0, 4, -11, 2, 0, 1]], 0),
    "E4.2 after column 2": ([[1, -2, 5, 1, 0, 0], [0, 1, -3, -3, 1, 0], [0, 0, 1, 14, -4, 1]], 0),
    "E4.2 after column 3": ([[1, -2, 0, -69, 20, -5], [0, 1, 0, 39, -11, 3], [0, 0, 1, 14, -4, 1]], 0),
    "E4.2 final row 1": ([1, 0, 0, 9, -2, 1], 0),
    "E4.2 inverse": ([[9, -2, 1], [39, -11, 3], [14, -4, 1]], 0),
    "E4.2 check products row by row": ([1, 0, 0], 0),
    "E4.2 det": (1, 0),
    "E4.3 det": (-1, 0),
    "E4.3 inverse": ([[-2, 3], [3, -4]], 0),
    "E4.3 x = M^-1 (1,2)": ([4, -5], 0),
    "E4.3 check M x": ([1, 2], 0),
    "Q4 (2,1) entry of product": (-7, 0),
    "Q4 inverse of [[5,2],[7,3]]": ([[3, -2], [-7, 5]], 0),
    "Q4 transpose entry": (8, 0),
    "R product shape 3x4 times 4x2": ([3, 2], 0),
    "R 2x2 det [[6,-1],[4,3]]": (22, 0),
    "R free vars 4 unknowns rank 1": (3, 0),
    "R free vars 5x3 rank 3": (0, 0),
    "R det pieces 6*3, 1*4": ([18, 4], 0),
    "E2.1 4y = -12, 2x = 8": ([-12, 8], 0),
    "E4.1 (AB)^T = B^T A^T": ([[4, -2], [6, 11]], 0),
    "E4.2 C times first column of inverse": ([1, 0, 0], 0),
    "PP1 column check": ([18, 4], 0),
    "demo: another point on the shared line (t = -1)": ([-2, -2], 0),
    "intro cafe: teas, juices": ([3, 2], 0),
    "Q1 c1 by elimination 7 c1 = 21": ([7, 21], 0),
    "PP1 solution": ([2, 3], 0),
    "PP2 solution": ([2, -1, 3], 0),
    "PP2 echelon form": ([[1, -1, 2, 9], [0, 1, -1, -4], [0, 0, 3, 9]], 0),
    "PP3 RREF": ([[1, 4, 0, 7, 12], [0, 0, 1, 2, 3]], 0),
    "PP3 x_p, two null vectors": ([[12, 0, 3, 0], [-4, 1, 0, 0], [-7, 0, -2, 1]], 0),
    "PP4 condition coefficients": ([2, 1, -1], 0),
    "PP4 test (1,0,2) and (1,1,1)": ([0, 2], 0),
    "PP5 det formula constant": (3, 0),
    "PP5 singular k": (-3, 0),
    "PP6 inverse of [[2,7],[1,4]]": ([[4, -7], [-1, 2]], 0),
    "PP6 x for b = (3,1)": ([5, -1], 0),
    "PP8 AB": ([[8, 9], [6, 15]], 0),
    "PP8 (AB)^T": ([[8, 6], [9, 15]], 0),
    "PP8 A^T B^T": ([[4, 2], [5, 19]], 0),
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
