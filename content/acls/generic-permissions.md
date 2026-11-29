---
title: "Generic Permissions"
section: acls
slug: generic-permissions
aliases: ["GenericAll", "GenericRead", "GenericWrite", "GenericExecute"]
summary: "Generic rights are high-level placeholders that each object type maps to concrete rights; AD DS maps and stores them as specific rights rather than retaining the generic bits."
evidence: configured
related:
  - access-masks
  - specific-permissions
  - dacl
  - permission-evaluation
  - ace
refs:
  - title: "Generic Access Rights"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/generic-access-rights"
    section: "Constants; per-object mapping example"
    date: "2025-07-08; updated 2025-07-10"
  - title: "MS-ADTS 5.1.3.2 Access Rights"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/990fb975-ab31-4bc1-8b75-5da132cd4584"
    section: "Generic mapping; never-stored note"
    date: "Updated 2026-08-24"
  - title: "Access Mask Format"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/access-mask-format"
    section: "Bit layout; generic bits"
    date: "2018-05-31; updated 2025-04-15"
  - title: "ADS_RIGHTS_ENUM"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/api/iads/ne-iads-ads_rights_enum"
    section: "Constants; DS_GENERIC_* remarks"
    date: "2018-12-05; updated 2024-02-22"
  - title: "MS-DTYP 2.5.3.2 Access Check Algorithm Pseudocode"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/4f1bbcbb-814a-4c70-a11e-2a5b8779a6f9"
    section: "Requested mask handling"
    date: "Updated 2024-10-30"
---

## Overview

Windows defines four generic access rights — `GENERIC_READ` (0x80000000), `GENERIC_WRITE` (0x40000000), `GENERIC_EXECUTE` (0x20000000) and `GENERIC_ALL` (0x10000000) — as placeholders that each object type maps to its own concrete rights [Microsoft Learn: Generic Access Rights](https://learn.microsoft.com/en-us/windows/win32/secauthz/generic-access-rights) [Microsoft Learn: Access Mask Format](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-mask-format). In graphical tools these appear as broad labels such as "Full Control", "Read" or "Write"; in an [[access-masks|access mask]] they are single high bits. Their meaning is *not* universal.

## How generic mapping works

When a generic right is written into an AD DS ACE, the system maps it to the specific AD rights and **never stores the generic bit** in the descriptor [Microsoft Open Specs: MS-ADTS Access Rights](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/990fb975-ab31-4bc1-8b75-5da132cd4584):

| Generic right | Stored AD rights |
|---|---|
| `GR` | `RC \| LC \| RP \| LO` |
| `GW` | `RC \| WP \| VW` |
| `GX` | `RC \| LC` |
| `GA` | `DE \| RC \| WD \| WO \| CC \| DC \| DT \| RP \| WP \| LC \| LO \| CR \| VW` |

The same generic request maps differently for a file object — for example `GENERIC_READ` becomes `READ_CONTROL | SYNCHRONIZE | FILE_READ_DATA | FILE_READ_EA | FILE_READ_ATTRIBUTES` [Microsoft Learn: Generic Access Rights](https://learn.microsoft.com/en-us/windows/win32/secauthz/generic-access-rights). This is why "Full Control" on a directory object and "Full Control" on a folder are labels for different underlying right sets; see [[specific-permissions]] for the AD constants.

## Where the data lives and what it means for evaluation

A generic bit exists only transiently in a write request or a requested mask. Once mapped, an AD ACE holds concrete bits in `nTSecurityDescriptor` and is evaluated like any other ACE by the [[dacl]] walk [Microsoft Open Specs: MS-ADTS Access Rights](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/990fb975-ab31-4bc1-8b75-5da132cd4584) [Microsoft Open Specs: MS-DTYP Access Check Pseudocode](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/4f1bbcbb-814a-4c70-a11e-2a5b8779a6f9). Generic rights in an inheritable ACE are mapped when the inherited copy becomes effective on a child, using that child's mapping [Microsoft Learn: ACE Inheritance Rules](https://learn.microsoft.com/en-us/windows/win32/secauthz/ace-inheritance-rules). The mapped mask is **configured** data; what a principal can actually do still depends on token SIDs, deny ordering, integrity and other inputs to [[permission-evaluation]].

## Misconceptions and limitations

- **"`GENERIC_ALL` is stored as 0x10000000 in AD."** No — AD stores the 13 mapped rights listed above [Microsoft Open Specs: MS-ADTS Access Rights](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/990fb975-ab31-4bc1-8b75-5da132cd4584).
- **"Two objects showing Full Control have identical permissions."** The label can arise from explicit bits, inheritance or owner semantics; compare raw masks and flags instead.
- **"Generic mapping is a GUI feature."** It is part of the object-type semantics applied by the system and the access-check path, not a display convention [Microsoft Learn: Generic Access Rights](https://learn.microsoft.com/en-us/windows/win32/secauthz/generic-access-rights).

**What this page does not tell you:** it does not enumerate file/registry generic mappings beyond the illustrative example, list all SDDL right codes, determine the rights on any specific object, or state what a principal can effectively do. It does not cover validated writes or extended rights, whose bits are scoped by GUIDs on [[object-specific-permissions]] and [[guids-and-extended-rights]].

## Related concepts

[[access-masks]] · [[specific-permissions]] · [[dacl]] · [[ace]] · [[permission-evaluation]] · [[inheritance]]
