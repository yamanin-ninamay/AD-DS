---
title: "Windows Security Architecture"
section: windows
slug: windows-security-architecture
aliases: ["Windows security subsystem"]
summary: "How Windows turns an authenticated identity into a token, enforces computer-scoped policy, and evaluates that token against securable objects — and which layer stores, applies and reports each datum."
related:
  - security-tokens
  - lsass
  - user-rights
  - windows-security-objects
  - uac-and-token-filtering
  - authentication-fundamentals
  - permission-evaluation
  - security-policy
refs:
  - title: "Windows Authentication Architecture"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/windows-authentication-architecture"
    section: "Local Security Authority; SSPI"
    date: "2016-10-12"
  - title: "Credentials Processes in Windows Authentication"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication"
    section: "Credential input for user logon; Credential provider architecture; logon component table"
    date: "2025-06-30"
  - title: "[MS-AZOD]: Internal Components"
    author: "Microsoft Open Specifications"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-azod/d28d536d-3973-4c8d-b2c9-989e3a8ba3c5"
    section: "LSA and SRM definitions"
    date: "2024-10-30"
  - title: "Access Tokens"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/access-tokens"
    section: "Access token contents; Access token APIs"
    date: "2025-07-08"
  - title: "How AccessCheck Works"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/how-dacls-control-access-to-an-object"
    section: "DACLs and ACE sequence"
    date: "2018-05-31"
  - title: "Security Principals"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-principals"
    section: "Security identifiers; Access tokens; Security descriptors"
    date: "2025-07-08"
---

## Overview

Windows security architecture is the set of local subsystems that consume identity and configuration data — much of it from Active Directory Domain Services (AD DS) — and turn it into an operating decision: who is the caller, what is the caller allowed to do, and what should be recorded. It is not one service. It is a pipeline spanning credential collection, authentication, token construction, policy storage, object-access evaluation and audit production. This page is the architectural map; the mechanisms it names have their own canonical pages: [[security-tokens]], [[sids]], [[logon-sessions]], [[lsass]], [[user-rights]], [[security-policy]], [[windows-security-objects]] and [[windows-auditing]].

## Why this exists

A directory object records group membership but does not grant access to a file. A Group Policy Object (GPO) records that a user right should be assigned but does not place it in a running token. A security descriptor records an allow ACE but does not say whether the caller's token holds the matching SID. Separating these layers prevents confusing configured intent with effective state.

## Technical definition

Authentication establishes and proves an identity; authorization decides what that identity may do. Windows implements an extensible security model in which applications call SSPI, the Windows implementation of a generic security-service interface, rather than protocol-specific APIs [Microsoft Learn: Windows Authentication Architecture — SSPI](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/windows-authentication-architecture). The Local Security Authority (LSA) is the protected subsystem that authenticates and signs users on to the local computer, maintains local security policy, translates names to and from SIDs, checks rights, validates access to objects and generates audit messages [Microsoft Learn: Windows Authentication Architecture — LSA](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/windows-authentication-architecture). The Security Reference Monitor (SRM) is the kernel-mode component that implements authorization and the access-check algorithm, comparing ACEs in a security descriptor with SIDs in a token [Microsoft Learn: MS-AZOD — Internal Components](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-azod/d28d536d-3973-4c8d-b2c9-989e3a8ba3c5).

Three names are frequently merged but are not interchangeable: **LSA** is a subsystem, **LSASS** (`lsass.exe`) is the process that hosts it and stores credentials for active sessions, and **local security policy** is the rule set LSA maintains [Microsoft Learn: Credentials Processes — LSA](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication).

## Architecture / where the information resides

| Layer | Datum | Storage / source | Notes |
|---|---|---|---|
| Source data | Domain accounts, groups, domain policy | AD DS on domain controllers | Directory data, reached over LDAP / via Netlogon [Microsoft Learn: Credentials Processes — SAM and domain authority](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication) |
| Source data | Local accounts and local groups | Local SAM database (`samsrv.dll`), except domain controllers in the usual sense | Supplies local groups and local account validation [Microsoft Learn: Security Principals — Accounts and groups](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-principals) |
| Enforced configuration | Account privileges, audit policy, security options | LSA policy database; registry `HKLM\SECURITY` | Contains policy settings, defaults and cached logon credentials [Microsoft Learn: Credentials Processes — LSA database](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication) |
| Declared configuration | GPO metadata and settings files | GPC in AD DS; GPT in SYSVOL, including security-setting `.inf` files | Delivered by the Security Settings client-side extension [Microsoft Learn: Security policy settings — GPO storage](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings) |
| Object configuration | DACL and SACL | Security descriptor carried with the object: NTFS volume, registry hive, directory, service database or kernel object | One model spans many object classes [Microsoft Learn: Securable Objects](https://learn.microsoft.com/en-us/windows/win32/secauthz/securable-objects) |
| Runtime state | Access tokens, logon sessions | Kernel objects created at logon | Not persisted configuration; they are captured from source data at token creation [Microsoft Learn: Access Tokens](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-tokens) |

## Relevant components

Winlogon collects credentials through credential providers and passes them through `secur32.dll` to LSA. Credential providers are collection mechanisms, **not** enforcement mechanisms [Microsoft Learn: Credentials Processes — Credential provider architecture](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication). `lsasrv.dll` is the LSA Server service; Netlogon maintains the secure channel to a domain controller and returns domain SIDs and rights; `samsrv.dll` stores local accounts [Microsoft Learn: Credentials Processes — logon component table](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication). The SRM and the resource manager for the object class perform evaluation.

## How it works (the authentication-to-authorization lifecycle)

1. A caller supplies credentials; Winlogon and LSA validate them against the local SAM or, for a domain account, against the account-issuing authority through Netlogon.
2. LSA translates the validated identity and its group membership into SIDs. Special identities such as Interactive, Network or Authenticated Users are assigned by the system according to the logon context, not administered as ordinary groups [Microsoft Learn: Special Identity Groups](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-special-identities-groups).
3. LSA builds a token: user SID, group SIDs, a logon SID, privileges drawn from the LSA policy database, local groups from SAM, plus owner, primary group, default DACL and type information [Microsoft Learn: Access Tokens — Access token contents](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-tokens). With UAC Admin Approval Mode, an administrator can receive a filtered standard-user token alongside the elevated one ([[uac-and-token-filtering]]).
4. A process uses that primary token, or a thread uses an impersonation token when serving a client.
5. On an access request, the SRM compares requested rights with the object's DACL, matching ACE trustees against token SIDs; disabled SIDs are ignored, deny ACEs for requested rights win, and rights not granted by any allow ACE are denied [Microsoft Learn: How AccessCheck Works — DACLs](https://learn.microsoft.com/en-us/windows/win32/secauthz/how-dacls-control-access-to-an-object). The full algorithm is canonicalized at [[permission-evaluation]].
6. Privileged system operations are a separate check: the token must both hold and have enabled the relevant privilege [Microsoft Learn: Privileges](https://learn.microsoft.com/en-us/windows/win32/secauthz/privileges).
7. If audit policy is enabled and the object's SACL matches the access, an audit record is produced; the event is written on the computer where the access occurred [Microsoft Learn: Advanced Audit Policy Configuration — event placement](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/advanced-audit-policy-configuration).

## Relationships with other components

Identity originates in [[security-principals]]; [[sids|SID]] values are carried into tokens and ACEs. The token bridges to [[permission-evaluation]]; computer-scoped capabilities arrive through [[user-rights]] and [[security-policy]], while object-scoped rules live in [[windows-security-objects]]. [[credential-architecture]] describes what LSASS holds and [[windows-auditing]] the observed record.

## Concrete example

A domain user signs in interactively at a member server. LSA contacts a domain controller through Netlogon, receives domain group SIDs and applicable rights, and combines them with local group SIDs from SAM to construct the token. When the user's process opens a file, the SRM evaluates that token against the file's security descriptor, not against the directory group object. Separately, the logon event is produced on the member server while credential validation is recorded on the authoritative domain controller [Microsoft Learn: Advanced Audit Policy Configuration — Account Logon vs Logon/Logoff](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/advanced-audit-policy-configuration). Three different data sources are therefore involved in one "logon" story.

**Figure: The authentication-to-authorization pipeline.**
```mermaid
flowchart TD
  A[Credential provider / Logon UI] --> B[Winlogon + secur32.dll]
  B --> C[LSA / lsasrv.dll in LSASS]
  C --> D{Account authority}
  D -->|local| E[SAM / samsrv.dll]
  D -->|domain| F[Netlogon to domain controller / AD DS]
  E --> G[Token: user SIDs, group SIDs, logon SID, privileges]
  F --> G
  G --> H[Process or thread: primary / impersonation token]
  H --> I[SRM AccessCheck vs object security descriptor]
  I --> J[Grant or deny + audit record]
```
The diagram separates collection (A–B), authentication and authority lookup (C–F), token construction (G), use (H) and evaluation with observation (I–J). A successful sign-in is only the transition C->G; it does not itself decide any object access. Authority paths are mutually exclusive for a given account but both contribute local group SIDs in the common domain-member case.

**Sources:** [Microsoft Learn: Windows Authentication Architecture](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/windows-authentication-architecture); [Microsoft Learn: Credentials Processes in Windows Authentication](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication); [Microsoft Learn: MS-AZOD Internal Components](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-azod/d28d536d-3973-4c8d-b2c9-989e3a8ba3c5); [Microsoft Learn: Access Tokens](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-tokens); [Microsoft Learn: How AccessCheck Works](https://learn.microsoft.com/en-us/windows/win32/secauthz/how-dacls-control-access-to-an-object).

## Common misconceptions

- **Authentication is not authorization.** LSA proves identity and builds the token; the SRM and resource managers decide access with it.
- **User rights are not object permissions.** Rights are computer-scoped and assigned to principals; permissions are ACL entries on securable objects.
- **Policy applied is not policy in force.** Rights and group membership are captured at token creation; existing tokens are not rewritten.
- **"LSA", "LSASS" and "local security policy" are different layers**, not three names for one database.
- The default set of security support providers is version-dependent and extensible with custom providers [Microsoft Learn: Windows Authentication Architecture — overview](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/windows-authentication-architecture); do not treat a protocol list as invariant.

## Defensive / administrative relevance

Security settings are normally delivered by GPO, but local edits apply immediately and can be overwritten at refresh [Microsoft Learn: Administer security policy settings — precedence](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/administer-security-policy-settings). Rights changes take effect at the account's next logon, not at reboot.

## Verification and investigation / Tooling

Tools map to layers: `gpresult` reports applied policy and precedence [Microsoft Learn: gpresult — Remarks](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/gpresult); `secedit /export /mergedpolicy` reports merged settings from the database [Microsoft Learn: secedit export — /mergedpolicy](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/secedit-export); `whoami /all` reports one token [Microsoft Learn: whoami — Parameters](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/whoami); `auditpol /get` reports audit policy [Microsoft Learn: auditpol — subcommands](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/auditpol); Event Viewer and `wevtutil` expose observed events [Microsoft Learn: wevtutil — overview](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/wevtutil). No single reviewed tool presents a combined effective-state view.

## Limitations — What this page does not tell you

This page is an architectural map, not a protocol specification. It does not describe AD replication or SYSVOL replication mechanics, Kerberos or NTLM message exchanges, the full access-check algorithm (see [[permission-evaluation]]), credential-dumping or token-manipulation techniques, individual event-ID mappings, or MDM/CSP management. Several cited Microsoft pages on policy administration are archived; their conceptual model remains useful but their UI statements and version-specific details must be re-verified against the target build. Exact policy refresh intervals are documented inconsistently across Microsoft pages and are configuration- and version-dependent.

## Related concepts

[[security-tokens]], [[lsass]], [[sids]], [[logon-sessions]], [[user-rights]], [[security-policy]], [[windows-security-objects]], [[windows-auditing]], [[credential-architecture]], [[permission-evaluation]], [[authentication-fundamentals]], [[effective-state]]
