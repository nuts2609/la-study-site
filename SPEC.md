TECH: Static site in plain HTML/CSS/JavaScript, no build tools, so it opens
directly in a browser. Multi-page (one page per module) with a shared
stylesheet and navigation. KaTeX for math. Deployable to GitHub Pages.
Never commit the reference/ folder.

NO CODE ON THE SITE: modules contain no Python/NumPy (or other programming-
language) code snippets or code blocks. Numerical topics are taught with math
and worked computations. Every number in a worked example or quiz answer is
still checked internally, before it is finalized, by a Python script in
scripts/verify/ that is never shown or linked on the site.

COVERAGE & EMPHASIS:
- Coverage: every problem in both reference booklets (HW1 P1–P11, HW2 P1–P15)
  is mapped to the module/section that teaches it in notes/coverage.md
  (local only, gitignored, never published). Nothing may be left unmapped.
- Full treatment: every topic gets intuition, theorems, guided proof
  walkthroughs, worked examples, a quiz, and "explain it out loud" prompts.
  No topic is summarized lightly.
- HW2 topics (and topics shared by HW1 and HW2) get extra depth: 3–4 worked
  examples, ~10–12 quiz questions, 6+ explain-out-loud prompts, priority for
  interactive demos. These are: LS in practice (line fits, piecewise-linear/
  knots, over/underfitting & validation); LS classification (regularized
  binary, one-vs-all, vs logistic regression/SVM); multi-objective/weighted
  LS; constrained LS (equality/KKT, nonnegativity/complementary slackness,
  portfolio); SVD (computation, orthogonal columns, augmented matrices &
  regularization, Eckart–Young, LSI, Procrustes).
- Verbal proofs get extra attention. HW2 first: KKT derivation,
  augmented-matrix singular values, Eckart–Young, Procrustes. Then HW1:
  dimension arguments, direct sums, Grassmann formula, normal equations,
  projection matrices.