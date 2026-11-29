---
title: "AD Delegation"
section: acls
slug: ad-delegation
aliases: ["Delegation of Control", "Delegate Control"]
summary: "Delegation of control in AD DS is implemented as ACEs on directory object security descriptors, scoped by container and inheritance rather than by a separate delegation store."
related:
  - ad-acls
  - inheritance
  - ownership
  - permission-evaluation
  - organizational-units
  - builtin-privileged-groups
refs:
  - title: "Delegation of Control in AD DS"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/delegation-control-wizard"
    section: "Task list; custom task; scope note"
    date: "2026-07-01"
  - title: "Delegating Administration by Using OU Objects"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/delegating-administration-by-using-ou-objects"
    section: "Granularity; implicit control of created objects; owners"
    date: "2025-09-23"
  - title: "Appendix C — Protected Accounts and Groups in Active Directory"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/appendix-c--protected-accounts-and-groups-in-active-directory"
    section: "AdminSDHolder; SDProp; protected groups"
    date: "2025-09-23"
  - title: "APIs for Working with Security Descriptors"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/ad/apis-for-working-with-security-descriptors"
    section: "nTSecurityDescriptor; ADSI and raw descriptor access"
    date: "2025-03-11"
  - title: "Control Access Rights (AD DS)"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/ad/control-access-rights"
    section: "Extended rights; property sets; validated writes"
    date: "2025-03-11"
---

## Overview

Delegation of control is the assignment of selected administrative tasks over a chosen scope — a domain, an organizational unit (OU), or a subtree — to a security principal. In Active Directory Domain Services (AD DS) it is not a distinct database or role system: a delegated task is an ACE in the `nTSecurityDescriptor` of the target container, normally carrying inheritance flags so the grant flows into child objects [Microsoft Learn: Delegation of Control in AD DS](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/delegation-control-wizard); [Microsoft Learn: APIs for Working with Security Descriptors](https://learn.microsoft.com/en-us/windows/win32/ad/apis-for-working-with-security-descriptors). Delegated permission is **configured** data; the access a delegate actually has remains an [[effective-permissions]] question resolved by [[permission-evaluation]].

## Why this exists

Membership in a privileged group such as Domain Admins is broad and domain-wide; Enterprise Admins is forest-wide. The built-in privileged groups and Protected Users are covered in [[builtin-privileged-groups]]. Delegation supplies the finer-grained alternative: reset passwords in one OU, manage membership of a specific group, create and manage user objects in a department, or manage GPO links. The Delegation of Control Wizard presents common tasks and a custom task in which the administrator selects object types and individual permissions [Microsoft Learn: Delegation of Control in AD DS](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/delegation-control-wizard). Crucially, delegation is evaluated by the same access-check engine as any other AD DS ACL, so it inherits all the caveats of token composition, ACE ordering, and protection flags.

## Architecture and where the data lives

The descriptor is stored on the directory object as `nTSecurityDescriptor`; inheritance flags in its ACEs determine whether a grant applies only to the OU itself or to objects beneath it [Microsoft Learn: Delegation of Control in AD DS](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/delegation-control-wizard). Task-specific operations are expressed with AD DS rights: `RP`/`WP` for property access, `CC`/`DC` for child creation and deletion, and `CR` with an `ObjectType` GUID for an extended right or validated write such as Reset Password or Self-Membership [Microsoft Learn: Control Access Rights (AD DS)](https://learn.microsoft.com/en-us/windows/win32/ad/control-access-rights). The GUIDs resolve through `controlAccessRight` objects in the Extended-Rights container of the Configuration partition, which is forest-wide. A distribution group cannot be the trustee of a delegated ACE because it is not security-enabled; group membership alone is not the permission [Microsoft Learn: Active Directory Security Groups](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-groups).

## How it works and where it fails

At an LDAP/ADSI operation on a child object, the domain controller evaluates the child's descriptor, including ACEs inherited from the OU [Microsoft Learn: How Access Control Works in Active Directory Domain Services](https://learn.microsoft.com/en-us/windows/win32/ad/how-access-control-works-in-active-directory-domain-services). Two interactions matter in practice:

1. **Creation widens scope.** A principal allowed to create a child object implicitly gains control over objects it creates, including their attributes and any children it creates within them [Microsoft Learn: Delegating Administration by Using OU Objects](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/delegating-administration-by-using-ou-objects). This follows from [[ownership]] and Creator Owner substitution during [[inheritance]], not from an extra grant.
2. **Protected principals override the descriptor.** AdminSDHolder (`CN=AdminSDHolder,CN=System,<domain>`) holds a template ACL; SDProp runs on the PDC emulator by default every 60 minutes and resets the ACLs of protected accounts and groups from that template, with inheritance disabled on those objects [Microsoft Learn: Appendix C — Protected Accounts and Groups](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/appendix-c--protected-accounts-and-groups-in-active-directory). After removal from a protected group, `adminCount` can remain set and leave the object without both SDProp updates and parent inheritance [Microsoft Learn: Reducing the Active Directory Attack Surface](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/reducing-the-active-directory-attack-surface).

| Layer | What it stores | What it means for delegation |
|---|---|---|
| OU `nTSecurityDescriptor` | Explicit ACEs with inheritance flags | The configured delegated task and its subtree scope |
| Child descriptor | Inherited + explicit ACEs, control bits | What the domain controller actually evaluates |
| AdminSDHolder / SDProp | Template ACL and periodic reset | Can replace the evaluated ACL on protected principals |
| Token | SIDs, SID history, enabled/deny-only attributes | Determines whether the delegate matches those ACEs |

## Concrete example

A help-desk group is delegated "reset passwords" on an OU containing user objects. The wizard writes an ACE with `CR` and the Reset Password `rightsGUID`, scoped to user objects and inheritable. A new user in that OU inherits the ACE; the group's token contains the group SID; a password-reset operation succeeds. A protected account in the same OU has its ACL reset from AdminSDHolder, so the inherited ACE is not present on that account and the operation fails despite the OU configuration.

## Common misconceptions

- **"Delegation is a separate permission system."** It is ACEs in [[ad-acls]], evaluated like any other directory access [Microsoft Learn: Delegation of Control in AD DS](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/delegation-control-wizard).
- **"Delegating at an OU always reaches every account below it."** Protected principals and stale `adminCount` break that expectation [Microsoft Learn: Appendix C](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/appendix-c--protected-accounts-and-groups-in-active-directory).

## Defensive relevance and verification

Read the OU and child descriptors (SDDL or ADSI/LDAP), resolve GUIDs through `controlAccessRight` objects, and inspect `adminCount` and the AdminSDHolder template before concluding a delegation works. Review delegation as part of [[delegation-auditing]] and [[acl-auditing]]; evaluate specific principals with [[effective-permissions]] rather than reading the OU ACL alone.

## Limitations — What this page does not tell you

This page does not provide wizard step-by-step instructions, does not enumerate every predefined delegated task or every protected principal, does not cover Group Policy processing or GPO security filtering, and does not calculate effective access for a named delegate. It does not document version-specific changes to the SDProp schedule beyond the cited source.

## Related concepts

Delegation is ACE configuration on [[ad-acls]], propagated by [[inheritance]], constrained by [[ownership]] and protected-object enforcement, and confirmed through [[permission-evaluation]].
