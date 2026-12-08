M = "05-orthogonality-projections.html"
SPEC = dict(
    slug="05-orthogonality-projections",
    title="Orthogonality &amp; Projections",
    intro="The core of this module: orthogonal complements, the projection onto a subspace as the closest point, projection matrices with \\(P^2 = P = P^T\\), and Gram–Schmidt. Dot products, Pythagoras and Cauchy–Schwarz are the tools.",
    sections=[
        dict(id="s1",
             note="Dot products, Pythagoras, Cauchy–Schwarz and orthogonal sets are tools; the complement \\(W^\\perp\\) is asked directly.",
             boxes=["Definition 1.1", "Theorem 1.1", "Theorem 1.2", "Definition 1.2", "Theorem 1.3", "Theorem 1.4"],
             recipes=["""<ol class="recipe">
  <li><strong>Basis of \\(W^\\perp\\).</strong> Put a spanning set of \\(W\\) in as the columns of \\(A\\). Then \\(W^\\perp = \\mathcal N(A^T)\\): solve \\(A^Tx = 0\\). Check \\(\\dim W + \\dim W^\\perp = n\\).</li>
  <li><strong>Coordinates in an orthogonal basis:</strong> \\(c_i = q_i^Tw/q_i^Tq_i\\). No system to solve.</li>
</ol>"""],
             proofs=["P1-1", "P1-2", "P1-3"]),
        dict(id="s2",
             boxes=["Definition 2.1", "Theorem 2.1", "Theorem 2.2", "Theorem 2.3"],
             recipes=["""<ol class="recipe">
  <li><strong>Onto a line:</strong> \\(\\operatorname{proj}_ab = \\frac{a^Tb}{a^Ta}a\\).</li>
  <li><strong>Onto \\(W = \\mathcal C(A)\\), columns a basis:</strong> solve \\(A^TA\\hat x = A^Tb\\), then \\(p = A\\hat x\\).</li>
  <li><strong>Orthogonal basis \\(q_1,\\dots,q_k\\):</strong> \\(p = \\sum \\frac{q_i^Tb}{q_i^Tq_i}q_i\\).</li>
  <li>Distance from \\(b\\) to \\(W\\) is \\(\\|b - p\\|\\). Check: \\(b - p\\) is perpendicular to every basis vector of \\(W\\).</li>
</ol>"""],
             proofs=["P2-1", "P2-2", "P2-3"]),
        dict(id="s3",
             boxes=["Definition 3.1", "Theorem 3.1", "Theorem 3.2"],
             recipes=["""<ol class="recipe">
  <li><strong>Is \\(P\\) an orthogonal projection?</strong> Check both \\(P^2 = P\\) and \\(P^T = P\\). Idempotent alone means oblique.</li>
  <li><strong>Projector onto \\(W\\):</strong> \\(A(A^TA)^{-1}A^T\\) from any basis, or \\(QQ^T\\) from an orthonormal one. \\(I - P\\) projects onto \\(W^\\perp\\).</li>
</ol>"""],
             proofs=["P3-1", "P3-2"]),
        dict(id="s4",
             note="Gram–Schmidt is tagged; QR and least squares by QR are in the lower-priority list.",
             boxes=["Definition 4.1", "Definition 4.2", "Theorem 4.1"],
             recipes=["""<ol class="recipe">
  <li>From each new \\(a_j\\), subtract its projections onto the \\(q\\)'s <em>already found</em>.</li>
  <li>Divide by the length before moving on. Check \\(q_i^Tq_j = 0\\) and \\(\\|q_j\\| = 1\\).</li>
</ol>"""],
             proofs=["P4-1"]),
    ],
    mistakes=[("s1", 0), ("s2", 0), ("s3", 0), ("s3", 1), ("s4", 0)],
    lower=[
        'Eigenvalues and trace of a projection: eigenvalues 1 and 0, \\(\\operatorname{tr}P = \\operatorname{rank}P\\) (<a href="%s#s3">§3</a>: Theorem 3.3, proof <a href="%s#P3-3">P3.3</a>).' % (M, M),
        'The QR factorization and least squares by \\(R\\hat x = Q^Tb\\) (<a href="%s#s4">§4</a>: Theorems 4.2–4.3, proof <a href="%s#P4-2">P4.2</a>).' % (M, M),
    ],
)
