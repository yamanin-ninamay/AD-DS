---
title: "File and Folder ACLs"
section: acls
slug: file-folder-acls
aliases: ["NTFS Permissions", "Filesystem ACL", "Share Permissions"]
summary: "File and folder ACLs are security descriptors held by the filesystem resource manager, distinct from AD object ACLs and from group membership."
related:
  - ad-acls
  - permission-evaluation
  - effective-permissions
  - inheritance
  - where-permissions-exist
refs:
  - title: "File Security and Access Rights"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/fileio/file-security-and-access-rights"
    section: "Security descriptors; file access rights; inheritance; backup privileges"
    date: "2025-07-10"
  - title: "Generic Access Rights"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/generic-access-rights"
    section: "Constants; per-object mapping example"
    date: "2025-07-10"
  - title: "How to evaluate effective permissions for resources on remote computers"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/windows-security/access-checks-windows-apis-return-incorrect-results"
    section: "SMB shares and effective permissions"
    date: "2026-02-19"
  - title: "ACE Inheritance Rules"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/ace-inheritance-rules"
    section: "Inheritance flag matrix; generic mapping"
    date: "2025-03-12"
  - title: "Privileges"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/privileges"
    section: "Privileges versus access rights; local scope"
    date: "2025-04-15"
---

## Overview

Files and directories are securable objects. Their access is regulated by the same Windows access-control model used everywhere else: a token is compared with a security descriptor by an access check [Microsoft Learn: File Security and Access Rights](https://learn.microsoft.com/en-us/windows/win32/fileio/file-security-and-access-rights). What makes this page distinct from [[ad-acls]] is the namespace and the resource manager: the descriptor belongs to the filesystem object on the machine that hosts it, not to a directory object in AD DS. Group membership is a third thing again — it supplies SIDs to the token, not rights on the file.

## Where the descriptor lives

A security descriptor can be supplied when a file or directory is created; passing `NULL` gives the object a default descriptor whose ACLs are inherited from the parent directory. A default descriptor is assigned only at creation, not when an object is renamed or moved [Microsoft Learn: File Security and Access Rights](https://learn.microsoft.com/en-us/windows/win32/fileio/file-security-and-access-rights). Descriptors are read and written through `GetNamedSecurityInfo`/`GetSecurityInfo` and `SetNamedSecurityInfo`/`SetSecurityInfo`; the filesystem resource manager stores them with the object. They are **not** stored in `nTSecurityDescriptor` in AD DS, and changing a directory object's ACL has no direct effect on a file server's DACL.

## Rights and evaluation

Valid file and directory rights include the standard rights `DELETE`, `READ_CONTROL`, `WRITE_DAC`, `WRITE_OWNER`, and `SYNCHRONIZE`, plus file-specific rights such as `FILE_READ_DATA` and `FILE_WRITE_DATA`. Generic rights map differently here than in AD DS: `FILE_GENERIC_READ`, for example, combines `FILE_READ_ATTRIBUTES`, `FILE_READ_DATA`, `FILE_READ_EA`, `STANDARD_RIGHTS_READ`, and `SYNCHRONIZE` [Microsoft Learn: File Security and Access Rights](https://learn.microsoft.com/en-us/windows/win32/fileio/file-security-and-access-rights); [Microsoft Learn: Generic Access Rights](https://learn.microsoft.com/en-us/windows/win32/secauthz/generic-access-rights). At access time Windows compares the requested rights and the thread's token with the object's descriptor and returns a handle if the comparison does not prohibit the request [Microsoft Learn: File Security and Access Rights](https://learn.microsoft.com/en-us/windows/win32/fileio/file-security-and-access-rights). The detailed decision procedure is [[permission-evaluation]].

By default, authorization is controlled strictly by the ACL in the descriptor of the object being accessed; the parent's descriptor is not consulted at access-check time. Parent ACLs matter earlier, when inheritable ACEs are copied to children — see [[inheritance]] [Microsoft Learn: File Security and Access Rights](https://learn.microsoft.com/en-us/windows/win32/fileio/file-security-and-access-rights).

## Share permissions are a separate layer

For SMB resources, share-level permissions and filesystem-level permissions both participate. Microsoft documents that effective-access evaluation can display which layer limits access and that Windows Server 2012 R2 added a resource-server-aware Authz interface for this purpose [Microsoft Learn: How to evaluate effective permissions for resources on remote computers](https://learn.microsoft.com/en-us/troubleshoot/windows-server/windows-security/access-checks-windows-apis-return-incorrect-results). The exact combination rule is stated only in general terms in the source consulted; do not assume a specific formula without checking SMB share documentation. This is one reason [[effective-permissions]] must name the requested right and evaluation context.

## Group membership, privileges and ownership

A domain group becomes relevant only through its SID appearing in the token; membership in AD DS is not itself a file permission. SID history can add an old SID to that token, and token attributes can disable a SID for allows or mark it deny-only [Microsoft Learn: SID Attributes in an Access Token](https://learn.microsoft.com/en-us/windows/win32/secauthz/sid-attributes-in-an-access-token). Privileges are different again: `SeBackupPrivilege` and `SeRestorePrivilege` can override normal file security for backup applications using backup semantics flags, and privileges are local to the computer, not granted by domain membership [Microsoft Learn: File Security and Access Rights](https://learn.microsoft.com/en-us/windows/win32/fileio/file-security-and-access-rights); [Microsoft Learn: Privileges](https://learn.microsoft.com/en-us/windows/win32/secauthz/privileges). Ownership supplies implicit `READ_CONTROL` and `WRITE_DAC`, not unrestricted data access — see [[ownership]].

## Common misconceptions

- **"Denying `GENERIC_WRITE` denies only write access."** For files, `GENERIC_READ` and `GENERIC_WRITE` mappings both include `SYNCHRONIZE`, so a generic deny can block a seemingly unrelated request; Microsoft recommends explicit allow ACEs instead [Microsoft Learn: File Security and Access Rights](https://learn.microsoft.com/en-us/windows/win32/fileio/file-security-and-access-rights).
- **"A NULL DACL means nobody can access the file."** A NULL DACL grants all access, while an empty present DACL denies all — see [[common-misconceptions]] [Microsoft Learn: Null DACLs and Empty DACLs](https://learn.microsoft.com/en-us/windows/win32/secauthz/null-dacls-and-empty-dacls).

## Verification and defensive relevance

Read descriptors with `Get-Acl` or the documented security-info APIs; render SDDL to see ACE order, `P`/`AR`/`AI` flags and owner. Evaluate specific principals with the Effective Access tooling in a context that reflects the hosting server, and compare configuration against [[acl-auditing]] findings. Keep AD DS object ACLs and share permissions as separate evidence items.

## Limitations — What this page does not tell you

This page does not document the exact share-plus-NTFS composition formula, does not enumerate all file rights constants, does not cover EFS encryption or BitLocker, does not describe Group Policy registry or preference processing, and does not calculate access for a specific principal. It does not provide administrative procedures for changing share permissions.

## Related concepts

File ACLs use [[security-descriptors]] and [[inheritance]], are evaluated by [[permission-evaluation]], and are compared with [[ad-acls]] in [[where-permissions-exist]].
