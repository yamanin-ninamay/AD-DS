#!/usr/bin/env python3
"""Accurate read-only inline-link extraction with balanced parentheses."""
import re
from pathlib import Path
from urllib.parse import urlparse
from collections import defaultdict
import yaml

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
RESEARCH = ROOT / "research"

def inline_urls(body):
    out = []
    i = 0
    while True:
        j = body.find("](", i)
        if j < 0:
            break
        k = j + 2
        if k >= len(body) or body[k] not in "h":  # only http(s)
            i = k
            continue
        depth = 0
        m = k
        while m < len(body):
            c = body[m]
            if c == "(":
                depth += 1
            elif c == ")":
                if depth == 0:
                    break
                depth -= 1
            elif c.isspace():
                # markdown title after space is allowed but we only want the url
                if depth == 0:
                    break
            m += 1
        url = body[k:m]
        if url.startswith("http"):
            out.append(url)
        i = m + 1
    return out

ALL_URL_RE = re.compile(r"https?://[^\s)\]>,;]+")
files = sorted(CONTENT.rglob("*.md"))
fm_urls_all, inline_urls_all = set(), set()
fm_by_file, inline_by_file = {}, {}
nd_by_domain = defaultdict(int)
nd_examples = defaultdict(list)

for p in files:
    text = p.read_text(encoding="utf-8")
    _, front, body = text.split("---\n", 2)
    meta = yaml.safe_load(front) or {}
    refs = meta.get("refs") or []
    rel = str(p.relative_to(ROOT))
    fu = set()
    for ref in refs:
        u = str(ref.get("url", ""))
        fm_urls_all.add(u); fu.add(u)
        d = str(ref.get("date", "")).strip().lower()
        if d in ("n.d.", "n.d", "nd", "unknown", "?", "tbd", "todo"):
            dom = urlparse(u).netloc.lower()
            nd_by_domain[dom] += 1
            if len(nd_examples[dom]) < 5:
                nd_examples[dom].append((rel, ref.get("title")))
    fm_by_file[rel] = fu
    iu = set(inline_urls(body))
    inline_urls_all |= iu
    inline_by_file[rel] = iu

print("=== INLINE URLs NOT IN ANY FRONTMATTER ===", len(inline_urls_all - fm_urls_all))
for u in sorted(inline_urls_all - fm_urls_all):
    print("  INLINE-ONLY:", u)
print("\n=== FRONTMATTER URLs NEVER INLINE-CITED ANYWHERE ===", len(fm_urls_all - inline_urls_all))
for u in sorted(fm_urls_all - inline_urls_all):
    print("  FM-ONLY:", u)

print("\n=== PER-FILE count with inline URLs not in that file's FM ===", sum(1 for r,iu in inline_by_file.items() if iu - fm_by_file[r]))
print("=== PER-FILE count with FM refs never inline-cited in that file ===", sum(1 for r,fu in fm_by_file.items() if fu - inline_by_file[r]))
print("  files where FM has refs but body has ZERO inline links:", [r for r in inline_by_file if not inline_by_file[r]])

print("\n=== n.d. BY DOMAIN ===")
for dom, c in sorted(nd_by_domain.items(), key=lambda x:-x[1]):
    print(f"  {c:4d}  {dom}")
    for e in nd_examples[dom]: print("        ", e)

# Research URLs
research_all = set()
for rp in sorted(RESEARCH.glob("*.md")):
    research_all |= set(ALL_URL_RE.findall(rp.read_text(encoding="utf-8")))
def norm(u): return u.rstrip("/").strip()
rn = set(norm(u) for u in research_all)
def norm2(u):
    u = norm(u)
    # treat /rfc/rfc4120.html and /rfc/rfc4120 as same, ?redirectedfrom as same
    u = u.replace("/rfc4120.html", "/rfc4120")
    u = u.split("?")[0]
    return u
rn2 = set(norm2(u) for u in research_all)
missing = [u for u in fm_urls_all if norm2(u) not in rn2]
print("\n=== FM URLs ABSENT FROM ALL RESEARCH (normalized) ===", len(missing))
for u in sorted(missing):
    print("  ", u)
