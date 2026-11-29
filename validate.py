#!/usr/bin/env python3
"""Validate content and generated HTML for the AD knowledge base.

Run after build.py. Exits non-zero when errors are found.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path
from html.parser import HTMLParser

import yaml

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content"
DATA = ROOT / "data"
SITE = ROOT / "site"

FENCE_RE = re.compile(r"```.*?```", re.S)
LINK_RE = re.compile(r"\[\[([^\]|]+?)(?:\|([^\]]+?))?\]\]")
PLACEHOLDER_RE = re.compile(r"\{\{[A-Z_]+\}\}")
CAPTION_RE = re.compile(r"\*\*Figure:\s*.+?\.\*\*")
SOURCES_RE = re.compile(r"\*\*Sources:\*\*")


class LinkParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.anchors = set()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "a" and "href" in attrs:
            self.links.append(attrs["href"])
        if "id" in attrs:
            self.anchors.add(attrs["id"])


def load_yaml(path):
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def main():
    errors, warnings = [], []
    nav = load_yaml(DATA / "nav.yaml")
    glossary = load_yaml(DATA / "glossary.yaml")

    valid_sections = {s["id"] for s in nav["sections"]} | {"reference", "home"}
    nav_slugs = set()
    for section in nav["sections"]:
        for page in section["pages"]:
            nav_slugs.add(page["slug"])
    utility_slugs = {u["slug"] for u in nav.get("utilities", [])}
    valid_slugs = nav_slugs | utility_slugs

    content_files = sorted(CONTENT.rglob("*.md"))
    content_slugs = set()
    diagram_hosts = {}

    for path in content_files:
        rel = path.relative_to(ROOT)
        text = path.read_text(encoding="utf-8")
        if not text.startswith("---\n"):
            errors.append(f"{rel}: missing frontmatter")
            continue
        _, front, body = text.split("---\n", 2)
        try:
            meta = yaml.safe_load(front) or {}
        except yaml.YAMLError as exc:
            errors.append(f"{rel}: invalid YAML: {exc}")
            continue

        for key in ("title", "section", "slug", "summary", "aliases", "related", "refs"):
            if key not in meta:
                errors.append(f"{rel}: missing frontmatter key '{key}'")
        slug = meta.get("slug")
        if slug:
            if slug in content_slugs:
                errors.append(f"{rel}: duplicate slug '{slug}'")
            content_slugs.add(slug)
            if slug not in valid_slugs:
                errors.append(f"{rel}: slug '{slug}' not declared in nav.yaml")
            if meta.get("section") not in valid_sections:
                errors.append(f"{rel}: unknown section '{meta.get('section')}'")

        if "STUB" in body:
            errors.append(f"{rel}: still contains STUB marker")
        is_utility = str(path).find("content/utility/") != -1
        if PLACEHOLDER_RE.search(body) and not is_utility:
            errors.append(f"{rel}: contains reserved {{{{TOKEN}}}} placeholder")

        refs = meta.get("refs") or []
        if len(refs) < 3:
            errors.append(f"{rel}: only {len(refs)} refs (need >=3)")
        for i, ref in enumerate(refs, 1):
            for key in ("title", "author", "url", "section", "date"):
                if key not in ref:
                    errors.append(f"{rel}: ref {i} missing '{key}'")
            url = str(ref.get("url", ""))
            if not url.startswith(("https://", "http://")):
                errors.append(f"{rel}: ref {i} URL not http(s): {url}")

        related = meta.get("related") or []
        if len(related) < 3 and not is_utility:
            warnings.append(f"{rel}: only {len(related)} related slugs")
        for target in related:
            if target not in valid_slugs:
                errors.append(f"{rel}: related slug '{target}' not in nav.yaml")

        # Internal links: resolve only outside fenced code (the build ignores code fences).
        outside = "".join(p for i, p in enumerate(FENCE_RE.split(body)) if i % 2 == 0)
        for target, _label in LINK_RE.findall(outside):
            if target.strip().rstrip("\\") not in valid_slugs:
                errors.append(f"{rel}: unresolved [[{target.strip()}]]")
        mermaid_count = body.count("```mermaid")
        caption_count = len(CAPTION_RE.findall(body))
        source_line_count = len(SOURCES_RE.findall(body))
        if mermaid_count and caption_count < mermaid_count:
            warnings.append(f"{rel}: {mermaid_count} mermaid block(s), {caption_count} figure caption(s)")
        if mermaid_count and source_line_count < mermaid_count:
            warnings.append(f"{rel}: {mermaid_count} mermaid block(s), {source_line_count} Sources line(s)")
        if caption_count:
            diagram_hosts[slug] = caption_count
        # Images: verify local file exists, alt text present, and a source line nearby.
        for alt, src in re.findall(r"!\[([^\]]*)\]\(([^)]+)\)", body):
            if not alt.strip():
                errors.append(f"{rel}: image without alt text: {src}")
            if src.startswith("assets/img/"):
                target = ROOT / src
                if not target.exists():
                    errors.append(f"{rel}: missing image file {src}")
                idx = body.find(f"![{alt}]({src})")
                window = body[idx:idx + 500]
                if "Image source:" not in window and "Source:" not in window:
                    warnings.append(f"{rel}: image {src} has no adjacent source attribution")

        lowered = body.lower()
        if not any(phrase in lowered for phrase in ("what this page does not tell you", "does not tell you", "do not tell you", "what this page does not cover", "## limitations")):
            warnings.append(f"{rel}: no explicit limitations / 'does not tell you' section")

    missing_content = valid_slugs - content_slugs
    for slug in sorted(missing_content):
        errors.append(f"nav slug '{slug}' has no content file")

    for term in glossary["terms"]:
        page = term.get("page")
        if page and page not in valid_slugs:
            errors.append(f"glossary term '{term.get('term')}' points to unknown slug '{page}'")

    # Generated HTML validation.
    if SITE.exists():
        html_files = sorted(SITE.glob("*.html"))
        site_slugs = {p.stem for p in html_files}
        for page in html_files:
            parser = LinkParser()
            parser.feed(page.read_text(encoding="utf-8"))
            for href in parser.links:
                if href.startswith(("http://", "https://", "#", "mailto:")):
                    continue
                target = href.split("#")[0]
                if target.endswith(".html"):
                    target = target[:-5]
                if not target:
                    continue
                if target not in site_slugs:
                    errors.append(f"{page.name}: broken link to missing page '{target}'")
            text = page.read_text(encoding="utf-8")
            if "[[" in text or "{{" in text:
                errors.append(f"{page.name}: unresolved shorthand or placeholder in output")

    print(f"Checked {len(content_files)} content files, {len(valid_slugs)} nav slugs, "
          f"{len(diagram_hosts)} pages with figures.")
    print(f"Findings: {len(errors)} errors, {len(warnings)} warnings")
    for message in errors:
        print(f"  ERROR: {message}")
    for message in warnings:
        print(f"  WARN:  {message}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
