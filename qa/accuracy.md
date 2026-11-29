# Independent Technical Accuracy Review

Scope: all 7 verified research reports; 60+ content pages across every section (foundations, directory, windows, acls, gp, auth, eval, bh, defend, tools), including every slug named in the review request. Review only — no files were edited.

## Verdict

The site is technically strong and unusually disciplined. Explanations are mechanistic (ACE-walk stop conditions, MS-DTYP short-circuits, generic-right mapping equations, USN/stamp conflict resolution, SOM/filtering funnel, PAC buffers, token snapshot semantics) rather than superficial definitions, and the forbidden conflations are actively policed by dedicated canonical pages and repeated caveats. No fabricated commands, invented cmdlet switches, or unsupported default values were found; numeric defaults (60-minute SDProp, 90±0–30-minute refresh, 5-minute DC poll, 16-hour security reapply, 15-minute DFSR, 30-day gMSA rotation, 10 cached logons, ~7/3-day BH TTLs) match the research reports and their cited sources.

**One critical error** was found: four BloodHound pages name the LDAP attribute for Block Inheritance as `groupPolicyOptions`, which is a SharpHound code constant, not an AD LDAP display name. This contradicts the site's own Group Policy pages and the authoritative schema. Apart from that, no critical factual errors or contradictions were found in the sampled pages. BloodHound guardrail compliance is excellent: no sampled page presents BH as a universal Windows configuration scanner or authoritative effective-permission evaluator.

## Critical errors

1. **`gpo-related-data`** — line 74: *"the `gPLink` and `groupPolicyOptions` attributes on site, domain and OU objects through [[ldap-collection]]"*; line 80 (provenance table): *"AD GPO objects and SOM objects (`gPLink`, `groupPolicyOptions`) via LDAP."*

2. **`ldap-collection`** — line 63: *"GPO metadata (`gPCFileSysPath`, `groupPolicyOptions`) and trust attributes..."*

3. **`nodes`** — line 82: *"`gPCFileSysPath`, `groupPolicyOptions` and many others"* (listed as "Directory-derived properties come from pinned LDAP attribute sets").

**Correction (all four occurrences):** the AD LDAP display name is **`gPOptions`** (commonly written `gpOptions`; CN `GP-Options`, attribute ID `1.2.840.113556.1.4.892`, used on site/domain/OU objects for Block Inheritance). `GroupPolicyOptions` is the name of a C# constant in SharpHoundCommon whose value is the string `"gpoptions"` — verified at `src/CommonLib/Enums/LDAPProperties.cs` in the pinned SharpHoundCommon commit cited by the site (`68a68c6…`): `public const string GroupPolicyOptions = "gpoptions";`. Microsoft's schema reference confirms Ldap-Display-Name `gPOptions` (https://learn.microsoft.com/en-us/windows/win32/adschema/a-gpoptions). The site's own canonical pages already use the correct name: `gpc.md:71`, `lsdou.md:66`, `block-inheritance.md:50` (`gpOptions = 1`), `configuration-precedence.md:65` (`gpOptions`). The error appears to have been carried over from research report 05 §"Data Category 5", which used the SharpHound constant name as if it were the LDAP attribute name; the authoritative GP report 03 §6 and [MS-GPOL] Domain SOM Search use `gpOptions`. An auditor following the BH pages would issue an LDAP query for a non-existent attribute.

No other critical error was found. In particular, I checked the high-risk claims against the reports: NULL vs empty DACL (`dacl:64–71`, `permission-evaluation:77`), deny precedence as ordering artifact (`dacl:62`, `configuration-precedence:73`), owner rights (`security-descriptors:110`), generic mapping (`access-masks:64–69`), `krbtgt`/AS-TGS-AP (`kerberos-architecture:57–91`), PAC extension not RFC standard (`kerberos-tickets:80`, `authentication-vs-authorization:114`), trust direction semantics (`trust-relationships:79`), SID-filter vs SID-history switches (`sid-filtering-and-trust-hardening:83`), GPC/GPT two-store replication (`gpo-storage:53–75`), LSDOU/link order (`lsdou:60–64`), loopback user-list selection (`loopback-processing:59–62`), Modeling vs Results (`rsop:52–61`), and CA-registry-authoritative SD (`ad-certificate-services:67`, `data-limitations:95`).

## Conflation risks

No critical conflation risks. The forbidden boundaries are explicitly drawn:

- **Authentication vs authorization:** `authentication-vs-authorization:49–64` quotes RFC 4120 §1.4 and keeps ticket/PAC (identity payload) separate from token+DACL decision; `kerberos-architecture:97` and `ntlm:69` repeat "authenticates; it does not decide access."
- **AD object ACLs vs Windows resource ACLs:** `security-descriptors:73`, `dacl:100`, `ace:69`, `where-windows-configuration-exists:54–56`, `groups:65` separate `nTSecurityDescriptor` from NTFS/registry/SCM descriptors and name the enforcing component for each.
- **Group membership vs permission:** `security-principals:99`, `groups:97–102`, `security-tokens:93`, `effective-permissions:93` consistently require a live token and access check; `user-rights:50,62` separates rights from permissions.
- **GPO configuration vs effective state / storage vs processing:** `gpos-and-effective-configuration:56–86`, `gpo-storage:45`, `gp-processing:92–94`, `gpmc:52–54` keep GPC/GPT, scope, filtering, CSE application and local result separate.
- **Configured ACL vs effective access:** `dacl:44,106`, `permission-evaluation:57–71`, `effective-permissions:49,90–94`, `adsi-edit:82–85` distinguish stored ACEs from token-based calculation and flag the remote-S4U/effective-access trap.
- **Collected vs inferred vs modeled BH data:** `source-vs-result:60–70`, `bh-architecture:86–92`, `acl-collection:74–88`, `gpo-related-data:76–88`, `sessions-and-local-groups:64–76` use explicit provenance tables.
- **Defaults vs verified state / observed vs assumption / directory vs Windows config:** `effective-state:78–80`, `evidence-and-verification:56–63`, `where-windows-configuration-exists:46–68`, `ad-overview:54,112` repeatedly qualify defaults as environmental claims.

Two minor residual risks (see Minor notes): the RSoP diagram edge from the target's WMI store to Modeling, and a tool table row grouping `auditpol /get` with `secedit` as a "database snapshot."

## Version-dependency issues

Version-dependent behavior is labeled thoroughly and correctly in the sampled pages:

- SYSVOL engine FRS vs DFSR and one-way migration, never inferred from DC OS: `sysvol:58,90,98`, `gpo-storage:75`, `gpt:68`, `gp-architecture:116`.
- `sIDHistory` System-Only in 2000 but not 2003+, Everyone/Anonymous default: `security-principals:114`, matching research 02 §"Version-dependent behavior".
- SDDL token/ACE-type availability (`NO_ACCESS_CONTROL`, `ML`, `XA/XD`, `RA/SP`, `FL`): `security-descriptors:81`.
- sMSA/gMSA/dMSA/virtual account OS generations and dMSA/Credential-Guard caveat: `service-accounts:70–75`, `managed-service-accounts:49`; WS2025 `SupportedEncryptionTypes` registry key retirement: `kerberos-architecture:108`.
- Shortcut-trust transitivity documentation conflict flagged rather than asserted: `trust-relationships:66,73`.
- BH version gating: inherited-ACE lineage v2.5.4+, `msDS-isRODC`/group `HasSIDHistory` v2.7.0, `Contains` v7.6→v8.0 revert, graph backend Neo4j 4.4 / PostgreSQL driver / PostgreSQL 18: `data-limitations:106–108`, `acl-collection:92`, `bh-architecture:91`, `bloodhound-tool:77`. I verified the v8.0 release notes directly; those claims are accurate.
- Entra Connect vs Cloud Sync transition and SoA prerequisites described as time/version dependent: `ad-ds-and-entra-id:78,90,119`.

Minor gaps only: `bh/nodes.md:82` and `bh/ldap-collection.md:63` present the pinned property sets without the collector-version caveat that other BH pages give; `gpmc.md:72` diagram says "DFSR SYSVOL replication" without the FRS alternative (its own Limitations section and the GP pages do caveat this); `user-rights.md:68` presents role-specific defaults but does add a verification sentence. None rises to a critical version-label error.

## BloodHound guardrail compliance

Fully compliant in every sampled BH page (architecture, ACL collection, GPO data, sessions/local groups, limitations, blind spots, bh-vs-effective-state, evidence-source-map, tool pages, AD CS page).

- Explicit anti-universal-scanner language appears verbatim on every BH page, e.g. `bh-architecture:74`: *"A BloodHound graph is a point-in-time model of collected data, not a live Windows configuration evaluator and not an authoritative source of effective permissions"*; `bloodhound-tool:81`: *"'BloodHound is a configuration scanner' is incorrect"*; `sharphound-tool:97` repeats the same boundary at the collector layer; `what-bh-does-not-represent:85` and `data-limitations:75` repeat it on the limitation pages.
- No effective-permission authority claimed: `acl-collection:64,115–125` states "stored SD is not simulated token evaluation"; `bh-vs-effective-state:73–79` table contrasts each graph claim with the owning-system evidence; `effective-permissions:98` and `effective-state:113` link to the BH boundary.
- Collected/inferred/modeled/analyst-supplied distinctions are preserved: `GPOLocalGroup` is always called inference (`gpo-related-data:64,94`; `sessions-and-local-groups:58,76`); `HasSession` is behavior with TTL (`sessions-and-local-groups:82`; `what-bh-does-not-represent:120`); composite edges (`DCSync`, `CanRDP`, `ADCSESC*`) are calculations (`data-limitations:98`; `bh-vs-effective-state:93`); `Owned`/`High Value`/zones are analyst markup (`bh-architecture:109–112`, `bloodhound-tool:67`).
- GPO scope vs RSoP boundary: `gpo-related-data:64,100–108` explicitly denies parsing SYSVOL or computing LSDOU/security/WMI/loopback; `ad-certificate-services:77–79` models AD CS edges as preconditions with default assumptions, not exploitability.
- BH is not presented as universally authoritative over admin tools: `bh-vs-admin-tools:41,63` compares evidence layers and states neither side is universally authoritative.

## Minor notes

- `rsop.md:68` draws `W["CIMOM / WMI repository"] --> M["Modeling: DC-side simulation"]`. Read alone this suggests Modeling consumes the target's WMI store; the prose at `rsop.md:81` and the table at `rsop.md:52–59` are correct (Modeling is DC-side simulation, Results reads the target's WMI repository). Consider removing or relabeling that diagram edge.
- `evidence-and-verification.md:81` groups `auditpol /get` with `secedit /export /mergedpolicy` under "Database snapshot; not privilege enablement." Accurate for secedit; `auditpol /get` actually reports LSA-enforced effective audit policy, which the same page states elsewhere (`effective-state.md:104`, `evidence-source-map.md:78`). A wording refinement would avoid implying auditpol is a database snapshot.
- `configuration-precedence.md:79` compresses FGPP precedence to "direct-to-user assignment first, then the lowest `msDS-PasswordSettingsPrecedence` among applicable PSOs." Research 07 §Concept 8 adds that if several PSOs apply directly, the lowest precedence wins among them, and otherwise group-linked PSOs are compared; the shorter wording is not wrong but omits the direct-conflict case.
- `lsdou.md:102` states "modern Windows can have more than one" local GPO; research 03 §Gaps notes the sources gathered did not authoritatively document the modern multi-LGPO model. The claim is plausible (LGPO tool) but is the one place where the site goes slightly beyond its cited research.
- `data-limitations.md:120` ("Related concepts") self-links `[[data-limitations]]`; harmless navigation redundancy.
- Technical depth is high throughout: `permission-evaluation.md:73–80`, `access-masks.md:62–83`, `replication.md:65–91`, `gp-processing.md:60–88`, `kerberos-tickets.md:58–86`, and `security-policy.md:51–63` all explain mechanism, state location, evaluator and failure modes rather than defining terms. No superficial stub pages were found among the sampled set.
