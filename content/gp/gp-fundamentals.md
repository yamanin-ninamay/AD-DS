---
title: "Group Policy Fundamentals"
section: gp
slug: gp-fundamentals
aliases: ["Group Policy", "GP"]
summary: "Group Policy distributes configuration from GUID-named objects to users and computers through a pull-based cycle; authored intent is distinct from the effective state of a machine."
related:
  - gp-architecture
  - gpo-structure
  - gpo-storage
  - gp-processing
  - gpos-and-effective-configuration
  - lsdou
refs:
  - title: "Group Policy overview for Windows Server"
    author: "Microsoft (Orin-Thomas)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-overview"
    section: "What is a Group Policy; Client-side extensions; What is an OU"
    date: "2025-06-10"
  - title: "Group Policy processing for Windows"
    author: "Microsoft (Orin-Thomas)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing"
    section: "How Group Policy processing works; Group Policy filtering; Enforced; Block Inheritance; Refresh"
    date: "2025-06-16"
  - title: "Group Policy scope in Windows"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-scope"
    section: "What is a scope?; Linking; GPO filtering; GPO conflict resolution"
    date: "2025-06-13"
  - title: "Group Policy Storage"
    author: "Microsoft (archived SDK docs)"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/group-policy-storage"
    section: "GPC and GPT definitions; synchronization requirement"
    date: "2018-05-31"
  - title: "[MS-GPOD] Group Policy Application"
    author: "Microsoft Open Specifications (cindyle)"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/93034e3d-b13f-440c-8fb6-8c2195c7cb53"
    section: "Pull model; computer and user policy modes; GPO search and filtering"
    date: "2024-10-30"
---

## Overview

Group Policy is the Active Directory Domain Services (AD DS) mechanism for delivering configuration to users and computers. Settings are authored into a virtual, GUID-named [[gpo-structure|Group Policy Object (GPO)]]; a client later pulls that configuration, decides what applies and writes the result locally. Microsoft defines a GPO as a virtual collection of policy settings, security permissions and scope of management (SOM) with two components, the Group Policy container and the Group Policy template [Microsoft Learn: Group Policy overview for Windows Server](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-overview).

## Why this exists

The design separates *where a setting is stored* from *when and to whom it is applied*. A GPO is authored once, stored per domain, linked at several places in the forest, and evaluated independently by each client. An administrator can therefore see a setting in the console while a particular machine does not have it: the observations belong to different layers.

## Technical definition

A GPO is not one object. It is a pair of stores joined by a common GUID:

| Half | Location | Nature of data |
|---|---|---|
| [[gpc\|GPC (Group Policy Container)]] | LDAP, domain partition, `CN=Policies,CN=System,<domain DN>` | Metadata: name, version, status, extension list, file-system path, WMI filter link, DACL |
| [[gpt\|GPT (Group Policy Template)]] | File system under `\\<domain>\SYSVOL\<domain>\Policies\{GUID}` | Content: `gpt.ini`, `registry.pol`, `.inf` security templates, scripts, preference XML |

The GPC is discovered through LDAP; the GPT is read over SMB. Microsoft states that policy settings are applied only when the GPC and GPT are synchronized [Microsoft Learn: Group Policy Storage](https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/group-policy-storage).

## How it works — the full lifecycle

1. **Creation.** Management tooling writes a GPO: an LDAP object and a SYSVOL folder are created with the same GUID.
2. **Storage and replication.** The GPC replicates with [[replication|AD replication]]; the GPT replicates via SYSVOL (FRS or DFSR, depending on the domain's migration state — version-dependent). The paths are independent, so one half can be visible before the other.
3. **Links and scope.** Link metadata lives on the SOM — a [[sites-and-subnets|site]], the domain, or an [[organizational-units|organizational unit]] — not on the GPO. A GPO is not linked directly to a user or computer object [Microsoft Learn: Group Policy scope in Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-scope).
4. **Filtering.** The client checks the GPC DACL for Read and Apply Group Policy rights, and evaluates any attached [[wmi-filtering|WMI filter]] locally.
5. **Processing.** [[gp-processing|Group Policy processing]] is pull-based: the client discovers a domain controller, reads the SOM chain, builds an ordered GPO list and invokes [[client-side-extensions|client-side extensions]] [Microsoft Open Specifications: MS-GPOD Group Policy Application](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/93034e3d-b13f-440c-8fb6-8c2195c7cb53). Non-enforced GPOs follow [[lsdou|Local, Site, Domain, OU]].
6. **Resultant configuration.** Extensions write to the registry, local security policy, SAM, the service database and the file system. [[rsop|RSoP]] reports or simulates what applied; it is an observation of policy, not the GPO itself.

## Distinctions that matter

| Do not conflate | Why |
|---|---|
| GPO configuration vs effective configuration | *Configured* intent in the GPC/GPT versus *effective* local state after filtering, precedence and application. See [[gpos-and-effective-configuration]]. |
| GPO storage vs Group Policy processing | Storage is the LDAP and SYSVOL halves and their replication; processing is client-side selection and application. |
| A link vs the GPO | Unlinking does not delete the GPO; a GPO in one domain can be linked from another domain [Microsoft Learn: Group Policy Management Console in Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-management-console). |

## Common misconceptions

- "A GPO is one AD object." It is a virtual object with two separately replicated halves.
- "The closest OU always wins." True for single-valued settings through [[link-order|link order]]; additive extensions can have several contributing GPOs [Microsoft Learn: Group Policy processing for Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing).
- "If the console shows the setting, the machine has it." Console view is configured state; effective state must be queried locally.

## Defensive and administrative relevance

Auditing must separate configured data, storage, scope and effective state. [[gpo-auditing|GPO auditing]] that stops at the first question misses stale replication, disabled links, filtering outcomes and tattooing. [[gpo-related-data|BloodHound GPO data]] models linkage and scope, not resultant policy.

## Verification and investigation

`gpresult /h` produces an HTML RSoP report of observed policy for a real user and computer. Group Policy Results is observed; Group Policy Modeling is a simulation and does not evaluate local GPOs [Microsoft Learn: Group Policy Modeling and Results in Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results). Event 1058 indicates the client could not read a GPT file, often because of SYSVOL replication latency [Microsoft Support: Applying Group Policy troubleshooting guidance](https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/applying-group-policy-troubleshooting-guidance).

## Limitations — what this page does not tell you

This page does not tell you refresh timers, extension file formats, loopback behavior or a specific machine's effective state. It does not cover MDM/Intune policy, multiple local GPOs or protocol wire formats; FRS-versus-DFSR status cannot be inferred here.

## Related concepts

- [[gp-architecture]] — end-to-end architecture
- [[gpo-structure]] — anatomy of the virtual object
- [[gpo-storage]] — the two storage halves
- [[gp-processing]] — client-side list building
- [[gpos-and-effective-configuration]] — configured versus effective state
- [[lsdou]] — non-enforced processing order
