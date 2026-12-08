"""Generate modules/NN-summary.html from a spec + the module page.

Boxes, proof-drill outlines and mistakes are copied VERBATIM from the module page
(only in-page links '#X' are rewritten to 'slug.html#X'), so the summary contains no
new results. Recipes, section notes and the lower-priority list come from the spec.
Specs live in scripts/summaries/specs/specNN.py (one per module).

Usage, from the repo root:
    .venv/bin/python scripts/summaries/gen_summary.py            # all modules
    .venv/bin/python scripts/summaries/gen_summary.py 03 08      # some modules
Then run scripts/verify/summary_check.py and scripts/verify/leak_check.py, and print
each summary to PDF to check the page count.
"""
import re, sys, os, html, importlib.util

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
SPECDIR = os.path.join(HERE, "specs")


def load_spec(n):
    p = os.path.join(SPECDIR, "spec%s.py" % n)
    sp = importlib.util.spec_from_file_location("spec%s" % n, p)
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m.SPEC


def text(t):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", t))).strip()


def parse_module(path):
    s = open(path).read()
    secs = {}
    parts = re.split(r'(<h2[^>]*id="[^"]+"[^>]*>.*?</h2>)', s, flags=re.S)
    for i in range(1, len(parts), 2):
        h, body = parts[i], parts[i + 1]
        sid = re.search(r'id="([^"]+)"', h).group(1)
        toc = re.search(r'data-toc="([^"]+)"', h)
        title = re.sub(r'\s*<span class="tier[^"]*">.*?</span>', "", re.sub(r"^<h2[^>]*>|</h2>$", "", h)).strip()
        boxes = [(m.group(0)) for m in re.finditer(r'<div class="callout (?:thm|def)">.*?\n</div>', body, re.S)]
        mist = []
        mm = re.search(r'<ul class="mistakes">(.*?)</ul>', body, re.S)
        if mm:
            mist = re.findall(r"<li>.*?</li>", mm.group(1), re.S)
        secs[sid] = dict(title=title, toc=toc.group(1) if toc else None, boxes=boxes, mistakes=mist)
    drill = {}
    for m in re.finditer(r'<summary>(<a href="#([^"]+)">.*?)</summary>\s*<ul>(.*?)</ul>', s, re.S):
        drill[m.group(2)] = (m.group(1).strip(), m.group(3).strip())
    proofs = {}
    for m in re.finditer(r'<div class="proof" id="([^"]+)">\s*<div class="proof-claim"><p>(.*?)</p></div>', s, re.S):
        proofs[m.group(1)] = m.group(2).strip()
    return secs, drill, proofs


def relink(frag, slug):
    return re.sub(r'href="#', 'href="%s.html#' % slug, frag)


def box_label(b):
    m = re.search(r'<span class="ttl">(.*?)</span>', b, re.S)
    return text(m.group(1)) if m else text(b)[:60]


def find_box(sec, label, n):
    hits = [b for b in sec["boxes"] if box_label(b).startswith(label)]
    if len(hits) != 1:
        raise SystemExit("M%s: box '%s' matched %d times; labels: %s" % (n, label, len(hits), [box_label(b) for b in sec["boxes"]]))
    return hits[0]


TAG = '<span class="tag-exam">Exam-relevant</span>'


def build(n):
    S = load_spec(n)
    slug = S["slug"]
    secs, drill, proofs = parse_module(os.path.join(ROOT, "modules", slug + ".html"))
    out = []
    w = out.append
    w('<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
      '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
      '<title>Module %s · Exam summary — Linear Algebra Study</title>\n'
      '<link rel="stylesheet" href="../assets/vendor/katex/katex.min.css">\n'
      '<link rel="stylesheet" href="../assets/css/style.css">\n'
      '<script defer src="../assets/vendor/katex/katex.min.js"></script>\n'
      '<script defer src="../assets/vendor/katex/auto-render.min.js"></script>\n'
      '<script defer src="../assets/js/nav.js"></script>\n'
      '<script defer src="../assets/js/site.js"></script>\n'
      '</head>\n<body class="summary-page" data-root="../" data-module="%s" data-page="summary">\n'
      '<div class="layout">\n<aside class="toc" id="toc" aria-label="Sections"></aside>\n<main class="summary">\n'
      '<noscript><p class="callout warn">JavaScript is off: math shows as raw LaTeX. '
      '<a href="../index.html">Back to all modules</a>.</p></noscript>\n\n' % (n, n))
    w('<p class="module-kicker">Module %s · Exam summary</p>\n' % n)
    w('<h1>%s: exam summary</h1>\n' % S["title"])
    w('<p class="lead">%s</p>\n\n' % S["intro"])
    w('<div class="callout note summary-key">\n  <p><strong>How to use this page.</strong> '
      'Revise the topics tagged %s first. Each box is copied from the module with its '
      '<strong>In plain words</strong> line. Say each proof aloud from its outline, then check it against '
      'the full guided proof it links to. Lower-priority topics come last.</p>\n  <p class="sum-back">Full module: '
      '<a href="%s.html">Module %s · %s</a>.</p>\n</div>\n\n' % (TAG, slug, n, S["title"]))
    for sec in S["sections"]:
        sid = sec["id"]
        M = secs[sid]
        toc = sec.get("toc") or M["toc"]
        w('<!-- ===== %s -->\n<h2 id="%s"%s>%s %s</h2>\n' % (sid, sid, (' data-toc="%s"' % toc) if toc else "", M["title"], TAG))
        note = sec.get("note")
        w('<p class="sec-src">%s<a href="%s.html#%s">Full section →</a></p>\n' % ((note + " ") if note else "", slug, sid))
        if sec.get("boxes"):
            w("<h3>Definitions &amp; theorems</h3>\n")
            for lab in sec["boxes"]:
                w(relink(find_box(M, lab, n), slug) + "\n")
        if sec.get("recipes"):
            w("<h3>%s</h3>\n" % sec.get("recipes_title", "Key formulas &amp; recipes"))
            for r in sec["recipes"]:
                w(r.strip() + "\n")
        if sec.get("proofs"):
            w('<h3>Proofs to reproduce</h3>\n<ul class="outlines">\n')
            for pid in sec["proofs"]:
                if isinstance(pid, tuple):          # (id, title html, [bullets]) written from the proof's steps
                    pid, ttl, bullets = pid
                    if pid not in proofs:
                        raise SystemExit("M%s: no proof %s" % (n, pid))
                    head = '<a href="%s.html#%s">%s</a> %s' % (slug, pid, pid.replace("-", "."), ttl)
                    body = "".join("<li>%s</li>" % b for b in bullets)
                    w('  <li data-src="steps">%s\n    <ul>%s</ul></li>\n' % (head, body))
                else:
                    if pid not in drill:
                        raise SystemExit("M%s: no drill outline for %s" % (n, pid))
                    head, body = drill[pid]
                    w('  <li data-src="drill">%s\n    <ul>%s</ul></li>\n' % (relink(head, slug), relink(body, slug)))
            w("</ul>\n")
        w("\n")
    w('<h2 id="mistakes" data-toc="Common mistakes">Most common mistakes</h2>\n<ul class="mistakes">\n')
    for sid, i in S["mistakes"]:
        w("  " + relink(secs[sid]["mistakes"][i], slug) + "\n")
    w("</ul>\n\n")
    w('<h2 id="lower" data-toc="Lower priority">Lower priority</h2>\n<p class="sec-src">%s</p>\n<ul class="lower">\n'
      % S.get("lower_intro", "Worth a read if time allows, but not needed for the tagged topics above."))
    for item in S["lower"]:
        w("  <li>%s</li>\n" % item)
    w('</ul>\n\n<nav class="pager" id="pager" aria-label="Summaries"></nav>\n</main>\n</div>\n</body>\n</html>\n')
    path = os.path.join(ROOT, "modules", "%s-summary.html" % n)
    open(path, "w").write("".join(out))
    print("wrote", os.path.relpath(path, ROOT), "sections", len(S["sections"]), "mistakes", len(S["mistakes"]), "lower", len(S["lower"]))


if __name__ == "__main__":
    wanted = sys.argv[1:] or sorted(f[4:6] for f in os.listdir(SPECDIR) if re.match(r"spec\d\d\.py$", f))
    for n in wanted:
        build(n)
