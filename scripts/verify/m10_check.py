"""Module 10 (SVD applications) — number verification.

Every number printed on modules/10-svd-applications.html is computed here.
Run:  .venv/bin/python scripts/verify/m10_check.py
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
    print(f"{key:36s} {np.array2string(np.asarray(val, dtype=float), precision=6) if np.ndim(val) else f'{float(val):.6g}'}")


def check(cond, msg):
    if not cond:
        FAILS.append(msg)
        print("  CHECK FAILED:", msg)


def svd_pos(A):
    """SVD with each u_i chosen so its entries sum to >= 0 (v_i flipped with it)."""
    U, s, Vt = np.linalg.svd(A)
    V = Vt.T.copy()
    for i in range(min(A.shape)):
        if U[:, i].sum() < 0:
            U[:, i] *= -1
            V[:, i] *= -1
    return U, s, V


def rot(th):
    c, s = np.cos(th), np.sin(th)
    return np.array([[c, -s], [s, c]])


def procrustes(X, Y, rotation_only=True):
    xb, yb = X.mean(1, keepdims=True), Y.mean(1, keepdims=True)
    Xc, Yc = X - xb, Y - yb
    M = Yc @ Xc.T
    U, s, Vt = np.linalg.svd(M)
    d = np.linalg.det(U @ Vt)
    D = np.eye(len(s))
    if rotation_only and d < 0:
        D[-1, -1] = -1
    Q = U @ D @ Vt
    t = yb - Q @ xb
    res = np.sum((Y - (Q @ X + t)) ** 2)
    return dict(xb=xb.ravel(), yb=yb.ravel(), Xc=Xc, Yc=Yc, M=M, s=s, detUV=d, Q=Q, t=t.ravel(),
                res=res, nx=np.sum(Xc ** 2), ny=np.sum(Yc ** 2), trace=np.trace(Q.T @ M))


# ====================================================================== §1
print("== §1 rank-one models ==")
# E1.1 an exactly rank-one sales table
s11 = np.array([2.0, 3, 6]); q11 = np.array([1.0, 4, 2, 2])
A11 = np.outer(s11, q11)
show("E1.1 A", A11)
show("E1.1 |s|,|q|", [np.linalg.norm(s11), np.linalg.norm(q11)])
U, s, V = svd_pos(A11)
show("E1.1 sigma", s)
show("E1.1 u1*7", U[:, 0] * 7); show("E1.1 v1*5", V[:, 0] * 5)
show("E1.1 ||A||_F^2", np.sum(A11 ** 2))
check(np.allclose(s[0] * np.outer(U[:, 0], V[:, 0]), A11), "E1.1 rank one")
check(np.allclose(np.outer(10 * s11, q11 / 10), A11), "E1.1 rescaling")

# E1.2 a nearly rank-one sales table (4 stores x 5 products)
A12 = np.array([[12, 7, 18, 3, 9], [20, 10, 29, 6, 15], [8, 4, 13, 2, 6], [16, 8, 24, 4, 11.]])
U, s12, V = svd_pos(A12)
show("E1.2 sigma", s12)
show("E1.2 ||A||_F^2", np.sum(A12 ** 2))
show("E1.2 share", s12[0] ** 2 / np.sum(s12 ** 2))
show("E1.2 share %", 100 * s12[0] ** 2 / np.sum(s12 ** 2))
u1, v1 = U[:, 0], V[:, 0]
show("E1.2 u1", u1); show("E1.2 v1", v1)
show("E1.2 sum v1", v1.sum())
qsh = v1 / v1.sum(); ssh = s12[0] * v1.sum() * u1
show("E1.2 q (shares)", qsh); show("E1.2 s (totals)", ssh)
show("E1.2 row totals", A12.sum(1))
show("E1.2 sigma1*u1", s12[0] * u1)
A1 = s12[0] * np.outer(u1, v1); R12 = A12 - A1
check(np.allclose(np.outer(ssh, qsh), A1), "E1.2 shares give same model")
show("E1.2 A1", A1); show("E1.2 R", R12)
show("E1.2 max|R|", np.abs(R12).max())
show("E1.2 ||R||_F", np.linalg.norm(R12))
show("E1.2 sqrt tail", np.sqrt(np.sum(s12[1:] ** 2)))
check(abs(np.sum(A1 * R12)) < 1e-9, "E1.2 residual orthogonal to model")

# E1.3 the same table with one unusual entry (store 3, product 2)
A13 = A12.copy(); A13[2, 1] = 14
U, s13, V = svd_pos(A13)
show("E1.3 sigma", s13)
show("E1.3 sigma2 before, after", [s12[1], s13[1]])
show("E1.3 share %", 100 * s13[0] ** 2 / np.sum(s13 ** 2))
A1b = s13[0] * np.outer(U[:, 0], V[:, 0]); R13 = A13 - A1b
show("E1.3 R", R13)
show("E1.3 R[3,2]", R13[2, 1])
Rm = np.abs(R13.copy()); Rm[2, 1] = 0
show("E1.3 next largest |R|", Rm.max())
show("E1.3 fitted (3,2) before", A1[2, 1]); show("E1.3 fitted (3,2) after", A1b[2, 1])
show("E1.3 bump", 14 - A12[2, 1])

# E1.4 centering: temperatures (deg C) at 4 stations x 6 months
T = np.array([[8, 10, 14, 18, 16, 11], [6, 9, 13, 17, 15, 9], [0, 6, 15, 24, 18, 5], [-3, 3, 12, 21, 14, 2.]])
U, sT, V = svd_pos(T)
show("E1.4 raw sigma", sT)
show("E1.4 raw share %", 100 * sT[0] ** 2 / np.sum(sT ** 2))
show("E1.4 raw u1", U[:, 0]); show("E1.4 raw v1", V[:, 0])
mu = T.mean(0); show("E1.4 col means", mu)
Tc = T - mu; show("E1.4 centered", Tc)
Uc, sc, Vc = np.linalg.svd(Tc)
Vc = Vc.T
if Uc[3, 0] < 0:            # sign choice on the page: station D (inland) positive
    Uc[:, 0] *= -1; Vc[:, 0] *= -1
show("E1.4 cent sigma", sc)
show("E1.4 cent share %", 100 * sc[0] ** 2 / np.sum(sc ** 2))
show("E1.4 cent u1", Uc[:, 0]); show("E1.4 cent v1", Vc[:, 0])
show("E1.4 rank centered", np.linalg.matrix_rank(Tc))
check(np.allclose(Tc.sum(0), 0), "E1.4 centred columns sum to 0")

# §1 quiz
show("Q1 model (2,2) s=(1,2) q=(3,5)", 2 * 5)
show("Q1 sigma s=(3,4) q=(12,5)", np.linalg.svd(np.outer([3, 4], [12, 5]), compute_uv=False)[0])
sq = np.array([9, 3, 1.])
show("Q1 share 9,3,1", sq[0] ** 2 / np.sum(sq ** 2))
show("Q1 errF 9,3,1", np.sqrt(np.sum(sq[1:] ** 2)))
sq2 = np.array([6, 4, 2, 1.])
show("Q1 share k=2 6,4,2,1", np.sum(sq2[:2] ** 2) / np.sum(sq2 ** 2))
show("Q1 max rank centred 4x6", 3)
show("Q1 residual 20 - 4*4.5", 20 - 4 * 4.5)
show("Q1 E1.2 share 2dp", 100 * s12[0] ** 2 / np.sum(s12 ** 2))

# ====================================================================== §2
print("== §2 LSI ==")
terms = ["noodle", "pasta", "boil", "sauce", "bread", "dough", "bake", "oven"]
docs = [{"noodle": 1, "boil": 1, "sauce": 1}, {"pasta": 2, "boil": 1, "sauce": 1}, {"noodle": 2, "boil": 1},
        {"pasta": 1, "sauce": 1, "oven": 1, "bake": 1}, {"oven": 1, "bake": 1, "bread": 1},
        {"oven": 1, "bake": 1, "dough": 1}, {"bake": 1, "bread": 2, "dough": 1}]
A = np.array([[d.get(t, 0) for d in docs] for t in terms], float)
show("E2.1 A", A)
nrm = np.linalg.norm(A, axis=0)
show("E2.1 |d_j|^2", nrm ** 2); show("E2.1 |d_j|", nrm)
Ah = A / nrm
show("E2.1 1/sqrt3, 2/sqrt6, 1/sqrt6, 2/sqrt5, 1/sqrt5, 1/2",
     [1 / math.sqrt(3), 2 / math.sqrt(6), 1 / math.sqrt(6), 2 / math.sqrt(5), 1 / math.sqrt(5), 0.5])
show("E2.1 plain cos d1,d3 (raw)", A[:, 0] @ A[:, 2] / (nrm[0] * nrm[2]))
show("E2.1 plain cos d1,d2", Ah[:, 0] @ Ah[:, 1])
show("E2.1 ||Ah||_F^2", np.sum(Ah ** 2))
show("E2.1 ||A||_F^2 raw", np.sum(A ** 2))
U, sL, V = svd_pos(Ah)
show("E2.2 sigma", sL)
show("E2.2 sum sigma^2", np.sum(sL ** 2))
show("E2.2 share k=2", np.sum(sL[:2] ** 2) / np.sum(sL ** 2))
U2 = U[:, :2]
show("E2.2 U2", U2)
D2 = np.diag(sL[:2]) @ V[:, :2].T
show("E2.2 doc coords", D2)
check(np.allclose(U2.T @ Ah, D2), "E2.2 U_k^T a_j = Sigma_k V_k^T")
check(np.allclose(D2.T @ D2, (U2 @ D2).T @ (U2 @ D2)), "E2.2 Gram preserved")


def lsi(qterms, k, normalize_docs=True):
    q = np.array([1.0 if t in qterms else 0 for t in terms])
    M = Ah if normalize_docs else A
    Uk, sk, Vk = svd_pos(M)
    Uk = Uk[:, :k]
    Dk = Uk.T @ M
    qk = Uk.T @ q
    cos = (Dk.T @ qk) / (np.linalg.norm(Dk, axis=0) * np.linalg.norm(qk))
    plain = (M.T @ q) / (np.linalg.norm(M, axis=0) * np.linalg.norm(q))
    return qk, cos, plain


qk, cos2, plain = lsi(["noodle"], 2)
show("E2.3 q_k noodle", qk); show("E2.3 cos k=2", cos2); show("E2.3 plain", plain)
show("E2.3 |q_k|", np.linalg.norm(qk))
show("E2.3 |d2 coords|", np.linalg.norm(D2[:, 1]))
show("E2.3 q.d2", qk @ D2[:, 1])
for k in (1, 3, 7):
    _, c, _ = lsi(["noodle"], k)
    show(f"E2.4 cos k={k}", c)
_, c7, _ = lsi(["noodle"], 7)
ratio = c7[plain > 0] / plain[plain > 0]
show("E2.4 ratio full/plain", ratio)
check(np.allclose(ratio, ratio[0]), "E2.4 full rank is a constant multiple of plain cosine")
show("E2.4 share k=1,2,3", np.cumsum(sL[:3] ** 2) / np.sum(sL ** 2))
_, cb, pb = lsi(["bread"], 2)
show("E2.4 bread cos k=2", cb); show("E2.4 bread plain", pb)
# unnormalized comparison
sraw = np.linalg.svd(A, compute_uv=False)
show("E2.1 raw sigma", sraw)

# §2 quiz
d = np.array([2, 1, 0, 2.]); show("Q2 |d|", np.linalg.norm(d)); show("Q2 first normalized", 2 / 3)
show("Q2 cos (1,1,0),(1,0,1)", 1 / 2)
show("Q2 idf ln(8/2)", math.log(4))
show("Q2 cos (3,4),(4,3)", 24 / 25)
show("Q2 sum sigma^2 five docs", 5)
show("Q2 cos (2,0,1),(4,0,2)", 1)
show("Q2 cos (1,2,2),(2,1,-2)", (2 + 2 - 4) / 9)

# ====================================================================== §3
print("== §3 Procrustes ==")
# E3.1 exact rotation + translation
X1 = np.array([[0, 5, 5, -2], [0, 0, 5, 7.]])
R1 = np.array([[0.8, -0.6], [0.6, 0.8]]); t1 = np.array([[2], [-1.]])
Y1 = R1 @ X1 + t1
show("E3.1 Y", Y1)
r = procrustes(X1, Y1)
show("E3.1 xbar", r["xb"]); show("E3.1 ybar", r["yb"])
show("E3.1 Xc", r["Xc"]); show("E3.1 Yc", r["Yc"])
show("E3.1 M", r["M"]); show("E3.1 sigma", r["s"])
show("E3.1 Q", r["Q"]); show("E3.1 t", r["t"])
show("E3.1 |Xc|^2,|Yc|^2", [r["nx"], r["ny"]])
show("E3.1 residual", r["res"])
show("E3.1 angle deg", np.degrees(np.arctan2(r["Q"][1, 0], r["Q"][0, 0])))
M = r["M"]
show("E3.1 m11+m22, m21-m12", [M[0, 0] + M[1, 1], M[1, 0] - M[0, 1]])
show("E3.1 atan2 deg", np.degrees(np.arctan2(M[1, 0] - M[0, 1], M[0, 0] + M[1, 1])))
show("E3.1 hypot", math.hypot(M[0, 0] + M[1, 1], M[1, 0] - M[0, 1]))
show("E3.1 XcXc^T", r["Xc"] @ r["Xc"].T)
check(np.allclose(r["Q"], R1) and np.allclose(r["t"], t1.ravel()), "E3.1 recovers motion")

# E3.2 noisy data (frozen to one decimal)
X2 = np.array([[1, 4, 6, 3, -1], [0, 1, 4, 6, 3.]])
Y2 = np.array([[3.4, 6.2, 9.7, 9.6, 4.6], [4.3, 2.8, 3.2, 6.7, 7.6]])
r = procrustes(X2, Y2)
show("E3.2 xbar", r["xb"]); show("E3.2 ybar", r["yb"])
show("E3.2 M", r["M"]); show("E3.2 sigma", r["s"]); show("E3.2 sum sigma", r["s"].sum())
show("E3.2 det UV", r["detUV"])
show("E3.2 Q", r["Q"]); show("E3.2 t", r["t"])
show("E3.2 angle deg", np.degrees(np.arctan2(r["Q"][1, 0], r["Q"][0, 0])))
M = r["M"]
show("E3.2 m11+m22, m21-m12", [M[0, 0] + M[1, 1], M[1, 0] - M[0, 1]])
show("E3.2 atan2 deg", np.degrees(np.arctan2(M[1, 0] - M[0, 1], M[0, 0] + M[1, 1])))
show("E3.2 |Xc|^2,|Yc|^2", [r["nx"], r["ny"]])
show("E3.2 residual", r["res"])
show("E3.2 residual formula", r["nx"] + r["ny"] - 2 * r["s"].sum())
show("E3.2 rms", np.sqrt(r["res"] / 5))
show("E3.2 residual at theta=-50", np.sum((Y2 - (rot(np.radians(-50)) @ X2 + (r["yb"] - rot(np.radians(-50)) @ r["xb"])[:, None])) ** 2))
check(abs(r["res"] - (r["nx"] + r["ny"] - 2 * r["s"].sum())) < 1e-9, "E3.2 residual formula")

# E3.3 a mirrored target
X3 = np.array([[1, 4, 4, 0], [0, 0, 2, 3.]])
Y3 = np.array([[-1, 0], [0, 1.]]) @ X3 + np.array([[7], [1.]])
show("E3.3 Y", Y3)
ro = procrustes(X3, Y3, rotation_only=False)
rr = procrustes(X3, Y3, rotation_only=True)
show("E3.3 M", ro["M"]); show("E3.3 sigma", ro["s"]); show("E3.3 det UV", ro["detUV"])
show("E3.3 Q orth", ro["Q"]); show("E3.3 res orth", ro["res"])
show("E3.3 |Xc|^2,|Yc|^2", [ro["nx"], ro["ny"]])
show("E3.3 Q rot", rr["Q"]); show("E3.3 res rot", rr["res"])
show("E3.3 rot trace", rr["trace"])
show("E3.3 rot angle deg", np.degrees(np.arctan2(rr["Q"][1, 0], rr["Q"][0, 0])))
show("E3.3 res rot formula", rr["nx"] + rr["ny"] - 2 * (ro["s"][0] - ro["s"][1]))
show("E3.3 rms rot", np.sqrt(rr["res"] / 4))
show("E3.3 xbar,ybar", np.concatenate([ro["xb"], ro["yb"]]))
check(abs(rr["res"] - (rr["nx"] + rr["ny"] - 2 * (ro["s"][0] - ro["s"][1]))) < 1e-9, "E3.3 fixed formula")

# E3.4 three dimensions
X4 = np.array([[0, 2, 0, 0], [0, 0, 3, 0], [0, 0, 0, 1.]])
Rz = np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1.]])
Y4 = Rz @ X4 + np.array([[1], [2], [3.]])
show("E3.4 Y", Y4)
r = procrustes(X4, Y4)
show("E3.4 xbar", r["xb"]); show("E3.4 ybar", r["yb"])
show("E3.4 M", r["M"]); show("E3.4 sigma", r["s"]); show("E3.4 sum sigma", r["s"].sum())
show("E3.4 det UV", r["detUV"]); show("E3.4 Q", r["Q"]); show("E3.4 t", r["t"])
show("E3.4 |Xc|^2", r["nx"]); show("E3.4 residual", r["res"])
check(np.allclose(r["Q"], Rz), "E3.4 recovers rotation")

# §3 quiz
show("Q3 t", np.array([4, 0.]) - np.array([1, 2.]))
show("Q3 max trace diag(5,2)", 7)
show("Q3 residual 20,22,(12,8)", 20 + 22 - 2 * 20)
show("Q3 rot-only max (6,2) det -1", 6 - 2)
Mq = np.array([[3, -4], [4, 3.]])
show("Q3 angle atan2(8,6)", np.degrees(np.arctan2(Mq[1, 0] - Mq[0, 1], Mq[0, 0] + Mq[1, 1])))
show("Q3 |Qx| (3,4)", 5)
show("Q3 nearest orthogonal diag(3,-2)", [[1, 0], [0, -1]])
show("Q3 det", -1)

# ====================================================================== review
print("== review ==")
show("R s=(1,3) q=(2,2,4)", np.linalg.svd(np.outer([1, 3], [2, 2, 4]), compute_uv=False)[0])
show("R sqrt10*sqrt24", math.sqrt(10) * math.sqrt(24))
sr = np.array([8, 4, 1.])
show("R share 8,4,1", sr[0] ** 2 / np.sum(sr ** 2))
show("R cos (1,0,1,1),(0,1,1,1)", 2 / 3)
show("R normalized 9 docs", 9)
show("R Procrustes 2D M=[[2,1],[-1,2]] angle", np.degrees(np.arctan2(-1 - 1, 2 + 2)))
show("R residual 30,26,(12,10)", 30 + 26 - 2 * 22)
show("R rot-only (5,3) det -1 residual", 30 + 26 - 2 * (5 - 3))
show("R idf ln(10/1)", math.log(10))
show("R residual entry 12 - 3*3.5", 12 - 3 * 3.5)

# ====================================================================== practice
print("== practice ==")
A_pp1 = np.outer([1, 2, 2], [2, 1])
show("PP1 A", A_pp1); show("PP1 sigma1", np.linalg.svd(A_pp1, compute_uv=False)[0])
show("PP1 sqrt5*3", 3 * math.sqrt(5))
show("PP2 cos (1,2,0),(2,1,2)", 4 / (math.sqrt(5) * 3))
show("PP3 total, sigma1^2 share", [100.0, 0.81])
show("PP3 rel err", math.sqrt(0.19))
# PP5 2D shortcut identities with E3.2 data
M = procrustes(X2, Y2)["M"]
show("PP5 hypot(m11+m22, m21-m12)", math.hypot(M[0, 0] + M[1, 1], M[1, 0] - M[0, 1]))
show("PP5 hypot(m11-m22, m12+m21)", math.hypot(M[0, 0] - M[1, 1], M[0, 1] + M[1, 0]))
s_ = np.linalg.svd(M, compute_uv=False)
show("PP5 s1+s2, s1-s2", [s_.sum(), s_[0] - s_[1]])
check(abs(math.hypot(M[0, 0] + M[1, 1], M[1, 0] - M[0, 1]) - s_.sum()) < 1e-9, "PP5 rotation identity")
check(abs(math.hypot(M[0, 0] - M[1, 1], M[0, 1] + M[1, 0]) - (s_[0] - s_[1])) < 1e-9, "PP5 reflection identity")
# PP6 nearest orthogonal matrix
G = np.array([[2, 1], [-1, 2.]]) * 1.0
U, s, Vt = np.linalg.svd(G)
show("PP6 polar", U @ Vt); show("PP6 sigma", s)
show("PP6 1/sqrt5, 2/sqrt5", [1 / math.sqrt(5), 2 / math.sqrt(5)])
# PP7 scaling (similarity) Procrustes on E3.1 shape scaled by 2
Ys = 2 * (R1 @ X1) + t1
rs = procrustes(X1, Ys)
show("PP7 scale", rs["s"].sum() / rs["nx"])
# PP8 term-term similarity
show("PP8 AA^T noodle-pasta raw", (A @ A.T)[0, 1])
show("PP8 AA^T noodle-boil raw", (A @ A.T)[0, 2])
show("PP8 AA^T boil-pasta raw", (A @ A.T)[2, 1])
show("PP8 (AA^T)^2 noodle-pasta", (A @ A.T @ A @ A.T)[0, 1])
# PP9 centring reduces rank
show("PP9 rank", 1)
# PP10 rank-one fit to column of ones
show("PP10 sigma", math.sqrt(3 * 4))

# ====================================================================== EXPECTED
EXPECTED = {
    # §1
    "E1.1 |s|,|q|": ([7, 5], 4), "E1.1 sigma": ([35, 0, 0], 4), "E1.1 u1*7": ([2, 3, 6], 4),
    "E1.1 v1*5": ([1, 4, 2, 2], 4), "E1.1 ||A||_F^2": (1225, 4),
    "E1.1 A": ([[2, 8, 4, 4], [3, 12, 6, 6], [6, 24, 12, 12]], 4),
    "E1.2 sigma": ([59.3978, 1.3327, 0.9249, 0.5190], 4), "E1.2 ||A||_F^2": (3531, 4),
    "E1.2 share": (0.9992, 4), "E1.2 share %": (99.92, 2),
    "E1.2 u1": ([0.4145, 0.6737, 0.2859, 0.5409], 4),
    "E1.2 v1": ([0.4948, 0.2544, 0.7357, 0.1350, 0.3620], 4),
    "E1.2 sum v1": (1.9819, 4),
    "E1.2 q (shares)": ([0.250, 0.128, 0.371, 0.068, 0.183], 3),
    "E1.2 s (totals)": ([48.8, 79.3, 33.7, 63.7], 1),
    "E1.2 row totals": ([49, 80, 33, 63], 0),
    "E1.2 sigma1*u1": ([24.62, 40.01, 16.98, 32.13], 2),
    "E1.2 A1": ([[12.2, 6.3, 18.1, 3.3, 8.9], [19.8, 10.2, 29.4, 5.4, 14.5],
                 [8.4, 4.3, 12.5, 2.3, 6.1], [15.9, 8.2, 23.6, 4.3, 11.6]], 1),
    "E1.2 R": ([[-0.18, 0.74, -0.11, -0.33, 0.09], [0.20, -0.18, -0.44, 0.60, 0.52],
                [-0.40, -0.32, 0.51, -0.29, -0.15], [0.10, -0.17, 0.36, -0.34, -0.63]], 2),
    "E1.2 max|R|": (0.74, 2), "E1.2 ||R||_F": (1.7032, 4), "E1.2 sqrt tail": (1.7032, 4),
    "E1.3 sigma": ([60.2573, 8.8611, 1.1797, 0.3883], 4), "E1.3 share %": (97.84, 2),
    "E1.3 R": ([[0.01, -0.52, 0.15, -0.27, 0.22], [0.55, -2.19, 0.05, 0.70, 0.77],
                [-1.73, 7.90, -1.49, -0.65, -1.12], [0.38, -1.79, 0.75, -0.26, -0.43]], 2),
    "E1.3 sigma2 before, after": ([1.33, 8.86], 2), "E1.3 R[3,2]": (7.90, 2), "E1.3 next largest |R|": (2.19, 2),
    "E1.3 fitted (3,2) before": (4.32, 2), "E1.3 fitted (3,2) after": (6.10, 2), "E1.3 bump": (10, 0),
    "E1.4 raw sigma": ([61.2960, 13.1664, 0.5920, 0.3186], 4), "E1.4 raw share %": (95.58, 2),
    "E1.4 raw u1": ([0.517, 0.477, 0.556, 0.442], 3),
    "E1.4 raw v1": ([0.093, 0.230, 0.442, 0.653, 0.516, 0.223], 3),
    "E1.4 col means": ([2.75, 7, 13.5, 20, 15.75, 6.75], 2),
    "E1.4 centered": ([[5.25, 3, 0.5, -2, 0.25, 4.25], [3.25, 2, -0.5, -3, -0.75, 2.25],
                       [-2.75, -1, 1.5, 4, 2.25, -1.75], [-5.75, -4, -1.5, 1, -1.75, -4.75]], 2),
    "E1.4 cent sigma": ([13.2087, 5.1446, 0.5594, 0], 4), "E1.4 cent share %": (86.69, 2),
    "E1.4 cent u1": ([-0.579, -0.387, 0.331, 0.636], 3),
    "E1.4 cent v1": ([-0.671, -0.408, -0.042, 0.324, -0.017, -0.525], 3),
    "E1.4 rank centered": (3, 0),
    "Q1 model (2,2) s=(1,2) q=(3,5)": (10, 4), "Q1 sigma s=(3,4) q=(12,5)": (65, 4),
    "Q1 share 9,3,1": (0.8901, 4), "Q1 errF 9,3,1": (3.1623, 4), "Q1 share k=2 6,4,2,1": (0.9123, 4),
    "Q1 max rank centred 4x6": (3, 0), "Q1 residual 20 - 4*4.5": (2, 4), "Q1 E1.2 share 2dp": (99.92, 2),
    # §2
    "E2.1 |d_j|^2": ([3, 6, 5, 4, 3, 3, 6], 4),
    "E2.1 1/sqrt3, 2/sqrt6, 1/sqrt6, 2/sqrt5, 1/sqrt5, 1/2": ([0.577, 0.816, 0.408, 0.894, 0.447, 0.5], 3),
    "E2.1 plain cos d1,d3 (raw)": (0.775, 3), "E2.1 plain cos d1,d2": (0.471, 3),
    "E2.1 ||Ah||_F^2": (7, 4), "E2.1 ||A||_F^2 raw": (30, 4),
    "E2.1 raw sigma": ([3.3139, 2.9781, 2.3713, 1.6738, 0.9529, 0.7968, 0.4253], 4),
    "E2.2 sigma": ([1.6509, 1.4304, 1.0683, 0.7708, 0.5262, 0.4122, 0.2151], 4),
    "E2.2 sum sigma^2": (7, 4), "E2.2 share k=2": (0.6817, 4),
    "E2.2 U2": ([[0.134, 0.569], [0.271, 0.276], [0.162, 0.526], [0.281, 0.399],
                 [0.375, -0.247], [0.263, -0.161], [0.592, -0.229], [0.494, -0.157]], 3),
    "E2.2 doc coords": ([[0.333, 0.402, 0.192, 0.818, 0.843, 0.779, 0.655],
                         [0.863, 0.603, 0.744, 0.145, -0.366, -0.316, -0.361]], 3),
    "E2.3 q_k noodle": ([0.134, 0.569], 3),
    "E2.3 cos k=2": ([0.991, 0.937, 1.000, 0.395, -0.177, -0.154, -0.270], 3),
    "E2.3 plain": ([0.577, 0, 0.894, 0, 0, 0, 0], 3),
    "E2.3 |q_k|": (0.584, 3), "E2.3 |d2 coords|": (0.725, 3), "E2.3 q.d2": (0.397, 3),
    "E2.4 cos k=1": ([1, 1, 1, 1, 1, 1, 1], 3),
    "E2.4 cos k=3": ([0.860, 0.086, 0.991, -0.115, 0.006, -0.056, 0.143], 3),
    "E2.4 cos k=7": ([0.585, 0, 0.906, 0, 0, 0, 0], 3),
    "E2.4 ratio full/plain": ([1.013, 1.013], 3),
    "E2.4 share k=1,2,3": ([0.389, 0.682, 0.845], 3),
    "E2.4 bread cos k=2": ([-0.213, 0.005, -0.325, 0.726, 0.985, 0.981, 0.997], 3),
    "E2.4 bread plain": ([0, 0, 0, 0, 0.577, 0, 0.816], 3),
    "Q2 |d|": (3, 4), "Q2 first normalized": (0.6667, 4), "Q2 cos (1,1,0),(1,0,1)": (0.5, 4),
    "Q2 idf ln(8/2)": (1.3863, 4), "Q2 cos (3,4),(4,3)": (0.96, 4), "Q2 sum sigma^2 five docs": (5, 4),
    "Q2 cos (2,0,1),(4,0,2)": (1, 4), "Q2 cos (1,2,2),(2,1,-2)": (0, 4),
    # §3
    "E3.1 Y": ([[2, 6, 3, -3.8], [-1, 2, 6, 3.4]], 1),
    "E3.1 xbar": ([2, 3], 2), "E3.1 ybar": ([1.8, 2.6], 2),
    "E3.1 Xc": ([[-2, 3, 3, -4], [-3, -3, 2, 4]], 2),
    "E3.1 Yc": ([[0.2, 4.2, 1.2, -5.6], [-3.6, -0.6, 3.4, 0.8]], 2),
    "E3.1 M": ([[38.2, -33.2], [12.4, 22.6]], 2), "E3.1 sigma": ([51, 25], 4),
    "E3.1 Q": ([[0.8, -0.6], [0.6, 0.8]], 4), "E3.1 t": ([2, -1], 4),
    "E3.1 |Xc|^2,|Yc|^2": ([76, 76], 4), "E3.1 residual": (0, 4), "E3.1 angle deg": (36.87, 2),
    "E3.1 m11+m22, m21-m12": ([60.8, 45.6], 2), "E3.1 atan2 deg": (36.87, 2), "E3.1 hypot": (76, 4),
    "E3.1 XcXc^T": ([[38, -13], [-13, 38]], 4),
    "E3.2 xbar": ([2.6, 2.8], 2), "E3.2 ybar": ([6.7, 4.92], 2),
    "E3.2 M": ([[23.5, 22.6], [-16.76, 9.72]], 2), "E3.2 sigma": ([33.2358, 18.2693], 4),
    "E3.2 sum sigma": (51.5051, 4), "E3.2 det UV": (1, 4),
    "E3.2 Q": ([[0.6450, 0.7642], [-0.7642, 0.6450]], 4), "E3.2 t": ([2.8833, 5.1010], 4),
    "E3.2 angle deg": (-49.84, 2), "E3.2 m11+m22, m21-m12": ([33.22, -39.36], 2),
    "E3.2 atan2 deg": (-49.84, 2),
    "E3.2 |Xc|^2,|Yc|^2": ([52, 51.148], 3), "E3.2 residual": (0.1377, 4),
    "E3.2 residual formula": (0.1377, 4), "E3.2 rms": (0.1660, 4), "E3.2 residual at theta=-50": (0.1382, 4),
    "E3.3 Y": ([[6, 3, 3, 7], [1, 1, 3, 4]], 4),
    "E3.3 M": ([[-12.75, 3.25], [-3.25, 6.75]], 2), "E3.3 sigma": ([14.1730, 5.3270], 4),
    "E3.3 det UV": (-1, 4), "E3.3 Q orth": ([[-1, 0], [0, 1]], 4), "E3.3 res orth": (0, 4),
    "E3.3 |Xc|^2,|Yc|^2": ([19.5, 19.5], 4),
    "E3.3 Q rot": ([[-0.6783, 0.7348], [-0.7348, -0.6783]], 4), "E3.3 res rot": (21.3082, 4),
    "E3.3 rot trace": (8.8459, 4), "E3.3 rot angle deg": (-132.71, 2), "E3.3 res rot formula": (21.3082, 4),
    "E3.3 rms rot": (2.3080, 4), "E3.3 xbar,ybar": ([2.25, 1.25, 4.75, 2.25], 2),
    "E3.4 Y": ([[1, 1, -2, 1], [2, 4, 2, 2], [3, 3, 3, 4]], 4),
    "E3.4 xbar": ([0.5, 0.75, 0.25], 2), "E3.4 ybar": ([0.25, 2.5, 3.25], 2),
    "E3.4 M": ([[1.5, -6.75, 0.75], [3, -1.5, -0.5], [-0.5, -0.75, 0.75]], 2),
    "E3.4 sigma": ([7.3216, 2.7277, 0.4506], 4), "E3.4 sum sigma": (10.5, 4), "E3.4 det UV": (1, 4),
    "E3.4 Q": ([[0, -1, 0], [1, 0, 0], [0, 0, 1]], 4), "E3.4 t": ([1, 2, 3], 4),
    "E3.4 |Xc|^2": (10.5, 4), "E3.4 residual": (0, 4),
    "Q3 t": ([3, -2], 4), "Q3 max trace diag(5,2)": (7, 4), "Q3 residual 20,22,(12,8)": (2, 4),
    "Q3 rot-only max (6,2) det -1": (4, 4), "Q3 angle atan2(8,6)": (53.13, 2), "Q3 |Qx| (3,4)": (5, 4),
    "Q3 nearest orthogonal diag(3,-2)": ([[1, 0], [0, -1]], 4), "Q3 det": (-1, 4),
    # review
    "R s=(1,3) q=(2,2,4)": (15.4919, 4), "R sqrt10*sqrt24": (15.4919, 4), "R share 8,4,1": (0.7901, 4),
    "R cos (1,0,1,1),(0,1,1,1)": (0.6667, 4), "R normalized 9 docs": (9, 4),
    "R Procrustes 2D M=[[2,1],[-1,2]] angle": (-26.57, 2), "R residual 30,26,(12,10)": (12, 4),
    "R rot-only (5,3) det -1 residual": (52, 4), "R idf ln(10/1)": (2.3026, 4),
    "R residual entry 12 - 3*3.5": (1.5, 4),
    # practice
    "PP1 A": ([[2, 1], [4, 2], [4, 2]], 4), "PP1 sigma1": (6.7082, 4), "PP1 sqrt5*3": (6.7082, 4),
    "PP2 cos (1,2,0),(2,1,2)": (0.5963, 4), "PP3 total, sigma1^2 share": ([100, 0.81], 2),
    "PP3 rel err": (0.4359, 4),
    "PP5 hypot(m11+m22, m21-m12)": (51.5051, 4), "PP5 hypot(m11-m22, m12+m21)": (14.9664, 4),
    "PP5 s1+s2, s1-s2": ([51.5051, 14.9664], 4),
    "PP6 polar": ([[0.8944, 0.4472], [-0.4472, 0.8944]], 4), "PP6 sigma": ([2.2361, 2.2361], 4),
    "PP6 1/sqrt5, 2/sqrt5": ([0.4472, 0.8944], 4),
    "PP7 scale": (2, 4),
    "PP8 AA^T noodle-pasta raw": (0, 4), "PP8 AA^T noodle-boil raw": (3, 4), "PP8 AA^T boil-pasta raw": (2, 4),
    "PP8 (AA^T)^2 noodle-pasta": (9, 4),
    "PP9 rank": (1, 0), "PP10 sigma": (3.4641, 4),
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
