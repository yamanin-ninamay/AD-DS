---
title: "Registry Policy, ADMX and the Central Store"
section: gp
slug: registry-policy-and-admx
aliases: ["registry.pol", "ADMX", "ADML", "Central Store"]
summary: "ADMX/ADML files are authoring metadata in a Central Store; registry.pol in a GPO's GPT is the applied instruction file that a client-side extension writes into reserved HKLM/HKCU Policies keys."
related:
  - gpt
  - client-side-extensions
  - gpo-storage
  - policy-vs-preference
  - registry-acls
  - gpos-and-effective-configuration
refs:
  - title: "[MS-GPREG] Registry Policy Message Syntax"
    author: "Microsoft Open Specifications"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpreg/5c092c22-bf6b-4e7f-b180-b20743d368f5"
    section: "registry.pol ABNF; key/value/type/size/data; Machine versus User root"
    date: "2024-10-30"
  - title: "Registry Policy File Format"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/desktop/Policy/registry-policy-file-format"
    section: "REGFILE_SIGNATURE; record format; special value names"
    date: "2018-05-31"
  - title: "[MS-GPREG] Registry Extension Encoding Overview"
    author: "Microsoft Open Specifications"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpreg/793775cd-8dc5-4ae7-8d69-343de988fca6"
    section: "ADMX to registry.pol; limited ADMX subset"
    date: "2024-04-23"
  - title: "Create and Manage Central Store"
    author: "Microsoft Support"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-client/group-policy/create-and-manage-central-store"
    section: "The Central Store; ADMX/ADML; no ADM folder in GPT"
    date: "2026-02-12"
  - title: "Group Policy settings show as Extra Registry Settings"
    author: "Microsoft Support"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/group-policy-settings-show-as-extra-registry-settings"
    section: "Central Store versus local ADMX; EnableLocalStoreOverride"
    date: "2026-02-12"
  - title: "Administrative Template File (ADMX) Format"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/admx-schema"
    section: "ADMX/ADML split; PolicyDefinitions schema"
    date: "2018-05-31"
---

## Overview

Three different artifacts are easy to conflate: **ADMX/ADML files** define what can be edited and how a setting maps to a registry value; **registry.pol** is the binary instruction file stored inside a Group Policy Object's (GPO's) Group Policy Template (GPT); and the **Policies registry keys** on a client are the resultant configuration an application reads. Only the last of these is effective state in an Active Directory Domain Services (AD DS) domain.

## Where each artifact lives

ADMX/ADML files reside in a domain **Central Store** at `\\<domain>\SYSVOL\<domain>\Policies\PolicyDefinitions\`, with language-specific `.adml` files in subfolders such as `en-US` [Microsoft Learn: Create and Manage Central Store](https://learn.microsoft.com/en-us/troubleshoot/windows-client/group-policy/create-and-manage-central-store). The GPO's GPT contains `Machine\registry.pol` and `User\registry.pol` but not template definitions. The client writes managed values into reserved "Policies" branches under HKLM (machine) and HKCU (user). The GPC's file-system path attribute points the client at the GPT; [[gpo-storage]] covers the two-part storage model.

**Figure: From authoring metadata to enforced registry value.**
```mermaid
flowchart TD
    A["ADMX/ADML in Central Store: authoring metadata"] --> B["GPMC setting editor"]
    H["Local PolicyDefinitions override"] -.-> B
    B --> C["GPT: Machine or User registry.pol"]
    C --> D["Registry client-side extension"]
    D -->|Machine file| E["HKLM Policies values"]
    D -->|User file| F["HKCU Policies values"]
    E --> G["Compliant application reads key and disables UI"]
    F --> G
```
The solid path is applied configuration; the dashed input changes what an administrator can *see and edit*, not what clients enforce. A GPMC can be forced to use local `C:\Windows\PolicyDefinitions` instead of the Central Store through `EnableLocalStoreOverride`, producing differences such as "Extra Registry Settings" [Microsoft Learn: Group Policy settings show as Extra Registry Settings](https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/group-policy-settings-show-as-extra-registry-settings).

**Sources:** [Microsoft Learn: Create and Manage Central Store](https://learn.microsoft.com/en-us/troubleshoot/windows-client/group-policy/create-and-manage-central-store), [Microsoft Learn: [MS-GPREG] Registry Policy Message Syntax](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpreg/5c092c22-bf6b-4e7f-b180-b20743d368f5), [Microsoft Learn: Group Policy settings show as Extra Registry Settings](https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/group-policy-settings-show-as-extra-registry-settings).

## How registry.pol works

MS-GPREG specifies a binary format: a signature/version header followed by instructions of the form `[key; value; type; size; data]`. The key field does **not** contain `HKLM` or `HKCU` — placement of the file under `Machine` or `User` determines the root [Microsoft Learn: [MS-GPREG] Registry Policy Message Syntax](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpreg/5c092c22-bf6b-4e7f-b180-b20743d368f5). The Registry CSE applies instructions **sequentially in file order**, so order is semantically significant; the format also supports special instructions such as `**DeleteValues`, `**Del.<valuename>`, `**DelVals`, `**DeleteKeys` and `**SecureKey` [Microsoft Learn: Registry Policy File Format](https://learn.microsoft.com/en-us/previous-versions/windows/desktop/Policy/registry-policy-file-format). Managed policy values are rewritten each refresh and removed when the GPO leaves scope, unlike [[policy-vs-preference|preference]] values.

## Authoring limits and version-dependent behavior

ADMX metadata supports only a subset of `registry.pol` syntax, so not every registry-based setting can be authored through Administrative Templates; custom tools can write instructions templates cannot express [Microsoft Learn: [MS-GPREG] Registry Extension Encoding Overview](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpreg/793775cd-8dc5-4ae7-8d69-343de988fca6). A setting's "Supported on" information identifies operating systems or applications that honor it — a target that does not qualify ignores it. Before Windows Vista, ADM files were copied into each GPO's GPT; Vista introduced ADMX/ADML and the Central Store, and "the ADM folder is no longer created in a GPO" [Microsoft Learn: Create and Manage Central Store](https://learn.microsoft.com/en-us/troubleshoot/windows-client/group-policy/create-and-manage-central-store). Statements about template location must therefore be tied to the OS generation.

## Misconceptions

- **"ADMX files are the applied settings."** They are metadata; the applied data is `registry.pol` and the resulting registry value.
- **"registry.pol stores HKLM/HKCU paths."** The hive is implied by the GPT folder.
- **"Any registry.pol instruction can be authored in GPMC."** ADMX covers only a subset of the format.

## Limitations — What this page does not tell you

This page does not document the full ADMX schema, enumerate every special instruction, describe a template-authoring procedure, or detail `**SecureKey` security-descriptor propagation. It does not tell you which values exist on a particular host, whether a setting is supported by a target application, or what an application does with a policy key; verify with [[gp-results]], registry inspection and the application's documentation. [[registry-acls]] covers the ACLs on the resulting keys, not the values themselves.

## Related concepts

[[gpt]], [[client-side-extensions]], [[gpo-storage]], [[policy-vs-preference]], [[registry-acls]], [[gpos-and-effective-configuration]], [[gpc]]
