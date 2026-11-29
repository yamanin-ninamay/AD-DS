---
title: "ACL Fundamentals"
section: acls
slug: acl-fundamentals
aliases: ["Access Control List", "ACL"]
summary: "Establishes the Windows access-control model: subjects, security descriptors, DACLs, SACLs and ordered ACEs, and the distinction between configured ACLs and effective access."
evidence: configured
related:
  - security-descriptors
  - dacl
  - ace
  - permission-evaluation
  - ad-acls
refs:
  - title: "Access Control Model"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/access-control-model"
    section: "Topic map"
    date: "2025-07-08; updated 2025-07-10"
  - title: "How Access Control Works in Active Directory Domain Services"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/ad/how-access-control-works-in-active-directory-domain-services"
    section: "Model outline; ADSI interface table"
    date: "2018-05-31; updated 2025-03-12"
  - title: "Interaction Between Threads and Securable Objects"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/interaction-between-threads-and-securable-objects"
    section: "Access check; accumulation"
    date: "2018-05-31; updated 2025-03-12"
  - title: "Access Control Entries"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/access-control-entries"
    section: "Types of ACEs; common fields"
    date: "2025-07-08; updated 2025-07-10"
  - title: "MS-DTYP 2.5.3.2 Access Check Algorithm Pseudocode"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/4f1bbcbb-814a-4c70-a11e-2a5b8779a6f9"
    section: "EvaluateTokenAgainstDescriptor; NULL/empty DACL"
    date: "Updated 2024-10-30"
  - title: "Security Descriptors"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/security-descriptors"
    section: "Components; working with descriptors"
    date: "2025-07-08; updated 2025-07-10"
  - title: "ACE Strings"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/ace-strings"
    section: "ACE field format; ACE type/flag/rights tables"
    date: "2023-02-21; updated 2025-03-12"
---

## Overview

An access control list (ACL) is an ordered list of access control entries (ACEs) attached to a securable object. Windows uses two ACLs on most securable objects: a **DACL (discretionary access control list)** that decides *authorization* — which security principals may perform which operations — and a **SACL (system access control list)** that governs *auditing* of access attempts [Microsoft Learn: Access Control Model](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-control-model) [Microsoft Learn: Access Control Entries](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-control-entries). Active Directory Domain Services (AD DS) does not have a separate authorization engine: directory objects are securable objects and use this same Windows model [Microsoft Learn: How Access Control Works in AD DS](https://learn.microsoft.com/en-us/windows/win32/ad/how-access-control-works-in-active-directory-domain-services).

The central distinction of this section of the knowledge base is between **configured access** — what the stored ACL literally says — and **effective access** — what the access-check algorithm decides for a particular security token, requested rights and evaluation context. An ACL is *source data*; an access-check outcome is a *calculated* result.

## Why this exists

Access control must answer two different questions that are often conflated: "who is the caller?" (authentication, establishing a token) and "may this caller do this operation on this object?" (authorization, evaluated from the token and the object's descriptor). The ACL model is the mechanism for the second question, and it is shared across directory objects, files, registry keys, services and kernel objects [Microsoft Learn: Access Control Model](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-control-model). Understanding the shared substrate prevents the common error of transferring a conclusion about one namespace (for example, NTFS) to another (for example, an OU in AD DS).

## Technical definition

Every securable object carries a [[security-descriptors|security descriptor]] containing an owner SID, a primary group SID, a DACL, a SACL and control flags. Each ACE in an ACL contains a trustee [[sids|SID]], an [[access-masks|access mask]], an ACE type and inheritance flags; AD DS additionally allows two GUID fields for object-specific ACEs [Microsoft Learn: Access Control Entries](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-control-entries) [Microsoft Learn: Object-specific ACEs](https://learn.microsoft.com/en-us/windows/win32/secauthz/object-specific-aces).

| Structure | Function | Governed by |
|---|---|---|
| DACL | Allows or denies access rights | [[dacl]]
| SACL | Selects attempts to audit; also carries mandatory label and central-policy metadata | [[sacl]]
| ACE | One allow, deny or audit statement | [[ace]], [[ace-types]]
| Security descriptor | Container of the above plus owner and control bits | [[security-descriptors]]

## Architecture / where the information resides

For AD DS objects the descriptor is the `nTSecurityDescriptor` attribute of each directory object, replicated with the directory data; it is readable through ADSI or as a raw `SECURITY_DESCRIPTOR` structure [Microsoft Learn: APIs for Working with Security Descriptors](https://learn.microsoft.com/en-us/windows/win32/ad/apis-for-working-with-security-descriptors). For files and registry keys the descriptor is held by the local resource manager (NTFS or the registry), **not** in AD DS. The calling subject's authorization state lives in a [[security-tokens|security token]] associated with the process or thread: user SID, group SIDs, privileges, logon SID, integrity SID and, where applicable, restricting SIDs [Microsoft Learn: Access Tokens](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-tokens).

Consequently, an AD ACL is evaluated by the domain controller's directory service during LDAP/ADSI operations, whereas a resource ACL is evaluated by the resource manager on the machine hosting the resource. Domain membership alone does not grant local privileges, which are assigned per computer through local policy or Group Policy [Microsoft Learn: Privileges](https://learn.microsoft.com/en-us/windows/win32/secauthz/privileges).

## How it works

An access check compares the token against the descriptor: SIDs in the token are matched to ACE trustees, and rights from applicable allow ACEs accumulate — for example, a group ACE granting read plus a user ACE granting write yields read and write [Microsoft Learn: Interaction Between Threads and Securable Objects](https://learn.microsoft.com/en-us/windows/win32/secauthz/interaction-between-threads-and-securable-objects). Evaluation stops when a matching deny ACE covers any requested right (the whole request fails), when all requested rights have been allowed, or when the ACE list is exhausted with rights still missing (implicit deny) [Microsoft Learn: How AccessCheck Works](https://learn.microsoft.com/en-us/windows/win32/secauthz/how-dacls-control-access-to-an-object) [Microsoft Open Specs: MS-DTYP Access Check Pseudocode](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/4f1bbcbb-814a-4c70-a11e-2a5b8779a6f9). Sequential evaluation is covered in full on [[permission-evaluation]].

Two stored configurations are easy to confuse: a **NULL or absent DACL** grants all access (no policy governs the object), while an **empty but present DACL** denies all access except the owner's implied rights [Microsoft Learn: Null DACLs and Empty DACLs](https://learn.microsoft.com/en-us/windows/win32/secauthz/null-dacls-and-empty-dacls). This is a property of the configured descriptor, not a matter of interpretation.

## Concrete example

Consider two ACEs on an AD object: "Group A — Allow Read Property" and "User U — Allow Write Property". If U's token contains the enabled SID of Group A, the accumulated rights for U are read *and* write, even though neither ACE alone grants both. Adding a "Group A — Deny Write Property" ACE at the end does not necessarily remove write access: the allow ACEs may already have satisfied the request and terminated evaluation before the deny is reached [Microsoft Learn: How AccessCheck Works](https://learn.microsoft.com/en-us/windows/win32/secauthz/how-dacls-control-access-to-an-object). This illustrates why ACL order is semantic, and why a graphical view of "permissions" is not the same as an access-check result.

## Diagram

**Figure: Security descriptor and the ACL structure it carries.**

```mermaid
flowchart TD
    SD["Security descriptor<br/>(nTSecurityDescriptor)"] -> O["Owner SID"]
    SD -> G["Primary group SID"]
    SD -> D["DACL — authorization"]
    SD -> S["SACL — auditing / label"]
    D -> A1["ACE 1: Allow, trustee SID, mask"]
    D -> A2["ACE 2: Deny, trustee SID, mask"]
    A1 -> F["Flags: OI CI NP IO ID"]
```

The diagram shows the containment hierarchy: a security descriptor supplies the owner, group and two ACLs; the DACL is an *ordered* sequence of ACEs, each with a trustee SID, access mask and inheritance flags (OI/CI/NP/IO/ID). The SACL holds audit ACEs and mandatory-label metadata rather than authorization policy. Control bits on the descriptor (present, protected, auto-inherited) further qualify how the ACLs are interpreted; see [[security-descriptors]].

**Sources:** [Microsoft Learn: Security Descriptors](https://learn.microsoft.com/en-us/windows/win32/secauthz/security-descriptors); [Microsoft Learn: Access Control Entries](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-control-entries); [Microsoft Learn: ACE Strings](https://learn.microsoft.com/en-us/windows/win32/secauthz/ace-strings).

## Common misconceptions

- **"Permissions" are not stored as friendly names.** ACEs identify principals by SID; display names are presentation-layer data, and well-known SID names are localizable [Microsoft Learn: Security Identifiers](https://learn.microsoft.com/en-us/windows/win32/secauthz/security-identifiers).
- **Group membership in AD DS is not effective token membership.** Tokens are built at logon and are not retroactively updated when group membership changes; SID history and deny-only SIDs can also change the outcome [Microsoft Learn: Access Tokens](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-tokens).
- **A DACL allow cannot override a mandatory-integrity denial.** Integrity is evaluated before the DACL [Microsoft Learn: Mandatory Integrity Control](https://learn.microsoft.com/en-us/windows/win32/secauthz/mandatory-integrity-control).

## Defensive / administrative relevance and verification

Configured state is read from the descriptor with ADSI, `Get-Acl` or `dsacls`, and rendered as SDDL to expose control flags and ACE order [Microsoft Learn: APIs for Working with Security Descriptors](https://learn.microsoft.com/en-us/windows/win32/ad/apis-for-working-with-security-descriptors) [Microsoft Learn: Security Descriptor String Format](https://learn.microsoft.com/en-us/windows/win32/secauthz/security-descriptor-string-format). Effective state is established by evaluating a specific right for a specific token with the Access Control Assistance Operators-aware tooling, preferably in the resource domain, because remote evaluation can build a token that omits resource-domain local groups [Microsoft Support: How to evaluate effective permissions for resources on remote computers](https://learn.microsoft.com/en-us/troubleshoot/windows-server/windows-security/access-checks-windows-apis-return-incorrect-results). See [[effective-permissions]] and [[acl-auditing]].

## Limitations — What this page does not tell you

This page does not enumerate individual ACE types, access-mask bits, GUID meanings or the full access-check pseudocode; those are covered by [[ace-types]], [[access-masks]], [[guids-and-extended-rights]] and [[permission-evaluation]]. It does not report the ACL of any particular object, does not determine a specific principal's effective rights, and does not cover Kerberos PAC construction or claim issuance. Because inheritance, protected ACLs and delegated administrative templates can modify what a child object actually stores, conclusions about one object cannot be generalized to an entire subtree; see [[inheritance]] and [[ad-delegation]].

## Related concepts

[[security-descriptors]] · [[dacl]] · [[sacl]] · [[ace]] · [[permission-evaluation]] · [[ad-acls]] · [[effective-permissions]]
