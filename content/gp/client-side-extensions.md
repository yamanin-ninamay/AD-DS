---
title: "Client-Side Extensions"
section: gp
slug: client-side-extensions
aliases: ["CSE", "Group Policy Extension"]
summary: "Client-side extensions are the isolated components that interpret a GPO's setting formats and write them into Windows; the core engine selects GPOs, while CSEs perform the actual configuration."
related:
  - gp-processing
  - registry-policy-and-admx
  - security-settings-engine
  - policy-vs-preference
  - effective-state
  - user-rights
refs:
  - title: "Group Policy overview for Windows Server"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-overview"
    section: "Client-side extensions"
    date: "2025-06-10"
  - title: "Client-side Processing of Group Policy"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/client-side-processing-of-group-policy"
    section: "GetGPOList; CSE invocation by GPO list order"
    date: "2018-05-31"
  - title: "[MS-GPOD] Group Policy Extensions"
    author: "Microsoft Open Specifications"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/896f59a5-5b72-4fb5-b1d4-8d007fdd6cb3"
    section: "CSE GUID / tool extension GUID pairs; extension lists"
    date: "2024-10-30"
  - title: "Applying Group Policy troubleshooting guidance"
    author: "Microsoft Support"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/applying-group-policy-troubleshooting-guidance"
    section: "Gather key information (GPExtensions); Events 4016 and 5016"
    date: "2026-02-12"
  - title: "Security policy settings"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings"
    section: "Security Settings extension architecture; dependencies on other OS technologies"
    date: "2017-04-19"
---

## Overview

The Group Policy core engine decides *which* Group Policy Objects (GPOs) apply, but it deliberately does not interpret their content. Client-side extensions (CSEs) are the isolated components that understand one setting family's format and apply it to the operating system [Microsoft Learn: Group Policy overview for Windows Server — client-side extensions](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-overview). This division explains why a GPO can be successfully selected yet still fail to configure a machine: selection and application are separate stages.

## Where CSE information lives

CSE registration and order are stored on the client under `HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Winlogon\GPExtensions`. The GPO records which extensions it uses in `gPCMachineExtensionNames` and `gPCUserExtensionNames`, which contain CSE GUID / administrative-extension GUID pairs [Microsoft Learn: [MS-GPOD] Group Policy Extensions](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/896f59a5-5b72-4fb5-b1d4-8d007fdd6cb3). Most extensions are a pair: one side authors settings in GPMC, the other applies them on the client.

## How CSEs are invoked

1. The client retrieves the ordered GPO list, typically via `GetGPOList`.
2. The system checks each registered CSE for stored policy data in any GPO of that list.
3. A CSE with data is called with the GPO list in processing order; a CSE without data is not called [Microsoft Learn: Client-side Processing of Group Policy](https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/client-side-processing-of-group-policy).

On [[policy-refresh|background refresh]], most CSEs reapply only when they detect a change to one of their GPOs or to the GPO list. The Group Policy operational log records CSE begin (event 4016) and successful completion (event 5016), which distinguishes "extension ran" from "setting appeared" [Microsoft Learn: Applying Group Policy troubleshooting guidance](https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/applying-group-policy-troubleshooting-guidance).

## From extension to OS subsystem

The table is the bridge from GPO configuration to [[effective-state|effective configuration]]. Each CSE ends at a different authoritative store; understanding that store is what tells you where to verify the result.

| Extension family | Applies | Resulting store / subsystem |
|---|---|---|
| Registry / Administrative Templates | `registry.pol` in the GPT | Reserved "Policies" values under HKLM/HKCU; see [[registry-policy-and-admx]] |
| Security Settings | `.inf` security templates | [[security-settings-engine|Security settings engine]] and `Secedit.sdb`, then [[user-rights|user rights]] via LSA, restricted groups via SAM, services via [[service-security-model|Service Control Manager]], [[registry-acls|registry ACLs]] and [[file-folder-acls|file/folder ACLs]] |
| Scripts | Script files in the GPT | Process execution at startup/shutdown or logon/logoff |
| Folder Redirection | User configuration | Shell folder locations; runs at user logon |
| Software Installation | MSI metadata | Installed applications; foreground only |
| Group Policy Preferences | Preference XML | Ordinary registry/file locations; see [[policy-vs-preference]] |

The Security Settings path is the clearest example: `scecli.dll` implements the CSE, downloads `.inf` files from SYSVOL, merges them by precedence into `Secedit.sdb`, and the engine applies them through LSA, SAM, the Service Control Manager, the registry and the file system [Microsoft Learn: Security policy settings — Security Settings extension architecture and dependencies](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings).

## Misconceptions and version-dependent behavior

- **"A registered CSE always runs."** It is called only if data for it exists in the applicable GPO list, and refresh change detection can skip reapplication.
- **"CSE success means the setting is effective."** It means the extension completed; some settings take effect only at logon or after a subsystem reload, and later direct edits are a separate layer.
- **"All extensions run on refresh."** Folder Redirection and Software Installation are foreground-only; scripts execute at their triggers.
- Extension GUID lists, CSE names and log event details are stable conceptually but version-dependent in detail; exported `GPExtensions` data should be read from the system in question.

## Limitations — What this page does not tell you

This page does not list all CSE GUIDs, define each extension's merge algorithm, document custom extension development, or describe preference item-level targeting syntax. It does not tell you whether a particular CSE succeeded on a given machine, which settings it wrote, or what the resulting access token contains; use [[gp-results]], the operational log and the subsystem-specific pages for that. Slow-link threshold defaults per CSE are not covered.

## Related concepts

[[gp-processing]], [[registry-policy-and-admx]], [[security-settings-engine]], [[policy-vs-preference]], [[effective-state]], [[user-rights]], [[service-security-model]], [[registry-acls]], [[file-folder-acls]]
