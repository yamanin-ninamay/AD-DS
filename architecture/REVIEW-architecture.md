# Architecture Review — AD Internals & Security Knowledge Base

Scope reviewed: `KNOWLEDGE-ARCHITECTURE.md`, `DIAGRAM-PLAN.md`, `UI-PLAN.md`, `STYLE-GUIDE.md`, `data/nav.yaml`, `data/glossary.yaml`, `build.py`, `templates/page.html`, `assets/site.{css,js}`, and research reports 02–06. `PAGE-HIERARCHY.md` is absent; `data/nav.yaml` is the sole hierarchy source and is treated as authoritative.

## Verdict

The high-level thesis (L1–L7 layered model, configured vs effective, collected vs inferred) is strong and matches the user's core requirement. The ten-domain partition in `KNOWLEDGE-ARCHITECTURE.md` §3 maps cleanly to the ten sections in `nav.yaml`, and the UI/build stack is coherent and mostly implemented. **However, the design is not yet safe to author from.** It has (a) one broken canonical cross-link that will fail the build if followed, (b) two missing research reports for exactly the two weakest sections, (c) several duplicate/overlapping page definitions with no naming rule, (d) no canonical home for AD CS, MIC, AdminSDHolder, the security-settings engine, or registry-policy/ADMX — all of which are required to explain "where information resides" and "configured vs effective", and (e) a diagram plan materially thinner than the diagrams the research reports explicitly recommend. The BloodHound framing is good in principle ("not a universal config scanner" is stated in research 05 and implied by `what-bh-does-not-represent`), but the 27-page BH section needs an explicit editorial guardrail so it does not become the site's centre of gravity.

Do not start content authoring until the Critical issues are resolved.

## Critical issues (must fix)

1. **Broken required cross-link: `[[authorization]]`.** `KNOWLEDGE-ARCHITECTURE.md` §5 "Identity question path" ends at `authorization`, but `authorization` does not exist in `nav.yaml` (only `authentication-vs-authorization` does). `build.py::resolve_links` fails the build on unresolved `[[slug]]`. Fix §5 to use `[[authentication-vs-authorization]]`, or add an `authorization` alias/slug to nav. This is a guaranteed build failure if authors follow the documented path.

2. **Two of seven research reports are missing.** The design baseline is "to be reconciled with the seven research reports", but `research/` contains only 02–06. Reports 01 and 07 are absent — and by numbering they almost certainly back **Foundations/Directory** and **Defensive Auditing/Tools**, the two least-specified sections. `nav.yaml` has 13 foundations + 15 directory + 16 defend + 13 tools pages (~57 pages) with no research synthesis behind them. Authoring these now risks invented, superficial, or source-poor content. Reconcile before authoring.

3. **Duplicate "Permission Evaluation" pages.** `permission-evaluation` (section `acls`) and `permission-evaluation-eval` (section `eval`, `canonicalRef: true`) both exist. §4 explicitly says the canonical home is `permission-evaluation` and §7 "covers policy evaluation and links to it". `permission-evaluation-eval` has a unique slug, so `canonicalRef: true` is a no-op in `build.py::render_sidebar` — the build will require a second full content page for the same concept. Remove `permission-evaluation-eval` from nav and have `policy-evaluation` link to `permission-evaluation`.

4. **Duplicate "Inheritance" titles.** `acls/inheritance` and `gp/inheritance` (slug `gp-inheritance`) are both titled "Inheritance". `build_indexes` uses these titles for search results, related chips, breadcrumbs and prev/next, producing two indistinguishable entries. Rename to "ACL Inheritance" and "GPO Inheritance" in `nav.yaml`.

5. **No canonical home for AD CS / PKI.** Research 05 devotes a full data category (10) to AD CS and defines `ADCSESC*` composite edges, ESC preconditions and the registry-authoritative CA security descriptor, but `nav.yaml`, `glossary.yaml` and `DIAGRAM-PLAN.md` contain no AD CS page, term or diagram. This is a direct hole in "what BloodHound collects/models/infers" and in AD security coverage. Add the pages listed below.

6. **Missing bridge from GPO configuration to Windows enforcement.** The GPO cross-link path in §5 stops at `client-side-extensions` → `gpos-and-effective-configuration` → RSoP. There is no canonical page for the Security Settings engine (`scecli.dll`/`scesrv.dll`), `Secedit.sdb`, security templates, or **tattooing** — the mechanisms by which a GPO becomes registry/SAM/LSA/SCM/filesystem state and why configured ≠ effective (research 03 §15, research 04 §10–11). Without it the site's central thesis is asserted but not explained. Add `security-settings-engine`.

7. **Missing registry-policy/ADMX canonical page.** Research 03 §§3, 14 detail `registry.pol` → HKLM/HKCU `Policies` keys, the Central Store and ADMX/ADML as authoring metadata (not applied config). No page or glossary term covers this, so "where GPO configuration exists" is incomplete. Add `registry-policy-and-admx`.

8. **BloodHound section needs an explicit "not a config scanner" guardrail.** The architecture never states a section-wide rule that every BH page must link to `what-bh-does-not-represent` / `data-limitations` / `bh-vs-effective-state` and state which evidence layer it describes. With 27 BH pages plus `bloodhound-tool`/`sharphound-tool`, the risk of the site reading as "BloodHound shows you AD configuration" is real — precisely what the user forbids. Add a binding §4-style rule and a prominent note on `bh-architecture` and `about`.

## Recommended additions (with exact slugs)

Add to `data/nav.yaml` (section in parentheses) and to `glossary.yaml` / `DIAGRAM-PLAN.md` as noted. Titles are proposed canonical titles.

| Slug | Title | Section | Why |
|---|---|---|---|
| `ad-certificate-services` | AD Certificate Services (AD CS) | `auth` | PKI hub: templates, CAs, NT Auth, enrollment, ESC preconditions; backs BH Category 10. |
| `certificate-templates` | Certificate Templates | `auth` | Object attributes and enrollment rights; ENROLL/ESC nodes. |
| `enterprise-ca-and-ntauth` | Enterprise CA and NT Auth Store | `auth` | Where PKI trust lives in configuration NC; CA registry vs AD copy. |
| `security-settings-engine` | Security Settings Engine and Secedit.sdb | `windows` | `scecli.dll`/`scesrv.dll`, `.inf` merge, `Secedit.sdb`, tattooing; the GP→OS bridge. |
| `registry-policy-and-admx` | Registry Policy, ADMX and the Central Store | `gp` | `registry.pol`, Policies keys, authoring metadata vs applied config. |
| `mandatory-integrity-control` | Mandatory Integrity Control (MIC) | `acls` | Mandatory layer evaluated before the DACL (research 02 §7); integrity SID in token. |
| `admin-sdholder-and-protected-objects` | AdminSDHolder and Protected Objects | `acls` | SDProp, `adminCount=1`, protected objects ignore OU delegation; BH `ProtectAdminGroups`. |
| `sid-filtering-and-trust-hardening` | SID Filtering and Trust Hardening | `auth` | Trust boundary SID filtering, SID history, name-suffix routing (research 06 §13). |
| `identity-resolution` | Identity Resolution | `auth` | UPN/sAMAccountName/DN/GUID/SID/SPN resolution decision path (research 06 §14). |
| `service-security-model` | Service Security Model | `windows` | SCM SD, service SD, service logon right, account types (research 04 §9); backs `service-acls`. |

Extend existing canonical pages rather than adding narrow ones:
- `service-accounts`: add **dMSA** and **virtual accounts** (research 06 §9); do **not** create a "logon rights" page — `user-rights` should stay the single canonical home for logon rights + privileges (the user explicitly warns against logon-rights narrowness).
- `where-permissions-exist` / `where-windows-configuration-exists`: add pointers to AD CS and PKI registry locations.
- `data-limitations` / `what-bh-does-not-represent`: explicitly cover AD CS registry-authoritative SD, `GPOLocalGroup` inference, session TTL and post-processed edges.

## Cross-link fixes

Add these to `KNOWLEDGE-ARCHITECTURE.md` §5 and to the `related` frontmatter of the named pages:

- **Fix the broken link first:** `identity` path → `authentication-vs-authorization` → `permission-evaluation` (not `authorization`).
- **Permission path is missing its "where" layer:** `where-permissions-exist` → `where-ad-permissions-exist` / `where-windows-security-settings-exist` / `configuration-sources` → then the ACL pages. Also `effective-permissions` → `group-membership-resolution` → `security-tokens` (evaluation context), plus → `sid-history` and → `admin-sdholder-and-protected-objects`.
- **Tool page is unnamed** in the permission/evidence paths: name `adsi-edit` (raw SD) and `microsoft-diagnostic-tools` (`whoami`, `secedit`) instead of generic "tool page".
- **GPO path is missing storage placement and the OS bridge:** `gpo-storage` ↔ `sysvol` ↔ `directory-partitions`; `gpo-links` → `organizational-units` / `sites-and-subnets` (gPLink lives on the SOM); `security-filtering` → `gpc` / `ad-acls` / `permission-evaluation` (GPC DACL, Read + Apply GP); `client-side-extensions` → `security-settings-engine` → `user-rights` / `local-security-policy` / `registry-acls` / `file-folder-acls` / `service-security-model`. Add the explicit "GPC DACL ≠ GPT ACL" link from `security-filtering` to `gpos-and-effective-configuration`.
- **Identity path:** `kerberos-tickets` (PAC) → `security-tokens` / `group-membership-resolution` (PAC → token); `delegation` → `service-accounts` / `sid-filtering-and-trust-hardening`; add `identity-resolution` between `users` and `security-principals`.
- **Evidence path:** `evidence-source-map` is orphaned from the four required families (it appears only in `build.py`'s learning paths). Add `evidence-and-verification` → `evidence-source-map` → `evidence-sources-and-reliability`, and `data-source-vs-result` → `source-vs-result` with a "same distinction, different scope" note. Add `default-vs-customized` → `configuration-verification` / `security-baselines` → `configuration-drift` (the user's "actual config vs defaults" path).
- **BloodHound rule:** every page under `bh` must link `what-bh-does-not-represent`, `data-limitations` and `bh-vs-effective-state`; specifically `gpo-related-data` → `rsop` / `gpos-and-effective-configuration` with the explicit note that BH models GPO *linkage/scope*, not RSoP; `acl-collection` → `permission-evaluation` / `effective-permissions` with "stored SD, not simulated token evaluation"; `sessions-and-local-groups` → `security-tokens` / `logon-sessions`.
- **CanonicalRef rules missing from §4:** add `collectors` (canonical) vs `sharphound-tool` (tool mechanics only), `bh-architecture` vs `bloodhound-tool`, `data-collection`/`collection-output` vs `sharphound-tool`, `rsop`/`gp-results`/`gp-modeling` (canonical concepts) vs `rsop-and-policy-results` (verification aggregation only), and `security-policy` (canonical) vs `local-security-policy` (local store) vs `security-policy-interfaces` (tool).

## Build-contract risks

1. **`canonicalRef` semantics are undocumented.** `build.py::render_sidebar` suppresses a nav entry only when its slug was first seen in a *different* section. On unique-slug pages with `canonicalRef: true` (`gp-results-tool`, `gp-modeling-tool`, `bloodhound-tool`, `sharphound-tool`, `permission-evaluation-eval`) the flag does nothing — full content files with ≥3 refs are still required. Document the flag or remove it from those entries.

2. **Duplicate nav slugs leak ugly titles.** `service-accounts` and `managed-service-accounts` appear in both `directory` and `auth`; the first occurrence wins in `build_indexes`, so search results, related chips and breadcrumbs show **"Service Accounts (canonical)"**. Remove "(canonical)" from titles and rely on `canonicalRef` for placement.

3. **Duplicate content files impossible.** `build.py` raises on duplicate content slugs. Because nav lists `service-accounts` twice, authors must create exactly one content file. This contract must be stated in the style guide; otherwise a second file will hard-fail the build.

4. **Home is undeclared.** `build.py` line 384 requires a content page with slug `index`, but `nav.yaml` has no `index` entry (utilities list only glossary/references/about/diagram-index). Result: home has no nav-defined title/aliases, no sidebar active state, and is easy to drop accidentally. Declare `index` in utilities (and avoid double-counting it in `search_index`, which already adds home manually) or document the exception explicitly.

5. **§8 overstates validation.** The build fails on unresolved links, missing frontmatter keys, duplicate content slugs and nav pages without content. It does **not** enforce STYLE-GUIDE's ≥3 refs, ≥3 `related` links, "What this page does not tell you", mermaid caption + `Sources:` line, valid `meta.section`, or valid `glossary[].page` targets. A stale glossary `page` renders a dead `slug.html` link silently. Add these checks to `validate.py`.

6. **`[[slug]]` inside Mermaid fences silently fails.** `resolve_links` skips fenced code blocks, so `[[slug]]` written inside a diagram is neither resolved nor reported. `DIAGRAM-PLAN.md` already asks for `click` directives or adjacent `[[slug]]` text — make that a validated rule.

7. **Diagram index depends on an exact caption regex.** `render_diagram_index` matches `**Figure: ….**` only; a caption without the trailing period is not indexed, with no warning. Validate captions and the required `**Sources:**` line at build time.

8. **Prev/next uses `.index()` on an `ordered_slugs` list that contains duplicate slugs.** On `service-accounts` the buttons always follow the `directory` occurrence; navigation from the `auth` listing is misleading.

9. **Placeholder collision risk is low but real.** `PLACEHOLDER_RENDERERS` is applied to every page body before markdown, and final `{{...}}` replacement is global over the whole template — any literal `{{SUMMARY}}`-style text in a page will be substituted. Reserve the `{{...}}` namespace in the style guide.

## Minor notes

- `UI-PLAN.md` says the right panel hides at ≤1100px; `site.css` uses 1180px. Align the doc.
- `UI-PLAN.md`'s evidence-badge example omits `calculated` and `source`, which `build.py::EVIDENCE_LABELS` and `STYLE-GUIDE.md` §8 support. Align the doc.
- The TOC is inserted twice into every page (mobile `<details>` and context aside). No duplicate IDs, but `IntersectionObserver` highlights both copies; harmless, worth noting.
- Mobile (`≤820px`) hides `.top-links`, removing quick Glossary/Sources/About links; they remain reachable in the sidebar drawer's "Reference" section. Acceptable.
- Glossary has a stub term "Security Filtering (GPO)" whose definition is "See Security Filtering." It becomes a redundant search entry. Remove it.
- Glossary aliases collide: `secpol.msc` appears under both `local-security-policy` and `security-policy-interfaces`; "Logon Right" is an alias of `User Right` (fine, but keep `user-rights` the only logon-rights page).
- Glossary gaps beyond the Critical list that the user's requirements imply: **Authentication**, **Authorization**, **Collected / Derived / Calculated / Effective / Observed / Inferred / Modeled / Source data** (the badge vocabulary), **Post-processing**, **Composite edge**, **Traversable / Non-traversable edge**, **Attack Path**, **HasSession**, **GPLink (edge)**, **Scope of Management (SOM)**, **ADMX/ADML**, **Central Store**, **registry.pol**, **Tattooing**, **Secedit.sdb**, **Restricted Groups**, **nTSecurityDescriptor**, **SID filtering**, **dMSA**, **Virtual account**, **AD CS / Certificate Template / Enterprise CA / NT Auth store**, **Identity resolution**.
- `DIAGRAM-PLAN.md` lists 39 figures but does not assign each figure to an exact page slug. Add a "host page" column so the diagram index is deterministic.
- Diagram gaps relative to the research reports' own recommendations (in priority order): `Generic mapping (request bits → stored AD rights)`; `Owner short-circuit + NULL vs empty DACL`; `Delegation + AdminSDHolder/SDProp loop`; `Security-policy configuration-to-effective-state pipeline with tattooing`; `Service security model (SCM SD / service SD / logon right / token)`; `Auditing and event-channel map`; `Credential-protection architecture`; `PAC anatomy and consumption`; `Windows authentication stack (SSPI/SSPs)`; `Identity resolution decision tree`; `Trust-boundary SID filtering`; `Token creation and cross-domain group-scope matrix`; `AD CS enrollment and ESC preconditions`; and the BH-specific `Product/version lineage`, `Collection-method coverage matrix`, `Privilege dependency ladder`, `Node/edge taxonomy with traversability`, `Session temporal/TTL`, `Reconciliation and retention`, and `Trust/collection-scope map`.
- The ~180-page nav with 300-word minimums and ≥3 verified refs per page is an authoring load that invites padded, repetitive pages. The de-duplication rules in §4 must be expanded (see Cross-link fixes) before content agents start, and short "definition" pages should be merged where they only restate a canonical page.
