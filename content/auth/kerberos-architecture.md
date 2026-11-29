---
title: "Kerberos Architecture"
section: auth
slug: kerberos-architecture
aliases: ["Kerberos", "KDC", "AS", "TGS"]
summary: "Kerberos in AD DS is a trusted-third-party ticket protocol implemented by a KDC on every DC; its AS, TGS and AP exchanges move authenticated identity and service keys without re-sending the password."
related:
  - kerberos-tickets
  - service-principal-names
  - service-accounts
  - trust-relationships
  - ntlm
  - authentication-vs-authorization
refs:
  - title: "RFC 4120: The Kerberos Network Authentication Service (V5)"
    author: "Neuman, Yu, Hartman, Raeburn (IETF RFC Editor)"
    url: "https://www.rfc-editor.org/rfc/rfc4120.html"
    section: "§1.1, §1.6, §1.7, §3.1–3.3, §7.3"
    date: "2005-07"
  - title: "[MS-KILE]: Kerberos Network Authentication Service (V5) Synopsis"
    author: "Microsoft Open Specifications"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-kile/b4af186e-b2ff-43f9-b18e-eedb366abf13"
    section: "§1.3.2 AS/TGS/AP exchanges; GSS/SASL"
    date: "2026-09-25"
  - title: "Kerberos authentication overview in Windows Server"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/security/kerberos/kerberos-authentication-overview"
    section: "Overview; How Kerberos authentication works; Encryption types"
    date: "2026-09-15"
  - title: "Key Distribution Center — Win32 apps"
    author: "Microsoft (Win32 docs)"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthn/key-distribution-center"
    section: "AS/TGS services; krbtgt; trust keys; LSA hosting"
    date: "2025-04-15"
  - title: "Ticket-Granting Service Exchange — Win32 apps"
    author: "Microsoft (Win32 docs)"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthn/ticket-granting-service-exchange"
    section: "Steps 1–8"
    date: "2018-05-31"
  - title: "Kerberos Authentication Troubleshooting Guidance"
    author: "Microsoft Support"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/windows-security/kerberos-authentication-troubleshooting-guidance"
    section: "Clock synchronization; common errors"
    date: "2026-02-19"
  - title: "[MS-SFU]: Glossary"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-sfu/4a624fb5-a078-4d30-8ad1-e9ab71e0bc47"
    section: "Glossary"
    date: "n.d."
---

## Overview

Kerberos V5 is a trusted-third-party authentication protocol using shared-secret cryptography. A Key Distribution Center (KDC) shares a key with each principal in its realm and issues time-limited tickets; a ticket is a record sealed with the *server's* key and useful only together with a fresh authenticator [IETF: RFC 4120 §1.1 and §1.7](https://www.rfc-editor.org/rfc/rfc4120.html). In Active Directory Domain Services (AD DS) the realm is an AD domain, and each domain controller (DC) hosts a KDC inside its [[lsass|LSA]] process [Microsoft Learn: Key Distribution Center](https://learn.microsoft.com/en-us/windows/win32/secauthn/key-distribution-center). This page covers the architecture and message flow; ticket fields and lifecycle belong on [[kerberos-tickets]].

## Why this exists

Password-based authentication to every service would reuse a long-term secret on every connection and require the service to verify it. Kerberos separates an initial proof from subsequent service access: after one logon the client obtains a ticket-granting ticket (TGT) and a logon-session key, then requests service tickets without repeating the password [Microsoft Learn: Kerberos authentication overview](https://learn.microsoft.com/en-us/windows-server/security/kerberos/kerberos-authentication-overview). Because a service ticket is encrypted in the service's key, the service decrypts it locally and does not need to contact a DC for every connection [Microsoft Learn: Session Tickets](https://learn.microsoft.com/en-us/windows/win32/secauthn/session-tickets).

## Technical definition

A **principal** is the entity named in a ticket; a **realm** is the KDC's administrative domain; a **credential** is a ticket plus its session key. RFC 4120 specifies the TGS principal as realm plus `("krbtgt", target realm)`, for example `krbtgt/MIT.EDU` [IETF: RFC 4120 §7.3](https://www.rfc-editor.org/rfc/rfc4120.html). In Windows the `krbtgt` account is created automatically with the domain, cannot be deleted or renamed, and its random password derives the key used to encrypt TGTs; a domain trust account password derives inter-realm keys for referral tickets [Microsoft Learn: Key Distribution Center](https://learn.microsoft.com/en-us/windows/win32/secauthn/key-distribution-center). The KDC's account database is the domain's AD DS database, and the [[global-catalog|Global Catalog]] supplies cross-domain referral information.

## Architecture / where the information resides

The three protocol entry points are AS (credentials -> TGT), TGS (TGT + authenticator + SPN -> service ticket) and AP (service ticket + new authenticator -> service, with optional AP-REP for mutual authentication) [Microsoft OpenSpecs: MS-KILE §1.3.2](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-kile/b4af186e-b2ff-43f9-b18e-eedb366abf13).

**Figure: AS, TGS and AP exchanges in one domain, with the key that protects each object.**

```mermaid
flowchart LR
  C["Client principal"] -->|"AS-REQ + pre-authentication"| AS["AS entry point in KDC on a DC"]
  K["krbtgt key in AD"] --> AS
  AS -->|"AS-REP"| CA["LSA ticket cache"]
  CA -->|"TGS-REQ: TGT, authenticator, SPN"| TG["TGS entry point in same KDC"]
  TG --> AD["AD: SPN -> account -> service key"]
  AD --> ST["Service ticket under service key"]
  ST --> S["Service decrypts locally"]
  S --> AP["AP exchange inside SMB / LDAP / HTTP"]
```

The diagram shows that AS and TGS are entry points in *one* KDC service, not two servers [IETF: RFC 4120 §1.1](https://www.rfc-editor.org/rfc/rfc4120.html). The `krbtgt` key protects the TGT; the service's long-term key — from a computer or [[service-accounts|service account]] — protects the service ticket; the client's password-derived key protects only its copy of the session key in AS-REP. The AP exchange is passive: an upper-layer protocol carries it, and the optional AP-REP encrypts the client's timestamp back to authenticate the server [Microsoft OpenSpecs: MS-KILE §1.3.2](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-kile/b4af186e-b2ff-43f9-b18e-eedb366abf13). SPN resolution is detailed on [[service-principal-names]].

**Sources:** [IETF: RFC 4120 §1.1/§7.3](https://www.rfc-editor.org/rfc/rfc4120.html); [Microsoft OpenSpecs: MS-KILE §1.3.2](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-kile/b4af186e-b2ff-43f9-b18e-eedb366abf13); [Microsoft Learn: Key Distribution Center](https://learn.microsoft.com/en-us/windows/win32/secauthn/key-distribution-center); [Microsoft Learn: Ticket-Granting Service Exchange](https://learn.microsoft.com/en-us/windows/win32/secauthn/ticket-granting-service-exchange).

## Relevant components

The KDC co-locates with AD on every DC; [[trust-relationships|trusts]] carry identities across realms via referrals when no direct trust exists [Microsoft Learn: Key Distribution Center](https://learn.microsoft.com/en-us/windows/win32/secauthn/key-distribution-center). On the client, Kerberos state is integrated with Winlogon single sign-on and tickets are held in the LSA cache [Microsoft Learn: Kerberos authentication overview](https://learn.microsoft.com/en-us/windows-server/security/kerberos/kerberos-authentication-overview). The Kerberos SSP is the preferred provider for domain services such as LDAP, RPC, SMB/CIFS, IIS and IPsec, while NTLM covers workgroup and fallback cases.

## How it works

In the **AS exchange**, the client sends `KRB_AS_REQ` with its principal name and optional pre-authentication; the KDC returns `KRB_AS_REP` with a TGT and a session key encrypted to the client, avoiding reuse of the long-term key [Microsoft OpenSpecs: MS-KILE §1.3.2](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-kile/b4af186e-b2ff-43f9-b18e-eedb366abf13). Pre-authentication — demonstrating knowledge of the key — is required by default in Windows [Microsoft OpenSpecs: MS-SFU Glossary](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-sfu/4a624fb5-a078-4d30-8ad1-e9ab71e0bc47).

In the **TGS exchange**, `KRB_TGS_REQ` carries the TGT, an authenticator encrypted with the logon-session key, and the requested SPN. The KDC decrypts the TGT with the `krbtgt` key, extracts the session key, validates the authenticator, copies authorization data, generates a new service session key and returns a service ticket encrypted in the service's key [Microsoft Learn: Ticket-Granting Service Exchange](https://learn.microsoft.com/en-us/windows/win32/secauthn/ticket-granting-service-exchange). Thereafter the client uses the logon-session key, not its password-derived long-term key, when talking to the TGS [Microsoft Learn: Ticket-Granting Tickets](https://learn.microsoft.com/en-us/windows/win32/secauthn/ticket-granting-tickets).

In the **AP exchange**, the client sends `KRB_AP_REQ` (ticket plus fresh authenticator) inside the application protocol; the service decrypts the ticket and checks the authenticator [Microsoft OpenSpecs: MS-KILE §1.3.2](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-kile/b4af186e-b2ff-43f9-b18e-eedb366abf13). Clock skew must be small — the RFC gives roughly five minutes as an example, and Windows troubleshooting guidance requires DC/client/server clocks within five minutes — and servers keep replay caches [IETF: RFC 4120 §1.6](https://www.rfc-editor.org/rfc/rfc4120.html) [Microsoft Learn: Kerberos Troubleshooting Guidance](https://learn.microsoft.com/en-us/troubleshoot/windows-server/windows-security/kerberos-authentication-troubleshooting-guidance).

For cross-realm access the chain is AS -> cross-realm TGT -> TGS in the target realm -> service ticket; the KDC follows a direct trust or a transitive next hop, and denies if no path exists [Microsoft Learn: How trusts work](https://learn.microsoft.com/en-us/entra/identity/domain-services/concepts-forest-trust).

## Relationships with other components

Kerberos authenticates; it does not decide access [IETF: RFC 4120 §1.4](https://www.rfc-editor.org/rfc/rfc4120.html). Microsoft's PAC extension carries authorization data inside tickets, consumed by the service to build a token on [[authentication-vs-authorization|authorization]]. [[delegation]] builds on forwarded tickets and S4U extensions, and [[ntlm|NTLM]] is the fallback when Kerberos cannot be used.

## Common misconceptions

- **"AS and TGS are two servers."** They are entry points in one KDC service on each DC [Microsoft Learn: Key Distribution Center](https://learn.microsoft.com/en-us/windows/win32/secauthn/key-distribution-center).
- **"Mutual authentication is automatic."** It requires the optional AP-REP step [Microsoft OpenSpecs: MS-KILE §1.3.2](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-kile/b4af186e-b2ff-43f9-b18e-eedb366abf13).
- **"Authenticating at connection setup protects the session."** Subsequent messages are protected only if the application uses the session key for signing or encryption [IETF: RFC 4120 §1.1](https://www.rfc-editor.org/rfc/rfc4120.html).
- **"A TGT and a service ticket are the same thing."** They share a structure but are encrypted under different keys and consumed by different parties [Microsoft Learn: Ticket-Granting Tickets](https://learn.microsoft.com/en-us/windows/win32/secauthn/ticket-granting-tickets).

## Defensive / administrative relevance

Ticket behavior depends on configured keys, clocks and encryption types. **Version-dependent behavior:** beginning with Windows Server 2025 the legacy `SupportedEncryptionTypes` registry key is no longer honored and Microsoft directs administrators to Group Policy instead; Windows-specific limits and extensions are normalized in MS-KILE rather than fully in RFC 4120 [Microsoft Learn: Kerberos authentication overview](https://learn.microsoft.com/en-us/windows-server/security/kerberos/kerberos-authentication-overview).

## Verification and investigation

Correlate KDC and client events in [[security-event-logs|security logs]] with clock state and SPN registration; [[kerberos-tickets]] covers ticket flags and PAC validation, while [[service-principal-names]] covers SPN verification. A single error code does not identify which exchange failed.

## Limitations — What this page does not tell you

This page covers protocol architecture, keys and exchange flow. It does **not** specify ticket structure, PAC buffers or ticket lifetimes ([[kerberos-tickets]]), SPN registration mechanics ([[service-principal-names]]), trust topology ([[trust-relationships]]), S4U/delegation models ([[delegation]]), or authorization evaluation ([[permission-evaluation]]). It contains no attack procedures and does not describe any particular environment.

## Related concepts

- [[kerberos-tickets]] — ticket contents and lifecycle
- [[service-principal-names]] — how a client names the target service
- [[service-accounts]] — the account whose key protects a service ticket
- [[trust-relationships]] — cross-realm authentication paths
- [[ntlm]] — the fallback challenge/response protocol
- [[authentication-vs-authorization]] — why a ticket is not an access grant
