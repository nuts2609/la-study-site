M = "10-svd-applications.html"
SPEC = dict(
    slug="10-svd-applications",
    title="SVD Applications",
    intro="Three applications, all exam-relevant: the best rank-one model of a table, latent semantic indexing with query folding and cosine ranking, and Procrustes alignment with centroids and \\(Q = UV^T\\).",
    sections=[
        dict(id="s1",
             boxes=["Definition 1.1", "Theorem 1.1", "Theorem 1.2", "Theorem 1.3"],
             recipes=["""<ol class="recipe">
  <li>Find \\(\\sigma_1, u_1, v_1\\) (from the top eigenvector of \\(A^TA\\)). The model is \\(A_1 = \\sigma_1u_1v_1^T\\).</li>
  <li>Choose a scaling for the scores (Theorem 1.2). Flip the signs of \\(u_1\\) and \\(v_1\\) only as a pair.</li>
  <li>Residual table \\(A - A_1\\); its squared size is \\(\\sigma_2^2 + \\dots + \\sigma_p^2\\).</li>
</ol>"""],
             proofs=["P1-1", "P1-2"]),
        dict(id="s2",
             boxes=["Definition 2.1", "Definition 2.3", "Theorem 2.1", "Definition 2.4", "Theorem 2.2", "Theorem 2.3"],
             recipes=["""<ol class="recipe">
  <li>Build the term–document matrix and normalize its columns. Take the SVD and keep \\(k\\) topics.</li>
  <li>Document coordinates: columns of \\(\\Sigma_kV_k^T\\). Query: weight it like a document, then \\(q_k = U_k^Tq\\).</li>
  <li>Rank documents by \\(\\cos(q_k, d_j)\\), not by the dot product.</li>
</ol>"""],
             proofs=["P2-1", "P2-2", "P2-3"]),
        dict(id="s3",
             boxes=["Definition 3.1", "Definition 3.2", "Definition 3.3", "Theorem 3.1", "Theorem 3.2", "Theorem 3.3", "Theorem 3.4"],
             recipes=["""<ol class="recipe">
  <li>Compute the centroids and center both sets. Form \\(M = \\tilde Y\\tilde X^T\\) (target times source).</li>
  <li>SVD \\(M = U\\Sigma V^T\\), then \\(Q^\\ast = UV^T\\). If only rotations are allowed and \\(\\det(UV^T) = -1\\), apply the fix of Theorem 3.4.</li>
  <li>Shift last: \\(t^\\ast = \\bar y - Q^\\ast\\bar x\\). Check \\(Q^\\ast\\tilde x_i\\approx\\tilde y_i\\).</li>
</ol>"""],
             proofs=["P3-1", "P3-2", "P3-3", "P3-4"]),
    ],
    mistakes=[("s1", 5), ("s2", 0), ("s2", 2), ("s3", 0), ("s3", 1)],
    lower=[
        'Share explained; centering (<a href="%s#s1">§1</a>: Theorem 1.4, Definition 1.2, <a href="%s#P1-3">P1.3</a>).' % (M, M),
        'Weighting counts (<a href="%s#s2">§2</a>: Definition 2.2).' % M,
        'The angle shortcut in the plane (<a href="%s#s3">§3</a>: Theorem 3.5).' % M,
    ],
)
