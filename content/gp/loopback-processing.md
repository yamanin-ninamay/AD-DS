---
title: "Loopback Processing"
section: gp
slug: loopback-processing
aliases: ["Loopback", "Replace Mode", "Merge Mode"]
summary: "Loopback is a computer-configuration setting that changes which GPO list supplies user settings: Merge appends the computer's list, Replace uses only the computer's list."
related:
  - user-configuration
  - computer-configuration
  - security-filtering
  - lsdou
  - gp-processing
  - gpo-scope
refs:
  - title: "Loopback processing of Group Policy (KB 231287)"
    author: "Microsoft Support"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/loopback-processing-of-group-policy"
    section: "Summary; More information; Merge Mode; Replace Mode"
    date: "2026-02-12"
  - title: "Group Policy processing for Windows"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing"
    section: "Loopback processing mode"
    date: "2025-06-16"
  - title: "Diagnose Scope, Precedence, Filtering, and Targeting"
    author: "Microsoft Learn Training"
    url: "https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope"
    section: "Diagnose loopback processing"
    date: "2026-08-01"
  - title: "Apply Group Policy objects to Remote Desktop Services"
    author: "Microsoft Support"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/apply-group-policy-objects-rds"
    section: "User policy settings"
    date: "2026-02-12"
  - title: "Loopback processing with merge or replace"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc782810(v=ws.10)?redirectedfrom=MSDN"
    section: "Replace vs Merge GPO list construction"
    date: "2009-10-08"
  - title: "Folder redirection settings are still applied from Group Policy (KB 328008)"
    author: "Microsoft Support"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/settings-applied-group-policy"
    section: "Cause; Resolution"
    date: "2025-01-15"
  - title: "Fixing Core Group Policy problems — Loopback Processing (archived)"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc779631(v=ws.10)"
    section: "Loopback processing"
    date: "n.d."
---

## Overview

Loopback processing is a **computer configuration** setting that changes which Group Policy Object (GPO) list supplies **user** settings on a given machine. Normally a GPO linked to a computer's site, domain or OU contributes only [[computer-configuration|Computer Configuration]], and a GPO linked to a user's OU contributes only [[user-configuration|User Configuration]]. Loopback bridges that split: user settings are selected from the computer's location instead of, or in addition to, the user's location [Microsoft Learn: Group Policy processing for Windows — loopback processing mode](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing). Its documented uses include kiosks, classrooms, labs, reception areas and Remote Desktop Services servers.

## Where the setting lives

The setting is `Computer Configuration > Policies > Administrative Templates > System > Group Policy > Configure user Group Policy loopback processing mode`. It is itself a managed registry policy value delivered by a computer-side GPO, and the GPO that enables loopback must have **both** Computer Configuration and User Configuration enabled; otherwise the user-side half cannot be processed [Microsoft Learn: Group Policy processing for Windows — loopback processing mode](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing).

## How it works

| Mode | GPO list used for user settings | Effect on conflict |
|---|---|---|
| **Merge** | The user's normal list is gathered, then the computer's list is appended | Computer-scope user settings are processed last and therefore win |
| **Replace** | The user's list is not gathered; only the computer's list is used | User settings in GPOs linked only to the user's OU do not apply |

Internally, the special behavior is described as calling `GetGPOList` twice: once for the user and once for the computer, with the results combined or one result substituted [Microsoft Learn: Loopback processing of Group Policy — Merge Mode / Replace Mode](https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/loopback-processing-of-group-policy).

**Figure: Loopback Merge versus Replace.**
```mermaid
flowchart TD
    L["Computer-side loopback setting"] --> M{"Configured mode"}
    U["User's OU GPO list"] --> M
    C["Computer's OU GPO list"] --> M
    M -->|Merge| MG["User list plus appended computer list"]
    M -->|Replace| RP["Computer list only"]
    MG --> W["Computer user settings win on conflict"]
    RP --> X["User-OU-only settings do not apply"]
    W --> A["User configuration applied"]
    X --> A
    F["Security filter evaluated against user credentials"] -.-> A
```
The solid path is list construction; the dashed annotation is a frequent pitfall — the GPO list may come from the computer, but security filtering is still evaluated against the **user's** credentials [Microsoft Learn: Fixing Core Group Policy problems — Loopback Processing](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc779631(v=ws.10)). For the precedence consequence of appending a list, see [[lsdou]].

**Sources:** [Microsoft Learn: Loopback processing of Group Policy (KB 231287)](https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/loopback-processing-of-group-policy), [Microsoft Learn: Group Policy processing for Windows — loopback processing mode](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing), [Microsoft Learn: Loopback processing with merge or replace](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc782810(v=ws.10)?redirectedfrom=MSDN).

## Relationships and caveats

- **AD-only.** Both the computer account and user account must be in Active Directory Domain Services (AD DS); loopback does not apply to workgroup computers [Microsoft Learn: Loopback processing of Group Policy — More information](https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/loopback-processing-of-group-policy).
- **Filtering cannot be bypassed by loopback.** Microsoft states that you cannot filter the user settings applied by denying or removing Apply Group Policy and Read rights from the computer object specified for loopback; the user's credentials are validated against the GPO filter.
- **RDS scenario.** Applying user policy to session hosts commonly uses loopback so that user settings follow the server's OU; the computer account needs the relevant GPO permissions [Microsoft Learn: Apply Group Policy objects to Remote Desktop Services](https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/apply-group-policy-objects-rds).
- **Folder Redirection edge case (version-dependent).** In Replace mode, when the loopback GPO has no folder-redirection settings, "No Administrative policy specified" does not remove redirection applied by another GPO [Microsoft Learn: KB 328008](https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/settings-applied-group-policy). Treat this as a documented special case, not a general rule for all settings.

## Misconceptions

- **"Loopback changes computer configuration."** It changes the source list for *user* configuration.
- **"Replace is more secure than Merge."** It changes selection, not filtering or enforcement semantics; the same [[security-filtering|security filtering]] rules apply.
- **"Loopback works for local accounts."** It is a domain scenario requiring AD DS accounts for both sides.

## Limitations — What this page does not tell you

This page does not provide a configuration walkthrough, enumerate every setting affected by loopback, or specify the exact internal call sequence of `GetGPOList` beyond the documented two-list model. It does not tell you whether loopback is enabled on a specific host, what the effective user settings are there, or how a particular CSE behaves under Replace mode; use [[gp-results]] and local inspection for that. Site-specific and cross-domain placement concerns are version- and environment-dependent.

## Related concepts

[[user-configuration]], [[computer-configuration]], [[security-filtering]], [[lsdou]], [[gp-processing]], [[gpo-scope]], [[gp-results]]
