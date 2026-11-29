---
title: "Global Catalog"
section: foundations
slug: global-catalog
aliases: ["GC", "Partial Attribute Set"]
summary: "The domain controller role that holds a partial, read-only replica of every other domain partition in the forest so that forest-wide search and universal group expansion work without knowing the object's domain."
evidence: configured
related:
  - directory-partitions
  - replication
  - sites-and-subnets
  - ad-schema
  - group-scope-and-membership
refs:
  - title: "Active Directory Replication Concepts"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/replication/active-directory-replication-concepts"
    section: "Global catalog server; Universal group membership caching"
    date: "2025-05-12"
  - title: "Including Attributes in the Global Catalog"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/ad/attributes-included-in-the-global-catalog"
    section: "Selection criteria"
    date: "2025-03-12"
  - title: "[MS-ADTS]: Attributes"
    author: "Microsoft OpenSpecs"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/cf133d47-b358-4add-81d3-15ea1cff9cd9"
    section: "isMemberOfPartialAttributeSet"
    date: "2026-08-24"
  - title: "[MS-ADOD]: Introduction"
    author: "Microsoft OpenSpecs"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adod/9003d65b-05eb-4ba1-a006-dd617476319d"
    section: "Global catalog"
    date: "2024-10-30"
  - title: "Application Directory Partitions"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/ad/application-directory-partitions"
    section: "Application Directory Partitions Are Not Replicated To Global Catalogs"
    date: "n.d."
  - title: "Directory Data Store"
    author: "Microsoft (archived)"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-2000-server/cc961761(v=technet.10)"
    section: "Searching on Back Links"
    date: "2012-07-18"
---

## Overview

A global catalog (GC) server is a domain controller (DC) holding a partial, read-only replica of every other domain naming context in the forest. Active Directory Domain Services (AD DS) uses it for forest-wide search and universal group expansion at logon. [Microsoft Learn: Active Directory Replication Concepts](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/replication/active-directory-replication-concepts)

## Why this exists

A GC lets a search span the forest without contacting every domain. It trades attribute completeness for reachability: every object from other domains, but only attributes useful for search and for locating the full replica. [Microsoft Learn: Including Attributes in the Global Catalog](https://learn.microsoft.com/en-us/windows/win32/ad/attributes-included-in-the-global-catalog)

## Technical definition

An attribute is in the Partial Attribute Set (PAS) if `isMemberOfPartialAttributeSet=TRUE` or `FLAG_ATTR_REQ_PARTIAL_SET_MEMBER` is set in `systemFlags`. [Microsoft Learn: [MS-ADTS] Attributes](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/cf133d47-b358-4add-81d3-15ea1cff9cd9) Membership is schema-defined, not a per-server choice. A non-replicated attribute can still be in the PAS: its local value is visible on a GC but does not replicate between GCs. GC queries use LDAP 3268 (3269 over SSL); the full domain replica uses 389. [Microsoft Learn: Active Directory Replication Concepts](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/replication/active-directory-replication-concepts)

## Architecture / where the information resides

Replicas live in the GC's `NTDS.dit`. The GC holds writable schema, configuration and its own domain partition, plus read-only partial replicas of other domains. Topology and replica locations reside in `CN=Partitions` and `CN=Sites` of the configuration partition ([[directory-partitions]], [[sites-and-subnets]]). Application partitions are not replicated to GCs, though a GC can separately host one. [Microsoft Learn: Application Directory Partitions](https://learn.microsoft.com/en-us/windows/win32/ad/application-directory-partitions)

## Relevant components

- **Schema**: `attributeSchema` definitions decide PAS membership ([[ad-schema]]).
- **Replication**: KCC connections carry domain and GC partial replicas ([[replication]]).
- **Sites**: clients prefer local DCs; universal group membership caching can substitute for a GC. [Microsoft Learn: Active Directory Replication Concepts](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/replication/active-directory-replication-concepts)
- **Groups**: universal scope depends on the GC ([[group-scope-and-membership]]).

## How it works

A client binds to port 3268 and searches. The GC answers from local partial replicas when the requested attributes are in the PAS; otherwise it supplies a referral to a DC in the object's domain, constructed from `crossRef` records in the configuration partition. A GC search is **source data** for locating an object, not a complete view. Adding a PAS attribute is a schema change on the schema master; the replication impact is version-dependent — Windows 2000 caused full GC synchronization, Windows Server 2003 and later only the PAS change. [Microsoft Learn: [MS-ADOD] Introduction](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adod/9003d65b-05eb-4ba1-a006-dd617476319d)

At logon, universal group membership is expanded using the GC. `memberOf` read from a GC reflects forest-wide universal memberships; from a domain port it reflects that domain's local and global groups. [Microsoft Learn: Directory Data Store (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-2000-server/cc961761(v=technet.10)) This back-link model is from archived documentation and is version-dependent.

## Concrete example

A user in `child.example.com` is looked up from `corp.example.com`: the GC on 3268 returns the object with PAS attributes and the child domain's DN; for any other attribute the caller follows the referral to port 389.

**Figure: GC replicas in a two-domain forest.**
```mermaid
graph LR
  C[Client bind 3268] --> G[GC server in Domain A]
  G --> FA[Full Domain A NC]
  G --> PB[Partial Domain B NC - PAS only]
  G --> SC[Schema + Configuration NCs]
  G --> AP[App partition - full if hosted]
  S[Schema attributeSchema PAS flags] --> PB
  PB --> R[Referral to owning domain]
  R --> DB[DC in Domain B]
```
The GC is a DC with extra replicas: it owns Domain A, holds only PAS attributes for Domain B, and still reads the shared schema and configuration partitions. Schema flags determine what appears in the partial replica; the referral is the runtime result when an attribute is absent.

**Sources:** [Microsoft Learn: Active Directory Replication Concepts](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/replication/active-directory-replication-concepts); [Microsoft Learn: [MS-ADTS] Attributes](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/cf133d47-b358-4add-81d3-15ea1cff9cd9); [Microsoft Learn: Application Directory Partitions](https://learn.microsoft.com/en-us/windows/win32/ad/application-directory-partitions).

## Common misconceptions

- A GC is **not** a full replica of other domains — every object, but only PAS attributes.
- It is **not** a forest-wide writable master; writes to a foreign partition go to that domain.
- A GC is still a DC of its own domain; placement is a topology decision, not naming.

## Defensive / administrative relevance

PAS membership changes what every GC exposes, so it is a schema operation constrained by the schema master ([[fsmo-roles]]). Universal group expansion makes GC availability a logon concern, not only a search concern.

## Verification and investigation

Read rootDSE `isGlobalCatalogReady` and `namingContexts`; query `attributeSchema` for PAS flags. Compare `memberOf` on port 3268 with port 389 before concluding which memberships a principal has. These are per-server **configured**/**observed** facts.

## Tooling

[[powershell-ad]] and [[adsi-edit]] expose schema and role data; any LDAP client can bind to 3268.

## Limitations — What this page does not tell you

This page does not cover Kerberos tickets, Group Policy processing, RODC filtered sets, GC placement planning, offline `NTDS.dit` inspection or attack techniques. Back-link behavior is partly from archived documentation and is version-dependent.

## Related concepts

- [[directory-partitions]]
- [[replication]]
- [[sites-and-subnets]]
- [[ad-schema]]
- [[group-scope-and-membership]]
- [[ldap]]

## References

- Microsoft (robinharwood), *Active Directory Replication Concepts*, 2025-05-12.
- Microsoft, *Including Attributes in the Global Catalog*, 2025-03-12.
- Microsoft OpenSpecs, *[MS-ADTS]: Attributes*, 2026-08-24.
- Microsoft OpenSpecs, *[MS-ADOD]: Introduction*, 2024-10-30.
- Microsoft, *Application Directory Partitions*, n.d.
- Microsoft (archived), *Directory Data Store*, n.d.
