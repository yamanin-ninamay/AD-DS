---
title: "Active Directory Overview"
section: foundations
slug: ad-overview
aliases: ["AD", "AD DS", "Directory Service"]
summary: "The hub of the knowledge base: AD DS is both a directory service and a replicated database whose data spans directory, filesystem and local stores, understood through a seven-layer model."
related:
  - forests-domains-trees
  - directory-partitions
  - domain-controllers
  - replication
  - global-catalog
  - source-vs-result
  - ad-dns-and-dc-locator
  - rodc
refs:
  - title: "Active Directory Domain Services overview"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/virtual-dc/active-directory-domain-services-overview"
    section: "Overview / Features"
    date: "n.d."
  - title: "[MS-ADOD]: Introduction"
    author: "Microsoft OpenSpecs"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adod/9003d65b-05eb-4ba1-a006-dd617476319d"
    section: "Introduction — Active Directory system"
    date: "2024-10-30"
  - title: "Understanding the Active Directory Logical Model"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/understanding-the-active-directory-logical-model"
    section: "Forest / Domain / Organizational units"
    date: "2025-09-23"
  - title: "Naming Contexts and Directory Partitions"
    author: "Microsoft (Win32 docs)"
    url: "https://learn.microsoft.com/en-us/windows/win32/ad/naming-contexts-and-partitions"
    section: "Schema / Configuration / Domain / Application partitions"
    date: "2025-03-12"
  - title: "Credentials Processes in Windows Authentication"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication"
    section: "LSA / SAM / registry, cached credentials, LSA secrets"
    date: "2026-02-16"
---

## Overview

Active Directory Domain Services (AD DS) is simultaneously a **directory service** and a **distributed database**. As a directory service it stores and organizes network objects in a centralized, hierarchical, LDAP-queryable data store; as a distributed database it divides that store into partial replicas hosted on multiple domain controllers (DCs), so a client receives a consistent view regardless of which DC it contacts [Microsoft Learn: AD DS overview](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/virtual-dc/active-directory-domain-services-overview) [Microsoft OpenSpecs: MS-ADOD introduction](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adod/9003d65b-05eb-4ba1-a006-dd617476319d). This page is the entry point for the knowledge base. It fixes the vocabulary used throughout, presents the layered model that every other page reinforces, and routes the reader to the ten domains where each mechanism is explained in full.

## Why this exists

Difficult AD questions rarely have a single location. "Who can reset this password?" can involve an access control list (ACL) stored in the directory, a user right in local security policy, a setting split between AD and the SYSVOL filesystem, and a modeled relationship in a graph tool. Treating all of these as "AD permissions" produces confident but wrong answers. The editorial thesis of this site is that to understand an environment you must separate: **where a datum physically lives**, **which component applies or enforces it**, **which component evaluates it**, **what the effective or observed result is**, **which tool can reveal each layer**, and **what each evidence source cannot tell you**. The layered model below is a lens for asking those six questions in order, not a claim that every datum traverses every layer.

## Technical definition

A **forest** is the security boundary: one or more domains sharing a single schema, configuration container, global catalog, and automatic two-way transitive trusts [Microsoft Learn: Understanding the AD Logical Model](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/understanding-the-active-directory-logical-model). A **domain** is a partition of the forest that provides identity, authentication, policy administration, and an independent replication unit whose DCs hold a writable replica of that domain [Microsoft Learn: Appendix A — AD DS terms](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/appendix-a--reviewing-key-ad-ds-terms). A **tree** is a set of domains with contiguous DNS names — a naming and trust relationship, not a separate store. **Organizational units (OUs)** are containers inside a domain used to delegate administration and link Group Policy Objects (GPOs). **Sites** are physical network locations that map subnets to DCs for service locality and replication efficiency, and are independent of the logical namespace [Microsoft Learn: AD Replication Concepts](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/replication/active-directory-replication-concepts).

Two categories of data must never be conflated. **Directory data** lives in the `NTDS.dit` Extensible Storage Engine (ESE) database on each DC, logically divided into naming contexts (partitions). The schema and configuration partitions replicate to every DC in the forest; each domain partition replicates to every DC of that domain [Microsoft Learn: Naming Contexts and Directory Partitions](https://learn.microsoft.com/en-us/windows/win32/ad/naming-contexts-and-partitions). **Out-of-directory data** — local SAM accounts, registry hives holding local security policy and cached credentials, LSASS memory, and SYSVOL files — resides outside `NTDS.dit` and is governed by different mechanisms [Microsoft Learn: Credentials Processes in Windows Authentication](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication).

## Account types at a glance

AD DS does not have one kind of "account". The identity used by a person, a machine, a service and the operating system itself are different principal types, and only security-enabled principals can hold rights in an ACL.

| Principal type | Where it lives | Canonical page |
|---|---|---|
| User account | Domain `user` object in AD DS (`userPrincipalName`, `sAMAccountName`) | [[users]] |
| Computer / machine account | Domain `computer` object; holds its own password and SPNs | [[computers]] |
| Group | Group object; only security groups appear in DACLs | [[groups]], [[group-scope-and-membership]] and [[builtin-privileged-groups]] |
| Traditional service account | A domain user object reused as a service identity | [[service-accounts]] |
| sMSA / gMSA / dMSA | Managed-service-account objects in AD DS with system-managed secrets | [[managed-service-accounts]] |
| Virtual account | Local `NT SERVICE\<name>` identity; authenticates on the network as the computer account | [[service-accounts]] |
| Local account | Local SAM database, outside AD DS | [[windows-security-architecture]] |
| Special identity | Assigned by Windows at logon (Everyone, Authenticated Users, Interactive, Service, …), not stored as membership | [[security-principals]] |

The service-account families and their Windows version boundaries are compared in detail on [[service-accounts]]; the SID-based authorization model shared by all of them is on [[sids]] and [[security-principals]].

## The ten knowledge domains

Each mechanism has exactly one canonical home; other sections cross-link rather than duplicate it.

| # | Domain | Canonical starting page | Canonical authority |
|---|--------|--------------------------|---------------------|
| 1 | Foundations | [[forests-domains-trees]] | Forest/domain/OU/site/DC/partition/GC/FSMO/schema/replication/SYSVOL |
| 2 | Directory Data and Objects | [[ad-objects]] | Objects, attributes, classes, DNs, LDAP, principals, `NTDS.dit` model |
| 3 | Windows Security Architecture | [[windows-security-architecture]] | Tokens, SIDs, logon sessions, LSASS, user rights, security policy, auditing |
| 4 | ACLs and Permissions | [[acl-fundamentals]] | ACL/ACE/SD, DACL/SACL, masks, GUIDs, inheritance, effective access, [[ad-acls]] |
| 5 | Group Policy | [[gp-fundamentals]] | GPC/GPT, links/scope/filtering, LSDOU, processing, CSEs, RSoP |
| 6 | Authentication and Identity | [[authentication-fundamentals]] | Kerberos, NTLM, SPNs, delegation, trusts, service accounts |
| 7 | Permissions, Configuration and Evaluation | [[source-vs-result]] | Where things exist, precedence, effective state, conflicts, verification |
| 8 | BloodHound and AD Visibility | [[bh-architecture]] | Collectors, data categories, provenance, graph model, [[data-limitations]] |
| 9 | Defensive Auditing and Verification | [[evidence-and-verification]] | Evidence-source map, per-domain audits, baselines, reliability |
| 10 | Tools and Evidence Sources | [[powershell-ad]] | Per-tool subsystem, data accessed, displayed/hidden, raw vs calculated |

The foundations domain also covers how clients find a DC through AD-integrated DNS ([[ad-dns-and-dc-locator]]), how a [[rodc]] holds a filtered replica, and how [[functional-levels]] gate available features.

## The seven-layer model

**Figure: Seven-layer context used across the knowledge base.**

```mermaid
flowchart TD
  L1["L1 Storage / Source<br/>NTDS.dit, SYSVOL, registry, SAM"] --> L2
  L2["L2 Transport / Replication<br/>AD replication, DFSR/FRS, LDAP"] --> L3
  L3["L3 Scope / Selection<br/>GPO links, group scope, filters"] --> L4
  L4["L4 Application / Enforcement<br/>CSEs, LSA, ACL checks"] --> L5
  L5["L5 Evaluation<br/>access check, LSDOU, token"] --> L6
  L6["L6 Effective / Observed<br/>gpresult, whoami, event logs"] --> L7
  L7["L7 Evidence / Tool View<br/>ADUC, GPMC, SharpHound, BloodHound"]
  click L1 "directory-data-storage.html" "Directory data storage"
  click L2 "replication.html" "Replication"
  click L3 "gpo-scope.html" "GPO Scope"
  click L4 "client-side-extensions.html" "Client-side extensions"
  click L5 "permission-evaluation.html" "Permission Evaluation"
  click L6 "effective-state.html" "Effective State"
  click L7 "source-vs-result.html" "Source versus Result"
```

The arrows show the usual direction of reasoning from stored data toward a tool's representation; they are not a pipeline that every fact must traverse. L1 is **source data** (the datum as stored). L2–L5 are transport, selection, enforcement and evaluation — the mechanisms that turn a configured value into a decision. L6 is the **effective** or **observed** state on a specific system. L7 is a tool's partial view, which may be **collected**, **derived** or **modeled**. Reading bottom-up is the disciplined way to verify a claim: start from what a tool shows, work back to the source, and identify which layer could have transformed it. Each node links to its canonical page.

**Sources:** [Microsoft Learn: Understanding the AD Logical Model](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/understanding-the-active-directory-logical-model), [Microsoft Learn: Naming Contexts and Directory Partitions](https://learn.microsoft.com/en-us/windows/win32/ad/naming-contexts-and-partitions), [Microsoft Learn: Group Policy overview](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-overview), [Microsoft Learn: Credentials Processes in Windows Authentication](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication).

## Relationships with other components

The logical and physical views intersect at specific points. OUs (logical) live inside a domain partition, while DCs (physical) are placed in sites; a single domain can span sites and a single site can host DCs from several domains. [[replication]] moves directory data between the DCs that share a partition; [[global-catalog]] adds a partial forest-wide replica used for searches and universal group resolution; [[fsmo-roles]] single-master a small set of writes that multimaster replication cannot safely coordinate. Group Policy and SYSVOL illustrate the directory/filesystem split: the GPC is an LDAP object in the domain partition while the GPT is a folder in SYSVOL, replicated by a separate engine. Identity and trust material is treated in [[trust-relationships]] and [[authentication-fundamentals]].

## Common misconceptions

- **"The domain is the security boundary."** The forest is the security boundary; the domain is an administrative, policy and replication partition.
- **"A tree is a storage boundary."** A tree is only a contiguous-name/trust grouping; it has no separate store or replication unit.
- **"Everything Windows knows is in AD."** Local accounts, cached credentials, LSA secrets and local policy live outside the directory.
- **"What the tool shows is what is configured."** A tool view is a subset; effective state may differ from configured intent.

## Defensive / administrative relevance

An audit that reads only one layer cannot establish a fact. ACLs on directory objects are covered in [[ad-acls]] and evaluated in [[permission-evaluation]]; GPO configuration and effective machine state are separated in [[gpos-and-effective-configuration]]; the reliability of each evidence source is ranked in [[evidence-sources-and-reliability]]. Defaults are environmental claims, not invariants: SYSVOL engine, functional levels, GC placement and schema extensions vary and must be verified.

## Verification and investigation

Start with `rootDSE`, the per-server "table of contents" that reports the naming contexts this DC actually hosts, functional levels and GC readiness; it is a read-only, outside-namespace entry point and is documented as a reliable discovery location [Microsoft Learn: Serverless Binding and RootDSE](https://learn.microsoft.com/en-us/windows/win32/ad/serverless-binding-and-rootdse). Because per-DC values such as `whenChanged` and `uSNChanged` are not replicated, a single LDAP read from one DC does not establish a forest-wide fact — query multiple DCs or the GC and consult replication metadata before concluding [Microsoft Learn: Polling for Changes Using USNChanged](https://learn.microsoft.com/en-us/windows/win32/ad/polling-for-changes-using-usnchanged).

## Limitations — What this page does not tell you

This is an orientation hub, not a mechanism reference. It does not specify ACL evaluation algorithms, Kerberos/NTLM exchange details, Group Policy processing precedence, replication metadata formats, schema attribute definitions, or BloodHound's graph model. It does not tell you the state of any particular environment — all values here are defaults or architectural descriptions that must be verified. It deliberately excludes attack procedures and offline database manipulation.

## Related concepts

- [[forests-domains-trees]]
- [[directory-partitions]]
- [[domain-controllers]]
- [[replication]]
- [[global-catalog]]
- [[source-vs-result]]
