---
title: "GPT"
section: gp
slug: gpt
aliases: ["Group Policy Template", "Group Policy Folder"]
summary: "The GPT is the SYSVOL folder that holds a GPO's actual settings files, replicated by FRS or DFSR rather than by AD replication."
related:
  - gpc
  - gpo-storage
  - gpo-structure
  - sysvol
  - registry-policy-and-admx
  - gp-processing
  - file-folder-acls
refs:
  - title: "Group Policy Storage"
    author: "Microsoft (archived SDK docs)"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/group-policy-storage"
    section: "GPT; FRS replication; synchronization requirement"
    date: "2018-05-31"
  - title: "[MS-GPOD] Group Policy Structure"
    author: "Microsoft Open Specifications (cindyle)"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/260b58dc-da14-400b-8b82-6abbfd529fbf"
    section: "Physical component; GPO path"
    date: "2024-10-30"
  - title: "[MS-GPREG] Registry Policy Message Syntax"
    author: "Microsoft Open Specifications"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpreg/5c092c22-bf6b-4e7f-b180-b20743d368f5"
    section: "Key field; Machine versus User root"
    date: "2024-10-30"
  - title: "Create and Manage Central Store"
    author: "Microsoft Support"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-client/group-policy/create-and-manage-central-store"
    section: "The Central Store; ADMX/ADML"
    date: "2026-02-12"
  - title: "Group Policy processing for Windows"
    author: "Microsoft (Orin-Thomas)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing"
    section: "How processing works; Group Policy refresh"
    date: "2025-06-16"
---

## Overview

The Group Policy Template (GPT) is the file-system representation of a [[gpo-structure|Group Policy Object]]. It is a GUID-named folder under `\\<domain>\SYSVOL\<domain>\Policies\{GUID}` containing the files that client-side extensions read. The [[gpc|GPC]] says *that* a GPO exists and where its content is; the GPT contains the content [Microsoft Learn: Group Policy Storage](https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/group-policy-storage).

## Where the data lives

The GPT has `Machine\` and `User\` subdirectories and a `gpt.ini` version file at its root. This layout is specified in the protocol documentation as the physical component of a GPO [Microsoft Open Specifications: MS-GPOD Group Policy Structure](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/260b58dc-da14-400b-8b82-6abbfd529fbf).

| File or folder | Consumed by | Contains |
|---|---|---|
| `gpt.ini` | Core engine | GPO version information |
| `Machine\registry.pol` | Registry CSE | Registry instructions applied to HKLM |
| `User\registry.pol` | Registry CSE | Registry instructions applied to HKCU |
| Security template `.inf` files | Security Settings CSE | Declarative security settings |
| Scripts folders | Scripts CSE | Startup, shutdown, logon and logoff scripts |
| Preference XML | Preference CSEs | Preference items and item-level targeting |

For registry policy, the hive is not encoded in the file: the file's location (`Machine` versus `User`) determines whether instructions apply under HKLM or HKCU [Microsoft Open Specifications: MS-GPREG Registry Policy Message Syntax](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpreg/5c092c22-bf6b-4e7f-b180-b20743d368f5). See [[registry-policy-and-admx]] for how authored settings become `registry.pol`.

## How it works

During processing, the client reads `gPCFileSysPath` from the GPC, connects over SMB to the domain controller's SYSVOL share, and retrieves the files needed by the extensions registered for that GPO. Version data in `gpt.ini` is compared with the client's cached state; by default, a client-side extension reapplies settings only when it detects a change to a GPO or to its GPO list [Microsoft Learn: Group Policy processing for Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing). The GPT is therefore *source data*; the registry or security database value after application is *effective* state.

## Replication difference

The GPT is replicated by the SYSVOL replication mechanism: FRS in legacy domains or DFSR in modern domains. This is independent of AD replication, which carries the GPC. Current documentation names FRS *or* DFSR, while older documentation names FRS only; which applies to a given domain is version- and migration-dependent and must be verified, not assumed. Typical DFSR behavior is roughly 15 minutes within a site and per site-link schedule between sites, whereas intra-site AD replication is usually under a minute. Because the two paths are asynchronous, a client may see a new GPC while its domain controller still serves an older GPT — a documented cause of event 1058 failures [Microsoft Support: Applying Group Policy troubleshooting guidance](https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/applying-group-policy-troubleshooting-guidance).

## ADMX/ADML placement is not GPT content

Since Windows Vista, ADMX and ADML definition files are stored in a domain Central Store at `\\<domain>\SYSVOL\<domain>\Policies\PolicyDefinitions\` rather than inside each GPO's GPT. Before Vista, ADM files were copied into each GPO. These files define what can be authored and how a setting maps to a registry value; they are metadata, not applied settings. A management console can be forced to use local `C:\Windows\PolicyDefinitions` files, which changes what the administrator sees but not what clients enforce [Microsoft Support: Group Policy settings show as Extra Registry Settings](https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/group-policy-settings-show-as-extra-registry-settings).

## Common misconceptions

- "ADMX files in SYSVOL are the policy." They are authoring definitions; applied instructions live in `registry.pol` or `.inf` files.
- "GPT permissions equal GPC permissions." The GPT has a [[file-folder-acls|filesystem ACL]]; the GPC has an AD DACL. They are separate and independently editable.
- "One half replicating means both are current." The halves replicate independently.

## Defensive and administrative relevance

Auditing a GPO requires checking that the GPT exists on each relevant domain controller, that `gpt.ini` and the GPC version agree, and that the file ACLs allow the processing account to read the files. [[sysvol|SYSVOL]] health is therefore a Group Policy dependency, not merely a file-share concern.

## Verification and investigation

Inspect the path named in `gPCFileSysPath` on a domain controller and compare `gpt.ini` with the GPC version. `gpresult /h` reveals whether a GPO was denied because its files could not be read; event 1058 specifically points to failed GPT file access, with FRS/DFSR latency among the listed causes.

## Limitations — what this page does not tell you

This page does not tell you which settings are effective on a client, whether a particular domain's SYSVOL uses FRS or DFSR, or the complete binary format of every file in the GPT. It does not cover local GPO storage, MDM policy, or exact version-integer semantics. Whether a setting is honored also depends on the target OS and application, which this page does not assess.

## Related concepts

- [[gpc]] — the LDAP half
- [[gpo-storage]] — how both halves are stored and replicated
- [[gpo-structure]] — the GPO as a two-part virtual object
- [[sysvol]] — the share that carries GPTs
- [[registry-policy-and-admx]] — authoring definitions and `registry.pol`
- [[gp-processing]] — how the client consumes GPT files
