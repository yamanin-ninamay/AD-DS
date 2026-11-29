---
title: "Identity Resolution"
section: auth
slug: identity-resolution
aliases: ["UPN resolution", "Name Resolution"]
summary: "Identity resolution maps a presented identifier — UPN, sAMAccountName, DN, GUID, SID, SPN or objectSid — to an account object, from which the SID and group SIDs used for authorization are taken."
evidence: derived
related:
  - users
  - identity-lifecycle
  - security-principals
  - sids
  - service-principal-names
  - forests-domains-trees
  - kerberos-architecture
refs:
  - title: "User Naming Attributes — Win32 apps"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/ad/naming-properties"
    section: "userPrincipalName; sAMAccountName; objectGUID; objectSid; sIDHistory; UPN Management"
    date: "2024-09-10"
  - title: "[MS-ADTS]: GetUserLogonInfoByUPNOrAccountName"
    author: "Microsoft Open Specifications"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/c929e4a6-2ef9-46af-a9f2-2c68f8aa0d47"
    section: "§4.1.4.2 (logical processing)"
    date: "2025-04-08"
  - title: "[MS-ADTS]: Simple Authentication"
    author: "Microsoft Open Specifications"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/6a5891b8-928e-4b75-a4a5-0e3b77eaca52"
    section: "§5.1.1.1.1 (ordered name forms)"
    date: "2025-11-12"
  - title: "User Name Formats — Win32 apps"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthn/user-name-formats"
    section: "User Principal Name; Down-Level Logon Name"
    date: "2018-05-31"
  - title: "Service principal names — Win32 apps"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/ad/service-principal-names"
    section: "Whole article"
    date: "2025-02-19"
  - title: "Kerberos Authentication Troubleshooting Guidance — Windows Server"
    author: "Microsoft Support"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/windows-security/kerberos-authentication-troubleshooting-guidance"
    section: "Check events and logs; common issues; SPN errors"
    date: "2026-02-12"
  - title: "How trusts work for Microsoft Entra Domain Services"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/entra/identity/domain-services/concepts-forest-trust"
    section: "Kerberos-based processing of authentication requests over forest trusts"
    date: "2025-06-30"
---

## Overview

**Identity resolution** is the transformation of a presented name into an account object. Windows accepts several identifier forms — UPN, `sAMAccountName`, DN, GUID, SID and SPN — but authorization never uses those strings: it uses the SID and group SIDs obtained from the resolved object. This page is the canonical home for that mapping. The lifecycle of the attributes themselves is on [[identity-lifecycle]], and the categories of principal are on [[security-principals]].

## Why this exists

Users type names; protocols carry names; ACLs and tokens carry SIDs. A deterministic mapping is needed so that two callers presenting different names arrive at the same account, and so that ambiguity fails closed rather than selecting an arbitrary object. Different Windows entry points implement different lookup orders, so resolution is defined per protocol, not once globally [Microsoft Learn: [MS-ADTS] GetUserLogonInfoByUPNOrAccountName](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/c929e4a6-2ef9-46af-a9f2-2c68f8aa0d47) [Microsoft Learn: [MS-ADTS] Simple Authentication](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/6a5891b8-928e-4b75-a4a5-0e3b77eaca52).

## The identifier forms and where they live

All of these are attributes on directory objects; the [[global-catalog]] extends UPN and SPN lookups across a forest.

| Form | Attribute | Uniqueness / behavior |
|---|---|---|
| UPN | `userPrincipalName` | Internet-style `prefix@suffix`; forest-unique; suffix must be a forest DNS domain or a registered alternate suffix |
| Down-level logon | `sAMAccountName` | Legacy name, ≤20 characters; unique within a domain |
| DN | `distinguishedName` | Unambiguous path to an object; used as an LDAP bind name |
| GUID | `objectGUID` | Immutable 128-bit identifier, unchanged by rename or move |
| SID | `objectSid` | Binary identifier assigned at creation; placed in tokens and ACEs |
| SID history | `sIDHistory` | Former SIDs retained after migration |
| SPN | `servicePrincipalName` | Multivalued, nonlinked; maps a service instance to the account it runs as |

The UPN suffix must be a forest DNS domain or an alternate suffix listed in `uPNSuffixes` on the Partitions container in the configuration naming context; UPN uniqueness is checked against the local domain and the GC [Microsoft Learn: User Naming Attributes](https://learn.microsoft.com/en-us/windows/win32/ad/naming-properties).

## How logon-name resolution works

Windows supports two credential-entry formats: the UPN (`User@Example.com`) and the down-level logon name (`DOMAIN\UserName`, using the NetBIOS domain name) [Microsoft Learn: User Name Formats](https://learn.microsoft.com/en-us/windows/win32/secauthn/user-name-formats). The documented logical algorithm `GetUserLogonInfoByUPNOrAccountName` searches `userPrincipalName` first, then `sAMAccountName`, then parses the UPN prefix and retries it as `sAMAccountName`; if none resolves, it returns `STATUS_NO_SUCH_USER` [Microsoft Learn: [MS-ADTS] GetUserLogonInfoByUPNOrAccountName](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/c929e4a6-2ef9-46af-a9f2-2c68f8aa0d47).

LDAP simple bind uses a broader ordered list: DN -> UPN (including a synthesized `sAMAccountName`@DNS-suffix) -> NetBIOS domain`\`sAMAccountName -> `canonicalName` -> `objectGUID` -> `displayName` -> `servicePrincipalName` -> mapped SPN -> `objectSid` -> `sIDHistory` -> `canonicalName` with a newline. If a form maps to more than one object the bind fails, and an explicit `userPrincipalName` takes precedence over a synthesized UPN [Microsoft Learn: [MS-ADTS] Simple Authentication](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/6a5891b8-928e-4b75-a4a5-0e3b77eaca52). This ordered behavior is why a UPN-like string can resolve differently at an interactive logon prompt and at an LDAP bind.

**Figure: From a presented name to an authorization identity.**

```mermaid
flowchart TD
    N["Presented identifier"] --> U["userPrincipalName lookup"]
    U --> S["sAMAccountName lookup"]
    S --> P["Parse UPN prefix; retry as sAMAccountName"]
    P --> O["Account object in AD DS"]
    B["LDAP bind adds DN / GUID / SPN / SID forms"] --> O
    O --> SID["objectSid + group SIDs + sIDHistory"]
    SID --> PAC["PAC / access token"]
    X["No unique match: failure"] --> P
```

The diagram distinguishes the *input name* from the *resolved object* and from the *runtime identity*. Related internal pages: [[users]], [[sids]], [[kerberos-tickets]].

**Sources:** [Microsoft Learn: [MS-ADTS] GetUserLogonInfoByUPNOrAccountName](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/c929e4a6-2ef9-46af-a9f2-2c68f8aa0d47); [Microsoft Learn: [MS-ADTS] Simple Authentication](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/6a5891b8-928e-4b75-a4a5-0e3b77eaca52); [Microsoft Learn: User Naming Attributes](https://learn.microsoft.com/en-us/windows/win32/ad/naming-properties).

## SPNs and cross-forest resolution

An SPN identifies a *service instance*, not a person: in a TGS request the client names the SPN, the KDC looks it up in AD DS, finds the account and encrypts the service ticket with that account's key. One SPN maps to exactly one account; duplicates or SPNs on the wrong account produce `KDC_ERR_S_PRINCIPAL_UNKNOWN`, `KDC_ERR_S_PRINCIPAL_NOT_UNIQUE` or `KRB_AP_ERR_MODIFIED` errors even when the password is correct [Microsoft Learn: Service principal names](https://learn.microsoft.com/en-us/windows/win32/ad/service-principal-names) [Microsoft Learn: Kerberos Authentication Troubleshooting Guidance](https://learn.microsoft.com/en-us/troubleshoot/windows-server/windows-security/kerberos-authentication-troubleshooting-guidance). SPN registration and uniqueness are covered on [[service-principal-names]].

Across a forest trust, the GC and TDO suffix data determine where a UPN or SPN is resolved: the local DC searches its domain database, then the GC, then uses the trusted-namespace list as a routing hint [Microsoft Learn: How trusts work for Microsoft Entra Domain Services](https://learn.microsoft.com/en-us/entra/identity/domain-services/concepts-forest-trust). Routing is a trust concern ([[forest-trusts]]); the mapping from name to object remains the subject of this page.

## Name versus identity

The name used at logon is *not* the identity used for authorization. Once resolution succeeds, the account's SID and group SIDs populate the PAC and then the [[security-tokens|token]], which is what the access check consumes [Microsoft Learn: [MS-ADTS] Simple Authentication](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/6a5891b8-928e-4b75-a4a5-0e3b77eaca52). `sIDHistory` can add further SIDs to that set, with boundary filtering applied on [[sid-filtering-and-trust-hardening]].

## Misconceptions

- **"UPN, sAMAccountName and email are interchangeable."** UPN is forest-unique, `sAMAccountName` is domain-unique, and neither is required to equal an email address; alternate login IDs are an application or cloud configuration.
- **"GUID and SID are the same immutable identifier."** `objectGUID` identifies the directory object; `objectSid` is the authorization identity carried in tokens and ACEs [Microsoft Learn: User Naming Attributes](https://learn.microsoft.com/en-us/windows/win32/ad/naming-properties).
- **"Kerberos resolves a username directly."** A service ticket is requested for an SPN; the KDC resolves that SPN to an account [Microsoft Learn: Service principal names](https://learn.microsoft.com/en-us/windows/win32/ad/service-principal-names).

## Version-dependent behavior

The LDAP bind order above is documented in current [MS-ADTS: Simple Authentication](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/6a5891b8-928e-4b75-a4a5-0e3b77eaca52); older systems should be verified because SASL/TLS interaction changed after ADV190023. Entra Domain Services does not support alternate UPN suffixes on trusts, and same-suffix sign-in must use `sAMAccountName` — a product-specific constraint, not an AD DS rule [Microsoft Learn: How trusts work for Microsoft Entra Domain Services](https://learn.microsoft.com/en-us/entra/identity/domain-services/concepts-forest-trust).

## Defensive and verification relevance

Verify the exact attribute values with [[powershell-ad]] or [[adsi-edit]], and distinguish a resolution failure from an authentication failure in event data via [[security-event-logs]] and [[microsoft-diagnostic-tools]]. For SPN-specific checks use [[service-principal-names]]; for the resulting access decision see [[permission-evaluation]].

## Limitations — What this page does not tell you

This page does **not** document password verification, Kerberos message exchanges, the complete SPN registration procedure, name-suffix routing configuration or SID-filter rules. It does not define how group membership expands into a token ([[group-membership-resolution]]) or how a UPN is populated in a cloud directory. It does not assume email equals UPN.

## Related concepts

- [[users]] — user objects and naming attributes
- [[identity-lifecycle]] — provisioning through deprovisioning
- [[security-principals]] — principal kinds
- [[sids]] — the stable authorization identity
- [[service-principal-names]] — SPN registration and resolution
- [[forests-domains-trees]] — forest-unique UPN scope
- [[kerberos-architecture]] — tickets and the KDC
