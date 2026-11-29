# Research Report: BloodHound and Data Collection Architecture

> Sub-Agent 5 — BloodHound, SharpHound and Data Collection Architecture
> Research-only deliverable for the AD knowledge base. No website code/HTML produced.
> All claims are tied to sources opened with `webfetch`; `[S#]` references the Source Inventory at the end.
> Precision note: this report deliberately distinguishes **collected evidence**, **inferred/derived relationships**, **post-processed/calculated edges**, and **analyst-supplied state**. BloodHound is *not* a universal Windows configuration scanner and is not an authoritative, real-time source of every effective permission or configuration setting.

---

## Scope

This report covers:

- BloodHound product architecture and lineage: BloodHound Enterprise (BHE), BloodHound Community Edition (BHCE), and Legacy BloodHound (1.x/2.x/3.x/4.x), with version-dependent behavior called out explicitly `[S1][S33][S34][S35]`.
- Supported collectors (SharpHound CE/Enterprise, AzureHound, OpenHound) and their collection mechanisms, dependencies and required privileges `[S1][S3][S5][S17]`.
- Data categories relevant to an Active Directory knowledge base: directory objects and properties, group membership, AD object ACLs, domain/forest trusts, GPO-related data, local groups, User Rights Assignments (URAs), sessions, registry-derived data, AD CS objects, and sites `[S5][S32]`.
- Collector output (JSON-in-ZIP), ingestion, graph storage (Neo4j and/or PostgreSQL, version-dependent), graph modeling, nodes/edges, traversability, post-processing/composite edges, and pathfinding `[S11][S12][S13][S14][S15][S16][S17][S18]`.
- The gap between a point-in-time collected graph and the real-time effective state of an environment, including reconciliation and retention semantics `[S10][S24][S28]`.

Out of scope (deliberately): attacker tradecraft recipes, step-by-step abuse instructions, and Entra ID/Azure-specific edge semantics except where they bound AD analysis. OpenGraph and AzureHound are covered only at the architectural boundary `[S1][S17][S19]`.

---

## Key Concepts and Relationships

### Product architecture and lineage (concept)

- **BloodHound is a graph-analysis system for identity privilege relationships.** It "uses graph theory to reveal hidden and often unintended relationships within Active Directory and Entra ID" and is used by both blue and red teams `[S1]`. Its defined unit is the **Attack Path**: "a chain of abusable privileges and user behaviors that creates direct or indirect connections between principals" `[S16]`.
- **Two current products.** BHE is a fully managed SaaS (or on-premises) application for continuous Attack Path Management: scheduled collection, data reconciliation, exposure/impact metrics, findings, remediation guidance, support. BHCE is free/open-source, red-team/assessment oriented, with manual collection and file ingest; no dedicated support `[S1][S11]`. Both document sets are hosted at `bloodhound.specterops.io` `[S36][S37]`.
- **Legacy BloodHound is a different product line.** The `BloodHound-Legacy` repository states that "BloodHound Legacy Edition (v4) has been deprecated", was "last updated in 2023", is no longer maintained, and was replaced by BloodHound Community Edition; it credits the original creators and notes BHE maintenance `[S33]`. The old documentation set is `bloodhound.readthedocs.io`, version 4.3.1, and is explicitly deprecated `[S35]`. Earlier generations (1.x/2.x) are documented historically in the official BloodHound 2.0 announcement: 1.4 introduced ZIP ingestion, 1.5 added comma-separated collection methods, and 2.0 (2018) changed collector output to JSON-in-ZIP `[S34]`.
- **Version matters critically.** Behavior described in current docs may not hold in Legacy. Example: BloodHound 2.0 *removed* the DCSync edge in favor of a pre-built query because it was "inaccurate and only covered a small number of cases" `[S34]`; modern BloodHound reintroduces DCSync as a *composite/post-processed traversable edge* derived from GetChanges + GetChangesAll `[S14][S29]`. Likewise, v8.0 reverted v7.6.0 `Contains`-edge changes for performance reasons `[S19]`.
- **OpenGraph (v8.0+)** generalizes the graph to non-AD/Entra sources (e.g., GitHub, Jamf, Okta, 1Password) via collector data payloads and extension schemas; "structured" graphs support full analysis/pathfinding, "generic" graphs only Search and Cypher `[S1][S15][S16][S19]`.
- **Collectors are separate from the analysis engine.** BHE on-premises architecture defines a BloodHound Enterprise host (API/UI/graph analysis/ingest + PostgreSQL) and separate collector hosts (SharpHound, AzureHound, OpenHound) that gather configuration data `[S17]`. BHE collectors have "zero local storage of collected data" and transmit directly over encrypted HTTPS/TLS to `/ingest` `[S11][S17]`; CE collectors write JSON/ZIP to disk for manual upload to the GUI or `/file-upload` `[S11]`.

### The collector layer (concept)

- SharpHound CE is "the official data collector for BloodHound CE", written in C#, "uses native Windows API functions and LDAP namespace functions to collect data from domain controllers and domain-joined Windows systems" `[S3]`. SharpHound Enterprise and CE "effectively collect the same data" but name scan types differently `[S5]`.
- SharpHound depends on the open-source **SharpHoundCommon** library, maintained by the BloodHound Enterprise Engineering team; the repo describes itself as "Common library used by SharpHound" `[S5][S31]`. The exact LDAP attribute sets are pinned in `CommonProperties.cs` `[S32]`.
- SharpHound CE must run "from the context of a domain user, either directly through a logon or through another method such as RUNAS" and targets .NET 4.7.2 `[S30]`. Non-domain-joined collection is possible but "not an officially supported collection method" `[S3]`.
- Scope is controlled by collection methods: `Default`, `All`, `DCOnly`, `ComputerOnly`, `Session`, `LoggedOn`, plus specialized methods (`Group`, `ACL`, `Trusts`, `Container`, `Site`, `GPOLocalGroup`, `LocalGroup`/`LocalAdmin`/`RDP`/`DCOM`/`PSRemote`, `ObjectProps`, `SPNTargets`, `UserRights`, `CARegistry`, `DCRegistry`, `CertServices`, `WebClientService`, `LdapServices`, `SmbInfo`, `NTLMRegistry`, `AzureRegistry`) `[S4][S30]`.
- **The service account does not require Domain Admin membership**; adding it to local Administrators groups works but least-privilege delegation is recommended `[S5][S6]`. Privileged collection is explicitly compared to "performing a privileged vulnerability scan": without it you gain "a limited and less accurate picture of the risks present" `[S7]`.
- Cross-trust scope is not automatic: "By default, SharpHound Enterprise collects only from the domain where the SharpHound service account belongs"; multi-domain/all-trusting-domains scope must be configured; selective authentication requires explicit read permissions; external trusts require forest search order or disabling `ForceLDAPKerberosAuth` (NTLM fallback) `[S8]`.

### Output, ingestion and graph storage (concept)

- Collectors emit **one JSON object type per file**; each file has a `data` array plus a `meta` object containing `methods` (bitmask of collection method, used by the ingestor to know what data to expect), `type` (object type), `count`, and `version` (example shows version 5) `[S11]`. Multiple JSON files are zipped; CE drops the ZIP to disk, BHE uploads continuously `[S3][S11]`.
- Ingestion **merges** collected data into the graph database `[S3][S11]`. On-premises BHE documents PostgreSQL 18.x as the database server "for application data and graph storage" and describes a five-step flow: Collection → Transmission → Processing → Analysis → Visualization `[S17]`.
- **Graph-backend discrepancy (version/deployment dependent):** the current "About BloodHound Nodes" page still states BloodHound stores node information "in the neo4j database" `[S12]`, while BHCE custom installation describes both backends: Neo4j 4.4 (historical/default in the supplied compose file) and an optional PostgreSQL graph driver (`"graph_driver": "pg"`) which "provides significant advantages over Neo4j … particularly in terms of query performance and speed", recommending PostgreSQL 18 for new installs `[S18]`. On-premises BHE uses PostgreSQL for graph storage `[S17]`. Treat "Neo4j" as historically true for Legacy/older CE and "PostgreSQL" as current/preferred in newer CE and BHE, with both configurable in CE `[S12][S17][S18]`.

### Graph model, modeling and path analysis (concept)

- **Nodes** represent principals and other objects; the GUI queries the database to populate insight panels (privilege, applicable GPOs, etc.) `[S12]`. **Edges** connect nodes; "the direction of the edge … always indicates the direction of attack or privilege" `[S13]`. Edge properties include Source Node, Target Node and "Last Seen by BloodHound" `[S13]`.
- Edges are either **traversable** (the source can take control of the target to a degree that lets an attacker abuse the target's outgoing edges) or **non-traversable**. Pathfinding includes **only traversable edges**; solid lines = traversable, dashed = non-traversable `[S14][S15]`.
- **Post-processing** is defined in the glossary as "a phase of analysis in which BloodHound models structural aspects that are inherent to a given system but are not directly collected as data" `[S16]`. This yields **composite edges**: e.g., GetChanges + GetChangesAll (both non-traversable) → DCSync (traversable) `[S14][S29]`. Other post-processed transformations include Ownership (`OwnsRaw` → `Owns` / `OwnsLimitedRights`, `WriteOwnerRaw` → `WriteOwner` / `WriteOwnerLimitedRights`) and `ProtectAdminGroups` (AdminSDHolder tattooing) as documented in the edge inventory `[S37]`.
- Pathfinding discovers relationships between a start and up to three destination nodes; "BloodHound finds the shortest path between each consecutive pair and combines the results into one graph"; edge types can be filtered and direction reversed; ETAC restricts results to accessible environments; for OpenGraph, pathfinding works only on structured graphs `[S15]`. This is **graph reachability modeling**, not a proof of exploitability.
- BHE adds analysis-layer constructs not present in raw collector data: Findings (relationship-based and list-based), Exposure count/percentage, Impact count/percentage, Choke Points, Tier Zero/Privilege Zones, Metatree and Posture `[S16]`. CE does not provide these managed-analysis features `[S1]`.

---

### Data Category 1 — Active Directory directory objects and object properties

1. **Source of data:** Active Directory domain controllers (Domain Naming Context and Configuration Naming Context) via LDAP `[S5][S6]`.
2. **Type of information collected:** Object properties of users, groups, computers, GPOs, OUs, containers, sites and domain objects; enumerated objects contained in every OU/container/domain; `nTSecurityDescriptor`-related ACL data handled separately `[S5]`. Pinned LDAP property sets include `objectSid`, `objectGUID`, `distinguishedName`, `sAMAccountName`, `sAMAccountType`, `userAccountControl`, `dNSHostName`, `operatingSystem`, `passwordLastSet`, `lastLogon`, `lastLogonTimestamp`, `sIDHistory`, `servicePrincipalName`, `title`, `homeDirectory`, `description`, `adminCount`, `userPassword`, `gPCFileSysPath`, `groupPolicyOptions`, `msDS-AllowedToDelegateTo`, `msDS-AllowedToActOnBehalfOfOtherIdentity`, `domainFunctionalLevel`, `machineAccountQuota`, `supportedEncryptionTypes`, password policy attributes, delegation-related cert attributes, etc. `[S32]`.
3. **General collection mechanism:** Signed LDAP queries against a DC; `Authenticated Users` can query almost all of this data by default; `Default`, `DCOnly` and `ObjectProps` methods cover it `[S4][S5][S6]`. Restricted-read environments need a delegated audit role with `Read Property`/`Read Permissions`; dMSA objects and the Deleted Objects container need additional delegation `[S6]`.
4. **What the data represents:** A point-in-time snapshot of directory object identity, lifecycle metadata, configuration attributes, and container hierarchy as stored in AD — *not* the effective state of a host or application `[S5][S32]`.
5. **What BloodHound subsequently models from it:** Typed nodes (`User`, `Computer`, `Group`, `Domain`, `OU`, `Container`, `GPO`, `Site`, `SiteServer`, `SiteSubnet`, cert nodes), `Contains` containment relationships, and enablement/delegation/LAPS-relevant flags used by edge post-processing (e.g., `Allows Unconstrained Delegation`, `LAPS Enabled`, `AdminSDHolder Protected` on the Computer node) `[S12][S20][S21][S26][S37]`.
6. **Conclusions that CAN be drawn:** Which principals/objects existed and how they were configured in the directory at collection time; hierarchy and containment; which computers were enabled, their OS as reported by AD, functional level, and basic delegation/LAPS indicators `[S20][S21][S32]`.
7. **Conclusions that CANNOT be drawn:** That attributes reflect current runtime state; that a host is reachable, patched, or running the advertised OS; that values such as `lastLogon` are authoritative across all DCs (the docs distinguish `lastLogon` from the replicated `lastLogonTimestamp`, which updates only under a ~14-day threshold) `[S20]`; that missing objects never existed (retention/recycle-bin semantics) `[S10]`.
8. **Potential blind spots:** Objects outside the collection scope/domain, restricted dMSA objects, deleted objects without Deleted Objects container access, and attributes not in the pinned property sets (unless `--CollectAllProperties` is used) `[S6][S32][S4]`. Last-seen/reconciliation behavior can keep a deleted object visible while its SID remains referenced in an ACE `[S10]`.
9. **Provenance classification:** Mostly **collected directly** via LDAP; certain displayed values are **calculated/derived** (e.g., "Last Logon (Replicated)" interpretation, LAPS-enabled determination, AdminSDHolder protection, Tier Zero/High Value marking) `[S20][S12]`.

---

### Data Category 2 — Security group membership

1. **Source of data:** AD group objects and their `member` attribute via LDAP `[S5][S32]`.
2. **Type of information collected:** Enumerated memberships of all groups; `member`, `primaryGroupID`, `sAMAccountName`, `distinguishedName`, canonical name and group type `[S5][S32]`.
3. **General collection mechanism:** LDAP (`Group` collection method, included in `Default`, `DCOnly`, `All`) `[S4][S5]`. Legacy 2.0 merged selected methods into one dynamically built LDAP filter for efficiency `[S34]`.
4. **What the data represents:** Directory-level group membership as of collection — the transitive privileges implied by security-group delegation `[S13]`.
5. **What BloodHound subsequently models from it:** `MemberOf` edges (direction of privilege from member → group); zone "expansion" unrolls nested group membership for Privilege Zones; group nodes can be sources/targets of many ACL and local-admin edges `[S13][S16][S37]`.
6. **Conclusions that CAN be drawn:** Effective directory group nesting and which principals inherit group-granted AD privileges `[S13]`.
7. **Conclusions that CANNOT be drawn:** That a user's *token* currently contains all those groups (logon-time token caching, denied-only groups, and identity mapping are not evaluated); that membership implies local rights on a specific host — that requires local group/URA collection `[S5][S7]`.
8. **Potential blind spots:** Trusted-domain/foreign principals outside collection scope; membership changes after collection; groups with restricted reads; membership expressed via SID history rather than `member` (modeled separately as `HasSIDHistory`) `[S37]`.
9. **Provenance classification:** **Collected directly** (LDAP); transitive "expansion" for zones is **calculated** `[S5][S16]`.

---

### Data Category 3 — AD object ACLs / security descriptors

1. **Source of data:** `nTSecurityDescriptor` on AD objects, read via LDAP (plus CA-registry security descriptors — see Category 9) `[S5][S32]`.
2. **Type of information collected:** Security descriptors / ACEs on users, groups, computers, GPOs, OUs, containers, sites and domain objects; ACE flags and trustee SIDs; inheritance-related data `[S5][S32]`.
3. **General collection mechanism:** `ACL` collection method / signed LDAP; `Default`, `DCOnly`, `All` include it `[S4][S5]`.
4. **What the data represents:** The *stored* DACL/SACL/owner of the directory object at collection time — not a simulated token evaluation under every possible condition `[S5]`.
5. **What BloodHound subsequently models from it:** A large family of abusable-rights edges: `GenericAll`, `GenericWrite`, `WriteDacl`, `WriteOwner(Raw/LimitedRights)`, `Owns(Raw/LimitedRights)`, `ForceChangePassword`, `AllExtendedRights`, `AddMember`, `AddSelf`, `ReadLAPSPassword`, `ReadGMSAPassword`, `DumpSMSAPassword`, `GetChanges`, `GetChangesAll`, `GetChangesInFilteredSet`, `WriteGPLink`, `AddAllowedToAct`, `AddKeyCredentialLink`, `WriteSPN`, and many ADCS edges, several of which are **post-processed** (e.g., DCSync) or depend on OWNER RIGHTS (S-1-3-4) handling `[S37][S14][S29]`.
6. **Conclusions that CAN be drawn:** Which principals can, per the collected ACL, modify/control specific AD objects; where inherited ACEs originate — v8.0 added inherited-ACE root/path display with SharpHound v2.5.4+ `[S19]`.
7. **Conclusions that CANNOT be drawn:** That an ACE is currently effective for every logon session (token composition, deny ACEs, `Protected Users`/admin SDHolder nuances, and runtime conditions are not fully evaluated); that WriteDacl/Ownership translates to control without OWNER RIGHTS restrictions (the edge inventory explicitly models blocked implicit owner rights) `[S37]`; that an ACL edge is exploitable without satisfying external preconditions `[S14]`.
8. **Potential blind spots:** ACLs on objects outside scope; ACLs stored only in non-LDAP locations (e.g., CA registry — see Category 9); ACEs filtered during collection (Legacy 2.0 notes filtering out ACEs without `AccessAllowed` and `InheritOnly` ACEs) `[S34]`; inherited-ACE lineage requires sufficiently new collector/engine versions `[S19]`.
9. **Provenance classification:** **Collected directly** (LDAP security descriptors) → **post-processed/calculated** into edges; a subset is **dependent on another source** (CA registry effective SD) `[S5][S16]`.

---

### Data Category 4 — Domain and forest trusts

1. **Source of data:** AD trust objects via LDAP `[S5]`.
2. **Type of information collected:** `trustAttributes`, `securityIdentifier`, `trustDirection`, `trustType`, `canonicalName` `[S32]`; plus trust keys and TGT-delegation-related configuration where applicable `[S37]`.
3. **General collection mechanism:** `Trusts` collection method / LDAP to a DC; included in `Default`, `DCOnly`, `All` `[S4][S5]`.
4. **What the data represents:** The trust topology and attributes as recorded in AD at collection time — including scope limitations because collection only happens in configured domains `[S8]`.
5. **What BloodHound subsequently models from it:** `SameForestTrust`, `CrossForestTrust`, `SpoofSIDHistory` (weak SID filtering), `AbuseTGTDelegation`, `HasTrustKeys` edges `[S37]`.
6. **Conclusions that CAN be drawn:** Direction/type of trusts, SID-filtering weakness indicators, cross-forest reachability assumptions, and where cross-trust collection would be needed `[S8][S37]`.
7. **Conclusions that CANNOT be drawn:** That a trust is usable end-to-end given network restrictions, Kerberos encryption-type mismatches, authentication policy silos, IPSec, or selective authentication — these are explicitly listed as causes of collection/trust failure `[S8]`. Nor that all trusting domains were collected: default scope is the service account's domain `[S8]`.
8. **Potential blind spots:** Domains not explicitly scoped, transitively trusting domains/forests not enabled, external trusts requiring special auth configuration, and one-way trust directions `[S8]`.
9. **Provenance classification:** **Collected directly** (LDAP trust attributes); derived trust-abuse edges are **calculated/post-processed** `[S32][S37]`.

---

### Data Category 5 — Group Policy Objects (GPOs), links and containers

1. **Source of data:** AD GPO objects (`gPCFileSysPath`, `displayName`, `name`, `objectGUID`, `whenCreated`, `description`), container OU/domain/site objects with `gPLink` and `groupPolicyOptions`, via LDAP `[S5][S22][S32]`.
2. **Type of information collected:** GPO display name, object GUID, description, creation time, **GPO Path** (`gPCFileSysPath`), **GPO Status** (Enabled / User Configuration Disabled / Computer Configuration Disabled / Disabled), ACLs on GPO objects, GPO links and the `Enforced` flag on the link, and OU/container hierarchy `[S22][S25][S26][S32]`.
3. **General collection mechanism:** `Container` (OU tree + GPO links) and `GPOLocalGroup` methods via LDAP; `Site`-scoped GPO links come from the configuration partition; `Default`, `DCOnly`, `All` include relevant parts `[S4][S5][S36]`.
4. **What the data represents:** **Linkage and scope**, not evaluated policy settings: a GPO node with a path/status, and a `GPLink` edge to the Domain/OU/Site where it is linked; `Contains` models that linked GPOs apply to objects in the linked container and that parent-OU ACEs may inherit down `[S22][S25][S26]`.
5. **What BloodHound subsequently models from it:** `GPLink` (GPO → Domain/OU/Site, traversable, with `Enforced` property), `Contains` (container → contained objects, traversable, supporting inherited-ACE and linked-GPO reasoning), and `WriteGPLink` ACL edges `[S25][S26][S37]`. `GPOLocalGroup` attempts **GPO-to-computer correlation** to infer members of relevant local groups without touching the computers `[S4]`.
6. **Conclusions that CAN be drawn:** Which GPOs are linked where, whether links are enforced, which OUs/containers are in scope for a GPO, and which principals can modify GPOs or their links `[S25][S26][S37]`. No cited source documents parsing of SYSVOL policy template files or computation of Resultant Set of Policy (RSoP).
7. **Conclusions that CANNOT be drawn:** That a specific GPO actually sets a particular local group membership, script, or security setting, or its effective precedence after blocking inheritance, loopback processing, WMI filters, security filtering, or conflicting GPOs. The docs describe **scope/linkage** semantics ("applies its settings to objects in the linked container") and an inference method (`GPOLocalGroup`), not evaluation of settings `[S25][S4]`. v8.0 also reverted v7.6.0 `Contains` changes due to performance issues, so containment modeling is version-dependent `[S19]`.
8. **Potential blind spots:** GPO contents in SYSVOL; setting precedence; security/WMI filtering; loopback processing; GPO status "disabled" portions are stored but not fully applied in analysis; any GPO-hosted credential material is only relevant as a *pillaging* location per the GPO node description, not modeled as a node property `[S22]`.
9. **Provenance classification:** Object/link data **collected directly** (LDAP); `Contains`/`GPLink` edges are **modeled/post-processed**; `GPOLocalGroup` local-group membership is **inferred from another source** (GPO links) rather than collected from hosts `[S4][S25][S26]`.

---

### Data Category 6 — Local groups on domain-joined computers

1. **Source of data:** Member lists of local groups on domain-joined Windows systems — Administrators, Remote Desktop Users, Distributed COM Users, Remote Management Users `[S5]`.
2. **Type of information collected:** Members (users/groups, including well-known principals) of those four local groups; group name + computer FQDN forms the `ADLocalGroup` node identity `[S5][S23]`.
3. **General collection mechanism:** **Remote SAM enumeration**; by default Windows 10 1607 / Server 2016+ require Administrator rights for remote SAM calls (DCs grant `Everyone` for compatibility); this can be delegated via the GPO "Network access: Restrict clients allowed to make remote calls to SAM" `[S5][S6]`. `LocalGroup`/`LocalAdmin`/`RDP`/`DCOM`/`PSRemote` methods, included in `Default`/`All`/`ComputerOnly`; `GPOLocalGroup` is the DC-only inference alternative `[S4][S30]`.
4. **What the data represents:** Non-centralized, host-local administrative/remote-access configuration — the "local" privilege surface that AD structure alone cannot reveal `[S7]`.
5. **What BloodHound subsequently models from it:** `ADLocalGroup` nodes with `MemberOfLocalGroup` (principal → local group) and `LocalToComputer` (local group → computer) edges, plus `AdminTo`, `CanRDP`, `ExecuteDCOM`, `CanPSRemote` edges as applicable `[S23][S27][S28][S37]`.
6. **Conclusions that CAN be drawn:** Which principals were members of the enumerated local groups at collection time, and therefore which hosts they can administratively or remotely access *per the collected group membership* `[S5][S27]`.
7. **Conclusions that CANNOT be drawn:** That local admin guarantees credential theft or code execution in all cases — the `AdminTo` abuse section says administrators "have several ways" and notes host-based controls can be disabled, i.e., conditions apply `[S27]`; that `CanRDP` means privileged execution — the edge explicitly states "does not guarantee privileged execution" `[S28]`; that every host was sampled (offline hosts, port-445 pre-check timeouts, `--ExcludeDCs`, stealth mode, `--ComputerFile` scope) `[S4]`.
8. **Potential blind spots:** Local groups not in the four enumerated sets (e.g., custom groups); systems unreachable or excluded; hosts where remote SAM is restricted; well-known-principal resolution issues historically; 'local group membership managed by Restricted Groups/GPP is still observed via SAM only when hosts are contacted, otherwise inferred via `GPOLocalGroup`' `[S4][S34]`.
9. **Provenance classification:** **Collected directly** when hosts are contacted; **inferred/dependent on another source** when produced by `GPOLocalGroup` from GPO link data `[S5][S4]`.

---

### Data Category 7 — User Rights Assignments (URAs)

1. **Source of data:** Local security policy on domain-joined Windows systems via LSA `[S5]`.
2. **Type of information collected:** Security principal assignments for rights such as `SeRemoteInteractiveLogonRight`; relevant to determining RDP capability `[S5][S6]`.
3. **General collection mechanism:** `LsaOpenPolicy` / `LsaEnumerateAccountsWithUserRights` calls; `UserRights` collection method; only local `Administrators` may perform these calls and "there is currently no known way around this limitation" `[S5][S6]`. Included in `ComputerOnly`/`All` `[S4]`.
4. **What the data represents:** Host-level rights independent of group membership — the second half of the RDP condition `[S5]`.
5. **What BloodHound subsequently models from it:** `RemoteInteractiveLogonRight` edges, which are combined with `MemberOfLocalGroup` to create the **composite** `CanRDP` edge `[S28][S37]`.
6. **Conclusions that CAN be drawn:** Whether a principal had the specific URA on a host at collection time, and — combined with local group membership — whether the documented RDP condition was met `[S5][S28]`.
7. **Conclusions that CANNOT be drawn:** That RDP access yields admin rights (explicitly disclaimed) `[S28]`; that any other URAs or privileges are modeled — the docs say "In the future, SharpHound may collect additional user rights to identify more attack paths" `[S6]`. Before SharpHound Common v3, BloodHound **assumed** Remote Desktop Users membership alone conferred RDP ability — a documented historical inaccuracy `[S5]`.
8. **Potential blind spots:** No least-privilege delegation path exists; hosts where URA collection failed leave `CanRDP` potentially inaccurate `[S6]`.
9. **Provenance classification:** **Collected directly** (LSA API) → **calculated/composite** into `CanRDP`; historically **inferred from group membership alone** pre-Common v3 `[S5][S6][S28]`.

---

### Data Category 8 — User sessions

1. **Source of data:** Interactive/logon session information on domain-joined Windows systems `[S5][S24]`.
2. **Type of information collected:** Which user identities were observed with sessions on which computers. Session collection can be looped (`Session --Loop`, default 2 hours; `--LoopDuration`/`--LoopInterval`) `[S3][S4]`.
3. **General collection mechanism:** `NetWkstaUserEnum` (privileged; local Administrators, or Print Operators on Windows Server) and, in CE, related NetSessionEnum-oriented options (`--OverrideUserName`, `--DoLocalAdminSessionEnum`, `--SkipRegistryLoggedOn`) `[S5][S6][S4]`. `Session` (unprivileged-oriented), `LoggedOn` (privileged), `ComputerOnly`, `Default`, `All` `[S4]`.
4. **What the data represents:** Observations of user presence on a host at collection time — explicitly described as **patterns of behavior**, not an exact-moment state `[S10][S24]`.
5. **What BloodHound subsequently models from it:** `HasSession` edges (Computer → User, traversable) used in credential-theft/token-impersonation path analysis `[S24]`.
6. **Conclusions that CAN be drawn:** That a user was observed logged on to a computer during collection windows, and that repeated observations suggest habitual use of particular systems `[S3][S24]`.
7. **Conclusions that CANNOT be drawn:** "A session does not guarantee credential material is present, only possible" `[S24]`; "user sessions can be short lived and only represent the sessions that were present at the time of collection" `[S24]`; BHE states `HasSession` edges "are generated to indicate patterns of behavior rather than session active at any exact moment" `[S10]`. Also cannot conclude the user is still logged on, that credentials are dumpable, or that the edge implies privileged execution `[S24][S28]`.
8. **Potential blind spots:** Offline/excluded hosts; non-interactive or network-only logons; LSASS protection/EDR; desktop systems where Print Operators does not exist (event-log parsing suggested as an alternative, e.g., Event ID 4624) `[S6]`; stealth mode and `SkipPortCheck`/port-445 checks `[S4]`.
9. **Provenance classification:** **Collected directly** at observation time; the persisted `HasSession` edge is a **behavioral inference/aggregation** subject to TTL rather than per-collection reconciliation `[S10][S24]`.

---

### Data Category 9 — Registry-derived configuration (AD CS, NTLM relay, DC mapping, Azure VM ID)

1. **Source of data:** Windows Registry on certificate authorities, domain controllers and domain-joined hosts; WMI used first with Remote Registry as fallback in some paths `[S5][S4]`.
2. **Type of information collected:**
   - **CA Registry** (`SYSTEM\CurrentControlSet\Services\CertSvc\Configuration\<CA Name>`): `EnrollmentAgentRights`, `Security` (effective CA security descriptor), `PolicyModules\<Active Policy>\EditFlags` (`EDITF_ATTRIBUTESUBJECTALTNAME2`), `InterfaceFlags` (`IF_ENFORCEENCRYPTICERTREQUEST`), `PolicyModules\<Active Policy>\DisableExtensionList`, `RoleSeparationEnabled` `[S5]`.
   - **DC Registry**: `Kdc\StrongCertificateBindingEnforcement`, `Schannel\CertificateMappingMethods`; BHE additionally `VulnerableChannelAllowList` `[S5]`.
   - **NTLM registry** (`SYSTEM\CurrentControlSet\Control\Lsa\MSV1_0`, `...\Lsa\`, `...\Services\LanmanServer\Parameters`) for `CoerceAndRelayNTLMTo*` edges `[S5]`.
   - **Azure VM identity**: `HKLM\SOFTWARE\Microsoft\Windows Azure\VmId` → `azvmid` on the Computer node `[S5][S20]`.
3. **General collection mechanism:** Remote registry access via WMI-first/Remote-Registry-fallback; by default Administrators, with delegation possible via `AllowedPaths`/`AllowedExactPaths` GPO settings; CA registry is accessible to Authenticated Users by default when AD CS is installed `[S5][S6]`. Methods: `CARegistry`, `DCRegistry`, `NTLMRegistry`, `AzureRegistry`, `LdapServices` `[S4]`.
4. **What the data represents:** Host-local configuration that materially changes whether an AD-permission-based edge is truly abusable, and where the *effective* value may differ from the AD copy (CA SD) `[S5]`.
5. **What BloodHound subsequently models from it:** Inputs to ADCS ESC3/ESC6/ESC9/ESC10/ESC11/ESC16 and NTLM-relay edges, certificate-mapping method evaluation, Azure VM correlation, and DCSync-adjacent certificate conditions `[S5][S37]`.
6. **Conclusions that CAN be drawn:** E.g., the CA's **effective** Enroll/ManageCA/ManageCertificates permissions, whether role separation is enforced, whether subject-alt-name flags are set, and which certificate mapping methods DCs permit `[S5]`.
7. **Conclusions that CANNOT be drawn:** That the AD copy of the CA security descriptor is authoritative — "The CA registry security descriptor holds the effective permissions. Changes in the CA registry security descriptor are replicated to the AD copy, however, not the other way" `[S5]`. If CA registry is not collected, "assume no restrictions" logic applies to enrollment-agent restrictions — an explicit default assumption `[S5]`. Azure VM ID absence "does not stop collection and does not provide a usable identifier" `[S5]`.
8. **Potential blind spots:** Registry paths not in scope, lack of delegated remote registry access, WMI failure with no fallback, missing `VmId`, and any host not contacted `[S5][S6]`.
9. **Provenance classification:** **Collected directly** (registry/WMI); the resulting edges are **calculated from multiple sources** (registry + LDAP + ACL), and some values are **assumed when absent** `[S5]`.

---

### Data Category 10 — AD CS / certificate services objects

1. **Source of data:** AD Configuration Naming Context via LDAP, supplemented by CA/DC registry `[S5][S6]`.
2. **Type of information collected:** Certificate Templates, Root CAs, Enterprise CAs, NT Auth store(s), issuance policies/OID group links; certificate-related AD attributes (`certificateTemplates`, `cACertificate`, `pKINameFlag`, `pKIEnrollmentFlag`, `pKIPrivateKeyFlag`, `extendedKeyUsage`, `numSignaturesRequired`, `certificateApplicationPolicy`, `issuancePolicies`, `oIDGroupLink`, etc.) `[S5][S32][S37]`.
3. **General collection mechanism:** LDAP (`CertServices`, included in `Default`/`DCOnly`/`All`); `Authenticated Users` can enumerate almost all certificate services data by default `[S4][S5][S6]`.
4. **What the data represents:** The AD-side PKI configuration plus host-side effective settings from Category 9 `[S5]`.
5. **What BloodHound subsequently models from it:** `Enroll`, `ManageCA`, `ManageCertificates`, `DelegatedEnrollmentAgent`, `PublishedTo`, `EnterpriseCAFor`, `RootCAFor`, `NTAuthStoreFor`, `TrustedForNTAuth`, `IssuedSignedBy`, `ExtendedByPolicy`, `OIDGroupLink`, and composite `ADCSESC1/3/4/6a/6b/9a/9b/10a/10b/13/16` edges `[S37]`.
6. **Conclusions that CAN be drawn:** Which principals can enroll on which templates/CAs and configured PKI relationships that enable known ESC conditions `[S37]`.
7. **Conclusions that CANNOT be drawn:** That an ESC edge is exploitable without the registry-side preconditions; several ADCS edges explicitly "require this data to be collected" (e.g., ESC6/9/10 need DC registry mapping data) `[S5]`.
8. **Potential blind spots:** CA registry data, DC mapping settings, disabled extension OIDs, and version-dependent additions (e.g., `msDS-isRODC` support only from SharpHound v2.7.0) `[S5][S19]`.
9. **Provenance classification:** LDAP object data **collected directly**; ESC/ADCSESC edges are **calculated/composite** and **dependent on another source** (registry) `[S5][S16][S37]`.

---

### Data Category 11 — Sites, site servers and subnets

1. **Source of data:** AD configuration partition (sites, servers, subnets) via LDAP `[S4][S36]`.
2. **Type of information collected:** `Site`, `SiteServer`, `SiteSubnet` objects; site-to-server and site-to-subnet mappings; site GPO links; ACLs on Site objects `[S4][S32]`.
3. **General collection mechanism:** `Site` collection method / LDAP; part of `Default` and `All` `[S4][S36]`.
4. **What the data represents:** AD site topology and site-scoped GPO linkage as recorded in AD `[S25][S36]`.
5. **What BloodHound subsequently models from it:** `Site`, `SiteServer`, `SiteSubnet` nodes; `ServerIs` (site server → computer); `Contains` (site/subnet containment and site-level GPO scope) `[S37][S26]`.
6. **Conclusions that CAN be drawn:** Which servers/subnets belong to which sites and which GPOs are linked at site scope `[S25][S37]`.
7. **Conclusions that CANNOT be drawn:** Actual IP-to-subnet routing/reachability or that a host is physically in the site whose subnet it matches; the `GPLink` doc describes subnet-based *applicability*, not verified network location `[S25]`.
8. **Potential blind spots:** Unmapped subnets, stale site objects, and sites outside collection scope `[S4][S8]`.
9. **Provenance classification:** **Collected directly** (LDAP); `ServerIs`/`Contains` are **modeled relationships** `[S37][S26]`.

---

### Data Category 12 — Boundary: OpenGraph / non-AD sources

1. **Source of data:** Any collector emitting data payloads conforming to the OpenGraph schema (e.g., SpecterOps-supported Jamf, GitHub, Okta collectors) `[S1][S17]`.
2. **Type of information collected:** Custom node kinds, edges and metadata; validity governed by an extension definition schema for structured graphs `[S16]`.
3. **General collection mechanism:** Collector-produced data payloads ingested through OpenGraph; BHE collector hosts run OpenHound alongside SharpHound/AzureHound `[S17]`.
4. **What the data represents:** Non-AD identity/platform relationships modeled in the same graph; not AD configuration `[S1]`.
5. **What BloodHound subsequently models from it:** Structured graphs participate in full analysis/pathfinding; generic graphs support only Search and Cypher `[S15][S16]`.
6. **Conclusions that CAN be drawn:** Cross-platform attack paths where an extension defines traversability and kinds `[S1][S19]`.
7. **Conclusions that CANNOT be drawn:** That non-AD data is authoritative for AD effective permissions; that generic graphs support findings/exposure analysis `[S15][S16]`.
8. **Potential blind spots:** No matching extension definition; node IDs containing colons break Search/Pathfinding `[S15]`.
9. **Provenance classification:** **Collected directly** by external collectors; **schema-dependent** modeling (traversability defined by extension), entirely outside SharpHound's AD provenance `[S16]`.

---

## What BloodHound Does Not Represent / Evaluate

- **It is not a universal Windows configuration scanner.** Its data model covers identity objects, relationships and a defined set of host-derived privileges/configuration needed for attack-path analysis `[S1][S5]`. SpecterOps itself frames privileged collection as analogous to a "privileged vulnerability scan" and warns that without it the risk picture is "limited and less accurate" `[S7]`.
- **It is not a real-time effective-state engine.** Collected data is point-in-time; nodes carry `Last Collected by BloodHound` and `Last Seen by BloodHound`; BHE reconciles on later collections but deliberately relies on TTL for `HasSession` because it represents behavior, not instantaneous presence `[S10][S23]`. Lack of visibility in one collection "does not assume … an object or edge no longer exists" `[S10]`.
- **It does not evaluate GPO settings/RSoP.** Documented GPO data is link/scope/status/path and ACL information; `GPOLocalGroup` is an inference from GPO links, not a parse of SYSVOL settings `[S4][S22][S25]`. No cited official source states that BloodHound computes effective policy precedence, WMI filtering, loopback processing or security filtering.
- **It does not guarantee exploitability.** `CanRDP` "does not guarantee privileged execution" `[S28]`; `HasSession` "does not guarantee credential material is present, only possible" `[S24]`; `AdminTo` abuse depends on remote execution methods and the state of host security controls `[S27]`. Edge documentation describes *abuse info and opsec considerations* precisely because conditions beyond the edge exist `[S13]`.
- **It does not capture every effective permission.** ACL edges derive from stored security descriptors and post-processing rules (including OWNER RIGHTS restrictions) `[S5][S37]`; the authoritative CA security descriptor lives in the registry and can differ from the AD copy `[S5]`; URA collection is admin-only with no least-privilege path, and older SharpHound Common versions made group-membership assumptions `[S5][S6]`.
- **It does not model arbitrary host/network controls as graph inputs.** No cited source documents ingestion of firewall rules, EDR/LSASS protection state, patch level, network reachability, or service-account runtime usage as edges. Trust abuse explicitly depends on conditions (encryption types, silos, IPSec, network access) outside the graph `[S8]`.
- **Pathfinding is shortest-path and traversable-only.** It is a reachability query over modeled edges, not an exhaustive proof of all possible compromise chains `[S14][S15]`.
- **The graph can contain non-collected state.** Legacy 2.0 introduced manual addition/deletion of nodes and edges and "Owned"/"High Value" markers saved in the database `[S34]`; CE/BHE retain Owned/High Value and zone/label tagging `[S20][S16]`. Analysts must distinguish collected facts from user annotations.
- **Visibility is access-controlled.** ETAC limits search/pathfinding to environments the user can access, so a UI graph may be partial `[S15]`.
- **Not all analysis features exist in both editions.** Exposure/Impact metrics, Findings, Privilege Zones, Metatree and remediation guidance are BHE analysis-layer features `[S1][S16]`; CE is oriented to testing/validation `[S1]`.

---

## Important Distinctions and Common Misconceptions

1. **"BloodHound" is ambiguous.** Legacy (1.x–4.x, deprecated, `BloodHoundAD`/`BloodHound-Legacy` lineage, Neo4j-based docs) ≠ BloodHound CE (open-source, manual collection) ≠ BloodHound Enterprise (SaaS/on-prem, continuous collection + analysis) `[S33][S35][S1]`. The current docs describe both CE and BHE on one site `[S1][S36]`.
2. **Neo4j vs PostgreSQL is version/deployment dependent, not a single fact.** Legacy/older CE used Neo4j 4.4 `[S12][S18]`; current CE can switch to a PostgreSQL graph driver `[S18]`; on-prem BHE uses PostgreSQL 18 for app data and graph storage `[S17]`. The "About BloodHound Nodes" page still says "neo4j database" — likely stale wording `[S12]`.
3. **"Default" ≠ "All" ≠ "DCOnly" ≠ "ComputerOnly".** `Default` mixes DC LDAP data with host collection; `DCOnly` never touches member systems but attempts GPO-to-computer local-group correlation; `ComputerOnly` collects sessions/local groups/URAs/registry but *not* DCOnly data; `All` performs all methods `[S4][S30]`.
4. **Collected ≠ inferred.** Local groups can be directly observed via remote SAM **or** inferred via `GPOLocalGroup` from GPO links; these have different evidentiary weight `[S4][S5]`.
5. **Stored descriptor ≠ effective descriptor.** The CA registry SD is authoritative and replicates to AD, not vice versa `[S5]`.
6. **Session observation ≠ credential availability ≠ current session** `[S24][S10]`.
7. **Non-traversable edges are real data but invisible to pathfinding.** GetChanges/GetChangesAll appear as dashed edges; DCSync is the traversable composite `[S14][S29]`.
8. **"Local admin" ≠ "Domain Admin required to collect."** Collection does not require Domain Admin, but privileged data types require local Administrator/Print Operators or delegated rights `[S5][S6]`.
9. **SharpHound CE is commonly flagged as malware** by AV/EDR; BHE ships a signed service, though behavioral analytics may still flag scanning `[S3][S9]`.
10. **Legacy behavior differs from modern behavior** (DCSync edge removed in 2.0 then reinstated as composite; `Contains` changes reverted in v8.0; inherited-ACE tracking requires SharpHound v2.5.4+; RODC identification requires v2.7.0) `[S34][S29][S19]`.
11. **OpenGraph "pathfinding" is limited to structured graphs**; generic graphs support Search/Cypher only `[S15]`.

---

## Recommended Diagrams (what each must show + backing source)

1. **Product/version lineage timeline.** Show original BloodHound 1.x → 1.4 ZIP ingest → 1.5 comma-separated collection methods → 2.0 JSON/ZIP output, new edges (CanRDP, ExecuteDCOM, ReadLAPSPassword, AllowedToDelegate), DCSync edge removed → Legacy 3.x/4.x (v4.3.1 docs, deprecated 2023) → split into BHE + BHCE (v4+) → v8.0 OpenGraph (2025) → current 2026 releases. Backing: `[S34][S33][S35][S1][S19][S37]`.
2. **End-to-end data flow pipeline.** AD DS/AD CS/hosts → collector APIs (signed LDAP; Remote SAM; NetWkstaUserEnum; LsaOpenPolicy; WMI/Remote Registry; NTLM auth tests on 389/636) → CE JSON-per-type + `meta{methods,type,count,version}` in ZIP vs BHE direct HTTPS `/ingest` → graph store (Neo4j 4.4 **or** PostgreSQL graph driver in CE; PostgreSQL 18 in BHE on-prem) → post-processing → Explore/Search/Pathfinding/Cypher → (BHE) Findings/Exposure/Posture. Backing: `[S5][S3][S11][S17][S12][S18][S14][S15][S16]`.
3. **Collection-method coverage matrix.** Rows = data categories (AD structure, ACLs, groups, trusts, containers/GPO links, sites, local groups, sessions, URAs, registry/ADCS, SPN targets, Azure VM ID); columns = `Default`, `All`, `DCOnly`, `ComputerOnly`, `Session`, `LoggedOn`, specialized methods. Annotate "host contact required?" and "privilege required". Backing: `[S4][S5][S6][S30]`.
4. **Privilege/permission dependency ladder.** Show Default permissions (Authenticated Users → LDAP AD structure + CA registry), delegated exceptions (remote SAM GPO, remote registry `AllowedPaths`, dMSA/Deleted Objects reads), and admin-only data (URAs via LsaOpenPolicy; sessions via NetWkstaUserEnum; DC registry; local groups by default). Backing: `[S5][S6]`.
5. **Node/edge taxonomy with traversability.** Solid vs dashed lines; examples: traversable `MemberOf`, `AdminTo`, `GPLink`, `Contains`, `HasSession`, `ForceChangePassword`; non-traversable `GetChanges`, `GetChangesAll`; composite `DCSync`, `CanRDP`, `ADCSESC*`. Include edge direction = attack/privilege direction. Backing: `[S13][S14][S29][S28][S25][S26][S24][S37]`.
6. **Evidence-vs-inference layering.** Layer A directly collected (LDAP objects/ACLs/trusts, SAM local groups, sessions, registry); Layer B inferred/calculated (`GPOLocalGroup`, composite edges, inherited-ACE lineage, zone expansion); Layer C analyst-supplied (Owned/High Value, manual edges, zone rules). Backing: `[S5][S4][S16][S14][S34][S20]`.
7. **GPO scope diagram.** `GPO -GPLink(enforced?)-> Domain/OU/Site -Contains-> Users/Computers`, showing "applies settings to objects in scope" and a prominent callout: "linkage/scope only — no SYSVOL/RSoP evaluation". Backing: `[S25][S26][S22][S4]`.
8. **Session temporal diagram.** Logon events → collection window (looped, default 2h) → `HasSession` observation → TTL (BHE default 3 days) → reconciliation on expiry; annotate caveats "credentials only possible", "not current state". Backing: `[S3][S5][S24][S10]`.
9. **Reconciliation/retention state diagram.** Collection N → `lastcollected`/`lastseen` → collection N+1 → reconciliation of nodes/edges vs TTL-based expiry (general 7 days; HasSession 3 days; AD recycle bin 180 days → ~187 days total). Annotate "absence in one scan ≠ deletion". Backing: `[S10][S23]`.
10. **Trust/collection-scope map.** Service-account domain at center; arrows to explicitly scoped domains and transitively trusting domains/forests; external trust annotated with forest search order / `ForceLDAPKerberosAuth=false`; failure conditions (Kerberos encryption types, silos, IPSec, selective authentication, network access). Backing: `[S8]`.

---

## Source Inventory

| # | Title | Author/Org | URL | Relevant section/page | Date/version |
|---|-------|-----------|-----|----------------------|--------------|
| S1 | Introduction to BloodHound | SpecterOps | https://bloodhound.specterops.io/get-started/introduction.md | BloodHound Enterprise vs CE; OpenGraph; APM | Current docs (2026) |
| S2 | (Reserved — index only) | SpecterOps | https://bloodhound.specterops.io/llms.txt | Documentation index | Current |
| S3 | SharpHound Community Edition | SpecterOps | https://bloodhound.specterops.io/collect-data/ce-collection/sharphound.md | Basic Usage; Session Loop; non-domain-joined note; AV | Current |
| S4 | SharpHound Community Edition Flags | SpecterOps | https://bloodhound.specterops.io/collect-data/ce-collection/sharphound-flags.md | Enumeration Options; Output/Loop/Connection/Performance flags | Current |
| S5 | SharpHound Data Collection and Permissions | SpecterOps | https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md | AD Structure; Local Groups/NTLM; URAs; Sessions; Cert Services; CA/DC Registry; LDAP Services | Current |
| S6 | Least-Privileged Collection in SharpHound | SpecterOps | https://bloodhound.specterops.io/collect-data/enterprise-collection/least-privileged-collection.md | AD Structure; Local Groups; URAs; Sessions; Registry delegation | Current |
| S7 | Privileged Collection in SharpHound | SpecterOps | https://bloodhound.specterops.io/collect-data/enterprise-collection/privileged-collection.md | Whole page (privileged scan analogy; risk-accuracy caveat) | Current |
| S8 | SharpHound Enterprise Cross-Trust Collection | SpecterOps | https://bloodhound.specterops.io/collect-data/enterprise-collection/cross-trust.md | Default scope; multi-domain; selective auth; external trusts; failure conditions | Current |
| S9 | SharpHound Collection FAQ | SpecterOps | https://bloodhound.specterops.io/collect-data/enterprise-collection/faq.md | Collection duration; DC auto-negotiation; AV interaction | Current |
| S10 | Data Reconciliation and Retention | SpecterOps | https://bloodhound.specterops.io/collect-data/enterprise-collection/data-retention.md | HasSession reconciliation; TTLs; recycle bin; last-seen | Current |
| S11 | BloodHound JSON Formats | SpecterOps | https://bloodhound.specterops.io/integrations/bloodhound-api/json-formats.md | `data`/`meta`, `methods`, `type`, `count`, `version`; ingest endpoints | Current |
| S12 | About BloodHound Nodes | SpecterOps | https://bloodhound.specterops.io/resources/nodes/overview.md | Node concept; "neo4j database" statement; Entity Panel | Current (contains legacy wording) |
| S13 | About BloodHound Edges | SpecterOps | https://bloodhound.specterops.io/resources/edges/overview.md | Edge direction; properties; per-edge schema/abuse/opsec | Current |
| S14 | Traversable and Non-Traversable Edge Types | SpecterOps | https://bloodhound.specterops.io/resources/edges/traversable-edges.md | Traversability; post-processing; DCSync example; pathfinding | Current |
| S15 | Search and pathfinding | SpecterOps | https://bloodhound.specterops.io/analyze-data/explore/search.md | Pathfinding algorithm; filters; ETAC; OpenGraph limits; graph view | Current |
| S16 | BloodHound Glossary | SpecterOps | https://bloodhound.specterops.io/resources/glossary/overview.md | Attack Path; Composite Edge; Post-Processing; Exposure/Impact; Finding; Zone | Current |
| S17 | On-premises BloodHound Enterprise: Architecture | SpecterOps | https://bloodhound.specterops.io/on-premises/architecture.md | Core components; PostgreSQL 18; zero local collector storage; data flow | Current |
| S18 | BloodHound CE Custom Installation | SpecterOps | https://bloodhound.specterops.io/get-started/custom-installation.md | Change backend database; `graph_driver: pg`; Neo4j 4.4 compose | Current |
| S19 | Release Notes v8.0.0 | SpecterOps | https://bloodhound.specterops.io/resources/release-notes/v8-0-0.md | OpenGraph; inherited-ACE tracking; msDS-isRODC; reverted Contains changes | 2025-07-29 |
| S20 | Computer (node) | SpecterOps | https://bloodhound.specterops.io/resources/nodes/computer.md | Node properties (lastLogon vs timestamp, LAPS, AdminSDHolder, azvmid) | Current |
| S21 | Domain (node) | SpecterOps | https://bloodhound.specterops.io/resources/nodes/domain.md | Domain properties; functional level | Current |
| S22 | GPO (node) | SpecterOps | https://bloodhound.specterops.io/resources/nodes/gpo.md | GPO Path; GPO Status; properties | Current |
| S23 | ADLocalGroup (node) | SpecterOps | https://bloodhound.specterops.io/resources/nodes/ad-local-group.md | Representation; name convention; in/out edges | Current |
| S24 | HasSession (edge) | SpecterOps | https://bloodhound.specterops.io/resources/edges/has-session.md | Caveats ("only possible"; short-lived sessions); edge schema | Current |
| S25 | GPLink (edge) | SpecterOps | https://bloodhound.specterops.io/resources/edges/gp-link.md | Scope semantics; Enforced; edge schema | Current |
| S26 | Contains (edge) | SpecterOps | https://bloodhound.specterops.io/resources/edges/contains.md | Inheritance and linked-GPO containment; edge schema | Current |
| S27 | AdminTo (edge) | SpecterOps | https://bloodhound.specterops.io/resources/edges/admin-to.md | Abuse conditions; host controls; edge schema | Current |
| S28 | CanRDP (edge) | SpecterOps | https://bloodhound.specterops.io/resources/edges/can-rdp.md | URA requirement; "does not guarantee privileged execution" | Current |
| S29 | DCSync (edge) | SpecterOps | https://bloodhound.specterops.io/resources/edges/dc-sync.md | Composite of GetChanges+GetChangesAll | Current |
| S30 | SharpHound (GitHub repo README, 2.X branch) | SpecterOps | https://github.com/SpecterOps/SharpHound | CLI arguments; .NET 4.7.2; domain-user context; collector versions | Current |
| S31 | SharpHoundCommon (GitHub repo) | SpecterOps | https://github.com/SpecterOps/SharpHoundCommon | "Common library used by SharpHound"; v4 branch | Current |
| S32 | CommonProperties.cs (SharpHoundCommon) | SpecterOps | https://raw.githubusercontent.com/SpecterOps/SharpHoundCommon/68a68c6eab5375b46f975274b16ff1acdc35dc48/src/CommonLib/LdapQueries/CommonProperties.cs | Pinned LDAP property sets per collection method | Pinned commit 68a68c6e |
| S33 | BloodHound-Legacy (GitHub repo README) | SpecterOps | https://github.com/SpecterOps/BloodHound-Legacy | v4 deprecation; 2023 last update; replaced by CE; creators | 2016–2025 repository notice |
| S34 | BloodHound 2.0 (blog post) | Rohan Vazarkar / SpecterOps | https://specterops.io/blog/2018/08/07/bloodhound-2-0/ | JSON/ZIP change; new edges; DCSync removal; 1.4/1.5 history; manual node/edge editing | 2018-08-07 |
| S35 | Legacy BloodHound docs index (deprecated) | SpecterOps | https://bloodhound.readthedocs.io/en/latest/ | Deprecation notice; version 4.3.1 | 2023 copyright / deprecated |
| S36 | Data Collection (overview) | SpecterOps | https://bloodhound.specterops.io/collect-data/overview.md | BHE vs CE collection surfaces; data quality pointer | Current |
| S37 | Documentation index / edge & node inventory | SpecterOps | https://bloodhound.specterops.io/_llms/blood-hound.txt | Full node/edge inventory (post-processing edges, OwnsRaw, ProtectAdminGroups, ADCSESC*, etc.); release-note index | Current |

> Note on S2: the top-level index is `https://bloodhound.specterops.io/llms.txt`; S37 is the nested BloodHound index that enumerates all node and edge reference pages. Both were opened. S2 is reserved to keep numbering stable and is not cited in the analysis.

---

## Gaps, Uncertainties and Version-Dependent Behavior

1. **Graph backend wording is internally inconsistent in official docs.** "About BloodHound Nodes" still says Neo4j `[S12]`; CE custom installation offers both Neo4j 4.4 and a PostgreSQL graph driver and recommends PostgreSQL 18 for new installs `[S18]`; on-prem BHE uses PostgreSQL for graph storage `[S17]`. Research conclusion: describe Neo4j as historical/optional and PostgreSQL as current/preferred, never as a single universal fact.
2. **Legacy docs are effectively inaccessible.** `bloodhound.readthedocs.io` pages beyond the deprecation shell return 404 for common paths; the legacy information in this report is therefore based on the deprecation page `[S35]`, the `BloodHound-Legacy` repository README `[S33]`, and the official 2.0 announcement `[S34]`. Detailed 1.x/3.x behaviors (exact property sets, edge semantics) could not be verified from primary docs and should not be asserted.
3. **"Current" docs are moving.** Release notes show v8.0.0 (2025-07-29), v8.4.0 (2025-12-02) and a series of 2026 releases without explicit version labels in the index `[S19][S37]`. Any statement about "current" defaults should be re-verified before publication.
4. **Collector version gating.** Several modeling changes require newer SharpHound: inherited-ACE lineage (v2.5.4+), msDS-RODC identification (v2.7.0), HasSIDHistory on groups (v2.7.0) `[S19]`; URA-based `CanRDP` accuracy requires SharpHound Common v3+ `[S5]`. Older datasets may silently lack these edges.
5. **Reverted/conflicted behavior.** v7.6.0 `Contains` changes were reverted in v8.0 for performance `[S19]`; the DCSync edge was removed in 2.0 `[S34]` and exists as a composite today `[S29]`. Do not present edge inventories as stable across all versions.
6. **GPO limits are inferred from absence of contrary evidence.** Official docs document GPO object properties, links, enforcement and `GPOLocalGroup` correlation `[S4][S22][S25]`, but no source opened explicitly states in one sentence "BloodHound does not parse SYSVOL/RSoP." The report phrases this as "no cited source documents …" rather than as a quoted vendor claim.
7. **Collection-method naming differs between editions.** BHE uses "scan types" and CE uses the `CollectionMethods` flag, though they "effectively collect the same data" `[S5]`. Mapping tables in diagrams should note the naming difference.
8. **Session API detail not fully disambiguated.** Official permissions doc names `NetWkstaUserEnum` for sessions `[S5]`; CE flags expose NetSessionEnum-related overrides and a separate "LoggedOn" privileged method `[S4]`. The precise division between unprivileged `Session` and privileged `LoggedOn` API calls is not exhaustively documented in the pages opened; avoid asserting exact API-to-flag mapping beyond the cited statements.
9. **No official statement found on disabled-object filtering, duplicate-account resolution beyond Global Catalog deconfliction, or full token simulation.** These should be treated as unknown rather than asserted. Legacy 2.0 mentions a `SkipGCDeconfliction` flag with "possible inaccuracies" `[S34]`.
10. **OpenGraph extension schemas are third-party/version-specific.** Traversability and kind definitions are supplied by extensions, so AD-centric conclusions cannot be transferred to OpenGraph data without inspecting the extension definition `[S16]`.

---

*End of report — 37 catalogued sources (36 numbered entries plus the top-level `llms.txt` index; S2 reserved). All URLs were opened with `webfetch`; no URL or claim was invented.*
