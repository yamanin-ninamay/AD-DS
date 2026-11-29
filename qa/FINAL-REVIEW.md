# Final Independent Review — Active Directory Internals & Security

Reviewer: final independent QA subagent. Scope: read-only verification of `/tmp/opencode/adkb` and the built site `/tmp/opencode/adkb/site`. No content or build files were edited. (Two throwaway Chromium profile directories created for browser verification were removed afterward.)

## Verdict

**PASS. All five reported fixes are verified with concrete evidence, and no critical or high-priority issue remains that would block completion.** The site is a multi-page, ten-section plus utilities, cross-linked, diagram-rich, searchable, source-cited, neutral documentation site. The BloodHound boundary language and the configured-vs-effective / collected-vs-inferred distinctions are intact and actively policed. A stratified 15-page sample found no factual or terminology regression. Three low-severity wording/UX residuals are recorded in [Remaining issues](#remaining-issues); none rises to the level requiring a fix before publication.

## Verification of fixes (table)

| # | Reported fix | Verification evidence | Result |
|---|---|---|---|
| 1 | BloodHound pages: `groupPolicyOptions` → `gpOptions` + SharpHound constant note | `grep -rni "grouppolicyoptions" content/ site/ assets/ build.py` → only one hit: `content/bh/gpo-related-data.md:79`, the intentional sentence *"SharpHoundCommon uses an internal constant named `GroupPolicyOptions` whose value is the LDAP string `gpoptions`; the AD attribute itself is `gPOptions`/`gpOptions`"*. The three previously wrong pages now read `gpOptions`: `bh/gpo-related-data.md:79,85`, `bh/ldap-collection.md:63`, `bh/nodes.md:82`. Built HTML confirms (`site/gpo-related-data.html` contains 3× `gpOptions`, 3× `gPOptions`, 1× `GroupPolicyOptions` in the note; `site/ldap-collection.html` and `site/nodes.html` contain `gpOptions`). Added frontmatter ref `gPOptions attribute` → `learn.microsoft.com/.../a-gpoptions`. | **Verified** |
| 2 | All 83 Mermaid diagrams have generated `click` directives to internal pages | `build.py:39-81` (`add_diagram_clicks`) is invoked at `build.py:175`. Programmatic scan of `site/*.html`: 83/83 pages with `language-mermaid` have ≥1 click; **266** click directives total (1–7 per page); **0** broken targets, **0** malformed lines, **0** clicks referencing undefined nodes. Example: `site/index.html:60-66` has 7 clicks. Headless Chromium on `file:///tmp/opencode/adkb/site/index.html`: 1 SVG with 7 `<a xlink:href="…">` nodes; dispatching a click on the first navigated to `file:///…/site/directory-data-storage.html`. `kerberos-architecture.html`: 1 SVG, 2 clickable nodes. | **Verified** |
| 3 | Search loads `assets/search-index.js` on `file://`; multi-term tokenized queries; duplicate glossary entries de-duplicated | `site.js:37-47` prefers `window.ADKB_SEARCH_INDEX` and only falls back to `fetch(...json)`. All **191** HTML pages include `<script src="assets/search-index.js" defer>` (`site/index.html:11`). `site/assets/search-index.js` parses as `window.ADKB_SEARCH_INDEX = <284 entries>;` and byte-matches `search-index.json`. `site.js:78-91` splits the query on whitespace, requires every token to match (AND scoring) and penalizes `[Glossary]` by −10; `site.js:109-116` de-duplicates by `slug`. Live `file://` Chromium results: `LSDOU` → LSDOU first; `DACL inheritance` → Inheritance, DACL, Inheritance and Scope, ACE, Permission Evaluation (previously 1 irrelevant hit); `gPOptions` → GPO-Related Data, LDAP Collection, Nodes; `BloodHound effective permissions` → Effective Permissions, BloodHound vs Effective State, … — 12 unique results each, no duplicates. Canonical "AD Certificate Services (AD CS)" outranks the glossary entry. | **Verified** |
| 4a | Duplicate "Troubleshooting" titles disambiguated | 0 duplicate titles across 191 frontmatter files. `gp-troubleshooting.md` → `"Group Policy Troubleshooting"`; `troubleshooting-evaluation.md` → `"Evaluation Troubleshooting"`. | **Verified** |
| 4b | Six figure captions normalized | All **83** `**Figure:**` lines in content match the standalone pattern `**Figure: ….**` — 0 lines with trailing sentence text. The six named files are clean, e.g. `eval/effective-state.md:82`, `eval/configuration-precedence.md:81`. | **Verified** |
| 4c | Dead replication URL fixed | `grep` for `ad-ds/replicate/active-directory-replication-concepts` in `content/` and `site/` → 0 hits. `content/utility/diagram-index.md:19` now uses `.../ad-ds/get-started/replication/active-directory-replication-concepts`; 7 content pages use the working URL. | **Verified** |
| 4d | 8 inline-only URLs added to refs | All 8 fragments now occur on `url:` lines in frontmatter of the expected pages: `ms-adts/989e0748` (ldap-authentication), `ms-pac/2f9cae55` + `ms-pac/6e95edd3` (kerberos-tickets), `ms-sfu/4a624fb5` (kerberos-architecture), `cc772633` (sid-filtering-and-trust-hardening), `cc779631` (loopback-processing), `configuring-kerberos-over-ip` (ntlm), `restricted-tokens` (effective-permissions). All 8 appear in `site/references.html`; that file has 1,086 external-link rows matching 1,086 frontmatter refs across 300 unique URLs. | **Verified** |
| 4e | 23 known dates filled | All 23 expected values match exactly across the 8 named files (e.g. `admin-sdholder` 2025-05-12/07-02/07-09/2018-05-31; `security-settings-engine` 2017-04-19 ×2, 2017-10-16, 2018-05-31, 2024-10-30; `service-security-model` 2018-05-31 ×2, 2017-04-19, 2026-09-14, 2025-07-01, 2025-06-30). Remaining `n.d.` = 208 = 222 − 23 + 9 newly added undated refs, internally consistent. | **Verified** |
| 4f | Eight minor wording fixes | Confirmed: `kerberos-tickets.md:96` now "loosely synchronized clocks (tolerance on the order of five minutes)"; `identity-resolution.md:120` is a real Markdown link to `[MS-ADTS]: Simple Authentication`; `bh-editions.md:66` caveats 4.3.1 as the research version-selector, not a dated deprecation notice; `rsop.md:66-68` removes the WMI→Modeling edge (W→Results only; A2→Modeling); `evidence-and-verification.md:81-82` separates `secedit` database snapshot from `auditpol /get` LSA-enforced effective policy; `configuration-precedence.md:79` adds the direct-PSO conflict case; `lsdou.md:102` caveats the single-local-GPO claim; `data-limitations.md:122-124` no longer self-links `[[data-limitations]]`. | **Verified** |
| 5 | `build.py` and `validate.py` both pass | Re-run in this review; exact output below. Both exit 0. | **Verified** |

## Build output

Exact stdout (exit code 0 for both):

```
$ cd /tmp/opencode/adkb && python3 build.py
Built 191 pages + home; 284 search entries into /tmp/opencode/adkb/site

$ cd /tmp/opencode/adkb && python3 validate.py
Checked 191 content files, 191 nav slugs, 83 pages with figures.
Findings: 0 errors, 0 warnings
```

## Sample check

Stratified 15-page sample (one to three pages from each of the ten sections plus tools/BH), read in full or in their substantive sections. No regression, no factual or terminology error introduced by the fixes; canonical distinctions preserved on every page.

| # | Page (section) | Focus checked | Outcome |
|---|---|---|---|
| 1 | `foundations/ad-overview.md` | Seven-layer model, forest vs domain boundary, defaults as environmental claims | Accurate; layer model explicitly "not a pipeline" |
| 2 | `foundations/directory-partitions.md` | Partition types, crossRefs, one `NTDS.dit` per DC, GC partial replica | Accurate (one wording glitch noted below) |
| 3 | `acls/security-descriptors.md` | Self-relative layout, control bits, NULL vs empty DACL, SDDL projection, owner rights | Accurate |
| 4 | `acls/dacl.md` | ACE-walk stop conditions, deny-as-ordering-artifact, canonical ACE order, remote effective-access trap | Accurate |
| 5 | `acls/permission-evaluation.md` | Three inputs, short-circuits, MIC before DACL, MAXIMUM_ALLOWED caveat, SDProp 60 min | Accurate |
| 6 | `gp/gpo-storage.md` | GPC/GPT two-store model, FRS-or-DFSR caveat, independent replication paths | Accurate |
| 7 | `gp/rsop.md` | Results vs Modeling, CSE WMI store, no local GPOs in Modeling, fixed diagram edge | Accurate; fix intact |
| 8 | `gp/lsdou.md` | LSDOU order, per-link enforcement vs container blocking, LGPO caveat | Accurate; fix intact |
| 9 | `auth/kerberos-architecture.md` | AS/TGS/AP, `krbtgt`, optional AP-REP, WS2025 `SupportedEncryptionTypes` caveat | Accurate |
| 10 | `auth/kerberos-tickets.md` | PAC as MS extension, signature buffers, S4U2proxy, clock-skew wording | Accurate; fix intact |
| 11 | `auth/identity-resolution.md` | UPN/sAMAccountName, LDAP bind order, name vs SID, Entra DS product caveat | Accurate; fix intact |
| 12 | `eval/configuration-precedence.md` | GPO precedence, FGPP direct-PSO conflict, audit-policy precedence | Accurate; fix intact |
| 13 | `eval/evidence-and-verification.md` | Four evidence layers, tool-to-layer table, `auditpol` vs `secedit` | Accurate; fix intact |
| 14 | `bh/gpo-related-data.md` | `gpOptions`/SharpHound constant, nine-point provenance table, no RSoP/GPT parsing | Accurate; guardrail and fix intact |
| 15 | `tools/adsi-edit.md` | Raw vs calculated view, one DC per connection, Effective Access not a live token | Accurate |

Cross-check beyond the sample: `grep` found no `gPLink`/`gpOptions` contradiction between GP and BH pages; no unresolved `[[…]]`/`{{…}}` tokens; 44,043 internal links with 0 broken targets.

## Requirements checklist

| Requirement | Evidence | Status |
|---|---|---|
| Multi-page, not single-page | 191 content HTML files + `index.html`; build reports "191 pages + home" | ✅ |
| 10 sections + utilities | `data/nav.yaml`: 10 section ids (`foundations, directory, windows, acls, gp, auth, eval, bh, defend, tools`) plus 5 `utilities` entries; 11 `<details class="nav-section">` in the sidebar | ✅ |
| Cross-linked | 44,043 internal page links, 0 broken; `validate.py` 0 errors; all `[[slug]]` and `related` targets resolve; prev/next on content pages | ✅ |
| Diagram-rich | 83 Mermaid figures on 83 pages, all with captions, prose, sources, a source disclosure, and ≥1 clickable internal link (266 total) | ✅ |
| Searchable | Global search on all pages; works directly from `file://`; multi-term tokenized AND scoring; de-duplicated results; glossary penalty keeps canonical pages on top | ✅ |
| Source-cited | 1,086 frontmatter refs / 300 unique official-domain URLs; 191/191 built pages have `<ol class="references">`; `references.html` mirrors all 1,086 rows; dead URL removed | ✅ |
| Neutral, simple UI | `assets/site.css` white/`#f7f8fa`/gray palette with restrained `#2a5d8f` accent; no gradients/neon/animation clutter; responsive 3-column → mobile; earlier QA contrast pass and favicon now present | ✅ |
| BloodHound explicitly NOT a universal config scanner | All 27 `content/bh/*.md` carry the point-in-time/collected-data guardrail and link the three mandatory boundary pages (26/27 pass a literal self-link check because `data-limitations` correctly no longer self-links); `bloodhound-tool.md:81` explicitly says *"'BloodHound is a configuration scanner' is incorrect"* | ✅ |
| Configured vs effective maintained | Canonical `source-vs-result`, `gpos-and-effective-configuration`, `effective-state`, `permission-evaluation` pages; `configured` appears on 124 pages, `effective` on 152; sampled pages consistently separate stored policy from evaluated/observed result | ✅ |
| Collected vs inferred maintained | `collected` 59 pages, `inferred` 22, `modeled` 38, `point-in-time` 48; BH provenance tables label collected/modeled/inferred/analyst-supplied (e.g. `GPOLocalGroup` always "inferred", composite edges always "calculated/modeled") | ✅ |

## Remaining issues

**No critical or high-priority issue was found.** Nothing below requires fixing before declaring completion.

1. **Low — two pre-existing wording glitches** (not regressions from the five fixes):
   - `content/foundations/directory-partitions.md:61` (rendered `site/directory-partitions.html:56`): *"The partition is a replication and **lightning** concept"* — "lightning" is a corrupted word, almost certainly meant to be "logical".
   - `content/foundations/ad-overview.md:120`: *"This is **a** orientation hub"* → should be "an orientation hub".

2. **Low — generated diagram clicks are occasionally semantically off-target.** The heuristic in `build.py:39-81` can match a generic word in a node label to the wrong page. Example: `site/lsdou.html` maps `B["Block Inheritance: container property"]` and `E["Enforced: link property"]` both to `attributes.html` (expected `block-inheritance.html` and `enforced-gpos.html`); 8 clicks across the site target `attributes.html` and several are generic rather than canonical. All targets are valid internal pages, so navigation never breaks — this is a polish issue only.

3. **Low — residual minor items explicitly out of scope of the five fixes** (carried from prior QA, none blocking): search input lacks full `role="combobox"`/`aria-expanded` ARIA wiring; figure captions are bold paragraphs rather than `<figure>/<figcaption>`; long left-to-right Mermaid flowcharts scale small on narrow screens; a few `auth/*` pages still attach the Entra DS forest-trust article to general AD DS trust claims without a product-scope label (the product-specific limitations are at least called out in prose); utility pages still describe the deprecated readthedocs shell simply as "BloodHound Documentation"; minor URL-variant duplication (`rfc4120` vs `rfc4120.html`, archived-Learn query-string/case variants).
