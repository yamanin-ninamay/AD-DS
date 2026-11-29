# Citation / Source-Integrity Review — ADKB

Scope: review-only. 191 `content/**/*.md` files, 1,077 frontmatter refs (292 unique URLs), research reports `research/01-07`, `build.py`, and the built `site/`. No content or code was edited.

## Verdict

**PASS WITH MINOR DEFECTS.** The knowledge base is not fabricating sources: every one of the 292 unique cited URLs is a real, official-domain URL, 291/292 resolve (HTTP 200 after redirects), and 40 URLs opened with `webfetch` across all source families matched their claimed topics. No URL that the research reports flag as "search result only / not opened" is cited in content. Aggregation and per-page reference rendering are exact.

Three concrete defects should be fixed before publication: (1) one dead URL (HTTP 404) in `content/utility/diagram-index.md`; (2) 23 `date: "n.d."` values where the date is in fact recorded in the research inventories; (3) 8 technical URLs cited inline in bodies that never appear in any page's frontmatter, so they are missing from both the per-page reference lists and `references.html`.

## Scan results (numbers)

| Check | Result |
|---|---|
| Content files scanned | 191 |
| Files with >=3 refs | 191 (min 3, max 14, avg 5.64) |
| Total refs / unique URLs | 1,077 / 292 |
| All five ref fields present (`title, author, url, section, date`) | 1,077/1,077 (0 missing, 0 empty) |
| All URLs `http(s)` | 292/292 (0 `http://`, 0 non-http schemes) |
| Obviously malformed URLs (spaces, no netloc, `..`, duplicate `://`) | 0 |
| Duplicate URLs within a single page | 0 |
| Pages with >=1 inline Markdown link in body | 187/191 (the 4 exceptions are meta/utility pages with no technical claims: `utility/about.md`, `utility/diagram-index.md`, `utility/glossary.md`, `utility/references.md`) |
| Domain distribution (frontmatter refs) | `learn.microsoft.com` 828; `bloodhound.specterops.io` 209; `www.rfc-editor.org` 12; `specterops.io` 9; `raw.githubusercontent.com` 8; `github.com` 6; `bloodhound.readthedocs.io` 5 |
| Suspicious / non-official domains | 0 (all are Microsoft, RFC Editor, SpecterOps/BloodHound, or pinned SpecterOps GitHub) |
| `date: "n.d."` refs | 222 (103 MS Learn, 101 BloodHound docs, 7 raw.githubusercontent, 6 github.com, 5 readthedocs) |
| `n.d.` refs with a *known* date in research inventories | 23 (listed below) |
| HTTP status sweep of all 292 unique URLs (`curl -L`) | 291× 200, 1× 404 |
| `references.html` rows vs expected refs | 1,077 vs 1,077; 292 unique URLs, 0 missing |
| Built per-page `<ol class="references">` vs frontmatter | 0 mismatches over 191 pages |

Inline/frontmatter consistency: 8 URLs are cited inline but present in no frontmatter (global); 81 pages cite at least one inline URL absent from their own frontmatter; 3 frontmatter URLs are never inline-cited anywhere (`.../policy/admx-schema`, `https://www.rfc-editor.org/rfc/rfc4120` bare form, and the dead `.../ad-ds/replicate/...` replication URL).

## URLs verified (table: URL | status | matches topic)

40 distinct URLs opened with `webfetch` (not search snippets). Mix: 21 Microsoft Learn, 10 Microsoft Open Specs, 3 RFC Editor, 6 BloodHound/SpecterOps, 1 SpecterOps GitHub source, plus the deprecated readthedocs shell. "Yes" = page title/content plausibly and specifically supports the claim it is attached to.

| URL | Status | Matches topic |
|---|---|---|
| https://www.rfc-editor.org/rfc/rfc4120 | 200 | Yes — Kerberos V5, §1.1/1.4/1.6/1.7/2.1/2.6/2.8/3.1; ticket definition, flags, clocks, authorization |
| https://www.rfc-editor.org/rfc/rfc4511 | 200 | Yes — LDAP v3 protocol, bind/search/modify/DN, ports/StartTLS |
| https://www.rfc-editor.org/rfc/rfc4512 | 200 | Yes — DIT, entries, RDN/DN, object classes, operational attributes |
| https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/c38cc307-f3e6-4ed4-8c81-dc550d96223c | 200 | Yes — "PAC exists because Kerberos does not provide authorization", group memberships |
| https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adsc/db4b45f7-e57a-4ae1-9b8f-1b107b69d98c | 200 | Yes — `pKICertificateTemplate` class and `msPKI-*` attributes |
| https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-crtd/4be42fa6-c421-4763-890b-07a9ab5a319d | 200 | Yes — enrollment permission algorithm over template `ntSecurityDescriptor` DACL |
| https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/virtual-dc/active-directory-domain-services-overview | 200 | Yes — schema, GC, query/index, replication, integrated security |
| https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing | 200 | Yes — LSDOU order, enforced/block inheritance, loopback, 90-min refresh, DFSR |
| https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md | 200 | Yes — collection methods, Remote SAM/LsaOpenPolicy/NetWkstaUserEnum, CA/DC registry, URA/CanRDP |
| https://bloodhound.specterops.io/_llms/blood-hound.txt | 200 | Yes — official doc index enumerating node/edge pages |
| https://bloodhound.readthedocs.io/en/latest/ | 200 | Yes, but only as evidence of deprecation (page text: "Deprecated Documentation … use current BloodHound CE Documentation") |
| https://learn.microsoft.com/en-us/windows-server/identity/ad-cs/active-directory-certificate-services-overview | 200 | Yes — AD CS role, CAs, enrollment, templates in AD |
| https://learn.microsoft.com/en-us/windows-server/identity/ad-cs/certificate-template-concepts | 200 | Yes — templates stored in AD, versions 1–3, rights to read/enroll |
| https://learn.microsoft.com/en-us/windows/win32/adschema/a-serviceprincipalname | 200 | Yes — `servicePrincipalName` attribute, multi-valued, indexed, in GC |
| https://learn.microsoft.com/en-us/windows/win32/adschema/c-user | 200 | Yes — `user` class, mandatory/derived attributes, default SD |
| https://learn.microsoft.com/en-us/windows/win32/secauthz/access-control | 200 | Yes — access-control model overview |
| https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/replicate/active-directory-replication-concepts | 404 | **No — broken** (see below) |
| https://learn.microsoft.com/en-us/troubleshoot/windows-server/certificates-and-public-key-infrastructure-pki/import-third-party-ca-to-enterprise-ntauth-store | 200 | Yes — NTAuth store in Configuration NC, `cACertificate`, certutil/publish |
| https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/4f1bbcbb-814a-4c70-a11e-2a5b8779a6f9 | 200 | Yes — DACL access-check algorithm, NULL vs empty DACL, owner READ_CONTROL/WRITE_DAC, MAXIMUM_ALLOWED |
| https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/96f7b086-1ca3-4764-9a08-33f8f7a543db | 200 | Yes — rootDSE attributes incl. `dsServiceName`/`serverName`, per-OS support table |
| https://bloodhound.specterops.io/get-started/introduction.md | 200 | Yes — graph theory, BHE vs CE, OpenGraph v8 |
| https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/replication/active-directory-replication-concepts | 200 | Yes — KCC, one-way inbound connections, site links/transitivity, bridgeheads, GC, universal group caching (this is the working replacement for the 404 URL) |
| https://learn.microsoft.com/en-us/troubleshoot/windows-server/certificates-and-public-key-infrastructure-pki/decommission-enterprise-certification-authority-and-remove-objects | 200 | Yes — AD CS objects in Configuration NC, AIA/CDP/NTAuth cleanup |
| https://learn.microsoft.com/en-us/windows-server/administration/install-remote-server-administration-tools | 200 | Yes — RSAT tools, AD DS tools, installation |
| https://learn.microsoft.com/en-us/powershell/module/activedirectory/?view=windowsserver2025-ps | 200 | Yes — ActiveDirectory module and cmdlet list (`Get-ADTrust`, `Get-ADObject`, …) |
| https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/08090b22-bc16-49f4-8e10-f27a8fb16d18 | 200 | Yes — Domain SOM Search, `gpLink`/`gpOptions`, link order, enforced, block inheritance |
| https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-sfu/bde93b0e-f3c9-4ddf-9f44-e1453be7af5a | 200 | Yes — S4U2proxy, forwardable ticket requirement, CNAME-IN-ADDL-TKT, local policy restriction |
| https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-kile/b4af186e-b2ff-43f9-b18e-eedb366abf13 | 200 | Yes — AS/TGS/AP exchanges, optional AP-REP mutual auth, authorization data for access control |
| https://bloodhound.specterops.io/resources/edges/traversable-edges.md | 200 | Yes — traversable vs non-traversable, DCSync composite edge, pathfinding excludes non-traversable |
| https://bloodhound.specterops.io/resources/glossary/overview.md | 200 | Yes — Attack Path, composite edge, GPLink scope, HasSession/TTL terminology |
| https://specterops.io/blog/2018/08/07/bloodhound-2-0/ | 200 | Yes — 2.0 JSON/ZIP output, new edges, DCSync edge removed, collection flags |
| https://raw.githubusercontent.com/SpecterOps/SharpHoundCommon/68a68c6eab5375b46f975274b16ff1acdc35dc48/src/CommonLib/LdapQueries/CommonProperties.cs | 200 | Yes — exact collected LDAP property sets (ACL, ObjectProps, Container, CertAbuse, …) |
| https://learn.microsoft.com/en-us/entra/identity/domain-services/concepts-forest-trust | 200 | Yes — trust path, TDO contents, FTInfo, referrals, third-forest non-transitivity, SPN routing steps |
| https://learn.microsoft.com/en-us/windows-server/security/kerberos/configuring-kerberos-over-ip | 200 | Yes — no Kerberos for IP hostnames by default, `TryIPSPN`, IP-based SPN registration |
| https://learn.microsoft.com/en-us/troubleshoot/windows-server/windows-security/kerberos-authentication-troubleshooting-guidance | 200 | Yes — clock skew <5 min, HTTP 400 header-too-long with >1000 groups, delegation types |
| https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-identifiers | 200 | Yes — SID structure, RID master, SIDHistory, well-known SIDs/RIDs, owner rights |
| https://learn.microsoft.com/en-us/windows/win32/secauthz/access-tokens | 200 | Yes — token contents (user/group SIDs, privileges, default DACL, restricting SIDs) |
| https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/wevtutil | 200 | Yes — `el/gl/sl/qe/epl/al/cl`, XPath, SDDL channel access, retention |
| https://learn.microsoft.com/en-us/powershell/module/grouppolicy/get-gpresultantsetofpolicy?view=windowsserver2025-ps | 200 | Yes — RSoP logging report for user/computer; note says modeling requires GPMC |
| https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/appendix-c--protected-accounts-and-groups-in-active-directory | 200 | Yes — protected principals, AdminSDHolder, 60-min SDProp, `AdminSDProtectFrequency`, manual run |

Note on RFC 4120: both `https://www.rfc-editor.org/rfc/rfc4120` (body) and `.../rfc4120.html` (frontmatter) resolve to the same document.

## Broken or suspicious sources

1. **Dead URL (404):** `https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/replicate/active-directory-replication-concepts` — appears as a frontmatter ref only in `content/utility/diagram-index.md` (title "Active Directory replication concepts", author "Microsoft", section "Replication concepts", date "n.d."). The correct, verified canonical URL is `https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/replication/active-directory-replication-concepts`, already used by six other pages. This is a stray/typo path, not an invented source.

2. **Weak-but-valid source:** `https://bloodhound.readthedocs.io/en/latest/` (5 refs: `bh-editions.md`, `utility/about.md`, `utility/diagram-index.md`, `utility/index.md`, `utility/references.md`). The fetched page is only a deprecation shell. It legitimately supports "legacy docs are deprecated", but calling it simply "BloodHound Documentation" on the utility pages overstates what the page contains. Research/05 already flags deeper readthedocs paths as 404 and says not to assert legacy 1.x/3.x details from them.

3. **Claim detail not visible on the fetched page:** `content/bh/bh-editions.md` attaches "version 4.3.1" to the readthedocs deprecation URL. The fetched page text contains no "4.3.1"; that detail comes from research/05's inventory row S35 (likely the docs version selector, stripped by text extraction). Low-confidence metadata, not a fabricated URL.

4. **No suspicious domains.** `raw.githubusercontent.com` links are pinned to a commit SHA (good). `specterops.io/blog/...` is an official vendor blog, acceptable for historical product claims. No user-generated/Q&A/blog-spam domains were found.

5. **Search-only sources:** none. The explicitly un-opened URLs in research — `.../archive/blogs/musings_of_a_technical_tam/...`, `.../windows-hardware/test/weg/instrumenting-your-code-with-etw`, `.../adac/fine-grained-password-policies`, `.../ms-adts/e9a2d23c-...`, `.../active-directory/replication-error-8453`, plus research/06's "unopened pages" (Get-ADTrust field semantics, RFC 4513, RFC 8429, shortcut-trust training module, "Understanding Trust Transitivity", "Considerations for Deploying Forest Trust", "Name Formats for Unique SPNs", KB239869, NTLM overview, LDAP signing) — do **not** appear in any content frontmatter or inline body link. `concepts-forest-trust` *is* opened (research/06 inventory #35) despite being described as "seen in search" for one narrow tutorial detail; it is legitimately cited.

## Claims not supported by cited source

No case of a claim being supported by a source that plainly contradicts or has nothing to do with it. Samples checked and confirmed:

- "PAC exists because RFC 4120 Kerberos has no authorization" → MS-PAC Introduction explicitly says so.
- "Forwardable ticket + KDC checks PAC signature in S4U2proxy" → MS-SFU S4U2proxy says so.
- "Optional AP-REP authenticates the server" → MS-KILE synopsis says so.
- "Large group counts break HTTP stacks" → Kerberos troubleshooting guide's "HTTP 400 – Request Header too long" with >1,000 groups.
- "No Kerberos by default for IP targets" → Configuring Kerberos for IP Address says so.
- "Forest trust not implicitly transitive to a third forest" → Entra DS forest-trust article says so explicitly.
- "SDProp every 60 min, registry override, manual run" → Appendix C says so.
- BloodHound's "no cited source states BH parses SYSVOL/RSoP" claim is phrased as an absence-of-evidence statement (e.g. `bh/gpo-related-data.md`, `bh/what-bh-does-not-represent.md`), matching research/05's caveat; it is not asserted as a vendor quote.

Minor support weaknesses:

- `content/bh/bh-editions.md` "explicitly deprecated at version 4.3.1" — see Broken/suspicious #3.
- `content/auth/kerberos-tickets.md` "servers keep replay caches and clocks must be closely synchronized [RFC 4120 §1.6]" — §1.6 actually specifies *loosely* synchronized clocks (≈5 min) and frames replay detection as an application-server responsibility; "closely synchronized" overstates the source wording.
- Several `auth/*` pages use the Microsoft Entra **Domain Services** trust article to support general AD DS trust/referral statements. The article documents underlying AD DS behavior, so the claims hold, but it is a product-scoped source and should be labelled as such rather than presented as a general AD DS reference.
- `content/auth/identity-resolution.md`: "documented in current [MS-ADTS]" is plain bracketed text without a Markdown link, so it is not actually a citation.

## Minor notes

- **23 `n.d.` values that are not genuinely unknown** (date is recorded in research inventories): `acls/admin-sdholder-and-protected-objects.md` refs 0/2/3/4 (Appendix C 2025-05-12; Security Groups 2025-07-02; Delegation of Control 2025-07-09; APIs for Working with Security Descriptors 2018-05-31); `acls/mandatory-integrity-control.md` refs 0/2/3 (2025-07-08; 2024-11-25; 2025-07-08); `foundations/global-catalog.md` ref 5 (archived 2012-07-18); `tools/gp-results-tool.md` ref 2 (2023-09-28); `tools/microsoft-diagnostic-tools.md` refs 2/5 (2017-10-16; 2018-05-31); `utility/glossary.md` ref 2 (2025-06-10); `windows/security-settings-engine.md` refs 0–4 (2017-04-19 ×2, 2017-10-16, 2018-05-31, 2024-10-30); `windows/service-security-model.md` refs 0–5 (2018-05-31 ×2, 2017-04-19, 2026-09-14, 2025-07-01, 2025-06-30). The remaining `n.d.` values on BloodHound/GitHub sources are defensible (those pages expose no publication date).

- **Inline URLs absent from all frontmatter (8)** — all verified as opened sources in research, so they should simply be added to the relevant page's `refs`: `ms-adts/989e0748-…` (`auth/ldap-authentication.md`), `ms-pac/2f9cae55-…` and `ms-pac/6e95edd3-…` (`auth/kerberos-tickets.md`), `ms-sfu/4a624fb5-…` (`auth/kerberos-architecture.md`), `windows-server-2003/cc772633(v=ws.10)` (`auth/sid-filtering-and-trust-hardening.md`), `windows-server-2003/cc779631(v=ws.10)` (`gp/loopback-processing.md`), `windows-server/security/kerberos/configuring-kerberos-over-ip`, and `win32/secauthz/restricted-tokens`. Until added, these are invisible in `references.html` and the per-page reference lists.

- **Frontmatter URLs never cited inline anywhere (3):** `.../previous-versions/windows/desktop/policy/admx-schema` (`gp/registry-policy-and-admx.md`), bare `https://www.rfc-editor.org/rfc/rfc4120` (`utility/about.md`; all technical pages use the `.html` form), and the 404 replication URL. Harmless but untidy.

- **81 pages cite inline URLs not in their own frontmatter.** Most are legitimate sources already listed on *other* pages, so this is a granularity choice in the `refs` lists (a curated "Sources" list) rather than an error; the rendered per-page reference section still matches frontmatter exactly.

- **4 utility/meta pages have no inline Markdown links** (`about.md`, `diagram-index.md`, `glossary.md`, `references.md`). Their "Sources:" reference lists exist but bodies are generated indexes/navigation with no technical claims, so the "inline link next to a technical claim" rule is effectively satisfied.

- **URL variants:** the same content is referenced as both `.../rfc4120` and `.../rfc4120.html`, and archived Learn URLs appear with and without `?redirectedfrom=MSDN` and with differing case (`windows-server-2008-R2-and-2008` vs `windows-server-2008-r2-and-2008`). All resolve; normalizing would reduce the unique-URL count slightly and avoid duplicate-looking rows in `references.html`.

- **Repeated sources:** heaviest reuse is `sharphound-data-permissions.md` (27 refs), `group-policy-processing` (27), the AD-troubleshooting `4-diagnose-policy-scope` module (20), `security-policy-settings` (19), and `credentials-processes-in-windows-authentication` (18). Reuse across pages is expected for a linked knowledge base; no duplicate within any single page.

- **Verification method note:** `webfetch` returns resolved page text rather than an explicit status code; HTTP status codes in this report come from a separate `curl -L` sweep of all 292 URLs, which agreed with the webfetch outcomes (291 200 / 1 404).
