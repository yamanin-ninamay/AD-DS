# Shared Style Guide — binding for all content authors

This file is the single source of truth for terminology, structure and citation style. Every content author (human or sub-agent) must follow it. The build script enforces frontmatter, slug and link validity; this guide enforces consistency of meaning.

## 1. Voice and scope
- Write as a **technical reference**, not a tutorial blog and not a marketing page. Neutral, precise, declarative.
- Explain mechanisms and relationships. Avoid step-by-step attack recipes. Commands are allowed only when they are well-known, documented administrative/diagnostic commands; never invent syntax.
- Prefer "the system evaluates…" over "you should…". Administrative guidance goes in the "Verification / defensive relevance" sections.
- Do not pad. Every paragraph must add a fact, relationship, distinction, example or limitation.

## 2. Canonical terminology (use exactly these)
| Use | Do not use interchangeably |
|---|---|
| Authentication (proving identity) | Authorization (deciding access) |
| Authorization | Authentication |
| Security principal | "user" when groups/computers/services are included |
| SID | "username" as an identity in ACLs |
| Security token / access token | "permissions" |
| DACL (authorization) | SACL (auditing) |
| ACE | ACL (the list, not one entry) |
| Access mask / right | "permission level" |
| Extended right (rightsGUID) | "special permission" |
| GPC (LDAP metadata) | GPT (SYSVOL settings files) |
| GPO configuration | Effective configuration |
| Group Policy processing | GPO storage |
| Configured ACL / explicit ACE | Effective access |
| Collected data (SharpHound) | Inferred / modeled relationship (BloodHound) |
| Default behavior | Environment-specific state |
| Observed evidence | Theoretical assumption |
| Directory data (NTDS.dit / LDAP) | Windows configuration (registry / local policy) |
| Entra ID | Azure AD (only when referring to the legacy name explicitly) |

`Active Directory Domain Services (AD DS)` on first use per page; `AD DS` thereafter. `Group Policy Object (GPO)` on first use; `GPO` thereafter.

## 3. Mandatory page structure (major pages)
Use `##` headings in roughly this order; omit sections that do not apply, keep the order when present:
1. Overview
2. Why this exists
3. Technical definition
4. Architecture / where the information resides
5. Relevant components
6. How it works (processing or evaluation lifecycle)
7. Relationships with other components
8. Concrete example
9. Diagram (`**Figure: …**` + mermaid fence + explanation + legend/sources)
10. Common misconceptions
11. Defensive / administrative relevance
12. Verification and investigation
13. Tooling
14. Limitations — **must state explicitly "What this page does not tell you"**
15. Related concepts (also declared in frontmatter `related`)
16. References (generated from frontmatter `refs`; additionally inline citations in body)

Short/supporting pages need at least: Overview, Where the data lives / How it works, at least one diagram or table where useful, Misconceptions or Limitations, and at least three internal related links.

## 4. Frontmatter contract
```yaml
---
title: "DACL"
section: acls
slug: dacl
aliases: ["Discretionary Access Control List"]
summary: "One sentence describing what the page establishes."
evidence: configured        # optional: configured|collected|derived|calculated|effective|observed|inferred|modeled|source
related:                     # at least 3 canonical slugs
  - security-descriptors
  - ace
  - permission-evaluation
refs:
  - title: "..."
    author: "Microsoft"
    url: "https://learn.microsoft.com/..."
    section: "Section name / page"
    date: "2025-03-10"
---
```
- `refs` must contain at least **3** entries, mostly Microsoft Learn / official docs.
- Every ref must be a source you opened and verified. Never invent a title, URL, author or date. If a date is unknown, use `"n.d."`. If a section is unknown, use `"—"`.

## 5. Citations
- Place a Markdown link next to the claim it supports: `[Microsoft Learn: Security descriptors](https://learn.microsoft.com/en-us/windows/win32/secauthz/security-descriptors)`.
- Use short but descriptive link text (source + topic), not bare URLs and not "here".
- For claims about evaluation behavior, defaults, storage locations or tool behavior, cite the **original** source. If uncertain, version-dependent, undocumented or inferred, say so explicitly in the sentence: "This behavior is version-dependent and should be verified…".
- Do not cite a search snippet. Research reports contain URLs already opened by the research agents; reuse them, and open any new source before citing it.
- The generated "References" section is the structured bibliography; inline links are the claim-level citations. Both are required.

## 6. Internal links
- Use `[[slug]]` (uses the page's canonical title) or `[[slug|display text]]`.
- Only link to slugs that exist in `data/nav.yaml`. The build fails on unresolved slugs.
- Link a concept the first time it is mentioned on a page, and at least once in "Related concepts". Do not link every occurrence (clutter).
- Never link only to external sites when an internal canonical page exists.

## 7. Diagrams
- Fenced `mermaid` block preceded by `**Figure: Name.**`, followed by a textual explanation, a legend if markers are non-obvious, and a `**Sources:**` line.
- Keep graphs readable (roughly ≤12 nodes). Use `click` directives or adjacent `[[slug]]` links to open canonical pages.
- Diagrams must explain real architecture, not decoration. No hacker imagery, no glowing clichés.

## 8. Tables and evidence labels
- Use comparison tables for distinctions (e.g., GPC vs GPT, collected vs inferred, configured vs effective).
- When describing a datum, state its evidence type: **source data**, **configured**, **derived**, **calculated**, **collected**, **observed**, **inferred**, **modeled**, or **effective**. Set the frontmatter `evidence` badge when the whole page is about one such layer.

## 9. Depth targets
- Hub pages (home, `source-vs-result`, `permission-evaluation`, `bh-architecture`, `data-limitations`, `gp-processing`, `effective-state`, `evidence-source-map`, `what-bh-does-not-represent`, `ad-overview`, `windows-security-architecture`): 900–1600 words.
- Standard mechanism/tool pages: 450–850 words.
- Short definition/scope pages: 300–550 words.
- Depth beats length; do not repeat the same paragraph across pages.

## 9b. Binding de-duplication and guardrails
- A concept has exactly one canonical page. Read KNOWLEDGE-ARCHITECTURE §4 and §4b before writing. Do not create a second page for a concept that already has one; cross-link instead.
- `canonicalRef: true` in `nav.yaml` means the slug appears in that section for **navigation convenience only**; the content file exists once. Never create two content files with the same slug — the build hard-fails.
- `user-rights` is the single canonical home for logon rights and privileges. Do not narrow it into a logon-rights-only page.
- Every BloodHound-domain page must obey the section guardrail in KNOWLEDGE-ARCHITECTURE §4b (evidence layer, three mandatory limitation links, "not a config scanner" statement).
- The `{{...}}` token namespace is reserved by the build script. Never write literal `{{TOKEN}}` text in page bodies.
- Figure captions must be exactly `**Figure: Name.**` (with a trailing period inside the bold span) and each figure must include a `**Sources:**` line, or it will not appear in the diagram index.

## 10. Consistency checks before finishing a page
- [ ] Frontmatter complete; ≥3 verified refs.
- [ ] Inline citations next to technical claims.
- [ ] ≥3 internal `[[slug]]` links (including related).
- [ ] States where the data resides and what is NOT covered.
- [ ] Distinguishes configured vs effective / collected vs inferred where relevant.
- [ ] No invented commands, facts, URLs or citations.
- [ ] Terminology matches §2.
