---
title: "Managed Service Accounts"
section: auth
slug: managed-service-accounts
aliases: ["gMSA", "sMSA", "Managed Service Account", "Group Managed Service Account", "dMSA"]
summary: "Managed service accounts move service-password handling into the directory: gMSA secrets are derived from a Key Distribution Service key and retrieved by authorized hosts, while dMSA secrets remain at the domain controller."
evidence: configured
related:
  - service-accounts
  - service-principal-names
  - kerberos-tickets
  - security-principals
  - credential-architecture
  - ad-acls
refs:
  - title: "Group Managed Service Accounts overview"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-managed-service-accounts/group-managed-service-accounts/group-managed-service-accounts-overview"
    section: "Feature description; practical applications; software requirements"
    date: "2025-07-01"
  - title: "Service Accounts in Windows Server"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-service-accounts"
    section: "Managed service account passwords; Choosing your service account; Virtual accounts"
    date: "2026-09-14"
  - title: "Delegated Managed Service Accounts overview in Windows Server 2025"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/delegated-managed-service-accounts/delegated-managed-service-accounts-overview"
    section: "Functionality; migration flow; account attributes"
    date: "2025-05-30"
  - title: "New-ADServiceAccount (ActiveDirectory)"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/powershell/module/activedirectory/new-adserviceaccount?view=windowsserver2025-ps"
    section: "PrincipalsAllowedToRetrieveManagedPassword; KerberosEncryptionType; AccountNotDelegated"
    date: "2024-02-15"
  - title: "Credential Guard protected machine accounts in Windows Server 2025"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/delegated-managed-service-accounts/credential-guard-protected-machine-accounts"
    section: "Important notice; Machine Identity Isolation"
    date: "2025-04-11"
---

## Overview

This page covers the **mechanics** of managed service accounts: how a group Managed Service Account (gMSA) password is produced and retrieved, which hosts are authorized to retrieve it, and which properties are group-managed. The account *families*, their version boundaries and their relationship to service names are defined once on the canonical [[service-accounts]] page; that material is not repeated here.

## Where the data lives and how it works

A gMSA is an AD DS object whose relevant attributes include `msDS-GroupMSAMembership` (the security descriptor listing principals allowed to retrieve the password), `msDS-ManagedPasswordInterval` (default 30 days, settable only when the account is created) and `msDS-SupportedEncryptionTypes` [Microsoft Learn: Service Accounts](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-service-accounts) [Microsoft Learn: New-ADServiceAccount](https://learn.microsoft.com/en-us/powershell/module/activedirectory/new-adserviceaccount?view=windowsserver2025-ps). The Microsoft Key Distribution Service (`kdssvc.dll`, Windows Server 2012 and later) holds a shared secret used to derive periodically changing keys. The domain controller computes the gMSA password from that key plus account attributes and serves the current and previous values over LDAP to authorized member hosts [Microsoft Learn: Group Managed Service Accounts overview](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-managed-service-accounts/group-managed-service-accounts/group-managed-service-accounts-overview).

**Authorized hosts.** The retrieval decision is governed by the security descriptor on `msDS-GroupMSAMembership`; the computer accounts of permitted hosts are the principals in that list. Retrieval is by a host's computer account over LDAP — not by an interactive user — and the host must be able to read the necessary directory data. An ACL entry that *models* the ability to read a managed password in a graph tool is a modeled edge derived from collected security descriptors, not proof that a retrieval occurred; see [[ad-acls]] and [[acl-collection]].

**Group-managed properties.** One gMSA principal can be used by services on several hosts, so every instance presents the same identity and key — the condition mutual authentication needs for a load-balanced service. Rotation is performed by the system on the published interval, so administrators do not distribute or change a service password, and ACLs reference one stable principal. The account remains a single directory object: it cannot be shared across domains, and Microsoft does not support it as a failover-cluster resource (services running on cluster nodes may still use it) [Microsoft Learn: Group Managed Service Accounts overview](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-managed-service-accounts/group-managed-service-accounts/group-managed-service-accounts-overview).

**Other managed families (version-dependent).** sMSA (Windows Server 2008 R2 and later) is bound to a single computer and lacks the shared-host property. dMSA (Windows Server 2025) holds a fully randomized secret derived from the associated machine credential that is available only at the domain controller; with Credential Guard, machine credentials are isolated and service tickets are machine-bound [Microsoft Learn: Delegated Managed Service Accounts overview](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/delegated-managed-service-accounts/delegated-managed-service-accounts-overview). dMSA migration copies SPNs, `msDS-AllowedToDelegateTo`, resource-based constrained-delegation security descriptors and related settings to the new account before the old one is disabled; dMSA cannot supersede another managed account, requires all using machines to be updated, and breaks unconstrained delegation on migration. Credential-Guard-protected machine accounts were temporarily disabled after the April 2025 update because of a password-rotation issue, so current status must be verified before relying on that behavior [Microsoft Learn: Credential Guard protected machine accounts](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/delegated-managed-service-accounts/credential-guard-protected-machine-accounts).

**Figure: gMSA password retrieval path.**

```mermaid
flowchart LR
    GMSA["gMSA object in AD: interval and host list"] --> HOSTS["msDS-GroupMSAMembership: authorized computers"]
    GMSA --> KDS["KDS-derived key on domain controller"]
    HOSTS --> DC["Domain controller: compute current and previous password"]
    KDS --> DC
    DC --> LDAP["LDAP response to member host"]
    LDAP --> SVC["Service logon on that host"]
    GMSA --> ENC["msDS-SupportedEncryptionTypes selects ticket encryption"]
```

The figure is a data-flow view, not a ticket exchange: the directory object supplies the interval, host authorization and encryption-type input; the domain controller derives the value; the authorized host receives it over LDAP. See [[kerberos-tickets]] for what the service does with the resulting key.

**Sources:** [Microsoft Learn: Group Managed Service Accounts overview](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-managed-service-accounts/group-managed-service-accounts/group-managed-service-accounts-overview); [Microsoft Learn: Service Accounts in Windows Server](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-service-accounts); [Microsoft Learn: Delegated Managed Service Accounts overview](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/delegated-managed-service-accounts/delegated-managed-service-accounts-overview).

## Misconceptions

- **"Each host synchronizes the password to the others."** Authorized hosts independently retrieve the current and previous value from a domain controller.
- **"Any authenticated user can read a gMSA password."** Access is governed by the security descriptor on the managed-password authorization attribute; group membership in the host list is the relevant condition.
- **"gMSA and dMSA differ only in password length."** gMSA passwords are retrievable by authorized hosts; dMSA secrets are not, which is the architectural distinction.

## Limitations — What this page does not tell you

This page does not describe KDS key derivation or cryptographic formats, SPN registration ([[service-principal-names]]), Kerberos exchanges ([[kerberos-architecture]], [[kerberos-tickets]]), service-control-manager configuration ([[service-security-model]]), DACL evaluation ([[permission-evaluation]]), or any procedure for extracting or abusing credentials. It cannot tell you which hosts are listed on a specific gMSA without reading that object's security descriptor.

## Related concepts

- [[service-accounts]] — canonical account-family comparison
- [[service-principal-names]] — SPNs registered on the managed account
- [[kerberos-tickets]] — service tickets encrypted with the account key
- [[security-principals]] — the managed account as a principal
- [[credential-architecture]] — how machine credentials are isolated
- [[ad-acls]] — the security descriptor governing retrieval
