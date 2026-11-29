---
title: "AD Database Inspection"
section: tools
slug: ad-database-inspection
aliases: ["NTDS.dit inspection", "Directory Database Tools"]
summary: "How the physical AD database (NTDS.dit) and its logs are inspected online and offline, and what the LDAP-visible directory view adds on top of the ESE store."
evidence: source
related:
  - directory-data-storage
  - ad-database-concepts
  - ldap
  - ldap-operations
  - domain-controllers
  - replication
  - adsi-edit
  - evidence-source-map
refs:
  - title: "How the Data Store Works"
    author: "Microsoft (archived)"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772829(v=ws.10)"
    section: "Data Store Architecture; DSA; Database Layer; ESE; Physical Structure"
    date: "n.d."
  - title: "Ntdsutil"
    author: "Microsoft (archived)"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/cc753343(v=ws.11)"
    section: "Syntax; Commands"
    date: "n.d."
  - title: "Dsamain"
    author: "Microsoft (archived)"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/cc772168(v=ws.11)"
    section: "Syntax; Parameters; Remarks"
    date: "n.d."
  - title: "Determine the database size and location online"
    author: "Microsoft (archived)"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-r2-and-2008/cc794802(v=ws.10)"
    section: "Procedure; Important"
    date: "2012-07-02"
  - title: "Active Directory Forest Recovery — Determine how to recover the forest"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/forest-recovery-guide/ad-forest-recovery-determine-how-to-recover"
    section: "Determine the last known good backup"
    date: "n.d."
  - title: "Offline defragmentation of Active Directory database"
    author: "Microsoft Support"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/ad-database-offline-defragmentation"
    section: "Summary; Perform offline defragmentation"
    date: "n.d."
  - title: "snapshot"
    author: "Microsoft (archived)"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/cc731620(v=ws.11)"
    section: "Syntax; Parameters; Remarks"
    date: "n.d."
---

## Overview

[[directory-data-storage]] is the canonical page for the AD data store; this page covers the *tools* used to inspect it. Physically, AD DS stores the directory in a single ESE database file, `NTDS.dit`, on each domain controller. The Directory System Agent (`Ntdsa.dll`, running inside `Lsass.exe`) presents an object hierarchy over flat ESE tables, and the Extensible Storage Engine (`Esent.dll`) manages tables, indexes and transactional writes. The LDAP-visible [[ad-objects|DIT]] is therefore a **logical view** produced by the database layer; distinguished names are derived from a stored RDN plus parent references, not kept as a stored string per object. [Microsoft Learn: How the Data Store Works](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772829(v=ws.10))

## Tool profile

| Aspect | Detail |
|---|---|
| What it does | Shows database location, size, integrity and file layout online; exposes a snapshot or backup as an LDAP server offline. |
| Subsystem | ESE storage engine and DSA; Volume Shadow Copy Service; LDAP for the exposed snapshot view. |
| Data accessed | `NTDS.dit` data, link and security-descriptor tables; `EDB.LOG`, `EDB.CHK` and reserved logs; VSS snapshots and backups. |
| Displays | File paths and sizes, instance state, snapshot lists, semantic-analysis results, and directory objects from a mounted snapshot. |
| Does not display | Live token evaluation, effective permissions, current replication state, GPO settings, or a guaranteed current directory view. |
| Output type | **Raw source data** and file metadata; a mounted snapshot adds a **point-in-time filtered** LDAP view. |
| Limitations | Archived procedures for deep internals; DSRM or stopped AD DS for maintenance; permissions still enforced on snapshots. |

## Online inspection

With AD DS running normally, the default database and log location is `%SystemRoot%\NTDS`; a distribution copy exists at `%SystemRoot%\System32\Ntds.dit` for use during promotion. A documented online procedure changes to that directory and lists its contents to read file sizes in bytes; with garbage-collection logging enabled, Event ID 1646 in the Directory Service log also reports database size. Membership in Domain Admins or equivalent is the minimum for that procedure. [Microsoft Learn: How the Data Store Works](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772829(v=ws.10)) [Microsoft Learn: Determine the database size and location online](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-r2-and-2008/cc794802(v=ws.10))

`ntdsutil` provides management facilities for AD DS and AD LDS: database maintenance, operations-master control, metadata cleanup and more, from an elevated command prompt. Relevant commands include `files` (database path and size information, and offline compaction), `semantic database analysis` (integrity verification with respect to AD semantics), `snapshot` (create, list, mount and unmount volume shadow copies), `ifm` and `group membership evaluation`. [Microsoft Learn: Ntdsutil](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/cc753343(v=ws.11))

## Offline and snapshot inspection

The `snapshot` subcommand of `ntdsutil` creates VSS shadow copies of the volumes holding the database and logs; `dsamain` then exposes a snapshot or backup as an LDAP server. The database must be in a consistent state, meaning ESE logs have been replayed. `dsamain` uses `/dbpath` for the database file and a chosen `/ldapPort` (with optional SSL and global-catalog ports), and a port already used by the local DC must be avoided. All permissions applying to the data are still enforced, and by default only Domain Admins and Enterprise Admins may view it. [Microsoft Learn: Dsamain](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/cc772168(v=ws.11)) [Microsoft Learn: snapshot](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/cc731620(v=ws.11))

This avoids restarting a DC in Directory Services Restore Mode. Forest-recovery guidance pairs `dsamain` with an LDAP tool such as LDP or ADUC to compare backups and identify the last known good state. Online defragmentation runs periodically but does not shrink the file; offline compaction creates a new database and rebuilds indexes, requiring AD DS to be stopped or the DC in DSRM. [Microsoft Learn: Active Directory Forest Recovery](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/forest-recovery-guide/ad-forest-recovery-determine-how-to-recover) [Microsoft Learn: Offline defragmentation of Active Directory database](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/ad-database-offline-defragmentation)

## What this does not tell you

Database inspection reports the physical store and, via a mounted snapshot, a directory view at the snapshot's point in time. It does not evaluate a [[permission-evaluation|token against a DACL]], report effective permissions, or show which privileges are enabled in a live session. It does not report current replication health — that is the role of `repadmin` — and it does not reveal whether a setting reached a client through Group Policy. A snapshot view is not the live directory: changes after the shadow copy are absent. [Microsoft Learn: Dsamain](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/cc772168(v=ws.11))

## Limitations

The most detailed descriptions of the ESE/`NTDS.dit` architecture are archived, with "Applies To" ranges in the Windows 2000–2012 era; the core model is architectural, but exact paths, defaults and file details should be verified on the target OS. Snapshots and backups contain sensitive data and should be protected like domain controller backups. This page deliberately does not document procedures for extracting or manipulating database contents outside supported tooling. [Microsoft Learn: How the Data Store Works](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772829(v=ws.10)) [Microsoft Learn: snapshot](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/cc731620(v=ws.11))

## Related concepts

- [[directory-data-storage]] — canonical data-store page.
- [[ad-database-concepts]] — tables and records in the store.
- [[ldap]] / [[ldap-operations]] — the logical query interface.
- [[domain-controllers]] — where the database runs.
- [[replication]] — how changes reach other DCs.
- [[adsi-edit]] — a low-level LDAP view of objects.
- [[evidence-source-map]] — where this evidence fits.
