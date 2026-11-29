---
title: "Logon Sessions"
section: windows
slug: logon-sessions
aliases: ["Logon Session", "Logon Type"]
summary: "A logon session is the security context created by a successful logon, identified by a logon SID in the token and associated with credentials held by LSASS for as long as a token exists."
related:
  - security-tokens
  - lsass
  - credential-architecture
  - user-rights
  - windows-auditing
  - authentication-fundamentals
  - uac-and-token-filtering
refs:
  - title: "Access Tokens"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/access-tokens"
    section: "Access token contents (logon SID)"
    date: "2025-07-08"
  - title: "LogonUserA function"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-logonusera"
    section: "dwLogonType; Remarks; account rights"
    date: "2018-12-05"
  - title: "Credentials Processes in Windows Authentication"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication"
    section: "Local Security Authority; credential input for application and service logon"
    date: "2025-06-30"
  - title: "Advanced Audit Policy Configuration settings"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/advanced-audit-policy-configuration"
    section: "Account Logon; Logon/Logoff"
    date: "2025-05-29"
  - title: "whoami"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/whoami"
    section: "Parameters (/logonid, /all)"
    date: "2025-05-23"
---

## Overview

A logon session is the security context established by a successful logon. Every token carries a logon SID identifying that session, and the account is considered logged on for as long as at least one token for it exists [Microsoft Learn: Access Tokens — Access token contents](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-tokens); [Microsoft Learn: LogonUserA — Remarks](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-logonusera). A session is therefore runtime **observed state**, not a configured object in AD DS or SAM.

## Why this exists

Authentication does not produce a single permanent identity. It produces a context tied to a particular logon path, with particular credentials and a particular token. Distinguishing logon types explains why the same account can have different SIDs, different credential caching behavior and different audit events depending on how it authenticated.

## Technical definition and types

`LogonUser` exposes several logon types: Interactive, Network, Batch, Service, Network Cleartext, New Credentials, and the legacy Unlock type [Microsoft Learn: LogonUserA — dwLogonType](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-logonusera). The type is selected by the caller or by the service/task infrastructure, and it determines the token's properties:

| Logon type | Token and credential behavior |
|---|---|
| Interactive | Credentials are cached to support disconnected operation |
| Network | Returns an impersonation token that requires duplication to become primary; does not cache credentials |
| Batch / Service | Used by scheduled jobs and services; corresponding logon rights apply |
| New Credentials | Clones the current token with different outbound credentials; supported only by the WinNT50 provider |

An administrator's interactive logon can create both a filtered standard-user token and an elevated token in the same session under UAC ([[uac-and-token-filtering]]).

The New Credentials type cannot be used with a group Managed Service Account as of January 2023 [Microsoft Learn: LogonUserA — dwLogonType and Remarks](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-logonusera). This is version-dependent behavior and should be re-verified for the target platform.

## Where the data lives and how it works

LSASS stores credentials in memory associated with LSA logon sessions created by interactive or RDP logon, RunAs, active services, scheduled tasks and batch jobs, and remote administration tools. Microsoft lists the credential forms as reversibly encrypted plaintext, Kerberos TGTs and service tickets, NT hash and LM hash [Microsoft Learn: Credentials Processes — Local Security Authority](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication). Architectural treatment of how these are protected is at [[credential-architecture]]; [[lsass]] covers the process itself.

`LogonUser` requires the account to hold the account rights necessary for the requested type; interactive logon corresponds to the Interactive logon right (`SeInteractiveLogonRight`), with batch and service equivalents (`SeBatchLogonRight`, `SeServiceLogonRight`) [Microsoft Learn: LogonUserA — Remarks](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-logonusera); [Microsoft Learn: Log on as a service — reference](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/log-on-as-a-service). The configured right lives in [[user-rights]] and is copied into the [[security-tokens|token]] at creation; changing it does not alter existing sessions.

Services normally run as LocalSystem, Local Service, Network Service or, since Windows Server 2008 R2 / Windows 7, managed domain accounts [Microsoft Learn: Credentials Processes — Services and kernel mode](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication). This is a version boundary: earlier hosts did not support the managed-account option.

## Relationships with other components

A session's SIDs feed access evaluation through the token ([[permission-evaluation]]), while the special identities assigned at logon — Interactive, Network, Remote Interactive Logon — encode the path used ([[sids]]). The credential-validation event and the logon-session event are different observations, discussed at [[windows-auditing]]. Collected session observations used by graph tools are a separate evidence layer and are not equivalent to a live logon-session query.

## Concrete example

A domain user connects to a file server over SMB. The file server creates a Network logon session with an impersonation token and no credential caching; the validation of the account's credential is performed by a domain controller. An audit query on the file server shows Logon/Logoff events, while credential-validation events appear on the domain controller [Microsoft Learn: Advanced Audit Policy Configuration — Account Logon vs Logon/Logoff](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/advanced-audit-policy-configuration). Reading only one machine's event log gives an incomplete account of the logon.

## Misconceptions

- **A logon session is not a user account.** One account may have several sessions with different types and token contents.
- **Interactive credentials are not cached for every type.** Network logon does not cache them.
- **The account stays logged on while any token remains**, even if one process using it has exited.
- The legacy Unlock logon type is associated with old GINA-based sign-in flows, not current interactive logon.

## Defensive relevance and verification

`whoami /logonid` reports the current logon identifier, and `whoami /all` shows the token that carries it [Microsoft Learn: whoami — Parameters](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/whoami). Event logs provide the observed history of session creation; [[windows-auditing]] covers which policy makes those records exist. Credential-caching and protection settings are version- and configuration-dependent and must be checked on the host in question.

## Limitations — What this page does not tell you

This page does not describe credential extraction, token manipulation or logon bypass techniques; nor does it document RDP connection brokerage, the Kerberos AS/TGS exchanges, or the full set of logon-type constants used by every Windows component. It does not enumerate live sessions on a host or tell you which credentials are present in a particular session at a given moment.

## Related concepts

[[security-tokens]], [[lsass]], [[credential-architecture]], [[user-rights]], [[windows-auditing]], [[authentication-fundamentals]], [[sids]], [[windows-security-architecture]], [[groups]]
