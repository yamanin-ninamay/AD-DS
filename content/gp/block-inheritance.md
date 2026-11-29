---
title: "Block Inheritance"
section: gp
slug: block-inheritance
aliases: ["Block Policy Inheritance"]
summary: "Block Inheritance is a container property that stops non-enforced GPO links from higher sites, domains and parent OUs from being inherited."
related:
  - gp-inheritance
  - enforced-gpos
  - gpo-links
  - lsdou
  - gpo-scope
  - inheritance
refs:
  - title: "[MS-GPOL] Domain SOM Search"
    author: "Microsoft Open Specifications (cindyle)"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/08090b22-bc16-49f4-8e10-f27a8fb16d18"
    section: "gpOptions semantics and GPLinkOptions"
    date: "2024-10-30"
  - title: "Group Policy processing for Windows"
    author: "Microsoft (Orin-Thomas)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing"
    section: "Block Inheritance; Enforced GPOs"
    date: "2025-06-16"
  - title: "Diagnose Scope, Precedence, Filtering, and Targeting"
    author: "Microsoft Learn Training (Orin-Thomas)"
    url: "https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope"
    section: "Evaluate inheritance controls"
    date: "2026-08-01"
  - title: "Set-GPInheritance (GroupPolicy)"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/powershell/module/grouppolicy/set-gpinheritance?view=windowsserver2025-ps"
    section: "Description and notes"
    date: "n.d."
  - title: "Implement Group Policy Object scope and inheritance"
    author: "Microsoft Learn Training"
    url: "https://learn.microsoft.com/en-us/training/modules/create-configure-group-policy-objects-active-directory/3-implement-object-scope-inheritance"
    section: "Evaluating precedence; Inheritance tab limitations"
    date: "n.d."
---

## Overview

Block Inheritance is a property of a site, domain or organizational unit that prevents non-enforced GPO links from higher containers in the hierarchy from being applied to objects in that container. It changes the candidate list during [[gp-processing|processing]]; it does not modify any GPO [Microsoft Learn: Group Policy processing for Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing).

It is unrelated to [[inheritance|ACL inheritance]], which propagates ACEs between securable objects. Block Inheritance operates on link selection in the Group Policy hierarchy, not on security descriptors.

## Where the data lives

The setting is the `gpOptions` attribute on the SOM object. A value of `1` means that non-enforced links from SOMs higher in the AD hierarchy must be ignored; links to the SOM itself are unaffected. The default is `0`. Enforcement, by contrast, is a bit in each `gPLink` entry on the same or a different SOM [Microsoft Open Specifications: MS-GPOL Domain SOM Search](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/08090b22-bc16-49f4-8e10-f27a8fb16d18).

| Control | Kind | Attribute | Stored on |
|---|---|---|---|
| Block Inheritance | Container property | `gpOptions = 1` | Site, domain or OU object |
| Enforced link | Link property | `GPLinkOptions 0x2` | Entry in `gPLink` on a SOM |
| Disabled link | Link property | `GPLinkOptions 0x1` | Entry in `gPLink` on a SOM |

## How it works

1. The client walks the SOM chain for the target: site, domain, parent OUs, then the object's own OU.
2. At a container with `gpOptions = 1`, links collected from higher SOMs are discarded **unless** they are enforced.
3. GPOs linked directly to the blocking container are still processed; blocking does not exclude them.
4. [[security-filtering|Security filtering]], [[wmi-filtering|WMI filtering]], [[link-order|link order]] and CSE merge semantics then operate on the surviving list [Microsoft Learn Training: Diagnose Scope, Precedence, Filtering, and Targeting](https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope).

Microsoft's PowerShell documentation states that enforced GPOs cannot be blocked [Microsoft Learn: Set-GPInheritance](https://learn.microsoft.com/en-us/powershell/module/grouppolicy/set-gpinheritance?view=windowsserver2025-ps). This is the reason [[enforced-gpos|Enforced]] and Block Inheritance must always be considered as a pair.

## Common misconceptions

- "Blocking stops every parent GPO." It stops non-enforced inherited links; enforced parent links and the container's own links remain.
- "Blocking deletes or disables the parent GPO." Nothing changes in the GPO's [[gpc|GPC]] or [[gpt|GPT]]; only the client's candidate list changes.
- "Block Inheritance is ACL inheritance blocking." Different mechanism and different data.
- "The GPMC Inheritance tab proves blocking worked." It omits site-linked policies, security filtering and WMI filtering [Microsoft Learn Training: Implement Group Policy Object scope and inheritance](https://learn.microsoft.com/en-us/training/modules/create-configure-group-policy-objects-active-directory/3-implement-object-scope-inheritance).

## Defensive and administrative relevance

Blocking is used to isolate an OU from domain-wide policy, but it can silently remove baseline security settings. An audit should record which containers have `gpOptions = 1` and which inherited links were consequently excluded, then compare that intent with the settings observed on a machine. See [[gpo-auditing]] and [[gpos-and-effective-configuration]].

## Verification and investigation

Inspect `gpOptions` on the container with a directory tool such as [[adsi-edit|ADSI Edit]] and review the `gPLink` entries on higher SOMs for the enforced bit. Use GPMC's Inheritance tab for planning only; `gpresult /h` reports the GPOs actually applied to a user and computer.

## Limitations — what this page does not tell you

This page does not tell you which settings are effective on a machine, whether a particular inherited link was enforced, or how a given CSE merges contributions from surviving GPOs. It does not document site-placement correctness, cross-domain blocking behavior in detail, or version-specific differences in how the flag is surfaced by administrative tools.

## Related concepts

- [[gp-inheritance]] — the hierarchy being modified
- [[enforced-gpos]] — the link property that resists blocking
- [[gpo-links]] — link storage in `gPLink`
- [[lsdou]] — the processing order
- [[gpo-scope]] — blocking as a stage of scope selection
- [[inheritance]] — the unrelated ACL concept
