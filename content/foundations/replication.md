---
title: "Replication"
section: foundations
slug: replication
aliases: ["AD Replication", "USN", "KCC", "Replication Topology"]
summary: "The multimaster, attribute-granular, USN-based synchronization mechanism between domain controllers, including replication partners, KCC-generated topology, sites and Global Catalog partial replication."
evidence: configured
related:
  - domain-controllers
  - directory-partitions
  - sites-and-subnets
  - global-catalog
  - fsmo-roles
  - rodc
  - functional-levels
refs:
  - title: "How the Active Directory Replication Model Works"
    author: "Microsoft (archived)"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772726(v=ws.10)"
    section: "USNs, stamps, vectors, conflict resolution, protocols"
    date: "n.d."
  - title: "Active Directory Replication Concepts"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/replication/active-directory-replication-concepts"
    section: "Connection object, KCC, site link, bridgehead, global catalog server"
    date: "2025-05-12"
  - title: "[MS-ADOD]: Introduction"
    author: "Microsoft OpenSpecs"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adod/9003d65b-05eb-4ba1-a006-dd617476319d"
    section: "Directory Replication; KCC; repsTo"
    date: "2024-10-30"
  - title: "Polling for Changes Using USNChanged"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/ad/polling-for-changes-using-usnchanged"
    section: "uSNChanged non-replicated; highestCommittedUSN bounds"
    date: "2025-03-12"
  - title: "[MS-ADTS]: Attribute whenChanged"
    author: "Microsoft OpenSpecs"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-ada3/8c8015ca-3971-4096-971f-c791a3d2f85c"
    section: "Not replicated; in PAS"
    date: "n.d."
  - title: "[MS-ADTS]: rootDSE Attributes"
    author: "Microsoft OpenSpecs"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/96f7b086-1ca3-4764-9a08-33f8f7a543db"
    section: "highestCommittedUSN; dsServiceName"
    date: "n.d."
  - title: "How the Data Store Works"
    author: "Microsoft (archived)"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772829(v=ws.10)"
    section: "DSA GUID and Invocation ID"
    date: "n.d."
  - title: "Get-ADReplicationAttributeMetadata"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/powershell/module/activedirectory/get-adreplicationattributemetadata?view=windowsserver2025-ps"
    section: "msDS-ReplAttributeMetaData / msDS-ReplValueMetaData"
    date: "n.d."
---

## Overview

Replication synchronizes directory changes between domain controllers (DCs). Active Directory Domain Services (AD DS) replication is **multimaster** and **attribute-granular**: an originating update on one DC propagates to every DC holding a replica of that naming context, only changed attribute values are transferred, and only the current value is sent per cycle. It is **state-based**, using update sequence numbers (USNs) rather than wall-clock time. [Microsoft Learn: How the Active Directory Replication Model Works (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772726(v=ws.10)) This page covers architecture, not troubleshooting procedures.

## Why this exists

Many writable DCs can each accept a client's write, yet all holders of a partition must converge. Because clocks cannot be trusted for ordering, the system uses per-DC sequence numbers and a deterministic conflict policy instead of timestamps.

## Technical definition: USNs, stamps, metadata

Each DC has a local 64-bit current USN, exposed in rootDSE as `highestCommittedUSN`; every transaction increments it. [Microsoft Learn: [MS-ADTS] rootDSE Attributes](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/96f7b086-1ca3-4764-9a08-33f8f7a543db) Per updated attribute, metadata stores a **local USN**, an **originating USN** (replicated with the value), and a **stamp** of version, originating time (one-second resolution) and the originating DC's `invocationId`. Conflict resolution compares version, then time, then DC identity — clock skew cannot prevent the winning value from being selected. [Microsoft Learn: How the Active Directory Replication Model Works (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772726(v=ws.10))

Two identities are often confused: the **DSA GUID** is the `objectGUID` of a DC's NTDS Settings object and identifies the DC; the **invocation ID** identifies the *database instance* and changes after a restore. [Microsoft Learn: How the Data Store Works (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772829(v=ws.10))

## Architecture / where the information resides

Replicated data lives in each DC's `NTDS.dit`, organized by naming context ([[directory-partitions]]); the constructed attributes `msDS-ReplAttributeMetaData` / `msDS-ReplValueMetaData` expose per-attribute metadata to LDAP callers. [Microsoft Learn: Get-ADReplicationAttributeMetadata](https://learn.microsoft.com/en-us/powershell/module/activedirectory/get-adreplicationattributemetadata?view=windowsserver2025-ps)

Topology is also directory data: site, subnet, siteLink, server, `nTDSDSA` and connection objects are in the configuration naming context at `CN=Sites,CN=Configuration,<forestroot>` ([[sites-and-subnets]]). On a source DC, `repsTo` lists same-site servers that pull from it. [Microsoft Learn: [MS-ADOD] Introduction](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adod/9003d65b-05eb-4ba1-a006-dd617476319d)

## Relevant components

- **KCC**: a process on every DC that generates and adjusts topology, creating **one-way inbound connection objects** under each server's NTDS Settings. Each connection is a source-to-destination link with schedule and transport; generated ones are marked `<automatically generated>` and are not rewritten if modified. [Microsoft Learn: Active Directory Replication Concepts](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/replication/active-directory-replication-concepts)
- **Replication partners**: the DCs named by those connections; a destination pulls from its source, and store-and-forward carries changes transitively.
- **Sites and site links**: a site groups well-connected subnets and is independent of domain boundaries. The KCC computes intersite paths over site links, costs, schedules and bridgeheads; site links are logical paths, not necessarily physical routes. By default they are transitive.
- **Global Catalog**: a GC receives a partial replica of other domains' partitions using the same machinery, restricted to PAS attributes ([[global-catalog]]). Universal group membership caching substitutes for a GC in a site without one.
- **FSMO roles**: the PDC Emulator receives urgent password/lockout changes via MS-SAMS ([[fsmo-roles]]).
- **RODC**: a [[rodc]] pulls a filtered, read-only copy of the domain partition and does not originate writes to it.

## How it works

Replication is **pull-based with change notification**: a source notifies partners, the destination requests changes, and its DSA applies them. Normal replication uses DRS RPC (`Drsuapi`); MS-SAMS handles urgent changes; SMTP is legacy, intersite-only for non-domain partitions and not recommended. [Microsoft Learn: How the Active Directory Replication Model Works (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772726(v=ws.10)) [Microsoft Learn: Active Directory Replication Concepts](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/replication/active-directory-replication-concepts)

The **up-to-dateness vector** records, per originating DC, the highest originating USN received, so already-received attributes are not resent. The **high-watermark** records the latest change from a given source for a given partition, letting the source skip whole objects; together they provide propagation dampening. [Microsoft Learn: How the Active Directory Replication Model Works (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772726(v=ws.10))

**Intrasite**, writable DCs form a bidirectional ring with shortcuts in large sites. **Intersite**, the topology is layered spanning trees with bridgeheads; the KCC routes around failed DCs and can create temporary cross-site links when a site's DCs are all down. [Microsoft Learn: Active Directory Replication Concepts](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/replication/active-directory-replication-concepts)

Which replication features are available — linked-value replication being one example — is gated by the domain and forest [[functional-levels]].

## Concrete example

An administrator changes a user's `description` on DC1. DC1 increments its USN and writes a new stamp, then notifies partners. DC2 pulls the single attribute, assigns a new *local* USN while preserving the originating USN and stamp, and updates its vector. When DC3 later contacts DC2, the vector prevents resending.

**Figure: One replication cycle and its filters.**
```mermaid
graph LR
  W[Originating write on DC1] --> U[Local USN increment]
  U --> S[Stamp: version, time, invocation ID]
  S --> N[Change notification to partner]
  N --> P[DC2 pull via DRS RPC]
  P --> V[Up-to-dateness vector check]
  V --> H[High-watermark check]
  H --> A[Replicated write on DC2: new local USN]
  A --> D[Propagation dampening toward DC3]
```
Only the originating write creates a new value; later steps are replicated writes. The two checks are filters, not transformations; stamps and invocation IDs are conflict-resolution inputs.

**Sources:** [Microsoft Learn: How the Active Directory Replication Model Works (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772726(v=ws.10)); [Microsoft Learn: Active Directory Replication Concepts](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/replication/active-directory-replication-concepts); [Microsoft Learn: [MS-ADOD] Introduction](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adod/9003d65b-05eb-4ba1-a006-dd617476319d).

## Common misconceptions

- Replication is **not** timestamp-based: `whenChanged` is **not replicated** though it is in the PAS; `whenCreated` **is** replicated. [Microsoft Learn: [MS-ADA3] Attribute whenChanged](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-ada3/8c8015ca-3971-4096-971f-c791a3d2f85c)
- `uSNChanged` is **local to each DC**; pollers must bind consistently and use `highestCommittedUSN` as a bound. [Microsoft Learn: Polling for Changes Using USNChanged](https://learn.microsoft.com/en-us/windows/win32/ad/polling-for-changes-using-usnchanged)
- Connection objects are inbound and one-way; a partnership is two such objects.
- A GC is not a full replica: non-replicated PAS attributes can differ between GCs.
- Linked-value replication requires a Windows Server 2003-era forest functional level; at Windows 2000 level the whole attribute replicates. Version-dependent.

## Defensive / administrative relevance

Manual connections override KCC decisions and can isolate a DC; site design changes client DC location and intersite flow. Because metadata is per-DC, one LDAP read cannot establish a forest-wide fact — query multiple DCs or consult metadata ([[evidence-and-verification]]). SYSVOL replication is separate ([[sysvol]]).

## Verification and investigation

Read rootDSE `highestCommittedUSN`, `namingContexts` and `dsServiceName`, and inspect constructed replication metadata on suspect objects. Combine with [[microsoft-diagnostic-tools]] for replication health; treat results as **observed** per-DC evidence.

## Tooling

[[powershell-ad]] for metadata, [[microsoft-diagnostic-tools]] for status, [[adsi-edit]] for connection objects.

## Limitations — What this page does not tell you

This page gives no repair runbooks, USN-rollback recovery, authoritative restore procedure or attack technique. It does not detail RODC unidirectional replication/KCC balancing, DRS RPC wire format, SMTP configuration or SYSVOL/DFSR internals. The deepest sources are archived (2003–2012); core mechanisms are corroborated by current OpenSpecs, but defaults and version behavior must be verified.

## Related concepts

- [[domain-controllers]]
- [[directory-partitions]]
- [[sites-and-subnets]]
- [[global-catalog]]
- [[fsmo-roles]]

## References

- Microsoft (archived), *How the Active Directory Replication Model Works*, "USNs, stamps, vectors", n.d.
- Microsoft (robinharwood), *Active Directory Replication Concepts*, "KCC; site link; bridgehead; GC", 2025-05-12.
- Microsoft OpenSpecs, *[MS-ADOD]: Introduction*, "Directory Replication; KCC; repsTo", 2024-10-30.
- Microsoft, *Polling for Changes Using USNChanged*, "uSNChanged non-replicated", 2025-03-12.
- Microsoft OpenSpecs, *[MS-ADTS]: Attribute whenChanged*, "Not replicated; in PAS", n.d.
- Microsoft OpenSpecs, *[MS-ADTS]: rootDSE Attributes*, "highestCommittedUSN", n.d.
- Microsoft (archived), *How the Data Store Works*, "DSA GUID and Invocation ID", n.d.
- Microsoft, *Get-ADReplicationAttributeMetadata*, "msDS-ReplAttributeMetaData", n.d.
