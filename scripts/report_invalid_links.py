#!/usr/bin/env python3
"""Report invalid internal link targets in content files (no HTML checks)."""
import re
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent
nav = yaml.safe_load((ROOT / "data/nav.yaml").read_text())
valid = {p["slug"] for s in nav["sections"] for p in s["pages"]}
valid |= {u["slug"] for u in nav.get("utilities", [])}

LINK_RE = re.compile(r"\[\[([^\]|]+?)(?:\|([^\]]+?))?\]\]")
FENCE_RE = re.compile(r"(```.*?```)", re.S)
bad = {}
for path in sorted((ROOT / "content").rglob("*.md")):
    text = path.read_text(encoding="utf-8")
    outside = "".join(p for i, p in enumerate(FENCE_RE.split(text)) if i % 2 == 0)
    targets = [t.strip().rstrip("\\") for t, _ in LINK_RE.findall(outside)]
    if text.startswith("---\n"):
        _, front, _body = text.split("---\n", 2)
        meta = yaml.safe_load(front) or {}
        targets += [str(x) for x in (meta.get("related") or [])]
    invalid = sorted({t for t in targets if t not in valid})
    if invalid:
        bad[str(path.relative_to(ROOT))] = invalid

for file, targets in bad.items():
    print(f"{file}: {', '.join(targets)}")
print(f"Total files with invalid targets: {len(bad)}")
