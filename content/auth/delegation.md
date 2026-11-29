---
title: "Delegation"
section: auth
slug: delegation
aliases: ["Kerberos Delegation", "Unconstrained Delegation", "Constrained Delegation", "RBCD"]
summary: "Kerberos delegation lets a front-end service use a client's identity toward a back-end service; the three models differ in where the delegation allow-list is stored and which topologies they support."
evidence: configured
related:
  - kerberos-architecture
  - kerberos-tickets
  - service-principal-names
  - ad-delegation
  - service-accounts
  - security-tokens
refs:
  - title: "Kerberos constrained delegation overview in Windows Server"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/security/kerberos/kerberos-constrained-delegation-overview"
    section: "Feature description; RBCD across domains; Security implications; configuration"
    date: "2025-08-25"
  - title: "[MS-SFU]: S4U2proxy"
    author: "Microsoft Open Specifications"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-sfu/bde93b0e-f3c9-4ddf-9f44-e1453be7af5a"
    section: "§1.3.2"
    date: "2026-03-30"
  - title: "[MS-SFU]: Protocol Overview"
    author: "Microsoft Open Specifications"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-sfu/1fb9caca-449f-4183-8f7a-1a5fc7e7290a"
    section: "Figure 1; Figure 2 steps 1–10"
    date: "2026-03-30"
  - title: "Kerberos Authentication Troubleshooting Guidance — Windows Server"
    author: "Microsoft Support"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/windows-security/kerberos-authentication-troubleshooting-guidance"
    section: "Delegation issues; Important; supported topology types"
    date: "2026-02-12"
  - title: "Windows Authentication Concepts"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/windows-authentication-concepts"
    section: "Protocol transition; delegated authentication"
    date: "2024-09-24"
  - title: "RFC 4120: The Kerberos Network Authentication Service (V5)"
    author: "Neuman, Yu, Hartman, Raeburn (IETF RFC Editor)"
    url: "https://www.rfc-editor.org/rfc/rfc4120.html"
    section: "§2.6 Forwardable Tickets; §2.8 OK as Delegate"
    date: "2005-07-01"
  - title: "Service Accounts in Windows Server"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-service-accounts"
    section: "sMSA/gMSA/dMSA/virtual accounts; managed passwords; choosing"
    date: "2026-09-14"
---

## Overview

**Delegation** in Kerberos allows a front-end service to use a client's identity when connecting to a back-end service — the "double hop". It is a property of the service account and of the tickets involved, not a general permission to act as a user. This page is the canonical home for *Kerberos delegation*. It is distinct from [[ad-delegation]], which is the ACL-based delegation of administrative control over directory objects.

## Why this exists

A service that authenticates a client receives a ticket for *itself*. Without a delegation mechanism it cannot present that identity to a second service, so the back end sees only the service account. Kerberos solves this either by forwarding a ticket or by S4U extensions that obtain a new ticket whose client name is the original user [Microsoft Learn: [MS-SFU] Protocol Overview](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-sfu/1fb9caca-449f-4183-8f7a-1a5fc7e7290a).

## The three models

| Model | Where the allow-list lives | Mechanism | Topology |
|---|---|---|---|
| Unconstrained | No allow-list; the front end holds a forwardable TGT | `ok_as_delegate` on the incoming ticket; forwarded TGT | Cross-domain / cross-forest |
| Constrained (KCD) | Front-end account: `msDS-AllowedToDelegateTo` (SPNs) | S4U2self + S4U2proxy | Single domain |
| Resource-based constrained (RBCD) | Back-end resource account: `msDS-AllowedToActOnBehalfOfOtherIdentity` | S4U2self + S4U2proxy | Cross-domain / cross-forest (Windows Server 2012+) |

Unconstrained delegation is described by Microsoft as the least secure model and is not recommended; technically it relies on RFC 4120 forwardable tickets and the `ok_as_delegate` flag [Microsoft Learn: Kerberos Authentication Troubleshooting Guidance](https://learn.microsoft.com/en-us/troubleshoot/windows-server/windows-security/kerberos-authentication-troubleshooting-guidance) [RFC 4120 §2.6/§2.8](https://www.rfc-editor.org/rfc/rfc4120.html). Classic KCD requires an administrator to configure the front-end account's SPN list and is limited to one domain. RBCD shifts the decision to the resource owner and supports cross-domain and cross-forest delegation [Microsoft Learn: Kerberos constrained delegation overview](https://learn.microsoft.com/en-us/windows-server/security/kerberos/kerberos-constrained-delegation-overview).

## How it works (protocol level)

`S4U2self` lets a service obtain a service ticket to *itself* on behalf of a named user, typically after a non-Kerberos authentication; it supports local authorization decisions but does not by itself allow contacting other services. `S4U2proxy` supplies that forwardable ticket as an `additional-ticket` in a `KRB_TGS_REQ` with `CNAME-IN-ADDL-TKT`; the resulting ticket to the back end has the *user* as `cname` and copies authorization data from the first ticket. The KDC validates any PAC signature before issuing the second ticket [Microsoft Learn: [MS-SFU] S4U2proxy](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-sfu/bde93b0e-f3c9-4ddf-9f44-e1453be7af5a) [Microsoft Learn: [MS-SFU] Protocol Overview](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-sfu/1fb9caca-449f-4183-8f7a-1a5fc7e7290a). Protocol transition is described conceptually on [[authentication-fundamentals]] and in the Windows Authentication Concepts source cited above.

RBCD always permits protocol transition and represents it with well-known SIDs `S-1-18-1` (authentication authority asserted identity) and `S-1-18-2` (service asserted identity), letting back-end ACLs distinguish how the identity was asserted. The `Account is sensitive and cannot be delegated` setting blocks delegation of that account [Microsoft Learn: Kerberos constrained delegation overview](https://learn.microsoft.com/en-us/windows-server/security/kerberos/kerberos-constrained-delegation-overview).

## Relationships and precedence

The delegation allow-lists are attributes on security principal accounts, so [[service-accounts]] and [[service-principal-names]] are prerequisites. The delegated identity reaches the back end as a token, whose composition is covered on [[security-tokens]]. Constrained delegation and RBCD should not be configured on the same front/back-end pair: the KDC checks constrained delegation first, so it takes precedence [Microsoft Learn: Kerberos Authentication Troubleshooting Guidance](https://learn.microsoft.com/en-us/troubleshoot/windows-server/windows-security/kerberos-authentication-troubleshooting-guidance). Trust direction and topology affect whether any delegation can cross a boundary; see [[trust-relationships]].

## Misconceptions

- **"Delegation is the same as delegating control in AD."** No: [[ad-delegation]] changes ACLs on directory objects; Kerberos delegation changes which service may reuse a client identity.
- **"KCD and RBCD are interchangeable."** The list lives on the front end for KCD and on the resource for RBCD, and only RBCD supports cross-domain/cross-forest use.
- **"Unconstrained delegation is a Kerberos bug."** It is a documented ticket-forwarding behavior gated by ticket flags [RFC 4120 §2.6/§2.8](https://www.rfc-editor.org/rfc/rfc4120.html).

## Version-dependent behavior

RBCD requires Windows Server 2012 or later; dMSA migration breaks unconstrained delegation and requires updated machines. Verify feature support in the target forest [Microsoft Learn: Service Accounts in Windows Server](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-service-accounts).

## Defensive and verification relevance

Review which accounts have `TrustedForDelegation`, `msDS-AllowedToDelegateTo` or `msDS-AllowedToActOnBehalfOfOtherIdentity` using [[powershell-ad]] and [[trust-auditing]]-style review of principal attributes. A collected graph relationship such as a delegation edge is a model of configuration, not a live evaluation of token issuance.

## Limitations — What this page does not tell you

This page does **not** document AD delegation of control ([[ad-delegation]]), exact cross-realm RBCD PAC buffer details, step-by-step configuration commands, privilege escalation tradecraft, or PAC validation enforcement defaults. It does not restate the full AS/TGS/AP exchange ([[kerberos-architecture]]) or ticket structure ([[kerberos-tickets]]).

## Related concepts

- [[kerberos-architecture]] — KDC, AS/TGS and ticket flow
- [[kerberos-tickets]] — TGTs, service tickets and the PAC
- [[service-principal-names]] — SPNs and account key lookup
- [[ad-delegation]] — ACL-based delegation of control
- [[service-accounts]] — accounts that host delegated services
- [[security-tokens]] — the token built from delegated identity
