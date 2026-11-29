---
title: "SYSVOL"
section: foundations
slug: sysvol
aliases: ["SYSVOL share", "Group Policy Template storage"]
summary: "The replicated filesystem share on each domain controller that holds Group Policy Templates and logon scripts, distinct from the LDAP-resident Group Policy Container and replicated by FRS or DFSR rather than AD replication."
evidence: configured
related:
  - gpo-storage
  - gpt
  - gpc
  - replication
  - sites-and-subnets
refs:
  - title: "Group Policy overview for Windows Server"
    author: "Microsoft (Orin-Thomas/roharwoo)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-overview"
    section: "GPC vs GPT; SYSVOL; SOM; CSEs; local vs AD policy"
    date: "2026-04-16"
  - title: "Migrate SYSVOL replication from FRS to DFS Replication"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/storage/dfs-replication/migrate-sysvol-to-dfsr"
    section: "FRS/DFSR history; one-way migration; migration states"
    date: "2026-02-16"
  - title: "Distributed File System (DFS) Replication overview"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/storage/dfs-replication/dfs-replication-overview"
    section: "Remote differential compression; AD DS SYSVOL use"
    date: "n.d."
  - title: "Backing Up and Restoring an FRS-Replicated SYSVOL Folder"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/vss/backing-up-and-restoring-an-frs-replicated-sysvol-folder"
    section: "GPC vs GPT replication; LocalState=3 determination"
    date: "n.d."
  - title: "Active Directory: SYSVOL and NETLOGON"
    author: "Microsoft TechNet Wiki (archived community wiki)"
    url: "https://learn.microsoft.com/en-us/archive/technet-wiki/8548.active-directory-sysvol-and-netlogon"
    section: "SYSVOL contents; NETLOGON; FRS schedules"
    date: "n.d."
---

## Overview

SYSVOL is a shared folder on an NTFS volume on every domain controller (DC) in a domain. It contains the `Policies` folder holding Group Policy Templates (GPTs) and a `Scripts` folder exposed through the `NETLOGON` share. Active Directory Domain Services (AD DS) stores the other half of a Group Policy Object (GPO) — the Group Policy Container (GPC) — as an LDAP object in the domain partition. [Microsoft Learn: Group Policy overview for Windows Server](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-overview)

## Why this exists

GPO configuration is deliberately split: metadata and scope properties are directory data, replicated with the domain partition and ACLed with directory permissions, while settings files are ordinary files handled by a file replication engine. Two replication systems must stay healthy, so a GPO can be visible in AD yet missing its settings on clients.

## Technical definition

A GPO has a GUID. Its GPC is a `groupPolicyContainer` under `CN=Policies,CN=System,<domain>`; its GPT is `Policies\{GUID}` under SYSVOL, holding `registry.pol`, scripts and security settings. The GPC carries version and extension-registration metadata; the GPT carries the settings. Links at site, domain and OU level (`gPLink`) are separate directory data ([[gpo-links]]). [Microsoft Learn: Group Policy overview for Windows Server](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-overview) The two stores are **configured** state, not one store viewed two ways.

## Architecture / where the information resides

The GPC lives in the domain naming context and replicates by AD replication ([[replication]], [[directory-partitions]]). The GPT lives under `%SystemRoot%\SYSVOL\sysvol\<domain>\Policies\...` on each DC and replicates **outside** AD. `NETLOGON` exposes the scripts subtree. [Microsoft Learn: Active Directory: SYSVOL and NETLOGON (archived community wiki)](https://learn.microsoft.com/en-us/archive/technet-wiki/8548.active-directory-sysvol-and-netlogon)

The engine depends on migration history, not simply the DC's OS version. Windows 2000/2003-era domains used FRS; DFS Replication (DFSR) came with Windows Server 2008 and is used for domains at Windows Server 2008 domain functional level or later. A domain upgraded from an older functional level keeps FRS until an explicit migration completes, and FRS-to-DFSR migration is **one-way**. [Microsoft Learn: Migrate SYSVOL replication from FRS to DFS Replication](https://learn.microsoft.com/en-us/windows-server/storage/dfs-replication/migrate-sysvol-to-dfsr) DFSR uses remote differential compression to transfer only changed file blocks; FRS replicated whole files. [Microsoft Learn: DFS Replication overview](https://learn.microsoft.com/en-us/windows-server/storage/dfs-replication/dfs-replication-overview)

## Relevant components

[[gpc]], [[gpt]] and [[gpo-storage]] define the stores; [[gp-processing]] describes application; [[sites-and-subnets]] determines which DC a client reads. AD and SYSVOL replication health are verified independently.

## How it works

At startup or sign-in the Group Policy service queries AD for GPOs in scope (links, security filtering, WMI filtering), then reads the matching GPT files from SYSVOL on a reachable DC; client-side extensions apply the settings locally. If the GPC replicates but the GPT does not, the GPO appears configured yet produces no settings ([[gpos-and-effective-configuration]]).

## Concrete example

An administrator edits a GPO on DC1: the GPC changes in the domain partition and files are written to DC1's SYSVOL. AD replication carries the GPC to DC2; FRS or DFSR carries the GPT files. A client in DC2's site applies the complete GPO only after **both** paths converge.

**Figure: The two stores behind one GPO.**
```mermaid
graph LR
  A[Domain NC: GPC + gPLink] --> C[Client Group Policy service]
  L[Local GPO on client] --> C
  S1[SYSVOL on DC1: GPT files] --> C
  S2[SYSVOL on DC2: GPT files] --> R[FRS or DFSR replication]
  R --> S1
  C --> E[Client-side extensions apply settings]
```
`Domain NC` reaches clients through AD replication; `SYSVOL` through file replication; `Local GPO` is client-only. The paths are independent, so consistency must be checked on both.

**Sources:** [Microsoft Learn: Group Policy overview for Windows Server](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-overview); [Microsoft Learn: Migrate SYSVOL replication from FRS to DFS Replication](https://learn.microsoft.com/en-us/windows-server/storage/dfs-replication/migrate-sysvol-to-dfsr); [Microsoft Learn: DFS Replication overview](https://learn.microsoft.com/en-us/windows-server/storage/dfs-replication/dfs-replication-overview).

## Common misconceptions

- SYSVOL is **not** part of the directory database; GPC and GPT replicate differently.
- `NETLOGON` and `SYSVOL` are related shares, not the same one.
- DFSR-capable DCs do **not** prove a domain uses DFSR; migration state decides.

## Defensive / administrative relevance

A GPO audit must inspect both stores. Disabled or filtered GPOs, missing GPT files and SYSVOL replication failure look similar from the client side but are different faults ([[configuration-drift]]).

## Verification and investigation

Compare GPC objects in the domain partition with `Policies\{GUID}` folders on multiple DCs. Determine the engine from migration state: `HKLM\SYSTEM\CurrentControlSet\Services\DFSR\Parameters\SysVols\Migrating Sysvols\LocalState` equal to `3` (ELIMINATED) is one documented DFSR signal. [Microsoft Learn: Backing Up and Restoring an FRS-Replicated SYSVOL Folder](https://learn.microsoft.com/en-us/windows/win32/vss/backing-up-and-restoring-an-frs-replicated-sysvol-folder) Results are **observed** per-DC state.

## Tooling

[[gpmc]] for GPO inventory, [[powershell-ad]] for GPC attributes, filesystem/DFSR diagnostics for GPT health. A link does not prove the GPT is present.

## Limitations — What this page does not tell you

This page does not cover LSDOU processing order, filtering details, RSoP interpretation, backup/restore procedures, DFSR commands or attack techniques. Archived sources are lower-tier or version-specific; verify paths and migration-state semantics on the target domain.

## Related concepts

- [[gpo-storage]]
- [[gpt]]
- [[gpc]]
- [[replication]]
- [[sites-and-subnets]]

## References

- Microsoft (Orin-Thomas/roharwoo), *Group Policy overview for Windows Server*, 2026-04-16.
- Microsoft (robinharwood), *Migrate SYSVOL replication from FRS to DFS Replication*, 2026-02-16.
- Microsoft, *Distributed File System (DFS) Replication overview*, n.d.
- Microsoft, *Backing Up and Restoring an FRS-Replicated SYSVOL Folder*, n.d.
- Microsoft TechNet Wiki (archived), *Active Directory: SYSVOL and NETLOGON*, n.d.
