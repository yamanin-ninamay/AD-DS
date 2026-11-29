---
title: "Delegation Auditing"
section: defend
slug: delegation-auditing
aliases: ["Delegation Review"]
summary: "Auditing AD delegation means reconstructing which principals received which task grants at which container, then accounting for protected-object resets that change the resulting ACLs."
related:
  - ad-delegation
  - acl-auditing
  - admin-sdholder-and-protected-objects
  - group-membership-auditing
  - group-scope-and-membership
refs:
  - title: "Delegation of Control in AD DS on Windows Server"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/delegation-control-wizard"
    section: "Delegable tasks; scope (container and descendants); prerequisites"
    date: "2025-07-09"
  - title: "Appendix C — Protected Accounts and Groups in Active Directory"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/appendix-c--protected-accounts-and-groups-in-active-directory"
    section: "Protected groups; AdminSDHolder; SDProp; interval; manual run"
    date: "2025-05-12"
  - title: "Dsacls"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/cc771151(v=ws.11)"
    section: "Purpose; /A; permission statements"
    date: "2016-08-31"
  - title: "Troubleshoot password writeback access rights and permissions"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/troubleshoot/entra/entra-id/user-prov-sync/password-writeback-access-rights-permissions"
    section: "ADUC Effective Permissions; dsacls; preferred DC"
    date: "2022-06-02"
  - title: "Advanced AD DS Management Using Active Directory Administrative Center (Level 200)"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/adac/advanced-ad-ds-management-using-active-directory-administrative-center--level-200-"
    section: "PowerShell History; trace log; 20k limit"
    date: "2025-06-26"
---

## Overview

[[ad-delegation]] grants limited administrative rights over an OU or object subtree, typically by writing ACEs into directory object [[security-descriptors]]. A delegation audit establishes who was granted what, at which container, and what the resulting ACL actually permits. It combines intent recorded in the Delegation of Control Wizard with the configured ACL and the protected-object enforcement that can overwrite it.

## Where the data lives and how it works

The Delegation of Control Wizard offers common task grants — create/delete/manage users, reset passwords, read all user information, modify group membership, join computers, manage GPO links, generate RSoP Planning/Logging data, and inetOrgPerson tasks — and custom tasks require selecting an object type and permission [Microsoft Learn: Delegation of Control in AD DS](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/delegation-control-wizard). Crucially, the wizard delegates at the selected container **and all descendants**; a grant made high in the OU tree is broad even if it appears narrow in the dialog.

The resulting grants are ACEs on the container and, through [[inheritance]], on its children. They are read with `dsacls "<DN>" /A`, `Get-Acl` over the AD provider, or ADUC Security -> Advanced [Microsoft Learn: Dsacls](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/cc771151(v=ws.11)). The calculated rights for a chosen principal are a separate, per-object observation — see [[acl-auditing]] and [[effective-permissions]].

Delegation is not static. SDProp runs on the PDC emulator every 60 minutes by default and resets permissions on protected accounts and groups to match AdminSDHolder, with inheritance disabled on those objects [Microsoft Learn: Appendix C — Protected Accounts and Groups](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/appendix-c--protected-accounts-and-groups-in-active-directory). After an account leaves a protected group its `adminCount` may remain 1, so the object receives neither SDProp resets nor inherited delegated permissions.

## Verification and investigation

Enumerate the wizard's task grants at each container, then inspect the resulting ACLs and separately check membership of privileged groups. Pin the directory query to a preferred DC because permission changes replicate like any other directory change [Microsoft Learn: Troubleshoot password writeback access rights and permissions — avoid replication issues](https://learn.microsoft.com/en-us/troubleshoot/entra/entra-id/user-prov-sync/password-writeback-access-rights-permissions). ADAC's PowerShell History Viewer records the literal cmdlets an action executed, which makes a GUI delegation step reproducible and auditable [Microsoft Learn: Advanced AD DS Management Using ADAC](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/adac/advanced-ad-ds-management-using-active-directory-administrative-center--level-200-).

For nested or indirect grants, [[group-membership-auditing]] explains how membership expands; a delegation ACE naming a group applies to every member that receives the group SID in its token.

## Common misconceptions

- **Delegation is not the same as the permission it produces.** The wizard's task label is intent; the ACE and [[permission-evaluation]] decide actual access.
- **Scope is the container and all descendants** unless inheritance is blocked or the object is protected.
- **A delegated permission that "disappeared" may be an SDProp reset**, not a failed grant; `adminCount` residue can also block later inheritance.
- **ADAC's 20,000-object client-side view is not proof of absence**; use server-side searches where completeness matters.

## Limitations — What this page does not tell you

This page does not enumerate every combination of object type and permission that a custom task can express, does not cover resource (file, registry, service) ACLs, and does not decide which delegations are appropriate. It cannot tell you what a running session can do right now — that requires the live token — nor whether a grant has replicated to a DC you did not query. It does not document the exact ADUC effective-permissions calculation formula.

## Related concepts

[[ad-delegation]], [[acl-auditing]], [[admin-sdholder-and-protected-objects]], [[group-membership-auditing]], [[group-scope-and-membership]], [[security-descriptors]], [[inheritance]], [[effective-permissions]], [[permission-evaluation]], [[organizational-units]]
