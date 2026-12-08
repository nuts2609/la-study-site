M = "01-linear-systems.html"
SPEC = dict(
    slug="01-linear-systems",
    title="Linear Systems &amp; Matrices",
    intro="This module is the toolkit for everything later. Elimination, null spaces, column spaces and the transpose rules are rarely asked about on their own. But you use them every time you find a basis, a kernel or a projection.",
    sections=[
        dict(id="s1",
             note="The column picture is the one later modules use.",
             boxes=["Definition 1.3", "Theorem 1.3"],
             proofs=["P1-3"]),
        dict(id="s2",
             boxes=["Definition 2.2", "Theorem 2.3"],
             recipes=["""<ol class="recipe">
  <li>Write the augmented matrix \\([\\,A\\mid b\\,]\\).</li>
  <li>Go column by column. If the pivot position holds 0, swap in a lower row with a nonzero entry there. Then subtract multiples of the pivot row to clear every entry below the pivot.</li>
  <li>Read the staircase with Theorem 2.3: a row \\([\\,0\\ \\cdots\\ 0\\mid c\\,]\\) with \\(c\\ne0\\) means no solution. Otherwise, a pivot in every column means one solution, and a missing pivot means infinitely many.</li>
  <li>For RREF, also scale each pivot to 1 and clear the entries above it.</li>
</ol>"""],
             proofs=["P2-3"]),
        dict(id="s3",
             boxes=["Definition 3.1", "Definition 3.2", "Definition 3.3", "Theorem 3.1", "Theorem 3.2", "Theorem 3.3"],
             recipes=["""<ol class="recipe">
  <li><strong>Every solution of \\(Ax = b\\).</strong> Reduce \\([\\,A\\mid b\\,]\\) and check for a contradiction row. The free variables are the columns without a pivot. Write each pivot variable in terms of the free ones.</li>
  <li>Collect the answer as \\(x = x_p + t_1h_1 + \\dots + t_kh_k\\): one particular solution plus the null-space part (Theorem 3.1).</li>
  <li><strong>Null space.</strong> Solve \\(Ax = 0\\) the same way. Each free variable gives one null-space vector: set it to 1 and the other free variables to 0.</li>
  <li><strong>Is \\(b\\) in \\(\\mathcal C(A)\\)?</strong> Reduce \\([\\,A\\mid b\\,]\\). It is exactly when no contradiction row appears (Theorem 3.3).</li>
</ol>"""],
             proofs=["P3-1", "P3-2"]),
        dict(id="s4",
             note="Only the algebra rules are tagged here; computing inverses is in the lower-priority list.",
             boxes=["Theorem 4.1", "Theorem 4.2"],
             proofs=["P4-1", "P4-2"]),
    ],
    mistakes=[("s3", 2), ("s3", 1), ("s2", 2), ("s4", 2), ("s3", 3)],
    lower=[
        'Finding an inverse by Gauss–Jordan on \\([\\,A\\mid I\\,]\\), the \\(2\\times2\\) inverse formula, and elementary matrices (<a href="%s#s4">§4</a>: Definition 4.4, Theorem 4.3, proof <a href="%s#P4-3">P4.3</a>).' % (M, M),
        'The row way of computing \\(Ax\\) and the rule \\(A(x + y) = Ax + Ay\\) (<a href="%s#s1">§1</a>: Theorems 1.1–1.2). You use them constantly, but they are rarely asked about.' % M,
        'Why row operations keep the solutions, and why the RREF is unique (<a href="%s#s2">§2</a>: Theorems 2.1–2.2).' % M,
    ],
)
