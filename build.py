#!/usr/bin/env python3
"""Build the Active Directory Internals & Security knowledge base.

Reads structured Markdown content + YAML navigation/glossary from ./content and ./data,
validates internal links, and emits a self-contained static site into ./site.
"""
from __future__ import annotations

import html
import json
import re
import shutil
import sys
from pathlib import Path

import markdown
import yaml

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content"
DATA = ROOT / "data"
TEMPLATES = ROOT / "templates"
SITE = ROOT / "site"
OUT = ROOT / ".site-tmp"
ASSETS_SRC = ROOT / "assets"

MD_EXTENSIONS = ["tables", "fenced_code", "toc", "sane_lists", "attr_list", "footnotes"]
MD_EXT_CONFIGS = {"toc": {"toc_depth": "2-3", "permalink": False}}

LINK_RE = re.compile(r"\[\[([^\]|]+?)(?:\|([^\]]+?))?\]\]")
FENCE_RE = re.compile(r"(```.*?```)", re.S)
NODE_RE = re.compile(r'(?:^|\s)([A-Za-z][A-Za-z0-9_]*)\s*[\[\{\(]\s*"?([\w /.,:;()\-]{1,120})"?\s*[\]\}\)]')


def normalize_label(text: str) -> str:
    return re.sub(r"[^a-z0-9 ]", " ", text.lower()).strip()


def add_diagram_clicks(code: str, slug: str, related, page_titles: dict, aliases: dict) -> str:
    """Append internal click directives to a Mermaid diagram when possible."""
    if "click " in code:
        return code
    label_index = {}
    for target, title in page_titles.items():
        for name in [title] + list(aliases.get(target, [])):
            key = normalize_label(name)
            if len(key) >= 3:
                label_index.setdefault(key, target)
    candidates = []
    for match in NODE_RE.finditer(code):
        node_id, label = match.group(1), match.group(2)
        if node_id in ("click", "class", "style", "subgraph", "end", "flowchart", "graph"):
            continue
        key = normalize_label(label)
        target = label_index.get(key)
        if not target:
            generic = {"property", "properties", "object", "objects", "class", "domain",
                       "group", "groups", "user", "users", "link", "links", "policy",
                       "attribute", "attributes", "service", "services", "trust", "trusts"}
            for alias_key, alias_slug in sorted(label_index.items(), key=lambda item: -len(item[0])):
                if len(alias_key) >= 8 and alias_key not in generic and alias_key in key:
                    target = alias_slug
                    break
        if target and target != slug:
            candidates.append((node_id, target))
        if len(candidates) >= 4:
            break
    if not candidates:
        targets = [t for t in (related or []) if t != slug][:3]
        ids = []
        for match in NODE_RE.finditer(code):
            node_id = match.group(1)
            if node_id not in ids and node_id not in ("click", "class", "style", "subgraph", "end"):
                ids.append(node_id)
            if len(ids) >= len(targets):
                break
        candidates = list(zip(ids, targets))
    if not candidates:
        return code
    lines = []
    for node_id, target in candidates:
        title = page_titles.get(target, target)
        lines.append(f'  click {node_id} "{target}.html" "{esc(title)}"')
    return code.rstrip() + "\n" + "\n".join(lines) + "\n"

HEADING_RE = re.compile(r'<h([23]) id="([^"]+)">(.*?)</h\1>', re.S)
TAG_RE = re.compile(r"<[^>]+>")

EVIDENCE_LABELS = {
    "configured": "Configured",
    "collected": "Collected",
    "derived": "Derived",
    "calculated": "Calculated",
    "effective": "Effective",
    "observed": "Observed",
    "inferred": "Inferred",
    "modeled": "Modeled",
    "source": "Source data",
}


class BuildError(Exception):
    pass


def load_yaml(path: Path):
    with path.open(encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def esc(value) -> str:
    return html.escape(str(value), quote=True)


def strip_tags(value: str) -> str:
    return re.sub(r"\s+", " ", TAG_RE.sub("", value)).strip()


def parse_content(path: Path):
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        raise BuildError(f"{path}: missing YAML frontmatter")
    _, front, body = text.split("---\n", 2)
    meta = yaml.safe_load(front) or {}
    for key in ("title", "section", "slug", "summary", "refs"):
        if key not in meta:
            raise BuildError(f"{path}: missing required frontmatter key '{key}'")
    if not isinstance(meta["refs"], list):
        raise BuildError(f"{path}: 'refs' must be a list")
    return meta, body


def build_indexes(nav, glossary):
    section_by_id = {s["id"]: s for s in nav["sections"]}
    page_titles = {}
    aliases = {}
    canonical_section = {}
    for section in nav["sections"]:
        for page in section["pages"]:
            slug = page["slug"]
            if slug not in page_titles:
                page_titles[slug] = page["title"]
                aliases[slug] = list(page.get("aliases") or [])
                canonical_section[slug] = section["id"]
            else:
                aliases[slug].extend(page.get("aliases") or [])
    for utility in nav.get("utilities", []):
        page_titles[utility["slug"]] = utility["title"]
        aliases[utility["slug"]] = list(utility.get("aliases") or [])
    return section_by_id, page_titles, aliases, canonical_section


def resolve_links(body: str, slug: str, page_titles: dict, aliases: dict, related=None) -> str:
    """Replace [[slug]] / [[slug|text]] outside fenced code blocks."""
    parts = FENCE_RE.split(body)
    out = []
    unresolved = []

    def repl(match):
        target = match.group(1).strip().rstrip("\\")
        label = match.group(2).strip() if match.group(2) else None
        if target not in page_titles:
            unresolved.append(target)
            return f"[[{target}]]"
        if label is None:
            label = page_titles[target]
        return f'<a class="concept-link" href="{esc(target)}.html">{esc(label)}</a>'

    for i, part in enumerate(parts):
        if i % 2 == 1:  # fenced code block
            if part.startswith("```mermaid"):
                stripped = part.rstrip()
                if stripped.endswith("```"):
                    core = stripped[:-3]
                    suffix = part[len(core):]
                else:
                    core, suffix = part, ""
                transformed = add_diagram_clicks(core, slug, related or [], page_titles, aliases)
                part = transformed.rstrip() + "\n" + suffix.lstrip("\n")
            out.append(part)
        else:
            out.append(LINK_RE.sub(repl, part))
    if unresolved:
        raise BuildError(f"{slug}: unresolved internal links: {sorted(set(unresolved))}")
    return "".join(out)


def render_references(refs: list) -> str:
    if not refs:
        return '<p class="muted">No sources recorded for this page.</p>'
    rows = []
    for i, ref in enumerate(refs, 1):
        title = esc(ref.get("title", "Untitled"))
        url = esc(ref.get("url", ""))
        author = esc(ref.get("author", "—"))
        section = esc(ref.get("section", "—"))
        date = esc(ref.get("date", "—"))
        link = f'<a href="{url}" rel="nofollow noopener">{title}</a>' if url else title
        rows.append(
            f"<li><strong>{i}. {link}</strong><br>"
            f'<span class="ref-meta">Author/org: {author} · Section/page: {section} · Date/version: {date}</span></li>'
        )
    return '<ol class="references">' + "".join(rows) + "</ol>"


def render_toc(content_html: str) -> str:
    items = []
    for level, anchor, text in HEADING_RE.findall(content_html):
        items.append(f'<li class="toc-l{level}"><a href="#{esc(anchor)}">{esc(strip_tags(text))}</a></li>')
    if not items:
        return ""
    return '<nav class="toc" aria-label="On this page"><p class="toc-title">On this page</p><ul>' + "".join(items) + "</ul></nav>"


def render_sidebar(nav, current_slug, canonical_section, section_by_id) -> str:
    parts = ['<input id="sidebar-filter" type="search" placeholder="Filter pages…" aria-label="Filter pages">']
    for section in nav["sections"]:
        links = []
        for page in section["pages"]:
            slug = page["slug"]
            if page.get("canonicalRef") and canonical_section.get(slug) != section["id"]:
                continue
            active = ' aria-current="page" class="active"' if slug == current_slug else ""
            label = esc(page["title"])
            links.append(f'<li><a href="{esc(slug)}.html"{active}>{label}</a></li>')
        open_attr = " open" if any(p["slug"] == current_slug for p in section["pages"]) else ""
        parts.append(
            f'<details class="nav-section"{open_attr}><summary>{esc(section["title"])}</summary>'
            f'<ul>{"".join(links)}</ul></details>'
        )
    utilities = nav.get("utilities", [])
    if utilities:
        links = []
        for page in utilities:
            slug = page["slug"]
            if slug == "index":
                continue
            active = ' aria-current="page" class="active"' if slug == current_slug else ""
            links.append(f'<li><a href="{esc(slug)}.html"{active}>{esc(page["title"])}</a></li>')
        parts.append(f'<details class="nav-section"><summary>Reference</summary><ul>{"".join(links)}</ul></details>')
    return "".join(parts)


def render_breadcrumb(section, page_title) -> str:
    parts = ['<a href="index.html">Home</a>']
    if section:
        parts.append(f'<span class="sep">›</span><span>{esc(section["title"])}</span>')
    parts.append(f'<span class="sep">›</span><span>{esc(page_title)}</span>')
    return "".join(parts)


def render_nav_buttons(slug, ordered_slugs, titles) -> str:
    try:
        idx = ordered_slugs.index(slug)
    except ValueError:
        return ""
    prev_link = ""
    next_link = ""
    if idx > 0:
        p = ordered_slugs[idx - 1]
        prev_link = f'<a class="nav-btn prev" href="{esc(p)}.html">Previous: {esc(titles.get(p, p))}</a>'
    if idx + 1 < len(ordered_slugs):
        n = ordered_slugs[idx + 1]
        next_link = f'<a class="nav-btn next" href="{esc(n)}.html">Next: {esc(titles.get(n, n))}</a>'
    return f'<nav class="page-nav">{prev_link}{next_link}</nav>'


def render_glossary_table(glossary) -> str:
    rows = []
    for term in sorted(glossary["terms"], key=lambda t: t["term"].lower()):
        name = esc(term["term"])
        aliases = ", ".join(esc(a) for a in term.get("aliases", []))
        definition = esc(term["definition"])
        page = term.get("page")
        link = f'<a href="{esc(page)}.html">{esc(page)}</a>' if page else '<span class="muted">—</span>'
        rows.append(
            f"<tr><th scope=\"row\">{name}"
            + (f'<br><span class="alias">{aliases}</span>' if aliases else "")
            + f"</th><td>{definition}</td><td>{link}</td></tr>"
        )
    return (
        '<p class="muted">Central terminology for the entire knowledge base. Links point to the canonical page for each concept.</p>'
        '<table class="glossary-table"><thead><tr><th>Term</th><th>Definition</th><th>Canonical page</th></tr></thead><tbody>'
        + "".join(rows)
        + "</tbody></table>"
    )


def render_references_table(pages) -> str:
    rows = []
    for meta, _body in pages:
        refs = meta.get("refs", [])
        if not refs:
            continue
        page_link = f'<a href="{esc(meta["slug"])}.html">{esc(meta["title"])}</a>'
        for ref in refs:
            url = esc(ref.get("url", ""))
            title = esc(ref.get("title", "Untitled"))
            link = f'<a href="{url}">{title}</a>' if url else title
            rows.append(
                f"<tr><td>{page_link}</td><td>{link}</td><td>{esc(ref.get('author', '—'))}</td>"
                f"<td>{esc(ref.get('section', '—'))}</td><td>{esc(ref.get('date', '—'))}</td></tr>"
            )
    return (
        '<table class="references-table"><thead><tr><th>Page</th><th>Source</th><th>Author/org</th>'
        "<th>Section/page</th><th>Date/version</th></tr></thead><tbody>"
        + "".join(rows)
        + "</tbody></table>"
    )


def render_diagram_index(pages) -> str:
    rows = []
    for meta, body in pages:
        figures = re.findall(r"\*\*Figure:\s*(.*?)\.\*\*", body)
        for fig in figures:
            rows.append(f'<li><a href="{esc(meta["slug"])}.html">{esc(meta["title"])}</a> — {esc(fig)}</li>')
    return '<ul class="diagram-list">' + "".join(rows) + "</ul>" if rows else '<p class="muted">No figures indexed.</p>'


PLACEHOLDER_RENDERERS = {
    "{{GLOSSARY_TABLE}}": lambda ctx: render_glossary_table(ctx["glossary"]),
    "{{REFERENCES_TABLE}}": lambda ctx: render_references_table(ctx["pages"]),
    "{{DIAGRAM_INDEX}}": lambda ctx: render_diagram_index(ctx["pages"]),
    "{{DOMAIN_CARDS}}": lambda ctx: ctx["domain_cards"],
    "{{LEARNING_PATHS}}": lambda ctx: ctx["learning_paths"],
}


def main() -> int:
    nav = load_yaml(DATA / "nav.yaml")
    glossary = load_yaml(DATA / "glossary.yaml")
    section_by_id, page_titles, aliases, canonical_section = build_indexes(nav, glossary)

    content_files = sorted(CONTENT.rglob("*.md"))
    pages = []
    seen = set()
    for path in content_files:
        meta, body = parse_content(path)
        slug = meta["slug"]
        if slug in seen:
            raise BuildError(f"duplicate slug '{slug}' ({path})")
        seen.add(slug)
        if slug not in page_titles:
            page_titles[slug] = meta["title"]
            aliases[slug] = list(meta.get("aliases") or [])
        pages.append((meta, body))

    for section in nav["sections"]:
        for page in section["pages"]:
            if page["slug"] not in seen:
                raise BuildError(f"nav page '{page['slug']}' has no content file")
    for utility in nav.get("utilities", []):
        if utility["slug"] not in seen:
            raise BuildError(f"utility page '{utility['slug']}' has no content file")

    ordered_slugs = []
    for s in nav["sections"]:
        for p in s["pages"]:
            if p["slug"] not in ordered_slugs:
                ordered_slugs.append(p["slug"])
    template = (TEMPLATES / "page.html").read_text(encoding="utf-8")

    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    (OUT / "assets").mkdir()
    (OUT / ".nojekyll").write_text("", encoding="utf-8")

    search_index = []
    ctx = {
        "glossary": glossary,
        "pages": pages,
    }

    # Generated fragments used by utility/home pages.
    domain_cards = []
    for section in nav["sections"]:
        count = len({p["slug"] for p in section["pages"]})
        domain_cards.append(
            f'<a class="domain-card" href="{esc(section["pages"][0]["slug"])}.html">'
            f'<span class="domain-num">{section["order"]:02d}</span>'
            f'<strong>{esc(section["title"])}</strong>'
            f'<span class="domain-desc">{esc(section.get("description", ""))}</span>'
            f'<span class="domain-count">{count} pages</span></a>'
        )
    ctx["domain_cards"] = '<div class="domain-grid">' + "".join(domain_cards) + "</div>"
    ctx["learning_paths"] = """
<ol class="learning-paths">
<li><strong>Foundations first.</strong> Start with <a href="ad-overview.html">AD Overview</a>, then <a href="forests-domains-trees.html">Forests, Domains and Trees</a>, <a href="directory-partitions.html">Directory Partitions</a> and <a href="domain-controllers.html">Domain Controllers</a>.</li>
<li><strong>Data and identity.</strong> <a href="ad-objects.html">AD Objects</a> -> <a href="ldap.html">LDAP</a> -> <a href="security-principals.html">Security Principals</a> -> <a href="groups.html">Groups</a> -> <a href="security-tokens.html">Security Tokens</a>.</li>
<li><strong>Permissions.</strong> <a href="security-descriptors.html">Security Descriptors</a> -> <a href="dacl.html">DACL</a> -> <a href="ace.html">ACE</a> -> <a href="permission-evaluation.html">Permission Evaluation</a> -> <a href="effective-permissions.html">Effective Permissions</a>.</li>
<li><strong>Group Policy.</strong> <a href="gpo-structure.html">GPO Structure</a> -> <a href="gpo-storage.html">Storage (GPC/GPT)</a> -> <a href="lsdou.html">LSDOU</a> -> <a href="gp-processing.html">Processing</a> -> <a href="gpos-and-effective-configuration.html">Effective Configuration</a>.</li>
<li><strong>Evaluation &amp; evidence.</strong> <a href="source-vs-result.html">Source vs Result</a> -> <a href="evidence-and-verification.html">Evidence and Verification</a> -> <a href="evidence-source-map.html">Evidence Source Map</a>.</li>
<li><strong>Tool visibility.</strong> <a href="bh-architecture.html">BloodHound Architecture</a> -> <a href="data-limitations.html">Data Limitations</a> -> <a href="bh-vs-effective-state.html">Graph vs Effective State</a>.</li>
</ol>
"""

    for meta, body in pages:
        slug = meta["slug"]
        prepared = resolve_links(body, slug, page_titles, aliases, meta.get("related"))
        for placeholder, renderer in PLACEHOLDER_RENDERERS.items():
            prepared = prepared.replace(placeholder, renderer(ctx))
        content_html = markdown.markdown(prepared, extensions=MD_EXTENSIONS, extension_configs=MD_EXT_CONFIGS)

        section = section_by_id.get(meta["section"])
        section_title = "Home" if slug == "index" else (section["title"] if section else "Reference")
        toc_html = render_toc(content_html)
        related = meta.get("related") or []
        related_html = ""
        if related:
            chips = []
            for target in related:
                if target not in page_titles:
                    raise BuildError(f"{slug}: related slug '{target}' not found")
                chips.append(f'<a href="{esc(target)}.html">{esc(page_titles[target])}</a>')
            related_html = '<div class="related"><p class="related-title">Related concepts</p>' + "".join(chips) + "</div>"

        evidence = meta.get("evidence")
        badge_html = ""
        if evidence:
            badge_html = f'<span class="badge badge-{esc(evidence)}">{esc(EVIDENCE_LABELS.get(evidence, evidence))}</span>'

        replacements = {
            "{{TITLE}}": esc(meta["title"]),
            "{{PAGE_SLUG}}": esc(slug),
            "{{SECTION_TITLE}}": esc(section_title),
            "{{BREADCRUMB}}": render_breadcrumb(section, meta["title"]),
            "{{SUMMARY}}": esc(meta["summary"]),
            "{{BADGE}}": badge_html,
            "{{CONTENT}}": content_html,
            "{{TOC}}": toc_html,
            "{{RELATED}}": related_html,
            "{{REFS}}": render_references(meta["refs"]),
            "{{PREVNEXT}}": render_nav_buttons(slug, ordered_slugs, page_titles),
            "{{SIDEBAR}}": render_sidebar(nav, slug, canonical_section, section_by_id),
        }
        page_html = template
        for key, value in replacements.items():
            page_html = page_html.replace(key, value)
        (OUT / f"{slug}.html").write_text(page_html, encoding="utf-8")

        plain = strip_tags(content_html)
        search_index.append({
            "title": meta["title"],
            "slug": slug,
            "section": "Home" if slug == "index" else section_title,
            "aliases": aliases.get(slug, []) + list(meta.get("aliases") or []),
            "summary": meta["summary"],
            "headings": [strip_tags(t) for _l, _a, t in HEADING_RE.findall(content_html)],
            "body": plain,
        })

    # Home page reuses the page template but with a custom breadcrumb / no prev-next.
    home_meta, home_body = next((m, b) for m, b in pages if m["slug"] == "index")
    prepared = resolve_links(home_body, "index", page_titles, aliases, home_meta.get("related"))
    for placeholder, renderer in PLACEHOLDER_RENDERERS.items():
        prepared = prepared.replace(placeholder, renderer(ctx))
    content_html = markdown.markdown(prepared, extensions=MD_EXTENSIONS, extension_configs=MD_EXT_CONFIGS)
    home_replacements = {
        "{{TITLE}}": esc(home_meta["title"]),
        "{{PAGE_SLUG}}": "index",
        "{{SECTION_TITLE}}": "Home",
        "{{BREADCRUMB}}": '<a href="index.html">Home</a>',
        "{{SUMMARY}}": esc(home_meta["summary"]),
        "{{BADGE}}": "",
        "{{CONTENT}}": content_html,
        "{{TOC}}": render_toc(content_html),
        "{{RELATED}}": "",
        "{{REFS}}": render_references(home_meta["refs"]),
        "{{PREVNEXT}}": "",
        "{{SIDEBAR}}": render_sidebar(nav, "index", canonical_section, section_by_id),
    }
    page_html = template
    for key, value in home_replacements.items():
        page_html = page_html.replace(key, value)
    (OUT / "index.html").write_text(page_html, encoding="utf-8")

    # Glossary terms become searchable entries pointing at their canonical pages.
    for term in glossary["terms"]:
        page = term.get("page")
        if page:
            search_index.append({
                "title": term["term"],
                "slug": page,
                "section": "Glossary",
                "aliases": term.get("aliases", []),
                "summary": term["definition"],
                "headings": [],
                "body": term["definition"],
            })

    index_json = json.dumps(search_index, ensure_ascii=False, separators=(",", ":"))
    (OUT / "assets" / "search-index.json").write_text(index_json, encoding="utf-8")
    (OUT / "assets" / "search-index.js").write_text(
        "window.ADKB_SEARCH_INDEX = " + index_json + ";", encoding="utf-8"
    )
    for asset in ("site.css", "site.js", "mermaid.min.js", "favicon.svg"):
        src = ASSETS_SRC / asset
        if src.exists():
            shutil.copy2(src, OUT / "assets" / asset)
        else:
            print(f"warning: missing asset {asset}", file=sys.stderr)
    img_src = ASSETS_SRC / "img"
    if img_src.exists():
        shutil.copytree(img_src, OUT / "assets" / "img", dirs_exist_ok=True)

    if SITE.exists():
        shutil.rmtree(SITE)
    OUT.rename(SITE)
    # Also emit a docs/ tree so GitHub Pages can publish from /docs on a free plan.
    docs = ROOT / "docs"
    if docs.exists():
        shutil.rmtree(docs)
    shutil.copytree(SITE, docs)
    print(f"Built {len(pages)} pages + home; {len(search_index)} search entries into {SITE} (and docs/)")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except BuildError as exc:
        print(f"BUILD ERROR: {exc}", file=sys.stderr)
        sys.exit(1)
