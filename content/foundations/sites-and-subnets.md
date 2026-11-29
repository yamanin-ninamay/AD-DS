---
title: "Sites and Subnets"
section: foundations
slug: sites-and-subnets
aliases: ["AD Site", "Site"]
summary: "Sites are a physical/topological AD model — subnets mapped to locations — used for client DC locality and replication optimization, independent of the domain namespace."
related:
  - replication
  - domain-controllers
  - directory-partitions
  - global-catalog
  - sysvol
  - rodc
  - ad-dns-and-dc-locator
refs:
  - title: "Active Directory Replication Concepts"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/replication/active-directory-replication-concepts"
    section: "Site / Subnet / Site link / Bridgehead / UGMC"
    date: "2025-09-23"
  - title: "Active Directory Architecture (Windows 2000)"
    author: "Microsoft (archived)"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-2000-server/bb727030(v=technet.10)"
    section: "Sites: Service Clients and Replicate Data"
    date: "n.d."
  - title: "[MS-ADOD]: Introduction"
    author: "Microsoft OpenSpecs"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adod/9003d65b-05eb-4ba1-a006-dd617476319d"
    section: "KCC / Directory Replication"
    date: "2024-10-30"
  - title: "How the Data Store Works"
    author: "Microsoft (archived)"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772829(v=ws.10)"
    section: "Configuration directory partition contents"
    date: "n.d."
---

## Overview

A **site** is an AD object representing one or more TCP/IP subnets with highly reliable, fast connectivity. It maps clients and domain controllers (DCs) to physical network locations. Sites are independent of domains: one site can host DCs from multiple domains, and one domain can span multiple sites [Microsoft Learn: AD Replication Concepts](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/replication/active-directory-replication-concepts) [Microsoft Learn: Active Directory Architecture (Windows 2000, archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-2000-server/bb727030(v=technet.10)). This page describes the physical/topological model and where it is stored; the namespace model is in [[forests-domains-trees]].

## Why this exists

Sites serve two distinct purposes. For **client service**, they let a client find a DC in its own (fast) location rather than across a slow link. For **replication**, they let the KCC build an efficient topology that compresses traffic within a well-connected site and schedules it across slower intersite links. Confusing this physical model with the logical domain model leads to incorrect assumptions about policy scope and authentication boundaries.

## Technical definition

A **subnet** object maps IP network addresses to a site. A **site link** is an AD object representing a logical path with a uniform cost and transport, used by the KCC to build intersite replication connections — it is not necessarily the physical packet path, so redundant links are not required for efficiency. By default all site links are transitive ("bridged"); site link bridges express explicit transitivity when automatic bridging is disabled. A **bridgehead server** is a DC selected to carry intersite replication for a given directory partition.

**Version-dependent behavior:** the bridgehead selection model changed in Windows Server 2008, when all DCs in a site hosting the same partition became candidates and the KCC began randomly distributing connections among them (by default only when connections are first created). SMTP intersite replication is deprecated and not recommended; RODCs introduced unidirectional replication and KCC load balancing enabled by default [Microsoft Learn: AD Replication Concepts](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/replication/active-directory-replication-concepts). An [[rodc]] placed in a site pulls a filtered replica from a writable DC rather than accepting originating writes.

## Architecture / where the information resides

Site, subnet, `siteLink`, server and `nTDSDSA` (NTDS Settings) objects, plus the KCC-generated connection objects, live in the **configuration naming partition** under `CN=Sites,CN=Configuration,<forestroot>` and replicate forest-wide [Microsoft Learn: How the Data Store Works (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772829(v=ws.10)). The KCC reads this topology and creates one-way inbound connection objects under each server's NTDS Settings object; `repsTo` on a source lists same-site servers that pull from it [Microsoft OpenSpecs: MS-ADOD](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adod/9003d65b-05eb-4ba1-a006-dd617476319d). The configuration NC is the single source of truth for topology — see [[directory-partitions]].

| Logical structure | Physical/topological structure |
|-------------------|-------------------------------|
| Forest, domain, tree, OU | Site, subnet, site link, bridgehead |
| Defines identity, policy, replication *scope* | Defines client locality and replication *paths* |
| Stored in schema/configuration/domain NCs | Stored in configuration NC (`CN=Sites`) |
| Domain can span multiple sites | Site can host DCs from multiple domains |

## How it works

Intrasite, writable DCs are arranged in a bidirectional ring with shortcuts in large sites; intersite, the topology is a layering of spanning trees computed over site links, costs, schedules and bridgeheads ([[replication]]). Clients use site membership to prefer a local DC, and sites without a local [[global-catalog]] can use universal group membership caching as a substitute. The site-aware DNS SRV records clients use for that discovery are registered by Net Logon ([[ad-dns-and-dc-locator]]). [[sysvol]] historically reused AD intrasite connections and schedules for FRS replication.

## Concrete example

Two sites, `Site-A` and `Site-B`, are joined by a site link with a cost. A client whose IP maps to `Site-A` authenticates against a DC in `Site-A`. The KCC chooses a bridgehead in each site to replicate domain and configuration partitions across the link on the link's schedule; no direct link between every pair of DCs is needed.

## Misconceptions

- "A site is a domain or a security boundary." It is neither; it is a physical location concept.
- "A site link is the physical network path." It is a logical path with cost and schedule; physical redundancy is handled by networking.
- "Every site must contain a GC." Universal group membership caching can substitute.

## Defensive / administrative relevance

Verify subnet-to-site coverage and site-link costs in the configuration NC rather than assuming them; mis-mapped subnets can send clients across slow links. Site design interacts with DC placement and GC/UGMC decisions, all of which are environment-specific.

## Limitations — What this page does not tell you

This page does not explain USN-based change tracking, stamp/conflict resolution, KCC algorithms in full, FSMO duties, or SYSVOL migration state. The archived architectural source applies to Windows 2003-era systems; current behavior and defaults should be verified on the target OS. It states topology concepts, not the actual sites of any environment, and contains no attack procedures.

## Related concepts

- [[replication]]
- [[domain-controllers]]
- [[directory-partitions]]
- [[global-catalog]]
- [[sysvol]]
