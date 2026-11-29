---
title: "Active Directory Users and Computers"
section: tools
slug: aduc
aliases: ["ADUC", "dsa.msc"]
summary: "ADUC is an MMC snap-in that presents Active Directory objects as forms and selected attribute views; it reads and writes directory data but does not evaluate effective access or policy."
evidence: source
related:
  - ad-objects
  - users
  - groups
  - ad-acls
  - ad-delegation
  - adsi-edit
  - adac
refs:
  - title: "Manage User Accounts with Active Directory Users and Computers in Windows Server"
    author: "Orin-Thomas (Microsoft Learn)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage-user-accounts-in-windows-server"
    section: "Prerequisites; Managing user accounts; User account properties"
    date: "2025-06-30"
  - title: "Delegation of Control in AD DS on Windows Server"
    author: "Orin-Thomas (Microsoft Learn)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/delegation-control-wizard"
    section: "Delegation of Control Wizard; scope and prerequisites"
    date: "2025-07-09"
  - title: "Troubleshoot password writeback access rights and permissions"
    author: "Microsoft Learn Support"
    url: "https://learn.microsoft.com/en-us/troubleshoot/entra/entra-id/user-prov-sync/password-writeback-access-rights-permissions"
    section: "ADUC Effective Permissions; dsacls; preferred domain controller"
    date: "2022-06-02"
  - title: "Group membership changes do not update over some VPN connections"
    author: "Microsoft Learn Support"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-client/group-policy/group-membership-changes-not-updating-over-some-vpn-connections"
    section: "Cause; effects on the user security context"
    date: "2026-02-12"
  - title: "Active Directory Accounts | Microsoft Learn"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-default-user-accounts"
    section: "Illustration source"
    date: "n.d."
  - title: "Recover SYSVOL - Training | Microsoft Learn"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/training/modules/troubleshoot-active-directory/4-recover-sysvol"
    section: "Illustration source"
    date: "n.d."
---

## Overview

Active Directory Users and Computers (`dsa.msc`, ADUC) is the long-standing MMC console for creating, reading and modifying [[ad-objects]] in Active Directory Domain Services (AD DS). It is available when the AD DS or AD LDS management components are installed, including through [[rsat]] on a client computer. Microsoft documents it primarily as an account-management surface: create users, reset passwords, disable accounts and manage [[groups|group]] membership [Microsoft Learn: Manage user accounts in ADUC](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage-user-accounts-in-windows-server).

ADUC is a **view of directory data through a directory service connection**, not a direct reader of `ntds.dit` and not an evaluation engine. Its forms are convenient but partial projections of attributes on one object on one replica.

## Tool profile

| Aspect | ADUC |
|---|---|
| What it does | Creates, edits, moves and deletes directory objects; delegates limited administration |
| Subsystem | AD DS directory service accessed through the MMC/ADSI/LDAP path |
| Data accessed | Domain naming-context objects and their attributes, including `nTSecurityDescriptor` |
| Displays | Form tabs, membership lists, optional Attribute Editor, explicit ACL entries, calculated Effective Permissions for one principal |
| Does not display | Live access tokens, GPO settings or RSoP, SYSVOL files, event logs, other replicas' state, forest-wide consistency |
| Output character | Mostly **filtered/interpreted** form views; Attribute Editor is **raw configured** values; Effective Permissions is **calculated** |
| Principal limitation | One replica, one object view; calculated permissions are not the running user's token |

## Where the data lives and what ADUC shows

The console displays objects stored in AD DS. Microsoft states that the values presented on a user's property pages "are stored with the account as attributes of the AD DS account object" [Microsoft Learn: Manage user accounts in ADUC](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage-user-accounts-in-windows-server). The **Attribute Editor** tab, visible only after *View -> Advanced Features*, exposes attributes that are not surfaced by the ordinary property pages; the **Security** tab shows permissions on the object, and its Advanced dialog can configure auditing (the object's SACL) [Microsoft Learn: Manage user accounts in ADUC](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage-user-accounts-in-windows-server).

This places ADUC at the storage layer for configuration: it can show explicitly configured [[ad-acls|ACEs]] and raw attribute values, but it does not by itself compute what a logon session can do. The Advanced Security Settings **Effective Permissions** view is the exception: it calculates rights for a *selected* principal on the *selected* object and is documented as a verification step for permission troubleshooting [Microsoft Learn Support: Password writeback permissions](https://learn.microsoft.com/en-us/troubleshoot/entra/entra-id/user-prov-sync/password-writeback-access-rights-permissions).

## What ADUC does not display

- It does not display a live [[security-tokens|access token]]. A directory group-membership change does not rewrite an existing token; sign-in context stays stale until conditions produce a new logon, and reporting caches can lag as well [Microsoft Learn Support: Group membership changes and VPN connections](https://learn.microsoft.com/en-us/troubleshoot/windows-client/group-policy/group-membership-changes-not-updating-over-some-vpn-connections).
- It does not display GPO settings, link precedence, [[rsop|RSoP]] or the contents of SYSVOL; use [[gpmc]] and the GP result tools for those layers.
- It does not show replication freshness or which other domain controllers hold a different value.
- Its list views are conservative: absence from a filtered view is not proof that an object does not exist.

## Delegation and administrative reach

The **Delegation of Control Wizard** grants common task rights at the selected container *and all descendants*, by writing ACEs on directory objects [Microsoft Learn: Delegation of Control in AD DS](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/delegation-control-wizard). That makes the wizard a configuration tool for [[ad-delegation]], not a report of current effective access. Reviewing what it actually granted requires reading the resulting ACLs, for example with `dsacls` or `Get-Acl`, and checking the membership of privileged groups separately [Microsoft Learn Support: Password writeback permissions](https://learn.microsoft.com/en-us/troubleshoot/entra/entra-id/user-prov-sync/password-writeback-access-rights-permissions). Protected principals can have their descriptors reset by AdminSDHolder processing, so a delegated ACE may not persist on those objects.

## Verification and defensive relevance

For an auditable observation, record the domain controller used by the console (ADUC supports choosing a domain controller), the object distinguished name, and whether the observation came from a form tab, the Attribute Editor, an explicit ACL entry or the Effective Permissions calculator. Microsoft's permission-troubleshooting guidance pairs ADUC with `dsacls`, `Get-Acl` and a preferred domain controller precisely because permission changes replicate like any other directory change [Microsoft Learn Support: Password writeback permissions](https://learn.microsoft.com/en-us/troubleshoot/entra/entra-id/user-prov-sync/password-writeback-access-rights-permissions).

## Common misconceptions

- "The user is in the group" is a directory fact; it is not proof that the user's current token contains the group SID.
- An explicit Allow ACE shown in Security is **configured** data; Effective Permissions is a **calculated** answer for one principal and one object, not a matrix of all principals.
## Limitations — What this page does not tell you

This page does not explain the access-check algorithm or the complete semantics of [[security-descriptors|descriptors]]; see [[permission-evaluation]] and [[effective-permissions]] for those. It does not provide a raw security-descriptor editing procedure: [[adsi-edit]] is the canonical page for that low-level view. It does not document [[adac|ADAC]]'s PowerShell-backed workflow or local Windows policy. UI availability and field names vary by Windows version and installed management tools; verify against the target build before treating a tab name as invariant.

## Illustrations

![ADUC user account properties with the 'Account is sensitive and cannot be delegated' option highlighted](assets/img/aduc-account-properties-sensitive.png)

**Image source:** [Active Directory Accounts | Microsoft Learn](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-default-user-accounts) — Microsoft. Microsoft Learn documentation image; CC BY 4.0 with attribution to source page.


![ADUC Attribute Editor tab showing the msDFSR-Options attribute of a SYSVOL Subscription object](assets/img/aduc-attribute-editor.png)

**Image source:** [Recover SYSVOL - Training | Microsoft Learn](https://learn.microsoft.com/en-us/training/modules/troubleshoot-active-directory/4-recover-sysvol) — Microsoft. Microsoft Learn documentation image; CC BY 4.0 with attribution to source page.

## Related concepts

- [[ad-objects]] — objects whose attributes ADUC edits
- [[users]] and [[groups]] — principal types managed through the console
- [[ad-acls]] and [[ad-delegation]] — permissions configured through Security and the wizard
- [[adsi-edit]] — canonical raw attribute and descriptor editor
- [[adac]] — PowerShell-backed GUI alternative
