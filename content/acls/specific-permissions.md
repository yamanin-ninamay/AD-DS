---
title: "Specific Permissions"
section: acls
slug: specific-permissions
aliases: ["Specific Rights", "Standard Rights"]
summary: "The concrete access-mask bits used by AD DS — standard rights plus directory-service rights such as RP, WP, CC and CR — and the conditions under which they take effect."
evidence: configured
related:
  - access-masks
  - generic-permissions
  - object-specific-permissions
  - ad-acls
  - permission-evaluation
refs:
  - title: "ADS_RIGHTS_ENUM"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/api/iads/ne-iads-ads_rights_enum"
    section: "Constants; Remarks"
    date: "2018-12-05; updated 2024-02-22"
  - title: "MS-ADTS 5.1.3.2 Access Rights"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/990fb975-ab31-4bc1-8b75-5da132cd4584"
    section: "AD access-mask bits; never-stored note; LO heuristic"
    date: "Updated 2026-08-24"
  - title: "Access Mask Format"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/access-mask-format"
    section: "Bit layout"
    date: "2018-05-31; updated 2025-04-15"
  - title: "Control Access Rights (AD DS)"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/ad/control-access-rights"
    section: "Three uses; validated writes"
    date: "2018-05-31; updated 2025-03-11"
  - title: "Privileges"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/privileges"
    section: "Privilege vs access rights; local scope"
    date: "2018-05-31; updated 2025-04-15"
---

## Overview

Specific permissions are the concrete bits of an [[access-masks|access mask]] after generic mapping. AD DS combines the Windows standard rights with a set of directory-service rights; these are the values actually stored in ACEs on `nTSecurityDescriptor` [Microsoft Learn: ADS_RIGHTS_ENUM](https://learn.microsoft.com/en-us/windows/win32/api/iads/ne-iads-ads_rights_enum) [Microsoft Open Specs: MS-ADTS Access Rights](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/990fb975-ab31-4bc1-8b75-5da132cd4584). They are **configured** policy, not an effective-access result.

## AD DS right set

| SDDL code | Value | Meaning |
|---|---|---|
| `CC` | 0x1 | Create Child |
| `DC` | 0x2 | Delete Child |
| `LC` | 0x4 | List Contents / List Children |
| `VW` / `SELF` | 0x8 | Validated write (requires a GUID) |
| `RP` | 0x10 | Read Property |
| `WP` | 0x20 | Write Property |
| `DT` | 0x40 | Delete Tree |
| `LO` | 0x80 | List Object |
| `CR` | 0x100 | Control Access (extended right; requires a GUID) |
| `DE` | 0x10000 | Delete |
| `RC` | 0x20000 | Read Control — read the security descriptor |
| `WD` | 0x40000 | Write DACL |
| `WO` | 0x80000 | Write Owner |

[Microsoft Learn: ADS_RIGHTS_ENUM](https://learn.microsoft.com/en-us/windows/win32/api/iads/ne-iads-ads_rights_enum) [Microsoft Open Specs: MS-ADTS Access Rights](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/990fb975-ab31-4bc1-8b75-5da132cd4584). Bits marked `X` in the MS-ADTS AD mask diagram are ignored in AD DACLs. The `CR` and `VW` bits are incomplete without an `ObjectType` GUID: they identify a control access right or validated write defined as a `controlAccessRight` object in the Configuration partition [Microsoft Learn: Control Access Rights (AD DS)](https://learn.microsoft.com/en-us/windows/win32/ad/control-access-rights); see [[object-specific-permissions]].

## How the bits behave

Specific rights accumulate during the DACL walk: an ACE granting `RP` to one group and an ACE granting `WP` to another yields read and write for a principal in both groups; the deny and stop conditions still apply [Microsoft Learn: Interaction Between Threads and Securable Objects](https://learn.microsoft.com/en-us/windows/win32/secauthz/interaction-between-threads-and-securable-objects). `RC`, `WD` and `WO` are security-descriptor rights: reading the descriptor, modifying the DACL and taking ownership respectively. Ownership also carries implicit `READ_CONTROL` and `WRITE_DAC` in the access-check algorithm unless an Owner Rights SID is present [Microsoft Open Specs: MS-DTYP Access Check Pseudocode](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/4f1bbcbb-814a-4c70-a11e-2a5b8779a6f9).

`DS_LIST_OBJECT` is version-dependent: MS-ADTS states it is not enforced by default and requires `fDoListObject` in `dSHeuristics` to be TRUE, while `ADS_RIGHTS_ENUM` notes the right is ignored when the third character of `dSHeuristics` is `0` or unset [Microsoft Open Specs: MS-ADTS Access Rights](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/990fb975-ab31-4bc1-8b75-5da132cd4584) [Microsoft Learn: ADS_RIGHTS_ENUM](https://learn.microsoft.com/en-us/windows/win32/api/iads/ne-iads-ads_rights_enum). Verify the heuristic before attributing visibility behavior to `LO`.

Specific ACL rights are not **user rights/privileges**. Privileges are system-wide capabilities on a local computer (for example, backup or logon rights), assigned through local security policy or Group Policy and carried in the token; ACL rights are entries on a specific object [Microsoft Learn: Privileges](https://learn.microsoft.com/en-us/windows/win32/secauthz/privileges). A file's `FILE_*` rights belong to a different namespace and cannot be translated into `RP`/`WP` on a directory object [Microsoft Learn: ADS_RIGHTS_ENUM](https://learn.microsoft.com/en-us/windows/win32/api/iads/ne-iads-ads_rights_enum).

## Misconceptions and limitations

- **"Full Control is a primitive bit."** On AD DS it is the mapped bundle of `GA` shown on [[generic-permissions]]; generic bits are never stored [Microsoft Open Specs: MS-ADTS Access Rights](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/990fb975-ab31-4bc1-8b75-5da132cd4584).
- **"`CR` alone grants an extended right."** The bit must be paired with the GUID of a control access right [Microsoft Learn: Control Access Rights (AD DS)](https://learn.microsoft.com/en-us/windows/win32/ad/control-access-rights).

**What this page does not tell you:** it does not enumerate extended rights or their GUID values ([[guids-and-extended-rights]]), file/registry rights, all SDDL field syntax, or the exact AD object-type evaluation algorithm. It does not state the rights on any object or determine a principal's effective access; that requires token and evaluation context ([[permission-evaluation]], [[effective-permissions]]).

## Related concepts

[[access-masks]] · [[generic-permissions]] · [[object-specific-permissions]] · [[ad-acls]] · [[permission-evaluation]] · [[guids-and-extended-rights]]
