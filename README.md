# Linear Algebra Study Site

A static study site: plain HTML/CSS/JS with no build step. KaTeX is stored locally in `assets/vendor/katex/`, so it also works offline.

## View locally
Open `index.html` in a browser. It works from `file://`.

## Deploy
Push to GitHub and enable **Pages → Deploy from branch → root**. The `.nojekyll` file at the root makes Pages serve the files unchanged.

## Verify the numbers on a page
```sh
python3 -m venv .venv && .venv/bin/pip install numpy pypdf
.venv/bin/python scripts/verify/m06_check.py
```
The script recomputes every number shown on Module 6 and checks each one against the value printed on the page. Exit code 0 means everything matches. The pages themselves contain no code: this verification is internal tooling only.

## Leak check (run after finishing every module, before committing)
```sh
.venv/bin/python scripts/verify/leak_check.py
```
This compares the site against the private reference material, which is kept locally and never committed. Every match must be fixed before you commit. The script reads that material in memory only. Its output lists only file paths, line numbers and match categories, never the matched text. It exits with code 2 if the reference folder is missing, which is the case on any fresh clone.

## Layout
- `modules/NN-slug.html`: one page per module.
- `assets/css/style.css`: the shared styles.
- `assets/js/nav.js`: the module list, header, table of contents and prev/next links.
- `assets/js/quiz.js` and `assets/js/proof.js`: the quiz and guided-proof components.
- `assets/js/demos/`: the interactive canvas demos.
- `scripts/verify/`: NumPy scripts that reproduce every number on each page.

The project rules are in `CLAUDE.md`.
