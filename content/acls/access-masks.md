---
title: "Access Masks"
section: acls
slug: access-masks
aliases: ["Access Mask", "Access Rights", "Generic Mapping"]
summary: "The access mask is the 32-bit value inside an ACE that encodes object-specific, standard and generic rights; this page explains its layout, AD's generic mapping and how masks behave in an access check."
evidence: configured
related:
  - ace
  - generic-permissions
  - specific-permissions
  - object-specific-permissions
  - permission-evaluation
refs:
  - title: "Access Mask Format"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/access-mask-format"
    section: "Bit layout; ACCESS_SYSTEM_SECURITY"
    date: "2018-05-31; updated 2025-04-15"
  - title: "Generic Access Rights"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/generic-access-rights"
    section: "Constants; per-object mapping example"
    date: "2025-07-08; updated 2025-07-10"
  - title: "MS-ADTS 5.1.3.2 Access Rights"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/990fb975-ab31-4bc1-8b75-5da132cd4584"
    section: "AD access-mask bits; generic mapping; LO heuristic"
    date: "Updated 2026-08-24"
  - title: "ADS_RIGHTS_ENUM"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/api/iads/ne-iads-ads_rights_enum"
    section: "Constants; Remarks on ObjectType/GUIDs"
    date: "2018-12-05; updated 2024-02-22"
  - title: "MS-DTYP 2.5.3.2 Access Check Algorithm Pseudocode"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/4f1bbcbb-814a-4c70-a11e-2a5b8779a6f9"
    section: "Requested mask handling; ACCESS_SYSTEM_SECURITY"
    date: "Updated 2024-10-30"
---

## Overview

Every ACE in a Windows ACL carries a 32-bit **access mask**: a set of bits describing the rights the ACE allows, denies or audits. The layout is shared by all securable objects, but the meaning of the low bits is object-type-specific. AD DS defines its own set of directory service rights; files use `FILE_*` rights and registry keys use `KEY_*` rights [Microsoft Learn: Access Mask Format](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-mask-format) [Microsoft Learn: ADS_RIGHTS_ENUM](https://learn.microsoft.com/en-us/windows/win32/api/iads/ne-iads-ads_rights_enum). A mask is **configured data** when stored in an ACE and a **request** when supplied to an access check; it is not itself an effective permission.

## Why this exists

The same ACL engine must serve objects with very different operations: reading a directory attribute, appending to a file, starting a service. A fixed 32-bit layout with an object-specific region, a standard region and generic placeholders lets one evaluator handle all of them while each resource manager assigns meaning to the low bits [Microsoft Learn: Access Mask Format](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-mask-format).

## Technical definition: bit layout

| Bits | Region | Contents |
|---|---|---|
| Low 16 | Object-specific | AD: `CC` 0x1, `DC` 0x2, `LC` 0x4, `VW`/`SELF` 0x8, `RP` 0x10, `WP` 0x20, `DT` 0x40, `LO` 0x80, `CR` 0x100 |
| Next 8 | Standard | `DE` 0x10000, `RC` 0x20000, `WD` 0x40000, `WO` 0x80000 |
| High 4 | Generic | `GENERIC_READ` 0x80000000, `GENERIC_WRITE` 0x40000000, `GENERIC_EXECUTE` 0x20000000, `GENERIC_ALL` 0x10000000 |

[Microsoft Learn: Access Mask Format](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-mask-format) [Microsoft Learn: Generic Access Rights](https://learn.microsoft.com/en-us/windows/win32/secauthz/generic-access-rights) [Microsoft Open Specs: MS-ADTS Access Rights](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/990fb975-ab31-4bc1-8b75-5da132cd4584) [Microsoft Learn: ADS_RIGHTS_ENUM](https://learn.microsoft.com/en-us/windows/win32/api/iads/ne-iads-ads_rights_enum). `ACCESS_SYSTEM_SECURITY` is the right to read or write the SACL; it is not stored in the DACL as an ordinary right but is short-circuited in the access check when the token holds `SeSecurityPrivilege` [Microsoft Learn: Access Mask Format](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-mask-format) [Microsoft Open Specs: MS-DTYP Access Check Pseudocode](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/4f1bbcbb-814a-4c70-a11e-2a5b8779a6f9).

## Where masks are stored and how they are interpreted

Masks appear inside ACEs in `nTSecurityDescriptor` for AD DS objects, or in a file/registry/service descriptor for resource objects. They also appear in the *requested* mask passed to `AccessCheck`, where generic bits are mapped to the object's concrete rights before evaluation. On AD objects, generic bits are **never stored**: at write time they are mapped as follows [Microsoft Open Specs: MS-ADTS Access Rights](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/990fb975-ab31-4bc1-8b75-5da132cd4584):

| Generic right | AD mapping |
|---|---|
| `GR` (Generic Read) | `RC \| LC \| RP \| LO` |
| `GW` (Generic Write) | `RC \| WP \| VW` |
| `GX` (Generic Execute) | `RC \| LC` |
| `GA` (Generic All) | `DE \| RC \| WD \| WO \| CC \| DC \| DT \| RP \| WP \| LC \| LO \| CR \| VW` |

For file objects the mapping differs — for example `GENERIC_READ` maps to `READ_CONTROL | SYNCHRONIZE | FILE_READ_DATA | FILE_READ_EA | FILE_READ_ATTRIBUTES` [Microsoft Learn: Generic Access Rights](https://learn.microsoft.com/en-us/windows/win32/secauthz/generic-access-rights). This is why "Full Control" on a directory object and "Full Control" on a folder are not the same set of bits, and why a GUI label cannot be treated as a primitive right ([[generic-permissions]]).

## AD-specific rights in detail

`CC` (Create Child) and `DC` (Delete Child) govern child creation/deletion; `LC` (List Contents/Children) and `LO` (List Object) govern visibility; `RP`/`WP` govern attribute reads and writes; `DT` deletes a subtree; `CR` (Control Access) is the bit used with extended-right GUIDs; `VW` (validated write, also shown as `SELF`) is used with validated-write GUIDs [Microsoft Learn: ADS_RIGHTS_ENUM](https://learn.microsoft.com/en-us/windows/win32/api/iads/ne-iads-ads_rights_enum) [Microsoft Open Specs: MS-ADTS Access Rights](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/990fb975-ab31-4bc1-8b75-5da132cd4584). Bits marked `X` in MS-ADTS's AD mask diagram are ignored in AD DACLs.

`DS_LIST_OBJECT` is a version-dependent exception: MS-ADTS states it is not enforced by default and requires the `fDoListObject` heuristic in `dSHeuristics` to be TRUE; `ADS_RIGHTS_ENUM` likewise says the right is ignored when the third character of `dSHeuristics` is `0` or unset [Microsoft Open Specs: MS-ADTS Access Rights](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/990fb975-ab31-4bc1-8b75-5da132cd4584) [Microsoft Learn: ADS_RIGHTS_ENUM](https://learn.microsoft.com/en-us/windows/win32/api/iads/ne-iads-ads_rights_enum). Do not assume visibility behavior from the mere presence of an `LO` bit.

## How masks interact with evaluation

During the ACE walk, allow masks **accumulate**: separate ACEs granting read and write produce read+write; a matching deny for any requested right terminates the request; missing rights after the last ACE produce implicit deny [Microsoft Learn: Interaction Between Threads and Securable Objects](https://learn.microsoft.com/en-us/windows/win32/secauthz/interaction-between-threads-and-securable-objects) [Microsoft Learn: How AccessCheck Works](https://learn.microsoft.com/en-us/windows/win32/secauthz/how-dacls-control-access-to-an-object). `MAXIMUM_ALLOWED` mode instead returns the accumulated rights minus denied rights, but Microsoft discourages relying on it for verification; request the specific right under test [Microsoft Open Specs: MS-DTYP Access Check Pseudocode](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/4f1bbcbb-814a-4c70-a11e-2a5b8779a6f9). The owner's implied `READ_CONTROL`/`WRITE_DAC` and the SACL's central access policy intersection are additional mask-level behaviors described on [[permission-evaluation]].

When an inheritable ACE becomes effective on a child, generic rights in its mask are mapped to that child's specific rights; an inherit-only copy keeps generic bits unmapped for the next generation [Microsoft Learn: ACE Inheritance Rules](https://learn.microsoft.com/en-us/windows/win32/secauthz/ace-inheritance-rules). This means the numeric mask visible on a child ACE may differ from the parent's even though the ACE was inherited.

## Common misconceptions

- **"Generic bits are stored in the descriptor."** AD maps them to concrete rights at write time and never stores them [Microsoft Open Specs: MS-ADTS Access Rights](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/990fb975-ab31-4bc1-8b75-5da132cd4584).
- **"A mask alone tells you what a principal can do."** It must be combined with ACE type, trustee SID, GUID scope, token SIDs and evaluation order ([[dacl]]).
- **"Full Control is a single primitive right."** It is a bundle of mapped specific rights, and two objects can show the same label with different underlying bits [Microsoft Learn: Generic Access Rights](https://learn.microsoft.com/en-us/windows/win32/secauthz/generic-access-rights).

## Defensive / administrative relevance and verification

Compare raw mask values rather than GUI labels; resolve object-specific bits with their GUIDs on [[object-specific-permissions]]; and note that reading SACL-related access requires `ACCESS_SYSTEM_SECURITY`. Verify a right by requesting that right for a real token rather than by inspecting the mask alone ([[effective-permissions]]).

## Limitations — What this page does not tell you

This page does not enumerate file-system or registry-specific rights, SDDL shorthand for every constant, the full AD object-type evaluation algorithm, or individual extended-right GUID values ([[guids-and-extended-rights]]). It does not report the mask on any concrete object, does not describe how claims or central access policy rules are authored, and does not determine what a specific principal can do — only how the bits are structured and mapped.

## Related concepts

[[ace]] · [[generic-permissions]] · [[specific-permissions]] · [[object-specific-permissions]] · [[permission-evaluation]] · [[guids-and-extended-rights]]
