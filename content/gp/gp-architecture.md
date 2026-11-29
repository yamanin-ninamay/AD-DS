---
title: "Group Policy Architecture"
section: gp
slug: gp-architecture
aliases: ["Group Policy Infrastructure"]
summary: "The Group Policy architecture separates authoring, two-half storage and replication from client-side discovery, filtering and application; no single component holds the effective result."
related:
  - gp-fundamentals
  - gpo-storage
  - gpc
  - gpt
  - gp-processing
  - client-side-extensions
  - gpos-and-effective-configuration
refs:
  - title: "Group Policy overview for Windows Server"
    author: "Microsoft (Orin-Thomas)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-overview"
    section: "What is a Group Policy; Client-side extensions; What is an OU"
    date: "2025-06-10"
  - title: "[MS-GPOD] Group Policy Structure"
    author: "Microsoft Open Specifications (cindyle)"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/260b58dc-da14-400b-8b82-6abbfd529fbf"
    section: "Logical component; Physical component; GPO path"
    date: "2024-10-30"
  - title: "[MS-GPOD] Group Policy Application"
    author: "Microsoft Open Specifications (cindyle)"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/93034e3d-b13f-440c-8fb6-8c2195c7cb53"
    section: "Pull model; DC/DN/SOM/GPO search; filtering; PolicyChange"
    date: "2024-10-30"
  - title: "Group Policy processing for Windows"
    author: "Microsoft (Orin-Thomas)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing"
    section: "How Group Policy processing works; Group Policy refresh; Group Policy filtering"
    date: "2025-06-16"
  - title: "Group Policy Storage"
    author: "Microsoft (archived SDK docs)"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/group-policy-storage"
    section: "GPC/GPT definitions; replication; synchronization"
    date: "2018-05-31"
  - title: "Diagnose Scope, Precedence, Filtering, and Targeting"
    author: "Microsoft Learn Training (Orin-Thomas)"
    url: "https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope"
    section: "Build the candidate list; identify winning plus contributing sources"
    date: "2026-08-01"
---

## Overview

Group Policy architecture is a distributed arrangement of directory data, file data and client components. No single machine or console holds the result. An administrator authors a [[gpo-structure|Group Policy Object (GPO)]]; the directory service stores its metadata, a file share stores its settings, independent replication mechanisms copy both, and each client assembles its own ordered list and applies it. The architecture is defined at the protocol level as a logical component and a physical component [Microsoft Open Specifications: MS-GPOD Group Policy Structure](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/260b58dc-da14-400b-8b82-6abbfd529fbf).

## Why this exists

A setting must be available to clients that may be far from the administrator and from each other. Splitting metadata from content allows the directory to carry small, searchable pointers while large files replicate through the file service. Splitting storage from processing allows a client to decide locally which settings matter to it. The cost of that design is asynchronous state: two halves can be out of sync, and an authored setting is not automatically an applied setting.

## Technical definition

The architecture has three planes:

- **Authoring plane** — management tools such as [[gpmc|Group Policy Management Console]] write both halves. [[registry-policy-and-admx|ADMX/ADML]] files supply setting definitions and registry mappings; they are metadata, not applied configuration.
- **Storage plane** — the [[gpc|GPC (Group Policy Container)]] is an LDAP object in the domain partition; the [[gpt|GPT (Group Policy Template)]] is a folder under [[sysvol|SYSVOL]]. The GPC's `gPCFileSysPath` points at the GPT.
- **Client plane** — the core Group Policy engine selects GPOs and calls [[client-side-extensions|client-side extensions (CSEs)]] that understand individual setting families. Microsoft states the infrastructure does not interpret extension data itself [Microsoft Learn: Group Policy overview for Windows Server](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-overview).

## Architecture — where information resides

| Component | Layer | Location | Evidence type |
|---|---|---|---|
| GPC attributes | Storage / source | Domain partition LDAP | Configured |
| GPT files | Storage / source | SYSVOL share on each domain controller | Configured |
| `gPLink`, `gpOptions` | Scope / selection | Site, domain and OU objects | Configured |
| GPC DACL, WMI filter link | Filtering | GPC attributes | Configured |
| CSE registration | Application | Client registry `Winlogon\GPExtensions` | Configured |
| Registry, SAM, LSA, service database | Result | Local machine | Effective |
| RSoP report | Evidence | Target machine's WMI repository or DC simulation | Observed / simulated |

## How it works — end to end

1. Authoring writes the GPC and GPT under one GUID and records which extension GUIDs the GPO uses in `gPCMachineExtensionNames` and `gPCUserExtensionNames` [Microsoft Open Specifications: MS-GPOD Group Policy Extensions](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/896f59a5-5b72-4fb5-b1d4-8d007fdd6cb3).
2. The GPC replicates by AD replication; the GPT replicates by FRS or DFSR. Which of the two file replication mechanisms applies is version- and migration-dependent.
3. A trigger occurs — startup, sign-in or background refresh. Group Policy is a pull protocol: the client discovers a domain controller through DNS-based DC Locator, then determines its AD site and distinguished name [Microsoft Open Specifications: MS-GPOD Group Policy Application](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/93034e3d-b13f-440c-8fb6-8c2195c7cb53).
4. The client searches the SOM chain: site links (based on IP-to-subnet mapping), then domain and each OU from the domain root down to the object's parent, reading `gpLink` and `gpOptions` at each level.
5. The GPO search reads each candidate GPC for its path, version, extension list and security descriptor. Security filtering (Read + Apply Group Policy) and [[wmi-filtering|WMI filtering]] remove candidates.
6. The surviving list is ordered by [[lsdou]], link order and enforcement controls. CSEs are invoked for the extensions present in the GPOs; the Registry CSE writes `registry.pol` values to HKLM or HKCU, while the Security Settings CSE merges `.inf` files into the local security database.
7. A `PolicyChange` event marks the end of a processing instance. The effective state is then whatever the local subsystems hold — which may later drift through direct configuration, tattooing or a failed refresh.

## Diagram

**Figure: Group Policy architecture — authoring, storage, replication and client processing.**

```mermaid
flowchart TB
  A["Administrator / GPMC authoring"] --> B["GPC: LDAP metadata in domain partition"]
  A --> C["GPT: GUID-named folder in SYSVOL"]
  B --> D["AD replication of GPC"]
  C --> E["FRS / DFSR replication of GPT"]
  D --> F["Client Group Policy engine"]
  E --> F
  F --> G["SOM search, links and filtering"]
  G --> H["Client-side extensions in order"]
  H --> I["Effective local configuration"]
  I --> J["RSoP / gpresult observation"]
```

The diagram places authoring at the top and observation at the bottom. The two replication paths are deliberately separate: a client can read a refreshed GPC while still seeing an older GPT copy on the same domain controller, which is why version synchronization matters. The engine selects and orders GPOs; the CSEs, not the engine, write settings. The last node is an observation of the result, not the result itself.

**Sources:** [Microsoft Open Specifications: MS-GPOD Group Policy Structure](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/260b58dc-da14-400b-8b82-6abbfd529fbf); [Microsoft Open Specifications: MS-GPOD Group Policy Application](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/93034e3d-b13f-440c-8fb6-8c2195c7cb53); [Microsoft Learn: Group Policy processing for Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing).

## Relevant components

[[directory-partitions|Directory partitions]] determine where the GPC lives and which domain controllers hold it. [[sites-and-subnets|Sites and subnets]] determine which domain controller a client contacts and whether site-linked GPOs enter the list. [[ad-acls|AD ACLs]] on the GPC decide security-filtering eligibility; those ACLs are distinct from the file ACLs on the GPT. [[security-settings-engine|Security Settings engine]] and [[registry-policy-and-admx|registry policy]] are the principal application paths into the operating system.

## Common misconceptions

- "The domain controller applies policy." It stores the halves; the client performs discovery, selection and application.
- "The core engine understands every setting." It only knows which CSEs to call.
- "SYSVOL and AD replicate on the same schedule." They do not; the legacy documentation names FRS only while current documentation names FRS or DFSR, so the specific mechanism must be verified per domain.
- "The GPMC Inheritance tab shows the effective result." It does not account for site-linked policies, security filtering or WMI filtering [Microsoft Learn Training: Implement Group Policy Object scope and inheritance](https://learn.microsoft.com/en-us/training/modules/create-configure-group-policy-objects-active-directory/3-implement-object-scope-inheritance).

## Defensive and administrative relevance

An architecture-aware audit follows the data: check GPC and GPT presence and version consistency, then link placement, then filtering, then the local state. [[gpo-auditing|GPO auditing]] that only reads the directory cannot detect a stale SYSVOL replica or a CSE that failed to apply.

## Verification and investigation

The Group Policy operational log separates pre-processing, processing and post-processing phases and correlates them by ActivityID. CSE begin and success appear as events 4016 and 5016; an event 1058 points to failed GPT file access [Microsoft Support: Applying Group Policy troubleshooting guidance](https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/applying-group-policy-troubleshooting-guidance). For the effective result, query the machine with `gpresult /h` rather than inferring it from storage.

## Limitations — what this page does not tell you

This page does not tell you the effective configuration of any particular machine, the exact version-integer semantics inside `gpt.ini`, slow-link thresholds per extension, or the internal format of every CSE. It does not cover MDM policy, multiple local GPO models, or domain-specific replication health. The relative order in which different extension types merge is extension-specific and is not established here.

## Related concepts

- [[gp-fundamentals]] — the lifecycle at a high level
- [[gpo-storage]] — GPC and GPT as storage halves
- [[gpc]] and [[gpt]] — each half in detail
- [[gp-processing]] — client-side processing
- [[client-side-extensions]] — the components that write settings
- [[gpos-and-effective-configuration]] — configured versus effective state
