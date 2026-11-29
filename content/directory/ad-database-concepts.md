---
title: "AD Database Concepts"
section: directory
slug: ad-database-concepts
aliases: ["Database Table", "Data Store", "Database Record"]
summary: "Inside NTDS.dit, AD DS stores objects as records in flat tables with linked and security-descriptor tables, and tracks each value with local and originating USNs plus per-attribute replication metadata."
evidence: source
related:
  - directory-data-storage
  - replication
  - ad-objects
  - attributes
  - ad-database-inspection
  - global-catalog
refs:
  - title: "How the Data Store Works"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772829(v=ws.10)"
    section: "Database Layer; flat ISAM tables; object identification (archived)"
    date: "n.d."
  - title: "How the Active Directory Replication Model Works"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772726(v=ws.10)"
    section: "USNs; stamps; up-to-dateness vector; high-watermark; conflict resolution (archived)"
    date: "n.d."
  - title: "Polling for Changes Using USNChanged"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/ad/polling-for-changes-using-usnchanged"
    section: "uSNChanged is non-replicated; highestCommittedUSN bounds polling"
    date: "2018-05-31"
  - title: "[MS-ADTS]: Attributes"
    author: "Microsoft OpenSpecs"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/cf133d47-b358-4add-81d3-15ea1cff9cd9"
    section: "linkID; systemFlags; searchFlags; isMemberOfPartialAttributeSet"
    date: "2026-08-24"
  - title: "ms-DS-Repl-Attribute-Meta-Data attribute"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/adschema/a-msds-replattributemetadata"
    section: "Constructed attribute exposing per-attribute replication metadata"
    date: "n.d."
  - title: "[MS-ADA3]: Attribute whenChanged"
    author: "Microsoft OpenSpecs"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-ada3/8c8015ca-3971-4096-971f-c791a3d2f85c"
    section: "whenChanged is not replicated but is in the partial attribute set"
    date: "n.d."
---

## Overview

This page describes the **logical data model inside** the store introduced in [[directory-data-storage]]: how entries, links and change history are represented, rather than the file, engine or logs. Active Directory Domain Services (AD DS) presents a hierarchical [[ad-objects|object]] view through LDAP, but the database layer implements that view over flat tables [Microsoft Learn: How the Data Store Works (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772829(v=ws.10)).

## Tables and records

The documented `NTDS.dit` schema has three internal tables: a **data table**, a **link table** and a **security descriptor table** [Microsoft Learn: How the Data Store Works (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772829(v=ws.10)). One data-table record holds an object's attribute values; the link table holds linked-attribute values; the SD table holds descriptors referenced by objects. A [[distinguished-names|DN]] is **not** stored as a full string per object: the DSA derives it from the stored RDN and parent reference, which is why `distinguishedName` and `name` behave like constructed attributes and a rename does not require rewriting a path in every descendant [Microsoft OpenSpecs: MS-ADTS objectClass/RDN/DN](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/85397795-f089-4807-89be-24822570bc2c).

Linked attributes use `linkID` in the schema: even values are forward links and odd values are back links. Only forward links such as `member` can be modified; a back link such as `memberOf` is computed on request, and its apparent value can differ between a domain-port and a [[global-catalog|Global Catalog]] bind [Microsoft OpenSpecs: MS-ADTS Attributes](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/cf133d47-b358-4add-81d3-15ea1cff9cd9).

## USNs and change metadata

AD DS replication is state-based and attribute-granular: it uses **update sequence numbers (USNs)** rather than wall-clock time to decide what changed. Each DC maintains a local USN exposed as `highestCommittedUSN` in rootDSE, incremented by each committed transaction [Microsoft Learn: How the Active Directory Replication Model Works (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772726(v=ws.10)).

| Concept | Scope | Meaning |
|---|---|---|
| `uSNCreated` | local to a DC | USN assigned when the object was created |
| `uSNChanged` | local, **not replicated** | highest local USN of a change to the object |
| `whenCreated` | replicated, in the GC | creation timestamp consistent forest-wide |
| `whenChanged` | **not replicated**, in the PAS | per-DC modification timestamp |
| Originating USN + stamp | replicated with the value | version, originating time and originating DC `invocationId` |
| Up-to-dateness vector / high-watermark | per partner | filters changes already received |

`uSNChanged` is non-replicated, so polling must stay bound to the same DC; a "largest `uSNChanged`" query on one DC is not a forest-wide ordering [Microsoft Learn: Polling for Changes Using USNChanged](https://learn.microsoft.com/en-us/windows/win32/ad/polling-for-changes-using-usnchanged). Conversely, `whenChanged` is not replicated even though it belongs to the partial attribute set, so it must not be treated as a forest-wide last-change time [Microsoft OpenSpecs: MS-ADA3 whenChanged](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-ada3/8c8015ca-3971-4096-971f-c791a3d2f85c). Conflict resolution orders by version, then originating time, then originating DC, so clock skew cannot prevent a newer value from winning [Microsoft Learn: How the Active Directory Replication Model Works (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772726(v=ws.10)).

The constructed attribute `msDS-ReplAttributeMetaData` exposes per-attribute last-writer metadata and must be explicitly requested; it is the practical way to see which DC wrote a value and when [Microsoft Learn: ms-DS-Repl-Attribute-Meta-Data](https://learn.microsoft.com/en-us/windows/win32/adschema/a-msds-replattributemetadata).

## How to verify

Read `uSNCreated`, `uSNChanged`, `whenCreated` and `whenChanged` with [[powershell-ad]] or [[adsi-edit]], then obtain per-attribute metadata through [[microsoft-diagnostic-tools|Get-ADReplicationAttributeMetadata]]; compare across more than one DC before asserting a forest-wide fact. See [[replication]] for the transport that carries these values and [[ad-database-inspection]] for the tooling layer.

## Common misconceptions

- **"There is a stored DN string per object."** It is derived from RDN plus parent reference.
- **"`whenChanged` is the forest-wide last-change time."** It is per-DC and non-replicated.

## Limitations — What this page does not tell you

This page does **not** describe the physical file, ESE engine or transaction logs ([[directory-data-storage]]); the replication topology and KCC ([[replication]]); the access-check algorithm ([[permission-evaluation]]); or offline database forensics. It presents the architectural model from archived Microsoft documentation; exact table details, size limits and defaults should be verified on the target OS.

## Related concepts

- [[directory-data-storage]] — the physical NTDS.dit/ESE store
- [[replication]] — how USNs and stamps drive synchronization
- [[ad-objects]] — the logical view built over these records
- [[attributes]] — definitions, syntax and linkID
- [[ad-database-inspection]] — tools for reading the store
- [[global-catalog]] — partial replicas and back-link differences
