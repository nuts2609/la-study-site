M = "06-least-squares.html"
SPEC = dict(
    slug="06-least-squares",
    title="Least Squares",
    intro="Nearly all of this module is exam-relevant. Know the normal equations and the projection proofs, line fits and influence, hinge models, validation, ridge and multi-objective least squares.",
    sections=[
        dict(id="s1",
             boxes=["Definition (least-squares", "Theorem 1.1"],
             proofs=[("P1-1", "Distance zero ⇔ exact solution", ["Norms vanish only at the zero vector.", "Minimum 0 ⇔ some \\(Ax = b\\) ⇔ \\(b\\in\\mathcal C(A)\\)."])]),
        dict(id="s2",
             boxes=["Theorem 2.1", "Theorem 2.2", "Theorem 2.3"],
             recipes=["""<ol class="recipe">
  <li>Form \\(A^TA\\) and \\(A^Tb\\). Check the columns of \\(A\\) are independent, then solve \\(A^TA\\hat x = A^Tb\\).</li>
  <li>Residual \\(r = b - A\\hat x\\). Check \\(A^Tr = 0\\); the fitted vector is \\(\\hat b = A\\hat x = Pb\\).</li>
</ol>"""],
             proofs=["P2-1", "P2-2", "P2-3", "P2-4", "P2-5", "P2-6"]),
        dict(id="s3",
             boxes=["Setup", "Theorem 3.1", "Theorem 3.2"],
             recipes=["""<ol class="recipe">
  <li>Slope \\(\\hat c_1 = S_{ty}/S_{tt}\\), intercept \\(\\hat c_0 = \\bar y - \\hat c_1\\bar t\\). Keep full precision.</li>
  <li>Check against the <em>columns</em>: \\(\\sum r_i = 0\\) and \\(\\sum t_ir_i = 0\\).</li>
  <li>Influence: the farther \\(t_k\\) is from \\(\\bar t\\), the more \\(y_k\\) moves the slope.</li>
</ol>"""],
             proofs=[("P3-1", "Residuals sum to zero; the line passes through the means",
                      ["Ones column \\(\\perp r\\): \\(\\sum r_i = 0\\), so \\(\\bar y = c_0 + c_1\\bar t\\).",
                       "\\(t\\)-column minus \\(\\bar t\\) times ones: \\(\\sum(t_i - \\bar t)r_i = 0\\).",
                       "Substitute \\(r_i\\): \\(\\hat c_1 = S_{ty}/S_{tt}\\)."]),
                     ("P3-2", "Slope as a weighted average of pairwise slopes",
                      ["Pair sums: \\(\\sum_{i&lt;j}(t_j - t_i)(y_j - y_i) = nS_{ty}\\); with \\(y = t\\), \\(nS_{tt}\\).",
                       "Divide: weights \\((t_j - t_i)^2\\).",
                       "Sensitivity \\((t_k - \\bar t)/S_{tt}\\)."])]),
        dict(id="s4",
             note="Log-linear fits (E4.4) are in the lower-priority list.",
             boxes=["Basis-function model", "Hinge", "Theorem 4.1"],
             recipes=["""<ol class="recipe">
  <li>Columns \\(\\mathbf 1,\\ t,\\ (t - \\kappa_1)_+, \\dots\\); fit by ordinary least squares. Each \\(\\gamma_k\\) is the slope change at \\(\\kappa_k\\).</li>
  <li>Unknown knot: fit for each candidate \\(\\kappa\\) and keep the smallest SSE. Choose the number of knots by validation (§5).</li>
</ol>"""],
             proofs=["P4-1", ("P4-2", "Hinge basis = continuous two-piece lines",
                              ["Hinge functions are continuous with two pieces (P4.1).",
                               "Continuity at \\(\\kappa\\): left line plus \\((\\beta_2 - \\beta_1)(t - \\kappa)_+\\).",
                               "Independence: left of \\(\\kappa\\) forces \\(a = b = 0\\), then \\(c = 0\\)."])]),
        dict(id="s5",
             boxes=["Polynomial model", "Training and validation", "Theorem 5.1", "Theorem 5.2"],
             recipes=["""<ol class="recipe">
  <li>Split the data. Fit each candidate degree on the training set only.</li>
  <li>Compute validation MSE for each, and pick the smallest. Never choose by training error.</li>
</ol>"""],
             proofs=["P5-1", ("P5-2", "Bigger models never train worse",
                              ["Pad the smaller model's best \\(\\hat x_1\\) with zeros.",
                               "It is a candidate for the larger model with the same error."])]),
        dict(id="s6",
             boxes=["Ridge problem", "Theorem 6.1", "Theorem 6.2"],
             recipes=["""<ol class="recipe">
  <li>Solve \\((A^TA + \\lambda I)x = A^Ty\\), or stack \\(\\sqrt\\lambda I\\) under \\(A\\) and zeros under \\(y\\).</li>
  <li>Larger \\(\\lambda\\): smaller \\(\\|x\\|\\), larger training error. Pick \\(\\lambda\\) by validation.</li>
</ol>"""],
             proofs=[("P6-1", "Ridge normal equations and the stacked form",
                      ["Gradient \\(2[(A^TA + \\lambda I)x - A^Ty] = 0\\).",
                       "Positive definite Hessian: unique minimizer.",
                       "Stacked residual norm equals the ridge objective."]),
                     "P6-2",
                     ("P6-3", "Larger \\(\\lambda\\): smaller norm, larger error",
                      ["Optimality of \\(x_1\\) at \\(\\lambda_1\\) and \\(x_2\\) at \\(\\lambda_2\\); add.",
                       "Fit terms cancel: \\((\\lambda_2 - \\lambda_1)(\\|x_2\\|^2 - \\|x_1\\|^2)\\le0\\).",
                       "Compare with \\(x = 0\\): \\(\\|\\hat x\\|^2\\le\\|y\\|^2/\\lambda\\)."])]),
        dict(id="s7",
             boxes=["Multi-objective", "Theorem 7.1", "Theorem 7.2"],
             recipes=["""<ol class="recipe">
  <li>Stack \\(A_1\\) over \\(\\sqrt\\lambda A_2\\) and \\(b_1\\) over \\(\\sqrt\\lambda b_2\\). Solve ordinary least squares.</li>
  <li>Weighted: \\(w_i = 1/\\sigma_i^2\\), and scale row \\(i\\) of \\(A\\) and \\(b\\) by \\(\\sqrt{w_i}\\).</li>
</ol>"""],
             proofs=["P7-1",
                     ("P7-2", "Normal equations and uniqueness",
                      ["Normal equations of the stacked system; multiply out the blocks.",
                       "Unique ⇔ \\(\\mathcal N(A_1)\\cap\\mathcal N(A_2) = \\{0\\}\\)."]),
                     ("P7-3", "Limits as \\(\\lambda\\to0^+\\) and \\(\\lambda\\to\\infty\\)",
                      ["Write \\(\\hat x(\\lambda)\\) with the inverse.",
                       "\\(\\lambda\\to0^+\\): the \\(A_2\\) terms vanish.",
                       "\\(\\lambda\\to\\infty\\): divide by \\(\\lambda\\) first; the \\(A_1\\) terms vanish."])]),
    ],
    mistakes=[("s1", 0), ("s4", 0), ("s5", 0), ("s6", 1), ("s7", 2)],
    lower=[
        'Log-linear fits of exponential growth (<a href="%s#s4">§4</a>: E4.4).' % M,
        'Conditioning, least squares by QR, and \\(\\operatorname{cond}(A^TA) = \\operatorname{cond}(A)^2\\) (<a href="%s#s8">§8</a>: Theorems 8.1–8.2, proofs <a href="%s#P8-1">P8.1</a>–<a href="%s#P8-2">P8.2</a>).' % (M, M, M),
    ],
)
