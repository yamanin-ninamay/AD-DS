---
title: "DACL"
section: acls
slug: dacl
aliases: ["Discretionary Access Control List"]
summary: "The DACL is the ordered authorization list on a securable object; this page explains ACE order, stop conditions, NULL versus empty DACLs and the gap between configured entries and effective access."
evidence: configured
related:
  - acl-fundamentals
  - ace
  - permission-evaluation
  - effective-permissions
  - security-descriptors
refs:
  - title: "How AccessCheck Works"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/how-dacls-control-access-to-an-object"
    section: "DACLs; sequence bullets"
    date: "2018-05-31; updated 2025-03-12"
  - title: "Order of ACEs in a DACL"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/order-of-aces-in-a-dacl"
    section: "Preferred-order steps; API note"
    date: "2018-05-31; updated 2025-03-12"
  - title: "Null DACLs and Empty DACLs"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/null-dacls-and-empty-dacls"
    section: "Full text"
    date: "2018-05-31; updated 2025-03-12"
  - title: "MS-DTYP 2.5.3.2 Access Check Algorithm Pseudocode"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/4f1bbcbb-814a-4c70-a11e-2a5b8779a6f9"
    section: "EvaluateTokenAgainstDescriptor; owner; MAXIMUM_ALLOWED"
    date: "Updated 2024-10-30"
  - title: "Interaction Between Threads and Securable Objects"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/interaction-between-threads-and-securable-objects"
    section: "Access check; accumulation"
    date: "2018-05-31; updated 2025-03-12"
  - title: "Appendix I - Creating Management Accounts for Protected Accounts and Groups in Active Directory | Microsoft Learn"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/component-updates/appendix-i--creating-management-accounts-for-protected-accounts-and-groups-in-active-directory"
    section: "Illustration source"
    date: "n.d."
---

## Overview

The discretionary access control list (DACL) is the part of a [[security-descriptors|security descriptor]] that decides authorization: it contains an ordered list of access control entries (ACEs) that allow or deny specific rights to specific trustees [Microsoft Learn: How AccessCheck Works](https://learn.microsoft.com/en-us/windows/win32/secauthz/how-dacls-control-access-to-an-object). It is distinct from the [[sacl]], which controls auditing. A DACL is **configured data** — the policy as stored — while the decision produced by evaluating it against a token is **effective access**, covered on [[permission-evaluation]].

## Why this exists

A single object may need to grant different rights to several principals, and those grants may arrive from different levels of a hierarchy. An ordered list makes it possible to express exceptions: a broad allow can be narrowed for one group by an earlier deny, and inherited organizational policy can coexist with locally configured entries. The price is that *order is semantic*, so two DACLs with identical sets of ACEs can yield different outcomes [Microsoft Learn: Order of ACEs in a DACL](https://learn.microsoft.com/en-us/windows/win32/secauthz/order-of-aces-in-a-dacl).

## Technical definition

Each ACE in a DACL carries a trustee SID, an access mask, an ACE type (allow or deny) and inheritance flags; AD DS objects can also carry object-specific ACEs with GUID qualifiers (see [[object-specific-permissions]]). The DACL is present or absent according to `SE_DACL_PRESENT` on the descriptor; a present DACL may contain zero ACEs. ACEs are typed as access-allowed or access-denied for ordinary securable objects, with object-specific variants for directory service objects [Microsoft Learn: Access Control Entries](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-control-entries).

## How it works: the ACE walk

`AccessCheck` receives a token, a security descriptor, a requested access mask and optionally an object-type list. It walks the DACL in order, comparing each ACE's trustee SID with the token's SIDs (disabled group SIDs are ignored; deny-only SIDs apply only to deny ACEs) [Microsoft Open Specs: MS-DTYP Access Check Pseudocode](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/4f1bbcbb-814a-4c70-a11e-2a5b8779a6f9). Three outcomes terminate the walk:

1. A matching **deny** ACE covers any requested right -> the entire request is denied.
2. Matching **allow** ACEs have satisfied *all* requested rights -> access is granted.
3. The list is exhausted with some requested right never allowed -> implicit deny.

Rights from allow ACEs **accumulate**: a group ACE granting read plus a user ACE granting write gives the caller read and write [Microsoft Learn: Interaction Between Threads and Securable Objects](https://learn.microsoft.com/en-us/windows/win32/secauthz/interaction-between-threads-and-securable-objects). Because the walk stops early, the familiar phrase "deny overrides allow" is a consequence of ordering, not an absolute rule — an allow that fully satisfies a request can terminate evaluation before a later deny is examined [Microsoft Learn: How AccessCheck Works](https://learn.microsoft.com/en-us/windows/win32/secauthz/how-dacls-control-access-to-an-object).

Two special configurations diverge sharply:

| Configuration | Stored state | Result |
|---|---|---|
| NULL / absent DACL | `SE_DACL_PRESENT` unset, or set with NULL DACL | Full access to everyone; no policy governs the object |
| Empty DACL | Present, zero ACEs | Denies all access, except the owner's implied rights |

[Microsoft Learn: Null DACLs and Empty DACLs](https://learn.microsoft.com/en-us/windows/win32/secauthz/null-dacls-and-empty-dacls) [Microsoft Open Specs: MS-DTYP Access Check Pseudocode](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/4f1bbcbb-814a-4c70-a11e-2a5b8779a6f9). Note that these are properties of the *configured* descriptor, not of the caller.

The access-check algorithm also short-circuits before the ACE walk: the owner is implicitly granted `READ_CONTROL` and `WRITE_DAC` unless the DACL contains ACEs from the owner (the Owner Rights SID `S-1-3-4` can suppress those implied rights); `ACCESS_SYSTEM_SECURITY` requires `SeSecurityPrivilege`; `WRITE_OWNER` requires `SeTakeOwnershipPrivilege` [Microsoft Open Specs: MS-DTYP Access Check Pseudocode](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/4f1bbcbb-814a-4c70-a11e-2a5b8779a6f9). `MAXIMUM_ALLOWED` mode evaluates every ACE and returns allowed minus denied rights, but Microsoft discourages relying on it; request specific rights instead.

## Preferred ACE order

Windows XP / Server 2003 and later use this convention, still followed by ACL editors: (1) explicit ACEs before inherited ACEs; (2) within explicit ACEs, deny before allow; (3) inherited ACEs in inheritance order, parent then grandparent; (4) within each inherited generation, deny before allow [Microsoft Learn: Order of ACEs in a DACL](https://learn.microsoft.com/en-us/windows/win32/secauthz/order-of-aces-in-a-dacl). This ordering is a convention that callers must impose: `AddAccessAllowedAceEx` and related APIs append ACEs to the end of the list [Microsoft Learn: Order of ACEs in a DACL](https://learn.microsoft.com/en-us/windows/win32/secauthz/order-of-aces-in-a-dacl). A DACL authored programmatically can therefore be effective yet non-canonical — an important audit finding.

## Diagram

**Figure: An ordered DACL and the semantics of its entries.**

```mermaid
flowchart TD
    D["DACL on object"] -> E1["1: Explicit Deny — Group A, WP"]
    D -> E2["2: Explicit Allow — Group B, RP|WP"]
    D -> E3["3: Inherited Allow — Everyone, RP"]
    E1 -> R["Token SIDs compared in order"]
    E2 -> R
    E3 -> R
    R -> X["Deny match -> fail; all rights allowed -> grant; exhausted -> implicit deny"]
```

The diagram shows that a DACL is a sequence, not a set. Entry 1 is examined first: if the token contains an enabled Group A SID and write-property was requested, the request fails immediately even though entry 2 allows it. If the request is only read-property, entry 1 does not match a requested right and entry 2 grants it. Entry 3 is inherited and evaluated after explicit entries; its origin is recorded by the `INHERITED_ACE` flag (see [[inheritance]]).

**Sources:** [Microsoft Learn: How AccessCheck Works](https://learn.microsoft.com/en-us/windows/win32/secauthz/how-dacls-control-access-to-an-object); [Microsoft Learn: Order of ACEs in a DACL](https://learn.microsoft.com/en-us/windows/win32/secauthz/order-of-aces-in-a-dacl); [Microsoft Open Specs: MS-DTYP Access Check Pseudocode](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/4f1bbcbb-814a-4c70-a11e-2a5b8779a6f9).

## Relationships with other components

In AD DS the DACL lives in `nTSecurityDescriptor` on each object and is enforced by the domain controller during directory operations [Microsoft Learn: APIs for Working with Security Descriptors](https://learn.microsoft.com/en-us/windows/win32/ad/apis-for-working-with-security-descriptors). A file's DACL lives with the file and is enforced by the local file system; do not infer one from the other (see [[file-folder-acls]], [[registry-acls]], [[ad-acls]]). The DACL is evaluated after mandatory integrity control and before any central access policy intersection from the SACL [Microsoft Learn: Mandatory Integrity Control](https://learn.microsoft.com/en-us/windows/win32/secauthz/mandatory-integrity-control).

## Common misconceptions

- **"Deny always wins regardless of order."** False: early termination can make a later deny unreachable [Microsoft Learn: How AccessCheck Works](https://learn.microsoft.com/en-us/windows/win32/secauthz/how-dacls-control-access-to-an-object).
- **"No ACEs means nobody can access."** True only for an empty, present DACL; a NULL DACL grants everyone full access [Microsoft Learn: Null DACLs and Empty DACLs](https://learn.microsoft.com/en-us/windows/win32/secauthz/null-dacls-and-empty-dacls).
- **"The DACL shows effective permissions."** It shows configured policy; token composition, SID history, group scope, integrity and CAP can change the outcome [Microsoft Learn: Access Tokens](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-tokens).

## Defensive / administrative relevance and verification

Dump the descriptor as SDDL to preserve order and control flags, then evaluate specific requested rights for a specific principal rather than assuming a visual summary is authoritative. Cross-domain evaluation from an administrative workstation can build a token missing resource-domain local groups; Microsoft documents resource-aware Authz contexts and running the evaluation in the resource domain as remedies [Microsoft Support: How to evaluate effective permissions for resources on remote computers](https://learn.microsoft.com/en-us/troubleshoot/windows-server/windows-security/access-checks-windows-apis-return-incorrect-results). See [[effective-permissions]] and [[acl-auditing]].

## Limitations — What this page does not tell you

This page does not list the numeric access-mask bits ([[access-masks]]), the catalog of ACE types ([[ace-types]]), the AD GUID semantics ([[guids-and-extended-rights]]) or the full MS-DTYP pseudocode with object-type and CAP branches ([[permission-evaluation]]). It does not tell you the DACL of any specific object, whether a principal's token currently contains a given SID, or whether SDProp has replaced a protected principal's ACL. It does not describe claim issuance or the exact AD-specific object-type algorithm, which Microsoft's pseudocode explicitly leaves to MS-ADTS §3.1.1.4.3.

## Illustrations

![Advanced Security Settings dialog for an AD group, listing permission entries and inheritance](assets/img/aduc-advanced-security-settings.png)

**Image source:** [Appendix I - Creating Management Accounts for Protected Accounts and Groups in Active Directory | Microsoft Learn](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/component-updates/appendix-i--creating-management-accounts-for-protected-accounts-and-groups-in-active-directory) — Microsoft. Microsoft Learn documentation image; CC BY 4.0 with attribution to source page.

## Related concepts

[[acl-fundamentals]] · [[ace]] · [[permission-evaluation]] · [[effective-permissions]] · [[security-descriptors]] · [[inheritance]] · [[ad-acls]]
