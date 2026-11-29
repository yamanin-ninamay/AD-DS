---
title: "Where GPO Configuration Exists"
section: eval
slug: where-gpo-configuration-exists
aliases: ["GPO Config Location"]
summary: "A Group Policy Object is a virtual pair of stores: metadata in the GPC in AD, settings files in the GPT on SYSVOL, links on the SOM, and applied values on the client — authoring metadata is not applied configuration."
evidence: configured
related:
  - gpo-storage
  - gpc
  - gpt
  - gpo-links
  - registry-policy-and-admx
  - gp-processing
  - rsop
  - source-vs-result
refs:
  - title: "[MS-GPOD] Group Policy Structure"
    author: "Microsoft Open Specifications"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/260b58dc-da14-400b-8b82-6abbfd529fbf"
    section: "Logical component; physical component; GPO path"
    date: "2024-10-30"
  - title: "Group Policy overview for Windows Server"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-overview"
    section: "What is a Group Policy; client-side extensions"
    date: "2025-06-10"
  - title: "Group Policy Storage"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/group-policy-storage"
    section: "GPC/GPT definitions; synchronization; replication"
    date: "2018-05-31"
  - title: "[MS-GPREG] Registry Policy Message Syntax"
    author: "Microsoft Open Specifications"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpreg/5c092c22-bf6b-4e7f-b180-b20743d368f5"
    section: "registry.pol message format; Machine versus User root"
    date: "2024-10-30"
  - title: "Create and Manage Central Store"
    author: "Microsoft Support"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-client/group-policy/create-and-manage-central-store"
    section: "The Central Store"
    date: "2026-02-12"
---

## Overview

A Group Policy Object (GPO) is a GUID-named **virtual** object: Microsoft describes it as a collection of policy settings, security permissions and scope of management realized as a Group Policy Container (GPC) plus a Group Policy Template (GPT) [Microsoft Learn: Group Policy overview for Windows Server](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-overview). None of these stores is the effective configuration of a machine. [[gpo-storage]] is the canonical mechanism page; this atlas page identifies each datum's home and the interface that observes it. [[source-vs-result]] supplies the evidence vocabulary.

## Where each datum lives

| Datum | Physical location | Owning component / evaluator | Evidence tool |
|---|---|---|---|
| GPO metadata, version, extension list, `gPCFileSysPath`, `gPCWQLFilter`, DACL | GPC object `CN={GUID},CN=Policies,CN=System,<domain DN>` in AD | Core Group Policy engine discovers the GPC by LDAP | GPMC, ADSI Edit, `Get-ADObject` [Microsoft Open Specifications: MS-GPOD Group Policy Structure](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/260b58dc-da14-400b-8b82-6abbfd529fbf) |
| Registry-based settings | `Machine\registry.pol` and `User\registry.pol` inside the GPT; file location selects HKLM or HKCU | Registry CSE applies instructions in file order | `registry.pol` inspection, RSoP [Microsoft Open Specifications: MS-GPREG](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpreg/5c092c22-bf6b-4e7f-b180-b20743d368f5) |
| Security settings | Text `.inf` templates in the GPT, merged locally into `Secedit.sdb` | Security Settings CSE (`scecli.dll`) then LSA/SAM/SCM | `secedit /export`; see [[where-windows-security-settings-exist]] |
| Scripts, preference XML, software installation metadata | GPT subfolders under `\\<domain>\SYSVOL\<domain>\Policies\{GUID}\` with `gpt.ini` as version file | Corresponding CSE at processing time | GPMC, file inspection |
| Setting definitions and registry mappings | ADMX/ADML files in the domain Central Store `...\Policies\PolicyDefinitions\`, or a local override on the editor | **Authoring metadata only** — GPMC rendering, not client enforcement | GPMC, Central Store inspection [Microsoft Support: Create and Manage Central Store](https://learn.microsoft.com/en-us/troubleshoot/windows-client/group-policy/create-and-manage-central-store) |
| Link, enabled state, enforcement and order | `gPLink` and `gpOptions` on the scope-of-management object (site, domain or OU), *not* on the GPO | Client SOM search determines the candidate list | GPMC links view, ADSI Edit; see [[gpo-links]] |
| WMI filter query | AD object (`msWMI-Parm2`), referenced by `gPCWQLFilter` on the GPC | Client executes WQL locally | GPMC, LDAP; see [[wmi-filtering]] |
| GPO applicability | GPC DACL — target needs Read plus Apply Group Policy | GPO filter evaluation | GPMC security filtering, `dsacls`; see [[security-filtering]] |
| Applied values on a host | Reserved `Policies` registry branches, LSA policy database, SAM, SCM database, file system | CSEs at startup/logon and refresh | [[gp-results|Group Policy Results]], `gpresult /h`, subsystem inspection |
| Reported result | CIMOM/WMI RSoP data on the target, or DC-side simulation for Modeling | Results reads observed data; Modeling simulates | GPMC Results/Modeling; see [[rsop]] |

## Storage -> application -> evaluation -> evidence

The GPC and GPT replicate by **independent mechanisms** — AD replication for the directory half, File Replication Service or DFS Replication for SYSVOL — and a GPO's settings are applied only when both halves are synchronized [Microsoft Learn: Group Policy Storage](https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/group-policy-storage). The client discovers the GPC, reads its file-system path and extension GUIDs, builds a candidate list from `gPLink` on site/domain/OU objects, evaluates security and WMI filters, then hands the ordered list to client-side extensions. Only then does configuration become local state.

**Figure: GPO configuration from authoring to observed result.**

Each box is a distinct store or evaluator; the rightmost boxes are evidence, not more configuration.

```mermaid
flowchart TD
  A["GPMC authoring"] --> B["GPC in AD CN=Policies"]
  A --> C["GPT in SYSVOL Policies GUID"]
  B --> D["gPLink on SOM object"]
  C --> E["CSE reads registry.pol and .inf"]
  D --> F["Client LDAP GPO list"]
  B --> F
  F --> E
  E --> G["Registry LSA SAM SCM state"]
  G --> H["gpresult RSoP Results"]
  H --> I["Effective host configuration"]
```

The diagram separates the two replication paths (B and C) and shows why a correct GPC with a stale GPT can fail with event 1058. GPMC's *Group Policy Inheritance* view is a planning aid; it omits site links, security filtering and WMI filtering, and [[gp-modeling|Modeling]] does not evaluate local GPOs [Microsoft Learn: Group Policy Modeling and Results in Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results).

**Sources:** [MS-GPOD Group Policy Structure](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/260b58dc-da14-400b-8b82-6abbfd529fbf), [Group Policy Storage](https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/group-policy-storage), [MS-GPREG Registry Policy Message Syntax](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpreg/5c092c22-bf6b-4e7f-b180-b20743d368f5), [Group Policy Modeling and Results in Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results).

## Limitations — What this page does not tell you

This page does not enumerate every CSE, give exact refresh intervals or version-integer semantics, list per-extension merge rules, or determine whether a particular setting applied on a particular host. It does not cover MDM/CSP policy, multiple-local-GPO details, or cross-domain GPO retrieval in depth. ADMX/ADML placement and ADM-versus-ADMX behavior are version-dependent. A BloodHound [[gpo-related-data|GPLink edge]] models linkage and scope only — it is not a parse of SYSVOL settings or an RSoP result; see [[what-bh-does-not-represent]]. For effective configuration, query the host with [[gp-results]] plus the authoritative local subsystem.

## Related concepts

[[gpo-storage]], [[gpc]], [[gpt]], [[sysvol]], [[gpo-links]], [[security-filtering]], [[wmi-filtering]], [[registry-policy-and-admx]], [[gp-processing]], [[client-side-extensions]], [[rsop]], [[gpos-and-effective-configuration]], [[where-windows-configuration-exists]], [[source-vs-result]]
