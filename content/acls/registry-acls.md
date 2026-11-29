---
title: "Registry ACLs"
section: acls
slug: registry-acls
aliases: ["Registry Permissions", "Registry Key Security"]
summary: "Registry key ACLs are security descriptors stored by the registry resource manager on each key, evaluated locally and distinct from AD object ACLs and group membership."
related:
  - security-descriptors
  - permission-evaluation
  - effective-permissions
  - ad-acls
  - where-permissions-exist
refs:
  - title: "Registry Key Security and Access Rights"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/sysinfo/registry-key-security-and-access-rights"
    section: "Security descriptors; key rights; SACL access; RegOpenKeyEx check"
    date: "2025-03-11"
  - title: "Security Descriptors"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/security-descriptors"
    section: "Components of a security descriptor"
    date: "2025-07-10"
  - title: "Generic Access Rights"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/generic-access-rights"
    section: "Constants and per-object mapping"
    date: "2025-07-10"
  - title: "ACE Inheritance Rules"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/ace-inheritance-rules"
    section: "Inheritance flag matrix; effective vs inherit-only"
    date: "2025-03-12"
  - title: "Privileges"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/privileges"
    section: "Privilege versus access right; local scope"
    date: "2025-04-15"
---

## Overview

Registry keys are securable objects governed by the Windows access-control model. Each key carries a [[security-descriptors|security descriptor]] with an owner, primary group, DACL, and SACL; `RegOpenKeyEx` checks requested rights against that descriptor before the open succeeds [Microsoft Learn: Registry Key Security and Access Rights](https://learn.microsoft.com/en-us/windows/win32/sysinfo/registry-key-security-and-access-rights). These ACLs are Windows resource ACLs: they are held by the registry resource manager on the machine (or remote host) where the key resides. They are not AD DS object ACLs in `nTSecurityDescriptor`, and group membership is neither the descriptor nor the grant — it is one input to the token used in the check.

## Where the descriptor lives

A security descriptor can be specified when a key is created with `RegCreateKeyEx` or changed with `RegSetKeySecurity`; if `NULL` is specified, the key receives a default descriptor whose ACLs are inherited from its **direct parent key** [Microsoft Learn: Registry Key Security and Access Rights](https://learn.microsoft.com/en-us/windows/win32/sysinfo/registry-key-security-and-access-rights). Descriptors are read with `RegGetKeySecurity`, `GetNamedSecurityInfo`, or `GetSecurityInfo`. This storage rule is worth separating from Group Policy: a registry *policy* setting written by a client-side extension is configuration delivered through a GPO, whereas a registry *ACL* is the security descriptor on the key. The two can interact — a principal unable to write the key cannot change its contents — but they are not the same datum. See [[where-windows-configuration-exists]] for the configuration side.

## Rights and evaluation

Registry keys support the standard rights `DELETE`, `READ_CONTROL`, `WRITE_DAC`, and `WRITE_OWNER`, but not `SYNCHRONIZE`. Key-specific rights include `KEY_QUERY_VALUE`, `KEY_SET_VALUE`, `KEY_CREATE_SUB_KEY`, `KEY_ENUMERATE_SUB_KEYS`, and `KEY_NOTIFY`; predefined groupings include `KEY_READ` and `KEY_WRITE`, while `KEY_ALL_ACCESS` combines the standard and specific rights [Microsoft Learn: Registry Key Security and Access Rights](https://learn.microsoft.com/en-us/windows/win32/sysinfo/registry-key-security-and-access-rights). Generic rights are mapped by the object type to these concrete rights, so a generic label is not a primitive right stored in the descriptor [Microsoft Learn: Generic Access Rights](https://learn.microsoft.com/en-us/windows/win32/secauthz/generic-access-rights).

Inheritance follows the ordinary ACE flag rules: `CI` propagates to subkeys, `OI` is largely irrelevant to the registry's key hierarchy, `IO` marks an ACE that affects descendants only, and `NP` stops propagation at the next generation [Microsoft Learn: ACE Inheritance Rules](https://learn.microsoft.com/en-us/windows/win32/secauthz/ace-inheritance-rules). An inherited ACE that becomes effective on a subkey is the one evaluated; the parent's descriptor is not re-walked at access-check time. See [[inheritance]] and [[permission-evaluation]].

## SACLs, privileges and ownership

Reading or writing a key's SACL requires the `ACCESS_SYSTEM_SECURITY` access right, which the access-check algorithm grants only when the token holds the corresponding privilege (`SeSecurityPrivilege`) [Microsoft Learn: Registry Key Security and Access Rights](https://learn.microsoft.com/en-us/windows/win32/sysinfo/registry-key-security-and-access-rights); [Microsoft Learn: MS-DTYP Access Check Algorithm Pseudocode](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/4f1bbcbb-814a-4c70-a11e-2a5b8779a6f9). An administrator who needs access where the DACL does not allow it can enable `SeTakeOwnershipPrivilege` and open the key with `WRITE_OWNER` [Microsoft Learn: Registry Key Security and Access Rights](https://learn.microsoft.com/en-us/windows/win32/sysinfo/registry-key-security-and-access-rights). Privileges are local to the computer and are distinct from object rights [Microsoft Learn: Privileges](https://learn.microsoft.com/en-us/windows/win32/secauthz/privileges). Ownership grants implicit `READ_CONTROL` and `WRITE_DAC`, not full control — see [[ownership]].

## Group membership versus ACLs

A domain group affects registry access only through its SID in the token. Domain-local groups appear in tokens when authenticating in or against the resource domain, so remote evaluation from another context can miss them; Microsoft documents this general effective-access pitfall [Microsoft Learn: How to evaluate effective permissions for resources on remote computers](https://learn.microsoft.com/en-us/troubleshoot/windows-server/windows-security/access-checks-windows-apis-return-incorrect-results). SID history and deny-only SID attributes also change matching [Microsoft Learn: SID Attributes in an Access Token](https://learn.microsoft.com/en-us/windows/win32/secauthz/sid-attributes-in-an-access-token). For a conclusion about one principal and one key, use [[effective-permissions]] with a resource-aware context.

## Common misconceptions

- **"Registry permissions are stored in AD."** They are stored with the key by the registry resource manager; only AD object ACLs use `nTSecurityDescriptor` [Microsoft Learn: APIs for Working with Security Descriptors](https://learn.microsoft.com/en-us/windows/win32/ad/apis-for-working-with-security-descriptors).
- **"SACL reading is just another DACL read."** It requires `ACCESS_SYSTEM_SECURITY` and is privilege-gated [Microsoft Learn: Registry Key Security and Access Rights](https://learn.microsoft.com/en-us/windows/win32/sysinfo/registry-key-security-and-access-rights).

## Verification and defensive relevance

Registry Editor (Regedt32.exe) shows permissions for predefined keys via **Edit -> Permissions**, and the security-info APIs provide the same descriptor programmatically [Microsoft Learn: Registry Key Security and Access Rights](https://learn.microsoft.com/en-us/windows/win32/sysinfo/registry-key-security-and-access-rights). Review key ACLs under [[acl-auditing]] when they protect security configuration, and record whether findings are configured descriptors or observed effective results.

## Limitations — What this page does not tell you

This page does not describe Group Policy registry processing, policy versus preferences, ADMX/ADML storage, or which registry values a given setting writes. It does not calculate effective access for a principal, does not enumerate every version-dependent key default, and does not cover 32-bit versus 64-bit registry redirection beyond the flags noted in the source.

## Related concepts

Registry ACLs are [[security-descriptors]] evaluated by [[permission-evaluation]], propagated by [[inheritance]], and contrasted with [[ad-acls]] and [[file-folder-acls]] in [[where-permissions-exist]].
