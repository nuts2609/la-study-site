M = "07-ls-classification.html"
SPEC = dict(
    slug="07-ls-classification",
    title="Least-Squares Classification",
    intro="Exam-relevant: the regularized two-class classifier and the effect of \\(\\lambda\\), one-vs-all, and the comparison with logistic regression and SVMs.",
    sections=[
        dict(id="s1",
             boxes=["Definition 1.1", "Definition 1.2", "Theorem 1.1", "Theorem 1.2", "Theorem 1.3"],
             recipes=["""<ol class="recipe">
  <li>Labels \\(\\pm1\\). Solve the block normal equations (no \\(\\lambda\\) in the bias corner), or centre: solve \\((\\tilde X^T\\tilde X + \\lambda I)w = \\tilde X^Ty\\), then \\(b = \\bar y - w^T\\bar x\\).</li>
  <li>Predict with the sign of \\(f(x)\\). Choose \\(\\lambda\\) by validation, not training error.</li>
</ol>"""],
             proofs=["P1-1", "P1-2", "P1-3"]),
        dict(id="s2",
             boxes=["Definition 2.1", "Definition 2.2", "Theorem 2.1", "Theorem 2.2", "Theorem 2.4", "Definition 2.3"],
             recipes=["""<ol class="recipe">
  <li>One-hot targets \\(Y\\). Solve \\(A^TA\\,\\Theta = A^TY\\) with one factorization.</li>
  <li>Predict the argmax of the \\(f_k(x)\\); state a tie rule; check each class wins near its own examples (masking).</li>
</ol>"""],
             proofs=["P2-1", "P2-2", "P2-4"]),
        dict(id="s3",
             boxes=["Definition 3.1", "Definition 3.2", "Definition 3.3", "Definition 3.4", "Theorem 3.1", "Theorem 3.2"],
             recipes=["""<ol class="recipe">
  <li>Compare through the margin \\(z = yf(x)\\). Least squares: one linear system, but confident correct points (\\(z &gt; 1\\)) still pull on it. Logistic: gives probabilities. SVM: only the support vectors matter.</li>
</ol>"""],
             proofs=["P3-1"]),
    ],
    mistakes=[("s1", 1), ("s2", 0), ("s3", 0)],
    lower=[
        'Scores at the centre, \\(f_k(\\bar x) = n_k/n\\) (<a href="%s#s2">§2</a>: Theorem 2.3, <a href="%s#P2-3">P2.3</a>).' % (M, M),
        'Shifting the data (<a href="%s#s1">§1</a>: Theorem 1.4, <a href="%s#P1-4">P1.4</a>).' % (M, M),
        'Same decisions with \\(\\pm1\\) targets (<a href="%s#s2">§2</a>: Theorem 2.5, <a href="%s#P2-2">P2.2</a>).' % (M, M),
        'Separable data and the SVM strip (<a href="%s#s3">§3</a>: Theorems 3.3–3.4, <a href="%s#P3-2">P3.2</a>–<a href="%s#P3-3">P3.3</a>).' % (M, M, M),
    ],
)
