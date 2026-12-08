M = "03-basis-dimension.html"
SPEC = dict(
    slug="03-basis-dimension",
    title="Basis &amp; Dimension",
    intro="Almost all of this module is exam-relevant. Four proofs carry it: the key lemma, the counting theorems, Grassmann and the direct-sum test.",
    sections=[
        dict(id="s1",
             boxes=["Definition 1.1", "Definition 1.2", "Theorem 1.3"]),
        dict(id="s2",
             boxes=["Definition 2.1", "Theorem 2.2", "Theorem 2.4", "Theorem 2.5"],
             proofs=["P2-1", "P2-2", "P2-3"]),
        dict(id="s3",
             boxes=["Theorem 3.1", "Theorem 3.2", "Theorem 3.3"],
             recipes=["""<ol class="recipe">
  <li><strong>Basis of a span.</strong> Put the vectors in a matrix as columns and row reduce. Keep the <em>original</em> vectors above the pivots (Theorem 3.1).</li>
  <li><strong>Basis of a subspace given by conditions.</strong> Write the conditions as linear equations. For polynomials or matrices, use coordinates first (Theorem 3.3). Then take the special solutions (Theorem 3.2).</li>
  <li><strong>Dimension</strong> = unknowns − pivots. Answer with actual vectors, not with the conditions.</li>
</ol>"""],
             proofs=["P3-1", "P3-2"]),
        dict(id="s4",
             boxes=["Definition 4.1", "Theorem 4.1", "Theorem 4.2"],
             recipes=["""<ol class="recipe">
  <li><strong>\\(U + W\\).</strong> Put both spanning lists together as columns and trim with pivot columns (Theorem 4.1 and Theorem 3.1).</li>
  <li><strong>\\(U\\cap W\\), both given by spanning lists.</strong> A vector is in both when \\(\\sum a_iu_i = \\sum b_jw_j\\). Find the null space of \\([u_1 \\cdots u_k\\ \\ {-w_1} \\cdots {-w_m}]\\). Each null vector gives a shared vector \\(\\sum a_iu_i\\).</li>
  <li><strong>\\(U\\cap W\\), one given by equations.</strong> Write a general vector of the span with unknown coefficients, substitute it into the equations, and solve.</li>
  <li>Check the four dimensions with the Grassmann formula (§5).</li>
</ol>"""],
             proofs=["P4-1", "P4-2"]),
        dict(id="s5",
             boxes=["Theorem 5.1"],
             proofs=["P5-1"]),
        dict(id="s6",
             boxes=["Definition 6.1", "Theorem 6.1", "Theorem 6.2"],
             recipes=["""<ol class="recipe">
  <li><strong>Is \\(V = U\\oplus W\\)?</strong> Check both conditions of Theorem 6.1, or glue the two bases and test for a basis of \\(V\\) (Theorem 6.2). A non-example needs one failure: a nonzero shared vector, or a vector the sum cannot reach.</li>
</ol>"""],
             proofs=["P6-1", "P6-2"]),
    ],
    mistakes=[("s5", 1), ("s6", 0), ("s4", 0), ("s3", 0)],
    lower=[
        'The span is the smallest subspace holding the list, and the dependence lemma (<a href="%s#s1">§1</a>: Theorems 1.1–1.2, proofs <a href="%s#P1-1">P1.1</a>–<a href="%s#P1-2">P1.2</a>). Both are used inside the proofs above.' % (M, M, M),
        'Forced overlap: \\(\\dim(U\\cap W)\\ge\\dim U + \\dim W - n\\) (<a href="%s#s5">§5</a>: Corollary 5.2, proof <a href="%s#P5-2">P5.2</a>).' % (M, M),
    ],
)
