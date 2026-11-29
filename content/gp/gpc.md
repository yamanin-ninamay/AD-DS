---
title: "GPC"
section: gp
slug: gpc
aliases: ["Group Policy Container", "groupPolicyContainer"]
summary: "The GPC is the LDAP half of a GPO, holding metadata, extension registration, version, a path to the GPT and the DACL used for security filtering."
related:
  - gpo-structure
  - gpt
  - gpo-storage
  - security-filtering
  - wmi-filtering
  - ad-acls
  - adsi-edit
refs:
  - title: "[MS-GPOD] Group Policy Structure"
    author: "Microsoft Open Specifications (cindyle)"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/260b58dc-da14-400b-8b82-6abbfd529fbf"
    section: "Logical component; attributes"
    date: "2024-10-30"
  - title: "[MS-GPOD] Group Policy Application"
    author: "Microsoft Open Specifications (cindyle)"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/93034e3d-b13f-440c-8fb6-8c2195c7cb53"
    section: "GPO search; GPO filter evaluation"
    date: "2024-10-30"
  - title: "Group Policy Storage"
    author: "Microsoft (archived SDK docs)"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/group-policy-storage"
    section: "GPC properties; version information; AD replication"
    date: "2018-05-31"
  - title: "[MS-GPOL] WMI Filter Evaluation"
    author: "Microsoft Open Specifications (cindyle)"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/494e3623-391d-40ba-a648-672119a07b5f"
    section: "Steps 1-3: gPCWQLFilter and msWMI-Parm2"
    date: "n.d."
  - title: "Diagnose Scope, Precedence, Filtering, and Targeting"
    author: "Microsoft Learn Training (Orin-Thomas)"
    url: "https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope"
    section: "Diagnose security filtering"
    date: "2026-08-01"
---

## Overview

The Group Policy Container (GPC) is an Active Directory object of class `groupPolicyContainer` that represents the directory half of a [[gpo-structure|Group Policy Object]]. It does not contain the settings themselves. It carries the metadata a client needs to find, version-check, filter and interpret the settings stored in the [[gpt|GPT]] [Microsoft Open Specifications: MS-GPOD Group Policy Structure](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/260b58dc-da14-400b-8b82-6abbfd529fbf).

## Where the data lives

GPCs are created under `CN=Policies,CN=System,<domain DN>` in the domain partition of Active Directory Domain Services (AD DS). The object's `CN` is the GPO GUID string. Because it is directory data, it is queried over [[ldap|LDAP]] and replicated by ordinary [[replication|AD replication]] — intra-site replication is typically under a minute, unlike the separate SYSVOL path used by the GPT [Microsoft Learn: Group Policy Storage](https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/group-policy-storage).

## Technical definition — principal attributes

| Attribute | Purpose |
|---|---|
| `displayName` | Human-readable GPO name |
| `gPCFileSysPath` | UNC path to the GPT, `\\<domain>\SYSVOL\<domain>\Policies\{GUID}` |
| `gPCMachineExtensionNames` / `gPCUserExtensionNames` | CSE GUID and tool-extension GUID pairs; tells the engine which extensions the GPO invokes |
| `gPCWQLFilter` | Link to a [[wmi-filtering|WMI filter]] (filter ID and domain) |
| Version, status, DACL | Change detection; enabled/disabled state; access control for security filtering |

The extension lists are the bridge between stored settings and processing: a GPO whose files contain data for an extension not registered in these attributes will not cause that extension to be called [Microsoft Open Specifications: MS-GPOD Group Policy Extensions](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/896f59a5-5b72-4fb5-b1d4-8d007fdd6cb3).

## How it works in client processing

During the GPO search the core engine retrieves the security descriptor, file-system path, version and extension GUIDs from each candidate GPC. Security filtering then evaluates the GPC DACL: the target must be allowed both Read and Apply Group Policy. [[permission-evaluation|Permission evaluation]] uses the caller's token and the [[ad-acls|AD ACL]] on this directory object, not the file ACL on the GPT [Microsoft Open Specifications: MS-GPOD Group Policy Application](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/93034e3d-b13f-440c-8fb6-8c2195c7cb53). If a WMI filter is linked, the client retrieves the filter object over LDAP (the WQL text is stored in `msWMI-Parm2`) and evaluates it locally [Microsoft Open Specifications: MS-GPOL WMI Filter Evaluation](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/494e3623-391d-40ba-a648-672119a07b5f).

## Diagram

**Figure: The GPC as the directory-side input to the client's GPO search.**

```mermaid
flowchart LR
  S["SOM object: gPLink lists GPO DNs"] --> Q["Client LDAP GPO search"]
  Q --> G["GPC: groupPolicyContainer"]
  G --> D["Security descriptor: Read + Apply GP"]
  G --> V["Version and status"]
  G --> X["Extension GUID lists"]
  G --> P["gPCFileSysPath to GPT"]
  G --> W["gPCWQLFilter link"]
  P --> F["Client reads GPT files over SMB"]
```

The SOM supplies candidate GPO distinguished names; the GPC supplies everything else needed before files are fetched. The diagram deliberately ends at file retrieval: the GPC helps decide *which* content to read, while the effective settings are produced only after CSEs process the GPT.

**Sources:** [Microsoft Open Specifications: MS-GPOD Group Policy Application](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/93034e3d-b13f-440c-8fb6-8c2195c7cb53); [Microsoft Open Specifications: MS-GPOD Group Policy Structure](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/260b58dc-da14-400b-8b82-6abbfd529fbf).

## The DACL is not the GPT ACL

The GPC DACL is an AD [[dacl|DACL]] controlling who may read and apply the GPO object. The GPT has a filesystem ACL controlling who may read its files. They are separate security descriptors on separate objects. A principal can hold Apply Group Policy on the GPC but be denied access to the GPT files, or the reverse; Microsoft troubleshooting guidance lists differing GPC and GPT permissions as a cause of failed application [Microsoft Learn Training: Diagnose Scope, Precedence, Filtering, and Targeting](https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope). See [[security-filtering]] for the Read + Apply rule.

## Common misconceptions

- "The GPC stores the registry values." It stores pointers and metadata; values are in `registry.pol` in the GPT.
- "GPC and GPT replicate together." They use independent mechanisms and can be temporarily inconsistent.
- "GPC permissions are the GPT permissions." They are different ACLs on different stores.

## Defensive and administrative relevance

Reviewing GPC attributes reveals whether an extension is registered, where content is expected, whether a GPO is disabled and what WMI filter is attached. Because the object is in LDAP, bulk review is possible with directory queries; [[adsi-edit|ADSI Edit]] exposes the raw attributes for inspection.

## Verification and investigation

Compare `gPCFileSysPath` with the actual SYSVOL path and compare the GPC version with `gpt.ini`. A missing GPC or an unreachable path produces characteristic processing failures; event 1058 indicates the client could not read the GPT file [Microsoft Support: Applying Group Policy troubleshooting guidance](https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/applying-group-policy-troubleshooting-guidance).

## Limitations — what this page does not tell you

This page does not tell you what settings the GPO contains, whether a particular principal actually passes filtering on a given machine, or the health of SYSVOL replication. It does not enumerate every possible GPC attribute or document version-integer internals. The effective result is established on the client, not by reading the GPC.

## Related concepts

- [[gpo-structure]] — how the GPC and GPT form one GPO
- [[gpt]] — the file half
- [[gpo-storage]] — replication and synchronization
- [[security-filtering]] — Read and Apply Group Policy on the GPC DACL
- [[ad-acls]] — the directory ACL model
- [[wmi-filtering]] — the filter linked by `gPCWQLFilter`
