---
title: "Built-in Privileged Groups and Protected Users"
section: windows
slug: builtin-privileged-groups
aliases: ["Protected Users", "Domain Admins", "Enterprise Admins", "Schema Admins", "Builtin Groups", "RID 500"]
summary: "Predefined Active Directory groups and the RID 500 account carry default privileges; Protected Users imposes credential restrictions instead, and AdminSDHolder/SDProp protects privileged objects."
related:
  - groups
  - security-principals
  - admin-sdholder-and-protected-objects
  - ad-delegation
  - functional-levels
  - user-rights
refs:
  - title: "Active Directory Security Groups"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-groups"
    section: "Group scope; rights vs permissions; per-group tables; DnsAdmins; Protected Users"
    date: "2025-07-02"
  - title: "Protected Users Security Group in Windows Server"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/security/credentials-protection-and-management/protected-users-security-group"
    section: "Prerequisites; device and DC protections; TGT 240 minutes; event logs"
    date: "2025-06-27"
  - title: "Reducing the Active Directory Attack Surface"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/reducing-the-active-directory-attack-surface"
    section: "Highest-privilege groups; potential privilege; adminCount; AdminSDHolder/SDProp"
    date: "2025-05-12"
  - title: "Appendix C: Protected Accounts and Groups in Active Directory"
    author: "Microsoft (archived docs)"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/dn535499(v=ws.11)"
    section: "Protected group tables by OS; AdminSDHolder; SDProp 60 minutes; manual triggers"
    date: "2016-08-31"
  - title: "Appendix I: Creating Management Accounts for Protected Accounts and Groups"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/component-updates/appendix-i--creating-management-accounts-for-protected-accounts-and-groups-in-active-directory"
    section: "AdminSDHolder copy semantics; RPWP;member; verification on protected groups"
    date: "2025-05-12"
  - title: "Active Directory Accounts (default user accounts)"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-default-user-accounts"
    section: "Administrator RID 500 attributes; cannot delete or lock; Safe Mode; restricting logons"
    date: "2025-06-30"
  - title: "Get-ADGroupMember (ActiveDirectory)"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/powershell/module/activedirectory/get-adgroupmember"
    section: "-Recursive, -Server, SID output, snapshot caveats"
    date: "2016-12-27"
  - title: "Guidance about how to configure protected accounts"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/how-to-configure-protected-accounts"
    section: "Protected Users restrictions; hard-coded 240 minutes; AES keys; RID 500 exemption"
    date: "2025-07-09"
---

## Overview

Active Directory Domain Services (AD DS) creates predefined [[groups|security principals]] with default user rights and directory permissions. This page inventories the privileged ones, explains the RID 500 Administrator account, distinguishes the credential restrictions imposed by Protected Users, and describes how AdminSDHolder and SDProp protect privileged objects. It also covers verification of actual membership and protection. It does not catalogue every default group or describe attack procedures.

## Why this exists

Built-in groups make an initial administrative model possible: without them no account could install a domain controller or recover from a directory failure. But their power and default nesting make membership a high-value fact. Microsoft separates **service administrators** (who manage AD DS and domain controllers) from **data administrators** (who manage directory data and member computers), and identifies Enterprise Admins, Domain Admins and built-in Administrators as the highest-privilege groups, with Schema Admins holding a narrower but forest-critical role [Microsoft Learn: Active Directory Security Groups](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-groups) [Microsoft Learn: Reducing the AD Attack Surface](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/reducing-the-active-directory-attack-surface).

## Technical definition: inventory and location

Built-in groups reside in `CN=Builtin` with domain-local scope and well-known SIDs; they cannot be moved, renamed or deleted. Default groups created in `CN=Users` may be global, domain-local or universal. Each has a well-known relative identifier (RID) [Microsoft Learn: Active Directory Security Groups — group scope](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-groups). These are group objects and therefore [[security-principals|security principals]] with SIDs usable in [[ad-acls|directory ACLs]].

The table shows the *default* state; "protected" means covered by AdminSDHolder/SDProp, a set that varies by operating-system generation and can be customized through `dSHeuristics` [Microsoft Learn: Reducing the AD Attack Surface — protected accounts](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/reducing-the-active-directory-attack-surface) [Microsoft Learn: Appendix C](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/dn535499(v=ws.11)).

| Principal | SID / RID | Scope and container | Default members | Protected? |
| --- | --- | --- | --- | --- |
| Domain Admins | `S-1-5-21-<domain>-512` | Global, `CN=Users` | Built-in Administrator | Yes |
| Enterprise Admins | `S-1-5-21-<root>-519` | Universal, root `CN=Users` | Built-in Administrator (root) | Yes |
| Schema Admins | `S-1-5-21-<root>-518` | Universal, root `CN=Users` | Built-in Administrator (root) | Yes |
| Administrators | `S-1-5-32-544` | Domain local, `CN=Builtin` | Administrator, Domain Admins, Enterprise Admins | Yes |
| Account Operators | `S-1-5-32-548` | Domain local, `CN=Builtin` | None | Yes |
| Server Operators | `S-1-5-32-549` | Domain local, `CN=Builtin` | None | Yes |
| Backup Operators | `S-1-5-32-551` | Domain local, `CN=Builtin` | None | Yes |
| Print Operators | `S-1-5-32-550` | Domain local, `CN=Builtin` | None | Yes |
| DnsAdmins | `S-1-5-21-<domain>-<variable>` | `CN=Users`; exists only if DNS was installed on a DC | None | No |
| Group Policy Creator Owners | `S-1-5-21-<domain>-520` | Global, `CN=Users` | Built-in Administrator | No (current table) |
| Protected Users | `S-1-5-21-<domain>-525` | Global, `CN=Users` | None | No |

[Microsoft Learn: Active Directory Security Groups — per-group tables](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-groups) [Microsoft Learn: Protected Users properties table](https://learn.microsoft.com/en-us/windows-server/security/credentials-protection-and-management/protected-users-security-group).

Default nesting matters: Domain Admins is a member of Administrators in its domain and of the local Administrators group on domain-joined computers; Enterprise Admins exists only in the forest root and is a member of Administrators in every domain; built-in Administrators grants no privilege on member computers except through their local Administrators groups. Microsoft nevertheless warns that a member of any of these three can manipulate the directory to gain membership in the others, so they are **effectively equivalent in potential privilege** despite differing direct rights [Microsoft Learn: Reducing the AD Attack Surface — EA/DA/BA](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/reducing-the-active-directory-attack-surface).

## RID 500 and Protected Users

The **RID 500 Administrator** is an account, not a group: `S-1-5-21-<domain>-500`. It cannot be deleted or locked out, but can be renamed or disabled; even when disabled it can log on at a domain controller in Safe Mode/Directory Services Restore Mode. Current guidance recommends *not* disabling it because of forest recovery and because it is the only account that can log on without a global catalog, and instead securing it — "sensitive and cannot be delegated," smart card required, and denial of network, batch, service and remote-interactive logon [Microsoft Learn: Active Directory Accounts — Administrator](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-default-user-accounts). Its exemption from authentication policies and silos is separate from Protected Users membership [Microsoft Learn: Guidance about how to configure protected accounts](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/how-to-configure-protected-accounts).

**Protected Users** (RID 525) is a credential-theft mitigation group, **not** a privilege-bearing group: no default members or rights, and nonconfigurable restrictions — removal is the only exemption [Microsoft Learn: Protected Users Security Group](https://learn.microsoft.com/en-us/windows-server/security/credentials-protection-and-management/protected-users-security-group). Client protections on Windows 10/11 or Server 2012 R2+ block plaintext caching for CredSSP, Digest and NTLM, stop DES/RC4 keys after the initial TGT, and create no cached verifier, so offline sign-in fails. Domain-controller protections require a **domain functional level of Windows Server 2012 R2 or later** ([[functional-levels]]): NTLM is denied, DES/RC4 preauthentication is rejected so AES keys must exist, delegation is blocked, and TGT lifetime and renewal are hard-set to 240 minutes when no authentication policy overrides them [Microsoft Learn: Protected Users — DC protections](https://learn.microsoft.com/en-us/windows-server/security/credentials-protection-and-management/protected-users-security-group) [Microsoft Learn: Guidance about how to configure protected accounts](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/how-to-configure-protected-accounts). Microsoft warns never to add service or computer accounts, or all Domain and Enterprise Admins at once, since the restrictions cannot be overridden [Microsoft Learn: Protected Users — important](https://learn.microsoft.com/en-us/windows-server/security/credentials-protection-and-management/protected-users-security-group).

## AdminSDHolder protection

`CN=AdminSDHolder,CN=System,<domain>` holds a template security descriptor. The Security Descriptor Propagator (SDProp) runs on the PDC emulator every 60 minutes by default, compares protected objects with the template and overwrites mismatches; the descriptor is **copied explicitly**, not inherited, and inheritance is disabled on both template and protected objects. When an account is flagged protected, `adminCount` is set to 1; after removal from a protected group the value commonly stays 1 and inheritance remains disabled, so the object does not regain organizational-unit delegated permissions. The protected set varies by OS generation and `dSHeuristics` permits limited customization [Microsoft Learn: Appendix C — SDProp](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/dn535499(v=ws.11)) [Microsoft Learn: Reducing the AD Attack Surface — AdminSDHolder](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/reducing-the-active-directory-attack-surface). The full treatment is on [[admin-sdholder-and-protected-objects]]; delegation design is on [[ad-delegation]].

**Figure: AdminSDHolder copying versus Protected Users enforcement.**

```mermaid
flowchart TD
  T["AdminSDHolder template nTSecurityDescriptor"] --> S["SDProp on PDC emulator, 60 min default"]
  S --> G["Protected groups: DA, EA, BA, operators"]
  S --> U["Protected accounts: adminCount set to 1"]
  P["Protected Users membership SID"] --> C["Client OS: credential caching blocks"]
  P --> D["DC at DFL 2012 R2+: no NTLM, AES only, no delegation, 240 min TGT"]
```

The upper branch is an ACL-copying process: a configured template produces an effective copied descriptor on each protected object, so changing a parent organizational unit's ACL does not reach them. The lower branch is a membership-triggered credential policy with a functional-level gate; Protected Users is **not** AdminSDHolder-protected [Microsoft Learn: Appendix I — copy semantics](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/component-updates/appendix-i--creating-management-accounts-for-protected-accounts-and-groups-in-active-directory) [Microsoft Learn: Protected Users — properties table](https://learn.microsoft.com/en-us/windows-server/security/credentials-protection-and-management/protected-users-security-group).

**Sources:** [Microsoft Learn: Appendix C](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/dn535499(v=ws.11)); [Microsoft Learn: Reducing the Active Directory Attack Surface](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/reducing-the-active-directory-attack-surface); [Microsoft Learn: Protected Users Security Group](https://learn.microsoft.com/en-us/windows-server/security/credentials-protection-and-management/protected-users-security-group).

## Common misconceptions

- **BA, DA and EA differ in granted rights but are effectively equivalent in potential privilege** because each can change the others' membership [Microsoft Learn: Reducing the AD Attack Surface](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/reducing-the-active-directory-attack-surface).
- **`adminCount=1` is not proof of current protection**, and `0` is not proof ACLs were never templated [Microsoft Learn: Reducing the AD Attack Surface — adminCount](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/reducing-the-active-directory-attack-surface).

## Verification and investigation

Verification triangulates stored membership, effective tokens, descriptors and events. `Get-ADGroupMember -Identity <group> [-Recursive] [-Server <DC>]` returns direct or transitive members with SIDs and reveals which domain controller was queried; it reports directory membership, not necessarily SIDs in an existing logon token, so pair it with `whoami /all` [Microsoft Learn: Get-ADGroupMember](https://learn.microsoft.com/en-us/powershell/module/activedirectory/get-adgroupmember) [Microsoft Learn: whoami](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/whoami). Read `adminCount`, `userAccountControl`, `memberOf` and the SID through ADUC or the Active Directory module. To verify protection, inspect the ACL on the *protected groups themselves* after SDProp — the descriptor is copied, not inherited — and review any principal able to write `member`, since it can add itself [Microsoft Learn: Appendix I — verification steps](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/component-updates/appendix-i--creating-management-accounts-for-protected-accounts-and-groups-in-active-directory). For Protected Users, confirm functional level, membership and AES keys, and review Authentication operational logs (events 100, 104 and 303) [Microsoft Learn: Protected Users — event logs](https://learn.microsoft.com/en-us/windows-server/security/credentials-protection-and-management/protected-users-security-group). Read effective audit state with `auditpol /get /category:*`, not Group Policy UI [Microsoft Learn: Monitoring Active Directory](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/monitoring-active-directory-for-signs-of-compromise).

## Defensive / administrative relevance

Microsoft's least-privilege model keeps Enterprise Admins, Domain Admins and Administrators empty day to day, populates them temporarily with auditing, and uses narrowly scoped management accounts rather than permanent nested memberships [Microsoft Learn: Implementing Least-Privilege Administrative Models](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/implementing-least-privilege-administrative-models). Harden RID 500 as above and treat Protected Users as a compatibility decision: NTLM-only applications, delegation dependencies and offline logon will fail for members [Microsoft Learn: Protected Users](https://learn.microsoft.com/en-us/windows-server/security/credentials-protection-and-management/protected-users-security-group).

## Limitations — What this page does not tell you

This page does not exhaustively list every default group, right or protected-group table by OS generation; consult the cited Microsoft tables. It does not redefine [[admin-sdholder-and-protected-objects]] or [[functional-levels]], does not specify membership-change event IDs, and does not describe exploitation. It cannot tell you the current membership, protection or audit state of a specific domain — those require the verification steps above.

## Related concepts

- [[groups]] — group objects, scope and membership
- [[security-principals]] — the SID-bearing principals placed in ACLs
- [[admin-sdholder-and-protected-objects]] — canonical treatment of SDProp and protected objects
- [[ad-delegation]] — how OU delegation interacts with protected objects
- [[functional-levels]] — the domain functional level gate for Protected Users
- [[user-rights]] — privileges and logon rights distinct from group permissions
