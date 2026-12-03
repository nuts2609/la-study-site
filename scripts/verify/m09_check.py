"""Module 9 (Singular value decomposition) — number verification.

Every number printed on modules/09-svd.html is computed here.
Run:  .venv/bin/python scripts/verify/m09_check.py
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
    print(f"{key:34s} {np.array2string(np.asarray(val, dtype=float), precision=6) if np.ndim(val) else f'{float(val):.6g}'}")


def check(cond, msg):
    if not cond:
        FAILS.append(msg)
        print("  CHECK FAILED:", msg)


def is_orth(Q):
    return np.allclose(Q.T @ Q, np.eye(Q.shape[1]), atol=1e-10)


def svd_ok(A, U, s, V):
    """U (m x m) and V (n x n) orthogonal, s sorted, A = U Sigma V^T."""
    m, n = A.shape
    S = np.zeros((m, n))
    S[:len(s), :len(s)] = np.diag(s)
    return is_orth(U) and is_orth(V) and np.all(np.diff(s) <= 1e-12) and np.allclose(U @ S @ V.T, A)


r2, r5, r10, r13 = np.sqrt(2), np.sqrt(5), np.sqrt(10), np.sqrt(13)

# ====================================================================== §0 (start here)
print("== §0 ==")
# E0.1 a diagonal matrix with a negative entry, written as U Sigma V^T
A01 = np.diag([-2.0, 5])
show("E0.1 A e1, A e2", np.column_stack([A01 @ [1, 0], A01 @ [0, 1]]).T)
s01 = np.linalg.svd(A01, compute_uv=False)
show("E0.1 sigma", s01)
U01 = np.array([[0.0, -1], [1, 0]])
V01 = np.array([[0.0, 1], [1, 0]])
check(svd_ok(A01, U01, s01, V01), "E0.1 U Sigma V^T")
show("E0.1 Sigma V^T", np.diag(s01) @ V01.T)
show("E0.1 U Sigma V^T", U01 @ np.diag(s01) @ V01.T)

# E0.2 eigenvalue refresher on a symmetric 2x2
S02 = np.array([[10.0, 3], [3, 2]])
show("E0.2 char poly", [1, -np.trace(S02), np.linalg.det(S02)])
show("E0.2 eigenvalues", np.linalg.eigvalsh(S02)[::-1])
show("E0.2 S - 11I", S02 - 11 * np.eye(2))
show("E0.2 S - I", S02 - 1 * np.eye(2))
show("E0.2 S (3,1)", S02 @ [3, 1])
show("E0.2 S (1,-3)", S02 @ [1, -3])
show("E0.2 (3,1).(1,-3)", np.dot([3, 1], [1, -3]))
Q02 = np.column_stack([[3, 1], [1, -3]]) / r10
check(np.allclose(Q02 @ np.diag([11, 1]) @ Q02.T, S02), "E0.2 S = Q Lambda Q^T")
check(is_orth(Q02), "E0.2 Q orthogonal")
show("E0.2 det Q", np.linalg.det(Q02))

# E0.3 build A from turn (V^T), stretch (Sigma), turn (U); then read it back
V03 = np.array([[1.0, -1], [1, 1]]) / r2          # turn by +45 degrees
S03 = np.diag([5 * r2, 2 * r2])
U03 = np.array([[0.0, -1], [1, 0]])                # turn by +90 degrees
show("E0.3 V^T * sqrt2", V03.T * r2)
show("E0.3 Sigma V^T", S03 @ V03.T)
A03 = U03 @ S03 @ V03.T
show("E0.3 A", A03)
x03 = np.array([1.0, 0])
show("E0.3 V^T x", V03.T @ x03)
show("E0.3 Sigma V^T x", S03 @ V03.T @ x03)
show("E0.3 U Sigma V^T x", A03 @ x03)
show("E0.3 AtA", A03.T @ A03)
show("E0.3 eig AtA", np.linalg.eigvalsh(A03.T @ A03)[::-1])
show("E0.3 sigma", np.sqrt(np.linalg.eigvalsh(A03.T @ A03)[::-1]))
show("E0.3 A (1,1), A (-1,1)", np.column_stack([A03 @ [1, 1], A03 @ [-1, 1]]).T)
check(svd_ok(A03, U03, np.diag(S03), V03), "E0.3 SVD")
show("E0.3 det A", np.linalg.det(A03))
show("E0.3 sigma1 sigma2", 5 * r2 * 2 * r2)

# E0.4 singular values are not eigenvalues: a turn and a shear
R04 = np.array([[0.0, -1], [1, 0]])
show("E0.4 rotation char poly", [1, -np.trace(R04), np.linalg.det(R04)])
show("E0.4 rotation RtR", R04.T @ R04)
show("E0.4 rotation sigma", np.linalg.svd(R04, compute_uv=False))
H04 = np.array([[1.0, 0], [2, 1]])
show("E0.4 shear eigenvalues", np.linalg.eigvals(H04).real)
show("E0.4 shear HtH", H04.T @ H04)
show("E0.4 shear char poly HtH", [1, -np.trace(H04.T @ H04), np.linalg.det(H04.T @ H04)])
show("E0.4 shear eig HtH", np.linalg.eigvalsh(H04.T @ H04)[::-1])
s04 = np.linalg.svd(H04, compute_uv=False)
show("E0.4 shear sigma", s04)
check(np.allclose(s04, [r2 + 1, r2 - 1]), "E0.4 sigma = sqrt2 +- 1")
show("E0.4 shear sigma1 sigma2", s04.prod())
show("E0.4 shear H e1", H04 @ [1, 0])
show("E0.4 shear |H e1|", np.linalg.norm(H04 @ [1, 0]))

# Quiz §0
show("Q0 sigma of diag(3,-8)", np.linalg.svd(np.diag([3.0, -8]), compute_uv=False))
show("Q0 eig [[4,1],[1,4]]", np.linalg.eigvalsh(np.array([[4.0, 1], [1, 4]]))[::-1])
show("Q0 (1,1).(1,-1)", np.dot([1, 1], [1, -1]))
show("Q0 sigma from eig 36, 4", np.sqrt([36, 4]))
show("Q0 |det| from sigmas", 6 * 2)
th = np.deg2rad(30)
show("Q0 sigma of 30-degree turn", np.linalg.svd(np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]]), compute_uv=False))
Q45 = np.array([[4.0, 1], [1, 4]])
show("Q0 trace, det of [[4,1],[1,4]]", [np.trace(Q45), np.linalg.det(Q45)])
show("E0.3 turn angles V, U (deg)", [np.degrees(np.arctan2(V03[1, 0], V03[0, 0])), np.degrees(np.arctan2(U03[1, 0], U03[0, 0]))])
D21 = np.diag([2.0, 1])
check(not is_orth(D21) and D21[:, 0] @ D21[:, 1] == 0, "mistake: perpendicular columns but not orthogonal")
QA = np.array([[2.0, 4], [1, 3]])
show("Q0 A^T A for [[2,4],[1,3]]", QA.T @ QA)

# ====================================================================== §1
print("== §1 ==")
# E1.1 2x2 by hand
A11 = np.array([[4.0, 0], [3, -5]])
show("E1.1 AtA", A11.T @ A11)
show("E1.1 eig AtA", np.linalg.eigvalsh(A11.T @ A11)[::-1])
s11 = np.sqrt(np.linalg.eigvalsh(A11.T @ A11)[::-1])
show("E1.1 sigma", s11)
V11 = np.column_stack([[1, -1], [1, 1]]) / r2
U11 = np.column_stack([A11 @ V11[:, i] / s11[i] for i in range(2)])
show("E1.1 U*sqrt5", U11 * r5)
check(svd_ok(A11, U11, s11, V11), "E1.1 SVD")
show("E1.1 det A", np.linalg.det(A11))
show("E1.1 sigma1*sigma2", s11.prod())
show("E1.1 ||A||_F^2", np.sum(A11 ** 2))
show("E1.1 sum sigma^2", np.sum(s11 ** 2))

# E1.2 3x2, complete U
A12 = np.array([[3.0, -4], [-2, -4], [4, 3]])
show("E1.2 AtA", A12.T @ A12)
ev12 = np.linalg.eigvalsh(A12.T @ A12)[::-1]
show("E1.2 eig AtA", ev12)
show("E1.2 char poly", np.poly(A12.T @ A12))
s12 = np.sqrt(ev12)
show("E1.2 sigma", s12)
V12 = np.column_stack([[1, 2], [2, -1]]) / r5
show("E1.2 A v1*sqrt5", A12 @ V12[:, 0] * r5); show("E1.2 A v2*sqrt5", A12 @ V12[:, 1] * r5)
u1 = A12 @ V12[:, 0] / s12[0]; u2 = A12 @ V12[:, 1] / s12[1]
u3 = np.cross(u1, u2)
show("E1.2 u1*3", u1 * 3)
show("E1.2 u2*sqrt5", u2 * r5)
show("E1.2 u3*3sqrt5", u3 * 3 * r5)
show("E1.2 A^T u3*3sqrt5", A12.T @ u3 * 3 * r5)
U12 = np.column_stack([u1, u2, u3])
check(svd_ok(A12, U12, s12, V12), "E1.2 SVD")
show("E1.2 eig AAt", np.sort(np.linalg.eigvalsh(A12 @ A12.T))[::-1])

# E1.3 wide 2x3 via A A^T
A13 = np.array([[3.0, 3, 0], [2, 0, 3]])
show("E1.3 AAt", A13 @ A13.T)
ev13 = np.linalg.eigvalsh(A13 @ A13.T)[::-1]
show("E1.3 eig AAt", ev13)
s13 = np.sqrt(ev13)
show("E1.3 sigma", s13)
U13 = np.column_stack([[3, 2], [2, -3]]) / r13
v1 = A13.T @ U13[:, 0] / s13[0]; v2 = A13.T @ U13[:, 1] / s13[1]
v3 = np.cross(A13[0], A13[1]); v3 = v3 / np.linalg.norm(v3)
show("E1.3 v1*sqrt286", v1 * np.sqrt(286))
show("E1.3 v2*sqrt13", v2 * r13)
show("E1.3 v3*sqrt22", v3 * np.sqrt(22))
V13 = np.column_stack([v1, v2, v3])
check(svd_ok(A13, U13, s13, V13), "E1.3 SVD")
show("E1.3 eig AtA", np.linalg.eigvalsh(A13.T @ A13)[::-1])

# E1.4 symmetric indefinite: singular values = |eigenvalues|
A14 = np.array([[1.0, 2], [2, -2]])
show("E1.4 eig A", np.linalg.eigvalsh(A14)[::-1])
s14 = np.linalg.svd(A14, compute_uv=False)
show("E1.4 sigma", s14)
V14 = np.column_stack([[1, -2], [2, 1]]) / r5
U14 = np.column_stack([A14 @ V14[:, i] / s14[i] for i in range(2)])
show("E1.4 U*sqrt5", U14 * r5)
check(svd_ok(A14, U14, s14, V14), "E1.4 SVD")

# ====================================================================== §2
print("\n== §2 ==")
# E2.1 orthogonal columns, needs re-ordering
a1 = np.array([2.0, -3, 6]); a2 = np.array([6.0, 4, 0])
A21 = np.column_stack([a1, a2])
show("E2.1 a1.a2", a1 @ a2)
show("E2.1 norms", np.array([np.linalg.norm(a1), np.linalg.norm(a2)]))
show("E2.1 AtA", A21.T @ A21)
s21 = np.array([np.linalg.norm(a2), np.linalg.norm(a1)])
show("E2.1 sigma", s21)
u1 = a2 / s21[0]; u2 = a1 / s21[1]; u3 = np.cross(u1, u2)
show("E2.1 u1*sqrt13", u1 * r13)
show("E2.1 u2*7", u2 * 7)
show("E2.1 u3*7sqrt13", u3 * 7 * r13)
V21 = np.array([[0.0, 1], [1, 0]])
U21 = np.column_stack([u1, u2, u3])
check(svd_ok(A21, U21, s21, V21), "E2.1 SVD")
show("E2.1 sigma check", np.linalg.svd(A21, compute_uv=False))

# E2.2 4x2 orthogonal columns, complete U by Gram-Schmidt on e1, e2, ...
A22 = np.array([[4.0, 1], [1, 2], [-2, 3], [2, 0]])
show("E2.2 AtA", A22.T @ A22)
s22 = np.sqrt(np.diag(A22.T @ A22))
show("E2.2 sigma", s22)
Q = [A22[:, 0] / s22[0], A22[:, 1] / s22[1]]
gs_log = []
for j in range(4):
    e = np.eye(4)[j]
    w = e - sum((q @ e) * q for q in Q)
    gs_log.append(np.linalg.norm(w))
    if np.linalg.norm(w) > 1e-9 and len(Q) < 4:
        Q.append(w / np.linalg.norm(w))
U22 = np.column_stack(Q)
show("E2.2 u1*5", U22[:, 0] * 5)
show("E2.2 u2*sqrt14", U22[:, 1] * np.sqrt(14))
show("E2.2 GS residual e1", np.eye(4)[0] - sum((q @ np.eye(4)[0]) * q for q in Q[:2]))
show("E2.2 u3", U22[:, 2])
show("E2.2 u4", U22[:, 3])
check(svd_ok(A22, U22, s22, np.eye(2)), "E2.2 SVD")
# hand method: basis of N(A^T), orthogonal by construction
n1 = np.array([1.0, -2, 1, 0]); n2 = np.array([8.0, 2, -4, -21])
show("E2.2 A^T n1", A22.T @ n1)
show("E2.2 A^T n2", A22.T @ n2)
show("E2.2 n1.n2", n1 @ n2)
show("E2.2 |n1|^2", n1 @ n1)
show("E2.2 |n2|^2", n2 @ n2)
U22n = np.column_stack([A22[:, 0] / 5, A22[:, 1] / np.sqrt(14), n1 / np.sqrt(6), n2 / (5 * np.sqrt(21))])
check(svd_ok(A22, U22n, s22, np.eye(2)), "E2.2 SVD (null-space completion)")
# E2.3 Gram-Schmidt completion (different but equally valid)
show("E2.3 u3 GS", U22[:, 2])
show("E2.3 u4 GS", U22[:, 3])
show("E2.3 GS residual norm e1", gs_log[0])
check(np.allclose(A22.T @ U22[:, 2:], 0), "E2.3 GS vectors lie in N(A^T)")
# E2.4 orthogonal rows: transpose of E2.1
check(svd_ok(A21.T, V21, s21, U21), "E2.4 SVD of transpose")

# ====================================================================== §3
print("\n== §3 ==")
# E3.2 explicit SVD of [A; beta I] for A = E1.1, beta = 3
b32 = 3.0
At = np.vstack([A11, b32 * np.eye(2)])
st = np.sqrt(s11 ** 2 + b32 ** 2)
show("E3.2 sigma tilde", st)
show("E3.2 svd check", np.linalg.svd(At, compute_uv=False))
Uh = np.column_stack([np.r_[s11[i] * U11[:, i], b32 * V11[:, i]] / st[i] for i in range(2)])
show("E3.2 uhat1*7sqrt2", Uh[:, 0] * 7 * r2)
show("E3.2 uhat2*sqrt38", Uh[:, 1] * np.sqrt(38))
check(is_orth(Uh) and np.allclose(Uh @ np.diag(st) @ V11.T, At), "E3.2 thin SVD of augmented")


# E3.1 / E3.3 / E3.4 near-collinear features
A31 = np.array([[2.0, 2.1], [1.0, 0.9], [3.0, 3.1], [1.5, 1.4]])
b31 = np.array([4.0, 2.1, 6.1, 2.8])
U31, s31, Vt31 = np.linalg.svd(A31, full_matrices=False)
V31 = Vt31.T
for i in range(2):                     # sign convention: u_i^T b >= 0
    if U31[:, i] @ b31 < 0:
        U31[:, i] *= -1; V31[:, i] *= -1
show("E3.1 sigma", s31)
show("E3.1 cond", s31[0] / s31[1])
for beta in [0.1, 0.3, 1.0]:
    stb = np.sqrt(s31 ** 2 + beta ** 2)
    show(f"E3.1 beta={beta} sigma tilde", stb)
    show(f"E3.1 beta={beta} cond", stb[0] / stb[1])
    check(np.allclose(np.linalg.svd(np.vstack([A31, beta * np.eye(2)]), compute_uv=False), stb), f"E3.1 beta={beta} formula")
show("E3.1 cond AtA", (s31[0] / s31[1]) ** 2)
show("E3.3 v1", V31[:, 0]); show("E3.3 v2", V31[:, 1])
c31 = U31.T @ b31
show("E3.3 u^T b", c31)
xls = V31 @ (c31 / s31)
show("E3.3 x_ls", xls)
check(np.allclose(xls, np.linalg.lstsq(A31, b31, rcond=None)[0]), "E3.3 x_ls via SVD")
show("E3.3 coeffs ls", c31 / s31)
for beta in [0.3, 1.0]:
    g = s31 / (s31 ** 2 + beta ** 2)
    xr = V31 @ (g * c31)
    show(f"E3.3 beta={beta} phi", s31 ** 2 / (s31 ** 2 + beta ** 2))
    show(f"E3.3 beta={beta} coeffs", g * c31)
    show(f"E3.3 beta={beta} x", xr)
    xr2 = np.linalg.lstsq(np.vstack([A31, beta * np.eye(2)]), np.r_[b31, 0, 0], rcond=None)[0]
    xr3 = np.linalg.solve(A31.T @ A31 + beta ** 2 * np.eye(2), A31.T @ b31)
    check(np.allclose(xr, xr2) and np.allclose(xr, xr3), f"E3.3 beta={beta} stacked = ridge = filter")
show("E3.4 amp 1/sigma", 1 / s31)
show("E3.4 amp beta=0.3", s31 / (s31 ** 2 + 0.09))
show("E3.4 |dx| ls", 0.01 / s31[1])
show("E3.4 |dx| beta=0.3", 0.01 * s31[1] / (s31[1] ** 2 + 0.09))
show("E3.4 bound 1/(2beta)", 1 / (2 * 0.3))
check(s31[1] / (s31[1] ** 2 + 0.09) <= 1 / 0.6, "E3.4 bound")

# ====================================================================== §4
print("\n== §4 ==")
A41 = np.array([[7.0, 3, 5, 2], [4, 1, 3, 1], [2, 6, 1, 5]])
U41, s41, Vt41 = np.linalg.svd(A41)
for i in range(3):                       # convention: u_i has a positive first entry
    if U41[0, i] < 0:
        U41[:, i] *= -1; Vt41[i] *= -1
show("E4.1 sigma", s41)
show("E4.1 ||A||_F^2", np.sum(A41 ** 2))
show("E4.1 u1", U41[:, 0]); show("E4.1 v1", Vt41[0])
A1 = s41[0] * np.outer(U41[:, 0], Vt41[0])
A2 = A1 + s41[1] * np.outer(U41[:, 1], Vt41[1])
show("E4.1 A1", A1)
show("E4.1 A2", A2)
show("E4.1 max|A-A2|", np.abs(A41 - A2).max())
errs2, errsF = [], []
for k, Ak in enumerate([np.zeros_like(A41), A1, A2, A41]):
    e2 = np.linalg.norm(A41 - Ak, 2) if k < 3 else 0.0
    eF = np.linalg.norm(A41 - Ak)
    show(f"E4.2 k={k} err2", e2); show(f"E4.2 k={k} errF", eF)
    show(f"E4.2 k={k} energy", np.sum(s41[:k] ** 2) / np.sum(s41 ** 2))
    check(np.isclose(e2, s41[k] if k < 3 else 0), f"E4.2 k={k} 2-norm = sigma_k+1")
    check(np.isclose(eF, np.sqrt(np.sum(s41[k:] ** 2))), f"E4.2 k={k} F-norm formula")
# E4.3 competing rank-one approximations
r1 = A41[0] / np.linalg.norm(A41[0])
Brow = np.outer(A41 @ r1, r1)
c1 = A41[:, 0] / np.linalg.norm(A41[:, 0])
Bcol = np.outer(c1, c1 @ A41)
show("E4.3 row-direction errF", np.linalg.norm(A41 - Brow))
show("E4.3 col-direction errF", np.linalg.norm(A41 - Bcol))
show("E4.3 row-direction err2", np.linalg.norm(A41 - Brow, 2))
show("E4.3 EY errF k=1", np.linalg.norm(A41 - A1))
check(np.linalg.norm(A41 - Brow) > np.linalg.norm(A41 - A1) and np.linalg.norm(A41 - Bcol) > np.linalg.norm(A41 - A1), "E4.3 EY wins")
# E4.4 compression arithmetic
sig44 = np.array([50.0, 20, 8, 3, 1, 0.5]); m44, n44 = 120, 160
show("E4.4 ||A||_F^2", np.sum(sig44 ** 2))
for k in [1, 2, 3]:
    show(f"E4.4 k={k} relF", np.sqrt(np.sum(sig44[k:] ** 2) / np.sum(sig44 ** 2)))
    show(f"E4.4 k={k} rel2", sig44[k] / sig44[0])
    show(f"E4.4 k={k} storage", k * (m44 + n44 + 1))
    show(f"E4.4 k={k} storage %", 100 * k * (m44 + n44 + 1) / (m44 * n44))
show("E4.4 full storage", m44 * n44)

# ---------------------------------------------------------------- quizzes / practice
print("\n== Quiz & practice numbers ==")
show("E4.1 A1 (2dp)", A1); show("E4.1 A2 (2dp)", A2)
show("E4.1 rel err2 k=1", s41[1] / s41[0])
# practice
P1 = np.array([[2.0, 3], [0, 2]])
show("PP1 AtA", P1.T @ P1); show("PP1 eig", np.linalg.eigvalsh(P1.T @ P1)[::-1])
Vp = np.column_stack([[1, 2], [2, -1]]) / r5; sp = np.array([4.0, 1])
Up = np.column_stack([P1 @ Vp[:, i] / sp[i] for i in range(2)])
show("PP1 U*sqrt5", Up * r5); check(svd_ok(P1, Up, sp, Vp), "PP1 SVD")
a = np.array([2.0, -1, 2]); q2 = np.array([1.0, 2, 0]) / r5; q3 = np.cross(a / 3, q2)
show("PP2 u3*3sqrt5", q3 * 3 * r5)
check(svd_ok(a[:, None], np.column_stack([a / 3, q2, q3]), np.array([3.0]), np.eye(1)), "PP2 SVD")
b1 = np.array([2.0, 2, -1]); b2 = np.array([1.0, 0, 2])
show("PP5 dot", b1 @ b2); show("PP5 sigma", [np.linalg.norm(b1), np.linalg.norm(b2)])
show("PP5 u3*3sqrt5", np.cross(b1 / 3, b2 / r5) * 3 * r5)
sp6 = np.array([2.0, 0.1]); st6 = np.sqrt(sp6 ** 2 + 0.25)
show("PP6 sigma tilde", st6); show("PP6 cond before", sp6[0] / sp6[1]); show("PP6 cond after", st6[0] / st6[1])
P8 = np.array([[3.0, 1], [1, 3]]); s8 = np.linalg.svd(P8, compute_uv=False)
U8, _, Vt8 = np.linalg.svd(P8); A81 = s8[0] * np.outer(U8[:, 0], Vt8[0])
show("PP8 sigma", s8); show("PP8 A1", A81)
show("PP8 err2", np.linalg.norm(P8 - A81, 2)); show("PP8 errF", np.linalg.norm(P8 - A81))
s9 = np.array([12.0, 5, 2, 0.5])
show("PP9 F2", np.sum(s9 ** 2))
for k in [1, 2]:
    show(f"PP9 k={k} relF", np.sqrt(np.sum(s9[k:] ** 2) / np.sum(s9 ** 2)))
    show(f"PP9 k={k} storage", k * (30 + 20 + 1))
show("PP9 full", 600)
for k in [1, 2]:
    show(f"PP9 k={k} tail", np.sum(s9[k:] ** 2))
show("PP6 sq", sp6 ** 2 + 0.25)
show("PP1 det", np.linalg.det(P1))
show("E3.4 ratio", (0.01 / s31[1]) / 0.01)

# ---- quiz answers (section quizzes and review)
def sv(M):
    return np.linalg.svd(np.asarray(M, dtype=float), compute_uv=False)
show("Q1 sigma [[0,2],[-3,0]]", sv([[0, 2], [-3, 0]]))
show("Q1 eig of that A (imag)", np.abs(np.linalg.eigvals(np.array([[0.0, 2], [-3, 0]])).imag))
show("Q1 sqrt6", np.sqrt(6))
show("Q1 rank from eig 16,9,0", np.sum(np.sqrt([16, 9, 0]) > 0))
show("Q1 F2 from 5,3,1", np.sum(np.array([5, 3, 1]) ** 2))
show("Q1 s1s2 [[2,1],[1,3]]", sv([[2, 1], [1, 3]]).prod())
show("Q1 completion 6x4", 6 - 4)
show("Q1 sym 5,-7", sv(np.diag([5.0, -7]))[0])
show("Q2 sigma cols (0,3,4),(2,0,0)", sv(np.column_stack([[0, 3, 4], [2, 0, 0]])))
show("Q2 completion 5x2", 5 - 2)
show("Q2 single col", sv([[2], [-3], [6]])[0])
show("Q2 zero col sigma", sv(np.column_stack([[3, 4, 0], [0, 0, 0]])))
show("Q2 E2.1 sigma1", s21[0])
show("Q3 sigma tilde 4,3", np.hypot(4, 3))
show("Q3 cond 6,0 beta 2.5", np.hypot(6, 2.5) / 2.5)
show("Q3 sigma tilde 6", np.hypot(6, 2.5))
Aw = np.random.default_rng(9).standard_normal((3, 5))
show("Q3 # equal beta (3x5 rank 3)", np.sum(np.isclose(sv(np.vstack([Aw, 0.7 * np.eye(5)])), 0.7)))
show("Q3 phi sigma=beta", 0.25 / 0.5)
show("Q3 ceiling beta .25", 1 / (2 * 0.25))
show("Q3 amp 3,4", 3 / 25); show("Q3 1/3", 1 / 3)
show("Q3 cond AtA", (s31[0] / s31[1]) ** 2)
def trunc_err(sig, k):
    D = np.diag(np.asarray(sig, dtype=float)); Ud, sd, Vtd = np.linalg.svd(D)
    Dk = (Ud[:, :k] * sd[:k]) @ Vtd[:k]
    return np.linalg.norm(D - Dk, 2), np.linalg.norm(D - Dk)
show("Q4 err2 k=1 (9,4,2,1)", trunc_err([9, 4, 2, 1], 1)[0])
show("Q4 errF k=2", trunc_err([9, 4, 2, 1], 2)[1])
show("Q4 storage 50x40 k=2", 2 * (50 + 40 + 1)); show("Q4 full 50x40", 50 * 40)
show("Q4 energy 4,3", 16 / 25)
show("Q4 rank A3", np.linalg.matrix_rank(np.diag([5.0, 3, 2, 0])[:, :3] @ np.eye(3, 4)))
show("Q4 E4.1 rel err2", s41[1] / s41[0])
Dq = np.diag([2.0, -6]); Uq, sq, Vtq = np.linalg.svd(Dq); Bq = sq[0] * np.outer(Uq[:, 0], Vtq[0])
show("Q4 diag(2,-6) A1", Bq); show("Q4 diag errF", np.linalg.norm(Dq - Bq))
show("R sigma [[3,4],[0,0]]", sv([[3, 4], [0, 0]]))
show("R # zero sigma 3x5 rank2", 3 - 2)
show("R sigma (8,1,-4),(3,4,7)", sv(np.column_stack([[8, 1, -4], [3, 4, 7]])))
show("R dot", np.dot([8, 1, -4], [3, 4, 7]))
st_r = np.sqrt(np.array([8.0, 0.6]) ** 2 + 0.64)
show("R sigma tilde", st_r); show("R cond tilde", st_r[0] / st_r[1]); show("R cond A", 8 / 0.6)
show("R phi 2,1", 4 / 5)
show("R squares", np.array([0.6, 0.8]) ** 2)
show("Q3 beta^2", 2.5 ** 2)
show("E4.2 energy %", 100 * np.cumsum(s41 ** 2)[:2] / np.sum(s41 ** 2))
show("R err2 k=1 (10,6,3,1)", trunc_err([10, 6, 3, 1], 1)[0]); show("R errF k=2", trunc_err([10, 6, 3, 1], 2)[1])
show("R energy tie", 25 / 50)
Qr = np.linalg.qr(np.random.default_rng(4).standard_normal((4, 4)))[0]
show("R sigma3 orthogonal", sv(Qr)[2])
# PP10: A_k = U_k U_k^T A on E4.1
check(np.allclose(U41[:, :2] @ U41[:, :2].T @ A41, A2), "PP10 A_k = U_k U_k^T A")

# ---------------------------------------------------------------- compare with page
EXPECTED = {
    # §0
    "E0.1 A e1, A e2": ([[-2, 0], [0, 5]], 0), "E0.1 sigma": ([5, 2], 0),
    "E0.1 Sigma V^T": ([[0, 5], [2, 0]], 0), "E0.1 U Sigma V^T": ([[-2, 0], [0, 5]], 0),
    "E0.2 char poly": ([1, -12, 11], 0), "E0.2 eigenvalues": ([11, 1], 0),
    "E0.2 S - 11I": ([[-1, 3], [3, -9]], 0), "E0.2 S - I": ([[9, 3], [3, 1]], 0),
    "E0.2 S (3,1)": ([33, 11], 0), "E0.2 S (1,-3)": ([1, -3], 0), "E0.2 (3,1).(1,-3)": (0, 0),
    "E0.2 det Q": (-1, 4),
    "E0.3 V^T * sqrt2": ([[1, 1], [-1, 1]], 4), "E0.3 Sigma V^T": ([[5, 5], [-2, 2]], 4),
    "E0.3 A": ([[2, -2], [5, 5]], 4),
    "E0.3 V^T x": ([0.7071, -0.7071], 4), "E0.3 Sigma V^T x": ([5, -2], 4), "E0.3 U Sigma V^T x": ([2, 5], 4),
    "E0.3 AtA": ([[29, 21], [21, 29]], 4), "E0.3 eig AtA": ([50, 8], 4), "E0.3 sigma": ([7.0711, 2.8284], 4),
    "E0.3 A (1,1), A (-1,1)": ([[0, 10], [-4, 0]], 4), "E0.3 det A": (20, 4), "E0.3 sigma1 sigma2": (20, 4),
    "E0.4 rotation char poly": ([1, 0, 1], 4), "E0.4 rotation RtR": ([[1, 0], [0, 1]], 4),
    "E0.4 rotation sigma": ([1, 1], 4), "E0.4 shear eigenvalues": ([1, 1], 4),
    "E0.4 shear HtH": ([[5, 2], [2, 1]], 0), "E0.4 shear char poly HtH": ([1, -6, 1], 4),
    "E0.4 shear eig HtH": ([5.8284, 0.1716], 4), "E0.4 shear sigma": ([2.4142, 0.4142], 4),
    "E0.4 shear sigma1 sigma2": (1, 4), "E0.4 shear H e1": ([1, 2], 0), "E0.4 shear |H e1|": (2.2361, 4),
    "Q0 sigma of diag(3,-8)": ([8, 3], 0), "Q0 eig [[4,1],[1,4]]": ([5, 3], 4), "Q0 (1,1).(1,-1)": (0, 0),
    "Q0 sigma from eig 36, 4": ([6, 2], 0), "Q0 |det| from sigmas": (12, 0),
    "Q0 sigma of 30-degree turn": ([1, 1], 4), "Q0 trace, det of [[4,1],[1,4]]": ([8, 15], 4),
    "E0.3 turn angles V, U (deg)": ([45, 90], 4),
    "Q0 A^T A for [[2,4],[1,3]]": ([[5, 11], [11, 25]], 0),
    # §1
    "E1.1 AtA": ([[25, -15], [-15, 25]], 0), "E1.1 eig AtA": ([40, 10], 0), "E1.1 sigma": ([6.3246, 3.1623], 4),
    "E1.1 U*sqrt5": ([[1, 2], [2, -1]], 4), "E1.1 det A": (-20, 4), "E1.1 sigma1*sigma2": (20, 4),
    "E1.1 ||A||_F^2": (50, 4), "E1.1 sum sigma^2": (50, 4),
    "E1.2 AtA": ([[29, 8], [8, 41]], 0), "E1.2 eig AtA": ([45, 25], 4), "E1.2 char poly": ([1, -70, 1125], 4),
    "E1.2 sigma": ([6.7082, 5], 4), "E1.2 A v1*sqrt5": ([-5, -10, 10], 4), "E1.2 A v2*sqrt5": ([10, 0, 5], 4),
    "E1.2 u1*3": ([-1, -2, 2], 4), "E1.2 u2*sqrt5": ([2, 0, 1], 4), "E1.2 u3*3sqrt5": ([-2, 5, 4], 4),
    "E1.2 A^T u3*3sqrt5": ([0, 0], 4), "E1.2 eig AAt": ([45, 25, 0], 4),
    "E1.3 AAt": ([[18, 6], [6, 13]], 0), "E1.3 eig AAt": ([22, 9], 4), "E1.3 sigma": ([4.6904, 3], 4),
    "E1.3 v1*sqrt286": ([13, 9, 6], 4), "E1.3 v2*sqrt13": ([0, 2, -3], 4), "E1.3 v3*sqrt22": ([3, -3, -2], 4),
    "E1.3 eig AtA": ([22, 9, 0], 4),
    "E1.4 eig A": ([2, -3], 4), "E1.4 sigma": ([3, 2], 4), "E1.4 U*sqrt5": ([[-1, 2], [2, 1]], 4),
    # §2
    "E2.1 a1.a2": (0, 4), "E2.1 norms": ([7, 7.2111], 4), "E2.1 AtA": ([[49, 0], [0, 52]], 0),
    "E2.1 sigma": ([7.2111, 7], 4), "E2.1 u1*sqrt13": ([3, 2, 0], 4), "E2.1 u2*7": ([2, -3, 6], 4),
    "E2.1 u3*7sqrt13": ([12, -18, -13], 4),
    "E2.2 AtA": ([[25, 0], [0, 14]], 0), "E2.2 sigma": ([5, 3.7417], 4),
    "E2.2 A^T n1": ([0, 0], 4), "E2.2 A^T n2": ([0, 0], 4), "E2.2 n1.n2": (0, 4),
    "E2.2 |n1|^2": (6, 4), "E2.2 |n2|^2": (525, 4),
    "E2.3 u3 GS": ([0.5372, -0.5638, 0.1968, -0.5957], 4), "E2.3 u4 GS": ([0, 0.5970, -0.3980, -0.6965], 4),
    "E2.3 GS residual norm e1": (0.5372, 4),
    # §3
    "E3.1 sigma": ([5.7465, 0.1334], 4), "E3.1 cond": (43.08, 2), "E3.1 cond AtA": (1856.1, 1),
    "E3.1 beta=0.1 sigma tilde": ([5.7474, 0.1667], 4), "E3.1 beta=0.1 cond": (34.48, 2),
    "E3.1 beta=0.3 sigma tilde": ([5.7543, 0.3283], 4), "E3.1 beta=0.3 cond": (17.53, 2),
    "E3.1 beta=1.0 sigma tilde": ([5.8329, 1.0089], 4), "E3.1 beta=1.0 cond": (5.78, 2),
    "E3.2 sigma tilde": ([7, 4.3589], 4), "E3.2 svd check": ([7, 4.3589], 4),
    "E3.2 uhat1*7sqrt2": ([4, 8, 3, -3], 4), "E3.2 uhat2*sqrt38": ([4, -2, 3, 3], 4),
    "E3.3 v1": ([0.7013, 0.7129], 4), "E3.3 v2": ([0.7129, -0.7013], 4), "E3.3 u^T b": ([8.0871, 0.0937], 4),
    "E3.3 coeffs ls": ([1.4073, 0.7024], 4), "E3.3 x_ls": ([1.4877, 0.5106], 4),
    "E3.3 beta=0.3 phi": ([0.9973, 0.1651], 4), "E3.3 beta=0.3 coeffs": ([1.4035, 0.1159], 4),
    "E3.3 beta=0.3 x": ([1.0669, 0.9192], 4),
    "E3.3 beta=1.0 phi": ([0.9706, 0.0175], 4), "E3.3 beta=1.0 coeffs": ([1.3659, 0.0123], 4),
    "E3.3 beta=1.0 x": ([0.9667, 0.9651], 4),
    "E3.4 amp 1/sigma": ([0.1740, 7.4972], 4), "E3.4 amp beta=0.3": ([0.1735, 1.2374], 4),
    "E3.4 |dx| ls": (0.0750, 4), "E3.4 |dx| beta=0.3": (0.0124, 4), "E3.4 bound 1/(2beta)": (1.6667, 4),
    "E3.4 ratio": (7.5, 1),
    # §4
    "E4.1 sigma": ([12.1165, 5.7525, 0.3153], 4), "E4.1 ||A||_F^2": (180, 4),
    "E4.1 u1": ([0.7425, 0.3966, 0.5398], 4), "E4.1 v1": ([0.6490, 0.4839, 0.4491, 0.3781], 4),
    "E4.1 A1 (2dp)": ([[5.84, 4.35, 4.04, 3.40], [3.12, 2.33, 2.16, 1.82], [4.24, 3.16, 2.94, 2.47]], 2),
    "E4.1 A2 (2dp)": ([[6.98, 2.90, 5.03, 2.12], [4.03, 1.17, 2.95, 0.80], [2.00, 6.02, 0.99, 4.98]], 2),
    "E4.1 max|A-A2|": (0.2025, 4),
    "E4.2 k=0 err2": (12.1165, 4), "E4.2 k=0 errF": (13.4164, 4), "E4.2 k=0 energy": (0, 4),
    "E4.2 k=1 err2": (5.7525, 4), "E4.2 k=1 errF": (5.7611, 4), "E4.2 k=1 energy": (0.8156, 4),
    "E4.2 k=2 err2": (0.3153, 4), "E4.2 k=2 errF": (0.3153, 4), "E4.2 k=2 energy": (0.9994, 4),
    "E4.2 k=3 err2": (0, 4), "E4.2 k=3 errF": (0, 4), "E4.2 k=3 energy": (1, 4),
    "E4.3 row-direction errF": (6.4130, 4), "E4.3 col-direction errF": (6.7082, 4), "E4.3 EY errF k=1": (5.7611, 4),
    "E4.4 ||A||_F^2": (2974.25, 2), "E4.4 full storage": (19200, 0),
    "E4.4 k=1 relF": (0.3993, 4), "E4.4 k=1 rel2": (0.40, 2), "E4.4 k=1 storage": (281, 0), "E4.4 k=1 storage %": (1.46, 2),
    "E4.4 k=2 relF": (0.1580, 4), "E4.4 k=2 rel2": (0.16, 2), "E4.4 k=2 storage": (562, 0), "E4.4 k=2 storage %": (2.93, 2),
    "E4.4 k=3 relF": (0.0587, 4), "E4.4 k=3 rel2": (0.06, 2), "E4.4 k=3 storage": (843, 0), "E4.4 k=3 storage %": (4.39, 2),
    # quizzes
    "Q1 sigma [[0,2],[-3,0]]": ([3, 2], 4), "Q1 sqrt6": (2.4495, 4), "Q1 eig of that A (imag)": ([2.4495, 2.4495], 4),
    "Q1 rank from eig 16,9,0": (2, 0), "Q1 F2 from 5,3,1": (35, 4), "Q1 s1s2 [[2,1],[1,3]]": (5, 4),
    "Q1 completion 6x4": (2, 0), "Q1 sym 5,-7": (7, 4),
    "Q2 sigma cols (0,3,4),(2,0,0)": ([5, 2], 4), "Q2 completion 5x2": (3, 0), "Q2 single col": (7, 4),
    "Q2 zero col sigma": ([5, 0], 4), "Q2 E2.1 sigma1": (7.2111, 4),
    "Q3 sigma tilde 4,3": (5, 4), "Q3 cond 6,0 beta 2.5": (2.6, 4), "Q3 sigma tilde 6": (6.5, 4),
    "Q3 # equal beta (3x5 rank 3)": (2, 0), "Q3 phi sigma=beta": (0.5, 4), "Q3 ceiling beta .25": (2, 4),
    "Q3 amp 3,4": (0.12, 4), "Q3 1/3": (0.333, 3), "Q3 cond AtA": (1856, 0),
    "Q4 err2 k=1 (9,4,2,1)": (4, 4), "Q4 errF k=2": (2.2361, 4), "Q4 storage 50x40 k=2": (182, 0),
    "Q4 full 50x40": (2000, 0), "Q4 energy 4,3": (0.64, 4), "Q4 rank A3": (3, 0), "Q4 E4.1 rel err2": (0.4748, 4),
    "Q4 diag(2,-6) A1": ([[0, 0], [0, -6]], 4), "Q4 diag errF": (2, 4),
    "R sigma [[3,4],[0,0]]": ([5, 0], 4), "R # zero sigma 3x5 rank2": (1, 0),
    "R sigma (8,1,-4),(3,4,7)": ([9, 8.6023], 4), "R dot": (0, 4),
    "R sigma tilde": ([8.0399, 1], 4), "R cond tilde": (8.0399, 4), "R cond A": (13.33, 2), "R phi 2,1": (0.8, 4), "R squares": ([0.36, 0.64], 4), "Q3 beta^2": (6.25, 4),
    "E4.2 energy %": ([81.56, 99.94], 2),
    "R err2 k=1 (10,6,3,1)": (6, 4), "R errF k=2": (3.1623, 4), "R energy tie": (0.5, 4), "R sigma3 orthogonal": (1, 4),
    # practice
    "PP1 AtA": ([[4, 6], [6, 13]], 0), "PP1 eig": ([16, 1], 4), "PP1 U*sqrt5": ([[2, 1], [1, -2]], 4), "PP1 det": (4, 4),
    "PP2 u3*3sqrt5": ([-4, 2, 5], 4),
    "PP5 dot": (0, 4), "PP5 sigma": ([3, 2.2361], 4), "PP5 u3*3sqrt5": ([4, -5, -2], 4),
    "PP6 sq": ([4.25, 0.26], 4), "PP6 sigma tilde": ([2.0616, 0.5099], 4), "PP6 cond before": (20, 4),
    "PP6 cond after": (4.0430, 4),
    "PP8 sigma": ([4, 2], 4), "PP8 A1": ([[2, 2], [2, 2]], 4), "PP8 err2": (2, 4), "PP8 errF": (2, 4),
    "PP9 F2": (173.25, 2), "PP9 k=1 tail": (29.25, 2), "PP9 k=2 tail": (4.25, 2),
    "PP9 k=1 relF": (0.4109, 4), "PP9 k=1 storage": (51, 0), "PP9 k=2 relF": (0.1566, 4), "PP9 k=2 storage": (102, 0),
    "PP9 full": (600, 0),
}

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
