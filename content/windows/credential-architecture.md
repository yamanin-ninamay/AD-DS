---
title: "Credential Architecture"
section: windows
slug: credential-architecture
aliases: ["Credential Guard", "LSA Secrets", "Credential Storage"]
summary: "Credential architecture describes where Windows holds authentication material, which stores survive reboot, and how LSA protection and VBS isolation reduce exposure — at a conceptual level only."
related:
  - lsass
  - logon-sessions
  - windows-security-architecture
  - authentication-fundamentals
  - kerberos-tickets
  - managed-service-accounts
  - windows-auditing
refs:
  - title: "Credentials Processes in Windows Authentication"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication"
    section: "Local Security Authority; cached credentials; LSA secrets; Windows Vault and Credential Manager"
    date: "2025-06-30"
  - title: "Configure added LSA protection"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/security/credentials-protection-and-management/configuring-additional-lsa-protection"
    section: "Overview; signature verification; LSA and Credential Guard; verify"
    date: "2025-03-25"
  - title: "Credential Guard"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/security/identity-protection/credential-guard/"
    section: "At a glance; In depth; default enablement; application requirements"
    date: "2026-04-27"
  - title: "Credentials Protection and Management"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/security/credentials-protection-and-management/credentials-protection-and-management"
    section: "Restricted Admin mode; Protected Users; Authentication Policies and Silos"
    date: "2016-10-12"
---

## Overview

Credentials are digital documents associating an identity with proof such as a certificate, password or PIN. This page maps **where** Windows holds credential material and **which architectural controls** isolate it. It deliberately stops before any extraction technique or memory-dumping detail; [[lsass]] covers the hosting process and [[logon-sessions]] covers the lifetime of the sessions that cause credentials to be retained.

## Why this exists

Different credential forms serve different purposes: some must be available for the duration of a logon session, some must survive reboot so a service can start unattended, and some are saved per user for applications. Their protections differ accordingly, and no single setting protects all stores.

## Where the information resides

| Store | Contents / purpose |
|---|---|
| LSASS memory | Credentials for active sessions: reversibly encrypted plaintext where required by providers, Kerberos TGTs and service tickets, NT hash and LM hash |
| Security hive / cached logon credentials | Domain logon credentials cached for disconnected operation |
| LSA secrets (encrypted on disk) | Computer AD account password, service account passwords, scheduled-task passwords, IIS application-pool/site passwords and Microsoft account passwords; accessible only to SYSTEM processes |
| Credential Manager / Windows Vault | Saved web and application credentials under the user profile |

Sources: [Microsoft Learn: Credentials Processes — LSA, cached credentials, LSA secrets, Windows Vault](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication).

## How it works conceptually

LSA validates sign-ins and enforces local security policy. Some authentication packages must retain reusable material for the life of a session; that requirement, rather than a single "password cache", explains the variety of forms in LSASS memory [Microsoft Learn: Credentials Processes — Local Security Authority](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication). Managed service accounts shift password management to AD DS: for group Managed Service Accounts, the KDC service (`kdssvc.dll`) distributes periodically changing keys and member hosts retrieve current and previous passwords from a domain controller [Microsoft Learn: Group Managed Service Accounts overview](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-managed-service-accounts/group-managed-service-accounts/group-managed-service-accounts-overview).

Three architectural controls address different boundaries:

- **LSA protection** (Windows 8.1 and later) prevents non-protected processes from reading LSA memory or injecting code into it; protected mode requires Microsoft-signed LSA plug-ins [Microsoft Learn: Configure added LSA protection](https://learn.microsoft.com/en-us/windows-server/security/credentials-protection-and-management/configuring-additional-lsa-protection).
- **Credential Guard** uses virtualization-based security to isolate AD-derived secrets in `LSAIso.exe`; LSA communicates with it over RPC [Microsoft Learn: Credential Guard — in depth](https://learn.microsoft.com/en-us/windows/security/identity-protection/credential-guard/).
- **Restricted Admin mode for RDP** avoids transmitting reusable administrator credentials to the remote host [Microsoft Learn: Credentials Protection and Management — Restricted Admin](https://learn.microsoft.com/en-us/windows-server/security/credentials-protection-and-management/credentials-protection-and-management).

Protected Users imposes non-configurable authentication restrictions — Kerberos-only, no DES/RC4 preauthentication, no delegation and an approximately four-hour TGT default — while Authentication Policies and Silos (Windows Server 2012 R2 domain functional level, AD object class *Authentication Policy*) are enforced in Kerberos AS/TGS exchanges and apply to user, computer, MSA and gMSA account classes [Microsoft Learn: Credentials Protection and Management — Protected Users; Authentication Policies](https://learn.microsoft.com/en-us/windows-server/security/credentials-protection-and-management/credentials-protection-and-management).

## Relationships with other components

LSA protection and Credential Guard are complementary, not substitutes: one isolates the LSA process against injection and memory access, the other isolates secrets in a VBS-protected process [Microsoft Learn: Configure added LSA protection — LSA and Credential Guard](https://learn.microsoft.com/en-us/windows-server/security/credentials-protection-and-management/configuring-additional-lsa-protection). The [[security-tokens|token]] and [[logon-sessions|logon-session]] architecture determines which session a credential is associated with; [[windows-auditing]] supplies the events that reveal protection plug-in failures.

## Misconceptions and version-dependent behavior

- Credential Guard does **not** protect the AD database or SAM, and is not recommended on domain controllers or supported on Exchange Server [Microsoft Learn: Credential Guard — notes](https://learn.microsoft.com/en-us/windows/security/identity-protection/credential-guard/).
- Kerberos DES, unconstrained delegation, TGT extraction, NTLMv1, Digest, CredSSP and MS-CHAPv2 capabilities can break when Credential Guard is enabled [Microsoft Learn: Credential Guard — application requirements](https://learn.microsoft.com/en-us/windows/security/identity-protection/credential-guard/).
- Default enablement is version- and edition-dependent: Windows 11 22H2+ and Windows Server 2025 qualifying domain-joined non-DC systems, with an explicit prior disable not overwritten. A UEFI-lock setting cannot be removed by a registry or policy change; default enablement is without UEFI lock [Microsoft Learn: Credential Guard — default enablement](https://learn.microsoft.com/en-us/windows/security/identity-protection/credential-guard/).
- Service and computer accounts should not be members of Protected Users; Microsoft warns of authentication failures and no local protection [Microsoft Learn: Credentials Protection and Management — Protected Users](https://learn.microsoft.com/en-us/windows-server/security/credentials-protection-and-management/credentials-protection-and-management).

## Defensive relevance and verification

LSA protection can be configured via `HKLM\SYSTEM\CurrentControlSet\Control\Lsa\RunAsPPL`, local/domain GPO or an Intune CSP profile; WinInit event 12 in the System log verifies protected-process startup, and plug-in failures appear in the CodeIntegrity Operational channel [Microsoft Learn: Configure added LSA protection — enable and verify](https://learn.microsoft.com/en-us/windows-server/security/credentials-protection-and-management/configuring-additional-lsa-protection). As with all security settings, configured policy is distinct from observed enablement.

## Limitations — What this page does not tell you

This page does not explain how to extract, dump, replay or forge credentials, does not describe LSASS memory layout or cryptographic details of secrets, and does not document every Credential Guard prerequisite. It cannot tell you whether a given credential is present on a given host; that requires host-specific evidence and is intentionally out of scope.

## Related concepts

[[lsass]], [[logon-sessions]], [[windows-security-architecture]], [[authentication-fundamentals]], [[kerberos-tickets]], [[managed-service-accounts]], [[service-accounts]], [[windows-auditing]], [[security-policy]]
