M = "08-constrained-ls.html"
SPEC = dict(
    slug="08-constrained-ls",
    title="Constrained Least Squares",
    intro="All six sections are exam-relevant. The KKT derivation for equality constraints is a must-know proof. Then come the NNLS conditions with complementary slackness, the simplex and portfolio problems, and projected gradient.",
    sections=[
        dict(id="s1",
             boxes=["Equality-constrained", "Theorem 1.1"],
             recipes=["""<ol class="recipe">
  <li>Write the KKT system \\(\\begin{bmatrix}2A^TA & C^T\\\\ C & 0\\end{bmatrix}\\begin{bmatrix}x\\\\ z\\end{bmatrix} = \\begin{bmatrix}2A^Tb\\\\ d\\end{bmatrix}\\), with one multiplier per constraint.</li>
  <li>Solve it. Check \\(C\\hat x = d\\); the constrained error is never below the unconstrained one.</li>
</ol>"""],
             proofs=["P1-1", "P1-2"]),
        dict(id="s2",
             note="Uniqueness and elimination are tagged; the least-norm formula (Theorem 2.2, same box) is lower priority.",
             boxes=["Theorem 2.1", "Theorem 2.2"],
             recipes=["""<ol class="recipe">
  <li><strong>Unique?</strong> Check that \\(C\\) has independent rows and \\(\\begin{bmatrix}A\\\\ C\\end{bmatrix}\\) has independent columns.</li>
  <li><strong>Elimination:</strong> find one \\(x_p\\) with \\(Cx_p = d\\) and a basis \\(N\\) of \\(\\mathcal N(C)\\). Solve least squares in \\(y\\), then \\(\\hat x = x_p + N\\hat y\\).</li>
</ol>"""],
             proofs=["P2-1", ("P2-3", "Elimination gives an unconstrained problem",
                              ["Feasible \\(x\\) ⇔ \\(x - x_p\\in\\mathcal N(C)\\) ⇔ \\(x = x_p + Ny\\).",
                               "Substitute: ordinary least squares in \\(y\\).",
                               "Unique ⇔ \\(AN\\) has independent columns ⇔ \\(\\mathcal N(A)\\cap\\mathcal N(C) = \\{0\\}\\)."])]),
        dict(id="s3",
             boxes=["Nonnegative least squares", "Theorem 3.1"],
             recipes=["""<ol class="recipe">
  <li>Guess which variables are zero. Refit the others by least squares.</li>
  <li>Compute \\(\\mu = 2A^T(Ax - b)\\). Check all three: \\(x\\ge0\\), \\(\\mu\\ge0\\), \\(\\mu_ix_i = 0\\). If one fails, change the guess.</li>
</ol>"""],
             proofs=["P3-1", "P3-2"]),
        dict(id="s4",
             boxes=["Theorem 4.1"],
             recipes=["""<ol class="recipe">
  <li>Clip \\(x_{\\rm ls}\\) only when the columns of \\(A\\) are orthogonal.</li>
  <li>With few unknowns, try every support. Discard infeasible candidates, then apply the KKT test.</li>
</ol>"""],
             proofs=["P4-1",
                     ("P4-2", "Clipping is exact for orthogonal columns",
                      ["\\(A^TA\\) diagonal: the \\(A\\)-metric splits by coordinate.",
                       "Each piece is a parabola with vertex \\(x_{{\\rm ls},i}\\), restricted to \\(x_i\\ge0\\).",
                       "Off-diagonal terms couple the coordinates, so clipping fails in general."]),
                     ("P4-3", "Finite enumeration works",
                      ["Take an optimal \\(\\hat x\\) with support \\(S\\).",
                       "The reduced fit on \\(S\\) has the same residual, so the same gradient.",
                       "A feasible candidate meeting KKT is optimal (P3.2)."])]),
        dict(id="s5",
             boxes=["Blend / tracking", "Theorem 5.1"],
             recipes=["""<ol class="recipe">
  <li>Compute \\(\\gamma = 2F^T(Fw - g)\\). The held ingredients must share one value \\(-\\nu\\), and the unheld ones must have \\(\\gamma_i\\ge-\\nu\\).</li>
  <li>Budget only: §1 with \\(C = \\mathbf 1^T\\), \\(d = 1\\). Portfolio: add \\(\\bar\\mu^Tw = \\rho\\), and the objective becomes \\(T\\) times the variance.</li>
</ol>"""],
             proofs=["P5-1",
                     ("P5-2", "The simplex conditions are sufficient",
                      ["Exact expansion around \\(w^\\star\\).",
                       "Linear term \\(\\mu^Tw - \\mu^Tw^\\star - \\nu(1 - 1)\\ge0\\)."]),
                     ("P5-3", "The portfolio objective is variance",
                      ["The return series \\(Rw\\) has mean \\(\\bar\\mu^Tw = \\rho\\).",
                       "So \\(\\|Rw - \\rho\\mathbf 1\\|^2\\) sums squared deviations from the mean."])]),
        dict(id="s6",
             boxes=["Projection.", "Theorem 6.1"],
             recipes=["""<ol class="recipe">
  <li>Step \\(x\\leftarrow P_{\\mathcal S}(x - t\\nabla f(x))\\) with \\(t\\le1/L\\), \\(L = 2\\lambda_{\\max}(A^TA)\\).</li>
  <li>Orthant: clip at 0. Simplex: subtract \\(\\tau\\), then clip. Stop when the KKT conditions hold to a tolerance.</li>
</ol>"""],
             proofs=[("P6-1", "Projection onto the orthant",
                      ["Distance and constraint split by coordinate (P4.2 with \\(A = I\\)).",
                       "Keep \\(v_i\\ge0\\); otherwise take 0."]),
                     "P6-2", "P6-3"]),
    ],
    mistakes=[("s2", 0), ("s3", 0), ("s3", 2), ("s4", 0), ("s6", 4)],
    lower=[
        'The least-norm solution \\(C^T(CC^T)^{-1}d\\) (<a href="%s#s2">§2</a>: Theorem 2.2, proof <a href="%s#P2-2">P2.2</a>).' % (M, M),
    ],
)
