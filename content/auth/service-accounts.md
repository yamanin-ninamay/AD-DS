---
title: "Service Accounts"
section: auth
slug: service-accounts
aliases: ["Service Account"]
summary: "A service account is the security principal whose context a Windows service runs under; its family determines where the credential lives, how it rotates and how Kerberos maps a service name to an account."
evidence: configured
related:
  - managed-service-accounts
  - service-principal-names
  - service-security-model
  - security-principals
  - kerberos-tickets
  - users
  - computers
  - delegation
refs:
  - title: "Service Accounts in Windows Server"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-service-accounts"
    section: "Managed service account passwords; Virtual accounts; Choosing your service account"
    date: "2026-09-14"
  - title: "Group Managed Service Accounts overview"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-managed-service-accounts/group-managed-service-accounts/group-managed-service-accounts-overview"
    section: "Feature description; practical applications; software requirements"
    date: "2025-07-01"
  - title: "Delegated Managed Service Accounts overview in Windows Server 2025"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/delegated-managed-service-accounts/delegated-managed-service-accounts-overview"
    section: "Functionality; migration flow; account attributes"
    date: "2025-05-30"
  - title: "Service principal names — Win32 apps"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/ad/service-principal-names"
    section: "Whole article"
    date: "2025-02-19"
  - title: "How a Service Registers its SPNs — Win32 apps"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/ad/how-a-service-registers-its-spns"
    section: "DsGetSpn/DsWriteAccountSpn procedure; LocalSystem special case"
    date: "2025-03-12"
  - title: "New-ADServiceAccount (ActiveDirectory)"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/powershell/module/activedirectory/new-adserviceaccount?view=windowsserver2025-ps"
    section: "Parameters: AccountNotDelegated, TrustedForDelegation, PrincipalsAllowedToDelegateToAccount, PrincipalsAllowedToRetrieveManagedPassword, KerberosEncryptionType"
    date: "2024-02-15"
  - title: "Documentation index / edge and node inventory"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/_llms/blood-hound.txt"
    section: "ACL edges: ReadGMSAPassword, DumpSMSAPassword, AddAllowedToAct"
    date: "n.d."
---

## Overview

A **service account** is the security principal whose security context a Windows service or scheduled task runs under. It is a logical role rather than a single object class: the identity can be a traditional domain user, a standalone, group or delegated managed service account, or a local virtual account. The chosen family determines where the credential lives, who can rotate it, how Kerberos maps a service name to that account, and where each piece of configuration is recorded. This page is the canonical home for the family; [[managed-service-accounts]] covers gMSA password retrieval mechanics in depth.

## Why this exists

Services must start unattended, authenticate to network resources and present a stable identity in ACLs and audit records. Reusing an interactive user account couples service availability to a person's password changes and logon session. A dedicated principal decouples them, but leaves three questions answered differently by each family: who knows the secret, how it rotates, and how a client names the service without knowing the account. The answers split across directory data (LDAP / NTDS.dit) and local Windows configuration (the service database and registry).

## Technical definition

Microsoft groups these options as traditional domain accounts, managed service accounts and virtual accounts [Microsoft Learn: Service Accounts in Windows Server](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-service-accounts).

| Family | Where the identity lives | Credential ownership | Version note |
|---|---|---|---|
| Traditional domain user | User object in Active Directory Domain Services (AD DS) | Static password set by an administrator; verifier held in the directory | All versions |
| sMSA | Managed-service-account object in AD DS | Windows-managed, bound to a single host | Windows Server 2008 R2 and later |
| gMSA | Managed-service-account object in AD DS | Windows-managed secret derived with the Key Distribution Service; authorized hosts retrieve it from a domain controller | Windows Server 2012 and later |
| dMSA | Managed-service-account object in AD DS | Randomized secret derived from the machine credential and held only at the domain controller | Windows Server 2025 |
| Virtual account | No domain object; a local `NT SERVICE\<name>` identity that authenticates on the network as the computer account | No service password to manage | Present in modern Windows |

Feature availability and behavior are **version-dependent**; verify against the target operating system rather than assuming a family exists. Microsoft's dMSA documentation also notes that Credential-Guard-protected machine accounts were temporarily disabled after the April 2025 update because of a machine-password-rotation issue, so that capability should be checked before it is relied upon [Microsoft Learn: Delegated Managed Service Accounts overview](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/delegated-managed-service-accounts/delegated-managed-service-accounts-overview).

## Architecture / where the information resides

Traditional and managed accounts are AD objects. Their Kerberos-relevant attributes include `servicePrincipalName`, `msDS-SupportedEncryptionTypes`, `msDS-ManagedPasswordInterval` and `msDS-GroupMSAMembership`; dMSA adds state and migration links such as `msDS-DelegatedMSAState`, `msDS-ManagedAccountPrecededByLink` and `msDS-SupersededManagedServiceAccountLink` [Microsoft Learn: Service Accounts](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-service-accounts) [Microsoft Learn: New-ADServiceAccount](https://learn.microsoft.com/en-us/powershell/module/activedirectory/new-adserviceaccount?view=windowsserver2025-ps).

The *choice* of which account a particular service uses is **not** an AD attribute. It is local service configuration held by the service control manager on the host — see [[service-security-model]]. This is the central storage distinction: the directory holds the identity, its names and its key material policy; the host holds the assignment. A virtual account has no directory object at all, yet still appears on the network through the domain computer account [Microsoft Learn: Service Accounts — Virtual accounts](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-service-accounts).

## Relevant components

- [[service-principal-names]] — the multivalued `servicePrincipalName` attribute that maps a service instance to the logon account.
- [[kerberos-tickets]] — the service ticket encrypted with that account's long-term key.
- [[users]], [[computers]] and [[security-principals]] — object classes backing traditional accounts, the machine identity used by virtual accounts, and the ACL-trustee view.
- [[delegation]] — allow-lists such as `msDS-AllowedToDelegateTo` that live on the front-end service account.

## How it works

At service start the service control manager logs the service on with its configured account and presents credentials to the local security authority. For network access, a client names the service by an SPN; the Key Distribution Center (KDC) looks up that SPN in AD DS, finds the account and encrypts the service ticket with that account's key [Microsoft Learn: Service principal names](https://learn.microsoft.com/en-us/windows/win32/ad/service-principal-names). An SPN is therefore registered *on* an account, and one SPN maps to one account; installers compose and write SPNs with documented directory APIs, with special handling for services running as LocalSystem [Microsoft Learn: How a Service Registers its SPNs](https://learn.microsoft.com/en-us/windows/win32/ad/how-a-service-registers-its-spns). If the service's logon account changes, its SPNs must move with it.

Password management is the practical difference. A traditional account has a static verifier that administrators must change; managed accounts remove that manual step. Mutual authentication for a load-balanced service requires every instance to use the same principal and key, which is the reason gMSA exists [Microsoft Learn: Group Managed Service Accounts overview](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-managed-service-accounts/group-managed-service-accounts/group-managed-service-accounts-overview). dMSA goes further: its secret is unavailable to hosts and is tied to device identity, so it is not equivalent to retrieving a gMSA password.

## Concrete example

Two web servers run the same application under `CONTOSO\WebSvc$`, a gMSA with `HTTP/app.contoso.com` registered on it. A client requests a ticket for that SPN; the KDC resolves it to the gMSA and issues a ticket encrypted with the account's key, so either server can decrypt it. If the SPN were left on one server's computer account instead, the same name would resolve to a different key — a correct password does not compensate for a missing or duplicate SPN.

**Figure: Service account families and the stores behind them.**

```mermaid
flowchart TD
    SCM["Service control manager: local service logon config"] --> ACCT["Configured logon account"]
    ACCT --> TRAD["Traditional domain user: AD object"]
    ACCT --> MSA["sMSA / gMSA / dMSA: version-dependent"]
    ACCT --> VIRT["Virtual account: local identity"]
    TRAD --> SPN["servicePrincipalName on account"]
    MSA --> SPN
    VIRT --> COMP["Network identity: computer account"]
    SPN --> KDC["KDC: SPN to account to service key"]
    TRAD --> PWD["Static password verifier in AD"]
    MSA --> KDS["Windows-managed password via KDS / DC"]
    COMP --> KDC
```

The diagram separates the *host-local assignment* (service control manager) from the *directory-resolved identity* (account object, SPN, key), and from the *local* virtual-account case that reaches the network as the computer. Related pages: [[service-security-model]], [[kerberos-architecture]], [[service-principal-names]].

**Sources:** [Microsoft Learn: Service Accounts in Windows Server](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-service-accounts); [Microsoft Learn: Service principal names](https://learn.microsoft.com/en-us/windows/win32/ad/service-principal-names); [Microsoft Learn: Group Managed Service Accounts overview](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-managed-service-accounts/group-managed-service-accounts/group-managed-service-accounts-overview).

## Common misconceptions

- **"The SPN is the account name."** An SPN is registered on an account so a client can name a service without knowing that account; duplicate or misplaced entries break Kerberos independently of the password.
- **"Managed means the password sits in plain text on each host."** For gMSA the domain controller computes and returns the value to authorized hosts; dMSA exposes no retrievable password at all.

## Defensive / administrative relevance

Use the narrowest account that meets the service's need, and prefer managed families where a static password would otherwise be shared. gMSA cannot be shared across domains and is not supported as a failover-cluster resource, although services hosted on cluster nodes can use it [Microsoft Learn: Group Managed Service Accounts overview](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-managed-service-accounts/group-managed-service-accounts/group-managed-service-accounts-overview). Encryption-type configuration matters: the domain controller reads `msDS-SupportedEncryptionTypes` when choosing a service-ticket encryption type, and Microsoft recommends AES. Accounts with elevated rights or delegation properties deserve review because those are directory-configured attributes, not consequences of the account label.

## Verification and investigation

Read account attributes with [[powershell-ad]] or [[adsi-edit]], resolve SPNs through [[service-principal-names]], and inspect host service configuration through [[service-security-model]]; compare configured intent with observed behavior using [[configuration-verification]]. A graph tool may model an ability to read a managed password as an edge, but that is a **modeled** relationship from collected descriptors, not evidence of a retrieval; see [[acl-collection]] and [[data-limitations]].

## Tooling

[[aduc]], [[powershell-ad]] and [[adsi-edit]] expose account objects; [[bloodhound-tool]] shows the modeled ACL-derived relationships subject to those limits.

## Limitations — What this page does not tell you

This page does **not** explain gMSA password retrieval step by step ([[managed-service-accounts]]), Kerberos exchanges or ticket flags ([[kerberos-architecture]], [[kerberos-tickets]]), SPN syntax and registration rules ([[service-principal-names]]), service security descriptors and logon rights ([[service-security-model]], [[user-rights]]), or how a DACL decision is evaluated ([[permission-evaluation]]). It cannot tell you which account a specific installed service actually uses on a given host — that is host-local evidence. It contains no credential-extraction or abuse procedure.

## Related concepts

- [[managed-service-accounts]] — gMSA/sMSA/dMSA mechanics
- [[service-principal-names]] — SPN registration and resolution
- [[service-security-model]] — where a service's logon identity is configured
- [[security-principals]] — the account as an ACL trustee
- [[kerberos-tickets]] — service tickets and the service key
- [[delegation]] — delegation settings on the service account
- [[effective-permissions]] — configured rights versus evaluated access
