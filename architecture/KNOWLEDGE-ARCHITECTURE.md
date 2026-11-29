# Knowledge Architecture — Active Directory Internals & Security Knowledge Base

Status: **Design baseline** (to be reconciled with the seven research reports before content authoring).

## 1. Purpose and editorial thesis

This site is a technical reference and learning environment, not a blog and not a glossary of disconnected definitions. Its central thesis is:

> To understand an Active Directory environment you must distinguish **where configuration/data resides**, **which component applies or enforces it**, **which component evaluates it**, **what the effective/observed result is**, **which tool can reveal each layer**, and **what each evidence source cannot tell you**.

Every page is expected to reinforce this layered model. The most important cross-cutting distinctions are:

| Distinguish | From |
|---|---|
| Authentication | Authorization |
| AD object permissions (DS ACLs) | Windows resource ACLs (file/registry/service) |
| Group membership | The permission granted to a group |
| GPO *configuration* | The *effective* state of a machine |
| GPO *storage* (GPC + GPT) | GPO *processing* (scope, LSDOU, CSEs) |
| Configured ACL / explicit ACE | Effective access after evaluation and inheritance |
| Collected data (SharpHound) | Inferred / calculated relationship (BloodHound graph) |
| Default behavior | Environment-specific customized behavior |
| Observed evidence | Theoretical assumption |
| Directory data (LDAP/NTDS.dit) | Windows configuration data (registry/SAM/local policy) |
| Raw source data | Calculated / resultant / modeled output |

## 2. The canonical layered model (used on every major page)

```
┌─────────────────────────────────────────────────────────────────────┐
│ L1  STORAGE / SOURCE      Where the datum physically lives         │
│     NTDS.dit (LDAP), SYSVOL/GPT, registry, local SAM, GPC, files    │
├─────────────────────────────────────────────────────────────────────┤
│ L2  TRANSPORT / REPLICATION  How it reaches other systems          │
│     AD replication, DFSR/FRS SYSVOL replication, LDAP queries       │
├─────────────────────────────────────────────────────────────────────┤
│ L3  SCOPE / SELECTION     Which objects/users/computers it applies  │
│     GPO links, security filtering, WMI filtering, group scope       │
├─────────────────────────────────────────────────────────────────────┤
│ L4  APPLICATION / ENFORCEMENT  Component that applies or enforces   │
│     CSEs, LSA, SACLs auditing, security policy database, ACL checks │
├─────────────────────────────────────────────────────────────────────┤
│ L5  EVALUATION            How the system decides the outcome        │
│     Access check algorithm, token construction, LSDOU, GPO order    │
├─────────────────────────────────────────────────────────────────────┤
│ L6  EFFECTIVE / OBSERVED  What is actually true on a given system   │
│     gpresult/RSoP, whoami /priv, effective permissions, event logs  │
├─────────────────────────────────────────────────────────────────────┤
│ L7  EVIDENCE / TOOL VIEW  A tool's representation of a subset       │
│     ADUC, GPMC, ADSI Edit, SharpHound JSON, BloodHound graph        │
└─────────────────────────────────────────────────────────────────────┘
```

"Data source vs calculated result" badges are used throughout the UI: **Collected**, **Derived**, **Configured**, **Effective**, **Observed**, **Inferred**, **Modeled**.

## 3. Knowledge domains and their responsibilities

The site is partitioned into ten content sections plus global utilities. Domain boundaries were chosen so that each mechanism has exactly one **canonical** home; other sections cross-link to it rather than duplicating it.

| # | Slug prefix | Domain | Canonical authority of |
|---|---|---|---|
| 1 | foundations | AD Architecture & Data Model | Forest/domain/OU/site/DC/partition/GC/FSMO/schema/replication/SYSVOL |
| 2 | directory | Directory Data & Objects | Objects, attributes, classes, DN, LDAP, principals, users/groups/computers, NTDS.dit data model |
| 3 | windows | Windows Security Architecture | Token, SID, logon session, LSASS, user rights, security policy, auditing |
| 4 | acls | ACLs & Permissions | ACL/ACE/SD/DACL/SACL, access masks, GUIDs/extended rights, inheritance, ownership, effective permissions, AD ACLs, resource ACLs, delegation |
| 5 | gp | Group Policy | GPO/GPC/GPT, storage, links/scope/filtering, LSDOU/loopback, processing, CSEs, RSoP |
| 6 | auth | Authentication, Identity & Trusts | Kerberos, NTLM, SPN, delegation, trusts, service accounts, identity lifecycle |
| 7 | eval | Permissions, Configuration & Evaluation | The interconnection hub: where things exist, precedence, effective state, conflicts, verification |
| 8 | bh | BloodHound & AD Visibility | Collectors, data categories, provenance table, graph model, limitations |
| 9 | defend | Defensive Auditing & Verification | Evidence-source map, per-domain audits, baselines, reliability |
| 10 | tools | Tools & Evidence Sources | Per-tool: subsystem, data accessed, displayed/hidden, raw vs calculated |

Global utilities: **Home**, **Glossary**, **All References**, **About / Methodology**, **Diagram Index**.

## 4. Canonical-page rule (prevents duplication)

A concept is written **once**. The following de-duplication decisions are binding for all content authors:

- **Security Principals** → canonical `security-principals` (Section 2). `sids` (Section 3) covers SID mechanics specifically and links back.
- **Service Accounts / Managed Service Accounts** → canonical `service-accounts`, `managed-service-accounts` (Section 6). Section 2 lists them as cross-references only.
- **Authentication / Authorization** → canonical `authentication-fundamentals`, `authentication-vs-authorization` (Section 6). Section 3 links to them rather than re-defining them.
- **Permission Evaluation** → canonical `permission-evaluation` (Section 4). Section 7 covers policy evaluation and links to it.
- **Configuration Drift** → canonical `configuration-drift` (Section 7). Section 9's `configuration-drift-audit` is strictly the auditing/verification angle.
- **RSoP / GP Results / GP Modeling** → concepts in Section 5 (`rsop`, `gp-results`, `gp-modeling`); tool-usage pages in Section 10 (`gp-results-tool`, `gp-modeling-tool`) must reference the concept pages and add only tool mechanics/ limitations. `rsop-and-policy-results` (Section 9) is strictly verification aggregation, not a re-definition.
- **BloodHound**: `bh-architecture` is the canonical architecture page; `bloodhound-tool` covers UI mechanics only. `collectors` is canonical for collector families; `sharphound-tool` covers tool mechanics only. `data-collection` / `collection-output` describe the pipeline; `sharphound-tool` describes the executable and its options.
- **Security policy**: `security-policy` is canonical for the policy database concept; `local-security-policy` covers the local store only; `security-policy-interfaces` covers the tool only.
- **User rights**: `user-rights` is the single canonical home for logon rights *and* privileges. Do not create narrow logon-rights-only pages.

## 4b. Section-wide BloodHound guardrail (binding)

Every page whose slug begins `bh-`, plus `collectors`, `data-collection`, `acl-collection`, `gpo-related-data`, `sessions-and-local-groups`, `data-interpretation` and `defensive-use`, must:
1. State which evidence layer it describes (collected / derived / inferred / modeled / observed).
2. Link to `what-bh-does-not-represent`, `data-limitations` and `bh-vs-effective-state`.
3. Explicitly state that a BloodHound graph is a point-in-time model of collected data, **not** a live Windows configuration evaluator or authoritative source of effective permissions.
Specifically: `gpo-related-data` must link `rsop` / `gpos-and-effective-configuration` and state that BloodHound models GPO *linkage/scope*, not RSoP; `acl-collection` must link `permission-evaluation` / `effective-permissions` and state that it stores security descriptors, not simulated token evaluations; `sessions-and-local-groups` must link `security-tokens` / `logon-sessions`.

## 5. Interconnection model (links that must exist)

Each major page must expose "Related concepts" links (internal `[[slug]]` links), not just external sources. Required cross-link families:

- **Permission question path**: `where-permissions-exist` → `ad-acls` / `file-folder-acls` / `registry-acls` / `service-acls` → `security-descriptors` → `dacl` → `ace` → `permission-evaluation` → `effective-permissions` → tool page → defensive audit page → BloodHound limitation page.
- **GPO question path**: `gpo-storage` (GPC/GPT) → `gpo-links`/`gpo-scope`/`security-filtering`/`wmi-filtering` → `gp-processing`/`lsdou`/`loopback-processing` → `client-side-extensions` → `gpos-and-effective-configuration` → `rsop`/`gp-results` → `gpo-auditing` → `gpo-related-data` (BloodHound limitation).
- **Identity question path**: `users` → `identity-resolution` → `security-principals` → `sids` → `groups`/`group-scope-and-membership` → `security-tokens` → `authentication-fundamentals` → `authentication-vs-authorization` → `kerberos-architecture` → `kerberos-tickets` (PAC) → `group-membership-resolution` → `permission-evaluation`.
- **Evidence question path**: `evidence-and-verification` → `evidence-source-map` → `evidence-sources-and-reliability` → `adsi-edit` / `microsoft-diagnostic-tools` → `source-vs-result` → `bh-vs-effective-state`. The "actual vs default" path adds `default-vs-customized` → `configuration-verification` / `security-baselines` → `configuration-drift`.
- **GPO-to-OS enforcement path**: `gpo-storage` ↔ `sysvol` ↔ `directory-partitions`; `gpo-links` → `organizational-units` / `sites-and-subnets`; `security-filtering` → `gpc` / `ad-acls` / `permission-evaluation` (GPC DACL, Read + Apply GP); `client-side-extensions` → `registry-policy-and-admx` → `security-settings-engine` → `user-rights` / `local-security-policy` / `registry-acls` / `file-folder-acls` / `service-security-model`. The GPC DACL is **not** the GPT ACL — see `gpos-and-effective-configuration`.

## 6. Content format contract

- Content lives in `content/<section>/<slug>.md` with YAML frontmatter:
  `title`, `section`, `slug`, `aliases`, `summary`, `tags`, `refs`.
- `refs` is a list of `{title, author, url, section, date}` (the structured reference section rendered at the bottom of every page).
- Inline citations use normal Markdown links to the source URL, placed next to the claim, e.g. `[Microsoft Learn: How ACLs work](https://learn.microsoft.com/...)`.
- Internal links use the build-time shorthand `[[slug]]` or `[[slug|display text]]`. The build script resolves these to `<a href="slug.html">…</a>` and errors on unresolved slugs.
- Glossary terms are defined centrally in `data/glossary.yaml` with `term`, `definition`, `aliases`, `page` (slug or empty), `section`. The glossary page links term → canonical page; page bodies use `[[slug|term]]` for concept links.
- Diagrams are fenced `mermaid` blocks; every diagram block is immediately followed by a textual explanation and a `**Sources:**` line in the body, plus `Sources` entries in frontmatter refs.

## 7. Per-page content standard (major pages)

Recommended order (not all mandatory on short pages):
1. Overview 2. Why it exists 3. Technical definition 4. Architecture 5. Where the information is stored 6. Relevant components 7. How it works 8. Processing/evaluation lifecycle 9. Relationships 10. Example 11. Diagram 12. Misconceptions 13. Defensive/administrative relevance 14. Verification/investigation 15. Tooling 16. Limitations 17. Related concepts 18. References.

Every page must state, explicitly: **what this page does NOT tell you**, and must carry at least one internal related-concept link and at least one authoritative source.

## 8. Technology stack decision

- **Static site generated by Python** (`build.py`) from Markdown + YAML. No runtime framework, no server, no database. Rationale: maintainable, modular, trivially deployable, content separated from presentation, easy for future expansion.
- **Markdown** (`python-markdown` with `tables`, `fenced_code`, `toc` extensions) for structured content.
- **Mermaid** (vendored locally as `assets/mermaid.min.js`) for interactive/clickable diagrams; `securityLevel: 'loose'` to permit internal click links; theme neutral. Rendered client-side so diagrams stay editable as text and links can point to internal pages.
- **Client-side JS** for: search over a generated `assets/search-index.json`, collapsible sidebar, TOC highlighting, breadcrumbs/prev-next are pre-rendered in HTML.
- **CSS**: single stylesheet, neutral palette (white/off-white/light gray/dark gray, restrained blue accents), documentation layout, responsive.
- **Validation**: build script fails on unresolved internal links, missing slugs, missing refs, duplicate slugs, and broken nav entries. A separate `validate.py` runs link/anchor/ref checks on generated HTML.

## 9. Output layout

```
site/
  index.html                 Home
  <slug>.html                One per content page (flat namespace)
  glossary.html
  references.html
  about.html
  diagram-index.html
  assets/
    site.css
    site.js
    mermaid.min.js
    search-index.json
```

## 10. Open items to resolve from research synthesis

- Confirm exact current GPO refresh defaults and RSoP prerequisites from Microsoft Learn.
- Confirm BloodHound CE vs Legacy collection categories and GPO/session limitations from official docs.
- Confirm current Microsoft naming for Entra ID vs Azure AD, and identity-protection boundaries.
- Confirm accurate Kerberos PAC/delegation details and trust semantics from Microsoft/RFC sources.
- Confirm accurate phrasing of effective access evaluation (NULL vs empty DACL, deny precedence) from Microsoft sources.
