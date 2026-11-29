# UI / UX Plan

## Design principles
Neutral, restrained, documentation-first. White / off-white background (#ffffff, #f7f8fa), light gray borders (#e3e6ea), dark gray text (#20242a, muted #5b6470), single restrained blue accent (#2a5d8f). No neon, no heavy gradients, no glassmorphism, no oversized decoration, minimal shadows, modest border radius (3–5px). Prioritize reading density and contrast. System font stack with a monospace accent for code/SDDL/attribute names.

## Layout (desktop)
```
┌──────────────────────────────────────────────────────────────┐
│ Top bar: logo/title | search box | domain quick-nav | about  │
├───────────────┬────────────────────────────────┬─────────────┤
│ Sidebar       │ Breadcrumb                     │ Context     │
│ searchable,   │ H1 + summary                   │ (optional)  │
│ collapsible   │ content / diagrams / tables    │ related,    │
│ sections      │ TOC (right on wide screens,    │ refs, legend│
│               │ inline top on narrow)          │             │
│               │ prev / next                    │             │
└───────────────┴────────────────────────────────┴─────────────┘
```
- Sidebar width ~260px, sticky, independently scrollable. Sections expand/collapse; current page highlighted; section filter box at top.
- Main content max-width ~900px, comfortable line-height 1.6, headings with anchor links.
- Right context panel width ~240px on ≥1280px: "On this page" TOC generated from headings, "Related concepts", "Evidence type" badge, "Sources" count.
- Breadcrumb: Home › Section › Page.
- Footer prev/next navigation derived from nav.yaml ordering.

## Responsive
- ≤1100px: hide right panel; TOC becomes a collapsible `<details>` above content.
- ≤800px: sidebar becomes a drawer toggled by a button; top bar search remains; tables scroll horizontally.

## Search
- `assets/search-index.json` generated at build: `{title, section, slug, aliases, summary, headings[], bodyText}`. A parallel `assets/search-index.js` assigns the same data to `window.ADKB_SEARCH_INDEX` so search also works when the static files are opened directly via `file://` (where `fetch` is blocked).
- Client-side JS: tokenized multi-term queries requiring every term to match some field; rank title/alias exact > prefix > contains > headings > summary > body, with a phrase bonus and a penalty for glossary duplicate entries; results de-duplicated by slug; section badge and query-centred snippet; keyboard `/` focus, `Esc` clear, arrow/enter navigation. Offline-capable (no external API).
- Search supports concept names, abbreviations, technical terms, aliases, page titles, definitions (glossary included).

## Internal links and badges
- `[[slug]]` / `[[slug|text]]` shorthand resolved by build to internal anchors; unresolved links fail the build.
- Evidence badges rendered from frontmatter `evidence` field (e.g. `configured`, `collected`, `derived`, `effective`, `observed`, `inferred`, `modeled`) with muted background colors.
- Glossary links from the glossary page to canonical pages; glossary hint tooltip on hover for linked terms is optional (avoid clutter).

## Diagrams
- Mermaid neutral theme, `securityLevel: 'loose'`, clickable nodes to internal pages, explicit caption + textual explanation + legend + sources under each figure. The build injects `click` directives into every Mermaid block (matching node labels to canonical page titles/aliases, with related-concept fallback), so all 83 figures expose internal links.
- Vendored `mermaid.min.js` (no CDN dependency) for offline reliability; fallback: diagram source is still visible as `<pre>` if JS fails.
- `diagram-index.html` lists every figure with link to its page.

## Accessibility
- Semantic landmarks (`header`, `nav`, `main`, `aside`, `footer`), proper heading hierarchy, `aria-expanded` on sidebar toggles, visible focus rings, sufficient contrast, skip-to-content link, `<details>` for mobile TOC.
- Pre-reduced-motion compliance (no animations needed).

## Content architecture consistency
- One canonical page per concept (see KNOWLEDGE-ARCHITECTURE §4). All content agents use the shared STYLE-GUIDE and glossary; build validation catches duplicate slugs and unresolved links.
