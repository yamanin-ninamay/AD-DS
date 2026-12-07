# Active Directory Internals & Security — knowledge base source

A source-cited, multi-page technical reference for how Windows Active Directory environments store, apply, evaluate and expose configuration and permissions.

## Layout

```
adkb/
  content/            # Authoring source (Markdown + YAML frontmatter)
    foundations/      # Section 1
    directory/        # Section 2
    windows/          # Section 3
    acls/             # Section 4
    gp/               # Section 5
    auth/             # Section 6
    eval/             # Section 7
    bh/               # Section 8
    defend/           # Section 9
    tools/            # Section 10
    utility/          # home, glossary, references, about, diagram index
  data/
    nav.yaml          # Canonical page hierarchy, titles and aliases
    glossary.yaml     # Central terminology and canonical page targets
  templates/
    page.html         # Single shared page template
  assets/
    site.css          # Neutral documentation theme
    site.js           # Search, sidebar, diagrams, TOC
    mermaid.min.js    # Vendored diagram renderer (no CDN dependency)
  architecture/       # Knowledge architecture, diagram plan, UI plan, reviews
  research/           # Seven verified research reports (source of truth for facts)
  qa/                 # Independent review reports
  build.py            # Static site generator + link validator
  validate.py         # Content and generated-HTML validation
  scripts/            # Small developer helpers
  site/               # GENERATED output — do not edit by hand
```

## Public deployment

The repository is public and GitHub Pages is enabled from branch `main`, folder `/docs`:

- **Site URL:** https://yamanin-ninamay.github.io/AD-DS/
- `build.py` writes the static site to both `site/` (local use) and `docs/` (Pages source).
- After content changes: `python3 build.py && python3 validate.py`, then commit and push both trees; Pages republishes automatically.

Because the repo is public, do not commit credentials or private data here. A `.nojekyll` file is generated in both output trees so the pages are served as plain static files.

## Build and validate

```bash
cd /tmp/opencode/adkb
python3 build.py       # generates site/ atomically
python3 validate.py    # must report 0 errors, 0 warnings
python3 scripts/report_invalid_links.py
```

Open `site/index.html` directly, or serve with `python3 -m http.server` from `site/`.

## Authoring a page

1. Create `content/<section>/<slug>.md` (one canonical page per concept; see `STYLE-GUIDE.md` §9b).
2. Add the slug to `data/nav.yaml`. Add glossary terms to `data/glossary.yaml` where relevant.
3. Follow `STYLE-GUIDE.md`: frontmatter with `title`, `section`, `slug`, `aliases`, `summary`, `related`, `refs`; inline citations; `[[slug]]` internal links; explicit limitations; sources for every figure.
4. Rebuild and validate. The build fails on unresolved internal links, duplicate slugs, undeclared nav pages and malformed frontmatter.

## Design rules

- One canonical page per concept; cross-link instead of duplicating.
- Distinguish source data / configured / collected / derived / calculated / observed / inferred / modeled / effective everywhere.
- BloodHound pages must obey the guardrail in `KNOWLEDGE-ARCHITECTURE.md` §4b.
- Diagrams explain architecture, not decoration; every figure has a caption, textual explanation, legend where needed, sources and visible source text.
- No attack recipes, no invented commands, URLs, citations or technical claims.

## Research provenance

Facts are grounded in `research/01-architecture.md` through `research/07-defensive-auditing.md`, which were produced by independent sub-agents that opened and verified their sources. The source hierarchy is recorded in `content/utility/references.md`. Architecture and QA review reports live in `architecture/` and `qa/`.
