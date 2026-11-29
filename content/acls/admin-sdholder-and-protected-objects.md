---
title: "AdminSDHolder and Protected Objects"
section: acls
slug: admin-sdholder-and-protected-objects
aliases: ["AdminSDHolder", "SDProp", "adminCount", "Protected Objects"]
summary: "AdminSDHolder is a template security descriptor in AD DS and SDProp is the background process that reapplies it to protected principals, overriding delegated ACEs and inheritance."
evidence: configured
related:
  - ad-delegation
  - inheritance
  - acl-collection
  - ad-acls
  - security-descriptors
  - ownership
refs:
  - title: "Appendix C: Protected Accounts and Groups in Active Directory"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/appendix-c--protected-accounts-and-groups-in-active-directory"
    section: "AdminSDHolder; SDProp; changing the SDProp interval; running SDProp manually"
    date: "2025-05-12"
  - title: "Reducing the Active Directory Attack Surface"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/reducing-the-active-directory-attack-surface"
    section: "Protected Accounts and Groups in Active Directory"
    date: "n.d."
  - title: "Active Directory Security Groups"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-groups"
    section: "Default security groups; AdminSDHolder paragraph"
    date: "2025-07-02"
  - title: "Delegation of Control in AD DS"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/delegation-control-wizard"
    section: "Task list; inheritance into child objects"
    date: "2025-07-09"
  - title: "APIs for Working with Security Descriptors"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/ad/apis-for-working-with-security-descriptors"
    section: "nTSecurityDescriptor access via ADSI"
    date: "2018-05-31"
---

## Overview

In Active Directory Domain Services (AD DS), AdminSDHolder is a template object whose security descriptor defines the ACL applied to a set of protected privileged principals. SDProp is the background process that periodically copies that template onto those principals. The result is that an ACE added directly to a protected account or group is overwritten at the next cycle, and inherited ACEs from the parent container do not persist. This page covers the template, the reapplication process, the `adminCount` marker and the consequences for [[ad-delegation]] and [[inheritance]]. The descriptor structure itself is covered on [[security-descriptors]] and [[ad-acls]].

## Why this exists

Privileged principals are high-value targets for unauthorized ACL changes. Rather than trusting each object's own descriptor and its container inheritance, AD DS maintains a single authoritative template and a periodic reapplication loop. Microsoft's guidance is explicit: to change ACLs on protected principals, modify the AdminSDHolder descriptor rather than the individual objects [Microsoft Learn: Active Directory Security Groups — AdminSDHolder](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-groups).

## Technical definition and where the data lives

- **Template:** `CN=AdminSDHolder,CN=System,<domain DN>`, an object in each domain whose `nTSecurityDescriptor` is the template. It is owned by Domain Admins [Microsoft Learn: Appendix C — AdminSDHolder](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/appendix-c--protected-accounts-and-groups-in-active-directory).
- **Protected principals:** a defined set of administrative accounts and groups (for example Administrators, Domain Admins, Enterprise Admins, Account Operators, Backup Operators, Schema Admins and Krbtgt). Their descriptors are reset from the template; many cannot be renamed or moved.
- **Marker:** `adminCount = 1` is set on objects that have been protected. It is a *marker*, not the enforcement mechanism itself.
- **Schedule configuration:** the default SDProp interval is 60 minutes, configurable through `AdminSDProtectFrequency` under `HKLM\SYSTEM\CurrentControlSet\Services\NTDS\Parameters` (documented range 60–7200 seconds). The task runs on the PDC emulator [Microsoft Learn: Appendix C — changing the SDProp interval](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/appendix-c--protected-accounts-and-groups-in-active-directory).

All of this is *configured* directory and registry state. Whether a given principal is protected at a given moment depends on current group membership and the last successful cycle, so effective ACL state must be read from the objects themselves [Microsoft Learn: APIs for Working with Security Descriptors](https://learn.microsoft.com/en-us/windows/win32/ad/apis-for-working-with-security-descriptors).

## How it works

SDProp runs on the PDC emulator and resets the security descriptors of protected principals to match AdminSDHolder. Inheritance is disabled on protected objects and on AdminSDHolder itself, so parent-container ACEs are not propagated into them. Because the operation replaces the descriptor, explicit ACEs placed on a protected object — including ones added through [[ad-delegation]] — do not survive the next run [Microsoft Learn: Appendix C — SDProp](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/appendix-c--protected-accounts-and-groups-in-active-directory). Microsoft documents an administrative way to trigger the task immediately through an LDAP modify of `RunProtectAdminGroupsTask` on the rootDSE; this is useful to verify enforcement rather than waiting for the default schedule [Microsoft Learn: Appendix C — running SDProp manually](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/appendix-c--protected-accounts-and-groups-in-active-directory).

**Figure: Template, protected principals and delegation flow.**
```mermaid
flowchart TD
  A["AdminSDHolder nTSecurityDescriptor<br/>template in CN=System"] -->|"SDProp on PDC emulator<br/>default 60 minutes"| B["Protected principals<br/>descriptor replaced"]
  C["Parent OU / domain ACL<br/>delegated ACEs"] -.->|"inheritance disabled"| X["Blocked"]
  D["Direct ACE edit on protected object"] -.->|"overwritten next cycle"| B
  B --> E["adminCount = 1 marker"]
  E --> F{"Still a protected member?"}
  F -->|"No"| G["Stale marker:<br/>no SDProp updates, no parent inheritance"]
```
Solid arrows are the enforced reapplication path; dashed arrows show contributions that do not survive. **Sources:** [Microsoft Learn: Appendix C — Protected Accounts and Groups](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/appendix-c--protected-accounts-and-groups-in-active-directory), [Microsoft Learn: Reducing the Active Directory Attack Surface](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/reducing-the-active-directory-attack-surface), [Microsoft Learn: Delegation of Control in AD DS](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/delegation-control-wizard).

## Relationship to delegation, inheritance and collected data

[[ad-delegation]] is implemented as ACEs on an OU or container descriptor that flow into children through [[inheritance]]. SDProp interrupts both mechanisms for protected principals: the object's descriptor is replaced from a template, and inheritance is disabled. An administrator who delegates a task at an OU should therefore expect that delegation to be ineffective on protected accounts inside it, and should place any needed ACE on the template instead [Microsoft Learn: Delegation of Control in AD DS](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/delegation-control-wizard).

BloodHound's [[acl-collection]] stores collected security descriptors from the directory; it is a point-in-time model, not a live SDProp evaluator or a simulation of [[permission-evaluation]]. A collected descriptor may show an ACE that SDProp will overwrite at the next cycle.

## Concrete example

A help desk group is granted Reset Password on users in an OU through a delegated ACE. A user in that group is added to Domain Admins. On the next SDProp cycle the user's account descriptor is reset from AdminSDHolder and `adminCount` is set; the delegated ACE on the account disappears. If the user is later removed from Domain Admins, `adminCount` can remain at 1, leaving the object without SDProp updates and without parent inheritance — a documented stale-protection condition [Microsoft Learn: Reducing the Active Directory Attack Surface](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/reducing-the-active-directory-attack-surface).

## Common misconceptions

- **"`adminCount = 1` means the object is currently protected."** It marks that it *was* protected; current membership and the last cycle decide enforcement.
- **"Editing the protected object's ACL is persistent."** The descriptor is replaced from the template; editing AdminSDHolder is the supported place to make changes.
- **"Block Inheritance in Group Policy is related."** Group Policy inheritance is a different mechanism; SDProp acts on directory object security descriptors.

## Defensive relevance and verification

Read `adminCount`, current protected group membership and the object's `nTSecurityDescriptor` together; compare the protected object's SDDL with the AdminSDHolder template. Confirm the PDC emulator's role in the cycle and verify the configured interval rather than assuming the default. Treat `adminCount = 1` on a non-privileged object as a cleanup candidate. See [[acl-auditing]] and [[delegation-auditing]] for review workflows.

## Limitations — What this page does not tell you

This page does not enumerate the complete protected-principal list, give the full default template ACL, document version differences in SDProp behavior in detail, or describe every setting that can trigger reapplication. It does not calculate effective access for a principal, state any domain's current descriptor state without inspection, or provide abuse or evasion procedures. Full command syntax for forcing SDProp is deliberately omitted; consult the cited Microsoft reference for the documented administrative procedure.

## Related concepts

The template and its target objects are [[ad-acls]] and [[security-descriptors]]; the interrupted mechanisms are [[ad-delegation]] and [[inheritance]]; owner implications belong to [[ownership]]; collected descriptors are modeled on [[acl-collection]].
