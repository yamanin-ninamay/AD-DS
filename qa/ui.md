# UI / Navigation Review — Active Directory Internals & Security

Scope: read-only review of `/tmp/opencode/adkb/site` (191 HTML pages + `index.html`), `assets/site.css`, `assets/site.js`, `assets/search-index.json`, plus headless Chromium inspection at 1440×900, 1024×768 and 390×844.

## Verdict

**Good, restrained documentation UI — but two functional gaps block full compliance.** The shell, navigation, responsive behaviour, sourcing and reference pages are solid and consistent across all 191 pages: sticky top bar, filterable 11-category sidebar, breadcrumbs, active-page highlighting, prev/next, TOC, references and contextual panel. Internal linking is effectively perfect: 44,226 internal links checked, **0 broken targets, 0 missing fragments**. Internal search works well for single concepts and abbreviations when the site is served over HTTP, and Mermaid diagrams render reliably. However: (1) **only 5 of 83 diagrams are actually clickable** although two pages explicitly promise that all diagrams are clickable; (2) **search is completely broken when the static files are opened via `file://`** (fetch of the index is blocked); (3) multi-word searches are not tokenized (`"DACL inheritance"` returns one irrelevant hit). Fix those and the site meets the brief.

## Layout findings

- **Shell** (`site/index.html` lines 15–35, repeated on all 191 pages): sticky `.topbar` with brand, global search, utility links (Glossary / Sources / About); `.layout` grid = sidebar / main / context panel; sticky breadcrumb trail `Home › Section › Page`; `.page-head` with uppercase section label, H1 and summary; `<article class="content">`; per-page `References` block; footer with methodology/sources links.
- **Sidebar**: 11 `<details class="nav-section">` categories containing all 191 pages; the current page's category is auto-opened and its link carries `.active` on all 186 content pages (the five utility pages correctly have no active article). A "Filter pages…" input hides non-matching `<li>`/sections via `site.js` lines 17–32; it matches only visible link text, not aliases.
- **Contextual panel**: sticky right rail with "On this page" TOC plus a "How to read this page" note at ≥1181px; below that breakpoint it is replaced by a collapsible `.mobile-toc` with the same links. TOC links get active weight via IntersectionObserver (`site.js` lines 168+).
- **Prev/next**: present on all 186 content pages (e.g. `site/dacl.html`: `← Security Descriptors` / `SACL →`); absent only on `index`, `glossary`, `references`, `diagram-index`, `about`, which is appropriate.
- **Visual style**: neutral white / `#f7f8fa` / gray / dark-gray palette, restrained blue accent `#2a5d8f` (`site.css` lines 1–20). No neon, gradients, glassmorphism, animation or clutter; typography and spacing are documentation-like. Cards on the home page are flat, bordered and restrained.
- **Terminology**: sampled pages consistently use canonical labels (Source vs Result, Effective State, GPO Scope, DACL, ACE, RSoP, BloodHound limitations). No conflicting naming found.

## Search findings

- **Coverage is strong**: `assets/search-index.json` has **284 entries** — all 191 HTML pages plus 93 glossary/alias entries — each with `title`, `slug`, `section`, `aliases`, `summary`, `headings`, `body`. Every slug maps to an existing page and every page is indexed. Abbreviations and related terminology are present (verified: LSDOU, RSoP, DACL, SACL, ACE, GPC, GPT, MIC, AD CS, SPN, AdminSDHolder, GPLink, NTAuth, SharpHound, syslog-style tool terms), and definitions live in `summary`/`body`.
- **Ranking** (`site.js` `score()`, lines 51–70) is a sensible tiered substring model: exact title 100 → exact alias 95 → title prefix 80 → alias prefix 70 → title contains 60 → alias contains 55 → heading 40 → summary 30 → body 15. Results are capped at 12 and show title, section and a query-centred snippet; all result hrefs are internal `slug.html` links.
- **Keyboard behaviour verified in Chromium**: `/` focuses the search box; typing shows 12 ranked results with one pre-highlighted; ArrowDown moved the active option to index 1; Enter navigated to `/lsdou.html` with H1 "LSDOU"; Escape clears and hides; click-outside dismisses. The results dropdown stays inside the viewport on mobile (x=19, width=352 of 390, max-height 420).
- **Defect — multi-term queries**: scoring uses whole-string `indexOf` only, no tokenization. `"DACL inheritance"` returns **1 result ("SACL")**, while `"Kerberos ticket"` and `"GPO scope"` work only because those exact phrases appear in the index. Users cannot combine concepts.
- **Defect — duplicate/ranking skew**: glossary-derived entries duplicate canonical entries (e.g. LSDOU, DACL, RSoP appear twice in the top results; "BloodHound" [Glossary] outranks "BloodHound Architecture"; "AD CS" [Glossary] outranks "AD Certificate Services (AD CS)"). Screenshots show the duplicates clearly.
- **Defect — `file://`**: `fetch("assets/search-index.json")` (`site.js` line 38) fails under `file://` (Chromium: `TypeError: Failed to fetch`). Verified on `file:///tmp/opencode/adkb/site/index.html`: typing `LSDOU` yields "No results for “lsdou”". Over HTTP the same query works. A static deliverable opened directly from disk has no working search.

## Diagram findings

- **Rendering**: 83 Mermaid blocks across 83 pages; `site.js` `prepareDiagrams()`/`renderDiagrams()` (lines 140–161) converts each `<pre><code class="language-mermaid">` into a `.mermaid` div, appends a `<details class="diagram-source">` with the raw source, and calls Mermaid `run()` with `theme: "neutral"`, `securityLevel: "loose"`. Verified in Chromium: home page rendered 1 SVG; `kerberos-architecture.html` rendered 1 SVG; source is preserved in the disclosure and remains as plain text in `.mermaid` if Mermaid fails to load — graceful degradation works.
- **Captions / text / sources**: all 83 diagram pages have a bold `Figure: …` caption before the diagram, explanatory prose after it, and a `Sources:` paragraph with links; all 83 have a `Diagram source` disclosure (verified programmatically and in `kerberos-diagram-1440x900.png`). Captions are `<p><strong>Figure:`, not semantic `<figure>/<figcaption>`.
- **CRITICAL — clickability**: only **23 click directives exist, on 5 diagrams**: `index.html` (7 links to the seven layers), `ad-overview.html` (7), `directory-partitions.html` (3), `forests-domains-trees.html` (3), `domain-controllers.html` (3). The other **78 of 83 diagrams have zero `click` statements**; `kerberos-architecture.html` rendered 1 SVG with **0 `<a>` elements**. Yet `site/diagram-index.html` states: "Diagrams are clickable: selecting a component opens its canonical page", and `index.html` "How to use this site" repeats it. All 23 existing click targets resolve to real pages, but the promise is untrue for the overwhelming majority.
- **Legends**: no consistent legend convention; e.g. the Kerberos flowchart relies on edge labels and following prose rather than an in-figure legend. `diagram-index.html` describes each figure in prose, which partially compensates.
- **Readability**: long left-to-right flowcharts (e.g. Kerberos Architecture's 9-node chain) are scaled down to fit the content column and are tiny even at 1440px; `.mermaid` has `overflow-x: auto` but Mermaid's SVG scaling means horizontal scrolling is rarely available. Mobile makes them smaller still (`home-mobile-diagram-390x844.png` is clear because it is a vertical flowchart; the LR ones are not).

## Responsive findings

Screenshots created (all under `/tmp/opencode/adkb/qa/screens/`):

- **Desktop 1440×900**: `home-1440x900.png`, `kerberos-1440x900.png`, `kerberos-diagram-1440x900.png`, `home-search-results-1440x900.png`, `diagram-index-1440x900.png`, `glossary-1440x900.png`, `references-1440x900.png`, `about-1440x900.png`
- **Tablet 1024×768**: `home-1024x768.png`, `kerberos-1024x768.png`, `diagram-index-1024x768.png`, `glossary-1024x768.png`
- **Mobile 390×844**: `home-390x844.png`, `kerberos-390x844.png`, `diagram-index-390x844.png`, `glossary-390x844.png`, `home-mobile-sidebar-open-390x844.png`, `home-mobile-toc-open-390x844.png`, `home-mobile-diagram-390x844.png`, `home-search-mobile-390x844.png`

- **1440×900**: three-column layout (262px sidebar / flexible main / 250px context), breadcrumb, TOC and "How to read" panel all visible; `body.scrollWidth === innerWidth === 1440` (no horizontal overflow).
- **1024×768** (`site.css` line 144, ≤1180px): context panel `display:none`, `.mobile-toc` `display:block`, sidebar still visible (250px + ~707px main); no overflow (`scrollWidth 1024`); search and utility links remain in the top bar.
- **390×844** (`site.css` line 150, ≤820px): single column (358px main), sidebar hidden behind the hamburger, utility links hidden, search wraps to a full-width second row. Clicking the hamburger sets `aria-expanded="true"` and reveals the 11-section sidebar overlay (`home-mobile-sidebar-open-390x844.png`); the mobile TOC disclosure works (`home-mobile-toc-open-390x844.png`); search results overlay fits the viewport (`home-search-mobile-390x844.png`). `scrollWidth === 390`, no overflow. Tables use `display:block; overflow-x:auto`, so wide tables scroll instead of breaking the layout.

## Accessibility findings

- Present: `<html lang="en">`, viewport meta, skip link (`site/index.html` line 14), `aria-label` on search input / sidebar / menu toggle / TOC, `aria-expanded` on the menu button, native `<details>` for sidebar sections and mobile TOC, semantic H1–H2–H3 hierarchy (every article starts with H2), `prefers-reduced-motion` handling for smooth scrolling.
- **Contrast measured (all pass WCAG AA ≥4.5:1)**: body `#20242a` on white 15.59:1; muted `#5b6470` on white 6.0:1; accent links `#2a5d8f` on white 6.86:1; active nav `#1e4569` on `#eef3f8` 8.91:1; brand mark white on accent 6.86:1; code text on code background 14.39:1.
- **Search ARIA gap**: the popup has `role="listbox"` and options have `role="option"`, but the input lacks `role="combobox"`, `aria-expanded`, `aria-controls` and `aria-activedescendant`; the highlighted result is visual-only and not announced. Arrow-key handling lives on the input rather than a combobox widget.
- Minor: breadcrumbs are a plain `<div class="breadcrumb">`, not `<nav aria-label="Breadcrumb">`; active sidebar links use `.active` class without `aria-current="page"`; the contextual TOC and mobile TOC are both in the DOM (one hidden by CSS, so not a duplicate focus stop).

## Critical issues

1. **Diagram clickability is largely missing.** 78 of 83 diagrams have no `click` directives; `diagram-index.html` and `index.html` both explicitly tell users every diagram component opens its canonical page. Only `index.html`, `ad-overview.html`, `directory-partitions.html`, `forests-domains-trees.html` and `domain-controllers.html` deliver on that claim.
2. **Search fails entirely for directly-opened static files.** `assets/site.js` line 38 uses `fetch("assets/search-index.json")`, which Chromium blocks on `file://`; verified result: "No results for “lsdou”". Either ship an inline/fallback index or document that an HTTP server is required.
3. **Search has no multi-term support.** Whole-string `indexOf` scoring makes `"DACL inheritance"` return a single irrelevant result ("SACL"); combined concept queries — exactly what this cross-cutting knowledge base is about — are unreliable.

## Minor notes

- Duplicate glossary entries in the 284-entry index produce repeated results and ranking skew (LSDOU/DACL/RSoP twice; glossary aliases outrank canonical pages). De-duplicate by `slug` or boost canonical page entries.
- Figure captions are bold paragraphs rather than `<figure><figcaption>`; semantic markup would help assistive tech and CSS.
- Long LR Mermaid flowcharts become very small; consider `flowchart TD` or an explicit width/zoom for those figures.
- The mobile header hides Glossary / Sources / About (`site.css` line 153); they remain reachable through the hamburger sidebar and footer, but are not visible at a glance.
- The sidebar page filter matches only link text, not the concept aliases that global search indexes.
- Chrome logs a harmless `favicon.ico` 404; add a favicon to keep the console clean.
- `window.mermaid.version` reports `unknown` in this bundle, but rendering via `mermaid.run()` works on both `http://` and `file://`.
