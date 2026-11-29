---
title: "Windows Security Objects"
section: windows
slug: windows-security-objects
aliases: ["Securable Object", "Kernel Object Security"]
summary: "A securable object carries a security descriptor containing owner, primary group, DACL and SACL; this page covers which Windows object classes are securable, where their descriptors live and how they are accessed."
related:
  - security-descriptors
  - dacl
  - sacl
  - permission-evaluation
  - file-folder-acls
  - registry-acls
  - service-acls
  - windows-security-architecture
refs:
  - title: "Securable Objects"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/securable-objects"
    section: "Overview; object and function table"
    date: "2018-05-31"
  - title: "Security Descriptors"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/security-descriptors"
    section: "Security descriptor contents"
    date: "2025-07-08"
  - title: "File Security and Access Rights"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/fileio/file-security-and-access-rights"
    section: "Security descriptors; inheritance; generic mapping; backup and restore; EFS"
    date: "2025-07-09"
  - title: "Registry Key Security and Access Rights"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/sysinfo/registry-key-security-and-access-rights"
    section: "Valid access rights; descriptors; ACCESS_SYSTEM_SECURITY"
    date: "2018-05-31"
  - title: "Service Security and Access Rights"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/services/service-security-and-access-rights"
    section: "SCM and service access rights; default grants; version notes"
    date: "2018-05-31"
  - title: "Advanced security auditing FAQ"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/auditing/advanced-security-auditing-faq"
    section: "DACL vs SACL; global object access auditing"
    date: "2022-05-24"
---

## Overview

A securable object is any object that can have a security descriptor. All named Windows objects are securable, and some unnamed objects — processes, threads and access tokens — are too [Microsoft Learn: Securable Objects](https://learn.microsoft.com/en-us/windows/win32/secauthz/securable-objects). The descriptor contains owner and primary-group SIDs, a DACL controlling access, a SACL controlling auditing, and control bits [Microsoft Learn: Security Descriptors](https://learn.microsoft.com/en-us/windows/win32/secauthz/security-descriptors). The general descriptor model is canonicalized at [[security-descriptors]]; this page focuses on object classes, storage locations and access paths.

## Why this exists

The same authorization model spans files, registry keys, services, directory objects, printers, shares, pipes, synchronization objects, jobs, window stations and desktops, and processes/threads. That uniformity is why a SID in a [[security-tokens|token]] can be matched against many different kinds of objects — and why object ACLs and [[user-rights]] must still be reasoned about separately.

## Where the information resides

| Object class | Descriptor location | Documented access path |
|---|---|---|
| Files and directories | On NTFS volumes | `Get/SetNamedSecurityInfo`, Explorer *Security* tab |
| Registry keys | With the key, in registry hives | `RegGetKeySecurity`, `GetNamedSecurityInfo`, Registry Editor *Permissions* |
| Services and SCM | Service Control Manager database | `Query/SetServiceObjectSecurity`; configuration via `Query/ChangeServiceConfig[2]` |
| AD DS objects | Directory database | ADSI interfaces (see [[ad-acls]]) |
| Processes, threads, tokens | Kernel objects | `Get/SetKernelObjectSecurity` |

Sources: [Microsoft Learn: File Security and Access Rights](https://learn.microsoft.com/en-us/windows/win32/fileio/file-security-and-access-rights); [Microsoft Learn: Registry Key Security and Access Rights](https://learn.microsoft.com/en-us/windows/win32/sysinfo/registry-key-security-and-access-rights); [Microsoft Learn: Service Security and Access Rights](https://learn.microsoft.com/en-us/windows/win32/services/service-security-and-access-rights); [Microsoft Learn: Securable Objects](https://learn.microsoft.com/en-us/windows/win32/secauthz/securable-objects).

## How it works

When a caller requests access, the resource manager performs a check against the descriptor. The SRM compares ACE trustees with SIDs in the token: if the object has no DACL, access is granted; otherwise ACEs are examined in order until a matching deny for a requested right is found, allow ACEs collectively grant all requested rights, or the ACEs are exhausted and remaining rights are denied [Microsoft Learn: How AccessCheck Works — DACLs](https://learn.microsoft.com/en-us/windows/win32/secauthz/how-dacls-control-access-to-an-object). Disabled group SIDs are ignored. The full algorithm belongs to [[permission-evaluation]] and the distinction between configured ACEs and effective access to [[effective-permissions]].

Object-specific rights differ by class. Registry keys expose rights such as `KEY_SET_VALUE` and `KEY_CREATE_SUB_KEY` and do not support `SYNCHRONIZE`; files expose `FILE_READ_DATA`, `FILE_WRITE_DATA` and do support it [Microsoft Learn: Registry Key Security — rights table](https://learn.microsoft.com/en-us/windows/win32/sysinfo/registry-key-security-and-access-rights); [Microsoft Learn: File Security — rights](https://learn.microsoft.com/en-us/windows/win32/fileio/file-security-and-access-rights). Services have their own sets (`SERVICE_CHANGE_CONFIG`, `SERVICE_START`, `SERVICE_QUERY_STATUS`) in addition to standard rights [Microsoft Learn: Service Security and Access Rights — access rights](https://learn.microsoft.com/en-us/windows/win32/services/service-security-and-access-rights).

## Concrete example

An administrator grants a principal `SERVICE_CHANGE_CONFIG` on a service object. That is a descriptor change on the service, not a user-right assignment, a change to which account the service logs on as, or a change to what that account's token can reach in the filesystem. Those are four independent questions, each answered from a different store [Microsoft Learn: Service Security and Access Rights — remarks](https://learn.microsoft.com/en-us/windows/win32/services/service-security-and-access-rights).

## Misconceptions and caveats

- An empty DACL denies everyone; a NULL DACL allows everyone. A "no DACL" result is not the same as an empty list.
- NTFS and registry inheritance applies at object creation; moving or renaming does not reassign a default descriptor, and parent ACLs do not directly govern children — inheritance is ACE-based [Microsoft Learn: File Security — inheritance](https://learn.microsoft.com/en-us/windows/win32/fileio/file-security-and-access-rights).
- Shares have no SACLs, so share auditing is policy-driven rather than per-share SACL-driven [Microsoft Learn: Advanced security auditing FAQ — DACL vs SACL](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/auditing/advanced-security-auditing-faq).
- Reading or writing a SACL requires `ACCESS_SYSTEM_SECURITY`; EFS is a separate mechanism that encrypts files, not directories, and operates outside standard access control.
- Group Policy can deliver file, registry and service *security* — ACLs, not just values — and those ACLs can persist after the defining policy disappears.

## Verification / defensive relevance

Inspect descriptors with the class-appropriate API or UI, then compare with the effective access for a specific token. Examine both DACL and SACL when the question includes auditing. ACLs delivered by policy and ACLs edited directly both contribute to what is enforced.

## Limitations — What this page does not tell you

This page does not document SDDL syntax, the full list of access masks, AD-specific object ACEs and extended rights, or AdminSDHolder descriptor reappliers. It does not tell you the effective access for any particular principal without a token and a descriptor; see [[effective-permissions]]. Service version notes in the cited documentation include pre-Windows Server 2003 SP1 behavior that must not be generalized to current builds.

## Related concepts

[[security-descriptors]], [[dacl]], [[sacl]], [[ace]], [[permission-evaluation]], [[effective-permissions]], [[file-folder-acls]], [[registry-acls]], [[service-acls]], [[windows-security-architecture]], [[windows-auditing]]
