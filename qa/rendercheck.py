#!/usr/bin/env python3
"""Read-only check: built page reference sections vs frontmatter, and references.html coverage."""
import re, html, glob
from pathlib import Path
import yaml
ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
mismatch = []
for f in sorted(glob.glob(str(ROOT/'content/**/*.md'), recursive=True)):
    t = Path(f).read_text(encoding='utf-8')
    _, front, _ = t.split('---\n', 2)
    meta = yaml.safe_load(front) or {}
    slug = meta['slug']; refs = meta.get('refs') or []
    page = SITE / f'{slug}.html'
    if not page.exists():
        mismatch.append((slug,'MISSING PAGE')); continue
    h = page.read_text(encoding='utf-8')
    m = re.search(r'<ol class="references">(.*?)</ol>', h, re.S)
    if not m:
        got = []
    else:
        got = re.findall(r'<a href="([^"]+)" rel="nofollow noopener">(.*?)</a>', m.group(1))
    exp = [(str(r.get('url','')), str(r.get('title',''))) for r in refs]
    got = [(html.unescape(u), html.unescape(ti)) for u,ti in got]
    if got != exp:
        mismatch.append((slug, len(exp), len(got), [x for x in exp if x not in got][:3], [x for x in got if x not in exp][:3]))
print('pages checked:', len(glob.glob(str(ROOT/'content/**/*.md'), recursive=True)))
print('reference-section mismatches:', len(mismatch))
for x in mismatch[:30]: print('  ', x)

# references.html coverage
rh = (SITE/'references.html').read_text(encoding='utf-8')
total = 0; exp_urls = set()
for f in glob.glob(str(ROOT/'content/**/*.md'), recursive=True):
    t = Path(f).read_text(encoding='utf-8')
    _, front, _ = t.split('---\n', 2)
    meta = yaml.safe_load(front) or {}
    total += len(meta.get('refs') or [])
    for r in meta.get('refs') or []: exp_urls.add(str(r.get('url','')))
rows = re.findall(r'<tr><td><a href="[^"]+\.html">[^<]+</a></td><td><a href="([^"]+)">', rh)
print('expected refs:', total, 'rendered rows:', len(rows), 'unique expected urls:', len(exp_urls), 'unique rendered urls:', len(set(rows)))
print('missing from references.html:', sorted(exp_urls - set(rows))[:20])
