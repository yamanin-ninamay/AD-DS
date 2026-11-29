---
title: "NTLM"
section: auth
slug: ntlm
aliases: ["NTLMv2", "Challenge Response", "Windows Challenge/Response"]
summary: "NTLM is a challenge/response security package that proves knowledge of a password-derived hash without sending the password; it validates each token through a DC and lacks server authentication."
related:
  - kerberos-architecture
  - authentication-fundamentals
  - ldap-authentication
  - service-principal-names
  - security-tokens
refs:
  - title: "Microsoft NTLM — Win32 apps"
    author: "Microsoft (Win32 docs)"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthn/microsoft-ntlm"
    section: "NTLM authentication; NTLM noninteractive authentication (steps 1–7)"
    date: "2025-07-10"
  - title: "Microsoft Negotiate — Win32 apps"
    author: "Microsoft (Win32 docs)"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthn/microsoft-negotiate"
    section: "Whole article (Kerberos-vs-NTLM conditions)"
    date: "2025-04-15"
  - title: "Kerberos authentication overview in Windows Server"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/security/kerberos/kerberos-authentication-overview"
    section: "More efficient authentication to servers; Mutual authentication"
    date: "2026-09-15"
  - title: "Credentials Processes in Windows Authentication"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication"
    section: "Component table; Local Security Authority; cached credentials"
    date: "2026-02-16"
  - title: "Security Support Provider Interface Architecture"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/security-support-provider-interface-architecture"
    section: "Default SSPs; Kerberos and NTLM SSP sections"
    date: "2026-02-16"
  - title: "How trusts work for Microsoft Entra Domain Services"
    author: "Microsoft (Justinha, Entra docs)"
    url: "https://learn.microsoft.com/en-us/entra/identity/domain-services/concepts-forest-trust"
    section: "NTLM referral processing"
    date: "2026-06-26"
  - title: "Configuring Kerberos for IP Address"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/security/kerberos/configuring-kerberos-over-ip"
    section: "IP-based SPN behavior"
    date: "n.d."
---

## Overview

NTLM (Windows Challenge/Response) is a security package that provides authentication, integrity and confidentiality to applications. It authenticates users and computers with a password-derived hash without sending the password over the wire; Microsoft describes Kerberos as the protocol of choice while NTLM remains supported [Microsoft Learn: Microsoft NTLM](https://learn.microsoft.com/en-us/windows/win32/secauthn/microsoft-ntlm). The protocol is implemented by the `msv1_0.dll` SSP and selected through [[authentication-fundamentals|SSPI]] [Microsoft Learn: SSPI Architecture](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/security-support-provider-interface-architecture).

## Where the data lives

At interactive logon the client computes and retains a one-way password hash and discards the password. For domain accounts the verifier is in Active Directory Domain Services (AD DS); for local accounts it is in the local SAM. NTLM credentials consist of domain/workgroup name, user name and hash [Microsoft Learn: Microsoft NTLM](https://learn.microsoft.com/en-us/windows/win32/secauthn/microsoft-ntlm). LSASS may hold NT and LM hashes in memory for active logon sessions [Microsoft Learn: Credentials Processes](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication). These are authentication **source data** and session state, not authorization results.

## How it works

For non-interactive authentication the documented flow is: the client sends its user name in plaintext; the server sends an 8-byte challenge; the client returns a response computed with the password hash; the server sends the user name, challenge and response to a DC for pass-through authentication over Net Logon; the DC recomputes the response from its stored hash and compares [Microsoft Learn: Microsoft NTLM — noninteractive authentication](https://learn.microsoft.com/en-us/windows/win32/secauthn/microsoft-ntlm). The consequence is architectural: the resource server must contact a DC for every new access token, unlike Kerberos where a service ticket is decrypted locally [Microsoft Learn: Kerberos authentication overview](https://learn.microsoft.com/en-us/windows-server/security/kerberos/kerberos-authentication-overview).

| Property | NTLM | Kerberos (for comparison) |
|---|---|---|
| Proof | Challenge/response from a password-derived hash | Ticket plus fresh authenticator |
| Server authentication | No — designed assuming servers are genuine | Yes, via optional AP-REP |
| DC contact per new token | Yes, pass-through validation | No, unless PAC validation is used |
| Target naming | NetBIOS/domain and account name | SPN resolved to an account key |

[Microsoft Learn: Microsoft NTLM](https://learn.microsoft.com/en-us/windows/win32/secauthn/microsoft-ntlm) [Microsoft Learn: Kerberos authentication overview](https://learn.microsoft.com/en-us/windows-server/security/kerberos/kerberos-authentication-overview)

## Relationships with other components

NTLM is mandatory for workgroup/standalone logon and for local logon on non-DCs; applications may also select it explicitly. Clients should call the Negotiate SSP rather than NTLM directly: Negotiate prefers Kerberos and falls back to NTLM when Kerberos cannot be used or when the caller supplies insufficient target information — no [[service-principal-names|SPN]], UPN or NetBIOS target name [Microsoft Learn: Microsoft Negotiate](https://learn.microsoft.com/en-us/windows/win32/secauthn/microsoft-negotiate). Kerberos cannot be used by default when the client targets an IP address unless IP-based SPNs are explicitly enabled [Microsoft Learn: Configuring Kerberos for IP Address](https://learn.microsoft.com/en-us/windows-server/security/kerberos/configuring-kerberos-over-ip). Across trusts, NTLM uses pass-through referral processing rather than Kerberos referral tickets [Microsoft Learn: How trusts work](https://learn.microsoft.com/en-us/entra/identity/domain-services/concepts-forest-trust). A successful NTLM authentication still yields identity data from which a [[security-tokens|token]] is built; access remains a separate decision on [[authentication-vs-authorization]].

## Common misconceptions

- **"NTLM is simply an older Kerberos."** It is a distinct challenge/response protocol with per-connection DC validation and no server authentication [Microsoft Learn: Microsoft NTLM](https://learn.microsoft.com/en-us/windows/win32/secauthn/microsoft-ntlm).
- **"Negotiate always uses Kerberos."** Fallback to NTLM is documented when target information is insufficient [Microsoft Learn: Microsoft Negotiate](https://learn.microsoft.com/en-us/windows/win32/secauthn/microsoft-negotiate).
- **"NTLM sends the password to the server."** The password is not sent; a hash-derived response is, while the client retains the computed hash [Microsoft Learn: Microsoft NTLM](https://learn.microsoft.com/en-us/windows/win32/secauthn/microsoft-ntlm).

## Defensive / administrative relevance

Because validation is performed by a DC for each new token, NTLM-heavy traffic changes where authentication load falls and how trust paths are exercised [Microsoft Learn: Kerberos authentication overview](https://learn.microsoft.com/en-us/windows-server/security/kerberos/kerberos-authentication-overview). **Version-dependent behavior:** the set of default SSPs varies by Windows version, and NTLM usage may be restricted by policy in specific environments; confirm the negotiated package from observed evidence rather than assuming it [Microsoft Learn: SSPI Architecture](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/security-support-provider-interface-architecture).

## Verification and investigation

Determine which package was negotiated using [[security-event-logs|authentication events]] and [[microsoft-diagnostic-tools|diagnostic tooling]], then compare with configured policy on [[security-policy|security policy]]. A target name that prevents Kerberos selection is an SPN/targeting observation, not proof of an account problem.

## Limitations — What this page does not tell you

This page covers NTLM's architecture, credential locations, validation flow and role alongside Negotiate. It does **not** specify hash algorithm internals or version-by-version message encodings, attack techniques, Kerberos architecture ([[kerberos-architecture]]), token construction ([[security-tokens]]), or authorization evaluation ([[permission-evaluation]]). No claim is made about a particular environment.

## Related concepts

- [[kerberos-architecture]] — the preferred domain protocol
- [[authentication-fundamentals]] — the LSA/SSPI substrate that selects NTLM
- [[service-principal-names]] — target names needed for Kerberos selection
- [[security-tokens]] — what is built after authentication succeeds
- [[authentication-vs-authorization]] — why authentication is not an access grant
