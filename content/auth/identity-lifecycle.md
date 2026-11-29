---
title: "Identity Lifecycle"
section: auth
slug: identity-lifecycle
aliases: ["Account Provisioning", "UPN"]
summary: "The lifecycle of an AD DS identity spans provisioning of naming and credential attributes, authentication and token creation, ticket reuse, cached offline sign-in, migration through SID history and eventual deprovisioning."
evidence: configured
related:
  - users
  - identity-resolution
  - security-principals
  - sids
  - kerberos-tickets
  - service-accounts
refs:
  - title: "User Naming Attributes — Win32 apps"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/ad/naming-properties"
    section: "userPrincipalName; sAMAccountName; objectGUID; objectSid; sIDHistory; UPN Management"
    date: "2024-09-10"
  - title: "Credentials Processes in Windows Authentication"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication"
    section: "Credential input for user logon; Local Security Authority; cached credentials; services and kernel mode"
    date: "2025-06-30"
  - title: "Windows Authentication Concepts"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/windows-authentication-concepts"
    section: "Credentials; authentication vs authorization; protocol transition"
    date: "2024-09-24"
  - title: "Kerberos authentication overview in Windows Server"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/security/kerberos/kerberos-authentication-overview"
    section: "How Kerberos authentication works; Practical applications; Single sign on"
    date: "2026-09-14"
  - title: "Service Accounts in Windows Server"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-service-accounts"
    section: "sMSA/gMSA/dMSA/virtual accounts; managed passwords; choosing"
    date: "2026-09-14"
---

## Overview

An identity in Active Directory Domain Services (AD DS) is not a single value but a set of attributes on an account object, plus credentials and runtime artifacts that change over time. This page describes the **stages** of that lifecycle. The algorithm that maps a presented name to an object is a separate concern covered on [[identity-resolution]]; the decision that proves the identity is on [[authentication-fundamentals]].

## Where the data lives

Provisioning creates an object in the domain naming context. Its naming and identity attributes are stored on that object: `userPrincipalName`, `sAMAccountName`, `objectGUID`, `objectSid` and, after migration, `sIDHistory` [Microsoft Learn: User Naming Attributes](https://learn.microsoft.com/en-us/windows/win32/ad/naming-properties). UPN uniqueness is checked against the local domain and the [[global-catalog]]; `sAMAccountName` is domain-unique, while the UPN suffix must be a forest DNS domain or an alternate suffix registered in the configuration naming context.

Credential verifiers live in different places depending on account type: domain-account verifiers in AD DS, local-account verifiers in the local SAM, and local security policy and cached logon material under `HKLM\SECURITY` [Microsoft Learn: Credentials Processes in Windows Authentication](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication).

## Lifecycle stages

| Stage | What changes | Durable location |
|---|---|---|
| Provision | Object created; `objectSid` assigned; naming attributes populated | Domain naming context |
| Credential setup | Verifier established for the account | AD DS or local SAM |
| Authorization shaping | Group links and privileges assigned | Group objects, security policy |
| Authentication | Credentials processed by LSA and a DC; token built from returned SIDs | Runtime token on the machine |
| Ticket reuse | TGTs and service tickets held in the LSA ticket cache | LSA-only cache |
| Offline sign-in | Cached verifier used when no DC is reachable | `HKLM\SECURITY` |
| Migration | Prior SIDs retained in `sIDHistory` | User object |
| Deprovision | Account disabled or deleted; SID and name no longer usable for new logon | Domain naming context |

At interactive domain logon, Winlogon and credential providers collect credentials, LSA routes them to an authentication package, and a DC validates them (Kerberos AS or NTLM pass-through via Net Logon). The resulting SIDs and rights form a [[security-tokens|token]] attached to processes [Microsoft Learn: Credentials Processes in Windows Authentication](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication). Kerberos client state is integrated with single sign-on: after initial sign-on, tickets are reused until expiry, and service tickets can be obtained without re-presenting the password [Microsoft Learn: Kerberos authentication overview in Windows Server](https://learn.microsoft.com/en-us/windows-server/security/kerberos/kerberos-authentication-overview). Tickets and session keys in the LSA cache are accessible only to LSA [Microsoft Learn: Credentials Processes in Windows Authentication](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication).

## Service identities and migration

A service account is an identity whose lifecycle is tied to a service rather than a person. Traditional domain user accounts, sMSA, gMSA, dMSA and virtual accounts differ in who manages the password and where the credential can be retrieved; dMSA and Credential Guard machine identity are **version-dependent** (dMSA requires Windows Server 2025) [Microsoft Learn: Service Accounts in Windows Server](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-service-accounts). See [[service-accounts]] and [[managed-service-accounts]].

Migration introduces a second identity dimension: `sIDHistory` preserves an account's prior SIDs so resources ACLed with the old SID continue to grant access [Microsoft Learn: User Naming Attributes](https://learn.microsoft.com/en-us/windows/win32/ad/naming-properties). Whether those SIDs survive a trust boundary is a property of the boundary, covered on [[sid-filtering-and-trust-hardening]] and [[sid-history]].

## Misconceptions

- **"Renaming an account changes its identity."** The stable authorization identity is the SID; `objectGUID` is also unchanged by rename or move, while UPN and `sAMAccountName` are naming attributes [Microsoft Learn: User Naming Attributes](https://learn.microsoft.com/en-us/windows/win32/ad/naming-properties).
- **"A cloud password change updates the offline cache."** Windows caches domain credentials for offline logon; a later change elsewhere does not update that cached verifier [Microsoft Learn: Windows Authentication Concepts](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/windows-authentication-concepts).

## Defensive and verification relevance

Audit provisioning and deprovisioning against the account's naming attributes and SID, and review cached-verifier exposure on machines with offline logon. For live state, inspect the account with [[powershell-ad]] or [[adsi-edit]] and correlate with the token on the host; [[group-membership-resolution]] explains how group state becomes token state.

## Limitations — What this page does not tell you

This page does **not** define name-to-account lookup order ([[identity-resolution]]), the Kerberos exchanges in full ([[kerberos-architecture]]), user-right assignment ([[user-rights]]), group scope rules ([[group-scope-and-membership]]) or deprovisioning workflow automation. It does not document credential-theft tradecraft or the exact contents of LSASS memory beyond the architectural role described above.

## Related concepts

- [[users]] — user objects and naming attributes
- [[identity-resolution]] — mapping presented names to accounts
- [[security-principals]] — the principal category
- [[sids]] — the stable authorization identifier
- [[kerberos-tickets]] — TGT and service ticket lifecycle
- [[service-accounts]] — service identity variants
