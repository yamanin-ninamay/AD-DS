---
title: "Authentication versus Authorization"
section: auth
slug: authentication-vs-authorization
aliases: ["AuthN vs AuthZ", "Authentication vs Authorization"]
summary: "Canonical distinction: authentication proves which identity is present; authorization decides what that identity may do, using a token and a security descriptor in a separate evaluation."
related:
  - authentication-fundamentals
  - security-tokens
  - permission-evaluation
  - kerberos-tickets
  - effective-permissions
  - security-principals
refs:
  - title: "RFC 4120: The Kerberos Network Authentication Service (V5)"
    author: "Neuman, Yu, Hartman, Raeburn (IETF RFC Editor)"
    url: "https://www.rfc-editor.org/rfc/rfc4120.html"
    section: "§1.1, §1.4 Authorization, §1.7 Glossary"
    date: "2005-07"
  - title: "Windows Authentication Concepts"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/windows-authentication-concepts"
    section: "Authentication and authorization: A travel analogy; delegated authentication"
    date: "2025-09-22"
  - title: "[MS-PAC]: Introduction"
    author: "Microsoft Open Specifications"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/c38cc307-f3e6-4ed4-8c81-dc550d96223c"
    section: "§1 Introduction"
    date: "2024-04-23"
  - title: "Credentials Processes in Windows Authentication"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication"
    section: "Credential input for application and service logon; Local Security Authority"
    date: "2026-02-16"
  - title: "[MS-PAC]: KERB_VALIDATION_INFO"
    author: "Microsoft Open Specifications"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/69e86ccc-85e3-41b9-b514-7d969cd0ed73"
    section: "§2.5 Structure fields"
    date: "2024-04-23"
  - title: "Key Distribution Center — Win32 apps"
    author: "Microsoft (Win32 docs)"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthn/key-distribution-center"
    section: "KDC hosting; krbtgt; trust keys"
    date: "2025-04-15"
---

## Overview

Authentication answers *who is presenting credentials*; authorization answers *what that identity may do*. RFC 4120 states the separation directly: "Kerberos does not, by itself, provide authorization," and possession of a service ticket authenticates a client to a service but does not authorize use of the service without a separate procedure [IETF: RFC 4120 §1.4](https://www.rfc-editor.org/rfc/rfc4120.html). Microsoft uses a passport/visa analogy: a valid passport establishes identity but does not itself grant entry [Microsoft Learn: Windows Authentication Concepts](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/windows-authentication-concepts). This page is the canonical home of that distinction across the knowledge base.

## Why this exists

The two decisions are often carried in one network exchange, which makes them easy to conflate. In Active Directory Domain Services (AD DS) a Kerberos service ticket contains Microsoft's authorization payload — the Privilege Attribute Certificate (PAC) — alongside the identity assertion, yet the ticket is still not an access grant: the service consumes the payload to construct a token, and the resource performs a separate access check [Microsoft OpenSpecs: MS-PAC Introduction](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/c38cc307-f3e6-4ed4-8c81-dc550d96223c) [Microsoft Learn: Credentials Processes in Windows Authentication](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication). Treating "authenticated" as "authorized" produces wrong conclusions about service tickets, group membership and trust boundaries.

## Technical definition

| Question | Authentication | Authorization |
|---|---|---|
| Decision | Is the claimed identity genuine? | May this security context perform this operation on this object? |
| Principal representation | Name -> account -> SID, plus group SIDs | SIDs in [[security-tokens]], privileges, integrity level, compared with ACEs |
| Produced by | LSA and an authentication package / KDC | Resource-side LSA and security subsystem via [[permission-evaluation]] |
| Result type | An authenticated identity (plus group SIDs) | An **effective** allow or deny for a specific object and access mask |

Windows keeps these decisions separable even when a single protocol exchange carries both identity and group data [Microsoft Learn: Windows Authentication Concepts](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/windows-authentication-concepts). Authentication material is typically **source data** (stored verifiers/keys) or transient session evidence; the authorization result is a **calculated** outcome for one token, one object and one requested access.

## Architecture / where the information resides

The two decisions draw on different stores, which is why changing one does not change the other.

| Decision | Where the data lives |
|---|---|
| Authentication | Password-derived verifiers in AD DS or the local SAM; the `krbtgt` account key; inter-realm keys derived from trust-account passwords; tickets and session keys in the LSA cache [Microsoft Learn: Key Distribution Center](https://learn.microsoft.com/en-us/windows/win32/secauthn/key-distribution-center) |
| Authorization | Group membership and SIDs in AD and in the PAC (`GroupIds`, `ExtraSids`, `PrimaryGroupId`); privileges and SIDs in the access token; DACLs/ACEs on the resource object [Microsoft OpenSpecs: MS-PAC KERB_VALIDATION_INFO](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/69e86ccc-85e3-41b9-b514-7d969cd0ed73) |

**Figure: Authentication establishes identity; authorization evaluates it against a resource.**

```mermaid
flowchart TD
  N["Presented name: UPN, sAMAccountName, SPN"] --> R["Identity resolution -> account SID"]
  R --> P["Proof: AS exchange or NTLM pass-through"]
  P --> I["Authenticated identity: SID + group SIDs"]
  I --> PAC["PAC carried in ticket (AD DS extension)"]
  I --> T["Access token built by LSA on resource"]
  PAC --> T
  ACL["Resource security descriptor / DACL (configured)"] --> E["Access check"]
  T --> E
  E --> D["Effective allow / deny (calculated)"]
  TR["Trust TDO / SID filtering at boundary"] --> PAC
```

The upper path is authentication: a presented name is resolved to an account and proved, yielding an identity. The lower path is authorization: the resource-side LSA builds a token from the identity data (including the PAC's group SIDs), and an access check compares that token with the object's configured DACL to calculate an effective result. The boundary node is a trust-side filter on the identity data *before* it reaches the token; it is not an object permission. See [[identity-resolution]], [[delegation]] and [[sid-filtering-and-trust-hardening]].

**Sources:** [IETF: RFC 4120 §1.4](https://www.rfc-editor.org/rfc/rfc4120.html); [Microsoft OpenSpecs: MS-PAC Introduction](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/c38cc307-f3e6-4ed4-8c81-dc550d96223c); [Microsoft OpenSpecs: MS-PAC KERB_VALIDATION_INFO](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/69e86ccc-85e3-41b9-b514-7d969cd0ed73); [Microsoft Learn: Credentials Processes](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication).

## Relevant components

The [[lsass|LSA]] authenticates and constructs tokens; [[kerberos-architecture|Kerberos]] supplies the ticket-based identity assertion; [[kerberos-tickets|the PAC]] carries authorization data inside the ticket; [[security-tokens|the access token]] is the authorization input; and the resource's DACL contains the configured access rules. Trusts transport identities between domains and [[sid-filtering-and-trust-hardening|SID filtering]] constrains which authorization SIDs survive the boundary.

## How it works

A credential is presented, an authentication package proves it (Kerberos AS, or NTLM pass-through to a DC), and identity plus group SIDs are returned [Microsoft Learn: Credentials Processes](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication). The resource-side LSA builds an access token from that information. When a principal requests access to a securable object, the security subsystem compares the token against the object's security descriptor and access mask; the outcome is an effective allow or deny, not a property of the ticket. The PAC exists specifically because RFC Kerberos defines no authorization semantics [Microsoft OpenSpecs: MS-PAC Introduction](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/c38cc307-f3e6-4ed4-8c81-dc550d96223c).

## Relationships with other components

Kerberos provides the identity assertion; Microsoft's PAC extension supplies the authorization payload [Microsoft OpenSpecs: MS-PAC Introduction](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/c38cc307-f3e6-4ed4-8c81-dc550d96223c). The name used at logon is not the identity used in an access check: the SID is the stable authorization identity, while UPN and `sAMAccountName` are naming attributes. Group membership in AD is source data; [[group-membership-resolution|group expansion]] and token construction turn it into authorization input. [[authentication-fundamentals]] covers the substrate; [[effective-permissions]] covers the calculated result.

## Concrete example

A client requests a service ticket for a registered SPN; the KDC encrypts that ticket with the service account's key. The service decrypts it locally, reads the client identity and PAC group SIDs, and its LSA builds a token. Whether the client can read a particular file or modify a directory object is then decided by that token and the target's DACL — a different store and a different algorithm from ticket issuance [Microsoft OpenSpecs: MS-PAC Introduction](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/c38cc307-f3e6-4ed4-8c81-dc550d96223c) [Microsoft Learn: Credentials Processes](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication).

## Common misconceptions

- **"A service ticket grants access."** It proves identity; the service/DC still performs an authorization step [IETF: RFC 4120 §1.4](https://www.rfc-editor.org/rfc/rfc4120.html).
- **"The PAC is standard Kerberos authorization."** It is a Microsoft AuthorizationData extension; RFC 4120 defines no authorization semantics [Microsoft OpenSpecs: MS-PAC Introduction](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/c38cc307-f3e6-4ed4-8c81-dc550d96223c).
- **"Group membership equals permission."** Membership is source data; a permission is the effective result of [[permission-evaluation]].
- **"Authentication failure means an ACL is wrong."** An authentication failure occurs before the access check; investigate verifiers, tickets and provider selection first.
- **"The UPN identifies the principal in an ACL."** ACEs contain SIDs, not logon names [Microsoft OpenSpecs: MS-PAC KERB_VALIDATION_INFO](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/69e86ccc-85e3-41b9-b514-7d969cd0ed73).

## Defensive / administrative relevance

The two decisions have separate change surfaces: credential keys and authentication policy versus group membership, privileges and ACLs. An audit must cover both, and must identify which layer produced a given observation. **Version-dependent behavior:** PAC signature validation enforcement has tightened across Windows versions; exact current enforcement defaults were not verified from an official source here and should be checked against the target build rather than assumed. At trust boundaries, SID filtering acts on the authorization payload, not on the password verifier [Microsoft OpenSpecs: MS-PAC SID Filtering](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/55fc19f2-55ba-4251-8a6a-103dd7c66280).

## Verification and investigation

Inspect **configured** group membership and ACLs with [[adsi-edit|directory tooling]], observe the authenticated context in [[security-event-logs|event logs]] and with [[microsoft-diagnostic-tools|diagnostic tooling]], then compare with the **effective** result on [[effective-permissions]]. A conclusion from one layer does not establish the other.

## Limitations — What this page does not tell you

This page defines the boundary between two decisions. It does **not** give Kerberos message sequences or key encryption details ([[kerberos-architecture]]), PAC field encodings or ticket lifetimes ([[kerberos-tickets]]), token construction detail ([[windows-security-architecture]]), or the DACL evaluation algorithm ([[permission-evaluation|permission evaluation]]). It makes no claim about any specific environment and includes no attack procedures.

## Related concepts

- [[authentication-fundamentals]] — how Windows proves identity
- [[security-tokens]] — the token that carries authorization inputs
- [[permission-evaluation]] — the access-check algorithm
- [[kerberos-tickets]] — the PAC inside the ticket
- [[effective-permissions]] — the calculated result of authorization
- [[security-principals]] — the identities on both sides of the distinction
