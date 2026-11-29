---
title: "FSMO Roles"
section: foundations
slug: fsmo-roles
aliases: ["Operations Master", "Flexible Single Master Operations", "PDC Emulator", "RID Master", "Schema Master", "Domain Naming Master", "Infrastructure Master"]
summary: "The five single-master operations in an AD DS forest, the directory objects that record their owners, and what stops working when each owner is unavailable."
evidence: configured
related:
  - domain-controllers
  - directory-partitions
  - replication
  - global-catalog
  - sids
refs:
  - title: "Flexible Single Master Operations roles in Windows Server"
    author: "Microsoft (Orin-Thomas)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-fsmo-roles"
    section: "All five roles; placement; Infrastructure Master caveats"
    date: "2024-07-01"
  - title: "Active Directory FSMO roles in Windows"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/fsmo-roles"
    section: "Per-role detail; PDC emulator time; RID master"
    date: "n.d."
  - title: "FSMO placement and optimization on AD DCs"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/fsmo-placement-and-optimization-on-ad-dcs"
    section: "Scope/function table; DNS application partition role objects"
    date: "n.d."
  - title: "[MS-ADOD]: Introduction"
    author: "Microsoft OpenSpecs"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adod/9003d65b-05eb-4ba1-a006-dd617476319d"
    section: "FSMO Roles"
    date: "2024-10-30"
---

## Overview

Active Directory Domain Services (AD DS) is multimaster for almost all writes, but five operations are single-mastered to avoid conflicts. A Flexible Single Master Operations (FSMO) role assigns one domain controller (DC) the sole right to perform it. Two roles are forest-wide (Schema Master, Domain Naming Master); three are per domain (RID Master, PDC Emulator, Infrastructure Master). [Microsoft Learn: Understanding FSMO roles](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-fsmo-roles)

## Why this exists

Schema extension, domain creation, unique identifier allocation, password/lockout arbitration and cross-domain reference resolution must be serialized. These are narrow operations, not general "primary DC" privileges. [Microsoft Learn: [MS-ADOD] Introduction](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adod/9003d65b-05eb-4ba1-a006-dd617476319d)

## Technical definition

Each role is a role object whose `fSMORoleOwner` references the owner's `nTDSDSA`; a DC that cannot perform an update returns an LDAP referral. Transfer uses rootDSE operations (`becomeSchemaMaster`, `becomeDomainMaster`, `becomeRidMaster`, `becomePdc`, `becomeInfrastructureMaster`). [Microsoft Learn: [MS-ADOD] Introduction](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adod/9003d65b-05eb-4ba1-a006-dd617476319d) Ownership is **configured** directory state.

## Architecture / where the information resides

The schema role object is in the schema naming context, the domain naming role in `CN=Partitions,CN=Configuration,<root>`, and domain-wide roles in each domain partition. A separate Infrastructure Master object exists per application partition, e.g. `CN=Infrastructure,DC=DomainDnsZones,...` ([[directory-partitions]]). [Microsoft Learn: FSMO placement and optimization](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/fsmo-placement-and-optimization-on-ad-dcs)

## Relevant components

The schema master gates [[ad-schema]] changes; the domain naming master gates partitions; the RID master supplies RIDs in [[sids]]; the PDC Emulator interacts with password replication and time; the Infrastructure Master depends on [[global-catalog]] and [[replication]].

## How it works — the five roles

1. **Schema Master** (one per forest): only DC that can write the schema naming context; schema updates originate there and replicate forest-wide. *Unavailable:* no schema change anywhere; ordinary writes continue. [Microsoft Learn: Understanding FSMO roles](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-fsmo-roles)
2. **Domain Naming Master** (one per forest): only DC that can add/remove domain and application partitions, change application-partition replicas, add/remove external cross-references and validate domain rename; it enforces name uniqueness in `CN=Partitions,CN=Configuration,...`. *Unavailable:* no new domain or partition, no replica changes, no rename validation. [Microsoft Learn: Understanding FSMO roles](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-fsmo-roles)
3. **RID Master** (one per domain): allocates RID pools so new principals get unique SIDs (domain SID + RID), and handles inter-domain object moves. *Unavailable:* new principal creation fails once a DC's pool is exhausted, and moves are blocked; existing logons are unaffected. [Microsoft Learn: Active Directory FSMO roles in Windows](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/fsmo-roles)
4. **PDC Emulator** (one per domain): receives preferential password-change replication, is the failed-logon fallback for the latest password, processes account lockouts, and is the preferred Group Policy/DFS administration target. The forest-root holder is the authoritative `W32time` source; MS-SAMS delivers urgent password and lockout changes. *Unavailable:* slower password propagation, degraded logon/lockout handling, disrupted administration, no forest time reference. Highest load of the five. [Microsoft Learn: Understanding FSMO roles](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-fsmo-roles)
5. **Infrastructure Master** (one per domain): updates cross-domain references (e.g. a group's reference to a user renamed elsewhere) using **phantom** objects compared with the GC. *Unavailable:* references can go stale — **but** on a GC the role stops updating them, in an all-GC domain placement is irrelevant, and with Recycle Bin enabled every DC updates its own references so the role has no tasks. [Microsoft Learn: Understanding FSMO roles](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-fsmo-roles)

## Concrete example

A user created on DC1 uses its pre-allocated RID pool, so creation needs no RID Master contact; a schema extension must instead run on the forest's schema master.

**Figure: FSMO scope and placement.**
```mermaid
graph LR
  F[Forest root DC: Schema + Domain Naming] --> SN[Schema NC role object]
  F --> PN[Partitions container role object]
  A[Domain A DC: RID + PDC + IM] --> AN[Domain A role objects]
  B[Domain B DC: RID + PDC + IM] --> BN[Domain B role objects]
  G[GC: partial replicas of all domains] --> I[IM cross-domain references]
  A --> I
```
Forest-wide roles are anchored once; domain-wide roles once per domain. `fSMORoleOwner` points to the owner's `nTDSDSA`. The IM path is conditional — bypassed on a GC, in an all-GC domain, or with Recycle Bin enabled.

**Sources:** [Microsoft Learn: Understanding FSMO roles](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-fsmo-roles); [Microsoft Learn: FSMO placement and optimization](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/fsmo-placement-and-optimization-on-ad-dcs); [Microsoft Learn: [MS-ADOD] Introduction](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adod/9003d65b-05eb-4ba1-a006-dd617476319d).

## Common misconceptions

- Roles do not make a DC master for ordinary writes; that is multimaster.
- The Infrastructure Master often has no useful work; see the caveats.
- Ownership is recorded in objects, not inferred from which DC is online.

## Defensive / administrative relevance

Placement affects availability and load, especially for the PDC Emulator. Ownership transfers via rootDSE are audit-worthy; verify the actual owner before attributing a failure to a role.

## Verification and investigation

Read `fSMORoleOwner` on role objects in the schema, configuration and domain partitions; resolve the `nTDSDSA`. Combine with [[replication]] health: unreachable and misconfigured roles look alike.

## Tooling

[[powershell-ad]] and [[adsi-edit]] expose role attributes; [[microsoft-diagnostic-tools]] covers health checks.

## Limitations — What this page does not tell you

No transfer/seizure procedures, recovery runbooks, time-service commands, attack techniques, RODC restrictions, AD LDS behavior or database internals are covered. Placement guidance is summarized; verify design.

## Related concepts

- [[domain-controllers]]
- [[directory-partitions]]
- [[replication]]
- [[global-catalog]]
- [[sids]]

## References

- Microsoft (Orin-Thomas), *Understanding FSMO roles*, 2024-07-01.
- Microsoft, *Active Directory FSMO roles in Windows*, n.d.
- Microsoft, *FSMO placement and optimization*, n.d.
- Microsoft OpenSpecs, *[MS-ADOD]: Introduction*, 2024-10-30.
