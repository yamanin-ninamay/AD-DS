---
title: "Service Principal Names"
section: auth
slug: service-principal-names
aliases: ["SPN", "SPNs", "Service Principal Name"]
summary: "An SPN maps a service instance to the account whose key protects its tickets; it is stored in the servicePrincipalName attribute on that account and resolved by the KDC at TGS time."
related:
  - kerberos-architecture
  - service-accounts
  - managed-service-accounts
  - delegation
  - kerberos-tickets
refs:
  - title: "Service principal names — Win32 apps"
    author: "Microsoft (Win32 docs)"
    url: "https://learn.microsoft.com/en-us/windows/win32/ad/service-principal-names"
    section: "Whole article"
    date: "2025-02-19"
  - title: "How to configure SPN for Windows Server"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/how-to-configure-spn"
    section: "SPN format; manage SPNs; delegation of SPN permissions"
    date: "2026-02-16"
  - title: "How a Service Registers its SPNs — Win32 apps"
    author: "Microsoft (Win32 docs)"
    url: "https://learn.microsoft.com/en-us/windows/win32/ad/how-a-service-registers-its-spns"
    section: "DsGetSpn / DsWriteAccountSpn; LocalSystem special case"
    date: "2025-03-12"
  - title: "Setspn — Windows Server command reference"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/setspn"
    section: "Parameters; Remarks (host SPN substitution; duplicate checks)"
    date: "2026-02-16"
  - title: "[MS-KILE]: Kerberos Network Authentication Service (V5) Synopsis"
    author: "Microsoft Open Specifications"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-kile/b4af186e-b2ff-43f9-b18e-eedb366abf13"
    section: "§1.3.2 AS/TGS/AP exchanges"
    date: "2026-09-25"
---

## Overview

A Service Principal Name (SPN) uniquely identifies a service instance. Kerberos uses it to associate that instance with the account the service logs on as, so a client can request authentication for a service without knowing the account name [Microsoft Learn: Service principal names](https://learn.microsoft.com/en-us/windows/win32/ad/service-principal-names). Its normal format is `serviceclass/host:port/servicename`, with the port and name frequently omitted [Microsoft Learn: How to configure SPN](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/how-to-configure-spn). This page covers SPN registration, storage and lookup; the surrounding exchange flow is on [[kerberos-architecture]].

## Where the data lives

An SPN is a value of the multivalued, nonlinked `servicePrincipalName` attribute on a user or computer account object in Active Directory Domain Services (AD DS). A service running as LocalSystem uses the host computer account's SPNs [Microsoft Learn: How to configure SPN](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/how-to-configure-spn) [Microsoft Learn: How a Service Registers its SPNs](https://learn.microsoft.com/en-us/windows/win32/ad/how-a-service-registers-its-spns). These values are **configured directory data** — object attributes in the domain partition — not ticket cache contents and not resource ACLs.

## How it works

**Registration.** Service installers compose SPNs, for example with `DsGetSpn`, and write them to the logon account with `DsWriteAccountSpn`; domain join and service installation normally do this automatically [Microsoft Learn: How a Service Registers its SPNs](https://learn.microsoft.com/en-us/windows/win32/ad/how-a-service-registers-its-spns). When a service's logon account changes, its SPNs must move to the new account. One SPN maps to exactly one account [Microsoft Learn: Service principal names](https://learn.microsoft.com/en-us/windows/win32/ad/service-principal-names).

**Lookup.** In a TGS request the client names the SPN; the KDC looks it up in AD, finds the account and encrypts the service ticket with that account's key [Microsoft OpenSpecs: MS-KILE §1.3.2](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-kile/b4af186e-b2ff-43f9-b18e-eedb366abf13). The service decrypts the ticket with its own key, which is why [[managed-service-accounts|gMSAs]] used by load-balanced instances must share one principal/key [Microsoft Learn: Group Managed Service Accounts overview](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-managed-service-accounts/group-managed-service-accounts/group-managed-service-accounts-overview). `HOST/...` entries on computer accounts effectively cover many service classes such as `CIFS/` and `LDAP/` when no explicit SPN exists [Microsoft Learn: Setspn](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/setspn).

| Failure condition | Observed result |
|---|---|
| SPN absent or on the wrong account | `KDC_ERR_S_PRINCIPAL_UNKNOWN` |
| Duplicate SPN across accounts | `KDC_ERR_S_PRINCIPAL_NOT_UNIQUE` |
| Ticket encrypted for a different key than the service holds | `KRB_AP_ERR_MODIFIED` |

[Microsoft Learn: Kerberos Authentication Troubleshooting Guidance](https://learn.microsoft.com/en-us/troubleshoot/windows-server/windows-security/kerberos-authentication-troubleshooting-guidance)

## Relationships with other components

Constrained delegation stores an allow-list of target SPNs on the front-end account, while resource-based constrained delegation lists principals on the back-end account; both depend on SPN identity [Microsoft Learn: Kerberos constrained delegation overview](https://learn.microsoft.com/en-us/windows-server/security/kerberos/kerberos-constrained-delegation-overview). [[service-accounts|Service accounts]] carry the SPN values; the resulting ticket is described on [[kerberos-tickets]]. [[identity-resolution|Identity resolution]] can also map an SPN form to an account in a bind.

## Common misconceptions

- **"An SPN is the service account's name."** It is registered *on* the account; misplaced or duplicate SPNs break Kerberos even when the password is correct [Microsoft Learn: Service principal names](https://learn.microsoft.com/en-us/windows/win32/ad/service-principal-names).
- **"SPNs are local service configuration."** They are AD attributes and therefore replicate like other directory data.
- **"An SPN authorizes the client."** It selects a key for authentication; access is decided separately on [[authentication-vs-authorization]].

## Defensive / administrative relevance

SPN hygiene is a configured-state problem: duplicates and stale entries on former logon accounts are found by comparing directory values, not by reading tickets. **Version-dependent behavior:** IP-address SPNs require explicit client opt-in (`TryIPSPN`) and static addresses; this is not a default design [Microsoft Learn: Configuring Kerberos for IP Address](https://learn.microsoft.com/en-us/windows-server/security/kerberos/configuring-kerberos-over-ip).

## Verification and investigation

`setspn -L`, `-X` and `-Q` are documented administrative options for listing, duplicate checking and querying SPNs; results should be correlated with KDC and Security events [Microsoft Learn: Setspn](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/setspn) [Microsoft Learn: Kerberos Troubleshooting Guidance](https://learn.microsoft.com/en-us/troubleshoot/windows-server/windows-security/kerberos-authentication-troubleshooting-guidance). Use [[adsi-edit|directory tooling]] to read the raw `servicePrincipalName` values.

## Limitations — What this page does not tell you

This page covers SPN format, registration, storage and resolution. It does **not** describe AS/TGS/AP message detail ([[kerberos-architecture]]), delegation configuration models ([[delegation]]), ticket or PAC fields ([[kerberos-tickets]]), or ACL evaluation ([[permission-evaluation]]). It contains no attack procedures and cannot tell you whether a given environment's SPNs are correct.

## Related concepts

- [[kerberos-architecture]] — where the SPN is used in the TGS exchange
- [[service-accounts]] — the accounts that hold SPNs
- [[managed-service-accounts]] — shared principals for load-balanced services
- [[delegation]] — SPN lists in constrained delegation
- [[kerberos-tickets]] — the ticket encrypted with the selected key
