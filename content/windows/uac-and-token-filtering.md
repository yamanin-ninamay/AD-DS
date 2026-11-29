---
title: "UAC and Token Filtering"
section: windows
slug: uac-and-token-filtering
aliases: ["UAC", "User Account Control", "Filtered Token", "Admin Approval Mode"]
summary: "User Account Control creates a filtered token for interactive administrative logons and requires per-process elevation to obtain the full token; access checks consume whichever token the process holds."
related:
  - security-tokens
  - mandatory-integrity-control
  - permission-evaluation
  - user-rights
  - logon-sessions
  - windows-laps
refs:
  - title: "How User Account Control works"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/security/application-security/application-control/user-account-control/how-it-works"
    section: "UAC process; sign-in; consent vs credential prompt; secure desktop"
    date: "2026-04-23"
  - title: "User Account Control settings and configuration"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/security/application-security/application-control/user-account-control/settings-and-configuration"
    section: "Registry values, GPO path and CSP names; defaults table"
    date: "2026-05-14"
  - title: "Teach Your Apps To Work With Windows Vista User Account Control"
    author: "Microsoft MSDN Magazine (Chris Corio)"
    url: "https://learn.microsoft.com/en-us/archive/msdn-magazine/2007/january/teach-your-apps-to-work-with-windows-vista-user-account-control"
    section: "Active at Logon; Creating a Filtered Token; Figures 3–5; TokenLinkedToken"
    date: "2007-01"
  - title: "Mandatory Integrity Control"
    author: "Microsoft (Win32 docs)"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/mandatory-integrity-control"
    section: "Integrity levels; integrity SIDs; mandatory policy; process creation"
    date: "2025-07-08"
  - title: "SID Attributes in an Access Token"
    author: "Microsoft (Win32 docs)"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/sid-attributes-in-an-access-token"
    section: "SE_GROUP_ENABLED; SE_GROUP_USE_FOR_DENY_ONLY"
    date: "2018-05-31"
  - title: "How AccessCheck Works"
    author: "Microsoft (Win32 docs)"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/how-dacls-control-access-to-an-object"
    section: "DACL/ACE evaluation order; enabled SIDs; implicit deny"
    date: "2018-05-31"
  - title: "User Account Control and remote restrictions"
    author: "Microsoft Support"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/windows-security/user-account-control-and-remote-restriction"
    section: "KB951016; local vs domain remote logon; LocalAccountTokenFilterPolicy"
    date: "2026-02-12"
  - title: "Administrator protection"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/security/application-security/application-control/administrator-protection"
    section: "Requirements; just-in-time elevation; profile separation; ETW events"
    date: "2026-11-20"
---

## Overview

User Account Control (UAC) makes an administrative user run with standard-user rights by default. In **Admin Approval Mode (AAM)**, an interactive administrative logon produces two [[security-tokens|access tokens]]: a filtered token and a full administrator token. Shell-launched processes inherit the filtered token until elevation is approved. This page describes token construction, how integrity and DACL checks consume the filtered token, elevation and remote logons. The mandatory integrity mechanism has a [[mandatory-integrity-control|canonical page]]; this page covers only UAC's use of it.

## Why this exists

Daily work rarely needs administrative privilege, yet a session carrying full privilege makes every launched program administrative. UAC starts `explorer.exe` with the filtered token, so child processes inherit the reduced context until elevation creates a new full-token process. A standard user receives one token, granting no more access than an administrator's filtered token [Microsoft Learn: How User Account Control works — sign-in process](https://learn.microsoft.com/en-us/windows/security/application-security/application-control/user-account-control/how-it-works) [Microsoft Learn: UAC archived overview — AAM](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-R2-and-2008/cc772207(v=ws.10)).

## Technical definition: the two-token logon

At an interactive administrative sign-in, the Local Security Authority (LSA) evaluates the initial token for elevated privileges and, if present, creates a filtered token "using a version of the `CreateRestrictedToken` API" while retaining the full token and linking the two through `TokenLinkedToken`. Both represent the same user SID in the same [[logon-sessions|logon session]]; they differ in which group SIDs are enabled and which privileges are present [Microsoft Learn: MSDN Magazine — creating a filtered token](https://learn.microsoft.com/en-us/archive/msdn-magazine/2007/january/teach-your-apps-to-work-with-windows-vista-user-account-control).

Filtering strips or marks deny-only the administrative SIDs and removes machine-impacting privileges. The canonical filtered token contains the user SID, `Everyone`, `BUILTIN\Users`, a **Medium** mandatory integrity SID, and `BUILTIN\Administrators` marked "Group used for deny only." The full token carries that SID enabled, administrative privileges, and a **High** integrity SID [Microsoft Learn: MSDN Magazine — filtered token figures](https://learn.microsoft.com/en-us/archive/msdn-magazine/2007/january/teach-your-apps-to-work-with-windows-vista-user-account-control). `SE_GROUP_USE_FOR_DENY_ONLY` is a SID attribute: access checks honor access-*denied* ACEs for that SID but ignore access-*allowed* ACEs, and the attribute cannot be reenabled in that token [Microsoft Learn: SID Attributes in an Access Token](https://learn.microsoft.com/en-us/windows/win32/secauthz/sid-attributes-in-an-access-token).

**Version dependence:** the elevated-group and removed-privilege lists (`SeDebugPrivilege`, `SeTakeOwnershipPrivilege`, `SeBackupPrivilege`, `SeRestorePrivilege`) come from Vista-era documentation, never republished as a current OS contract; retained privileges include `SeShutdownPrivilege` and `SeChangeNotifyPrivilege`. Verify with `whoami /all` on the target build [Microsoft Learn: MSDN Magazine](https://learn.microsoft.com/en-us/archive/msdn-magazine/2007/january/teach-your-apps-to-work-with-windows-vista-user-account-control) [Microsoft Learn: whoami](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/whoami).

## Architecture — where the information resides

Tokens are kernel/LSA objects associated with logon sessions, **not files**. Token contents include the user SID, group SIDs, logon SID, privileges, owner and primary-group SIDs, default DACL, primary/impersonation type, optional restricting SIDs and integrity information [Microsoft Learn: Access Tokens](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-tokens). The integrity SID lives in the token; an object's integrity label is a `SYSTEM_MANDATORY_LABEL_ACE` in its [[sacl|SACL]], and the token's mandatory policy is set by LSA at token creation [Microsoft Learn: Mandatory Integrity Control](https://learn.microsoft.com/en-us/windows/win32/secauthz/mandatory-integrity-control).

UAC controls are **configured state**: registry values under `HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System`, exposed in Group Policy under Security Options and through the `LocalPoliciesSecurityOptions` CSP [Microsoft Learn: UAC settings and configuration](https://learn.microsoft.com/en-us/windows/security/application-security/application-control/user-account-control/settings-and-configuration). `EnableLUA` is the master switch (default on), `FilterAdministratorToken` controls AAM for the built-in Administrator (default off), `ConsentPromptBehaviorAdmin` selects the prompt (default `5`), and `PromptOnSecureDesktop` defaults to on. This is distinct from the **effective** token a process holds ([[where-windows-configuration-exists]]).

## How access checks consume the filtered token

[[permission-evaluation|The access check]] operates on the token the process carries. Two aspects matter:

1. The mandatory integrity check runs **before** the DACL check. A Medium-integrity token cannot write to a higher-integrity object when its mandatory label forbids writing up, even if the DACL allows it; unlabeled objects are treated as Medium, standard users receive Medium and elevated users High [Microsoft Learn: Mandatory Integrity Control](https://learn.microsoft.com/en-us/windows/win32/secauthz/mandatory-integrity-control).
2. DACL evaluation compares ACE trustees against the token's **enabled** SIDs. The Administrators SID in a filtered token is deny-only, so an access-*allowed* ACE naming it cannot grant access while an access-*denied* ACE naming it can still deny [Microsoft Learn: How AccessCheck Works](https://learn.microsoft.com/en-us/windows/win32/secauthz/how-dacls-control-access-to-an-object) [Microsoft Learn: SID Attributes](https://learn.microsoft.com/en-us/windows/win32/secauthz/sid-attributes-in-an-access-token).

Privileges are a third, separate input: local-machine capabilities assigned through security policy, copied into logon tokens, mostly disabled by default and enabled via `AdjustTokenPrivileges`; an object [[ace|ACE]] is not a privilege. Their canonical treatment is [[user-rights]] [Microsoft Learn: Privileges](https://learn.microsoft.com/en-us/windows/win32/secauthz/privileges). Integrity is not administrative privilege either: an elevated token is High integrity *and* carries administrative SIDs and privileges. UAC filtering is also distinct from the Win32 `CreateRestrictedToken` restricted-token primitive with a double access check [Microsoft Learn: Restricted Tokens](https://learn.microsoft.com/en-us/windows/win32/secauthz/restricted-tokens).

## Elevation and remote logons

Elevation is **per process at creation time**: a manifest requesting `highestAvailable` or `requireAdministrator` (or installer detection) makes `CreateProcess` return `ERROR_ELEVATION_REQUIRED`; `ShellExecute` hands this to the Application Information service, which presents a secure-desktop consent or credential prompt and reissues `CreateProcessAsUser` with the full token. No privilege is added to a running process [Microsoft Learn: Windows Vista application development requirements](https://learn.microsoft.com/en-us/previous-versions/aa905330(v=msdn.10)). A consent prompt approves an existing administrative token; a credential prompt supplies another account [Microsoft Learn: How User Account Control works](https://learn.microsoft.com/en-us/windows/security/application-security/application-control/user-account-control/how-it-works).

**Remote logons** involve a separate mechanism from interactive AAM. UAC remote filtering prevents a *local* SAM administrator account from getting a full administrative token over network paths such as `NET USE` or WinRM; the behavior is controlled by `LocalAccountTokenFilterPolicy` (`0` filtered by default, `1` elevated), a registry value rather than a standard GPO setting in the cited articles. A *domain* account in the target's Administrators group runs with a full token on that computer, and Remote Desktop/interactive logon is treated differently from network logon [Microsoft Learn: UAC and remote restrictions](https://learn.microsoft.com/en-us/troubleshoot/windows-server/windows-security/user-account-control-and-remote-restriction). **Version dependence:** that support article is labeled as applying to Windows Vista; verify on the target OS.

**Figure: privileged logon split and the resulting access check.**

```mermaid
flowchart TD
  L["Administrative interactive logon"] --> F["LSA: filtered token, Medium IL"]
  L --> U["LSA: full token retained, High IL, linked"]
  F --> S["Shell and child processes"]
  U --> A["Application Information service on approval"]
  A --> E["New process with full token"]
  S --> C["Access check: MIC label then DACL"]
  E --> C
  C --> O["Granted or denied"]
```

The filtered token reaches ordinary processes; the full token is attached only to a newly created elevated process after approval. Both converge on the same pipeline, where the integrity label is evaluated before the DACL and the DACL uses enabled, not deny-only, SIDs [Microsoft Learn: How UAC works](https://learn.microsoft.com/en-us/windows/security/application-security/application-control/user-account-control/how-it-works) [Microsoft Learn: How AccessCheck Works](https://learn.microsoft.com/en-us/windows/win32/secauthz/how-dacls-control-access-to-an-object).

**Sources:** [Microsoft Learn: How User Account Control works](https://learn.microsoft.com/en-us/windows/security/application-security/application-control/user-account-control/how-it-works); [Microsoft Learn: MSDN Magazine — creating a filtered token](https://learn.microsoft.com/en-us/archive/msdn-magazine/2007/january/teach-your-apps-to-work-with-windows-vista-user-account-control); [Microsoft Learn: How AccessCheck Works](https://learn.microsoft.com/en-us/windows/win32/secauthz/how-dacls-control-access-to-an-object).

## Common misconceptions

- **"Elevation upgrades a running process."** Tokens are fixed at process creation [Microsoft Learn: MSDN Magazine](https://learn.microsoft.com/en-us/archive/msdn-magazine/2007/january/teach-your-apps-to-work-with-windows-vista-user-account-control).
- **"Filtered token equals Win32 restricted token."** Different primitives [Microsoft Learn: Restricted Tokens](https://learn.microsoft.com/en-us/windows/win32/secauthz/restricted-tokens).
- **"Integrity level equals privilege."** MIC precedes the DACL check, deny-only SIDs affect DACL evaluation, and privileges are separate [Microsoft Learn: Mandatory Integrity Control](https://learn.microsoft.com/en-us/windows/win32/secauthz/mandatory-integrity-control).
- **"Elevate without prompting means UAC is off."** Value `0` silently approves elevation; only disabling `EnableLUA` stops token filtering. Microsoft also treats same-desktop elevation as defense-in-depth, not a security boundary [Microsoft Support: Disable UAC](https://learn.microsoft.com/en-us/troubleshoot/windows-server/windows-security/disable-user-account-control).

## Defensive / administrative relevance

Keep `EnableLUA` and `PromptOnSecureDesktop` enabled and prefer consent over "elevate without prompting"; AAM for the built-in Administrator is off by default and needs explicit configuration plus logoff/logon or `gpupdate /force` [Microsoft Learn: UAC settings and configuration](https://learn.microsoft.com/en-us/windows/security/application-security/application-control/user-account-control/settings-and-configuration). User rights and logon rights assigned through policy separately constrain *where* privileged accounts may sign in ([[user-rights]]); "Account is sensitive and cannot be delegated" is a Kerberos/account setting, not token filtering [Microsoft Learn: Active Directory Accounts](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-default-user-accounts).

**Version dependence — Administrator protection:** a Windows 11 feature (off by default) issues just-in-time, profile-separated administrative tokens from a hidden system-generated account after explicit user authorization (Windows Hello integrated) and destroys them when the process ends. Microsoft lists LAPS-managed devices among configurations where it should not be enabled, and it was not supported on Windows Server at publication [Microsoft Learn: Administrator protection](https://learn.microsoft.com/en-us/windows/security/application-security/application-control/administrator-protection) ([[windows-laps]]).

## Verification and investigation

Observe effective state with `whoami /all`, which displays the token's user, SIDs, groups, privileges and integrity SID, including deny-only attributes [Microsoft Learn: whoami](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/whoami). Compare that with the configured values above; a policy value does not prove the token a process holds. Archived defaults differ from current ones, so current documentation is authoritative for modern systems [Microsoft Learn: UAC settings and configuration](https://learn.microsoft.com/en-us/windows/security/application-security/application-control/user-account-control/settings-and-configuration).

## Limitations — What this page does not tell you

This page does not redefine [[mandatory-integrity-control]] or the [[permission-evaluation]] algorithm; it covers only how UAC tokens feed them. It does not enumerate complete current group/privilege-removal lists, every setting value or CSP name, administrator-protection KB references, or elevation bypass, token theft and misuse of `LocalAccountTokenFilterPolicy`. It cannot tell you the configured UAC state of a particular machine without observation.

## Related concepts

- [[security-tokens]] — canonical token composition and contents
- [[mandatory-integrity-control]] — canonical integrity-level and SACL label mechanism
- [[permission-evaluation]] — how the token and security descriptor produce a decision
- [[user-rights]] — canonical home for privileges and logon rights
- [[logon-sessions]] — the session with which tokens are associated
- [[windows-laps]] — configuration Microsoft lists as incompatible with Administrator protection
