M = "02-vector-spaces.html"
SPEC = dict(
    slug="02-vector-spaces",
    title="Vector Spaces &amp; Subspaces",
    intro="Two skills carry this module. First, prove that a set is a subspace with the subspace test. Second, disprove it with one concrete counterexample. Both work the same way in \\(\\mathbb R^n\\), in polynomial spaces, in matrix spaces and in function spaces.",
    sections=[
        dict(id="s1",
             note="Needed so you know what adding and scaling mean in spaces of polynomials, matrices and functions.",
             boxes=["Definition 1.1"]),
        dict(id="s2",
             boxes=["Definition 2.1", "Theorem 2.1", "Theorem 2.2", "Theorem 2.3"],
             recipes=["""<ol class="recipe">
  <li><strong>Proving "subspace".</strong> If the set is "a linear expression equals 0", name the linear map \\(T\\) and quote Theorem 2.3. You are done.</li>
  <li>Otherwise check \\(0\\in W\\) first. Then take <em>general</em> members \\(u, w\\in W\\) and a general scalar \\(c\\), and show \\(u + cw\\in W\\) (Theorem 2.2).</li>
</ol>"""],
             proofs=["P2-1", "P2-2", "P2-3"]),
        dict(id="s3",
             boxes=["Theorem 3.1", "Theorem 3.2", "Theorem 3.3"],
             recipes=["""<ol class="recipe">
  <li><strong>Disproving "subspace".</strong> Test 0 first. "A linear expression equals a nonzero number" fails right here (Theorem 3.2).</li>
  <li>If 0 is in the set, try scaling by \\(c = -1\\) or \\(c = \\tfrac12\\) (one-sided or bounded sets). Or add two members from different pieces (glued sets).</li>
  <li>Write the counterexample in full. Name the vectors and the scalar, show they are members, and show the result breaks the defining condition.</li>
</ol>"""],
             proofs=["P3-1", "P3-2", "P3-3"]),
    ],
    mistakes=[("s2", 0), ("s3", 0), ("s3", 1), ("s3", 2), ("s2", 2)],
    lower=[
        'Uniqueness of the zero vector and of negatives, and the facts \\(0v = 0\\), \\((-1)v = -v\\) and "\\(cv = 0\\Rightarrow c = 0\\) or \\(v = 0\\)" (<a href="%s#s1">§1</a>: Theorems 1.1–1.2, proofs <a href="%s#P1-1">P1.1</a>–<a href="%s#P1-3">P1.3</a>).' % (M, M, M),
        'Checking every axiom for an unusual addition, where the zero vector is not the origin (<a href="%s#s1">§1</a>: E1.1–E1.3).' % M,
    ],
)
