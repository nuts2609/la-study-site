"""Checks for the exam-summary pages (modules/NN-summary.html).

A summary must not invent results, so this script verifies that:
  1. every definition/theorem box, every mistake and every drill outline on a summary
     appears verbatim in its module page (after undoing the link rewrite
     'NN-slug.html#X' -> '#X');
  2. every box carries an "In plain words" line;
  3. every link on a summary points to an existing file, and every '#id' to an existing id;
  4. the page has no code (pre/code blocks, library names) and none of the label
     words that leak_check.py bans (its LABELS list is reused here);
  5. the visible text contains no decimal numbers except theorem/section labels
     such as "Theorem 3.1", "P2.4", "E4.3", or lists like "Theorems 1.1–1.2" / "3.1 or 5.1";
  6. each module page, the home page (noscript list) and nav.js link to the summaries.

Run from the repo root:  .venv/bin/python scripts/verify/summary_check.py
Exits 0 when every check passes.
"""
import html
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from leak_check import LABELS  # noqa: E402  (constants only; leak_check runs nothing on import)

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
MOD = os.path.join(ROOT, "modules")

errors = []


def err(msg):
    errors.append(msg)


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def ids_in(s):
    return set(re.findall(r'\bid="([^"]+)"', s))


def visible_text(s):
    s = re.sub(r"<(script|style|noscript)\b.*?</\1>", " ", s, flags=re.S)
    s = re.sub(r"<[^>]+>", " ", s)
    return html.unescape(s)


module_pages = {}
for fn in sorted(os.listdir(MOD)):
    m = re.match(r"(\d\d)-(?!summary)[a-z0-9-]+\.html$", fn)
    if m:
        module_pages[m.group(1)] = fn

LABEL = re.compile(r"(Theorems?|Definitions?|Corollary|Corollaries|Lemma|Example|E|P|PP)\s?$")
CODE = re.compile(r"<pre\b|<code\b|numpy|\bnp\.|lstsq|scipy|sklearn|import\s", re.I)

total = dict(boxes=0, mistakes=0, drill=0, steps=0, links=0)
for n, fn in module_pages.items():
    slug = fn[:-5]
    spath = os.path.join(MOD, "%s-summary.html" % n)
    if not os.path.exists(spath):
        err("M%s: summary page missing" % n)
        continue
    S = read(spath)
    Mpage = read(os.path.join(MOD, fn))
    Mnorm = norm(Mpage)
    unlink = lambda frag: frag.replace('href="%s#' % fn, 'href="#')

    # 1-2. boxes verbatim, with a plain-words line
    for b in re.findall(r'<div class="callout (?:thm|def)">.*?\n</div>', S, re.S):
        total["boxes"] += 1
        if norm(unlink(b)) not in Mnorm:
            err("M%s: box not verbatim in module: %s" % (n, norm(visible_text(b))[:80]))
        if 'class="plain"' not in b:
            err("M%s: box without an 'In plain words' line: %s" % (n, norm(visible_text(b))[:80]))
    # mistakes verbatim
    mm = re.search(r'<ul class="mistakes">(.*?)</ul>', S, re.S)
    for li in re.findall(r"<li>.*?</li>", mm.group(1) if mm else "", re.S):
        total["mistakes"] += 1
        if norm(unlink(li)) not in Mnorm:
            err("M%s: mistake not verbatim: %s" % (n, norm(visible_text(li))[:80]))
    # drill outlines verbatim; step outlines must point at a real proof
    for m in re.finditer(r'<li data-src="(drill|steps)">\s*(<a href="[^"]+#([^"]+)">.*?)<ul>(.*?)</ul>', S, re.S):
        kind, head, pid, body = m.group(1), m.group(2), m.group(3), m.group(4)
        if 'id="%s"' % pid not in Mpage:
            err("M%s: outline for missing proof %s" % (n, pid))
        if kind == "drill":
            total["drill"] += 1
            if norm(body) not in Mnorm:
                err("M%s: drill outline %s not verbatim" % (n, pid))
        else:
            total["steps"] += 1

    # 3. links resolve
    for href in re.findall(r'href="([^"]+)"', S):
        if re.match(r"(https?:|mailto:)", href):
            continue
        total["links"] += 1
        path, _, frag = href.partition("#")
        target = os.path.normpath(os.path.join(MOD, path)) if path else spath
        if not os.path.exists(target):
            err("M%s: broken link %s" % (n, href))
            continue
        if frag and target.endswith(".html") and frag not in ids_in(read(target)):
            err("M%s: missing anchor %s" % (n, href))
    # every summary h2 section points at a real module section
    for sid in re.findall(r'<h2 id="(s\d+)"', S):
        if 'id="%s"' % sid not in Mpage:
            err("M%s: summary section %s has no module section" % (n, sid))

    # 4. banned words and code
    vis = visible_text(S)
    for cat, pat in LABELS:
        if pat.search(vis):
            err("M%s: %s" % (n, cat))
    hit = CODE.search(S)
    if hit:
        err("M%s: code '%s'" % (n, hit.group(0)))
    if 'class="tag-exam"' not in S:
        err("M%s: no Exam-relevant tag" % n)
    if 'id="lower"' not in S:
        err("M%s: no lower-priority list" % n)

    # 5. no decimals except labels (math included: KaTeX source is in the text)
    for m in re.finditer(r"(?<![\d.])\d+\.\d+(?![\d.])", vis):
        before = vis[max(0, m.start() - 14):m.start()]
        if LABEL.search(before) or re.search(r"\d+\.\d+\s?([–-]|or|and|,)\s?$", before):
            continue
        err("M%s: stray decimal '%s' after '%s'" % (n, m.group(0), before.strip()))

    # 6. links to the summary
    if 'href="%s-summary.html"' % n not in Mpage:
        err("M%s: module page does not link its summary" % n)

idx = read(os.path.join(ROOT, "index.html"))
nav = read(os.path.join(ROOT, "assets", "js", "nav.js"))
for n in module_pages:
    if 'href="modules/%s-summary.html"' % n not in idx:
        err("index.html noscript list lacks summary %s" % n)
if '"-summary.html"' not in nav or "card-sum" not in nav:
    err("nav.js does not build the home-card summary links")

print("summaries: %d | boxes %d, mistakes %d, drill outlines %d, step outlines %d, links %d"
      % (len(module_pages), total["boxes"], total["mistakes"], total["drill"], total["steps"], total["links"]))
if errors:
    print("SUMMARY CHECK FAILED (%d)" % len(errors))
    for e in errors:
        print("  -", e)
    sys.exit(1)
print("SUMMARY CHECK OK")
