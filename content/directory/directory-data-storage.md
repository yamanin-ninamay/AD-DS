---
title: "Directory Data Storage"
section: directory
slug: directory-data-storage
aliases: ["NTDS.dit", "Extensible Storage Engine", "ESE", "Directory Database"]
summary: "The AD DS data store is one ESE-managed NTDS.dit database per domain controller, fronted by the DSA and a database layer, with transaction logs providing durable and recoverable writes."
evidence: source
related:
  - ad-database-concepts
  - directory-partitions
  - replication
  - ad-database-inspection
  - ad-objects
  - sysvol
refs:
  - title: "How the Data Store Works"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772829(v=ws.10)"
    section: "Data Store Architecture; DSA; Database Layer; ESE; Physical Structure (archived)"
    date: "n.d."
  - title: "Directory Data Store"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-2000-server/cc961761(v=technet.10)"
    section: "Two Ntds.dit locations; database write operations; attribute indexing (archived)"
    date: "2012-07-18"
  - title: "[MS-ADOD]: Introduction"
    author: "Microsoft OpenSpecs"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adod/9003d65b-05eb-4ba1-a006-dd617476319d"
    section: "Active Directory system; physical servers; directory replication"
    date: "2024-10-30"
  - title: "Active Directory Domain Services overview"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/virtual-dc/active-directory-domain-services-overview"
    section: "Overview of the directory, schema, global catalog and replication"
    date: "n.d."
  - title: "Determine the Database Size and Location Online"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-R2-and-2008/cc794802(v=ws.10)"
    section: "Online determination of database size and location (archived)"
    date: "n.d."
  - title: "Credentials Processes in Windows Authentication"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication"
    section: "LSA, SAM, registry and LSASS as separate stores"
    date: "2025-06-30"
---

## Overview

Active Directory Domain Services (AD DS) stores its directory data in a single physical database file, **`NTDS.dit`**, on each domain controller (DC). The file is managed by the **Extensible Storage Engine (ESE, `Esent.dll`)**, a transactional ISAM engine, and is accessed through a directory system agent rather than by clients opening the file directly [Microsoft Learn: How the Data Store Works (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772829(v=ws.10)) [Microsoft OpenSpecs: MS-ADOD Introduction](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adod/9003d65b-05eb-4ba1-a006-dd617476319d). This page establishes *where and how the store is physically realized*. The logical contents — tables, records, linked values and change metadata — are the subject of [[ad-database-concepts]].

## Why this exists

A directory must survive crashes, accept concurrent writes from many clients, and replicate changes to peer DCs. ESE supplies transactions, logging, recovery, indexing and large-database support; the DSA supplies directory semantics, schema enforcement and access control. The database layer between them presents an object hierarchy to callers while hiding the flat table layout [Microsoft Learn: How the Data Store Works (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772829(v=ws.10)).

## Architecture: the storage stack

Client access arrives through interfaces — LDAP, replication RPC, MAPI and SAM. The **DSA** is the `Ntdsa.dll` component running inside `Lsass.exe`; it validates requests, enforces schema and access control using SIDs from the caller's token, manages referrals and implements the replication API. Below it, the **database layer** maps LDAP entries onto flat tables and maintains the schema cache used to guide that mapping. ESE then manages the tables, indexes, transactions and recovery. The physical store is the `NTDS.dit` file plus its transaction logs: `EDB.LOG`, the checkpoint `EDB.CHK` and reserved `RES1.LOG`/`RES2.LOG` files [Microsoft Learn: How the Data Store Works (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772829(v=ws.10)).

**Figure: The per-DC data store stack.**

```mermaid
flowchart TD
    C["LDAP / REPL / MAPI / SAM client"] --> DSA["DSA: Ntdsa.dll in Lsass.exe"]
    DSA --> DBL["Database layer: DIT over flat tables"]
    SCHEMA["Schema cache guides mapping"] --> DBL
    TOKEN["Access control uses token SIDs"] --> DSA
    DBL --> ESE["ESE: Esent.dll"]
    ESE --> DIT["NTDS.dit: one file per DC"]
    ESE --> LOG["EDB.LOG / EDB.CHK / RES logs"]
    PART["All naming contexts share the store"] --> DIT
    SRV["rootDSE dsServiceName -> nTDSDSA"] --> DSA
```

The figure separates request interfaces, the DSA and database layer, and the physical file and logs. Note the two annotations: all naming contexts on a DC share the one file, and the DC's DSA is represented in the directory by an `nTDSDSA` object discoverable through rootDSE. Internal pages for these layers are [[ad-objects]], [[directory-partitions]] and [[security-tokens]].

**Sources:** [Microsoft Learn: How the Data Store Works (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772829(v=ws.10)); [Microsoft Learn: Directory Data Store (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-2000-server/cc961761(v=technet.10)); [Microsoft OpenSpecs: MS-ADOD Introduction](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adod/9003d65b-05eb-4ba1-a006-dd617476319d).

## Where the file lives

The documented live database path is `%SystemRoot%\NTDS\Ntds.dit`, configurable at promotion; a second copy at `%SystemRoot%\System32\Ntds.dit` is a distribution copy used only during promotion [Microsoft Learn: Directory Data Store (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-2000-server/cc961761(v=technet.10)). There is **one `NTDS.dit` per DC, not one per partition** — the domain, schema and configuration naming contexts all reside in the same tables of that file; application partitions do not create additional files [Microsoft Learn: How the Data Store Works (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772829(v=ws.10)).

The store is also distinct from other local stores on the same machine. Domain accounts and their credential attributes are in `NTDS.dit`, whereas local SAM accounts, cached logon credentials, LSA secrets and runtime LSASS credential material are separate [Microsoft Learn: Credentials Processes in Windows Authentication](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication). Group Policy's settings files live in [[sysvol]], not in this database.

## How writes are made durable

Originating updates — Add, Modify, Move and Delete — are atomic transactions on the receiving DC. Each is logged synchronously before being applied; a checkpoint advances as changes are flushed, and circular logging removes unneeded logs [Microsoft Learn: Directory Data Store (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-2000-server/cc961761(v=technet.10)). ESE supports multivalued and sparse attributes and offers online backup and crash recovery [Microsoft Learn: How the Data Store Works (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772829(v=ws.10)). Attribute indexing (e.g. `cn`, `userPrincipalName`) is controlled by schema `searchFlags` and applied by the DSA.

## Concrete example

An administrator modifies an attribute through [[ldap]] on DC1. The DSA checks the caller's token against the object's `nTSecurityDescriptor` before the database layer writes the value; ESE logs the transaction and flushes it to `NTDS.dit`. Propagation to other DCs is replication ([[replication]]), not a write to a second file.

## Common misconceptions

- **"One database per naming context."** Partitions are replication and naming scopes; the physical store is a single file per DC.
- **"`System32\Ntds.dit` is the live database."** It is the promotion distribution copy; the live file is under `%SystemRoot%\NTDS` [Microsoft Learn: Directory Data Store (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-2000-server/cc961761(v=technet.10)).
- **"Clients read NTDS.dit directly."** All normal access goes through the DSA over LDAP or replication protocols.

## Defensive / administrative relevance

Verification should stay online: determine the database size and location on the running DC, and use rootDSE's `dsServiceName`/`serverName` to identify the DC's own `nTDSDSA` representation [Microsoft Learn: Determine the Database Size and Location Online (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-R2-and-2008/cc794802(v=ws.10)). Distinguish the **DSA GUID** (the `objectGUID` of the NTDS Settings object, stable across rename and restore) from the **invocation ID** (identifies the database instance and changes after a restore) [Microsoft Learn: How the Data Store Works (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772829(v=ws.10)). See [[ad-database-inspection]] and [[microsoft-diagnostic-tools]] for tool-level detail.

**Version-dependent behavior:** the most detailed Microsoft descriptions of the file layout are archived Windows 2000/2003-era documents applying roughly through Windows Server 2012. The architectural model — single `NTDS.dit`, ESE, DSA/database-layer separation, data/link/SD tables — is presented as general, but exact paths, log details and defaults must be verified on the target OS.

## Limitations — What this page does not tell you

This page does **not** document the internal table schema, record layout, linked-value storage or USN/change metadata — those are [[ad-database-concepts]]. It does not explain replication topology or conflict resolution ([[replication]]), offline extraction or forensic manipulation of `NTDS.dit`, Group Policy storage ([[sysvol]], [[gpc]], [[gpt]]), or cloud identity stores ([[ad-ds-and-entra-id]]). It provides no procedures for altering the database directly, which is unsupported.

## Related concepts

- [[ad-database-concepts]] — tables, records, USNs and replication metadata
- [[directory-partitions]] — naming contexts that share the store
- [[replication]] — how changes move between DCs
- [[ad-database-inspection]] — tools for inspecting the store
- [[ad-objects]] — the logical view the database layer presents
- [[sysvol]] — the filesystem store that is not part of NTDS.dit
