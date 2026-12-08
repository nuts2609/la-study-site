M = "09-svd.html"
SPEC = dict(
    slug="09-svd",
    title="Singular Value Decomposition",
    intro="Four exam-relevant skills: compute an SVD by hand from \\(A^TA\\), read off the SVD of a matrix with orthogonal columns, find the singular values of \\([A;\\ \\beta I]\\) and link them to ridge, and prove Eckart–Young.",
    sections=[
        dict(id="s0",
             note="The basics behind every later section: orthogonal matrices and eigenvalues (Definitions 0.1–0.2 and Theorem 0.1 in §0).",
             boxes=["Theorem 0.2", "Theorem 0.3"],
             proofs=["P0-2"]),
        dict(id="s1",
             boxes=["Singular value decomposition", "Theorem 1.1"],
             recipes=["""<ol class="recipe">
  <li>Form \\(A^TA\\). Find its eigenvalues, sort them, and set \\(\\sigma_i = \\sqrt{\\lambda_i}\\).</li>
  <li>Take orthonormal eigenvectors \\(v_i\\) in the same order. For \\(\\sigma_i &gt; 0\\), set \\(u_i = Av_i/\\sigma_i\\).</li>
  <li>Complete \\(U\\) with an orthonormal basis of \\(\\mathcal N(A^T)\\). Check \\(U^TU = I\\) and \\(U\\Sigma V^T = A\\).</li>
  <li>Wide \\(A\\): work with \\(AA^T\\) instead, and set \\(v_i = A^Tu_i/\\sigma_i\\).</li>
</ol>"""],
             proofs=["P1-1", "P1-2", "P1-3",
                     ("P1-4", "The other Gram matrix",
                      ["\\(A^Tu_i = A^TAv_i/\\sigma_i = \\sigma_iv_i\\).",
                       "\\(AA^Tu_i = \\sigma_i^2u_i\\): same nonzero eigenvalues."])]),
        dict(id="s2",
             boxes=["Theorem 2.1"],
             recipes=["""<ol class="recipe">
  <li>Sort the columns by length: \\(\\sigma_i = \\|a_{\\pi(i)}\\|\\) and \\(u_i = a_{\\pi(i)}/\\sigma_i\\).</li>
  <li>\\(V\\) is the permutation with \\(v_i = e_{\\pi(i)}\\). Complete \\(U\\) from \\(\\mathcal N(A^T)\\), and check \\(A^Tu = 0\\).</li>
</ol>"""],
             proofs=[("P2-1", "Orthogonal columns ⇔ diagonal \\(A^TA\\)",
                      ["\\((A^TA)_{ij} = a_i^Ta_j\\).",
                       "Normalized: \\(q_i^Tq_j = 0\\) or 1; dot a vanishing combination with \\(q_k\\)."]),
                     "P2-2", "P2-3"]),
        dict(id="s3",
             boxes=["Augmented matrix", "Theorem 3.1"],
             recipes=["""<ol class="recipe">
  <li>\\(\\tilde A^T\\tilde A = A^TA + \\beta^2I\\), so \\(\\tilde\\sigma_i = \\sqrt{\\sigma_i^2 + \\beta^2}\\), with the same \\(v_i\\).</li>
  <li>Ridge with \\(\\lambda\\): stack \\(\\sqrt\\lambda I\\), so \\(\\beta = \\sqrt\\lambda\\). Filter factors \\(\\sigma_i^2/(\\sigma_i^2 + \\beta^2)\\) damp the small \\(\\sigma_i\\).</li>
</ol>"""],
             proofs=["P3-1", "P3-2", "P3-3"]),
        dict(id="s4",
             note="Weyl's inequality (Theorem 4.3) is a tool for the Frobenius proof.",
             boxes=["Truncated SVD", "Theorem 4.1"],
             recipes=["""<ol class="recipe">
  <li>Keep the first \\(k\\) layers \\(\\sigma_iu_iv_i^T\\) of a sorted SVD.</li>
  <li>2-norm error \\(\\sigma_{k+1}\\); Frobenius error \\(\\sqrt{\\sigma_{k+1}^2 + \\dots + \\sigma_p^2}\\). Energy fractions use \\(\\sigma_i^2\\).</li>
</ol>"""],
             proofs=[("P4-1", "Error of truncation",
                      ["\\(A - A_k\\) is the discarded layers: already an SVD.",
                       "Read off \\(\\sigma_{k+1}\\) and \\(\\sum_{i&gt;k}\\sigma_i^2\\) (Theorem 1.3)."]),
                     "P4-2",
                     ("P4-3", "Weyl's inequality",
                      ["\\(X_{i-1} + Y_{j-1}\\) has rank \\(\\le i + j - 2\\).",
                       "P4.2 for \\(X + Y\\), then the triangle inequality."]),
                     "P4-4"]),
    ],
    mistakes=[("s0", 0), ("s1", 0), ("s2", 2), ("s3", 0), ("s4", 0)],
    lower=[
        'The ellipse picture of a \\(2\\times2\\) SVD and the proof that orthogonal matrices keep lengths (<a href="%s#s0">§0</a>: proofs <a href="%s#P0-1">P0.1</a>, <a href="%s#P0-3">P0.3</a>).' % (M, M, M),
    ],
)
