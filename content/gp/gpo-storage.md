---
title: "GPO Storage"
section: gp
slug: gpo-storage
aliases: ["GPO Storage Model"]
summary: "GPO storage is two separate repositories with separate replication mechanisms; storage holds configured intent, while processing and local evaluation produce effective state."
related:
  - gpc
  - gpt
  - gpo-structure
  - sysvol
  - replication
  - gp-processing
  - gpos-and-effective-configuration
refs:
  - title: "Group Policy Storage"
    author: "Microsoft (archived SDK docs)"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/group-policy-storage"
    section: "GPC and GPT; FRS replication; synchronization requirement"
    date: "2018-05-31"
  - title: "[MS-GPOD] Group Policy Structure"
    author: "Microsoft Open Specifications (cindyle)"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/260b58dc-da14-400b-8b82-6abbfd529fbf"
    section: "Logical and physical components"
    date: "2024-10-30"
  - title: "Group Policy processing for Windows"
    author: "Microsoft (Orin-Thomas)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing"
    section: "Group Policy refresh; replication timing"
    date: "2025-06-16"
  - title: "Applying Group Policy troubleshooting guidance"
    author: "Microsoft Support"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/applying-group-policy-troubleshooting-guidance"
    section: "Event ID 1058; File Replication Service Latency"
    date: "2026-02-12"
  - title: "Security policy settings - Windows 10"
    author: "Microsoft (archived)"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings"
    section: "Group Policy Objects storage; Security settings policy processing"
    date: "2017-04-19"
---

## Overview

GPO storage refers to the two repositories that hold a [[gpo-structure|Group Policy Object]]'s configured data: the [[gpc|GPC]] in Active Directory and the [[gpt|GPT]] in [[sysvol|SYSVOL]]. It does not refer to the settings on a machine. Storage is the source layer; [[gp-processing|Group Policy processing]] is the layer that selects, retrieves and applies that source, and [[gpos-and-effective-configuration|effective configuration]] is the result on a client. Keeping these layers separate is the point of this page [Microsoft Learn: Group Policy Storage](https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/group-policy-storage).

## Why this exists

Microsoft explicitly discourages storing policy data outside the GPC and GPT, because data placed elsewhere bypasses the built-in backup, restore, delete and replication mechanisms. The storage model is therefore not an arbitrary convention: it is the contract that makes policy manageable and replicable. Understanding it also explains why a setting can be present in one place and absent in another.

## Technical definition — the two halves

| Property | GPC | GPT |
|---|---|---|
| Medium | LDAP object in the domain partition | File-system folder on SYSVOL |
| Location | `CN=Policies,CN=System,<domain DN>` | `\\<domain>\SYSVOL\<domain>\Policies\{GUID}` |
| Data | Metadata: display name, version, status, extension GUID lists, path, WMI filter link, DACL | Content: `gpt.ini`, `registry.pol`, `.inf`, scripts, preference XML |
| Access protocol | LDAP | SMB |
| Replication | [[replication\|AD replication]] | FRS or DFSR (SYSVOL replication) |
| Security descriptor | AD DACL used for security filtering | Filesystem ACL controlling file reads |
| Evidence type | Configured | Configured |

The GPC `CN`, the GPT folder name and the GUID in `gPCFileSysPath` are identical; that GUID is the join key [Microsoft Open Specifications: MS-GPOD Group Policy Structure](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/260b58dc-da14-400b-8b82-6abbfd529fbf).

## Architecture — where information resides

GPOs are stored per domain. They can be linked from other domains in the forest, but the two halves remain in the GPO's own domain. Link metadata is not part of storage: `gPLink` and `gpOptions` live on site, domain and OU objects. [[directory-partitions|Directory partitions]] scope the GPC, while [[sites-and-subnets|site objects]] and subnets affect which domain controller a client uses to read the GPT.

## How the halves stay synchronized

The GPC carries version information "used to ensure that the information is synchronized with the Group Policy template information"; the GPT carries `gpt.ini`, described as the GPO version file. Microsoft states that policy settings from a GPO are applied only when the GPC and GPT are synchronized. During refresh, a CSE by default reapplies settings only if it detects a change to a GPO or to its GPO list [Microsoft Learn: Group Policy processing for Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing).

## Replication — two independent paths

The legacy storage documentation says the GPC replicates through AD replication and the GPT through the File Replication Service. Current documentation says SYSVOL replicates by FRS *or* DFSR. This is version-dependent and domain-migration-dependent; the specific mechanism in an environment must be verified rather than assumed. Typical intra-site AD replication completes in under a minute; DFSR SYSVOL replication within a site is on the order of 15 minutes, and inter-site replication follows the site-link schedule with a minimum of 15 minutes. Because the paths are independent, a change can be visible in LDAP before the corresponding file arrives at the domain controller the client is using — or the reverse. Microsoft notes that changes might not be immediately available on desktops because they must first replicate to the appropriate domain controller.

## Diagram

**Figure: GPO storage — two repositories and two independent replication paths.**

```mermaid
flowchart TB
  A["Authoring: GPMC"] --> B["GPC in domain partition"]
  A --> C["GPT in SYSVOL folder"]
  B --> D["AD replication"]
  C --> E["FRS or DFSR replication"]
  D --> F["GPC replica at another DC"]
  E --> G["GPT replica at another DC"]
  F --> H["Client LDAP query"]
  G --> I["Client SMB file read"]
  H --> J["Version and path check"]
  I --> J
```

The diagram shows that authoring writes both halves but replication carries them along different paths to each domain controller. The client's two reads converge at the version-and-path check: if the GPC points to a GPT that is not yet present or current at that domain controller, the GPO cannot be processed. This is a storage-layer failure, not a filtering decision.

**Sources:** [Microsoft Learn: Group Policy Storage](https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/group-policy-storage); [Microsoft Open Specifications: MS-GPOD Group Policy Structure](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/260b58dc-da14-400b-8b82-6abbfd529fbf); [Microsoft Learn: Group Policy processing for Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing).

## Relevant components

[[registry-policy-and-admx|ADMX/ADML]] files in the Central Store supply authoring metadata, not stored policy values. The [[security-settings-engine|Security Settings engine]] later merges `.inf` content into `Secedit.sdb`, illustrating that a stored declarative setting and a local persistent database are different things. [[ad-acls|AD ACLs]] govern the GPC; [[file-folder-acls|file ACLs]] govern the GPT.

## Common misconceptions

- "GPOs are stored in SYSVOL." Only the GPT is; the GPC is in LDAP.
- "Replication is one operation." It is two, with different mechanisms and timing.
- "If the GPC is current, the policy will apply." The GPT must be present and synchronized too; event 1058 lists FRS/DFSR latency among its causes [Microsoft Support: Applying Group Policy troubleshooting guidance](https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/applying-group-policy-troubleshooting-guidance).
- "Storage tells you what a machine has." It tells you what was configured; effective state must be observed locally.

## Defensive and administrative relevance

Audit both halves on multiple domain controllers when investigating inconsistent policy. A GPC that replicates quickly and a GPT that lags can create site-specific or DC-specific behavior that appears random from a workstation. Deleting a GPO correctly requires removing both halves through supported tooling, so that links and replicas are handled consistently.

## Verification and investigation

Read `gPCFileSysPath` and version from the GPC; inspect `gpt.ini` and the expected files at that path on each relevant domain controller. Check SYSVOL replication health separately from AD replication health. For the result side, use `gpresult /h` or Group Policy Results and then inspect the affected registry or security database; see [[gpo-auditing]] for the broader audit path.

## Limitations — what this page does not tell you

This page does not tell you whether a given domain uses FRS or DFSR, the health of either replication topology, or the effective setting on any client. It does not document exact version-integer semantics, local GPO storage, MDM policy, or how individual CSEs merge their stored inputs. Storage consistency is necessary but not sufficient for application.

## Related concepts

- [[gpc]] — the LDAP repository
- [[gpt]] — the SYSVOL repository
- [[gpo-structure]] — the virtual object formed by both halves
- [[sysvol]] — the file share carrying GPTs
- [[replication]] — AD replication mechanics
- [[gp-processing]] — the client side that consumes stored data
- [[gpos-and-effective-configuration]] — configured versus effective state
