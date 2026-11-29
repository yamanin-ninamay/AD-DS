---
title: "Authentication Fundamentals"
section: auth
slug: authentication-fundamentals
aliases: ["Authentication", "AuthN"]
summary: "Authentication in AD DS is the LSA/SSPI-driven process of proving a claimed identity and establishing the SIDs that later feed authorization; it is not the decision to grant access."
related:
  - authentication-vs-authorization
  - kerberos-architecture
  - ntlm
  - ldap-authentication
  - security-tokens
  - windows-security-architecture
  - ad-dns-and-dc-locator
refs:
  - title: "Windows Authentication Concepts"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/windows-authentication-concepts"
    section: "Authentication and authorization; credentials; delegated authentication; protocol transition"
    date: "2025-09-22"
  - title: "Credentials Processes in Windows Authentication"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication"
    section: "Credential input; component table; Local Security Authority; cached credentials; services"
    date: "2026-02-16"
  - title: "Security Support Provider Interface Architecture"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/security-support-provider-interface-architecture"
    section: "SSPI overview; default SSPs; Negotiate SSP"
    date: "2026-02-16"
  - title: "Key Distribution Center — Win32 apps"
    author: "Microsoft (Win32 docs)"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthn/key-distribution-center"
    section: "KDC services; krbtgt account; trust keys; LSA hosting"
    date: "2025-04-15"
  - title: "Using Security Packages — Win32 apps"
    author: "Microsoft (Win32 docs)"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthn/using-security-packages"
    section: "Overview; LSA-only access to the ticket cache"
    date: "2025-03-12"
---

## Overview

Authentication is the process of proving that a claimed identity is genuine. In Active Directory Domain Services (AD DS) it is not one component but a chain: `Winlogon.exe` collects interactive credentials, the Local Security Authority (LSA) validates them, Security Support Provider Interface (SSPI) providers implement the protocol, and for domain accounts a domain controller (DC) supplies the verifier or issues a ticket [Microsoft Learn: Credentials Processes in Windows Authentication](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication) [Microsoft Learn: SSPI Architecture](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/security-support-provider-interface-architecture). The outcome is an authenticated identity with SIDs, not a grant of access. The canonical separation of the two decisions is documented on [[authentication-vs-authorization]].

## Why this exists

Applications need an authenticated connection without embedding protocol logic, and Windows needs one logon to serve many services. SSPI is the Windows implementation of GSS-API: an application calls `InitializeSecurityContext` and the server calls `AcceptSecurityContext` until the exchange succeeds or fails, after which the server-side LSA builds a token [Microsoft Learn: SSPI Architecture](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/security-support-provider-interface-architecture) [Microsoft Learn: Credentials Processes](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication). Applications can therefore use [[kerberos-architecture|Kerberos]] or [[ntlm|NTLM]] through Negotiate.

## Technical definition

Three credential paths matter. **Interactive logon** passes collected credentials through `secur32.dll` to `lsasrv.dll` and an authentication package; **application/service logon** uses the SSPI context calls above; **service logon** is initiated by the service controller with the account configured for that service [Microsoft Learn: Credentials Processes](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication). On a DC the Key Distribution Center (KDC) starts inside the LSA process and cannot be stopped; the KDC shares keys with principals in its realm and issues time-limited tickets [Microsoft Learn: Key Distribution Center](https://learn.microsoft.com/en-us/windows/win32/secauthn/key-distribution-center). Clients locate that KDC/DC through the SRV records registered in AD-integrated DNS by Net Logon ([[ad-dns-and-dc-locator]]).

## Architecture / where the information resides

The stores differ, so changing one does not change the other; these are **source data** or **observed** session state, not authorization results.

| Location | Authentication datum | Source |
|---|---|---|
| AD DS database (`NTDS.dit`) on DCs | Account password-derived keys/verifiers, service keys, the `krbtgt` key, inter-realm keys from trust accounts | [Microsoft Learn: Key Distribution Center](https://learn.microsoft.com/en-us/windows/win32/secauthn/key-distribution-center) |
| Local SAM | Verifiers for local accounts | [Microsoft Learn: Credentials Processes](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication) |
| `HKLM\SECURITY` | Local security policy, cached logon material, LSA secrets | [Microsoft Learn: Credentials Processes](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication) |
| LSA memory and ticket cache | TGTs, service tickets, session keys, NT/LM hashes for active logon sessions | [Microsoft Learn: Credentials Processes](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication); [Microsoft Learn: Using Security Packages](https://learn.microsoft.com/en-us/windows/win32/secauthn/using-security-packages) |

No process other than LSA may access session keys and tickets in the LSA ticket cache [Microsoft Learn: Using Security Packages](https://learn.microsoft.com/en-us/windows/win32/secauthn/using-security-packages). Offline/cached logon uses the cached verifier, which a later cloud password change does not update [Microsoft Learn: Windows Authentication Concepts](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/windows-authentication-concepts).

## Relevant components

`kerberos.dll` and `msv1_0.dll` are the Kerberos and NTLM SSPs; `netlogon.dll` maintains the secure channel to a DC; `samsrv.dll` holds local accounts; `lsasrv.dll` enforces policy and hosts Negotiate selection [Microsoft Learn: Credentials Processes](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication). These components run in or alongside [[lsass|LSASS]], which constructs the [[security-tokens|security token]] consumed later by [[windows-security-architecture|Windows security architecture]].

## How it works

For a domain logon, Winlogon/SSPI paths reach a DC: Kerberos uses the AS exchange, NTLM uses pass-through validation via Net Logon. The returned identity and group SIDs feed token creation, and the token is attached to the user's processes, establishing a [[logon-sessions|logon session]] [Microsoft Learn: Credentials Processes](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication). Subsequently the client reuses tickets from the cache until expiry rather than re-presenting its password [Microsoft Learn: Windows Authentication Concepts](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/windows-authentication-concepts). Service logon uses the account configured for the service, as described above.

## Relationships with other components

[[identity-resolution|Identity resolution]] maps a presented name ([[users|UPN]], `sAMAccountName`, SPN, SID or GUID) to an account object; [[security-principals|security principals]] are what authentication establishes; [[service-accounts|service accounts]] supply service contexts; [[ldap-authentication|LDAP binds]] and [[trust-relationships|trusts]] are consumers of the same substrate. Authentication produces the inputs that [[permission-evaluation|permission evaluation]] later uses.

## Common misconceptions

- **"Authentication grants access."** It proves identity; access is a separate decision on [[authentication-vs-authorization]] [Microsoft Learn: Windows Authentication Concepts](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/windows-authentication-concepts).
- **"The KDC is a separate server."** It is a domain service co-located with AD on every DC [Microsoft Learn: Key Distribution Center](https://learn.microsoft.com/en-us/windows/win32/secauthn/key-distribution-center).
- **"Negotiate is always Kerberos."** It prefers Kerberos but can fall back to NTLM when the caller supplies insufficient target information [Microsoft Learn: SSPI Architecture](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/security-support-provider-interface-architecture).

## Defensive / administrative relevance

Authentication evidence is protocol- and session-specific: an observed provider choice, a cached verifier and a configured policy are different layers. **Version-dependent behavior:** the default set of SSPs varies by Windows version (for example NegoExts and PKU2U are not present everywhere), so the installed provider set must be checked rather than assumed [Microsoft Learn: SSPI Architecture](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/security-support-provider-interface-architecture).

## Verification and investigation

Correlate configured logon policy with observed authentication events in [[security-event-logs|security event logs]] and with token contents reported by [[microsoft-diagnostic-tools|diagnostic tooling]]. [[credential-architecture|Credential architecture]] explains which secrets may reside in LSASS for an active session.

## Limitations — What this page does not tell you

This page establishes the Windows authentication substrate and credential locations. It does **not** specify Kerberos message and key-exchange detail ([[kerberos-architecture]]), ticket fields or PAC structure ([[kerberos-tickets]]), authorization evaluation ([[permission-evaluation]]), or vendor-specific credential providers. It contains no attack procedures and cannot describe the state of a particular environment.

## Related concepts

- [[authentication-vs-authorization]] — the canonical distinction between proving identity and deciding access
- [[kerberos-architecture]] — the ticket-based protocol used in domains
- [[ntlm]] — the challenge/response fallback protocol
- [[security-tokens]] — the authorization structure built after authentication
- [[windows-security-architecture]] — the subsystem that consumes authentication results
- [[ldap-authentication]] — authentication expressed as an LDAP bind
