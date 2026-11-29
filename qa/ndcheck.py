#!/usr/bin/env python3
"""Check whether n.d. date fields are genuinely unknown vs discoverable from research inventories."""
import re, glob
from pathlib import Path
from urllib.parse import urlparse
import yaml
ROOT = Path(__file__).resolve().parent.parent

def norm(u):
    u = u.strip().rstrip('.,')
    u = u.split('?')[0].rstrip('/')
    return u.lower()

# research inventory: rows | n | title | author | url | topic | date |
inv = {}
for rp in sorted((ROOT/'research').glob('*.md')):
    for line in rp.read_text(encoding='utf-8').splitlines():
        if not line.startswith('|'): continue
        cells = [c.strip() for c in line.strip('|').split('|')]
        if len(cells) < 5: continue
        url = None; date = None
        for c in cells:
            if c.startswith('http') and 'learn.microsoft' in c or c.startswith('http') and 'rfc-editor' in c or c.startswith('http') and 'bloodhound' in c or c.startswith('http') and 'github' in c:
                if url is None: url = c
            if re.search(r'20\d\d-\d\d', c) and url and c != url:
                date = c
        if url and date:
            inv[norm(url)] = date

nd_total = 0; nd_with_known = 0; nd_bydomain = {}
examples = []
for f in sorted(glob.glob(str(ROOT/'content/**/*.md'), recursive=True)):
    t = Path(f).read_text(encoding='utf-8')
    _, front, _ = t.split('---\n',2)
    meta = yaml.safe_load(front) or {}
    for i, r in enumerate(meta.get('refs') or []):
        if str(r.get('date','')).strip().lower() not in ('n.d.','n.d'): continue
        nd_total += 1
        u = str(r.get('url',''))
        d = urlparse(u).netloc.lower()
        nd_bydomain[d] = nd_bydomain.get(d,0)+1
        if norm(u) in inv:
            nd_with_known += 1
            if len(examples) < 25:
                examples.append((str(Path(f).relative_to(ROOT)), i, r.get('title'), inv[norm(u)]))
print('total n.d. refs:', nd_total)
print('n.d. refs whose URL has an explicit date in a research inventory:', nd_with_known)
print('n.d. by domain:', nd_bydomain)
for e in examples: print('  ', e)
