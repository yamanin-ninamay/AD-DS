#!/usr/bin/env python3
"""Read-only citation/source-integrity scan of all content files."""
import re
import sys
from pathlib import Path
from urllib.parse import urlparse
import yaml

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
RESEARCH = ROOT / "research"

REQUIRED = ("title", "author", "url", "section", "date")
MD_LINK_RE = re.compile(r"(?<!!)\[([^\]]+)\]\((https?://[^)\s]+)\)")
BARE_URL_RE = re.compile(r"https?://[^\s)\]>]+")

def url_domain(u):
    try:
        return (urlparse(u).netloc or "").lower()
    except Exception:
        return "??MALFORMED??"

files = sorted(CONTENT.rglob("*.md"))
print("TOTAL FILES", len(files))

stats = {
    "refs_lt3": [],
    "missing_field": [],
    "non_http_url": [],
    "malformed_url": [],
    "no_inline_link": [],
    "duplicate_urls_in_page": [],
    "placeholder_nodate": [],
    "empty_fields": [],
}
all_urls = {}  # url -> list of (file, field)
inline_urls = {}  # url -> set files
domain_count = {}

for p in files:
    text = p.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        print("NO FRONTMATTER", p)
        continue
    _, front, body = text.split("---\n", 2)
    meta = yaml.safe_load(front) or {}
    refs = meta.get("refs") or []
    if len(refs) < 3:
        stats["refs_lt3"].append((str(p.relative_to(ROOT)), len(refs)))
    # body inline markdown links (exclude wikilinks; those use [[ ]])
    body_links = MD_LINK_RE.findall(body)
    body_inline_urls = [u for _, u in body_links]
    if not body_inline_urls:
        stats["no_inline_link"].append(str(p.relative_to(ROOT)))
    for u in body_inline_urls:
        inline_urls.setdefault(u, set()).add(str(p.relative_to(ROOT)))

    seen = {}
    for i, ref in enumerate(refs):
        if not isinstance(ref, dict):
            print("NON-DICT REF", p, i, ref)
            continue
        for f in REQUIRED:
            if f not in ref:
                stats["missing_field"].append((str(p.relative_to(ROOT)), i, f))
            elif ref[f] in (None, ""):
                stats["empty_fields"].append((str(p.relative_to(ROOT)), i, f))
        u = str(ref.get("url", ""))
        if not re.match(r"^https?://", u):
            stats["non_http_url"].append((str(p.relative_to(ROOT)), i, u))
        else:
            d = url_domain(u)
            domain_count[d] = domain_count.get(d, 0) + 1
            # basic malformed checks
            problems = []
            if " " in u:
                problems.append("space")
            if urlparse(u).netloc == "":
                problems.append("no netloc")
            if u.count("://") != 1:
                problems.append("multiple ://")
            if ".." in urlparse(u).path:
                problems.append("dotdot path")
            if u.lower().startswith("http://") and "learn.microsoft" in u:
                problems.append("http (not https) learn")
            if problems:
                stats["malformed_url"].append((str(p.relative_to(ROOT)), i, u, problems))
            all_urls.setdefault(u, []).append((str(p.relative_to(ROOT)), i))
            if u in seen:
                stats["duplicate_urls_in_page"].append((str(p.relative_to(ROOT)), u, seen[u], i))
            seen[u] = i
        dref = str(ref.get("date", ""))
        if dref.strip().lower() in ("n.d.", "n.d", "nd", "unknown", "?", "tbd", "todo", "placeholder", ""):
            stats["placeholder_nodate"].append((str(p.relative_to(ROOT)), i, ref.get("title"), dref))

print("\n===== STATS =====")
for k, v in stats.items():
    print(f"{k}: {len(v)}")
    for item in v[:40]:
        print("   ", item)
    if len(v) > 40:
        print("    ... and", len(v) - 40, "more")

print("\n===== FRONTMATTER URL COUNT =====", sum(len(v) for v in all_urls.values()))
print("UNIQUE FRONTMATTER URLS", len(all_urls))
print("UNIQUE INLINE BODY URLS", len(inline_urls))

print("\n===== DOMAINS (frontmatter refs) =====")
for d, c in sorted(domain_count.items(), key=lambda x: -x[1]):
    print(f"  {c:4d}  {d}")

print("\n===== MOST-REUSED FRONTMATTER URLS =====")
for u, v in sorted(all_urls.items(), key=lambda x: -len(x[1]))[:25]:
    print(f"  {len(v):3d}  {u}")
