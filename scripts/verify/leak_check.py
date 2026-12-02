#!/usr/bin/env python3
"""Leak check: make sure no homework-booklet content has crept into the site.

Usage:
    .venv/bin/python scripts/verify/leak_check.py            # scan the whole repo
    .venv/bin/python scripts/verify/leak_check.py PATH ...   # scan specific files/dirs

Exit code: 0 = clean, 1 = matches found (fix them before committing), 2 = setup error.

Privacy guarantees (do not weaken these when editing this file):
  * The booklet PDFs in reference/ are read into memory only. Their text is never
    written to disk, and this file contains no booklet values.
  * Output contains only site file paths, line numbers, match categories and counts.
    The matched text itself is NEVER printed, because it would be booklet text.
    Open the reported line to see what matched.

What counts as a match:
  numbers   a run of >= 4 numbers from the booklets (e.g. a data vector or matrix rows)
            appearing in the same order in a site file; also runs of 3 that include a
            decimal. Values are compared ignoring sign. Evenly spaced runs (grids such as
            0 1 2 3 or 0 0.5 1 1.5) and runs with <= 2 distinct values are ignored as generic.
  decimal   a booklet number with >= 2 decimal places appearing anywhere.
  phrase    7 consecutive words shared with the booklets (wording reproduction).
  label     "Homework", HW-numbers, course codes, deadlines, problem numbers, "booklet"
            in published files (rule files and notes/ are exempt from this category only).
"""
import bisect
import html
import logging
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REFERENCE = ROOT / "reference"
SCAN_SUFFIXES = {".html", ".htm", ".js", ".py", ".md", ".css", ".txt", ".json", ".svg"}
SKIP_DIRS = {"reference", ".venv", "vendor", ".git", "__pycache__", "node_modules"}
LABEL_EXEMPT = {"CLAUDE.md", "SPEC.md", "leak_check.py"}   # rule files mention these words
LABEL_EXEMPT_DIRS = {"notes"}                               # private, never published

NUM = r"-?\d+(?:\.\d+)?"
TOKEN = re.compile(rf"{NUM}|[^\d\s,;:&\-.()\[\]{{}}\\|/=+*<>]+")
LABELS = [
    ("label: homework", re.compile(r"home\s*work", re.I)),
    ("label: HW number", re.compile(r"\bHW\s?\d", re.I)),
    ("label: course code", re.compile(r"\bMATH\s?\d{4}\b", re.I)),
    ("label: deadline", re.compile(r"\bdeadline|\bdue\s+(date|on|by)\b", re.I)),
    ("label: problem number", re.compile(r"\bproblem\s+\d", re.I)),
    ("label: booklet", re.compile(r"\bbooklet", re.I)),
]
PHRASE_LEN = 7


# ----------------------------------------------------------------- text handling
def normalize(text):
    """Strip tags and LaTeX commands but keep every newline, so offsets map to lines."""
    text = re.sub(r"<[^>]*>", lambda m: " " + "\n" * m.group(0).count("\n"), text)
    text = html.unescape(text).replace("−", "-").replace("–", "-")
    return re.sub(r"\\[a-zA-Z]+", " ", text)


def canon(tok):
    return repr(abs(float(tok)))


def number_runs(text):
    """Yield runs of consecutive numeric tokens as lists of (canonical value, offset)."""
    run = []
    for m in TOKEN.finditer(text):
        if re.fullmatch(NUM, m.group(0)):
            run.append((canon(m.group(0)), m.start()))
        else:
            if run:
                yield run
            run = []
    if run:
        yield run


def is_generic(window):
    vals = [float(v) for v in window]
    if len(set(vals)) <= 2:
        return True
    steps = {round(b - a, 9) for a, b in zip(vals, vals[1:])}
    return len(steps) == 1                      # evenly spaced grid / index row


def windows(run, k):
    for i in range(len(run) - k + 1):
        yield tuple(v for v, _ in run[i:i + k]), run[i][1]


def has_decimal(window):
    return any(not float(v).is_integer() for v in window)


def line_of(starts, offset):
    """1-based line number; `starts` holds the offset just after each newline."""
    return bisect.bisect_right(starts, offset) + 1


# ----------------------------------------------------------------- booklet features
def booklet_features():
    try:
        from pypdf import PdfReader
    except ImportError:
        sys.exit("leak_check: pypdf is missing. Install it with  .venv/bin/pip install pypdf")
    logging.getLogger("pypdf").setLevel(logging.ERROR)
    pdfs = sorted(REFERENCE.glob("*.pdf"))
    if not pdfs:
        print(f"leak_check: no PDFs found in {REFERENCE} — cannot run the check.", file=sys.stderr)
        sys.exit(2)
    text = normalize("\n".join(page.extract_text() or ""
                               for pdf in pdfs for page in PdfReader(pdf).pages))
    feats = {"run4": set(), "run3": set(), "decimal": set(), "phrase": set()}
    for run in number_runs(text):
        for w, _ in windows(run, 4):
            if not is_generic(w):
                feats["run4"].add(w)
        for w, _ in windows(run, 3):
            if has_decimal(w) and not is_generic(w):
                feats["run3"].add(w)
    feats["decimal"] = {canon(d) for d in re.findall(r"(?<![\d.])\d+\.\d{2,}(?![\d.])", text)}
    words = re.findall(r"[a-z]+", text.lower())
    feats["phrase"] = {" ".join(words[i:i + PHRASE_LEN]) for i in range(len(words) - PHRASE_LEN + 1)}
    del text, words                               # nothing booklet-derived outlives this call
    return len(pdfs), feats


# ----------------------------------------------------------------- scanning
def site_files(args):
    targets = [Path(a).resolve() for a in args] or [ROOT]
    for t in targets:
        files = [t] if t.is_file() else sorted(t.rglob("*"))
        for f in files:
            rel = f.relative_to(ROOT) if f.is_relative_to(ROOT) else f
            if f.is_file() and f.suffix.lower() in SCAN_SUFFIXES \
                    and not SKIP_DIRS.intersection(rel.parts[:-1]):
                yield f, rel


def scan(path, rel, feats):
    raw = path.read_text(encoding="utf-8", errors="ignore")
    text = normalize(raw)
    starts = [m.end() for m in re.finditer("\n", text)]
    hits = set()                                   # (line, category) — never the text
    for run in number_runs(text):
        for w, off in windows(run, 4):
            if w in feats["run4"]:
                hits.add((line_of(starts, off), "numbers: booklet run of 4+ values"))
        for w, off in windows(run, 3):
            if w in feats["run3"]:
                hits.add((line_of(starts, off), "numbers: booklet run of 3 values incl. a decimal"))
        for v, off in run:
            if v in feats["decimal"]:
                hits.add((line_of(starts, off), "decimal: booklet value with 2+ decimals"))
    words = [(m.group(0), m.start()) for m in re.finditer(r"[a-z]+", text.lower())]
    for i in range(len(words) - PHRASE_LEN + 1):
        if " ".join(w for w, _ in words[i:i + PHRASE_LEN]) in feats["phrase"]:
            hits.add((line_of(starts, words[i][1]), f"phrase: {PHRASE_LEN} words shared with a booklet"))
    if path.name not in LABEL_EXEMPT and not LABEL_EXEMPT_DIRS.intersection(rel.parts):
        raw_starts = [m.end() for m in re.finditer("\n", raw)]
        for cat, pat in LABELS:
            for m in pat.finditer(raw):
                hits.add((line_of(raw_starts, m.start()), cat))
    return sorted(hits)


def main(argv):
    n_pdf, feats = booklet_features()
    print(f"leak_check: read {n_pdf} booklet PDF(s) into memory "
          f"({len(feats['run4'])} number runs, {len(feats['run3'])} short decimal runs, "
          f"{len(feats['decimal'])} decimals, {len(feats['phrase'])} phrases)")
    total, n_files = 0, 0
    for path, rel in site_files(argv):
        n_files += 1
        for line, cat in scan(path, rel, feats):
            total += 1
            print(f"  {rel}:{line}  {cat}")
    print(f"scanned {n_files} file(s)")
    if total:
        print(f"LEAK CHECK FAILED: {total} match(es). Open each location and replace the "
              "material with new parallel content, then re-run.")
        return 1
    print("LEAK CHECK CLEAN")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
