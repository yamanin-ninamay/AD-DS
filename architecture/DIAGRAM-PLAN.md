# Diagram Plan

All diagrams are authored as **Mermaid** fenced blocks inside page Markdown, rendered client-side by a vendored `mermaid.min.js` with `securityLevel: 'loose'` so node clicks resolve to internal pages. Every diagram is followed by a textual explanation, a legend (where non-obvious), and a `**Sources:**` line. Diagram definitions are text — they are reviewable, diff-able and version-controlled.

## Conventions
- Every clickable node uses `click <id> "<slug>.html" "<tooltip>"` or is referenced in the adjacent text via `[[slug]]`.
- Colors are restrained: default Mermaid neutral theme, blue accents only; no neon/gradients.
- Each diagram has a short caption line immediately above the fence: `**Figure: <name>.**`

## Required diagrams (diagram index page lists all)

### Foundations
1. `AD logical structure` — forest → domains → trees → OUs, and sites (physical) overlaid. Clickable: forest, domain, OU, site. Source: Microsoft Learn AD DS overview / AD structure.
2. `Domain controller components` — DC with NTDS.dit, LDAP service, replication engine, SYSVOL, FSMO roles, Global Catalog. Clickable components. Source: Microsoft Learn DC roles.
3. `Directory partitions / naming contexts` — schema, configuration, domain NC, application partitions; GC partial set. Clickable. Source: Microsoft Learn naming contexts.
4. `Replication flow` — originating DC → USN → replication partners → KCC topology → other DCs; site link / bridgehead optional. Source: Microsoft Learn replication concepts.
5. `AD DS vs Entra ID` — on-prem directory vs cloud identity with Entra Connect boundary; what syncs / what does not. Source: Microsoft Learn hybrid identity docs.
6. `SYSVOL and GPO storage` — GPC in LDAP + GPT in SYSVOL replicated by DFSR. Clickable GPC/GPT/SYSVOL. Source: Microsoft Learn GPO storage.

### Directory data
7. `LDAP query flow` — client bind → LDAP search (base DN, scope, filter) → DC → NTDS.dit / GC. Clickable LDAP/GC. Source: Microsoft Learn LDAP docs / RFC 4511.
8. `Object/attribute/class/DN relationship` — object instance with attributes governed by class, named by DN. Clickable. Source: Microsoft Learn schema docs.
9. `Security principal relationships` — user, computer, group, service account and special identity under a common principal node. Clickable. Source: Microsoft Learn principals.
10. `Group membership model` — nested groups, scope rules, membership resolution to token. Clickable group scope. Source: Microsoft Learn group scope docs.

### Windows security
11. `Authentication → token → access check` — credentials → LSA → logon session + token → resource ACL check. Clickable token/ACL. Source: Microsoft Learn security architecture.
12. `Token composition` — user SID + group SIDs + special identities + privileges + integrity level. Clickable SID/token. Source: Microsoft Learn access tokens.
13. `LSASS role (high-level)` — LSA, authentication packages, security policy, audit. Source: Microsoft Learn LSA docs.
14. `Windows security settings sources` — local security policy, domain GPO, direct config → effective. Source: Microsoft Learn security policy docs.

### ACLs
15. `Security descriptor structure` — owner, group, DACL, SACL, control flags. Clickable DACL/SACL/ACE. Source: Microsoft Learn security descriptors.
16. `DACL / ACE evaluation` — ordered ACEs, deny/allow ordering, inheritance flags. Clickable ACE/inheritance. Source: Microsoft Learn access control.
17. `Object-specific ACE` — SID + rightsGUID + objectType GUID + inheritedObjectType. Clickable extended rights. Source: Microsoft Learn object-specific ACEs.
18. `AD ACL vs resource ACL` — directory object security descriptor vs file/registry/service security descriptor. Clickable both. Source: Microsoft Learn ACL overview.
19. `Effective access computation` — token + applicable ACEs + inheritance + ownership → effective rights; evidence tools. Clickable effective-permissions. Source: Microsoft Learn effective access docs.

### Group Policy
20. `GPO lifecycle` — create → GPC (LDAP) + GPT (SYSVOL) → link/scope/filter → client processing → effective. Clickable each stage. Source: Microsoft Learn Group Policy.
21. `GPC ↔ GPT` — GUID-pair relationship and version/Replication differences. Source: Microsoft Learn GPO storage.
22. `GPO scope decision` — link + security filtering + WMI filter → in-scope GPOs. Clickable. Source: Microsoft Learn filtering docs.
23. `LSDOU processing order` — local → site → domain → OU → child OU; enforced and block-inheritance interactions. Clickable lsdou/enforced/block. Source: Microsoft Learn GP processing.
24. `Loopback processing` — normal vs replace vs merge user config flow. Clickable loopback. Source: Microsoft Learn loopback docs.
25. `Group Policy Results vs Modeling` — observed vs simulated RSoP. Clickable gp-results/gp-modeling. Source: Microsoft Learn RSoP docs.
26. `Configured vs effective machine state` — GPO intent → CSE → registry/policy → effective; divergence reasons. Source: Microsoft Learn GP + registry policy docs.

### Authentication & trusts
27. `Kerberos conceptual flow` — client → AS/TGS → TGT → service ticket → service; PAC. Clickable. Source: RFC 4120 / Microsoft Learn Kerberos.
28. `SPN resolution and service accounts` — SPN registered on account → KDC lookup → service account context. Clickable SPN/service accounts. Source: Microsoft Learn SPN docs.
29. `Trust graph` — domain/forest trusts with direction and transitivity; identity resolution across boundary. Clickable trust pages. Source: Microsoft Learn trust docs.
30. `Delegation models` — unconstrained / constrained / RBCD comparison. Source: Microsoft Learn delegation docs.

### Evaluation hub
31. `Configuration source to effective state` — the cross-domain layered model (L1–L7) with all domains. Central diagram on home and `source-vs-result`. Source: this architecture synthesis + cited Microsoft docs.
32. `Question → evidence map` (flowchart) — question type → correct evidence source → limitation. Source: defensive research.

### BloodHound
33. `BloodHound collection architecture` — collector → LDAP/SMB/local sources → JSON zip → ingest → Neo4j graph → UI. Clickable. Source: official BloodHound docs.
34. `Data category provenance` — collected / inferred / calculated / modeled classification. Source: official docs + research.
35. `Graph model` — nodes and edge types with relationship provenance. Clickable nodes/edges. Source: official docs.
36. `Path analysis` — relationship chaining to a high-value target; what the path does and does not prove. Clickable path-models/data-limitations. Source: official docs + research.
37. `BloodHound vs effective state` — graph snapshot vs live Windows evaluation; blind spots. Source: official docs + research.

### Defensive & tools
38. `Evidence reliability layers` — raw / calculated / observed / inferred with reliability notes. Source: defensive research + Microsoft docs.
39. `Tool layer map` — each tool mapped to the layer it reveals (ADUC, ADAC, ADSI Edit, GPMC, gpresult, SharpHound, etc.). Clickable tool pages. Source: Microsoft docs + official tool docs.

## Host page map

The generated diagram index is derived from actual `**Figure: …**` captions; this table is the original authoring target, not a hard constraint. Authors placed some figures on adjacent canonical pages where the concept is better explained there. `qa/testing.md` records the final placement and confirms 83 captions = 83 index entries. Do not treat drift from this table as a broken link; treat it as a documentation note to be reconciled when the plan is next revised.

| Figure | Canonical host slug |
|---|---|
| AD logical structure | ad-overview |
| Domain controller components | domain-controllers |
| Directory partitions / naming contexts | directory-partitions |
| Replication flow | replication |
| AD DS vs Entra ID | ad-ds-and-entra-id |
| SYSVOL and GPO storage | gpo-storage |
| LDAP query flow | ldap |
| Object/attribute/class/DN relationship | ad-objects |
| Security principal relationships | security-principals |
| Group membership model | group-scope-and-membership |
| Authentication → token → access check | authentication-vs-authorization |
| Token composition | security-tokens |
| LSASS role | lsass |
| Windows security settings sources | security-policy |
| Security descriptor structure | security-descriptors |
| DACL / ACE evaluation | dacl |
| Object-specific ACE | object-specific-permissions |
| AD ACL vs resource ACL | ad-acls |
| Effective access computation | effective-permissions |
| GPO lifecycle | gp-architecture |
| GPC ↔ GPT | gpo-storage |
| GPO scope decision | gpo-scope |
| LSDOU processing order | lsdou |
| Loopback processing | loopback-processing |
| GP Results vs Modeling | rsop |
| Configured vs effective machine state | gpos-and-effective-configuration |
| Kerberos conceptual flow | kerberos-architecture |
| SPN resolution and service accounts | service-principal-names |
| Trust graph | trust-relationships |
| Delegation models | delegation |
| Configuration source to effective state | source-vs-result |
| Question → evidence map | evidence-source-map |
| BloodHound collection architecture | bh-architecture |
| Data category provenance | data-processing |
| Graph model | graph-modeling |
| Path analysis | path-models |
| BloodHound vs effective state | bh-vs-effective-state |
| Evidence reliability layers | evidence-sources-and-reliability |
| Tool layer map | aduc |

Additional figures required by research findings (host pages are the canonical pages already listed): generic mapping (`access-masks`), owner short-circuit and NULL vs empty DACL (`dacl`), SDProp loop (`admin-sdholder-and-protected-objects`), security-policy configuration-to-effective pipeline with tattooing (`security-settings-engine`), service security model (`service-security-model`), event-channel map (`windows-auditing`), credential protection (`credential-architecture`), PAC anatomy (`kerberos-tickets`), Windows authentication stack (`windows-security-architecture`), identity resolution decision tree (`identity-resolution`), trust-boundary SID filtering (`sid-filtering-and-trust-hardening`), AD CS enrollment edges (`ad-certificate-services`), BloodHound version lineage (`bh-editions`), collection-method coverage (`collection-scope`), privilege dependency (`collection-scope`), session TTL (`sessions-and-local-groups`), and node/edge traversability (`graph-relationships`).
