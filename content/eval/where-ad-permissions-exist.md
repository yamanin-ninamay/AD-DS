---
title: "Where AD Permissions Exist"
section: eval
slug: where-ad-permissions-exist
aliases: ["AD Permission Storage"]
summary: "Directory permissions are ACEs in the nTSecurityDescriptor of AD objects, plus GUID definitions, schema defaults and an AdminSDHolder template — evaluated by the domain controller, not by the desktop."
evidence: configured
related:
  - ad-acls
  - security-descriptors
  - guids-and-extended-rights
  - admin-sdholder-and-protected-objects
  - permission-evaluation
  - where-permissions-exist
  - source-vs-result
refs:
  - title: "APIs for Working with Security Descriptors"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/ad/apis-for-working-with-security-descriptors"
    section: "nTSecurityDescriptor; ADSI and raw SECURITY_DESCRIPTOR"
    date: "2018-05-31"
  - title: "MS-ADTS 5.1.3.2 Access Rights"
    author: "Microsoft Open Specifications"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/990fb975-ab31-4bc1-8b75-5da132cd4584"
    section: "AD access-mask bits; generic mapping; never-stored note"
    date: "2026-08-24"
  - title: "Control Access Rights (AD DS)"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/ad/control-access-rights"
    section: "Three uses; controlAccessRight location"
    date: "2018-05-31"
  - title: "How Security Descriptors are Set on New Directory Objects"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/ad/how-security-descriptors-are-set-on-new-directory-objects"
    section: "DACL, SACL and owner construction rules"
    date: "2018-05-31"
  - title: "Appendix C — Protected Accounts and Groups in Active Directory"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/appendix-c--protected-accounts-and-groups-in-active-directory"
    section: "AdminSDHolder; SDProp; interval and manual trigger"
    date: "2025-05-12"
---

## Overview

Active Directory Domain Services (AD DS) stores authorization data on the object it protects. The [[security-descriptors|security descriptor]] is the `nTSecurityDescriptor` attribute of every directory object, readable through ADSI or as a raw `SECURITY_DESCRIPTOR` structure [Microsoft Learn: APIs for Working with Security Descriptors](https://learn.microsoft.com/en-us/windows/win32/ad/apis-for-working-with-security-descriptors). A directory ACL is therefore **configured state in the directory**, evaluated by the domain controller when an LDAP or ADSI operation is performed — not a Windows file ACL and not a value cached on a workstation. [[where-permissions-exist]] places this store among the other permission stores; [[ad-acls]] is the canonical mechanism page.

## Where each datum lives

| Datum | Physical location | Owning component / evaluator | Evidence tool |
|---|---|---|---|
| Explicit and inherited ACEs, owner, primary group, control bits | `nTSecurityDescriptor` on the domain, OU, container, user, group, computer, GPO and other objects | Domain controller directory service | ADSI Edit, `dsacls`, `Get-Acl`, ADUC Security tab |
| Specific rights and generic mapping | Schema and protocol rules; generic bits are mapped to specific rights at write time and are never stored in AD descriptors | Access check on the DC | MS-ADTS reference, SDDL rendering [Microsoft Open Specifications: MS-ADTS Access Rights](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/990fb975-ab31-4bc1-8b75-5da132cd4584) |
| Extended rights, property sets and validated writes | `controlAccessRight` objects in `CN=Extended-Rights,CN=Configuration,<forest root>` | GUIDs resolved when object-specific ACEs are evaluated | LDAP / ADSI Edit [Microsoft Learn: Control Access Rights](https://learn.microsoft.com/en-us/windows/win32/ad/control-access-rights) |
| Default descriptor for new objects | `defaultSecurityDescriptor` in the `classSchema`; then the creator's token default DACL | Object creation code on the DC | Schema tools, SDDL inspection [Microsoft Learn: How Security Descriptors are Set on New Directory Objects](https://learn.microsoft.com/en-us/windows/win32/ad/how-security-descriptors-are-set-on-new-directory-objects) |
| Delegated administrative scope | Inheritable ACEs placed on the target OU or container | Parent-to-child [[inheritance|inheritance]] plus DC evaluation | Delegation wizard view, `dsacls` [Microsoft Learn: Delegation of Control in AD DS](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/delegation-control-wizard) |
| Protected-object ACL template | `CN=AdminSDHolder,CN=System,<domain DN>`; SDProp runs on the PDC emulator, every 60 minutes by default | Periodic reset of protected principals' descriptors, with inheritance disabled | ADSI Edit, `adminCount` [Microsoft Learn: Appendix C — Protected Accounts and Groups](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/appendix-c--protected-accounts-and-groups-in-active-directory) |
| GPO applicability rights | DACL of the `groupPolicyContainer` in `CN=Policies,CN=System` | GPO filter evaluation during scope selection | GPMC, ADSI Edit; see [[where-gpo-configuration-exists]] |
| Group SIDs that make an ACE match | `objectSid`, `member`, `memberOf`, `sIDHistory`, `tokenGroups` | Authentication service and token construction | Directory queries, `whoami /groups`; see [[group-membership-resolution]] |

## Storage -> application -> evaluation -> evidence

A stored ACE is an instruction, not a decision. At evaluation the directory service compares each ACE trustee with the principal's SIDs; the order of ACEs, deny placement, inheritance flags, owner rights, deny-only SIDs and disabled groups all alter the result [Microsoft Learn: How AccessCheck Works](https://learn.microsoft.com/en-us/windows/win32/secauthz/how-dacls-control-access-to-an-object). Generic rights such as `GENERIC_ALL` appear in tools as a friendly label but are stored as a concrete set of AD-specific bits [Microsoft Open Specifications: MS-ADTS Access Rights](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/990fb975-ab31-4bc1-8b75-5da132cd4584). The [[effective-permissions|effective access]] is a **calculated** result for one principal and one requested right; [[permission-evaluation]] covers the algorithm. [[ad-delegation]] and [[admin-sdholder-and-protected-objects]] explain why a delegation stored on an OU can be absent on the protected accounts it was meant to cover.

**Evidence boundary.** `dsacls` text output is unsorted and is not suitable for comparing permissions between objects; Microsoft recommends other rendering for comparison [Microsoft Learn: Troubleshoot password writeback access rights and permissions](https://learn.microsoft.com/en-us/troubleshoot/entra/entra-id/user-prov-sync/password-writeback-access-rights-permissions). A [[sharphound-tool|collected]] ACL edge in a graph is derived from stored descriptors and post-processing rules, not from a simulated token evaluation under every condition; see [[acl-collection]] and [[what-bh-does-not-represent]].

## Common misconceptions

- **"AD permissions are the same as file permissions."** Both use security descriptors, but AD rights (`CC`, `DC`, `RP`, `WP`, `CR`, and so on) and file rights (`FILE_READ_DATA`, etc.) are different namespaces with different resource managers.
- **"Full Control is a primitive stored bit."** In AD it is a mapped bundle of specific rights, and two objects displaying the same label can have different stored descriptors.
- **"Changing a group fixes access immediately."** Group membership is materialized into tokens at logon; existing tokens do not change [Microsoft Learn: Access Tokens](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-tokens).

## Limitations — What this page does not tell you

This page does not enumerate the full AD access-mask table, give the exact object-type evaluation algorithm, list all protected principals, or calculate effective access for a named principal. It does not cover SYSVOL file ACLs, the GPT half of a GPO, local SAM groups, or Entra ID authorization. Schema default security descriptors and `dSHeuristics`-gated behaviors are version-dependent and must be checked in the target forest. Local inspection on a named domain controller is required for any specific finding; [[acl-auditing]] and [[evidence-sources-and-reliability]] describe that discipline.

## Related concepts

[[ad-acls]], [[security-descriptors]], [[dacl]], [[ace]], [[guids-and-extended-rights]], [[inheritance]], [[ownership]], [[ad-delegation]], [[admin-sdholder-and-protected-objects]], [[effective-permissions]], [[permission-evaluation]], [[where-permissions-exist]], [[source-vs-result]]
