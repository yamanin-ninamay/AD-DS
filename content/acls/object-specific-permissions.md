---
title: "Object-Specific Permissions"
section: acls
slug: object-specific-permissions
aliases: ["Object ACE", "Property Set", "Validated Write"]
summary: "AD DS object-specific ACEs scope an access mask to a class, attribute, property set, extended right or validated write using ObjectType and InheritedObjectType GUIDs."
evidence: configured
related:
  - ace
  - guids-and-extended-rights
  - specific-permissions
  - access-masks
  - inheritance
refs:
  - title: "Object-specific ACEs"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/object-specific-aces"
    section: "ObjectType/InheritedObjectType; three types; revision note"
    date: "2018-05-31; updated 2025-03-12"
  - title: "Control Access Rights (AD DS)"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/ad/control-access-rights"
    section: "Three uses; validated writes; controlAccessRight location"
    date: "2018-05-31; updated 2025-03-11"
  - title: "ACE Strings"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/ace-strings"
    section: "object_guid field; commonly used GUIDs"
    date: "2023-02-21; updated 2025-03-12"
  - title: "ACE Inheritance Rules"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/ace-inheritance-rules"
    section: "InheritedObjectType behavior; DS containers"
    date: "2018-05-31; updated 2025-03-12"
  - title: "MS-ADTS 5.1.3.2 Access Rights"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/990fb975-ab31-4bc1-8b75-5da132cd4584"
    section: "AD access-mask bits; object-specific checks"
    date: "Updated 2026-08-24"
---

## Overview

Object-specific permissions are ACEs whose access mask is narrowed by GUIDs. An object-specific ACE carries `ObjectType` and `InheritedObjectType` fields in addition to the usual trustee SID, mask and flags; it is available only for directory service objects [Microsoft Learn: Object-specific ACEs](https://learn.microsoft.com/en-us/windows/win32/secauthz/object-specific-aces). These ACEs are how AD DS expresses "reset this user's password" or "write this specific attribute" rather than only coarse read/write rights. They are **configured** statements; effective applicability depends on the requested object type and token, per [[permission-evaluation]].

## The four uses of ObjectType

`ObjectType` can identify one of four things [Microsoft Learn: Object-specific ACEs](https://learn.microsoft.com/en-us/windows/win32/secauthz/object-specific-aces):

1. A **child object class** — controls the creation of that class (paired with `CC`).
2. A **property or property set** — controls reading or writing of that attribute or set (paired with `RP`/`WP`).
3. An **extended right** — controls an associated operation (paired with `CR` / ADS_RIGHT_DS_CONTROL_ACCESS).
4. A **validated write** — controls a value-checked write rather than a raw attribute write (paired with `VW` / ADS_RIGHT_DS_SELF).

`InheritedObjectType` restricts which child object class may inherit the ACE. With the GUID present, `OI` limits inheritance to matching object types and `CI` to matching container types; Microsoft notes that directory service objects treat all object types as containers for this purpose [Microsoft Learn: ACE Inheritance Rules](https://learn.microsoft.com/en-us/windows/win32/secauthz/ace-inheritance-rules). An ACL containing any object-specific ACE must use revision `ACL_REVISION_DS` [Microsoft Learn: Object-specific ACEs](https://learn.microsoft.com/en-us/windows/win32/secauthz/object-specific-aces).

## Where GUIDs are defined

The GUIDs are not arbitrary. AD DS stores `controlAccessRight` objects in `CN=Extended-Rights,CN=Configuration,...` (forest-wide replicated), and their `validAccesses` value says which use applies [Microsoft Learn: Control Access Rights (AD DS)](https://learn.microsoft.com/en-us/windows/win32/ad/control-access-rights):

| `validAccesses` | Use | Example from Microsoft docs |
|---|---|---|
| `ADS_RIGHT_DS_CONTROL_ACCESS` | Extended right | Send As, Reset Password |
| Read-property / write-property bits | Property set | Personal-Information |
| `ADS_RIGHT_DS_SELF` | Validated write | Self-Membership, Validated-DNS-Host-Name, Validated-SPN |

Validated writes cannot be newly created, because the system validation code cannot be programmatically modified [Microsoft Learn: Control Access Rights (AD DS)](https://learn.microsoft.com/en-us/windows/win32/ad/control-access-rights). In SDDL, object-specific ACEs use `OA`, `OD` and `OU` and carry `object_guid` and `inherit_object_guid` fields; Microsoft's ACE Strings examples show `CR;ab721a53-…` for Change Password and `CR;00299570-…` for Reset Password [Microsoft Learn: ACE Strings](https://learn.microsoft.com/en-us/windows/win32/secauthz/ace-strings). The GUID-to-name resolution process is detailed on [[guids-and-extended-rights]].

## How it works in evaluation and inheritance

During evaluation, `AccessCheck` accepts an optional object-type list for property-set and extended-right checks, and AD applies its own object-type rules (MS-ADTS §3.1.1.4.3) rather than the generic tree algorithm alone [Microsoft Open Specs: MS-DTYP Access Check Pseudocode](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/4f1bbcbb-814a-4c70-a11e-2a5b8779a6f9) [Microsoft Open Specs: MS-ADTS Access Rights](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/990fb975-ab31-4bc1-8b75-5da132cd4584). When an object-specific ACE is inherited, the `InheritedObjectType` GUID can cause one parent ACE to produce different effective entries on different child classes; unresolved GUIDs and nonmatching classes simply do not confer the right [Microsoft Learn: ACE Inheritance Rules](https://learn.microsoft.com/en-us/windows/win32/secauthz/ace-inheritance-rules). This is why delegation scoped to "users in this OU" does not automatically apply to computer objects or to the OU container itself.

## Misconceptions and limitations

- **"WP means any attribute can be changed."** A `WP` ACE may be scoped by `ObjectType` to a single property or property set [Microsoft Learn: Object-specific ACEs](https://learn.microsoft.com/en-us/windows/win32/secauthz/object-specific-aces).
- **"A GUID in an ACE is just an identifier with no semantic effect."** Its value selects which schema class/attribute or which control access right the mask applies to [Microsoft Learn: Control Access Rights (AD DS)](https://learn.microsoft.com/en-us/windows/win32/ad/control-access-rights).

**What this page does not tell you:** it does not provide a catalog of extended-right GUIDs, explain schema `schemaIDGUID` resolution in full, or reproduce the AD-specific object-type evaluation algorithm. It does not state which object-specific ACEs exist on any given object or whether a principal effectively holds an extended right; see [[guids-and-extended-rights]], [[effective-permissions]] and [[ad-delegation]].

## Related concepts

[[ace]] · [[ace-types]] · [[guids-and-extended-rights]] · [[specific-permissions]] · [[inheritance]] · [[ad-delegation]]
