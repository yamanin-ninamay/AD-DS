---
title: "Where Permissions Exist"
section: eval
slug: where-permissions-exist
aliases: ["Permission Locations"]
summary: "An atlas of permission data: each right, descriptor and security context has a physical home, an owning component that evaluates it, an evidence tool that reveals it, and a limit on what that tool can prove."
evidence: configured
related:
  - where-ad-permissions-exist
  - where-windows-security-settings-exist
  - security-descriptors
  - permission-evaluation
  - effective-permissions
  - user-rights
  - source-vs-result
refs:
  - title: "Security Descriptors"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/security-descriptors"
    section: "Contents of a security descriptor"
    date: "2025-07-08"
  - title: "APIs for Working with Security Descriptors"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/ad/apis-for-working-with-security-descriptors"
    section: "nTSecurityDescriptor; ADSI and raw SECURITY_DESCRIPTOR access"
    date: "2018-05-31"
  - title: "How Access Control Works in Active Directory Domain Services"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/ad/how-access-control-works-in-active-directory-domain-services"
    section: "Security model outline; ADSI interface table"
    date: "2018-05-31"
  - title: "Service Security and Access Rights"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/services/service-security-and-access-rights"
    section: "Access rights for the SCM and for a service"
    date: "2018-05-31"
  - title: "How to evaluate effective permissions for resources on remote computers"
    author: "Microsoft Support"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/windows-security/access-checks-windows-apis-return-incorrect-results"
    section: "Authz S4U problem; resource-server-aware evaluation"
    date: "2026-02-12"
---

## Overview

"Permissions" are not one datum in one place. Active Directory Domain Services (AD DS) reuses the Windows access-control model across directory objects, files, registry keys and services: a SID in an access token is matched against ACEs in a [[security-descriptors|security descriptor]] by an access check [Microsoft Learn: How Access Control Works in Active Directory Domain Services](https://learn.microsoft.com/en-us/windows/win32/ad/how-access-control-works-in-active-directory-domain-services). This page maps storage, evaluator and evidence tool for each datum. [[source-vs-result]] defines the evidence layers.

## Why this exists

ACEs, group membership and privileges live in different stores, and the decision is computed against a particular token. A GUI view usually shows a stored value without saying which layer it represents.

## Where each datum lives

| Datum | Physical location | Owning component / evaluator | Evidence tool |
|---|---|---|---|
| Directory object DACL and SACL | `nTSecurityDescriptor` on each AD object, stored in NTDS.dit and read by LDAP | Domain controller directory service | ADSI Edit, `dsacls`, `Get-Acl`, ADUC [Microsoft Learn: APIs for Working with Security Descriptors](https://learn.microsoft.com/en-us/windows/win32/ad/apis-for-working-with-security-descriptors) |
| Extended rights and property sets | `controlAccessRight` objects in `CN=Extended-Rights,CN=Configuration` | GUIDs resolved during object-specific ACE evaluation | LDAP, ADSI Edit [Microsoft Learn: Control Access Rights](https://learn.microsoft.com/en-us/windows/win32/ad/control-access-rights) |
| Delegated scope | Inheritable ACEs on the OU container descriptor | DC evaluates inherited ACEs on descendants | Delegation wizard, `dsacls` |
| Protected-object template | `CN=AdminSDHolder,CN=System,<domain>`; SDProp on the PDC emulator | Periodic reset of protected principals | ADSI Edit, `adminCount` [Microsoft Learn: Appendix C](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/appendix-c--protected-accounts-and-groups-in-active-directory) |
| File and folder rights | Descriptor on the NTFS object | Local file-system resource manager | Explorer Security, `Get-Acl` [Microsoft Learn: File Security and Access Rights](https://learn.microsoft.com/en-us/windows/win32/fileio/file-security-and-access-rights) |
| Registry key rights | Descriptor held with the key | Registry resource manager | Registry Editor, `Get-Acl` [Microsoft Learn: Registry Key Security](https://learn.microsoft.com/en-us/windows/win32/sysinfo/registry-key-security-and-access-rights) |
| Service and SCM rights | Descriptors in the Service Control Manager database | SCM at `OpenSCManager` / `OpenService` | `QueryServiceObjectSecurity` [Microsoft Learn: Service Security and Access Rights](https://learn.microsoft.com/en-us/windows/win32/services/service-security-and-access-rights) |
| Logon rights and privileges | LSA policy database, exposed through `HKLM\SECURITY`; GPO values arrive in `.inf` files | LSA builds the token; SRM checks privileges | `whoami /priv`, `secedit /export /areas USER_RIGHTS` [Microsoft Learn: Privileges](https://learn.microsoft.com/en-us/windows/win32/secauthz/privileges) |
| Group SIDs | `objectSid`, `member`, `memberOf`, `sIDHistory` in AD; local groups in SAM | LSA resolves them at token construction | `whoami /groups`, directory queries [Microsoft Learn: Security Identifiers](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-identifiers) |
| Live security context | Kernel token objects for processes and threads | Security Reference Monitor during access checks | `whoami /all` [Microsoft Learn: Access Tokens](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-tokens) |

## Storage -> application -> evaluation -> evidence

The [[permission-evaluation|access check]] walks the DACL until all requested rights are allowed, a matching deny is reached, or the ACEs run out; a NULL DACL and an empty DACL produce opposite results [Microsoft Learn: How AccessCheck Works](https://learn.microsoft.com/en-us/windows/win32/secauthz/how-dacls-control-access-to-an-object). [[effective-permissions|Effective access]] is therefore a **calculated** fact for one token, object and right, not a stored property. The built-in Effective Access view can still be wrong when run remotely: Authz may use a token relative to the administrative station and omit resource-domain local groups [Microsoft Support: How to evaluate effective permissions](https://learn.microsoft.com/en-us/troubleshoot/windows-server/windows-security/access-checks-windows-apis-return-incorrect-results).

**Figure: Permission data, evaluation and evidence.**

Stored descriptors and identity data reach two distinct evaluators before tools report a result.

```mermaid
flowchart TD
  A["AD object nTSecurityDescriptor"] --> B["DC access check"]
  C["File registry service descriptors"] --> D["Local resource manager"]
  E["AD SIDs groups and sIDHistory"] --> F["LSA token at logon"]
  F --> B
  F --> D
  B --> G["Effective access to AD object"]
  D --> H["Effective access to local resource"]
  G --> I["ADUC Effective Permissions dsacls"]
  H --> J["Get-Acl whoami /all"]
  I --> K["Context and timing limits"]
  J --> K
```

The evaluators differ: a domain controller handles AD object ACLs, while local resource managers enforce file, registry and service ACLs on the hosting machine. Privileges are computer-scoped [Microsoft Learn: Privileges](https://learn.microsoft.com/en-us/windows/win32/secauthz/privileges).

**Sources:** [How Access Control Works in AD DS](https://learn.microsoft.com/en-us/windows/win32/ad/how-access-control-works-in-active-directory-domain-services), [APIs for Working with Security Descriptors](https://learn.microsoft.com/en-us/windows/win32/ad/apis-for-working-with-security-descriptors), [Privileges](https://learn.microsoft.com/en-us/windows/win32/secauthz/privileges), [How to evaluate effective permissions for resources on remote computers](https://learn.microsoft.com/en-us/troubleshoot/windows-server/windows-security/access-checks-windows-apis-return-incorrect-results).

## Misconceptions

- A DACL ACE, an LSA privilege and an AD group membership are different data with different evaluators.
- Directory membership is not token membership: tokens are fixed at logon [Microsoft Learn: Access Tokens](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-tokens).

## Verification

Read the descriptor, inspect the token, then evaluate the requested right in the correct domain context. [[acl-auditing]] and [[evidence-source-map]] give the method; [[what-bh-does-not-represent]] explains why a collected graph is not a substitute.

## Limitations — What this page does not tell you

This is a location map, not a per-object answer. It does not enumerate all securable object classes or access-mask bits, document conditional ACE evaluation, compute anyone's access, or cover Entra ID, MDM or application-level authorization. Inheritance and remote-evaluation behavior are version-dependent; local inspection on a named host or domain controller is required.

## Related concepts

[[where-ad-permissions-exist]], [[where-windows-security-settings-exist]], [[where-windows-configuration-exists]], [[security-descriptors]], [[dacl]], [[ace]], [[permission-evaluation]], [[effective-permissions]], [[user-rights]], [[ad-acls]], [[file-folder-acls]], [[registry-acls]], [[service-acls]], [[source-vs-result]]
