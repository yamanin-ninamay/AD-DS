---
title: "Groups"
section: directory
slug: groups
aliases: ["Security Group", "Distribution Group"]
summary: "A group is a directory object and security principal whose type and scope are encoded in groupType, whose membership is stored as linked attributes, and whose SID can be named as an ACL trustee only if the group is security-enabled."
evidence: configured
related:
  - security-principals
  - group-scope-and-membership
  - group-membership-resolution
  - permission-evaluation
  - ad-acls
  - user-rights
  - admin-sdholder-and-protected-objects
  - builtin-privileged-groups
refs:
  - title: "Active Directory Security Groups"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-groups"
    section: "Security vs distribution groups; group scope; default groups; protected groups"
    date: "2025-07-02"
  - title: "Group class"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/adschema/c-group"
    section: "Group class definition; mandatory groupType, objectSid and sAMAccountName; member and tokenGroups attributes"
    date: "2018-05-31"
  - title: "Security Identifiers (Windows Server)"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-identifiers"
    section: "What are SIDs; well-known SIDs; SIDs in tokens"
    date: "2025-06-26"
  - title: "Special Identity Groups"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-special-identities-groups"
    section: "How special identity groups work; groups not stored as modifiable objects"
    date: "2025-07-08"
  - title: "Appendix C — Protected Accounts and Groups in Active Directory"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/appendix-c--protected-accounts-and-groups-in-active-directory"
    section: "AdminSDHolder; SDProp; protected groups"
    date: "2025-05-12"
  - title: "How Access Control Works in Active Directory Domain Services"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/ad/how-access-control-works-in-active-directory-domain-services"
    section: "Security model; nTSecurityDescriptor"
    date: "2018-05-31"
---

## Overview

Active Directory Domain Services (AD DS) stores a **group** as an LDAP entry of class `group`. A group is simultaneously an [[ad-objects|object]], a [[security-principals|security principal]] with an `objectSid`, and a container of references to other principals. Its purpose is indirection: rights and permissions are assigned to the group once, and principals are added to or removed from its membership [Microsoft Learn: Active Directory Security Groups](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-groups). This page covers what the object is, how type and scope are encoded on it, and how groups relate to SIDs and ACLs. It does **not** define the scope rules and nesting constraints ([[group-scope-and-membership]]), the algorithm that resolves stored links into a token SID set ([[group-membership-resolution]]), or how an access check decides allow or deny ([[permission-evaluation]]).

## Why this exists

Without groups, every user and computer would need individual entries on every resource. Because Windows access checks match SIDs rather than names, a group gives administrators one stable SID to place in a DACL; membership changes then alter who possesses that SID without editing the resource. Two group **types** exist: **security groups**, which are security-enabled and can be assigned user rights and permissions, and **distribution groups**, which are not security-enabled and exist for application and mail distribution purposes [Microsoft Learn: Active Directory Security Groups](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-groups).

## Technical definition

The `group` class inherits from `top` and carries the `Security-Principal` auxiliary class. `groupType`, `objectSid` and `sAMAccountName` are mandatory; `member`, `memberOf`, `tokenGroups`, `tokenGroupsGlobalAndUniversal` and `nTSecurityDescriptor` are among its attributes [Microsoft Learn: Group class](https://learn.microsoft.com/en-us/windows/win32/adschema/c-group). The `groupType` value encodes both the type flag (security versus distribution) and the scope; only a group carrying the security-enabled flag can be named as a trustee in an ACE. Distribution-group nesting does not confer a SID on members: they receive no authorization identity from that group until it is converted to a security group and a new token is issued.

Distinct from both are **special identity groups** such as Interactive, Network, Batch, Service, Authenticated Users and Everyone. Their membership is determined by the operating system at sign-in or resource access, they are not modifiable directory objects, and group scopes do not apply to them [Microsoft Learn: Special Identity Groups](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-special-identities-groups).

## Architecture / where the information resides

Group objects live in the **domain naming context** on each DC of the domain and are stored in the `NTDS.dit` database ([[directory-data-storage]]). Built-in groups reside in `CN=Builtin`; most other default groups are created in `CN=Users` [Microsoft Learn: Active Directory Security Groups](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-groups). A group is itself a securable object: its `nTSecurityDescriptor` controls directory operations on the group, which is a different question from resource ACLs that name the group's SID [Microsoft Learn: How Access Control Works in AD DS](https://learn.microsoft.com/en-us/windows/win32/ad/how-access-control-works-in-active-directory-domain-services).

**Figure: A group object, its type flags and its two downstream roles.**

```mermaid
flowchart TD
    G["Group object in domain NC"] --> GT["groupType: type + scope flags"]
    G --> SID["objectSid: domain SID + RID"]
    G --> MEM["member / memberOf links"]
    GT --> SEC["Security-enabled group"]
    GT --> DIST["Distribution group"]
    SEC --> TOKEN["SID eligible for token"]
    SEC --> ACL["Eligible ACE trustee"]
    DIST --> NA["No authorization SID"]
    BUILT["CN=Builtin groups"] --> G
    SPECIAL["OS-determined special identities"] --> NA
```

The figure separates *stored* state (`groupType`, `objectSid`, links) from *eligibility*. Only the security-enabled branch produces a SID that can enter a token or be written into a DACL; a distribution group and an OS-determined special identity follow different paths. Scope-based nesting rules are deliberately not drawn here — see [[group-scope-and-membership]].

**Sources:** [Microsoft Learn: Group class](https://learn.microsoft.com/en-us/windows/win32/adschema/c-group); [Microsoft Learn: Active Directory Security Groups](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-groups); [Microsoft Learn: Special Identity Groups](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-special-identities-groups).

## How groups are used

Assigning a principal to a security group grants the rights and permissions assigned to that group [Microsoft Learn: Active Directory Security Groups](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-groups). User **rights** are system-wide operations such as logon rights, often delivered through Group Policy; **permissions** are ACEs on a specific resource. Both can name a group SID but are evaluated by different components — see [[user-rights]], [[ad-acls]] and [[ad-delegation]].

## Relationships with other components

Every domain group has a SID derived from the domain SID plus a RID allocated by the RID master; well-known and built-in groups use defined SID values [Microsoft Learn: Security Identifiers (Windows Server)](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-identifiers). Analysis of *which* principals end up in a token is the subject of [[group-membership-resolution]], and the decision that follows from a token and a descriptor is [[permission-evaluation]] / [[effective-permissions]]. Protected groups — including Administrators, Domain Admins and Enterprise Admins — have their ACLs reset from the AdminSDHolder template by SDProp, so delegated ACEs on those objects may be overwritten [Microsoft Learn: Appendix C — Protected Accounts and Groups](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/appendix-c--protected-accounts-and-groups-in-active-directory). See [[admin-sdholder-and-protected-objects]]. The built-in privileged groups themselves are catalogued in [[builtin-privileged-groups]].

## Concrete example

A global security group `CN=Helpdesk` has a security-enabled `groupType`, an `objectSid` of `S-1-5-21-<domain>-<RID>` and `member` links to user objects. An ACE names that SID. This page establishes that the group is a valid trustee; whether members can access the resource requires [[group-membership-resolution]] and [[permission-evaluation]] with a live token.

## Common misconceptions

- **"Distribution groups confer permissions through nesting."** They are not security-enabled, are not valid DACL trustees and contribute no group SID.
- **"Group membership in AD equals effective membership."** The token is built at logon and may differ; see [[security-tokens]].
- **"All groups live in CN=Users."** Built-in groups live in `CN=Builtin`; other groups may be in OUs.

## Defensive / administrative relevance

Audit `groupType` (type and scope), `objectSid`, the `member`/`memberOf` links and the group's own security descriptor. For protected principals check `adminCount` and the AdminSDHolder template, since a stale flag can leave an object without both SDProp updates and parent inheritance [Microsoft Learn: Appendix C — Protected Accounts and Groups](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/appendix-c--protected-accounts-and-groups-in-active-directory). See [[group-membership-auditing]] for the verification workflow.

## Verification and investigation

Read group objects through [[powershell-ad]] or [[adsi-edit]]; compare stored links with the SIDs in a live token (`whoami /groups` or `GetTokenInformation`), since the token — not the directory listing — is what an access check sees. Resolve scope questions against [[group-scope-and-membership]] before drawing conclusions about cross-domain nesting.

## Limitations — What this page does not tell you

This page does **not** specify the scope matrix, conversion constraints or nesting rules ([[group-scope-and-membership]]); the token expansion algorithm, including GC and domain-local effects ([[group-membership-resolution]]); the access-check algorithm or effective access ([[permission-evaluation]], [[effective-permissions]]); or generic ACE/DACL mechanics ([[ad-acls]], [[dacl]], [[ace]]). It does not enumerate default groups or describe special identity membership rules in full.

## Related concepts

- [[security-principals]] — the category a group belongs to
- [[group-scope-and-membership]] — scopes, conversion and nesting rules
- [[group-membership-resolution]] — how links become token SIDs
- [[permission-evaluation]] — how a token and descriptor produce a decision
- [[ad-acls]] — where directory permissions are stored
- [[user-rights]] — rights assigned to principals
- [[admin-sdholder-and-protected-objects]] — protected group ACL enforcement
