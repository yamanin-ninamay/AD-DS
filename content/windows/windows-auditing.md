---
title: "Windows Auditing"
section: windows
slug: windows-auditing
aliases: ["Audit Policy", "Security Log", "Event Log"]
summary: "Windows auditing turns configured audit policy and object SACLs into observed events; this page covers basic versus advanced policy, where events are produced and which channels retain them."
related:
  - security-policy
  - sacl
  - windows-security-objects
  - logon-sessions
  - lsass
  - security-event-logs
  - windows-audit-policies
refs:
  - title: "Advanced Audit Policy Configuration settings"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/advanced-audit-policy-configuration"
    section: "Category/subcategory tables; event placement; default values"
    date: "2025-05-29"
  - title: "Advanced security auditing FAQ"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/auditing/advanced-security-auditing-faq"
    section: "Basic vs advanced; merge; SACL; global object access auditing; rollback"
    date: "2022-05-24"
  - title: "auditpol"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/auditpol"
    section: "Sub-commands (/get, /set, /list, /backup, /resourceSACL)"
    date: "2017-10-16"
  - title: "Event Logs"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-R2-and-2008/cc722404(v=ws.11)"
    section: "Windows Logs; Applications and Services Logs; XML infrastructure"
    date: "2013-02-22"
  - title: "wevtutil"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/wevtutil"
    section: "Syntax; el/gl/sl/qe/epl/al; /rt, XPath"
    date: "2022-10-26"
  - title: "Configure added LSA protection"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/security/credentials-protection-and-management/configuring-additional-lsa-protection"
    section: "Audit for LSA plug-ins; verify LSA protection"
    date: "2025-03-25"
---

## Overview

Windows auditing produces security records from two inputs: audit policy, which selects *categories of activity*, and object SACLs, which select *accesses to a particular object*. Policy alone does not produce object-access events; a SACL cannot override disabled policy. Events are **observed evidence** on a specific computer.

## Why this exists

Auditing answers questions that configuration data cannot: was a logon actually attempted, was a directory object modified, was a privilege used? Because it is per-computer, it must be configured and collected on the machine where the activity occurs — not only on a domain controller.

## Technical definition

**Basic audit policy** consists of nine settings under `Security Settings\Local Policies\Audit Policy`. **Advanced audit policy** lives under `Security Settings\Advanced Audit Policy Configuration\System Audit Policies`, organized into categories and subcategories such as Account Logon (Credential Validation, Kerberos Authentication Service), Logon/Logoff (Logon, Logoff, Special Logon), Object Access (File System, Registry, File Share), DS Access, Detailed Tracking, Account Management, Policy Change, Privilege Use and System [Microsoft Learn: Advanced security auditing FAQ — basic vs advanced](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/auditing/advanced-security-auditing-faq); [Microsoft Learn: Advanced Audit Policy Configuration — categories](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/advanced-audit-policy-configuration). Defensive treatment is at [[windows-audit-policies]] and event records at [[security-event-logs]].

## Where the information resides and how it works

Audit settings are GPO or local-security-policy settings; the effective policy is maintained on the computer and queryable with `auditpol /get` [Microsoft Learn: auditpol — subcommands](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/auditpol). Applying advanced audit policy through a GPO clears the computer's current audit policy before applying the resulting advanced policy. At subcategory level, higher-precedence GPOs win over lower-precedence ones, following normal GPO merge semantics from [[security-policy]].

For object access, enabling a subcategory such as *Audit File System* is only half the configuration: the object's [[sacl]] must also contain a matching audit ACE, and the requested access must match it. Global Object Access Auditing can define a SACL for the whole filesystem or registry; where both exist, the effective SACL is their combination [Microsoft Learn: Advanced security auditing FAQ — DACL vs SACL and global object auditing](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/auditing/advanced-security-auditing-faq). This is the clearest example of configured state (policy), configured object state (SACL) and effective behavior (an event) being three different things.

Basic and advanced settings do not mix cleanly. Microsoft recommends enabling the security option *Force audit policy subcategory settings to override audit policy category settings* when using advanced policy, and notes that basic settings are recorded in the effective policy and must be explicitly removed to change them [Microsoft Learn: Advanced security auditing FAQ — interactions](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/auditing/advanced-security-auditing-faq).

## Where events are produced

Event placement follows the question being asked:

- Kerberos ticket events 4768/4769 and credential-validation event 4776 occur on the authoritative domain controller; logon events 4624/4625, 4648 and 4634 occur on the accessed computer [Microsoft Learn: Advanced Audit Policy Configuration — event tables](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/advanced-audit-policy-configuration).
- Directory access and change events such as 4662 or 5136 occur on domain controllers for objects with SACLs.
- Logoff events are not fully reliable: a power loss produces none.

Logs are grouped into **Windows Logs** (Application, Security, Setup, System, ForwardedEvents) and **Applications and Services Logs** (Admin, Operational, Analytic, Debug). Analytic and Debug channels are hidden and disabled by default [Microsoft Learn: Event Logs — channel types](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-R2-and-2008/cc722404(v=ws.11)). Evidence crosses channels: logon and object-access events in Security, LSASS protected-process startup as WinInit event 12 in System, LSA plug-in failures in `Microsoft\Windows\CodeIntegrity\Operational` [Microsoft Learn: Configure added LSA protection — audit and verify](https://learn.microsoft.com/en-us/windows-server/security/credentials-protection-and-management/configuring-additional-lsa-protection).

**Figure: From audit policy to an observed event.**
```mermaid
flowchart TD
  A[Basic categories or advanced subcategories] --> B[GPO / local policy precedence merge]
  B --> C{Force subcategory override enabled?}
  C --> D[Effective audit policy: auditpol /get]
  E[Object SACL or global object access auditing] --> F{Access matches policy and SACL?}
  D --> F
  F -->|yes| G[Event on accessed computer or authoritative DC]
  G --> H[Security or other channel; retention by wevtutil]
```
The diagram separates declared policy (A–C), effective policy (D), object configuration (E), production on the correct machine (G) and retention/observation (H). A missing SACL or a SACL that does not match the requested access stops the path at F even when policy is enabled.

**Sources:** [Microsoft Learn: Advanced security auditing FAQ](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/auditing/advanced-security-auditing-faq); [Microsoft Learn: Advanced Audit Policy Configuration settings](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/advanced-audit-policy-configuration); [Microsoft Learn: auditpol](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/auditpol); [Microsoft Learn: wevtutil](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/wevtutil).

## Misconceptions and version-dependent behavior

- Auditing is per-computer, not per-user; selectivity comes from SACLs.
- Enabling an Object Access subcategory without a matching SACL produces no object-access events.
- Shares have no SACLs, so share auditing is policy-driven.
- Rolling back from advanced to basic policy requires clearing all subcategories and deleting `audit.csv` from SYSVOL [Microsoft Learn: Advanced security auditing FAQ — rollback](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/auditing/advanced-security-auditing-faq).
- `auditpol /resourceSACL` applies only to Windows 7 / Windows Server 2008 R2 [Microsoft Learn: auditpol — /resourceSACL note](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/auditpol). LSA plug-in audit events are suppressed with Smart App Control enabled or a kernel debugger attached [Microsoft Learn: Configure added LSA protection — Notes](https://learn.microsoft.com/en-us/windows-server/security/credentials-protection-and-management/configuring-additional-lsa-protection). These behaviors are version-dependent.

## Verification / defensive relevance

Use `auditpol /get` for effective policy, ACL inspection for SACLs, and `wevtutil` to enumerate, query, export and configure logs including retention (`/rt`) [Microsoft Learn: wevtutil — Parameters](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/wevtutil). Cross-check policy, SACL and channel configuration before concluding "nothing happened" from an empty query.

## Limitations — What this page does not tell you

This page does not provide a complete event-ID-to-setting mapping for every advanced subcategory, does not cover SIEM forwarding or log analytics, and does not describe audit-policy security settings for every Windows edition. It cannot tell you whether an event was generated on a machine you did not query; retention and overwrite behavior are per-log and must be checked locally.

## Related concepts

[[security-policy]], [[sacl]], [[windows-security-objects]], [[logon-sessions]], [[lsass]], [[security-event-logs]], [[windows-audit-policies]], [[dacl]], [[windows-security-architecture]], [[effective-state]]
