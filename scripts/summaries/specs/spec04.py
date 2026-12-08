M = "04-linear-maps-determinants.html"
SPEC = dict(
    slug="04-linear-maps-determinants",
    title="Linear Maps &amp; Determinants",
    intro="Three skills carry this module: kernel and range through a matrix, determinants as an invertibility test, and recurrences for tridiagonal families.",
    sections=[
        dict(id="s1",
             boxes=["Definition 1.1", "Theorem 1.1", "Definition 1.2"],
             recipes=["""<ol class="recipe">
  <li><strong>Linear or not?</strong> Quick reject first: if \\(T(0)\\ne0\\), it is not linear. Otherwise check \\(T(au + bv) = a\\,T(u) + b\\,T(v)\\) for <em>general</em> \\(u, v, a, b\\). To disprove, give one concrete failing case.</li>
  <li><strong>Matrix of \\(T\\).</strong> The images of the input basis vectors, in output coordinates, go in as <em>columns</em>. Keep one coefficient order.</li>
</ol>"""],
             proofs=["P1-1", "P1-2", "P1-3"]),
        dict(id="s2",
             boxes=["Definition 2.1", "Theorem 2.1", "Theorem 2.4"],
             recipes=["""<ol class="recipe">
  <li><strong>Kernel:</strong> build the matrix \\(M\\) of \\(T\\) and find \\(\\mathcal N(M)\\). Turn each special solution back into an object of \\(V\\) (a polynomial, a matrix).</li>
  <li><strong>Range:</strong> note the pivot <em>positions</em>. The images \\(T(v_j)\\) of those input basis vectors form a basis of the range (Theorem 2.4).</li>
  <li><strong>Check</strong> with rank–nullity: \\(\\dim V\\) = nullity + rank, using the <em>input</em> space.</li>
</ol>"""],
             proofs=["P2-1", "P2-3"]),
        dict(id="s3",
             boxes=["Definition 3.1", "Theorem 3.1", "Theorem 3.3"],
             recipes=["""<ol class="recipe">
  <li><strong>Large determinant:</strong> eliminate to triangular form. Multiply the diagonal entries, and flip the sign once per row swap.</li>
  <li><strong>Invertible?</strong> Check \\(\\det A\\ne0\\) (Theorem 3.3). With a parameter, solve \\(\\det A = 0\\) for the bad values.</li>
</ol>"""],
             proofs=["P3-2"]),
        dict(id="s4",
             boxes=["Definition 4.1", "Theorem 4.1", "Theorem 4.2"],
             recipes=["""<ol class="recipe">
  <li>Start with \\(D_0 = 1\\) and \\(D_1 = a_1\\). Then \\(D_n = a_nD_{n-1} - b_{n-1}c_{n-1}D_{n-2}\\). Check the sign with \\(D_2 = a_1a_2 - b_1c_1\\).</li>
  <li><strong>Constant diagonals:</strong> solve \\(r^2 - \\alpha r + \\beta = 0\\). Write \\(D_n = Ar_1^{\\,n} + Br_2^{\\,n}\\), or \\((A + Bn)r^n\\) for a double root. Fit \\(A, B\\) from \\(D_0\\) and \\(D_1\\). Size \\(n\\) is invertible exactly when \\(D_n\\ne0\\).</li>
</ol>"""],
             proofs=["P4-1", "P4-3"]),
    ],
    mistakes=[("s1", 0), ("s2", 1), ("s4", 0), ("s4", 1)],
    lower=[
        '\\(T\\) is one-to-one exactly when \\(\\ker T = \\{0\\}\\) (<a href="%s#s2">§2</a>: Theorem 2.2, proof <a href="%s#P2-2">P2.2</a>).' % (M, M),
        'Strict diagonal dominance implies invertibility (<a href="%s#s4">§4</a>: Theorem 4.3, proof <a href="%s#P4-2">P4.2</a>).' % (M, M),
    ],
)
