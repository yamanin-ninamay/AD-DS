---
title: "Users"
section: directory
slug: users
aliases: ["User Account", "userPrincipalName", "sAMAccountName"]
summary: "A user is an AD DS object of class user in the domain naming context that acts as a security principal, carrying identity and credential attributes plus a SID consumed at logon."
evidence: configured
related:
  - security-principals
  - sids
  - groups
  - security-tokens
  - service-accounts
  - authentication-fundamentals
  - identity-resolution
refs:
  - title: "User class"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/adschema/c-user"
    section: "User class definition; mandatory objectSid and sAMAccountName; auxiliary Security-Principal class"
    date: "2018-05-31"
  - title: "Security Identifiers (Windows Server)"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-identifiers"
    section: "What are SIDs; RID allocation; SID history; SID use at logon"
    date: "2025-06-26"
  - title: "[MS-ADTS]: objectClass, RDN, DN, Constructed Attributes, Secret Attributes"
    author: "Microsoft OpenSpecs"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/85397795-f089-4807-89be-24822570bc2c"
    section: "Secret attributes; RDN/DN derivation; objectClass ordering"
    date: "2026-10-26"
  - title: "How Access Control Works in Active Directory Domain Services"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/ad/how-access-control-works-in-active-directory-domain-services"
    section: "Security model; nTSecurityDescriptor"
    date: "2018-05-31"
  - title: "Naming Contexts and Directory Partitions"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/ad/naming-contexts-and-partitions"
    section: "Domain naming context; contents of a domain partition"
    date: "2018-05-31"
---

## Overview

Active Directory Domain Services (AD DS) stores a **user** as an LDAP entry of structural class `user`, with `top`, `person` and `organizationalPerson` above it in the ordered `objectClass` list and the system `Security-Principal` auxiliary class supplying identity attributes [Microsoft Learn: User class](https://learn.microsoft.com/en-us/windows/win32/adschema/c-user) [Microsoft OpenSpecs: MS-ADTS objectClass and RDN](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/85397795-f089-4807-89be-24822570bc2c). A user is therefore simultaneously an [[ad-objects|object]], a [[security-principals|security principal]] and a securable object whose own [[security-descriptors|security descriptor]] governs directory operations on it. This page describes the object and its stored data; it is not the canonical page for [[authentication-fundamentals|authentication]] or for how a [[security-tokens|token]] is built.

## Where the data lives

User objects reside in the **domain naming context** on each domain controller of that domain, alongside group, computer and organizational-unit objects; the schema and configuration partitions hold definitions and topology, not accounts [Microsoft Learn: Naming Contexts and Directory Partitions](https://learn.microsoft.com/en-us/windows/win32/ad/naming-contexts-and-partitions). Physically the entry is a record in the `NTDS.dit` store on that DC ([[directory-data-storage]], [[ad-database-concepts]]) and is reached through [[ldap]], never by direct database access. Global catalog servers hold a partial replica of users from other domains, containing only attributes in the partial attribute set.

## Key attributes

| Attribute | Role | Evidence type |
|---|---|---|
| `objectGUID` | Permanent identity, unchanged by rename or move | source data |
| `objectSid` | Authorization identity: domain SID plus a RID from the [[fsmo-roles|RID master]] pool | source data |
| `cn` | RDN attribute for the `user` class; contributes to the [[distinguished-names|DN]] | source data |
| `sAMAccountName`, `userPrincipalName` | Mutable logon names (the latter is the internet-style `user@domain` form) | configured |
| `sIDHistory` | Former SIDs retained after migration; see [[sid-history]] | configured |
| `memberOf` | Back link showing groups the user is a member of; see [[groups]] | derived |
| `nTSecurityDescriptor` | Owner, primary group, DACL and SACL for the object itself | configured |
| `unicodePwd`, `dBCSPwd`, `ntPwdHistory`, `lmPwdHistory`, `supplementalCredentials` | Credential material protected by extended access checks | source data |

`objectSid` and `sAMAccountName` are mandatory on the class, while `userPrincipalName` is optional [Microsoft Learn: User class](https://learn.microsoft.com/en-us/windows/win32/adschema/c-user). The credential attributes are directory values guarded by extended rights, **not** local SAM hashes or LSASS in-memory credentials [Microsoft OpenSpecs: MS-ADTS secret attributes](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/85397795-f089-4807-89be-24822570bc2c). The back link `memberOf` is computed from the forward `member` links on group objects; it is not independent stored state.

## Relationships to principals, groups and ACLs

A user's SID is the value that appears as a trustee in an object's DACL, as the owner in a security descriptor and in an access token — names are not the authorization identity [Microsoft Learn: Security Identifiers (Windows Server)](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-identifiers). At authentication the domain service returns the current SID, any SIDs from `sIDHistory` and the SIDs of the user's groups; these become the token's authorization context. Group membership is the *input* to that expansion ([[group-membership-resolution]]); whether a resulting SID grants access is decided by [[permission-evaluation]]. User **rights** such as logon rights are assigned through [[user-rights]], distinct from ACL rights on objects. Accounts used by services belong on [[service-accounts]] and [[managed-service-accounts]].

## How to verify

Read the object with [[powershell-ad]] or [[adsi-edit]] and compare `objectGUID`, `objectSid`, `sAMAccountName`, `userPrincipalName`, `memberOf` and `nTSecurityDescriptor` against the expected configuration. For the effective identity, inspect the live token rather than inferring it from `memberOf`, because tokens are snapshots created at logon and can carry [[sid-history]] or deny-only SIDs [Microsoft Learn: Security Identifiers (Windows Server)](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-identifiers). Use [[identity-resolution]] when starting from a presented name.

## Common misconceptions

- **"The UPN is the identity."** It is a mutable name used for logon; the SID is the authorization identity and the GUID is the stable object reference.
- **"Disabling or deleting a user immediately changes live access."** Credential and token state are separate from the stored object; existing tokens are not automatically revised.

## Limitations — What this page does not tell you

This page does **not** specify the access-check algorithm ([[permission-evaluation]]), the group expansion algorithm ([[group-membership-resolution]]), Kerberos or NTLM flows ([[authentication-fundamentals]], [[kerberos-tickets]]), password policy mechanics, or how to create and manage accounts through a GUI. It does not enumerate every attribute of the `user` class, nor does it describe the physical database layout.

## Related concepts

- [[security-principals]] — the category this object belongs to
- [[sids]] — structure and uses of the SID
- [[groups]] — group objects that hold memberships
- [[security-tokens]] — what the access check actually consumes
- [[service-accounts]] — accounts used by services
- [[authentication-fundamentals]] — proving the identity
- [[identity-resolution]] — mapping a presented name to this object
