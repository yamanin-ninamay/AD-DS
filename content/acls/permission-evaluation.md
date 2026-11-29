---
title: "Permission Evaluation"
section: acls
slug: permission-evaluation
aliases: ["Access Check", "Access Check Algorithm"]
summary: "The canonical access-check page: a token, a security descriptor and requested rights are combined to produce an allow or deny decision."
evidence: calculated
related:
  - security-descriptors
  - dacl
  - effective-permissions
  - ownership
  - inheritance
refs:
  - title: "MS-DTYP 2.5.3.2 Access Check Algorithm Pseudocode"
    author: "Microsoft Open Specifications"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/4f1bbcbb-814a-4c70-a11e-2a5b8779a6f9"
    section: "On entrance; EvaluateTokenAgainstDescriptor; NULL/empty DACL; CAP"
    date: "2024-10-30"
  - title: "How AccessCheck Works"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/how-dacls-control-access-to-an-object"
    section: "DACLs; sequential evaluation; stop conditions"
    date: "2025-03-12"
  - title: "Order of ACEs in a DACL"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/order-of-aces-in-a-dacl"
    section: "Preferred order; API append behavior"
    date: "2025-03-12"
  - title: "Null DACLs and Empty DACLs"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/null-dacls-and-empty-dacls"
    section: "Full text"
    date: "2025-03-12"
  - title: "Interaction Between Threads and Securable Objects"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/interaction-between-threads-and-securable-objects"
    section: "Access check; accumulation of rights"
    date: "2025-03-12"
  - title: "Mandatory Integrity Control"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/mandatory-integrity-control"
    section: "Integrity labels; mandatory policy; evaluated before DACL"
    date: "2025-07-10"
  - title: "Appendix C — Protected Accounts and Groups in Active Directory"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/appendix-c--protected-accounts-and-groups-in-active-directory"
    section: "AdminSDHolder; SDProp; protected objects"
    date: "2025-09-23"
  - title: "Security Descriptors"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/security-descriptors"
    section: "Components; control flags"
    date: "2025-07-10"
---

## Overview

Permission evaluation is the access-check algorithm that turns three inputs — a subject's token, an object's security descriptor, and a requested access mask — into an allow or deny decision. It is the canonical page for that mechanism; [[effective-permissions]] covers the separate task of determining what a specific principal can do by gathering those inputs correctly. A securable object is anything with a [[security-descriptors|security descriptor]], including AD DS objects, files, registry keys, and services [Microsoft Learn: Access Control Model](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-control-model). AD DS does not use a separate authorization engine: the directory service evaluates the descriptor stored in `nTSecurityDescriptor` with the same Windows model [Microsoft Learn: How Access Control Works in AD DS](https://learn.microsoft.com/en-us/windows/win32/ad/how-access-control-works-in-active-directory-domain-services).

## Why this exists

An ACL is a declarative list; it does not decide anything by itself. The system must decide which ACEs apply, in what order, to which rights, under which token attributes and policy layers. Misreading that step produces the most persistent permission errors: assuming a matching deny always wins, treating an empty DACL as a NULL DACL, or concluding that group membership in AD DS proves access. The algorithm is specified in detail in the MS-DTYP pseudocode [Microsoft Learn: MS-DTYP Access Check Algorithm Pseudocode](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/4f1bbcbb-814a-4c70-a11e-2a5b8779a6f9).

## The three inputs

**Token.** By default the process's primary token is used; a thread that is impersonating uses its impersonation token [Microsoft Learn: How AccessCheck Works](https://learn.microsoft.com/en-us/windows/win32/secauthz/how-dacls-control-access-to-an-object). The token supplies the user SID, group SIDs, logon SID, SID history, privileges, owner SID, primary group SID, integrity SID, and optional restricting SIDs [Microsoft Learn: Access Tokens](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-tokens). Each SID carries attributes: `SE_GROUP_ENABLED` SIDs are usable for allow and deny, `SE_GROUP_USE_FOR_DENY_ONLY` SIDs only for deny, and disabled SIDs are ignored [Microsoft Learn: SID Attributes in an Access Token](https://learn.microsoft.com/en-us/windows/win32/secauthz/sid-attributes-in-an-access-token). A restricted token causes two checks — one with enabled SIDs, one with restricting SIDs — and both must pass [Microsoft Learn: Restricted Tokens](https://learn.microsoft.com/en-us/windows/win32/secauthz/restricted-tokens).

**Security descriptor.** It carries owner, primary group, DACL, SACL, and control flags such as `SE_DACL_PRESENT`, `SE_DACL_PROTECTED`, and the auto-inherit bits [Microsoft Learn: Security Descriptors](https://learn.microsoft.com/en-us/windows/win32/secauthz/security-descriptors); [Microsoft Learn: SECURITY_DESCRIPTOR_CONTROL](https://learn.microsoft.com/en-us/windows/win32/secauthz/security-descriptor-control). For AD DS objects the descriptor is the `nTSecurityDescriptor` attribute; for other resource types it is held by the local resource manager.

**Requested rights.** `AccessCheck` receives an access mask and, for AD DS property and extended-right operations, an object-type list and `PrincipalSelfSubstitute` [Microsoft Learn: MS-DTYP Access Check Algorithm Pseudocode](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/4f1bbcbb-814a-4c70-a11e-2a5b8779a6f9). Generic rights are mapped to object-specific rights; AD DS never stores generic bits [Microsoft Learn: MS-ADTS Access Rights](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/990fb975-ab31-4bc1-8b75-5da132cd4584). The decision is therefore relative to a specific operation, not to a general notion of "permission level".

## How the check proceeds

1. **Entrance short-circuits.** `ACCESS_SYSTEM_SECURITY` is granted only with `SeSecurityPrivilege`; `WRITE_OWNER` can be satisfied with `SeTakeOwnershipPrivilege`. The owner is implicitly granted `READ_CONTROL` and `WRITE_DAC` unless the DACL contains ACEs from the owner — the Owner Rights SID `S-1-3-4` is the documented way to limit that [Microsoft Learn: MS-DTYP Access Check Algorithm Pseudocode](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/4f1bbcbb-814a-4c70-a11e-2a5b8779a6f9); [Microsoft Learn: Special Identity Groups](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-special-identities-groups).
2. **Mandatory Integrity Control.** The token's integrity SID and the object's mandatory label in the SACL are compared *before* the DACL. A lower-integrity subject cannot write up even if a DACL allow exists [Microsoft Learn: Mandatory Integrity Control](https://learn.microsoft.com/en-us/windows/win32/secauthz/mandatory-integrity-control). An object without a label is treated as Medium.
3. **DACL state.** With a NULL or absent DACL (`SE_DACL_PRESENT` unset, or set with a NULL DACL), all access is granted. With an empty present DACL, all access is denied except the owner's implicit rights. These opposite outcomes are a classic audit trap [Microsoft Learn: Null DACLs and Empty DACLs](https://learn.microsoft.com/en-us/windows/win32/secauthz/null-dacls-and-empty-dacls).
4. **Sequential ACE walk.** The system compares each ACE's trustee with token SIDs. Rights from multiple applicable ACEs accumulate: a group ACE granting read plus a user ACE granting write yields read and write [Microsoft Learn: Interaction Between Threads and Securable Objects](https://learn.microsoft.com/en-us/windows/win32/secauthz/interaction-between-threads-and-securable-objects). The walk stops when a matching deny covers any requested right (deny the request), or when allow ACEs have satisfied all requested rights (grant), or when ACEs are exhausted with some right unmet (implicit deny) [Microsoft Learn: How AccessCheck Works](https://learn.microsoft.com/en-us/windows/win32/secauthz/how-dacls-control-access-to-an-object).
5. **Object types and policy.** Object-specific ACEs operate on an object-type tree; AD DS has its own checking rules for property and extended-right ACEs. After the descriptor check, an applicable Central Access Policy from the SACL may intersect granted rights with its effective DACL [Microsoft Learn: MS-DTYP Access Check Algorithm Pseudocode](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/4f1bbcbb-814a-4c70-a11e-2a5b8779a6f9).

**Figure: Access-check pipeline.**
```mermaid
flowchart TD
  A["Subject: process or thread"] --> B["Token: SIDs, privileges, integrity"]
  R["Requested access mask"] --> C["AccessCheck"]
  S["Descriptor: owner, DACL, SACL"] --> C
  B --> C
  C --> M{"Mandatory label check"}
  M -->|"blocked"| X["Deny"]
  M -->|"pass"| O{"DACL state"}
  O -->|"NULL"| Y["Grant all"]
  O -->|"empty"| Z["Deny but owner rights"]
  O -->|"present"| W["Walk ACEs in order"]
  W --> G["Grant or implicit deny"]
```
The diagram shows that the decision is not a scan for "any matching ACE": short-circuits, the mandatory layer, DACL state, and early termination all shape the result. **Sources:** [Microsoft Learn: MS-DTYP Access Check Algorithm Pseudocode](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/4f1bbcbb-814a-4c70-a11e-2a5b8779a6f9), [Microsoft Learn: How AccessCheck Works](https://learn.microsoft.com/en-us/windows/win32/secauthz/how-dacls-control-access-to-an-object), [Microsoft Learn: Mandatory Integrity Control](https://learn.microsoft.com/en-us/windows/win32/secauthz/mandatory-integrity-control).

## Ordering, inheritance and deny precedence

The preferred order is: explicit ACEs before inherited ACEs; within explicit ACEs, deny before allow; inherited ACEs in inheritance order (parent, then grandparent); within each inherited generation, deny before allow [Microsoft Learn: Order of ACEs in a DACL](https://learn.microsoft.com/en-us/windows/win32/secauthz/order-of-aces-in-a-dacl). Appending ACEs with the low-level add functions does not enforce this order — the caller must impose it. "Deny overrides allow" is therefore a practical consequence of early termination plus canonical ordering, not an independent rule: an allow that has already satisfied the whole request can terminate evaluation before a later deny is examined. [[inheritance]] determines which inherited ACEs are present and whether they are effective or inherit-only; a protected descriptor blocks them.

## Ownership and protected objects in AD DS

On AD DS objects, [[ownership]] supplies implicit `READ_CONTROL` and `WRITE_DAC` at the entrance to the check. Delegated ACEs on an OU reach child objects only through inheritance; on protected principals, SDProp runs on the PDC emulator (default interval 60 minutes) and resets ACLs from the AdminSDHolder template, with inheritance disabled on those objects [Microsoft Learn: Appendix C — Protected Accounts and Groups](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/appendix-c--protected-accounts-and-groups-in-active-directory). The descriptor actually evaluated on such a principal can therefore differ from the one the OU configuration suggests — an important reason to read the object's own descriptor.

## Concrete example

A token holds group SID G and has all groups enabled. The object DACL, in order, is: explicit deny to G of `WRITE_PROPERTY`; explicit allow to G of `READ_PROPERTY`; inherited allow to the user SID of `READ_PROPERTY`. A request for `READ_PROPERTY` is granted by the second ACE and stops. A request for `READ_PROPERTY|WRITE_PROPERTY` reaches the first ACE and is denied in full. Reordering the allow before the deny changes the outcome for the combined request — illustrating why order, not just ACE content, matters.

## Common misconceptions and verification

- **"Windows always examines every ACE and any deny wins."** Evaluation stops early; see above [Microsoft Learn: How AccessCheck Works](https://learn.microsoft.com/en-us/windows/win32/secauthz/how-dacls-control-access-to-an-object).
- **"No ACEs means no access."** True only for an empty DACL; a NULL DACL grants all [Microsoft Learn: Null DACLs and Empty DACLs](https://learn.microsoft.com/en-us/windows/win32/secauthz/null-dacls-and-empty-dacls).
- **"Group membership is the permission."** Anonymous and well-known SIDs, SID history, deny-only attributes, and privileges also participate [Microsoft Learn: Access Tokens](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-tokens).

To verify, dump the descriptor and ACE order (SDDL via ADSI/LDAP or `Get-Acl`), inspect the live token (`whoami /groups` or `GetTokenInformation`), request the specific right rather than relying on `MAXIMUM_ALLOWED`, and evaluate in a context that reflects the resource domain and server [Microsoft Learn: APIs for Working with Security Descriptors](https://learn.microsoft.com/en-us/windows/win32/ad/apis-for-working-with-security-descriptors); [Microsoft Learn: How to evaluate effective permissions for resources on remote computers](https://learn.microsoft.com/en-us/troubleshoot/windows-server/windows-security/access-checks-windows-apis-return-incorrect-results).

## Limitations — What this page does not tell you

This page does not reproduce the complete MS-DTYP pseudocode, does not specify AD DS's internal object-type checking rules in full, does not enumerate all conditional-ACE operators or claim issuance, does not calculate effective access for a named principal, and does not cover GPO evaluation (a different algorithm). It does not provide administrative procedures for changing ACLs.

## Related concepts

The algorithm consumes [[security-descriptors]], [[dacl]] ACEs, [[security-tokens]], and [[inheritance]]; its output is the subject of [[effective-permissions]] and is often confused with claims in [[common-misconceptions]].
