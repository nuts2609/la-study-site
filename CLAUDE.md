# Linear Algebra Study Site — Project Rules

## Purpose
Self-study site for a university linear algebra course (vector spaces → least squares →
constrained LS → SVD). It teaches concepts and techniques; it is NOT a homework-answer site.

## Content integrity (highest priority)
- `reference/` holds the official homework booklets. Read them only to learn which topics
  and skills to cover.
- NEVER reproduce homework wording, numbers, datasets, matrices, point lists, knot
  locations, or parameter values anywhere: pages, code, comments, commit messages, notes.
  No close paraphrase, and no copying a problem's framing/sub-question sequence.
- Use PARALLEL problems: same skill, different data, dimensions, model, and framing.
  Changing only the numbers is not enough. A worked solution must not be usable as a
  step-by-step template for a specific homework item.
- Teach proofs as general textbook theorems via guided walkthroughs, not as filled-in
  answers to a booklet instance. For discussion-style items, teach the idea with examples;
  don't write the essay answer.
- Never put "Homework", problem numbers, course codes, deadlines, or booklet text on the
  site.
- Every number on a page must be reproducible by `scripts/verify/mNN_check.py`.
- Leak check after finishing EVERY module (and after any later edit to a module): run
  `.venv/bin/python scripts/verify/leak_check.py` and fix every match (replace the material
  with new parallel content, then re-run) until it prints LEAK CHECK CLEAN / exits 0 —
  before the user commits. Do not dismiss a match as "probably generic" without changing it.
- The leak checker reads `reference/` into memory only. Never modify it (or write any other
  tool) to print, log, cache, or save booklet text or values — its output must stay limited
  to file paths, line numbers, categories and counts. Never write extracted booklet text to
  any file inside the repo; if a scratch copy is ever unavoidable, keep it outside the repo
  and delete it right after.

## Coverage & emphasis
- `notes/coverage.md` maps every booklet problem (HW1 P1–P11, HW2 P1–P15 — 26 rows) to
  the module section(s) that teach it, plus a per-lettered-part audit and a build
  checklist. Keep it current. `notes/` is gitignored and must never be published/linked.
- Every topic gets the full template — no light summaries:
  Intuition → Definitions & theorems → Guided proof walkthrough(s) → Worked examples →
  Quiz → "Explain it out loud" prompts → Common mistakes. (No code step — see below.)
- Depth tiers:
  - Standard (HW1-only topics): 2–3 worked examples, ~6 quiz Qs, 3 explain-aloud
    prompts, ≥3 common mistakes.
  - Extra ★ (HW2 topics, and any topic shared by HW1 and HW2): 3–4 worked examples,
    ~10–12 quiz Qs, 6+ explain-aloud prompts, ≥5 common mistakes, interactive demo
    prioritized.
  - ★ topics: LS in practice (line fits, piecewise-linear with knots, over/underfitting &
    validation); LS classification (regularized binary, one-vs-all, comparison with
    logistic regression/SVM); multi-objective/weighted LS; ridge regularization;
    constrained LS (equality/KKT, nonnegativity & complementary slackness, portfolio);
    SVD (computation, orthogonal columns, augmented matrices & regularization,
    Eckart–Young, LSI, Procrustes).
- Verbal-proof priority (extra care; each proof ends with a "60-second verbal version"):
  1. HW2: KKT derivation for equality-constrained LS; singular values of [A; βI];
     Eckart–Young; Procrustes (centroids + R = UVᵀ).
  2. HW1: dimension arguments; direct-sum characterization; Grassmann formula;
     normal equations; projection-matrix properties.
- Status: all ten modules (01–10) are built, each with an exam summary page (see "Exam
  summary pages"). Further work is edits to existing modules, and each edit still needs
  its check script, the summary regeneration + summary check, the leak check and the
  Chrome test.

## Definition of done (per module)
All template blocks present at tier counts; no code snippets or code blocks on the page;
`scripts/verify/mNN_check.py` passes with every worked-example and quiz number in its
EXPECTED table; coverage audit ticked for every lettered part mapped to the module;
`scripts/verify/leak_check.py` clean (exit 0);
KaTeX/nav/quizzes/proofs/demos work from file:// at desktop and ~400px widths;
the plain-language pass (see "Plain-language style") is done.

## Tech (from SPEC.md)
- Plain HTML/CSS/JS. No build tools, bundlers, frameworks, npm. Pages must open from
  file:// — no fetch() of local files; quiz data lives inline in the page.
- One page per module: `modules/NN-slug.html`. Shared `assets/css/style.css`. Nav comes
  from the MODULES array in `assets/js/nav.js` (update it when adding a module). Shared
  components: `quiz.js`, `proof.js`, `site.js`; demos in `assets/js/demos/`, no libraries.
- Relative paths only (GitHub Pages subpath). `.nojekyll` at root.

## Math
- KaTeX only (vendored in `assets/vendor/katex/`), auto-render with `\( \)` inline and
  `$$ $$` display. No MathJax, no equation images.
- Notation: vectors x, b; matrices uppercase; transpose `A^T`; column space
  `\mathcal{C}(A)`; norms `\|x\|_2`.

## No code on the site
- Pages contain NO Python/NumPy (or any other programming-language) code: no snippets,
  no `<pre>`/`<code>` blocks, no "Python / NumPy" template step, no copy buttons, and no
  library function names in prose, quizzes or mistakes (e.g. write "an SVD-based solver"
  or "solve the system with QR", not `np.linalg.lstsq`). Numerical ideas are taught with
  math and worked computations.
- Do not re-add code-block CSS/JS (`pre`/`code` styles, `.copy-btn`, `.out`).

## Internal verification (required, never shown on the site)
- Before finalizing ANY worked example or quiz answer, compute/check its numbers with a
  Python script under `scripts/verify/` (one per module: `mNN_check.py`). Write the number
  on the page only after the script produces it.
- Add every number the page shows to the script's EXPECTED table (value + displayed
  precision) so the script asserts page ↔ computation agreement; it must exit 0.
- Script conventions: Python 3 + NumPy; prefer `np.linalg.lstsq`/QR over explicit
  inverses; seed randomness with `np.random.default_rng(seed)` (or use frozen literal
  data); exact arithmetic (`fractions`) where a reference answer is needed.
- `scripts/verify/` is tooling only: never link to it or quote it on the site.

## Plain-language style (all modules)
- Applies to every module (01–10 all follow it) and to every new section or later edit.
- Audience: a student meeting the topic for the first time, who may have skipped the
  lectures. Plain words first, notation second. Formal statements stay exact; plain
  wording is added, not substituted.
- Learn from scratch: each module opens with a plain on-ramp. Its organisation note
  lists prerequisites, each linked to the earlier module and section that teaches it, and
  explains notation in words.
- No untaught prerequisites: don't rely on an idea that no earlier module teaches. If a
  page must use one, explain it in one plain sentence where it first appears and link to
  where it is covered (e.g. Module 06's note on eigenvalues, linking to Module 09 §0).
- Every definition/theorem callout is followed by an "In plain words:" line (1–2 short
  sentences, few or no symbols).
- Define each technical term in everyday words the first time it appears on the page.
  When a named result is used (AM–GM, Bessel, Weyl, Grassmann, …), say in one plain
  sentence what it states.
- One idea per sentence; aim for ≤ 25 words; active voice. No "clearly", "obviously",
  "trivially". At most ~2 inline formulas per sentence; say what a symbol means when it
  first appears in a section.
- Intuition opens with a concrete everyday picture or analogy before any formula.
- Worked examples: one short sentence before each computation step saying what we are
  doing and why.
- Proof "why" notes, quiz explanations and 60-second verbal versions use conversational
  wording a classmate would follow.
- Plain-language pass before finishing a module: reread Intuition, "In plain words" lines,
  proof why-notes, example step lead-ins and quiz explanations; fix undefined jargon,
  sentences over ~25 words, and formula-heavy prose.

## Module build checklist (every module; a short "continue with Module N" prompt is enough)
- Scope from `notes/coverage.md`: the rows and lettered parts mapped to the module. Read the
  booklet only for topic scope; pick settings unlike the booklet's framing (no
  exam/grade/student tables, no copied documents, point sets or sub-question order).
- Leak-test every small-integer matrix, vector, point list and term list on a scratch file
  (outside the repo) before using it, in every orientation it may appear (rows, columns,
  transposed, in JS). Reword standard textbook sentences: the checker flags 7-word phrases.
- Write `scripts/verify/mNN_check.py` first; put every page value in EXPECTED; exit 0.
  Then audit: every decimal on the page must appear as a literal in the script.
  Theorem/section labels such as "7.1" look like decimals to the audit; they are not
  numbers and need not be in the script.
- Page hygiene: tables in `.table-wrap`; no long inline-math runs of numbers or point lists
  (use plain text or one math run per item so they wrap at 400 px).
- Integration: set the module `ready: true` in `nav.js`; add it to the `index.html`
  noscript list; turn "coming soon" mentions in earlier modules into links (link-only edit,
  then re-run the leak check); add the module's sub-part audit to `notes/coverage.md` and
  tick its checklist rows.
- Testing: headless Chrome from file:// at desktop width and in a 400 px iframe (quizzes,
  proofs, demos, KaTeX errors, horizontal overflow); screenshot the demos into the
  scratchpad; delete temporary test pages afterwards.
- Final report: what was built (counts per section), verification results, any data
  replaced after leak-check hits, files touched, and what the plain-language pass
  changed. Do not commit.

## Exam summary pages
- `modules/NN-summary.html` (one per module) are generated, never hand-edited:
  `.venv/bin/python scripts/summaries/gen_summary.py [NN ...]` builds them from the module
  page plus `scripts/summaries/specs/specNN.py`.
- Boxes, verbal-drill outlines and mistakes are copied verbatim from the module. Recipes,
  section notes, step outlines (for proofs not in the drill) and the lower-priority list
  are written in the spec and may only restate module content: no new results, no
  numeric examples.
- Topics in the homework get the "Exam-relevant" tag; the rest go in "Lower priority".
  Never mention homework, problem numbers, the course code or the exam date.
- After ANY module edit: regenerate the summaries, then run
  `scripts/verify/summary_check.py` (must print SUMMARY CHECK OK) and the leak check.
- Print target: A4, two columns, at most 2 pages (06, 08 and 09 need 3). Check by printing
  to PDF with headless Chrome. If a page runs over, shorten spec wording before dropping
  exam-relevant material.
- Summaries are not in the nav MODULES list or the module pager. They are linked from
  the module page (`.summary-link` under the lead), the home cards (nav.js) and the
  index.html noscript list.

## Repo hygiene
- NEVER commit `reference/` or `notes/` (both gitignored; never force-add).
- No secrets, personal info, or student names/IDs.
