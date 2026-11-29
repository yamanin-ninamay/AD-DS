# Content-Integrity & Testing Review — Active Directory knowledge base

Reviewer: independent QA subagent. Scope: read-only inspection of `/tmp/opencode/adkb`. No content or code was modified.

## Verdict

**PASS, with minor notes.** The site builds and validates with zero errors and zero warnings, all ten spec sections have dedicated nav slugs and content, every topic explicitly named in the brief (AD CS, registry policy, AdminSDHolder, SID filtering, identity resolution) has a dedicated, substantive page, the BloodHound section-wide guardrail is fully compliant on all 27 `bh/*.md` pages, all glossary terms resolve to real pages, and the diagram index is internally consistent (83 figures = 83 entries). No STUB/TODO/FIXME markers, no duplicated paragraph boilerplate, and no empty sections were found.

The only findings are cosmetic/consistency items: two different pages share the display title "Troubleshooting", six figure captions carry trailing sentence text on the caption line, a handful of "next hop" links in the conceptual paths are indirect (routed via hub pages), and the DIAGRAM-PLAN.md host/caption targets have drifted from the actual figure placement. None of these break navigation, links, or guardrail compliance.

## Automated results

Exact output of the three required commands (all exit code 0):

- `python3 build.py`: `Built 191 pages + home; 284 search entries into /tmp/opencode/adkb/site`
- `python3 validate.py`:
  - `Checked 191 content files, 191 nav slugs, 83 pages with figures.`
  - `Findings: 0 errors, 0 warnings`
- `python3 scripts/report_invalid_links.py`: `Total files with invalid targets: 0`

Additional greps/checks performed:

- **STUB / TODO / FIXME / PLACEHOLDER / TBD / "coming soon" / lorem ipsum**: no real markers. The only `placeholder` hits are legitimate technical prose (placeholder SIDs such as Creator Owner / Principal Self, and generic-right "placeholders" in `windows/sids.md`, `directory/security-principals.md`, `acls/access-masks.md`, `acls/ownership.md`, `acls/ace.md`, `acls/generic-permissions.md`). `validate.py` also explicitly scans for `STUB` and reserved `{{TOKEN}}` tokens — 0 findings.
- **Duplicated paragraph boilerplate**: 0 blocks of >160 words shared across any two content files.
- **Empty sections**: 0. The single heuristic hit (`content/directory/ldap-operations.md:47 ## How it works`) is a valid parent heading containing `### Bind`, `### Search`, etc. — not empty.
- **Duplicate slugs**: 0 in frontmatter. In `nav.yaml` only `service-accounts` and `managed-service-accounts` repeat, both marked `canonicalRef: true`, which is the intended navigation convenience; each has exactly one content file.
- **Stale artifacts**: `qa-validation.txt` and `validation-inprogress.txt` contain an older snapshot (`6 errors, 25 warnings`, mostly missing `related`/refs on utility pages). The current `validate.py` run is clean — those were fixed.

## Missing or thin topics (exact slugs)

**No topic from the brief is missing.** The ten-section spec maps one-to-one to `nav.yaml` (verified: 10 sections, 13/15/13/24/29/20/18/27/16/13 pages respectively, plus 5 utilities), and all named gap-candidates have dedicated pages:

| Required topic | Slug(s) | Body words |
|---|---|---|
| AD CS | `ad-certificate-services`, `certificate-templates`, `enterprise-ca-and-ntauth` | 1624 / — / — |
| Registry policy | `registry-policy-and-admx` (+ `security-settings-engine`) | 841 |
| AdminSDHolder | `admin-sdholder-and-protected-objects` | 1265 |
| SID filtering | `sid-filtering-and-trust-hardening` | 1025 |
| Identity resolution | `identity-resolution` | 1297 |

Canonical pages are substantive and unique: `permission-evaluation` (1788 words, 1 file), `service-accounts` (1652, 1 file), `user-rights` (1148, 1 file), `managed-service-accounts` (1 file). No logon-rights-only page exists (`find` for `*logon*right*` returned none) — `user-rights` is the sole home.

Thinnest substantive pages (all still within the STYLE-GUIDE §9 targets): `analysis` 563, `generic-permissions` 583, `collection-output` 623, `gp-modeling` 626, `path-models` 641, `ldap-collection` 647. Utility pages (`diagram-index` 97, `glossary` 123, `references` 186, `about` 385) are intentionally short. Nothing is a stub.

DIAGRAM-PLAN drift (minor, not a content gap): captions were renamed to descriptive phrasing and some figures moved to different hosts. Nine host pages named in DIAGRAM-PLAN §Host page map have no figure on that exact page — `ad-ds-and-entra-id`, `lsass`, `security-policy`, `object-specific-permissions`, `gpos-and-effective-configuration`, `service-principal-names`, `delegation`, `bh-vs-effective-state`, `aduc` — and five "additional figure" hosts have none: `access-masks`, `service-security-model`, `credential-architecture`, `bh-editions`, `sessions-and-local-groups`. The concepts are nonetheless covered by other figures (83 total, e.g. "Logical structure — forest boundary, trees, domains and OUs", "PAC anatomy", "User-rights lifecycle", "SharpHound collection methods to output files"), so this is authoring-plan drift rather than missing coverage.

## Broken navigation / links

- `validate.py`: 0 errors — every content slug is declared in `nav.yaml`, every `[[slug]]` resolves, every `related` target is valid, every nav slug has a content file, and every generated HTML link points to an existing page.
- `report_invalid_links.py`: `Total files with invalid targets: 0`.
- 191 content files = 191 nav slugs; no orphan content files.
- No unresolved `[[...]]` or `{{...}}` tokens in generated HTML.
- **One naming collision**: `content/gp/gp-troubleshooting.md` and `content/eval/troubleshooting-evaluation.md` both use `title: "Troubleshooting"` (and both are labelled "Troubleshooting" in nav). Their content and slugs are genuinely distinct (GP processing-phase troubleshooting vs. layer-by-layer evaluation troubleshooting), so this is not duplicated content, but the identical sidebar/search label conflicts with the "no two pages with the same concept title" goal. Recommend disambiguating to "Group Policy Troubleshooting" and "Evaluation Troubleshooting".

## Terminology consistency

- `STYLE-GUIDE.md §2` canonical terminology is followed throughout; no "Azure AD" used where "Entra ID" is required except as a documented legacy alias, and the ACL/GPC-vs-GPT/configured-vs-effective/collected-vs-modeled distinctions are consistently drawn.
- Glossary: 93 terms, **0 empty `page` values, 0 invalid page slugs**, all mapped to real nav slugs. Every explicitly listed term (ACL, ACE, DACL, SACL, Security Descriptor, SID, SID History, Security Principal, Security Token, Access Mask, Extended Right, Inheritance, Owner, Effective Permissions, GPO/GPC/GPT, SYSVOL, LSDOU, CSE, RSoP, OU, LDAP, DN, Global Catalog, FSMO, Replication, Kerberos, TGT, SPN, NTLM, PAC, Delegation, Trust, gMSA, UPN, LSASS, User Right, Security Policy, BloodHound, SharpHound, AD CS, Certificate template, NT Auth store, Identity resolution, AdminSDHolder, registry.pol, ADMX, SID filtering, dMSA, Tattooing, Secedit.sdb, Integrity level, Effective State, Configuration Drift) is present as a term or alias.
- No duplicated paragraph boilerplate between pages (see Automated results).

## BloodHound compliance

**Fully compliant.** All 27 `content/bh/*.md` pages:

1. declare an evidence layer (`**Evidence layer:**` / collected / derived / inferred / modeled / observed),
2. link all three mandatory pages — `what-bh-does-not-represent`, `data-limitations`, `bh-vs-effective-state` — verified 27/27 via `[[slug]]` grep, and
3. contain the exact guardrail sentence: "A BloodHound graph is a point-in-time model of collected data, **not** a live Windows configuration evaluator or an authoritative source of effective permissions."

The additional `§4b` pages outside `bh/` (`collectors`, `data-collection`) also satisfy all three requirements. Specific mandates pass:

- `gpo-related-data`: links `rsop` and `gpos-and-effective-configuration`; states "BloodHound models GPO **linkage and scope**, not RSoP and not effective configuration."
- `acl-collection`: links `permission-evaluation` and `effective-permissions`; states "A stored security descriptor is **not** a simulated token evaluation" and that the collector does not evaluate deny ACEs, token group expansion, integrity levels, etc.
- `sessions-and-local-groups`: links both `security-tokens` and `logon-sessions`.
- `data-interpretation`, `defensive-use`, `analysis`, `nodes`, `edges`, `graph-relationships`, `data-processing`, `bh-vs-admin-tools`, `bh-vs-effective-state` all carry the guardrail sentence in their opening paragraph.

## Cross-link family coverage

All four required families exist and each named slug is linked from at least 6 content pages (counts are number of files containing an `[[slug]]` link):

- **Permission path**: `where-permissions-exist`(9) → `ad-acls`(32) / `file-folder-acls`(13) / `registry-acls`(11) / `service-acls`(6) → `security-descriptors`(31) → `dacl`(23) → `ace`(19) → `permission-evaluation`(89) → `effective-permissions`(53) → audit/BloodHound limitation pages (`acl-auditing` 23, `data-limitations` 36).
- **GPO path**: `gpo-storage`(19) → `gpo-links`(14)/`gpo-scope`(16)/`security-filtering`(23)/`wmi-filtering`(23) → `gp-processing`(31)/`lsdou`(20)/`loopback-processing`(14) → `client-side-extensions`(16) → `gpos-and-effective-configuration`(34) → `rsop`(25)/`gp-results`(36) → `gpo-auditing`(17) → `gpo-related-data`(10).
- **Identity path**: `users`(8) → `identity-resolution`(9) → `security-principals`(22) → `sids`(15) → `groups`(16)/`group-scope-and-membership`(9) → `security-tokens`(49) → `authentication-fundamentals`(17)/`authentication-vs-authorization`(7) → `kerberos-architecture`(14)/`kerberos-tickets`(22) → `group-membership-resolution`(21) → `permission-evaluation`(89).
- **Evidence path**: `evidence-and-verification`(14) → `evidence-source-map`(24) → `evidence-sources-and-reliability`(14) → `adsi-edit`(45)/`microsoft-diagnostic-tools`(20) → `source-vs-result`(21) → `bh-vs-effective-state`(34); "actual vs default" adds `default-vs-customized`(12) → `configuration-verification`(16)/`security-baselines`(6) → `configuration-drift`(19).

Strict page-to-page adjacency is mostly intact; the following hops are not a direct `[[link]]` on the preceding page but are reachable via hub pages and remain conceptually intact (minor): permission path `file-folder-acls → registry-acls`, `registry-acls → service-acls`, `acl-auditing → data-limitations`; GPO path `gpo-storage → gpo-links`, `loopback-processing → client-side-extensions`, `client-side-extensions → gpos-and-effective-configuration`, `gp-results → gpo-auditing`; identity path `kerberos-tickets → group-membership-resolution`; evidence path `adsi-edit → microsoft-diagnostic-tools`. The required GPO-to-OS sub-path is present (e.g. `security-filtering` links `gpc`/`ad-acls`/`permission-evaluation`, and `gpos-and-effective-configuration` distinguishes the GPC DACL from the GPT ACL).

## Minor notes

1. **Duplicate display title** "Troubleshooting" on `gp-troubleshooting` and `troubleshooting-evaluation` (see Broken navigation).
2. **Caption formatting**: six captions have trailing explanatory sentence text on the same line rather than standing alone — `content/eval/configuration-precedence.md:81`, `where-permissions-exist.md:71`, `source-vs-result.md:78`, `configuration-sources.md:63`, `where-gpo-configuration-exists.md:68`, `effective-state.md:82`. The bold caption span itself is exact (`**Figure: Name.**`), all are indexed correctly, but this is a slight deviation from STYLE-GUIDE §9b's "exactly" wording.
3. **Diagram index consistency verified**: 83 `**Figure: …**` captions in content = 83 `<li>` entries in `site/diagram-index.html` = 83 named entries; 0 unindexed figures. (A naive exact-string comparison shows 4 differences solely because apostrophes are HTML-escaped as `&#x27;`.)
4. **Stale QA files**: `qa-validation.txt` and `validation-inprogress.txt` should not be mistaken for current state — they record an older run with 6 errors / 25 warnings; the live `validate.py` reports 0/0.
5. **Search entries (284) exceed page count (191)** because aliases are indexed — expected, not an error.
6. BloodHound pages give unusually careful version/deployment caveats (Neo4j vs PostgreSQL, `Contains`/`DCSync` changes, legacy ACE filtering, session TTL) — a strength, and consistent with the guardrail's "verify, don't assume" stance.
