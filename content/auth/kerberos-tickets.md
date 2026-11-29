---
title: "Kerberos Tickets"
section: auth
slug: kerberos-tickets
aliases: ["TGT", "Service Ticket", "PAC", "Privilege Attribute Certificate"]
summary: "Kerberos tickets are time-limited records sealed with a server key; TGTs and service tickets share a structure, while the AD DS PAC carries the SIDs used to build a token."
related:
  - kerberos-architecture
  - security-tokens
  - service-principal-names
  - authentication-vs-authorization
  - delegation
  - permission-evaluation
refs:
  - title: "RFC 4120: The Kerberos Network Authentication Service (V5)"
    author: "Neuman, Yu, Hartman, Raeburn (IETF RFC Editor)"
    url: "https://www.rfc-editor.org/rfc/rfc4120.html"
    section: "§1.7 Glossary; §2.1, §2.6, §2.8 Ticket flags; §3.1"
    date: "2005-07"
  - title: "Ticket-Granting Tickets — Win32 apps"
    author: "Microsoft (Win32 docs)"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthn/ticket-granting-tickets"
    section: "Whole article"
    date: "2018-05-31"
  - title: "Session Tickets — Win32 apps"
    author: "Microsoft (Win32 docs)"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthn/session-tickets"
    section: "Whole article"
    date: "2018-05-31"
  - title: "[MS-PAC]: Introduction"
    author: "Microsoft Open Specifications"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/c38cc307-f3e6-4ed4-8c81-dc550d96223c"
    section: "§1 Introduction"
    date: "2024-04-23"
  - title: "[MS-PAC]: KERB_VALIDATION_INFO"
    author: "Microsoft Open Specifications"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/69e86ccc-85e3-41b9-b514-7d969cd0ed73"
    section: "§2.5 Structure fields"
    date: "2024-04-23"
  - title: "[MS-PAC]: Structure Examples"
    author: "Microsoft Open Specifications"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/52466270-28c0-460b-9f9b-021e81f29847"
    section: "§2.3/§2.4 buffer types"
    date: "2024-04-23"
  - title: "Using Security Packages — Win32 apps"
    author: "Microsoft (Win32 docs)"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthn/using-security-packages"
    section: "LSA-only access to the ticket cache"
    date: "2025-03-12"
  - title: "[MS-PAC]: PAC Credentials"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/2f9cae55-350a-423e-a692-1d16659e544a"
    section: "PAC credentials structures"
    date: "n.d."
  - title: "[MS-PAC]: PAC_SIGNATURE_DATA"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/6e95edd3-af93-41d4-8303-6c7955297315"
    section: "PAC signature data"
    date: "n.d."
---

## Overview

A Kerberos ticket is a time-limited record containing client identity, a session key, a timestamp and other data, sealed with the key of the server that will consume it; it is useful only together with a fresh authenticator [IETF: RFC 4120 §1.1/§1.7](https://www.rfc-editor.org/rfc/rfc4120.html). The same ticket structure serves two roles: the **TGT**, encrypted with the domain's `krbtgt` key and consumed by the KDC's TGS, and the **service ticket**, encrypted with the service's long-term key and consumed by the service [Microsoft Learn: Ticket-Granting Tickets](https://learn.microsoft.com/en-us/windows/win32/secauthn/ticket-granting-tickets) [Microsoft Learn: Session Tickets](https://learn.microsoft.com/en-us/windows/win32/secauthn/session-tickets). The AS/TGS/AP message flow is on [[kerberos-architecture]]; this page covers ticket contents and lifecycle.

## Where the data lives

The KDC builds the PAC during initial authentication and embeds it in the TGT. The TGS copies authorization data into derivative service tickets, adding resource-domain group membership appropriate to the resource domain [Microsoft OpenSpecs: MS-PAC Structure Examples](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/52466270-28c0-460b-9f9b-021e81f29847). Client tickets and session keys are held in the LSA ticket cache, which no process other than LSA may access [Microsoft Learn: Using Security Packages](https://learn.microsoft.com/en-us/windows/win32/secauthn/using-security-packages).

**Figure: PAC anatomy and its path from KDC to a resource token.**

```mermaid
flowchart TD
  A["AS builds TGT: identity, session key, timestamp, PAC"] --> B["AuthorizationData wrapper: AD-IF-RELEVANT / AD-WIN2K-PAC"]
  B --> C["PACTYPE typed buffers"]
  C --> D["KERB_VALIDATION_INFO: UserId, GroupIds, ExtraSids"]
  C --> E["Client info + server/KDC PAC signatures"]
  A --> F["TGS copies authorization data into service ticket"]
  F --> G["Service decrypts with its own key"]
  G --> H["Resource LSA builds token from PAC SIDs"]
  H --> I["Optional PAC validation via Net Logon to DC"]
```

The upper branch shows the nested structure: the PAC is an AuthorizationData payload, not an RFC Kerberos field. The lower branch shows the lifecycle: KDC build in AS -> propagation at TGS -> local decryption by the service -> token construction -> optional validation through the Net Logon secure channel [Microsoft OpenSpecs: MS-PAC Introduction](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/c38cc307-f3e6-4ed4-8c81-dc550d96223c). Token construction and the later access check are the authorization half described on [[authentication-vs-authorization]].

**Sources:** [Microsoft OpenSpecs: MS-PAC Introduction](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/c38cc307-f3e6-4ed4-8c81-dc550d96223c); [Microsoft OpenSpecs: MS-PAC Structure Examples](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/52466270-28c0-460b-9f9b-021e81f29847); [Microsoft Learn: Using Security Packages](https://learn.microsoft.com/en-us/windows/win32/secauthn/using-security-packages).

## Technical definition

The **PAC** exists precisely because RFC 4120 Kerberos does not provide authorization; it is Microsoft's AuthorizationData extension carrying group membership and other logon information [Microsoft OpenSpecs: MS-PAC Introduction](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/c38cc307-f3e6-4ed4-8c81-dc550d96223c). Its `KERB_VALIDATION_INFO` buffer holds logon times, names, `UserId`, `PrimaryGroupId`, `GroupIds`, `UserAccountControl`, `ExtraSids` and resource-group data [Microsoft OpenSpecs: MS-PAC KERB_VALIDATION_INFO](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/69e86ccc-85e3-41b9-b514-7d969cd0ed73). Two `PAC_SIGNATURE_DATA` structures carry a server-key and a KDC-key signature, verifiable only by parties holding those keys [Microsoft OpenSpecs: MS-PAC PAC_SIGNATURE_DATA](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/6e95edd3-af93-41d4-8303-6c7955297315).

## How it works / lifecycle

At initial authentication the client receives a TGT plus a session key encrypted with its password-derived key; thereafter it uses the logon-session key with the TGS, not the long-term key [Microsoft Learn: Ticket-Granting Tickets](https://learn.microsoft.com/en-us/windows/win32/secauthn/ticket-granting-tickets). At TGS the KDC produces a service ticket under the service's key [Microsoft Learn: Ticket-Granting Service Exchange](https://learn.microsoft.com/en-us/windows/win32/secauthn/ticket-granting-service-exchange). At AP the service decrypts the ticket, checks the fresh authenticator and may use ticket authorization data for access control; optional AP-REP authenticates the server [Microsoft OpenSpecs: MS-KILE §1.3.2](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-kile/b4af186e-b2ff-43f9-b18e-eedb366abf13). Tickets are reused from the LSA cache until expiry [Microsoft Learn: Kerberos authentication overview](https://learn.microsoft.com/en-us/windows-server/security/kerberos/kerberos-authentication-overview).

Ticket **flags** record how a ticket was obtained and how it may be used: `INITIAL` and `PRE-AUTHENT` describe initial authentication, while `forwardable` and `ok_as_delegate` drive delegation behavior [IETF: RFC 4120 §2.1/§2.6/§2.8](https://www.rfc-editor.org/rfc/rfc4120.html). Servers keep replay caches, and RFC 4120 assumes loosely synchronized clocks (tolerance on the order of five minutes) rather than perfect synchrony [IETF: RFC 4120 §1.6](https://www.rfc-editor.org/rfc/rfc4120.html).

## Relationships with other components

The PAC's SIDs are the input to [[security-tokens|token]] construction, and the token is what [[permission-evaluation]] uses; PAC contents are filtered at trust boundaries [Microsoft OpenSpecs: MS-PAC SID Filtering](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/55fc19f2-55ba-4251-8a6a-103dd7c66280). [[delegation|S4U2proxy]] requires a forwardable ticket whose authorization data is copied into the new ticket, with the KDC checking PAC signatures before issuing it [Microsoft OpenSpecs: MS-SFU S4U2proxy](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-sfu/bde93b0e-f3c9-4ddf-9f44-e1453be7af5a). The service key needed to decrypt a service ticket is selected via [[service-principal-names|SPN resolution]].

## Common misconceptions

- **"PAC is part of the RFC 4120 standard."** It is a Microsoft AuthorizationData extension [Microsoft OpenSpecs: MS-PAC Introduction](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/c38cc307-f3e6-4ed4-8c81-dc550d96223c).
- **"A ticket grants access."** It authenticates; authorization remains a separate decision [IETF: RFC 4120 §1.4](https://www.rfc-editor.org/rfc/rfc4120.html).
- **"TGT and service ticket are interchangeable."** Different keys, different consumers, shared structure [Microsoft Learn: Session Tickets](https://learn.microsoft.com/en-us/windows/win32/secauthn/session-tickets).

## Defensive / administrative relevance

PAC signatures are the integrity mechanism for the authorization payload; large group counts can break token/PAC handling in HTTP stacks [Microsoft Learn: Kerberos Troubleshooting Guidance](https://learn.microsoft.com/en-us/troubleshoot/windows-server/windows-security/kerberos-authentication-troubleshooting-guidance). **Version-dependent behavior:** Windows has progressively tightened PAC validation enforcement; exact current defaults were not verified from an official source here and must be checked against the target build. PAC credentials may carry password-equivalent material for other protocols when authentication used another mechanism; these must be protected and must not appear in other protocols [Microsoft OpenSpecs: MS-PAC PAC Credentials](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/2f9cae55-350a-423e-a692-1d16659e544a).

## Verification and investigation

Ticket and PAC behavior is observed indirectly through [[security-event-logs|authentication events]] and [[microsoft-diagnostic-tools|diagnostic tooling]]; a decoded ticket is a point-in-time observation, not configured policy. Verify the service account and SPN that selected the key on [[service-principal-names]].

## Limitations — What this page does not tell you

This page covers ticket structure, contents and lifecycle. It does **not** explain AS/TGS/AP architecture or cross-realm referrals ([[kerberos-architecture]]), the full S4U/delegation model ([[delegation]]), the DACL access-check algorithm ([[permission-evaluation]]), or how a user right differs from an ACL right ([[user-rights]]). It includes no attack procedures.

## Related concepts

- [[kerberos-architecture]] — the exchanges that issue and consume tickets
- [[security-tokens]] — what the resource builds from the PAC
- [[service-principal-names]] — how the service key is selected
- [[authentication-vs-authorization]] — why the PAC is an authorization payload, not a grant
- [[delegation]] — forwarding and S4U uses of tickets
- [[permission-evaluation]] — the subsequent access decision
