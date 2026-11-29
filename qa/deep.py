#!/usr/bin/env python3
"""Deeper read-only analysis: inline vs frontmatter, n.d. categorization, search-only URLs, utility pages."""
import re
from pathlib import Path
from urllib.parse import urlparse
from collections import defaultdict
import yaml

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
RESEARCH = ROOT / "research"

MD_LINK_RE = re.compile(r"(?<!!)\[([^\]]+)\]\((https?://[^)\s]+)\)")
ALL_URL_RE = re.compile(r"https?://[^\s)\]>,;]+")

files = sorted(CONTENT.rglob("*.md"))
fm_urls_all = set()
inline_urls_all = set()
fm_by_file = {}
inline_by_file = {}
nd_by_domain = defaultdict(int)
nd_examples = defaultdict(list)
n_dates_www = []

for p in files:
    text = p.read_text(encoding="utf-8")
    _, front, body = text.split("---\n", 2)
    meta = yaml.safe_load(front) or {}
    refs = meta.get("refs") or []
    rel = str(p.relative_to(ROOT))
    fu = set()
    for ref in refs:
        u = str(ref.get("url", ""))
        fm_urls_all.add(u)
        fu.add(u)
        d = str(ref.get("date", "")).strip().lower()
        if d in ("n.d.", "n.d", "nd", "unknown", "?", "tbd", "todo"):
            dom = urlparse(u).netloc.lower()
            nd_by_domain[dom] += 1
            if len(nd_examples[dom]) < 6:
                nd_examples[dom].append((rel, ref.get("title")))
    fm_by_file[rel] = fu
    iu = set(u for _, u in MD_LINK_RE.findall(body))
    inline_urls_all |= iu
    inline_by_file[rel] = iu

print("=== INLINE URLs NOT IN FRONTMATTER (global) ===", len(inline_urls_all - fm_urls_all))
for u in sorted(inline_urls_all - fm_urls_all):
    print("  INLINE-ONLY:", u)
print()
print("=== FRONTMATTER URLs NEVER INLINE-CITED (global) ===", len(fm_urls_all - inline_urls_all))
for u in sorted(fm_urls_all - inline_urls_all):
    print("  FM-ONLY:", u)

print("\n=== PER-FILE: inline URLs not in that file's frontmatter ===")
cnt = 0
for rel, iu in inline_by_file.items():
    extra = iu - fm_by_file[rel]
    if extra:
        cnt += 1
        print(f"  {rel}: {len(extra)} extra")
        for u in sorted(extra):
            print("      ", u)
print("  files affected:", cnt)

print("\n=== PER-FILE: frontmatter refs never inline-cited in that file ===")
cnt = 0
for rel, fu in fm_by_file.items():
    missing = fu - inline_by_file[rel]
    if missing:
        cnt += 1
print("  files affected:", cnt, "(of", len(files), ")")

print("\n=== n.d. BY DOMAIN ===")
for dom, c in sorted(nd_by_domain.items(), key=lambda x: -x[1]):
    print(f"  {c:4d}  {dom}")
    for e in nd_examples[dom]:
        print("        ", e)

print("\n=== 'n.d.' occurrences count (raw) ===")
raw = 0
for p in files:
    raw += p.read_text(encoding="utf-8").count("n.d.")
print("  raw 'n.d.' strings:", raw)

# Research: collect inventory URLs (those in tables with | ... | url |) and all URLs
research_urls = set()
all_research = set()
for rp in sorted(RESEARCH.glob("*.md")):
    t = rp.read_text(encoding="utf-8")
    for m in ALL_URL_RE.findall(t):
        u = m.rstrip(".")
        all_research.add(u)
        research_urls.add(u)

print("\n=== CONTENT URLs NOT PRESENT ANYWHERE IN RESEARCH ===", len(fm_urls_all - all_research))
for u in sorted(fm_urls_all - all_research):
    users = [f for f, fu in fm_by_file.items() if u in fu]
    print("  NOT-IN-RESEARCH:", u, "| used by", len(users), "pages")

# normalize research urls (strip trailing slash and .md maybe)
def norm(u):
    return u.rstrip("/").strip()
rn = set(norm(u) for u in all_research)
missing = [u for u in fm_urls_all if norm(u) not in rn]
print("\n=== CONTENT URLs NOT IN RESEARCH (normalized trailing slash) ===", len(missing))
for u in sorted(missing):
    print("  ", u)

# utility pages
print("\n=== UTILITY PAGES (no inline link) ===")
for rel in ["content/utility/about.md","content/utility/diagram-index.md","content/utility/glossary.md","content/utility/references.md"]:
    p = ROOT / rel
    t = p.read_text(encoding="utf-8")
    print("-----", rel, "-----")
    print(t[:1500])
