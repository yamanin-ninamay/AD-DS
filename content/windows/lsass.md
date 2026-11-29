---
title: "LSASS"
section: windows
slug: lsass
aliases: ["Local Security Authority", "LSA", "lsass.exe"]
summary: "LSASS is the process hosting the Local Security Authority: it authenticates logons, maintains local security policy, builds tokens and holds credentials for active sessions."
related:
  - windows-security-architecture
  - credential-architecture
  - logon-sessions
  - security-policy
  - user-rights
  - windows-auditing
refs:
  - title: "Credentials Processes in Windows Authentication"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication"
    section: "Local Security Authority; cached credentials; LSA secrets; logon component table"
    date: "2025-06-30"
  - title: "Windows Authentication Architecture"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/windows-authentication-architecture"
    section: "Local Security Authority; SSPI"
    date: "2016-10-12"
  - title: "[MS-AZOD]: Internal Components"
    author: "Microsoft Open Specifications"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-azod/d28d536d-3973-4c8d-b2c9-989e3a8ba3c5"
    section: "LSA and SRM definitions"
    date: "2024-10-30"
  - title: "Configure added LSA protection"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/security/credentials-protection-and-management/configuring-additional-lsa-protection"
    section: "Audit mode; signature verification; enable/disable; verify"
    date: "2025-03-25"
  - title: "Credential Guard"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/security/identity-protection/credential-guard/"
    section: "At a glance; In depth; default enablement"
    date: "2026-04-27"
---

## Overview

`lsass.exe` is the process that hosts the Local Security Authority (LSA). LSA is the protected subsystem that authenticates and signs users on to the local computer, maintains the local security policy, translates names to and from SIDs, checks user rights, validates access to objects and generates audit messages [Microsoft Learn: Windows Authentication Architecture — LSA](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/windows-authentication-architecture). On a domain controller, LSA also maintains the policies and accounts in effect for the domain, stored in AD DS.

## Why this exists

The host needs one trusted authority that sits between credential entry and resource access. Winlogon and credential providers only collect credentials; LSA and its authentication packages validate them. Application code uses SSPI rather than protocol-specific calls, making the authentication package pluggable [Microsoft Learn: Windows Authentication Architecture — SSPI](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/windows-authentication-architecture).

## Technical definition: LSA, LSASS, local security policy

These are three distinct layers. **LSA** is the subsystem; **LSASS** is the hosting process and the place where credentials for active Windows sessions are held in memory; **local security policy** is the rule set LSA maintains [Microsoft Learn: Credentials Processes — LSA](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication). The [MS-AZOD] specification defines the LSA database as the store of the local security policy, including account privileges and domain security policy [Microsoft Learn: MS-AZOD — Glossary](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-azod/9baf9127-2ffb-4dda-aa45-0efcf409cee5).

## Where the information resides

| Concern | Storage / component |
|---|---|
| Local accounts and local groups | SAM, enforced by `samsrv.dll` |
| Domain accounts and domain policy | AD DS on domain controllers, reached through Netlogon |
| Policy settings, defaults, cached logon credentials | `HKLM\SECURITY` and the LSA policy database |
| Credentials for active sessions | LSASS memory (see [[credential-architecture]]) |
| Object access decisions | SRM in kernel mode, using object security descriptors |

The component table in Microsoft's credentials documentation identifies `secur32.dll` as the interface used by Winlogon, `lsasrv.dll` as the LSA Server service and security-package manager, Netlogon as the secure-channel component that returns domain SIDs and user rights, and `samsrv.dll` as the local account store [Microsoft Learn: Credentials Processes — logon components](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication).

## How it works

On a logon, Winlogon passes collected credentials through `secur32.dll` to LSA. LSA validates them locally against SAM or against the account-issuing authority (a local domain or trusted domain) through Netlogon. On success it constructs a security context containing a [[security-tokens|token]] built from the identity, group SIDs, privileges from the LSA policy database and local groups from SAM. LSASS associates the resulting [[logon-sessions|logon session]] with whatever credential material the authentication package must retain. LSA also generates the audit messages described at [[windows-auditing]].

## Relationships with other components

LSA is where configured [[user-rights]] become token privileges; the SRM is where those privileges and token SIDs are evaluated by [[permission-evaluation]]. [[security-policy]] supplies part of LSA's rule set, and [[windows-security-architecture]] places LSASS in the wider pipeline. Credential protection features modify how accessible LSASS memory and secrets are, not how access checks work.

## Concrete example

After a domain user signs in interactively, LSASS holds credential material associated with that session while the token carries SIDs and privileges used for subsequent access checks. If the machine is configured for LSA protection, a non-protected process cannot read LSA memory or inject code into it; if Credential Guard is enabled, AD-derived secrets are isolated in a separate VBS-protected process and LSA communicates with it over RPC [Microsoft Learn: Configure added LSA protection — LSA and Credential Guard](https://learn.microsoft.com/en-us/windows-server/security/credentials-protection-and-management/configuring-additional-lsa-protection).

## Misconceptions and version-dependent behavior

- LSASS is not itself "the policy"; policy is what LSA maintains and enforces.
- LSA protection (Protected Process Light) is configurable from Windows 8.1 / Windows Server 2012 R2, and protected mode requires Microsoft-signed LSA plug-ins [Microsoft Learn: Configure added LSA protection — overview](https://learn.microsoft.com/en-us/windows-server/security/credentials-protection-and-management/configuring-additional-lsa-protection).
- Audit-mode behavior is version-dependent: audit mode is on by default for Windows 11 22H2 and later, and plug-in audit events are not generated when Smart App Control is enabled or a kernel debugger is attached [Microsoft Learn: Configure added LSA protection — Notes](https://learn.microsoft.com/en-us/windows-server/security/credentials-protection-and-management/configuring-additional-lsa-protection).
- Credential Guard default enablement applies only to qualifying domain-joined, non-domain-controller systems on Windows 11 22H2+ and Windows Server 2025; an explicit prior disable is not overwritten [Microsoft Learn: Credential Guard — default enablement](https://learn.microsoft.com/en-us/windows/security/identity-protection/credential-guard/).

## Defensive relevance and verification

LSA protection can be configured through the registry value `HKLM\SYSTEM\CurrentControlSet\Control\Lsa\RunAsPPL`, local or domain policy, or an Intune CSP profile. Verification uses WinInit event 12 in the System log for protected-process startup; plug-in failures appear in `Applications and Services Logs\Microsoft\Windows\CodeIntegrity\Operational` as events 3033/3063 when enforced and 3065/3066 in audit mode [Microsoft Learn: Configure added LSA protection — Audit for LSA plug-ins; Verify LSA protection](https://learn.microsoft.com/en-us/windows-server/security/credentials-protection-and-management/configuring-additional-lsa-protection). Event retention is channel-specific and controlled through `wevtutil`.

## Limitations — What this page does not tell you

This page deliberately stays at architectural level. It does not document credential extraction techniques, memory layouts, specific hook or injection methods, or LSA plug-in development. It does not enumerate every security package, describe SSPI protocol internals, or state whether any given protection is enabled on a particular host; that must be verified locally.

## Related concepts

[[windows-security-architecture]], [[credential-architecture]], [[logon-sessions]], [[security-policy]], [[user-rights]], [[windows-auditing]], [[security-tokens]], [[sids]], [[authentication-fundamentals]]
