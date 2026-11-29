#!/usr/bin/env python3
"""Robust URL extraction and comparison: content vs research (opened vs search-only)."""
import re
from pathlib import Path
from collections import defaultdict
import yaml

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
RESEARCH = ROOT / "research"

def extract_urls(text):
    """Scan for http(s) URLs, balancing parentheses (as in (v=ws.10))."""
    out = []
    for m in re.finditer(r"https?://", text):
        i = m.start()
        j = i
        depth = 0
        while j < len(text):
            c = text[j]
            if c in " \t\n\r\"'<>":
                break
            if c in "]),;" :
                if depth == 0:
                    break
                depth -= 1
            elif c == "(":
                depth += 1
            j += 1
        out.append(text[i:j])
    return out

def norm(u):
    u = u.strip().rstrip(".,")
    # strip query params like ?redirectedfrom=MSDN or ?view=...
    q = u.find("?")
    if q >= 0:
        u = u[:q]
    u = u.rstrip("/")
    u = u.replace("/rfc4120.html", "/rfc4120")
    return u.lower()

files = sorted(CONTENT.rglob("*.md"))
fm_urls = set()
inline_only_urls = set()
for p in files:
    t = p.read_text(encoding="utf-8")
    _, front, body = t.split("---\n", 2)
    meta = yaml.safe_load(front) or {}
    for r in meta.get("refs") or []:
        fm_urls.add(str(r.get("url", "")))
    inline_only_urls |= set(extract_urls(body))

research_urls = set()
inv_urls = set()  # research source inventory table rows
for rp in sorted(RESEARCH.glob("*.md")):
    t = rp.read_text(encoding="utf-8")
    research_urls |= set(extract_urls(t))
    for line in t.splitlines():
        if line.startswith("|") and re.search(r"https?://", line):
            inv_urls |= set(extract_urls(line))

rn = set(norm(u) for u in research_urls)
rinv = set(norm(u) for u in inv_urls)

print("=== INLINE-ONLY URLs (not in any frontmatter), research presence ===")
for u in sorted(inline_only_urls - fm_urls):
    n = norm(u)
    print(f"  {'IN-RESEARCH' if n in rn else 'NOT-IN-RESEARCH':14s} {'INV' if n in rinv else '   ':4s} {u}")

print("\n=== FRONTMATTER URLs NOT IN RESEARCH (normalized) ===")
missing = [u for u in fm_urls if norm(u) not in rn]
print("count:", len(missing))
for u in sorted(missing):
    print("  ", u)

print("\n=== FRONTMATTER URLs NOT IN RESEARCH INVENTORY TABLES (normalized) ===")
missing2 = [u for u in fm_urls if norm(u) not in rinv]
print("count:", len(missing2))
for u in sorted(missing2):
    print("  ", u)
