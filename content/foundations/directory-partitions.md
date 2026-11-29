---
title: "Directory Partitions"
section: foundations
slug: directory-partitions
aliases: ["Naming Context", "NC", "Application Partition"]
summary: "A directory partition (naming context) is a contiguous directory subtree replicated as a unit; schema, configuration, domain and application partitions have distinct scopes."
related:
  - ad-overview
  - global-catalog
  - domain-controllers
  - ad-schema
  - replication
  - directory-data-storage
refs:
  - title: "Naming Contexts and Directory Partitions"
    author: "Microsoft (Win32 docs)"
    url: "https://learn.microsoft.com/en-us/windows/win32/ad/naming-contexts-and-partitions"
    section: "Schema / Configuration / Domain / Application partitions"
    date: "2025-03-12"
  - title: "How the Data Store Works"
    author: "Microsoft (archived)"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772829(v=ws.10)"
    section: "Directory Partition Hierarchy / Cross-Reference Objects"
    date: "n.d."
  - title: "Application Directory Partitions"
    author: "Microsoft (Win32 docs)"
    url: "https://learn.microsoft.com/en-us/windows/win32/ad/application-directory-partitions"
    section: "No security principals / not replicated to GC"
    date: "n.d."
  - title: "How DNS Support for Active Directory Works"
    author: "Microsoft (archived)"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc759550(v=ws.10)"
    section: "DNS application directory partition replication scopes"
    date: "n.d."
  - title: "[MS-ADOD]: Introduction"
    author: "Microsoft OpenSpecs"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adod/9003d65b-05eb-4ba1-a006-dd617476319d"
    section: "Directory partitions / global catalog"
    date: "2024-10-30"
---

## Overview

A **directory partition**, also called a **naming context (NC)**, is a contiguous portion of the directory that has independent replication scope and scheduling. Active Directory Domain Services (AD DS) defines four partition types: schema, configuration, domain, and application [Microsoft Learn: Naming Contexts and Directory Partitions](https://learn.microsoft.com/en-us/windows/win32/ad/naming-contexts-and-partitions). This page establishes what each partition contains, where the partition registry lives, and why partitions are a **replication concept**, not a file-layout concept.

## Why this exists

Not all directory data has the same replication scope. Schema and configuration must be known forest-wide; domain objects need only reach the DCs of their domain; application data may need to reach an arbitrary set of DCs. Partitions make those scopes explicit and independently schedulable. Many errors come from treating the partition as a physical file or from assuming a [[global-catalog]] holds a full replica of everything.

## Technical definition

- **Schema partition** — `CN=Schema,CN=Configuration,<forestroot>`. Every DC holds a writable replica; it defines the object classes and attributes allowed in the forest ([[ad-schema]]).
- **Configuration partition** — `CN=Configuration,<forestroot>`. Every DC holds a writable replica; it contains sites, services, the Partitions container, well-known security principals, display specifiers and extended rights [Microsoft Learn: How the Data Store Works (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772829(v=ws.10)).
- **Domain partition** — `DC=<domain>`. Each DC of that domain holds a full writable replica containing users, groups, computers, OUs, and containers such as Builtin, Domain Controllers, ForeignSecurityPrincipals and LostAndFound.
- **Application directory partitions** — introduced in Windows Server 2003; they can hold any object type **except security principals** and can replicate to an arbitrary set of DCs across domains. They are **not replicated to the global catalog**, though a GC can separately hold a full replica [Microsoft Learn: Application Directory Partitions](https://learn.microsoft.com/en-us/windows/win32/ad/application-directory-partitions). The default DNS partitions `DC=DomainDnsZones,...` and `DC=ForestDnsZones,...` store AD-integrated DNS zones with different replication scopes [Microsoft Learn: How DNS Support for AD Works (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc759550(v=ws.10)).

## Architecture / where the information resides

Every NC is registered by a **`crossRef` object** in `CN=Partitions,CN=Configuration,<forestroot>`. Its `nCName` holds the partition DN, `systemFlags` distinguishes domain NCs from application/configuration/schema NCs, and `msDS-NC-Replica-Locations` lists the `nTDSDSA` DNs hosting a replica. The replication system uses crossRefs to find servers holding the same NC, and LDAP uses them to generate referrals across domains; changes are controlled by the domain naming master [Microsoft Learn: How the Data Store Works — Cross-Reference Objects (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772829(v=ws.10)) [Microsoft OpenSpecs: MS-ADOD](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adod/9003d65b-05eb-4ba1-a006-dd617476319d).

The critical physical distinction: **all partitions share a single `NTDS.dit` file per DC**, stored in the data, link and security-descriptor tables. The partition is a replication and logical concept, not a separate file ([[directory-data-storage]]). `rootDSE` on a DC reports which NCs that server actually hosts through `namingContexts`, plus `defaultNamingContext`, `rootDomainNamingContext`, `schemaNamingContext` and `configurationNamingContext`.

## Diagram

**Figure: rootDSE as the entry point to the partitions on a DC.**

```mermaid
flowchart TD
  R["rootDSE — per-server, outside all namespaces"] --> D["Domain NC: DC=corp,DC=example,DC=com"]
  R --> C["Configuration NC: CN=Configuration,..."]
  R --> S["Schema NC: CN=Schema,CN=Configuration,..."]
  R --> A["Application partitions: DomainDnsZones / ForestDnsZones"]
  C --> P["CN=Partitions — crossRef objects"]
  click R "directory-partitions.html" "Directory Partitions"
  click S "ad-schema.html" "AD Schema"
  click D "windows-domain-architecture.html" "Domains"
```

`rootDSE` sits outside every namespace and describes one server's DIT; its attributes point to the NC heads. The Partitions container under Configuration holds `crossRef` records (`nCName`, `systemFlags`, `msDS-NC-Replica-Locations`) that register every NC in the forest. **Sources:** [Microsoft Learn: Naming Contexts and Directory Partitions](https://learn.microsoft.com/en-us/windows/win32/ad/naming-contexts-and-partitions), [Microsoft Learn: How the Data Store Works (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772829(v=ws.10)), [Microsoft OpenSpecs: MS-ADTS rootDSE](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/96f7b086-1ca3-4764-9a08-33f8f7a543db), [Microsoft Learn: Application Directory Partitions](https://learn.microsoft.com/en-us/windows/win32/ad/application-directory-partitions).

## How it works

Replication operates **per partition**: a DC only exchanges changes for NCs it hosts ([[replication]]). A [[global-catalog]] holds a partial, read-only replica of every other domain partition — every object but only the Partial Attribute Set — and application partitions are not replicated to it. LDAP uses crossRefs to issue referrals when a requested object lies in a partition held elsewhere.

## Concrete example

A new DC promoted into `corp.example.com` receives writable replicas of the domain, schema and configuration partitions, and may host `DomainDnsZones`. Its `rootDSE` reports those NCs and its `dsServiceName`. It holds other domains' partitions only if it is a GC; its application-partition replicas appear in `msDS-NC-Replica-Locations`.

## Misconceptions

- "Each partition is a separate `NTDS.dit` file." One database per DC holds all partitions.
- "A GC is a full replica of the forest." It holds every object but only PAS attributes of other domains.
- "A tree is a partition." A tree is a naming/trust grouping, not a replication unit.
- "rootDSE is inside the domain namespace." It is per-server and outside all namespaces.

## Defensive / administrative relevance

Enumerate partitions from `rootDSE` and the Partitions container, and verify replica locations from crossRefs rather than assuming them. CrossRef change control and replica-location attributes are version-dependent; confirm on the target forest.

## Limitations — What this page does not tell you

This page does not define schema attribute metadata, USN/stamp formats, GC attribute-selection rules, FSMO duties in depth, or the DNS zone data itself. The deep data-store source is archived (Windows 2003-era, "Applies To" Windows Server 2003–2012); the model is architectural and exact defaults should be re-verified. It states structure, not the actual partitions of any environment, and contains no attack procedures.

## Related concepts

- [[ad-overview]]
- [[global-catalog]]
- [[domain-controllers]]
- [[ad-schema]]
- [[replication]]
- [[directory-data-storage]]
