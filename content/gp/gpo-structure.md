---
title: "GPO Structure"
section: gp
slug: gpo-structure
aliases: ["Group Policy Object", "GPO"]
summary: "A Group Policy Object is a GUID-named virtual container realized as an LDAP container and a SYSVOL folder, with metadata, content and scope stored in different places."
related:
  - gp-fundamentals
  - gpc
  - gpt
  - gpo-storage
  - gpo-links
  - registry-policy-and-admx
  - security-filtering
refs:
  - title: "Group Policy overview for Windows Server"
    author: "Microsoft (Orin-Thomas)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-overview"
    section: "What is a Group Policy; Client-side extensions"
    date: "2025-06-10"
  - title: "[MS-GPOD] Group Policy Structure"
    author: "Microsoft Open Specifications (cindyle)"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/260b58dc-da14-400b-8b82-6abbfd529fbf"
    section: "Logical component; Physical component; GPO path"
    date: "2024-10-30"
  - title: "Group Policy Storage"
    author: "Microsoft (archived SDK docs)"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/group-policy-storage"
    section: "GPC/GPT relationship; version information"
    date: "2018-05-31"
  - title: "[MS-GPOD] Group Policy Extensions"
    author: "Microsoft Open Specifications (cindyle)"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/896f59a5-5b72-4fb5-b1d4-8d007fdd6cb3"
    section: "CSE and tool extension GUID pairs"
    date: "2024-10-30"
  - title: "Define GPOs"
    author: "Microsoft Learn Training (Orin-Thomas)"
    url: "https://learn.microsoft.com/en-us/training/modules/implement-group-policy-objects/2-define-gpos"
    section: "Policies and preferences; Nodes; Not Configured"
    date: "2026-06-05"
  - title: "[MS-GPREG] Registry Policy Message Syntax"
    author: "Microsoft Open Specifications"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpreg/5c092c22-bf6b-4e7f-b180-b20743d368f5"
    section: "registry.pol ABNF; Machine versus User root"
    date: "2024-10-30"
---

## Overview

A Group Policy Object (GPO) is a logical identity with two physical representations. The identity is a GUID. One representation is an LDAP object, the [[gpc|Group Policy Container]]; the other is a file-system subtree, the [[gpt|Group Policy Template]]. Microsoft describes the GPO as a virtual collection of policy settings, security permissions and scope of management [Microsoft Learn: Group Policy overview for Windows Server](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-overview). The protocol specification models the same split as a logical component and a physical component [Microsoft Open Specifications: MS-GPOD Group Policy Structure](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/260b58dc-da14-400b-8b82-6abbfd529fbf).

## Why this exists

Treating the GPO as one object makes several observed behaviors inexplicable: a link can be deleted without deleting the settings; a GPO can exist in one domain yet be linked from another; a client can see policy metadata yet fail to read any setting. Understanding the structure — GUID, metadata object, content folder, separate links — explains each of these without inventing extra mechanisms.

## Technical definition

**Identity.** The GPC's `CN`, the GPT folder name, and the GUID embedded in `gPCFileSysPath` are the same GPO GUID. This is the join key between halves; it is not a link and not a setting [Microsoft Learn: Group Policy Storage](https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/group-policy-storage).

**Logical half — GPC attributes.** The directory object carries `displayName`, version and status information, extension registration lists (`gPCMachineExtensionNames`, `gPCUserExtensionNames`), the `gPCFileSysPath` pointer, an optional `gPCWQLFilter` link and a DACL. It is discoverable by LDAP and is the object on which [[security-filtering|security filtering]] is decided.

**Physical half — GPT files.** The folder contains `gpt.ini` (the version file), `Machine\` and `User\` subdirectories, registry policy files, security templates, scripts and preference XML. Machine-side `registry.pol` maps to HKLM and user-side `registry.pol` maps to HKCU; the hive is determined by the file's location, not by a field inside it [Microsoft Open Specifications: MS-GPREG Registry Policy Message Syntax](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpreg/5c092c22-bf6b-4e7f-b180-b20743d368f5).

**Third element — the link.** A GPO's scope is not inside the GPO. [[gpo-links|Links]] reside on site, domain and OU objects in `gPLink`, so a single GPO can have several links with independent options.

**Authority metadata.** [[registry-policy-and-admx|ADMX/ADML]] files describe which settings can be authored and how they map to registry values. Since Vista they live in a domain Central Store under `Policies\PolicyDefinitions`, not inside each GPT; before Vista, ADM files were copied into each GPO. This is version-dependent, and it changes what an editor displays rather than what clients enforce.

## Relevant components and structure

| Element | Where it lives | Function |
|---|---|---|
| GPO GUID | Both halves | Join key |
| GPC metadata | Domain partition LDAP | Discovery, versions, extension list, path, DACL |
| `gpt.ini` | GPT root | Client-side version detection |
| `Machine\registry.pol`, `User\registry.pol` | GPT subfolders | Registry policy instructions |
| `.inf` security templates | GPT | Security Settings CSE input |
| Scripts, preference XML | GPT | Scripts and preferences CSEs input |
| `gPLink`, `gpOptions` | SOM objects | Link placement, order, enforcement and blocking |

A GPO also has two configurable halves: [[computer-configuration|Computer Configuration]] and [[user-configuration|User Configuration]]. Either half can be disabled entirely, which removes that side from processing as a startup or sign-in optimization [Microsoft Learn: Group Policy Management Console in Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-management-console).

## How it works — creation to consumption

Authoring writes the GUID-named LDAP object and the GUID-named folder, then populates both with the same logical settings expressed differently: metadata and pointers in the GPC, instructions and files in the GPT. The GPC records which CSE GUIDs the GPO invokes, so the core engine knows which extensions to call [Microsoft Open Specifications: MS-GPOD Group Policy Extensions](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/896f59a5-5b72-4fb5-b1d4-8d007fdd6cb3). Links on SOM objects make the GPO a candidate for particular users and computers. At processing time the client reads the GPC to obtain the path and version, reads the GPT over SMB, checks its own version state, and invokes the relevant extensions only when data or the GPO list changed. The configured structure therefore ends as local registry, security and filesystem state — never as a copy of the GPO itself.

## Diagram

**Figure: Anatomy of a GPO — logical and physical halves joined by GUID.**

```mermaid
flowchart LR
  G["GPO identity: GUID"] --> L["GPC: groupPolicyContainer object"]
  G --> P["GPT: GUID-named SYSVOL folder"]
  L --> A["displayName, version, status, DACL"]
  L --> B["gPCFileSysPath, extension GUIDs, gPCWQLFilter"]
  P --> C["gpt.ini plus Machine and User folders"]
  C --> D["registry.pol, .inf, scripts, preference XML"]
  S["SOM object: gPLink, gpOptions"] --> G
  B -. "path resolves by same GUID" .-> P
```

The GUID node is the identity, not a stored setting. The GPC branch contains metadata used for discovery and filtering; the GPT branch contains the settings files that CSEs consume. The SOM node is external to the GPO — it holds the link. The dotted arrow is the `gPCFileSysPath` pointer resolved against the same GUID.

**Sources:** [Microsoft Open Specifications: MS-GPOD Group Policy Structure](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/260b58dc-da14-400b-8b82-6abbfd529fbf); [Microsoft Learn: Group Policy Storage](https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/group-policy-storage); [Microsoft Open Specifications: MS-GPREG Registry Policy Message Syntax](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpreg/5c092c22-bf6b-4e7f-b180-b20743d368f5).

## Common misconceptions

- "The ADMX file in the Central Store is the applied setting." It is authoring metadata; `registry.pol` in the GPT carries the instruction [Microsoft Support: Create and Manage Central Store](https://learn.microsoft.com/en-us/troubleshoot/windows-client/group-policy/create-and-manage-central-store).
- "A GPO is deleted when its link is deleted." The link and the GPO are separate objects.
- "Every setting is registry policy." Security settings, scripts and preferences use different files and extensions.
- "Enabled and Not Configured mean the same thing." A policy state is one of Enabled, Disabled or Not Configured, and only the first two write a managed value [Microsoft Learn Training: Define GPOs](https://learn.microsoft.com/en-us/training/modules/implement-group-policy-objects/2-define-gpos).

## Defensive and administrative relevance

When reviewing a GPO, inspect both halves. A missing or stale GPT, an extension list that does not match the files present, or an ACL that permits reading metadata but not files all produce failure symptoms that look like "the policy is configured but not applied".

## Verification and investigation

Compare the GPC's `gPCFileSysPath` and version with the GPT's `gpt.ini` and file contents. ADSI Edit exposes the directory attributes; SYSVOL paths can be examined on a domain controller. `gpresult /h` shows which GPOs were applied or denied for a real subject, which is the effective-side counterpart of the structural view.

## Limitations — what this page does not tell you

This page does not tell you which GPO applies to a specific user or computer, the effective value of any setting, or the exact version-integer algorithm used by every extension. It does not enumerate all CSE file formats, describe multiple local GPO models, or document domain-specific template placement where legacy ADM files remain in use.

## Related concepts

- [[gp-fundamentals]] — the GPO in the overall lifecycle
- [[gpc]] — the LDAP half
- [[gpt]] — the file half
- [[gpo-storage]] — replication and synchronization of the halves
- [[gpo-links]] — scope metadata stored outside the GPO
- [[registry-policy-and-admx]] — how authored settings become `registry.pol`
