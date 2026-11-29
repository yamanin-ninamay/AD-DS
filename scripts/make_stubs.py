#!/usr/bin/env python3
"""Create placeholder content files for any nav slug that lacks one.

Used only during development so the build/UI can be tested before all section
content is authored. Real content overwrites these files. The final validation
step fails if any file still contains the STUB marker.
"""
import sys
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent
nav = yaml.safe_load((ROOT / "data/nav.yaml").read_text())
created = []
canonical = {}
for section in nav["sections"]:
    for page in section["pages"]:
        canonical[page["slug"]] = section["id"]
for section in nav["sections"]:
    for page in section["pages"]:
        slug = page["slug"]
        if page.get("canonicalRef") and canonical.get(slug) != section["id"]:
            continue
        path = ROOT / "content" / section["id"] / f"{slug}.md"
        if path.exists():
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        body = f"""---
title: "{page['title']}"
section: {section['id']}
slug: {slug}
aliases: {page.get('aliases', [])}
summary: "STUB — canonical page to be authored."
refs:
  - title: "Active Directory Domain Services overview"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/virtual-dc/active-directory-domain-services-overview"
    section: "Overview"
    date: "2025-03-10"
---

## Overview

STUB PAGE. This concept will be authored from the verified research reports.

## Related concepts

- [[ad-overview]]
"""
        path.write_text(body, encoding="utf-8")
        created.append(str(path.relative_to(ROOT)))
print(f"Created {len(created)} stubs")
