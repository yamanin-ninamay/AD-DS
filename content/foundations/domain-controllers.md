---
title: "Domain Controllers"
section: foundations
slug: domain-controllers
aliases: ["DC", "Domain Controller"]
summary: "A domain controller is a server running AD DS whose DSA, inside Lsass.exe, serves LDAP and replication over the NTDS.dit store on that server."
related:
  - ad-overview
  - directory-partitions
  - replication
  - fsmo-roles
  - global-catalog
  - sites-and-subnets
  - rodc
  - ad-dns-and-dc-locator
refs:
  - title: "How the Data Store Works"
    author: "Microsoft (archived)"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772829(v=ws.10)"
    section: "Data Store Architecture / DSA / DSA GUID and Invocation ID"
    date: "n.d."
  - title: "[MS-ADOD]: Introduction"
    author: "Microsoft OpenSpecs"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adod/9003d65b-05eb-4ba1-a006-dd617476319d"
    section: "Physical servers / directory system agent"
    date: "2024-10-30"
  - title: "[MS-ADTS]: rootDSE Attributes"
    author: "Microsoft OpenSpecs"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/96f7b086-1ca3-4764-9a08-33f8f7a543db"
    section: "dsServiceName / serverName"
    date: "n.d."
  - title: "How the Active Directory Replication Model Works"
    author: "Microsoft (archived)"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772726(v=ws.10)"
    section: "Server Object GUID / Invocation ID"
    date: "n.d."
---

## Overview

A **domain controller (DC)** is a server running Active Directory Domain Services (AD DS) that holds a replica of the directory database and answers client and replication requests. The component that actually provides these interfaces is the **Directory System Agent (DSA)**, the `Ntdsa.dll` component running inside `Lsass.exe` on each DC [Microsoft Learn: How the Data Store Works — DSA (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772829(v=ws.10)) [Microsoft OpenSpecs: MS-ADOD](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adod/9003d65b-05eb-4ba1-a006-dd617476319d). This page describes the DC as the physical host of directory data and the identity of its database instance; replication mechanics are covered in [[replication]].

## Why this exists

Clients must be able to query and modify directory data, and changes made at one DC must reach the others. The DSA provides a stable interface over the underlying database, enforces schema and access control, and implements the replication API. Understanding which identities a DC carries is essential for verification, because replication partners are located by one identifier while the database instance is identified by another.

## Technical definition

Each DC is represented in the directory by a **server object** in the Sites container and a child **NTDS Settings object** of class `nTDSDSA`, which carries the DSA's configuration. Two identifiers must be distinguished [Microsoft Learn: How the Data Store Works — DSA GUID and Invocation ID (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772829(v=ws.10)) [Microsoft Learn: How the AD Replication Model Works (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772726(v=ws.10)):

- **DSA GUID** — the `objectGUID` of the NTDS Settings object. Created at promotion, unchanged by rename or restore, removed only on demotion; used to locate replication partners through a GUID-based DNS CNAME registered by Net Logon.
- **Invocation ID** — the `invocationId` on the `nTDSDSA` object. Identifies the *database instance* and **changes after an authoritative or non-authoritative restore** (and, on Windows Server 2003+, when an application directory partition is added or removed) so replication after restore stays consistent.

`rootDSE` exposes `dsServiceName` (this DC's NTDS Settings DN) and `serverName` (its server object DN), letting a client discover the local DSA representation by LDAP [Microsoft OpenSpecs: MS-ADTS rootDSE](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/96f7b086-1ca3-4764-9a08-33f8f7a543db).

## Architecture / where the information resides

The DSA runs on top of a database layer that presents an object hierarchy over flat ESE tables and an Extensible Storage Engine (`Esent.dll`) that manages tables, indexes and transactions. The physical store is a single `NTDS.dit` file per DC (plus transaction logs), not one file per partition: all naming contexts share its data, link and security-descriptor tables ([[directory-partitions]], [[directory-data-storage]]). The DSA enforces schema and attribute types, reads SIDs from the caller's access token for access control, manages referrals, and implements replication. A DC also still has a local SAM and registry/LSASS state; those are out-of-directory stores, not `NTDS.dit`.

## Diagram

**Figure: Data-store stack on a domain controller.**

```mermaid
flowchart TD
  C["Client / admin tool"] --> I["Interfaces: LDAP, REPL, SAM, MAPI"]
  I --> D["DSA — Ntdsa.dll in Lsass.exe"]
  D --> DB["Database layer — hierarchy over flat tables"]
  DB --> E["ESE — Esent.dll, transactions"]
  E --> N["NTDS.dit — data / link / SD tables + EDB logs"]
  click C "powershell-ad.html" "PowerShell AD tooling"
  click D "domain-controllers.html" "Domain Controllers"
  click N "directory-data-storage.html" "Directory Data Storage"
```

The arrows show the request path from a client interface down to the physical file; the schema cache and token SIDs guide the DSA and the database layer at evaluation time. **Sources:** [Microsoft Learn: How the Data Store Works (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772829(v=ws.10)), [Microsoft OpenSpecs: MS-ADOD](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adod/9003d65b-05eb-4ba1-a006-dd617476319d), [Microsoft OpenSpecs: MS-ADTS rootDSE](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/96f7b086-1ca3-4764-9a08-33f8f7a543db).

## How it works

LDAP queries are served by the DSA from its local replica; originating writes are transacted and logged before being applied, then propagated to replication partners ([[replication]]). A subset of DCs also act as a [[global-catalog]], holding partial replicas of other domains' partitions, and specific DCs hold the [[fsmo-roles]] for single-master operations. A DC's placement in a [[sites-and-subnets|site]] affects which clients prefer it and which replication connections the KCC generates. Net Logon publishes the SRV records clients use to locate a DC in their site through AD-integrated DNS ([[ad-dns-and-dc-locator]]). A [[rodc]] holds a filtered, read-only replica instead of accepting originating writes.

## Concrete example

Two DCs in one domain both hold a writable domain partition. An originating password change on DC1 increments its local USN and is replicated to DC2. If DC2 is later restored non-authoritatively, its invocation ID changes; partners use the new invocation ID so previously replicated changes are not mistaken for already-seen ones.

## Misconceptions

- "There is a primary DC." AD is multimaster for most writes; only the five FSMO roles are single-mastered.
- "Each partition has its own `NTDS.dit`." One file per DC holds all partitions.
- "DSA GUID and invocation ID are the same." The first identifies the server, the second the database instance, and only the second changes on restore.

## Defensive / administrative relevance

Because these identifiers are version-dependent in detail (the archived data-store sources apply to Windows Server 2003–2012), verify the target environment rather than relying on documented paths. `rootDSE` is the authoritative starting point for which NCs a DC actually hosts and its functional levels.

## Limitations — What this page does not tell you

This page does not detail USN stamps and conflict resolution, KCC topology generation, the exact set of FSMO duties, schema attribute definitions, or security-token construction. The deep internals come from archived Microsoft sources; core mechanisms are corroborated by current OpenSpecs, but exact file layout and defaults should be re-verified. It excludes offline database extraction procedures and all attack recipes.

## Related concepts

- [[ad-overview]]
- [[directory-partitions]]
- [[replication]]
- [[fsmo-roles]]
- [[global-catalog]]
- [[sites-and-subnets]]
