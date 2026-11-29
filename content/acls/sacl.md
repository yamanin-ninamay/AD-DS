---
title: "SACL"
section: acls
slug: sacl
aliases: ["System Access Control List", "Audit ACE"]
summary: "The SACL selects which access attempts are audited and carries mandatory-label and central-policy metadata; it does not grant or deny access."
evidence: configured
related:
  - dacl
  - acl-fundamentals
  - ace-types
  - permission-evaluation
  - windows-auditing
refs:
  - title: "ACE Strings"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/ace-strings"
    section: "ACE type table; resource-attribute examples"
    date: "2023-02-21; updated 2025-03-12"
  - title: "Mandatory Integrity Control"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/mandatory-integrity-control"
    section: "Integrity labels; mandatory policy"
    date: "2025-07-08; updated 2025-07-10"
  - title: "MS-DTYP 2.5.3.2 Access Check Algorithm Pseudocode"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/4f1bbcbb-814a-4c70-a11e-2a5b8779a6f9"
    section: "SeSecurityPrivilege branch; CAP intersection"
    date: "Updated 2024-10-30"
  - title: "Access Mask Format"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/access-mask-format"
    section: "Bit layout; ACCESS_SYSTEM_SECURITY"
    date: "2018-05-31; updated 2025-04-15"
  - title: "Security Descriptor String Format"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/security-descriptor-string-format"
    section: "S: component and flags"
    date: "2025-07-08; updated 2025-07-10"
---

## Overview

The system access control list (SACL) is the auditing list within a [[security-descriptors|security descriptor]]. Its system-audit ACEs specify which access attempts by which trustees should generate security events when audit policy is enabled; they do **not** allow or deny access. The [[dacl]] performs authorization, the SACL selects what to record [Microsoft Learn: Access Control Entries](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-control-entries). The SACL is **configured** data; whether an event is actually written is an **observed** outcome that also depends on audit policy and the event-log subsystem ([[windows-auditing]]).

## Where the data lives and how it works

On an AD DS object, the SACL is part of the `nTSecurityDescriptor` attribute; on files and registry keys it is stored with the object by the resource manager. Reading it requires the `ACCESS_SYSTEM_SECURITY` right, which the access-check algorithm grants only when the token holds `SeSecurityPrivilege` — a different requirement from reading a DACL, which needs `READ_CONTROL` [Microsoft Learn: Access Mask Format](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-mask-format) [Microsoft Open Specs: MS-DTYP Access Check Pseudocode](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/4f1bbcbb-814a-4c70-a11e-2a5b8779a6f9). In SDDL the SACL is the `S:` section, with flags such as `AI` and `P` mirroring DACL inheritance control [Microsoft Learn: Security Descriptor String Format](https://learn.microsoft.com/en-us/windows/win32/secauthz/security-descriptor-string-format).

The SACL is more than a list of audit ACEs:

| SACL content | Purpose |
|---|---|
| System-audit ACE (`AU` in SDDL) | Record successful and/or failed access attempts for a trustee |
| System-audit object ACE (`AL`/`OU` variants) | Scope auditing to an AD class, attribute, property set or extended right via GUIDs |
| Mandatory label ACE (`ML`) | Carry the object's integrity level, evaluated **before** the DACL |
| Resource attribute ACE (`RA`) and scoped policy ID (`SP`) | Supply claims and central access policy metadata |

[Microsoft Learn: ACE Strings](https://learn.microsoft.com/en-us/windows/win32/secauthz/ace-strings) [Microsoft Learn: Object-specific ACEs](https://learn.microsoft.com/en-us/windows/win32/secauthz/object-specific-aces). An object without an explicit integrity label is treated as **Medium**; the mandatory label's mask specifies `NO_WRITE_UP`, `NO_READ_UP` or `NO_EXECUTE_UP` behavior for lower-integrity callers, and a DACL allow cannot overcome a mandatory policy denial [Microsoft Learn: Mandatory Integrity Control](https://learn.microsoft.com/en-us/windows/win32/secauthz/mandatory-integrity-control). After the DACL check, `AccessCheck` optionally applies a central access policy from the SACL, intersecting granted rights with the policy result [Microsoft Open Specs: MS-DTYP Access Check Pseudocode](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/4f1bbcbb-814a-4c70-a11e-2a5b8779a6f9).

Mandatory label, `RA` and `SP` ACE types are version-dependent: `ML` and callback (`XA`/`XD`) ACEs are absent on older systems, `RA`/`SP` appeared with Windows 7 / Server 2008 R2, and `FL` with Server 2016 / Windows 10 1607 [Microsoft Learn: ACE Strings](https://learn.microsoft.com/en-us/windows/win32/secauthz/ace-strings). Audit ACEs on AD objects follow the same inheritance flag mechanics as DACL ACEs; see [[inheritance]] and [[ace-types]].

## Misconceptions and limitations

- **"The SACL is just the auditing half of the DACL."** It also carries mandatory labels and CAP metadata that affect the access-check result itself [Microsoft Learn: ACE Strings](https://learn.microsoft.com/en-us/windows/win32/secauthz/ace-strings).
- **"An audit ACE means an event is being generated now."** It means the descriptor requests auditing; enabling the relevant audit policy and the event log path are prerequisites.
- **"Reading a SACL is as easy as reading a DACL."** It is privilege-gated by `SeSecurityPrivilege` / `ACCESS_SYSTEM_SECURITY` [Microsoft Open Specs: MS-DTYP Access Check Pseudocode](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/4f1bbcbb-814a-4c70-a11e-2a5b8779a6f9).

**What this page does not tell you:** it does not enumerate SDDL ACE field syntax, explain the conditional-ACE expression language, define the access-mask bits, or describe how to configure audit policy and subscribe to specific event IDs. It does not report the SACL of any object or the integrity level of any token, and it does not specify the claim-issuance or CAP authoring workflow. Core expression semantics are on [[ace-types]], mask layout on [[access-masks]], result semantics on [[permission-evaluation]].

## Related concepts

[[acl-fundamentals]] · [[dacl]] · [[security-descriptors]] · [[ace-types]] · [[permission-evaluation]] · [[windows-auditing]]
