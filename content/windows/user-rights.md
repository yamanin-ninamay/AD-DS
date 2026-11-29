---
title: "User Rights"
section: windows
slug: user-rights
aliases: ["User Rights Assignment", "Privilege", "Logon Right"]
summary: "User rights are computer-scoped capabilities assigned to principals; this page traces them from policy assignment through token capture at next logon to runtime privilege checks."
related:
  - security-policy
  - security-tokens
  - windows-security-architecture
  - permission-evaluation
  - windows-security-objects
  - service-accounts
  - local-security-policy
  - uac-and-token-filtering
refs:
  - title: "Configuring User Rights"
    author: "Microsoft TechNet Archive"
    url: "https://learn.microsoft.com/en-us/previous-versions/tn-archive/dd277404(v=technet.10)"
    section: "Logon rights vs privileges; cumulative rights; Deny precedence; local vs effective policy"
    date: "2009-03-24"
  - title: "User Rights Assignment - Windows 10"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/user-rights-assignment"
    section: "Overview; setting and constant name table"
    date: "2021-12-16"
  - title: "Privileges"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/privileges"
    section: "Definition; local scope; held vs enabled; privilege check behavior"
    date: "2018-05-31"
  - title: "Access this computer from the network"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/access-this-computer-from-the-network"
    section: "Reference; default values; policy management; application timing; potential impact"
    date: "2021-06-11"
  - title: "Security policy settings"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings"
    section: "Security settings policy processing"
    date: "2017-04-19"
  - title: "whoami"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/whoami"
    section: "Parameters (/priv, /groups)"
    date: "2025-05-23"
---

## Overview

User rights are capabilities assigned to security principals at the level of a computer, not at the level of an object. Microsoft divides them into **logon rights** — ways an account may log on, such as interactive, network, batch and service, with Deny counterparts — and **privileges**, which permit system actions such as backing up files or loading drivers [Microsoft Learn: Configuring User Rights — categories](https://learn.microsoft.com/en-us/previous-versions/tn-archive/dd277404(v=technet.10)). Rights must not be confused with permissions: permissions are ACEs on a securable object ([[windows-security-objects]]).

## Why this exists

Some actions cannot be expressed as an object ACL. Whether an account may log on at a console, start a service or shut down a machine is a property of the computer and the caller, not of a particular file or registry key. Rights assignments answer that class of question and are then captured into tokens for runtime checks.

## Technical definition and storage

Each right has both a Group Policy display name and a constant name used in APIs and events, for example `SeInteractiveLogonRight`, `SeNetworkLogonRight`, `SeServiceLogonRight`, `SeBatchLogonRight`, `SeBackupPrivilege`, `SeDebugPrivilege` and `SeSecurityPrivilege`; Microsoft's User Rights Assignment reference enumerates the settings [Microsoft Learn: User Rights Assignment — setting table](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/user-rights-assignment). Rights live in the LSA policy database, exposed through `HKLM\SECURITY` and the LSA APIs `LsaAddAccountRights`, `LsaEnumerateAccountRights` and `LsaEnumerateAccountsWithUserRight` [Microsoft Learn: Privileges — LSA functions](https://learn.microsoft.com/en-us/windows/win32/secauthz/privileges). Group Policy delivers assignments as security settings in `.inf` files from SYSVOL, which are merged into `Secedit.sdb` before application through LSA [Microsoft Learn: Security policy settings — processing](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings).

## How it works

Rights granted through multiple groups are cumulative. A matching **Deny** logon right overrides allows coming from other groups; privileges do not have an equivalent Deny setting in User Rights Assignment [Microsoft Learn: Configuring User Rights — cumulative and Deny](https://learn.microsoft.com/en-us/previous-versions/tn-archive/dd277404(v=technet.10)). At logon, LSA copies the applicable rights into the [[security-tokens|token]]. A privileged operation then checks whether the privilege is both **held** and **enabled**; most privileges are disabled by default [Microsoft Learn: Privileges — privilege state](https://learn.microsoft.com/en-us/windows/win32/secauthz/privileges). A privilege shown by a policy export is therefore configured state, while `whoami /priv` shows runtime state [Microsoft Learn: whoami — /priv](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/whoami). UAC Admin Approval Mode can issue a filtered token in which administrator SIDs are deny-only, so a grant in policy is not usable without elevation ([[uac-and-token-filtering]]).

Some privileges override object ACLs in narrowly defined cases — examples include Take Ownership, Manage Auditing and Security Log, Backup, Restore, Debug and Bypass Traverse Checking [Microsoft Learn: Configuring User Rights — privileges overriding permissions](https://learn.microsoft.com/en-us/previous-versions/tn-archive/dd277404(v=technet.10)). These are exceptions to the normal rule that access is decided by the object's DACL ([[permission-evaluation]]).

## Defaults and environment-specific state

Defaults differ by role. *Access this computer from the network* includes principals such as Everyone, Administrators, Users and Backup Operators on member servers and clients, and additionally Authenticated Users, Enterprise Domain Controllers and Pre-Windows 2000 Compatible Access on domain controllers [Microsoft Learn: Access this computer from the network — defaults](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/access-this-computer-from-the-network). *Log on as a service* is documented with Network Service as the default, while the same source notes that Network Service holds the right by definition rather than through the GPO setting [Microsoft Learn: Log on as a service — defaults and notes](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/log-on-as-a-service). Removing broad principals can break domain-controller logon, SMB or COM+ access, IIS components and failover clustering; verify before treating a default as universally safe to remove.

**Figure: User-rights lifecycle and verification points.**
```mermaid
flowchart TD
  A[GPO security setting or local policy] --> B[Security Settings CSE: scecli.dll]
  B --> C[Configuration engine: scesrv.dll in services.exe]
  C --> D[Secedit.sdb and LSA policy database]
  D --> E[Next logon: rights copied into token]
  F[Group membership and special identities] --> E
  E --> G[Held privilege: enabled or disabled]
  G --> H[Runtime check by SRM or resource manager]
  H --> I[Allow, deny, or defined ACL override]
```
The diagram marks the timing boundary: policy and membership inputs (A–D, F) only reach the token at E. A matching Deny logon right wins at the logon decision, while privilege enablement is a token-state question at G.

**Sources:** [Microsoft TechNet Archive: Configuring User Rights](https://learn.microsoft.com/en-us/previous-versions/tn-archive/dd277404(v=technet.10)); [Microsoft Learn: Privileges](https://learn.microsoft.com/en-us/windows/win32/secauthz/privileges); [Microsoft Learn: Security policy settings](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings); [Microsoft Learn: whoami](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/whoami).

## Misconceptions

- No restart is required for a rights change, but it takes effect for an account **the next time that account logs on**; existing tokens retain their rights [Microsoft Learn: Access this computer from the network — Policy management](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/access-this-computer-from-the-network).
- Changing group membership is an indirect way of changing effective rights, because rights are assigned to principals and resolved into the token at logon.
- `gpresult` shows which GPOs applied; it does not show privilege enablement in a running token.

## Verification and investigation

`secedit /export /mergedpolicy /areas USER_RIGHTS` captures the currently applied merged rights state from the database [Microsoft Learn: secedit export — /mergedpolicy and /areas](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/secedit-export); `whoami /priv` and `whoami /groups` show the runtime token. Several cited pages are archived and describe older Windows versions; category definitions remain useful, but current defaults and UI details must be re-verified on the target build.

## Limitations — What this page does not tell you

This page does not list all 45 settings with current defaults, document every ACL-override behavior in detail, or explain service security descriptors (see [[service-acls]]). It does not tell you which privileges are enabled in processes other than the one inspected, or whether a locally edited assignment has been superseded by a GPO — for that, compare policy layers with [[security-policy]] tools.

## Related concepts

[[security-policy]], [[local-security-policy]], [[security-tokens]], [[windows-security-architecture]], [[permission-evaluation]], [[windows-security-objects]], [[service-accounts]], [[service-acls]], [[logon-sessions]]
