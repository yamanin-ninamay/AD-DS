---
title: "ACE"
section: acls
slug: ace
aliases: ["Access Control Entry"]
summary: "An ACE is one entry in an ACL: a trustee SID, an access mask, a type, inheritance flags and — for AD DS — object GUIDs; this page explains its anatomy and how it is interpreted."
evidence: configured
related:
  - acl-fundamentals
  - dacl
  - access-masks
  - ace-types
  - guids-and-extended-rights
refs:
  - title: "Access Control Entries"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/access-control-entries"
    section: "Types of ACEs; common fields"
    date: "2025-07-08; updated 2025-07-10"
  - title: "Object-specific ACEs"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/object-specific-aces"
    section: "ObjectType/InheritedObjectType; revision note"
    date: "2018-05-31; updated 2025-03-12"
  - title: "ACE Strings"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/ace-strings"
    section: "Field format; ACE type/flag/rights tables"
    date: "2023-02-21; updated 2025-03-12"
  - title: "ACE Inheritance Rules"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/ace-inheritance-rules"
    section: "Inheritance matrix; generic mapping; InheritedObjectType"
    date: "2018-05-31; updated 2025-03-12"
  - title: "MS-DTYP Conditional ACEs"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/10dc22eb-788d-4343-b556-0b6969fe58ca"
    section: "CALLBACK ACE definition; magic bytes"
    date: "Updated 2024-10-30"
  - title: "MS-ADTS 5.1.3.2 Access Rights"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/990fb975-ab31-4bc1-8b75-5da132cd4584"
    section: "AD access-mask bits; generic mapping"
    date: "Updated 2026-08-24"
---

## Overview

An access control entry (ACE) is a single statement inside an ACL. Its fields say *who* (a trustee [[sids|SID]]), *what* (an [[access-masks|access mask]]), *in which direction* (allow, deny or audit, determined by the ACE type), and *where else it applies* (inheritance flags). For AD DS objects, object-specific ACEs add GUID fields that scope the statement to a class, attribute, property set, extended right or validated write [Microsoft Learn: Access Control Entries](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-control-entries) [Microsoft Learn: Object-specific ACEs](https://learn.microsoft.com/en-us/windows/win32/secauthz/object-specific-aces). An ACE is **configured** data; the decision made from it is **effective access** ([[permission-evaluation]]).

## Why this exists

The access-control model needs a compact, uniform unit that can express policy for many trustees and operations, be serialized for storage and transport, and be evaluated by a deterministic algorithm. The ACE is that unit. Because ACLs are lists of ACEs rather than sets, the position of an ACE in the list is part of its meaning [Microsoft Learn: Order of ACEs in a DACL](https://learn.microsoft.com/en-us/windows/win32/secauthz/order-of-aces-in-a-dacl).

## Technical definition and fields

| Field | Role |
|---|---|
| ACE type | Access-allowed, access-denied, system-audit, object-specific variants, callback/conditional, mandatory-label, resource-attribute |
| ACE header flags | Inheritance control: `OI`, `CI`, `NP`, `IO`, `ID` |
| Trustee SID | The principal, group or special identity the entry applies to |
| Access mask | 32-bit set of requested/allowed/denied/audited rights |
| `ObjectType` GUID (object-specific ACEs) | Child class, property/property set, extended right or validated write |
| `InheritedObjectType` GUID | Restricts which child object class may inherit the ACE |
| Application data (callback ACEs) | Conditional expression or application-specific data |

[Microsoft Learn: Access Control Entries](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-control-entries) [Microsoft Learn: ACE Strings](https://learn.microsoft.com/en-us/windows/win32/secauthz/ace-strings). Any ACL containing object-specific ACEs must use revision `ACL_REVISION_DS`; ordinary securable objects support only the basic allow, deny and audit types, while directory service objects add `ACCESS_ALLOWED_OBJECT_ACE_TYPE`, `ACCESS_DENIED_OBJECT_ACE_TYPE` and `SYSTEM_AUDIT_OBJECT_ACE_TYPE` [Microsoft Learn: Object-specific ACEs](https://learn.microsoft.com/en-us/windows/win32/secauthz/object-specific-aces).

## Where the data lives and how it is rendered

ACEs are stored inside the DACL or SACL of a [[security-descriptors|security descriptor]] — in AD DS, within `nTSecurityDescriptor` on each object; elsewhere, in the resource manager's descriptor. In SDDL an ACE appears inside `D:` or `S:` as `(type;flags;rights;object_guid;inherit_object_guid;account_sid;resource_attribute)`, which is the most compact way to inspect type, flags and GUIDs together [Microsoft Learn: ACE Strings](https://learn.microsoft.com/en-us/windows/win32/secauthz/ace-strings). For example `OA;CI;RP;bf967aba-0de6-11d0-a285-00aa003049e2;;S-1-5-21-...` denotes an object-specific allow of Read Property to a SID, scoped to the class identified by the object GUID.

## How it works during evaluation

During an access check, the system compares the ACE's trustee SID to the enabled SIDs in the [[security-tokens|token]]; SID attributes matter — a group SID without `SE_GROUP_ENABLED` is ignored except for deny ACEs when `SE_GROUP_USE_FOR_DENY_ONLY` is set [Microsoft Learn: SID Attributes in an Access Token](https://learn.microsoft.com/en-us/windows/win32/secauthz/sid-attributes-in-an-access-token). For a DACL ACE, the outcome depends on the requested mask and the walk's stop conditions, described on [[dacl]]; an SACL ACE selects auditing if the requested access matches its mask and success/failure flags [Microsoft Learn: How AccessCheck Works](https://learn.microsoft.com/en-us/windows/win32/secauthz/how-dacls-control-access-to-an-object).

Object-specific ACEs add a second dimension: the mask bits `CR` (control access) and `VW` (validated write) only have meaning when paired with an `ObjectType` GUID, which is resolved against `controlAccessRight` objects in the Configuration partition — see [[guids-and-extended-rights]] and [[object-specific-permissions]] [Microsoft Learn: Control Access Rights (AD DS)](https://learn.microsoft.com/en-us/windows/win32/ad/control-access-rights). MS-DTYP's generic object-tree algorithm treats a grant on a parent node as satisfying descendant requests, but Microsoft explicitly notes that AD has its own checking rules (MS-ADTS §3.1.1.4.3) [Microsoft Open Specs: MS-DTYP Access Check Pseudocode](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/4f1bbcbb-814a-4c70-a11e-2a5b8779a6f9).

## Inheritance and transformation

Inheritance flags decide whether an ACE is copied to children and whether the copy is effective on the child: `OI` targets noncontainer children, `CI` targets containers, `NP` stops propagation after one generation, `IO` makes the ACE inherit-only, and `ID` marks an ACE that was inherited [Microsoft Learn: ACE Inheritance Rules](https://learn.microsoft.com/en-us/windows/win32/secauthz/ace-inheritance-rules). When an inherited ACE becomes effective on a child, generic rights are mapped to that child's specific rights and placeholder SIDs such as Creator Owner are substituted; inherit-only copies retain generic data for the next generation, so one parent ACE can yield two child ACEs [Microsoft Learn: ACE Inheritance Rules](https://learn.microsoft.com/en-us/windows/win32/secauthz/ace-inheritance-rules). Creator Owner/GROUP and Principal Self are special identities handled during inheritance or access-check time, not ordinary groups [Microsoft Learn: Special Identity Groups](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-special-identities-groups). Full mechanics are on [[inheritance]].

## Callback and conditional ACEs

A callback ACE (`XA`, `XD`, `XU`, …) carries application data. A *conditional ACE* is a callback ACE whose first four `ApplicationData` bytes are `0x61 0x72 0x74 0x78`, followed by an expression evaluated during the access check; the expression language supports claims such as `@User.Title` and `@Resource.Project`, `Member_of{SIDs}`, comparisons and boolean operators with three-valued logic [Microsoft Open Specs: MS-DTYP Conditional ACEs](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/10dc22eb-788d-4343-b556-0b6969fe58ca) [Microsoft Learn: SDDL for Conditional ACEs](https://learn.microsoft.com/en-us/windows/win32/secauthz/security-descriptor-definition-language-for-conditional-aces-). On UNKNOWN, conditional denies fail closed while conditional allows are ignored — an asymmetry that makes missing claims significant [Microsoft Learn: SDDL for Conditional ACEs](https://learn.microsoft.com/en-us/windows/win32/secauthz/security-descriptor-definition-language-for-conditional-aces-). See [[ace-types]].

## Common misconceptions

- **"An ACE is a permission level."** It is a structured statement; the same numeric mask can mean different things depending on ACE type, object GUID and generic mapping [Microsoft Learn: Access Mask Format](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-mask-format).
- **"ACE order is cosmetic."** The access check stops early; order changes outcomes [Microsoft Learn: How AccessCheck Works](https://learn.microsoft.com/en-us/windows/win32/secauthz/how-dacls-control-access-to-an-object).
- **"Inherited ACEs can be edited freely on the child."** Unless the descriptor is protected, the system preserves inherited ACEs when a new descriptor is written [Microsoft Learn: SeSetSecurityDescriptorInfoEx](https://learn.microsoft.com/en-us/windows-hardware/drivers/ddi/ntifs/nf-ntifs-sesetsecuritydescriptorinfoex).

## Defensive / administrative relevance and verification

Read ACEs as SDDL to preserve order and GUIDs, resolve GUIDs through the Configuration partition, and verify the token's actual SID set before concluding that an ACE applies. Compare like-for-like: an ACE granting a right to a group is not evidence that any particular principal has that right effectively ([[effective-permissions]], [[acl-auditing]]).

## Limitations — What this page does not tell you

This page does not catalog every ACE type or its SDDL shorthand ([[ace-types]]), list all access-mask constants ([[specific-permissions]]), enumerate extended rights and their GUIDs ([[guids-and-extended-rights]]), or reproduce the conditional-expression grammar and binary format. It does not tell you which ACEs exist on any specific object, which group SIDs are enabled in a live token, or how central access policies are authored and deployed.

## Related concepts

[[acl-fundamentals]] · [[dacl]] · [[sacl]] · [[access-masks]] · [[ace-types]] · [[guids-and-extended-rights]] · [[inheritance]]
