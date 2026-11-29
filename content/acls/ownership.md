---
title: "Ownership"
section: acls
slug: ownership
aliases: ["Owner", "Owner Rights", "Take Ownership"]
summary: "The owner SID in a security descriptor grants implicit read-control and write-DAC rights, not arbitrary access, and can be limited by an Owner Rights ACE."
related:
  - security-descriptors
  - dacl
  - permission-evaluation
  - security-tokens
  - ad-delegation
refs:
  - title: "MS-DTYP 2.5.3.2 Access Check Algorithm Pseudocode"
    author: "Microsoft Open Specifications"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/4f1bbcbb-814a-4c70-a11e-2a5b8779a6f9"
    section: "Owner short-circuit; WRITE_OWNER and ACCESS_SYSTEM_SECURITY branches"
    date: "2024-10-30"
  - title: "Special Identity Groups"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-special-identities-groups"
    section: "Owner Rights; Creator Owner and Creator Group; Principal Self"
    date: "2026-02-16"
  - title: "Access Tokens"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/access-tokens"
    section: "Access token contents; default DACL and owner"
    date: "2025-07-10"
  - title: "Well-known SIDs"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/well-known-sids"
    section: "Creator Owner, Creator Group, Owner Rights SIDs"
    date: "2025-10-01"
  - title: "Delegating Administration by Using OU Objects"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/delegating-administration-by-using-ou-objects"
    section: "Implicit control of created objects; default owners"
    date: "2025-09-23"
---

## Overview

Ownership is the SID recorded in the Owner field of an object's [[security-descriptors|security descriptor]]. The access-check algorithm treats that SID specially: the owner is implicitly granted `READ_CONTROL` and `WRITE_DAC` — the rights to read and to modify the DACL — even when no explicit allow ACE says so [Microsoft Learn: MS-DTYP Access Check Algorithm Pseudocode](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/4f1bbcbb-814a-4c70-a11e-2a5b8779a6f9). Ownership is therefore a control-plane capability over the descriptor, not a general grant of access to the object's data.

## Why this exists

Every securable object needs a final authority capable of repairing its ACL if entries are lost or misconfigured. Windows gives that authority to the owner, while the `WRITE_OWNER` right and the `SeTakeOwnershipPrivilege` privilege provide a controlled way to transfer ownership when normal access is unavailable [Microsoft Learn: MS-DTYP Access Check Algorithm Pseudocode](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/4f1bbcbb-814a-4c70-a11e-2a5b8779a6f9). In Active Directory Domain Services (AD DS), most objects are owned by the domain's Administrators group and the AdminSDHolder template is owned by Domain Admins [Microsoft Learn: Delegating Administration by Using OU Objects](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/delegating-administration-by-using-ou-objects); [Microsoft Learn: Appendix C — Protected Accounts and Groups](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/appendix-c--protected-accounts-and-groups-in-active-directory).

## Technical definition

The descriptor's Owner field holds a SID (the SDDL form begins `O:`). A primary group SID is a separate field. The special identity **Owner Rights** (`S-1-3-4`) can appear as an ACE trustee; when it does, the implicit owner rights are suppressed or limited to what that ACE specifies [Microsoft Learn: Special Identity Groups](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-special-identities-groups). Creator Owner (`S-1-3-0`) and Creator Group (`S-1-3-1`) are placeholders used in inheritable ACEs: when a child inherits such an ACE, the system substitutes the SID of the object's creator or that creator's primary group [Microsoft Learn: Well-known SIDs](https://learn.microsoft.com/en-us/windows/win32/secauthz/well-known-sids). These placeholders are why a newly created object is typically owned by the creator even when the administrator configured only a template on the parent.

## How ownership enters the access check

The [[security-tokens|access token]] carries an owner SID and a default DACL; those values supply the descriptor of objects created when no explicit descriptor is given [Microsoft Learn: Access Tokens](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-tokens). At access-check time, the algorithm first grants the owner `READ_CONTROL` and `WRITE_DAC` unless the DACL contains ACEs from the owner — Owner Rights ACEs are the documented mechanism to modify that behavior [Microsoft Learn: MS-DTYP Access Check Algorithm Pseudocode](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/4f1bbcbb-814a-4c70-a11e-2a5b8779a6f9). Separately, `WRITE_OWNER` requested by a token with `SeTakeOwnershipPrivilege` can satisfy the owner-write branch, and reading the SACL requires `ACCESS_SYSTEM_SECURITY` gated by `SeSecurityPrivilege`; privileges are local to the machine and are not AD object rights [Microsoft Learn: Privileges](https://learn.microsoft.com/en-us/windows/win32/secauthz/privileges).

## Relationship to delegation

Delegation of control is implemented with ACEs, but ownership can widen a delegated grant: a principal allowed to create child objects in an OU implicitly gains control over the objects it creates, including their attributes and any children it creates inside them [Microsoft Learn: Delegating Administration by Using OU Objects](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/delegating-administration-by-using-ou-objects). This is why the `CC` (Create Child) right is broader than its name suggests and why [[ad-delegation]] must be reviewed together with ownership and [[inheritance]].

## Concrete example

An administrator delegates only "create and manage users" in an OU. A delegated operator creates a user object; because the operator's token supplies the owner SID, the operator becomes owner of that user and can modify its DACL. Placing an Owner Rights ACE in the OU's inheritable DACL limits that outcome. On a protected privileged account, SDProp may overwrite the descriptor from AdminSDHolder regardless of the OU delegation [Microsoft Learn: Appendix C — Protected Accounts and Groups](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/appendix-c--protected-accounts-and-groups-in-active-directory).

## Common misconceptions

- **"The owner has full control."** The implicit grant is `READ_CONTROL` plus `WRITE_DAC`; data access still comes from DACL ACEs, and Owner Rights can suppress even the implicit rights [Microsoft Learn: MS-DTYP Access Check Algorithm Pseudocode](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/4f1bbcbb-814a-4c70-a11e-2a5b8779a6f9).
- **"Owner Rights is the same as Creator Owner."** Owner Rights limits an existing owner; Creator Owner is a placeholder substituted during inheritance [Microsoft Learn: Special Identity Groups](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-special-identities-groups).

## Defensive relevance and verification

Inspect the `O:` component of SDDL and the `S-1-3-4` ACEs on sensitive objects; compare the recorded owner against expected administrative ownership. Read the live token's owner SID when investigating why a principal could change a DACL. Treat ownership findings as part of [[acl-auditing]] and [[permission-evaluation|permission evaluation]], not as a standalone access verdict.

## Limitations — What this page does not tell you

This page does not enumerate all rights conveyed by a specific DACL, does not provide a take-ownership procedure, does not describe mandatory-integrity relabeling with `SeRelabelPrivilege`, and does not determine effective access for a given principal. It does not state which principals are protected in a particular forest version.

## Related concepts

Ownership interacts with [[dacl]] control, [[inheritance]] placeholders, [[security-tokens]] defaults, and [[permission-evaluation]].
