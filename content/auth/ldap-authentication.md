---
title: "LDAP Authentication"
section: auth
slug: ldap-authentication
aliases: ["LDAP Bind", "Simple Bind", "SASL", "LDAPS", "StartTLS"]
summary: "An LDAP Bind establishes the authentication identity of a session; AD DS supports simple and SASL binds, with TLS protection provided by LDAPS or StartTLS rather than by the bind itself."
related:
  - ldap
  - ldap-operations
  - kerberos-architecture
  - ntlm
  - identity-resolution
  - security-principals
refs:
  - title: "RFC 4511: Lightweight Directory Access Protocol (LDAP): The Protocol"
    author: "J. Sermersheim, Ed. (IETF RFC Editor)"
    url: "https://www.rfc-editor.org/rfc/rfc4511.html"
    section: "§4.2 Bind Operation; §4.2.1/§4.2.2; §4.14 StartTLS"
    date: "2006-06"
  - title: "[MS-ADTS]: Supported Authentication Methods"
    author: "Microsoft Open Specifications"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/e7d814a5-4cb5-4b0d-b408-09d79988b550"
    section: "§5.1.1.1 (simple, SASL, Sicily; mechanism table)"
    date: "2026-08-24"
  - title: "[MS-ADTS]: Simple Authentication"
    author: "Microsoft Open Specifications"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/6a5891b8-928e-4b75-a4a5-0e3b77eaca52"
    section: "§5.1.1.1.1 (ordered name forms)"
    date: "2025-11-12"
  - title: "[MS-ADTS]: Using SSL/TLS"
    author: "Microsoft Open Specifications"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/8e73932f-70cf-46d6-88b1-8d9f86235e81"
    section: "§5.1.2.2 (LDAPS, StartTLS, EXTERNAL bind)"
    date: "2026-08-24"
  - title: "LDAP session security settings and requirements after ADV190023 (KB4563239)"
    author: "Microsoft Support"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/ldap-session-security-settings-requirements-adv190023"
    section: "Summary; four session-option cases; LDAPServerIntegrity / LdapEnforceChannelBinding"
    date: "2026-02-18"
  - title: "Configure certificates for LDAP over SSL in Active Directory Domain Services"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/configure-ldap-signing-certificates"
    section: "Prerequisites; Verify LDAPS connectivity"
    date: "2026-01-16"
  - title: "[MS-ADTS]: SASL Authentication"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/989e0748-0953-455d-9d37-d08dfbf3998b"
    section: "SASL authentication"
    date: "n.d."
---

## Overview

LDAP is the protocol used to read and modify Active Directory Domain Services (AD DS) directory data; the **Bind** operation is its "authenticate" operation and establishes the authentication identity of an LDAP session [IETF: RFC 4511 §4.2](https://www.rfc-editor.org/rfc/rfc4511.html). [[ldap]] covers the protocol and information model, [[ldap-operations]] covers search and update operations; this page covers how a session proves an identity. Authentication here is again distinct from authorization: a successful bind does not by itself grant rights to directory objects, which are checked against their DACLs on [[authentication-vs-authorization|authorization]].

## Where the data lives

Bind names are resolved to directory objects in the DC's database: DN, UPN, `sAMAccountName`, GUID, SID and SPN forms all map to accounts or objects [Microsoft OpenSpecs: MS-ADTS Simple Authentication](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/6a5891b8-928e-4b75-a4a5-0e3b77eaca52). The transport protection material — a Server Authentication certificate whose subject matches the DC FQDN — is local configuration installed on the DC to enable LDAPS on TCP 636 [Microsoft Learn: Configure certificates for LDAPS](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/configure-ldap-signing-certificates).

## How it works

**Bind choices.** AD DS supports only **simple** bind and **SASL** bind, plus legacy "Sicily" which maps to NTLM. SASL mechanisms include `GSS-SPNEGO` (Kerberos or NTLM underneath), `GSSAPI` (Kerberos), `EXTERNAL` and `DIGEST-MD5` [Microsoft OpenSpecs: MS-ADTS Supported Authentication Methods](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/e7d814a5-4cb5-4b0d-b408-09d79988b550). RFC 4511 defines `AuthenticationChoice` as simple or SASL, returns `resultCode: success` for a successful bind, and allows multi-step SASL exchanges [IETF: RFC 4511 §4.2](https://www.rfc-editor.org/rfc/rfc4511.html). LDAP is therefore itself a Kerberos/NTLM application: AP-exchange tokens ride inside SASL GSSAPI/GSS-SPNEGO binds.

**Simple bind name resolution.** AD DS tries name forms in a documented order: DN -> UPN (including a synthesized `sAMAccountName`@DNS-suffix) -> NetBIOS domain\ `sAMAccountName` -> canonicalName -> `objectGUID` -> displayName -> `servicePrincipalName` -> mapped SPN -> `objectSid` -> `sIDHistory` -> canonicalName-with-newline. A form matching multiple objects fails the bind, and an explicit `userPrincipalName` takes priority over a synthesized UPN [Microsoft OpenSpecs: MS-ADTS Simple Authentication](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/6a5891b8-928e-4b75-a4a5-0e3b77eaca52). See [[identity-resolution]] for the naming attributes themselves.

**Transport protection.** AD DS does not require TLS for simple bind, but a simple bind without protection sends cleartext credentials [Microsoft OpenSpecs: MS-ADTS Simple Authentication](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/6a5891b8-928e-4b75-a4a5-0e3b77eaca52). Two mechanisms exist: LDAPS on TCP 636 (Global Catalog 3269), where TLS is negotiated before LDAP traffic, and standard ports 389/3268 with the `StartTLS` extended operation [Microsoft OpenSpecs: MS-ADTS Using SSL/TLS](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/8e73932f-70cf-46d6-88b1-8d9f86235e81) [IETF: RFC 4511 §4.14](https://www.rfc-editor.org/rfc/rfc4511.html). With LDAPS plus a client certificate the connection is bound as that certificate's identity; with StartTLS the bind state is unchanged until a subsequent SASL `EXTERNAL` bind, and `EXTERNAL` on LDAPS without a client certificate is rejected [Microsoft OpenSpecs: MS-ADTS Using SSL/TLS](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/8e73932f-70cf-46d6-88b1-8d9f86235e81).

| Mechanism | Underlying authentication | Where identity comes from |
|---|---|---|
| Simple bind | Password in the bind request | Resolved bind DN and supplied password |
| SASL GSSAPI / GSS-SPNEGO | Kerberos (or NTLM under SPNEGO) | Kerberos ticket / NTLM response |
| SASL EXTERNAL over TLS | Client certificate | Certificate identity |

## Relationships with other components

[[kerberos-architecture|Kerberos]] and [[ntlm|NTLM]] provide the credentials carried by SASL binds; [[security-principals|security principals]] are the accounts to which bind names resolve; [[ldap-operations]] consumes the authenticated session for searches and updates. Cross-forest SPN resolution uses [[global-catalog|Global Catalog]] and trust data during [[trust-relationships|authentication routing]].

## Common misconceptions

- **"Bind is the same as search."** Bind establishes identity; search is a separate operation [IETF: RFC 4511 §4.2](https://www.rfc-editor.org/rfc/rfc4511.html).
- **"StartTLS immediately changes the bind identity."** It does not; a subsequent SASL `EXTERNAL` bind is required [Microsoft OpenSpecs: MS-ADTS Using SSL/TLS](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/8e73932f-70cf-46d6-88b1-8d9f86235e81).
- **"SASL means Kerberos."** `GSSAPI` is Kerberos; `GSS-SPNEGO` may select NTLM or Kerberos, and other mechanisms exist [Microsoft OpenSpecs: MS-ADTS Supported Authentication Methods](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/e7d814a5-4cb5-4b0d-b408-09d79988b550).

## Defensive / administrative relevance

Signing and channel binding are separate session protections: KB4563239 documents `LDAPServerIntegrity` (signing) and `LdapEnforceChannelBinding` (channel binding), with four session-option cases; `LdapEnforceChannelBinding=2` requires channel binding for TLS+SASL sessions, notably NTLM [Microsoft Support: LDAP session security after ADV190023](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/ldap-session-security-settings-requirements-adv190023). **Version-dependent behavior:** pre-2008 DCs mishandled some SASL-layer-encryption-over-TLS combinations, and current GPO defaults and rollout state must be verified rather than assumed [Microsoft OpenSpecs: MS-ADTS SASL Authentication](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/989e0748-0953-455d-9d37-d08dfbf3998b).

## Verification and investigation

Confirm which DC and port were contacted and whether signing/channel binding were negotiated; compare with [[security-event-logs|event logs]] and directory-side configuration. LDAPS enablement depends on the installed certificate [Microsoft Learn: Configure certificates for LDAPS](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/configure-ldap-signing-certificates).

## Limitations — What this page does not tell you

This page covers bind semantics, name resolution and transport protection. It does **not** cover search filters or operation result codes ([[ldap-operations]]), Kerberos message detail ([[kerberos-architecture]]), certificate issuance and template rights ([[ad-certificate-services]]), or object ACL evaluation ([[permission-evaluation]]). RFC 4513 bind-security semantics and RFC 8429 deprecation status were not verified here and are not asserted. No attack procedures are included.

## Related concepts

- [[ldap]] — protocol model, ports and rootDSE discovery
- [[ldap-operations]] — search and update operations
- [[kerberos-architecture]] — the protocol behind GSSAPI/SPNEGO binds
- [[ntlm]] — the fallback mechanism under SPNEGO and Sicily
- [[identity-resolution]] — how bind names map to accounts
- [[security-principals]] — the accounts that binds resolve to
