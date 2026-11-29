---
title: "Security Tokens"
section: windows
slug: security-tokens
aliases: ["Access Token", "Token", "Token composition"]
summary: "An access token is the kernel object built at logon that carries SIDs, privileges and a logon identity into access checks — and whose held state differs from what policy declares and from what is enabled at runtime."
evidence: effective
related:
  - sids
  - logon-sessions
  - permission-evaluation
  - user-rights
  - windows-security-architecture
  - authentication-fundamentals
  - uac-and-token-filtering
  - lsass
refs:
  - title: "Access Tokens"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/access-tokens"
    section: "Access token contents; Primary and impersonation tokens; Access token APIs"
    date: "2025-07-08"
  - title: "How AccessCheck Works"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/how-dacls-control-access-to-an-object"
    section: "How DACLs control access to an object"
    date: "2018-05-31"
  - title: "Privileges"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/privileges"
    section: "Privilege state; LUIDs; privilege check behavior"
    date: "2018-05-31"
  - title: "Security Principals"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-principals"
    section: "Access tokens; Security identifiers"
    date: "2025-07-08"
  - title: "whoami"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/whoami"
    section: "Parameters (/all, /groups, /priv, /claims, /logonid)"
    date: "2025-05-23"
  - title: "Credentials Processes in Windows Authentication"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication"
    section: "Local Security Authority; credential input for logon"
    date: "2025-06-30"
---

## Overview

An access token describes the security context of a process or thread. It is the runtime object that connects [[authentication-fundamentals]] to authorization: it records *who* was authenticated, *which* SIDs represent that identity and its groups, *which* privileges were assigned, and *which* logon session it belongs to. The SRM then uses the token, together with an object's security descriptor, to decide access [Microsoft Learn: How AccessCheck Works — DACLs](https://learn.microsoft.com/en-us/windows/win32/secauthz/how-dacls-control-access-to-an-object).

## Why this exists

Directory membership, assigned user rights and object ACLs are three different stores. Access checks cannot query all of them independently on every file open. Windows therefore snapshots the applicable identity data into a token at logon. This design has an important consequence: the token is **effective, point-in-time state**, not a live view of directory or policy configuration.

## Technical definition

Tokens are kernel objects [Microsoft Learn: Access Tokens — Access token contents](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-tokens). A token contains:

| Element | Role in evaluation |
|---|---|
| User SID | The authenticated principal's stable identifier; matched against ACE trustees |
| Group SIDs | Including domain, local and special-identity SIDs; matched against ACE trustees |
| Logon SID | Identifies the [[logon-sessions]] security context; used in some ACEs and audit records |
| Privilege list | System-wide capabilities, each with an enabled/disabled state |
| Owner and primary-group SIDs | Defaults for newly created objects; owner relationships are described at [[ownership]] |
| Default DACL | Applied to objects created by the token when no explicit descriptor is supplied |
| Token source, type, impersonation level | Identify origin and how the token may be used |
| Restricting SIDs | Added by `CreateRestrictedToken` to further constrain access |
| Claims (where present) | Additional attributes surfaced by `whoami /claims`; details depend on version and configuration |

## Architecture / where the information resides

Token content is produced at logon from authentication results, resolved group membership and the LSA policy database; local groups come from SAM and domain data from the account authority [Microsoft Learn: Credentials Processes — LSA](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication). Tokens themselves are not stored in AD DS, SAM or the registry: they live as kernel objects and are inspected through token APIs such as `GetTokenInformation`, `OpenProcessToken` and `OpenThreadToken` [Microsoft Learn: Access Tokens — Access token APIs](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-tokens). This is why an exported policy file can show a privilege assignment that a running token does not reflect.

## How it works

1. **Construction.** On successful authentication LSA creates a security context containing the token. The [[sids|SIDs]] in it come from the identity and group resolution performed for that logon; privileges come from [[user-rights|user-rights assignments]] in the LSA policy database.
2. **Primary and impersonation.** Every process has a primary token. A thread that serves a client may have an impersonation token as well; during an access check the system uses the impersonation token if the thread is impersonating [Microsoft Learn: How AccessCheck Works — primary vs impersonation](https://learn.microsoft.com/en-us/windows/win32/secauthz/how-dacls-control-access-to-an-object). Network logon returns an impersonation token needing duplication to become primary [Microsoft Learn: LogonUserA — dwLogonType and Remarks](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-logonusera).
3. **Restriction.** `CreateRestrictedToken` can disable SIDs, remove privileges and add restricting SIDs. During evaluation the system ignores disabled group SIDs [Microsoft Learn: How AccessCheck Works — DACLs](https://learn.microsoft.com/en-us/windows/win32/secauthz/how-dacls-control-access-to-an-object). UAC Admin Approval Mode likewise yields a filtered token whose administrator SIDs are deny-only until elevation ([[uac-and-token-filtering]]).
4. **Privilege state.** `AdjustTokenPrivileges` enables or disables privileges; it does not grant or revoke them. Privilege checks require the privilege to be both held and enabled [Microsoft Learn: Privileges — privilege check behavior](https://learn.microsoft.com/en-us/windows/win32/secauthz/privileges). Most privileges are disabled by default.
5. **Evaluation.** The SRM walks the DACL in order, comparing token SIDs with ACE trustees and requested rights; the token is one input, the descriptor the other [Microsoft Learn: How AccessCheck Works — DACL sequence](https://learn.microsoft.com/en-us/windows/win32/secauthz/how-dacls-control-access-to-an-object). See [[permission-evaluation]] for the full algorithm.
6. **Snapshot semantics.** Changing group membership or a rights assignment does not rewrite existing tokens. A change becomes effective for an account at its next logon; no reboot is required [Microsoft Learn: Access this computer from the network — Policy management](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/access-this-computer-from-the-network).

## Relationships with other components

Authentication produces the identity data; the token carries it; [[permission-evaluation]] and [[effective-permissions]] consume it; [[windows-security-objects]] supplies the descriptor it is compared with. [[lsass]] creates the token, and [[logon-sessions]] gives it a logon SID and credential lifetime. Privileges inside the token are the runtime echo of computer-scoped [[user-rights]].

## Concrete example

A user is added to a security group while already signed in. A `secedit` export may show the new rights assignment, and a directory query may show the new membership, but `whoami /groups` on the existing process still shows the old token contents because group SIDs were captured at logon [Microsoft Learn: whoami — /groups](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/whoami). After a new logon, the group SID appears and can match a DACL ACE.

**Figure: Token composition and use in one access decision.**
```mermaid
flowchart TD
  A[Authentication result: user + groups] --> D[Token construction in LSA]
  B[LSA policy database: privileges] --> D
  C[SAM: local groups] --> D
  D --> E[Token contents: SIDs, logon SID, privilege states, default DACL]
  E --> F[Primary token for process / impersonation token for thread]
  F --> G[Requested access + object security descriptor]
  G --> H[SRM compares ACE trustees with enabled SIDs]
  H --> I[Allow, deny, or privilege-based override]
```
The diagram shows that configured inputs (A–C) are converted once into a runtime object (E); the decision at H uses the token, not the configured stores. Elements that can be disabled or restricted are marked as states inside the token, not as separate policy sources.

**Sources:** [Microsoft Learn: Access Tokens](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-tokens); [Microsoft Learn: How AccessCheck Works](https://learn.microsoft.com/en-us/windows/win32/secauthz/how-dacls-control-access-to-an-object); [Microsoft Learn: Credentials Processes in Windows Authentication](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication).

## Common misconceptions

- **A privilege shown as assigned is not necessarily enabled.** Policy shows what is held; `whoami /priv` shows the running token's state [Microsoft Learn: whoami — /priv](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/whoami).
- **Privilege identifiers are not portable constants.** LUID values are machine- and boot-specific, unlike privilege string constants [Microsoft Learn: Privileges — LUIDs](https://learn.microsoft.com/en-us/windows/win32/secauthz/privileges).
- **A token is not "the permissions".** It carries identifiers and capabilities; rights are granted by descriptors or by specific privileged operations.
- **`whoami` is one token.** It does not report other logon sessions of the same account.

## Defensive / administrative relevance

When validating a rights or membership change, verify both the configured layer and the token layer, and schedule verification after a new logon. `whoami /all` dumps the current token, while `/groups`, `/priv`, `/claims` and `/logonid` show subsets [Microsoft Learn: whoami — Parameters](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/whoami). This is the runtime counterpart of `gpresult` (declared policy) and `secedit /export /mergedpolicy` (staged/applied security settings).

## Verification and investigation / Tooling

Token APIs are the authoritative inspection surface; `whoami` is the documented command-line view [Microsoft Learn: Access Tokens — Access token APIs](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-tokens). Claims in `whoami /claims` are identified by the tool documentation but their semantics are configuration- and version-dependent and are not fully covered by the sources used here.

## Limitations — What this page does not tell you

This page does not document specific event IDs, token theft or impersonation attack techniques, details of Kerberos PAC contents (see [[kerberos-tickets]]), a complete list of privileges, or how SIDs are minted by domain RID masters. It does not tell you which privileges are enabled in any process other than the one you inspect, nor does it guarantee that all token fields exist on every Windows version. Claims behavior is only summarized.

## Related concepts

[[sids]], [[logon-sessions]], [[permission-evaluation]], [[user-rights]], [[windows-security-architecture]], [[authentication-fundamentals]], [[effective-permissions]], [[lsass]], [[security-principals]], [[windows-security-objects]]
