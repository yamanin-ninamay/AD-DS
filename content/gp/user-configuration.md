---
title: "User Configuration"
section: gp
slug: user-configuration
aliases: ["User Policy"]
summary: "User Configuration is the half of a Group Policy Object whose settings follow a security principal across machines, stored under the GPT's User folder and written to HKCU and user-scoped subsystems."
related:
  - computer-configuration
  - gpt
  - client-side-extensions
  - registry-policy-and-admx
  - loopback-processing
  - policy-vs-preference
refs:
  - title: "Define GPOs"
    author: "Microsoft Learn Training"
    url: "https://learn.microsoft.com/en-us/training/modules/implement-group-policy-objects/2-define-gpos"
    section: "Computer Configuration and User Configuration; Policies and preferences"
    date: "2026-06-05"
  - title: "[MS-GPREG] Registry Policy Message Syntax"
    author: "Microsoft Open Specifications"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpreg/5c092c22-bf6b-4e7f-b180-b20743d368f5"
    section: "Key field; Machine versus User root"
    date: "2024-10-30"
  - title: "Security policy settings"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings"
    section: "Group Policy processing; logon scripts"
    date: "2017-04-19"
  - title: "Group Policy processing for Windows"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing"
    section: "How Group Policy processing works; Loopback processing mode"
    date: "2025-06-16"
  - title: "Group Policy preferences in Windows"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-preferences"
    section: "Client-side extensions; Common configurations; Item-level targeting"
    date: "2025-06-16"
---

## Overview

User Configuration is the half of a Group Policy Object (GPO) whose settings apply to a user regardless of which computer is used, processed in user policy mode against the domain user account [Microsoft Learn: Define GPOs — Computer Configuration and User Configuration](https://learn.microsoft.com/en-us/training/modules/implement-group-policy-objects/2-define-gpos). In an Active Directory Domain Services (AD DS) domain, GPO links are to sites, domains and organizational units — never directly to a user object — so a user's applicable list is derived from the user's container chain and the logon computer's site.

## Where the data lives

The user half of the [[gpt|GPT]] is the `User` subdirectory: `User\registry.pol`, user security-setting files, logon/logoff scripts, folder-redirection settings and preference XML. `gPCUserExtensionNames` in the [[gpc|GPC]] lists the CSE GUID pairs for this half. MS-GPREG specifies that the hive is not written into each registry instruction: files under `User` are applied to `HKCU` [Microsoft Learn: [MS-GPREG] Registry Policy Message Syntax — Key field](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpreg/5c092c22-bf6b-4e7f-b180-b20743d368f5). Managed [[registry-policy-and-admx|registry policy]] writes to reserved "Policies" branches, while [[policy-vs-preference|preferences]] write to ordinary locations.

## How it works

The documented logon sequence places user processing after computer processing: the user authenticates, the ordered GPO list for the user is obtained (with [[loopback-processing|loopback]] state considered), user policy is applied, then logon scripts run [Microsoft Learn: Security policy settings — Group Policy processing](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings). User settings are reapplied on background refresh, with the same change-detection behavior as computer-side CSEs. Two extensions are especially associated with this half: Folder Redirection, which runs at user logon only, and logon scripts, which run at their trigger rather than at every refresh [Microsoft Learn: Group Policy processing for Windows — how processing works](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing). Preferences add item-level targeting so individual items can be conditionally applied [Microsoft Learn: Group Policy preferences in Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-preferences).

## Precedence and relationships

Ordering follows [[lsdou]] within the user list as well: local, site, domain, parent OU, then the OU closest to the user, with link order 1 applied last. Loopback is the exception that redirects the source list: in Merge mode the computer's list is appended to the user's list and wins on conflict; in Replace mode the user's list is discarded. A GPO's User Configuration half can also be disabled, which is a documented optimization for computer-only GPOs.

## Misconceptions and version-dependent behavior

- **"User settings follow the user everywhere."** They follow the user *within the scope of linked GPOs*; a different computer's site or OU links can change the result, and loopback can override the user's own list.
- **"Preferences are managed policy."** They deploy through GPOs but write to unmanaged locations and tattoo by default; see [[policy-vs-preference]].
- **"A HKCU value proves policy applied."** Managed policy and a direct user edit can coexist in different keys; check the reserved "Policies" branch and the [[gp-results]] report.
- Logon script execution mode and folder-redirection behavior vary with OS version and configuration; treat specific timing claims as version-dependent.

## Limitations — What this page does not tell you

This page does not enumerate user settings, describe profile or folder-redirection internals, explain preference item-level targeting syntax, or give a configuration procedure. It does not tell you which user settings are effective on a particular host or session, whether a logon script succeeded, or how a GPO interacts with MDM/CSP user policies; those require [[gp-results]], event logs and inspection of the local state.

## Related concepts

[[computer-configuration]], [[gpt]], [[client-side-extensions]], [[registry-policy-and-admx]], [[loopback-processing]], [[policy-vs-preference]], [[gp-processing]]
