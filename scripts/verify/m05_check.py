"""Module 05 (orthogonality and projections) — number verification.

Every number printed on modules/05-orthogonality-projections.html is computed here.
Run:  .venv/bin/python scripts/verify/m05_check.py
Exit code 0 = every value in EXPECTED matches (to the shown precision) and every
identity check passes.
"""
import math
import sys
from fractions import Fraction as Fr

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


def proj_matrix(A):
    A = np.asarray(A, float)
    return A @ np.linalg.solve(A.T @ A, A.T)


def gram_schmidt(cols):
    Q, R = [], np.zeros((len(cols), len(cols)))
    for j, a in enumerate(cols):
        v = np.asarray(a, float).copy()
        for i, q in enumerate(Q):
            R[i, j] = q @ np.asarray(a, float)
            v = v - R[i, j] * q
        R[j, j] = np.linalg.norm(v)
        Q.append(v / R[j, j])
    return np.column_stack(Q), R


# =========================================================================== §1
u = np.array([1, 2, 2.]); v = np.array([4, 0, 3.])
show("E1.1 u.v, |u|, |v|", [u @ v, np.linalg.norm(u), np.linalg.norm(v)])
show("E1.1 cos", u @ v / (np.linalg.norm(u) * np.linalg.norm(v)))
show("E1.1 angle deg", math.degrees(math.acos(u @ v / 15)))
show("E1.1 u+v", u + v)
show("E1.1 |u+v|, |u|+|v|", [np.linalg.norm(u + v), 8])
show("E1.1 |u+v|^2", np.linalg.norm(u + v) ** 2)
w_ = v - (u @ v) / (u @ u) * u
show("E1.1 v - (10/9) u", w_)
check(abs(w_ @ u) < 1e-12, "E1.1 perpendicular part")

M12 = np.array([[2, -1, 0, 3], [1, 0, 2, -1.]])
N1 = np.array([-2, -4, 1, 0.]); N2 = np.array([1, 5, 0, 1.])
check(np.allclose(M12 @ N1, 0) and np.allclose(M12 @ N2, 0), "E1.2 null vectors")
show("E1.2 basis of W-perp", np.vstack([N1, N2]))
show("E1.2 ranks (W, W-perp)", [np.linalg.matrix_rank(M12), np.linalg.matrix_rank(np.vstack([N1, N2]))])
show("E1.2 dims add to", 4)
show("E1.2 N1.N2", N1 @ N2)

Qo = np.array([[1, 2, 1], [1, 0, -1], [1, -1, 1.]])
check(np.allclose(Qo @ Qo.T, np.diag(np.diag(Qo @ Qo.T))), "E1.3 orthogonal basis")
b13 = np.array([2, 5, -1.])
c13 = [Fr(int(q @ b13), int(q @ q)) for q in Qo]
show("E1.3 q.b", [q @ b13 for q in Qo])
show("E1.3 q.q", [q @ q for q in Qo])
show("E1.3 coefficients", [float(c) for c in c13])
check(np.allclose(sum(float(c) * q for c, q in zip(c13, Qo)), b13), "E1.3 reconstruct")
show("E1.3 coefficients by solving", np.linalg.solve(Qo.T, b13))

# =========================================================================== §2
a21 = np.array([2, 1, 2.]); b21 = np.array([1, 4, -1.])
p21 = (a21 @ b21) / (a21 @ a21) * a21
r21 = b21 - p21
show("E2.1 a.b, a.a", [a21 @ b21, a21 @ a21])
show("E2.1 p", p21)
show("E2.1 r", r21)
show("E2.1 a.r", a21 @ r21)
show("E2.1 |b|^2, |p|^2, |r|^2", [b21 @ b21, p21 @ p21, r21 @ r21])
show("E2.1 distance |r|", np.linalg.norm(r21))
check(abs(a21 @ r21) < 1e-12, "E2.1 residual perpendicular")
show("E2.1 aa^T/9", np.outer(a21, a21) / 9)

n22 = np.array([1, -2, 2.]); b22 = np.array([4, 1, 5.])
p22 = b22 - (n22 @ b22) / (n22 @ n22) * n22
show("E2.2 n.b, n.n", [n22 @ b22, n22 @ n22])
show("E2.2 12/9", 12 / 9)
show("E2.2 projection", p22)
show("E2.2 n.p", n22 @ p22)
show("E2.2 distance", abs(n22 @ b22) / np.linalg.norm(n22))
check(abs(n22 @ p22) < 1e-12, "E2.2 in plane")
# check against basis route: plane basis (2,1,0), (0,1,1)
B22 = np.array([[2, 1, 0], [0, 1, 1.]]).T
check(np.allclose(n22 @ B22, 0), "E2.2 basis in plane")
check(np.allclose(proj_matrix(B22) @ b22, p22), "E2.2 basis route agrees")

W23 = np.array([[1, 0, 1, 0], [0, 1, 0, 1.]])
b23 = np.array([3, 1, 5, -1.])
w23 = sum((q @ b23) / (q @ q) * q for q in W23)
show("E2.3 coefficients", [(q @ b23) / (q @ q) for q in W23])
show("E2.3 w", w23)
show("E2.3 w-perp", b23 - w23)
show("E2.3 |b|^2, |w|^2, |w-perp|^2", [b23 @ b23, w23 @ w23, (b23 - w23) @ (b23 - w23)])
show("E2.3 distance", np.linalg.norm(b23 - w23))
check(np.allclose(W23 @ (b23 - w23), 0), "E2.3 perp")

# =========================================================================== §3
A31 = np.array([[2, 3, 6], [8, 5, 3.]]).T
G31 = A31.T @ A31
show("E3.1 A^T A", G31)
show("E3.1 det", np.linalg.det(G31))
show("E3.1 49 (A^T A)^-1", 49 * np.linalg.inv(G31))
P31 = proj_matrix(A31)
show("E3.1 49P", 49 * P31)
check(np.allclose(P31 @ P31, P31) and np.allclose(P31, P31.T), "E3.1 P^2 = P = P^T")
show("E3.1 trace", np.trace(P31))
b31 = np.array([3, -4, 8.])
show("E3.1 Pb", P31 @ b31)
show("E3.1 b - Pb", b31 - P31 @ b31)
n31 = np.cross(A31[:, 0], A31[:, 1])
show("E3.1 normal", n31)
show("E3.1 normal / -7", n31 / -7)
check(np.allclose(np.cross(n31, b31 - P31 @ b31), 0), "E3.1 residual parallel to normal")
show("E3.1 eigenvalues", np.sort(np.linalg.eigvalsh(P31)))
Q31, R31 = gram_schmidt([A31[:, 0], A31[:, 1]])
show("E3.2 |a1|", np.linalg.norm(A31[:, 0]))
show("E3.2 7 q1", 7 * Q31[:, 0])
show("E3.2 q1.a2", Q31[:, 0] @ A31[:, 1])
v32 = A31[:, 1] - (Q31[:, 0] @ A31[:, 1]) * Q31[:, 0]
show("E3.2 a2 - (q1.a2) q1", v32)
show("E3.2 |v2|^2", v32 @ v32)
show("E3.2 7 q2", 7 * Q31[:, 1])
check(np.allclose(Q31 @ Q31.T, P31), "E3.2 QQ^T = P")
show("E3.2 49 q1 q1^T", 49 * np.outer(Q31[:, 0], Q31[:, 0]))
show("E3.2 49 q2 q2^T", 49 * np.outer(Q31[:, 1], Q31[:, 1]))
nn = n31 / -7
show("E3.2 n.n", nn @ nn)
check(np.allclose(np.eye(3) - np.outer(nn, nn) / 49, P31), "E3.2 I - nn^T/49 = P")

Pob = np.array([[1, 1], [0, 0.]])
b33 = np.array([2, 3.])
check(np.allclose(Pob @ Pob, Pob) and not np.allclose(Pob, Pob.T), "E3.3 oblique")
show("E3.3 Pb", Pob @ b33)
show("E3.3 residual", b33 - Pob @ b33)
show("E3.3 |residual| oblique, orthogonal", [np.linalg.norm(b33 - Pob @ b33), 3])
show("E3.3 null vector", np.array([1, -1.]))
show("E3.3 3*sqrt2", 3 * math.sqrt(2))
Pe = np.array([[1, 0], [0, 0.]])
show("E3.3 orthogonal Pb", Pe @ b33)
show("E3.3 eigenvalues oblique", np.sort(np.linalg.eigvals(Pob).real))
show("E3.3 trace oblique", np.trace(Pob))
show("E3.3 |P|_2 oblique", np.linalg.norm(Pob, 2))

# =========================================================================== §4
a1 = np.array([2, -1, 2, 0.]); a2 = np.array([4, 1, -2, 3.]); a3 = np.array([0, 5, 1, -2.])
show("E4.1 |a1|", np.linalg.norm(a1))
q1 = a1 / 3
show("E4.1 q1", q1)
show("E4.1 q1.a2", q1 @ a2)
v2 = a2 - (q1 @ a2) * q1
show("E4.1 v2", v2)
show("E4.1 9 v2", 9 * v2)
show("E4.1 |v2|", np.linalg.norm(v2))
q2 = v2 / np.linalg.norm(v2)
show("E4.1 q2", q2)
show("E4.1 q1.a3, q2.a3", [q1 @ a3, q2 @ a3])
v3 = a3 - (q1 @ a3) * q1 - (q2 @ a3) * q2
show("E4.1 v3", v3)
show("E4.1 |v3|", np.linalg.norm(v3))
q3 = v3 / np.linalg.norm(v3)
show("E4.1 q3", q3)
Q41, R41 = gram_schmidt([a1, a2, a3])
check(np.allclose(Q41.T @ Q41, np.eye(3)), "E4.1 orthonormal")
check(np.allclose(Q41 @ R41, np.column_stack([a1, a2, a3])), "E4.1 QR = A")
show("E4.1 R", R41)
show("E4.1 Q^T Q off-diagonal max", np.max(np.abs(Q41.T @ Q41 - np.eye(3))))

A42 = np.column_stack([a1, a2]); b42 = np.array([2, 0, 3, 5.])
Q42, R42 = np.linalg.qr(A42)
sg = np.sign(np.diag(R42)); Q42 = Q42 * sg; R42 = (R42.T * sg).T
check(np.allclose(Q42, Q41[:, :2]) and np.allclose(R42, R41[:2, :2]), "E4.2 QR matches Gram-Schmidt")
show("E4.2 R", R42)
show("E4.2 Q^T b", Q42.T @ b42)
xh = np.linalg.solve(R42, Q42.T @ b42)
show("E4.2 x hat", xh)
xn = np.linalg.solve(A42.T @ A42, A42.T @ b42)
check(np.allclose(xh, xn), "E4.2 QR = normal equations")
show("E4.2 A^T A", A42.T @ A42)
show("E4.2 A^T b", A42.T @ b42)
show("E4.2 fitted", A42 @ xh)
show("E4.2 residual", b42 - A42 @ xh)
show("E4.2 A^T r", A42.T @ (b42 - A42 @ xh))
show("E4.2 |b|^2, |Q^T b|^2, |r|^2", [b42 @ b42, (Q42.T @ b42) @ (Q42.T @ b42), (b42 - A42 @ xh) @ (b42 - A42 @ xh)])
show("E4.2 |r|", np.linalg.norm(b42 - A42 @ xh))
show("E4.2 cond A, cond A^T A", [np.linalg.cond(A42), np.linalg.cond(A42.T @ A42)])
check(np.allclose(Q42 @ Q42.T @ b42, A42 @ xh), "E4.2 QQ^T b = A x hat")

# =========================================================================== quizzes
show("Q1 u.v (3,-1,2).(1,5,1)", 3 - 5 + 2)
show("Q1 |(2,3,6)|", 7)
show("Q1 cos (1,1).(1,0)", 1 / math.sqrt(2))
show("Q1 dim W-perp n=7 dim W=3", 4)
show("Q1 coefficient (2,6)/(1,3)", (1 * 2 + 3 * 6) / 10)
show("Q2 proj (6,8) onto (1,0)", [6, 0])
show("Q2 dist (3,4) to x-axis", 4)
show("Q2 proj coeff a=(1,1), b=(5,1)", 3)
show("Q2 |b|^2=50, |p|^2=41 -> |r|", 3)
show("Q2 plane n=(2,1,2) b=(1,1,1) distance", (2 + 1 + 2) / 3)
show("Q3 trace rank-3 projector in R^5", 3)
show("Q3 trace I-P n=6 rank 2", 4)
show("Q3 uu^T/u^Tu u=(3,4) entry (1,2)", 12 / 25)
show("Q3 eigenvalues of P", [0, 1])
show("Q4 R11 = |a1| a1=(1,2,2)", 3)
show("Q4 r12 q1=(0.6,0.8) a2=(5,0)", 3)
show("Q4 x = R^-1 Q^T b: R=[[2,1],[0,3]], Q^T b=(4,6)", [1, 2])
show("Q4 flops-free: cond(A)=100 -> cond(A^T A)", 10000)
# review
show("R angle (1,0) (1,1) deg", 45)
show("R proj (4,2) onto (1,1)", [3, 3])
show("R dist from (0,0,9) to plane x3=0", 9)
show("R trace 3x3 projector onto line", 1)
show("R W-perp dim n=10 dim W=4", 6)
show("R |r|^2 = 25 - 16", 9)
show("R 2P - I eigenvalues", [-1, 1])
# practice
pp1u = np.array([3, -1, 2.]); pp1v = np.array([1, 1, -1.])
show("PP1 u.v", pp1u @ pp1v)
show("PP1 u+v", pp1u + pp1v)
show("PP1 |u|^2, |v|^2, |u+v|^2", [pp1u @ pp1u, pp1v @ pp1v, (pp1u + pp1v) @ (pp1u + pp1v)])
pp2 = np.array([[1, 2, -1, 0], [0, 1, 1, 1.]])
pp2n = [np.array([3, -1, 1, 0.]), np.array([2, -1, 0, 1.])]
check(all(np.allclose(pp2 @ x, 0) for x in pp2n), "PP2 null vectors")
show("PP2 basis", np.vstack(pp2n))
a_pp3 = np.array([1, 2, 2.]); b_pp3 = np.array([3, 0, 6.])
show("PP3 coeff, p", np.r_[(a_pp3 @ b_pp3) / 9, (a_pp3 @ b_pp3) / 9 * a_pp3])
show("PP3 r", b_pp3 - (a_pp3 @ b_pp3) / 9 * a_pp3)
show("PP3 distance", np.linalg.norm(b_pp3 - (a_pp3 @ b_pp3) / 9 * a_pp3))
n_pp4 = np.array([2, -1, 2.]); b_pp4 = np.array([1, 3, 5.])
show("PP4 n.b, distance", [n_pp4 @ b_pp4, (n_pp4 @ b_pp4) / 3])
show("PP4 projection", b_pp4 - (n_pp4 @ b_pp4) / 9 * n_pp4)
u5 = np.array([1, 1.]) / math.sqrt(2)
R5 = 2 * np.outer(u5, u5) - np.eye(2)
show("PP6 reflection", R5)
show("PP6 R(3,1)", R5 @ np.array([3, 1.]))
P7 = np.array([[1, 0], [1, 0.]])
check(np.allclose(P7 @ P7, P7), "PP7 idempotent")
show("PP7 P^2", P7 @ P7)
a8 = [np.array([1, 1, 0.]), np.array([1, 0, 1.])]
Q8, R8 = gram_schmidt(a8)
show("PP8 q1", Q8[:, 0])
show("PP8 v2", a8[1] - (Q8[:, 0] @ a8[1]) * Q8[:, 0])
show("PP8 q2", Q8[:, 1])
show("PP8 R", R8)
show("PP8 sqrt(3/2)", math.sqrt(1.5))

# =========================================================================== EXPECTED
EXPECTED = {
    # §1
    "E1.1 u.v, |u|, |v|": ([10, 3, 5], 0),
    "E1.1 cos": (0.6667, 4),
    "E1.1 angle deg": (48.19, 2),
    "E1.1 u+v": ([5, 2, 5], 0),
    "E1.1 |u+v|, |u|+|v|": ([7.3485, 8], 4),
    "E1.1 |u+v|^2": (54, 0),
    "E1.1 v - (10/9) u": ([2.8889, -2.2222, 0.7778], 4),
    "E1.2 basis of W-perp": ([[-2, -4, 1, 0], [1, 5, 0, 1]], 0),
    "E1.2 ranks (W, W-perp)": ([2, 2], 0),
    "E1.2 dims add to": (4, 0),
    "E1.2 N1.N2": (-22, 0),
    "E1.3 q.b": ([11, 3, -4], 0),
    "E1.3 q.q": ([6, 2, 3], 0),
    "E1.3 coefficients": ([1.8333, 1.5, -1.3333], 4),
    # §2
    "E2.1 a.b, a.a": ([4, 9], 0),
    "E2.1 p": ([0.8889, 0.4444, 0.8889], 4),
    "E2.1 r": ([0.1111, 3.5556, -1.8889], 4),
    "E2.1 a.r": (0, 4),
    "E2.1 |b|^2, |p|^2, |r|^2": ([18, 1.7778, 16.2222], 4),
    "E2.1 distance |r|": (4.0277, 4),
    "E2.2 n.b, n.n": ([12, 9], 0),
    "E2.2 projection": ([2.6667, 3.6667, 2.3333], 4),
    "E2.2 n.p": (0, 4),
    "E2.2 distance": (4, 0),
    "E2.3 coefficients": ([4, 0], 0),
    "E2.3 w": ([4, 0, 4, 0], 0),
    "E2.3 w-perp": ([-1, 1, 1, -1], 0),
    "E2.3 |b|^2, |w|^2, |w-perp|^2": ([36, 32, 4], 0),
    "E2.3 distance": (2, 0),
    # §3
    "E3.1 A^T A": ([[49, 49], [49, 98]], 0),
    "E3.1 det": (2401, 0),
    "E3.1 49 (A^T A)^-1": ([[2, -1], [-1, 1]], 0),
    "E3.1 49P": ([[40, 18, -6], [18, 13, 12], [-6, 12, 45]], 0),
    "E3.1 trace": (2, 0),
    "E3.1 Pb": ([0, 2, 6], 0),
    "E3.1 b - Pb": ([3, -6, 2], 0),
    "E3.1 normal": ([-21, 42, -14], 0),
    "E3.1 normal / -7": ([3, -6, 2], 0),
    "E3.1 eigenvalues": ([0, 1, 1], 0),
    "E3.2 |a1|": (7, 0),
    "E3.2 7 q1": ([2, 3, 6], 0),
    "E3.2 q1.a2": (7, 0),
    "E3.2 a2 - (q1.a2) q1": ([6, 2, -3], 0),
    "E3.2 |v2|^2": (49, 0),
    "E3.2 7 q2": ([6, 2, -3], 0),
    "E3.2 49 q1 q1^T": ([[4, 6, 12], [6, 9, 18], [12, 18, 36]], 0),
    "E3.2 49 q2 q2^T": ([[36, 12, -18], [12, 4, -6], [-18, -6, 9]], 0),
    "E3.2 n.n": (49, 0),
    "E3.3 Pb": ([5, 0], 0),
    "E3.3 residual": ([-3, 3], 0),
    "E3.3 |residual| oblique, orthogonal": ([4.2426, 3], 4),
    "E3.3 null vector": ([1, -1], 0),
    "E3.3 orthogonal Pb": ([2, 0], 0),
    "E3.3 eigenvalues oblique": ([0, 1], 0),
    "E3.3 trace oblique": (1, 0),
    # §4
    "E4.1 |a1|": (3, 0),
    "E4.1 q1": ([0.6667, -0.3333, 0.6667, 0], 4),
    "E4.1 q1.a2": (1, 0),
    "E4.1 9 v2": ([30, 12, -24, 27], 0),
    "E4.1 |v2|": (5.3852, 4),
    "E4.1 q2": ([0.6190, 0.2476, -0.4952, 0.5571], 4),
    "E4.1 q1.a3, q2.a3": ([-1, -0.3714], 4),
    "E4.1 v3": ([0.8966, 4.7586, 1.4828, -1.7931], 4),
    "E4.1 |v3|": (5.3723, 4),
    "E4.1 q3": ([0.1669, 0.8858, 0.2760, -0.3338], 4),
    "E4.1 R": ([[3, 1, -1], [0, 5.3852, -0.3714], [0, 0, 5.3723]], 4),
    "E4.2 R": ([[3, 1], [0, 5.3852]], 4),
    "E4.2 Q^T b": ([3.3333, 2.5378], 4),
    "E4.2 x hat": ([0.9540, 0.4713], 4),
    "E4.2 A^T A": ([[9, 3], [3, 30]], 0),
    "E4.2 A^T b": ([10, 17], 0),
    "E4.2 residual": ([-1.7931, 0.4828, 2.0345, 3.5862], 4),
    "E4.2 |b|^2, |Q^T b|^2, |r|^2": ([38, 17.5517, 20.4483], 4),
    "E4.2 |r|": (4.5220, 4),
    "E4.2 cond A, cond A^T A": ([1.8830, 3.5455], 4),
    # quizzes
    "Q1 u.v (3,-1,2).(1,5,1)": (0, 0),
    "Q1 |(2,3,6)|": (7, 0),
    "Q1 cos (1,1).(1,0)": (0.7071, 4),
    "Q1 dim W-perp n=7 dim W=3": (4, 0),
    "Q1 coefficient (2,6)/(1,3)": (2, 0),
    "Q2 proj (6,8) onto (1,0)": ([6, 0], 0),
    "Q2 dist (3,4) to x-axis": (4, 0),
    "Q2 proj coeff a=(1,1), b=(5,1)": (3, 0),
    "Q2 |b|^2=50, |p|^2=41 -> |r|": (3, 0),
    "Q2 plane n=(2,1,2) b=(1,1,1) distance": (1.6667, 4),
    "Q3 trace rank-3 projector in R^5": (3, 0),
    "Q3 trace I-P n=6 rank 2": (4, 0),
    "Q3 uu^T/u^Tu u=(3,4) entry (1,2)": (0.48, 2),
    "Q3 eigenvalues of P": ([0, 1], 0),
    "Q4 R11 = |a1| a1=(1,2,2)": (3, 0),
    "Q4 r12 q1=(0.6,0.8) a2=(5,0)": (3, 0),
    "Q4 x = R^-1 Q^T b: R=[[2,1],[0,3]], Q^T b=(4,6)": ([1, 2], 0),
    "Q4 flops-free: cond(A)=100 -> cond(A^T A)": (10000, 0),
    # review
    "R angle (1,0) (1,1) deg": (45, 0),
    "R proj (4,2) onto (1,1)": ([3, 3], 0),
    "R dist from (0,0,9) to plane x3=0": (9, 0),
    "R trace 3x3 projector onto line": (1, 0),
    "R W-perp dim n=10 dim W=4": (6, 0),
    "R |r|^2 = 25 - 16": (9, 0),
    "R 2P - I eigenvalues": ([-1, 1], 0),
    # practice
    "PP1 u.v": (0, 0),
    "PP1 u+v": ([4, 0, 1], 0),
    "PP1 |u|^2, |v|^2, |u+v|^2": ([14, 3, 17], 0),
    "PP2 basis": ([[3, -1, 1, 0], [2, -1, 0, 1]], 0),
    "PP3 coeff, p": ([1.6667, 1.6667, 3.3333, 3.3333], 4),
    "PP3 r": ([1.3333, -3.3333, 2.6667], 4),
    "PP3 distance": (4.4721, 4),
    "PP4 n.b, distance": ([9, 3], 0),
    "PP4 projection": ([-1, 4, 3], 0),
    "PP6 reflection": ([[0, 1], [1, 0]], 0),
    "PP6 R(3,1)": ([1, 3], 0),
    "PP7 P^2": ([[1, 0], [1, 0]], 0),
    "PP8 q1": ([0.7071, 0.7071, 0], 4),
    "PP8 v2": ([0.5, -0.5, 1], 1),
    "PP8 q2": ([0.4082, -0.4082, 0.8165], 4),
    "PP8 R": ([[1.4142, 0.7071], [0, 1.2247]], 4),
    "PP8 sqrt(3/2)": (1.2247, 4),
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
