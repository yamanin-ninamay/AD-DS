---
title: "Group Policy Management Console"
section: tools
slug: gpmc
aliases: ["GPMC", "gpmc.msc"]
summary: "GPMC manages authored Group Policy Objects, links and scope, and hosts a simulated modeling path and an observed results path; it does not by itself prove what a host applied."
related:
  - gpo-structure
  - gpo-storage
  - gpo-links
  - gp-processing
  - gp-results-tool
  - gp-modeling-tool
  - rsop
  - security-filtering
  - gpo-auditing
refs:
  - title: "Group Policy Management Console in Windows"
    author: "Orin-Thomas (Microsoft Learn)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-management-console"
    section: "Capabilities; Prerequisites; Create and link GPOs; Link order"
    date: "2025-05-14"
  - title: "Group Policy Modeling and Results in Windows"
    author: "Orin-Thomas (Microsoft Learn)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results"
    section: "Modeling; Results; prerequisites; local GPO caveat; gpresult"
    date: "2024-04-16"
  - title: "Group Policy processing for Windows"
    author: "Orin-Thomas (Microsoft Learn)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing"
    section: "Processing order; Enforced; Block Inheritance; filtering; loopback; refresh"
    date: "2025-06-16"
  - title: "Use Resultant Set of Policy to Manage Group Policy (archived)"
    author: "Microsoft Learn (Archiveddocs)"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/dn789183(v=ws.11)"
    section: "Introduction; CIMOM/WMI; Additional considerations; Rerun Query"
    date: "2016-08-31"
  - title: "Create and manage group policy in Microsoft Entra Domain Services - Microsoft Entra ID | Microsoft Learn"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/entra/identity/domain-services/manage-group-policy"
    section: "Illustration source"
    date: "n.d."
  - title: "Create and manage group policy in Microsoft Entra Domain Services - Microsoft Entra ID | Microsoft Learn"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/entra/identity/domain-services/manage-group-policy"
    section: "Illustration source"
    date: "n.d."
---

## Overview

The Group Policy Management Console (`gpmc.msc`, GPMC) is the central interface for authoring and organizing Group Policy. Microsoft describes it as unified management of Group Policy Objects (GPOs), WMI filters and Group Policy–related permissions across forests, implemented as both an MMC UI and scriptable interfaces [Microsoft Learn: Group Policy Management Console](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-management-console). Its scope is **authored configuration and scope** — GPO creation, links, link order, filtering, delegation, backup/restore and reporting — plus two distinct RSoP entry points: [[gp-modeling-tool|Group Policy Modeling]] and [[gp-results-tool|Group Policy Results]]. The concepts are canonical on [[gp-modeling]], [[gp-results]] and [[rsop]]; this page covers management-tool mechanics only.

## Tool profile

| Aspect | GPMC |
|---|---|
| What it does | Creates, links, edits, filters, delegates, backs up and reports on GPOs; launches Modeling and Results wizards |
| Subsystem | AD DS (GPC), SYSVOL (GPT) and the Group Policy/RSoP infrastructure |
| Data accessed | GPO metadata and settings definitions, links on SOMs, WMI filters, GPC ACLs, RSoP data from a DC or target host |
| Displays | GPO tree, Settings tab, scope/links, link order, Enforced/Block Inheritance state, delegation, HTML RSoP reports |
| Does not display | The live registry or token of a host, event logs, raw SYSVOL file bytes, cross-replica consistency, inferred graph relationships |
| Output character | Authored data is **configured**; Modeling is **calculated/simulated**; Results is **observed**; reports are **filtered** HTML views |
| Principal limitation | Link existence is not application; Modeling excludes local GPOs; AD and SYSVOL replicate independently |

## Subsystem and data path

A GPO is a virtual object with two storage halves: the Group Policy Container (GPC) in the domain partition of AD DS and the Group Policy Template (GPT) in SYSVOL on domain controllers. Microsoft notes that GPOs are stored per domain even when linked elsewhere, and that the console deliberately distinguishes links from GPO objects [Microsoft Learn: Group Policy Management Console](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-management-console). GPMC therefore reads and writes [[gpo-storage|GPC and GPT]] indirectly; it is not a raw LDAP or file editor. Its scriptable interface can perform GPMC operations but, Microsoft states, cannot edit individual policy settings inside a GPO [Microsoft Learn: Group Policy Management Console](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-management-console).

Permissions matter at two layers: editing/deleting/modifying a GPO requires rights on the GPO, while linking requires *Modify* on the site, domain or OU [Microsoft Learn: Group Policy Management Console](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-management-console). Link order within a container is visible and adjustable; lower link numbers have higher precedence for that container. [[security-filtering|Security filtering]] is expressed through the GPC DACL (Read and Apply group policy), which is distinct from the GPT's filesystem ACL.

## What GPMC displays — and what it does not

GPMC's tree shows sites, domains, OUs and GPOs; the **Scope** tab shows links; the **Settings** tab shows configured settings; the Delegation tab shows management permissions. Link order, Enforced links and Block Inheritance are visible as link properties, but they are inputs to [[gp-processing]], not the processed result. The console does not show which settings actually reached a particular machine, whether a client-side extension reprocessed them in the background, or whether a setting tattooed in the local registry. It also does not show raw `registry.pol` contents or AD replication/USN state; use [[adsi-edit]] for raw directory attributes and the diagnostic tools for replication.

**Figure: GPMC's place in the path from authored GPO to observed policy.**
```mermaid
flowchart TD
    A["GPMC: author GPO and links"] --> B["GPC in AD domain partition"]
    A --> C["GPT files in SYSVOL"]
    B --> D["AD replication"]
    C --> E["DFSR SYSVOL replication"]
    D --> F["SOM links, order, filtering"]
    E --> G["Client Group Policy service and CSEs"]
    F --> G
    G --> H["Effective configuration on host"]
    A --> I["Modeling: DC-side simulation"]
    A --> J["Results: RSoP read from target"]
```
The figure separates two replication paths from two reporting paths. GPMC authors the GPO and its links; the GPC and GPT reach clients by different mechanisms. Modeling is a simulation performed by a service on a domain controller and reported in HTML; Results obtains RSoP data from the destination computer [Microsoft Learn: Group Policy Modeling and Results](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results). Neither report is the same layer as GPMC's authored settings.

**Sources:** [Microsoft Learn: Group Policy Management Console](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-management-console); [Microsoft Learn: Group Policy Modeling and Results in Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results); [Microsoft Learn: Group Policy processing for Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing).

## How it works

1. An administrator creates a GPO under a domain, then links it to a site, domain or OU. Linking does not move the GPO into that container.
2. Settings are edited in the Group Policy Management Editor; scope is determined later by link order, Enforced, Block Inheritance, WMI filters and security filtering. Processing follows local -> site -> domain -> OU, parent before child, with later-applied settings generally winning [Microsoft Learn: Group Policy processing for Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing).
3. Modeling requires the *Perform Group Policy Modeling analyses* permission and calculates a net effect on a DC; it simulates group membership, WMI filters, loopback, slow link and site, but **does not evaluate local GPOs** [Microsoft Learn: Group Policy Modeling and Results](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results).
4. Results requires remote RSoP access rights or local administrator membership plus connectivity; it reports settings actually applied to a user/computer on that host. `gpresult.exe` returns the same data as the Results Wizard, while `Get-GPResultantSetOfPolicy` provides only logging results [Microsoft Learn: Group Policy Modeling and Results](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results).

## Relationships with other components

GPO settings can include security settings that flow through the Security Settings client-side extension and ultimately into [[security-settings-engine|Secedit.sdb]] and LSA policy, distinct from the GPC/GPT authored values. Filtering depends on GPC ACLs and on [[permission-evaluation]]; WMI filters run on the destination computer. Saved RSoP consoles are point-in-time and require *Rerun Query* to refresh [Microsoft Learn: Use Resultant Set of Policy to Manage Group Policy](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/dn789183(v=ws.11)).

## Verification and administrative relevance

Treat GPMC findings as authored intent. To answer "what is in force on this host", run Results or `gpresult`; to answer "what would apply", run Modeling; to answer "why not", check AD replication, SYSVOL/DFSR replication and refresh timing (documented as typical 90±30 minute client refresh, not a guarantee) [Microsoft Learn: Group Policy processing for Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing). For a wider review, see [[gpo-auditing]] and [[effective-state]].

## Common misconceptions

- A linked GPO is not necessarily applied: filtering, precedence, loopback, WMI and refresh can all intervene.
- Modeling is not Results: a simulated DC-side calculation is not evidence of what a machine applied.
- The GPC DACL is not the GPT ACL; they control different things in different stores.
- "Settings tab shows X" and "registry shows X" can both be true at different layers, especially with tattooing.

## Limitations — What this page does not tell you

This page does not document every setting in a GPO, the full CSE list, or the internal MDM/CSP precedence model. It does not provide raw security-descriptor procedures ([[adsi-edit]]) or token inspection. GPMC requires the Group Policy Management feature and appropriate permissions; Modeling omits local GPOs; Results can be stale or fail without connectivity; reports are saved snapshots. Version-dependent behavior — including old archived RSoP prerequisites — must be verified against the deployed Windows build.

## Illustrations

![Microsoft Entra Domain Services GPMC showing a domain and its built-in GPOs (product-specific view).](assets/img/gpmc-console.png)

**Image source:** [Create and manage group policy in Microsoft Entra Domain Services - Microsoft Entra ID | Microsoft Learn](https://learn.microsoft.com/en-us/entra/identity/domain-services/manage-group-policy) — Microsoft. Microsoft Learn documentation image; CC BY 4.0 with attribution to source page.


![Microsoft Entra Domain Services Group Policy Management Editor showing configured policy settings.](assets/img/gpmc-editor.png)

**Image source:** [Create and manage group policy in Microsoft Entra Domain Services - Microsoft Entra ID | Microsoft Learn](https://learn.microsoft.com/en-us/entra/identity/domain-services/manage-group-policy) — Microsoft. Microsoft Learn documentation image; CC BY 4.0 with attribution to source page.

## Related concepts

- [[gpo-structure]] and [[gpo-storage]] — what a GPO is and where it resides
- [[gpo-links]] and [[security-filtering]] — scope inputs visible in GPMC
- [[gp-processing]] — how those inputs become effective configuration
- [[gp-results-tool]] — observed RSoP tool mechanics
- [[gp-modeling-tool]] — simulated RSoP tool mechanics
- [[gpo-auditing]] — auditing GPO configuration and change
