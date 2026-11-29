---
title: "GUIDs and Extended Rights"
section: acls
slug: guids-and-extended-rights
aliases: ["Extended Right", "schemaIDGUID", "rightsGUID", "ControlAccessRight"]
summary: "AD DS uses GUIDs in object-specific ACEs to scope rights to schema classes, attributes, property sets, extended rights and validated writes, resolved through controlAccessRight objects."
evidence: configured
related:
  - object-specific-permissions
  - ace
  - access-masks
  - ad-acls
  - ad-delegation
refs:
  - title: "Control Access Rights (AD DS)"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/ad/control-access-rights"
    section: "Three uses; validated writes; controlAccessRight location"
    date: "2018-05-31; updated 2025-03-11"
  - title: "Object-specific ACEs"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/object-specific-aces"
    section: "ObjectType/InheritedObjectType GUID table"
    date: "2018-05-31; updated 2025-03-12"
  - title: "ACE Strings"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/ace-strings"
    section: "object_guid field; commonly used GUIDs"
    date: "2023-02-21; updated 2025-03-12"
  - title: "ADS_RIGHTS_ENUM"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/api/iads/ne-iads-ads_rights_enum"
    section: "Constants; Remarks on ObjectType/GUIDs"
    date: "2018-12-05; updated 2024-02-22"
  - title: "MS-ADTS 5.1.3.2 Access Rights"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/990fb975-ab31-4bc1-8b75-5da132cd4584"
    section: "Object-specific rights; AD access-mask bits"
    date: "Updated 2026-08-24"
---

## Overview

GUIDs make AD DS ACLs fine-grained. An object-specific ACE's `ObjectType` GUID selects one of four kinds of target — a child object class, a property/property set, an extended right or a validated write — while `InheritedObjectType` restricts which child classes inherit the ACE [Microsoft Learn: Object-specific ACEs](https://learn.microsoft.com/en-us/windows/win32/secauthz/object-specific-aces). Extended rights themselves are defined as `controlAccessRight` objects in the `Extended-Rights` container of the Configuration partition, which replicates forest-wide [Microsoft Learn: Control Access Rights (AD DS)](https://learn.microsoft.com/en-us/windows/win32/ad/control-access-rights). These GUIDs are **configured** metadata; the ability they confer is an **effective** result after evaluation.

## Why this exists

Numeric mask bits alone cannot express "reset a password" or "read only the personal-information property set", because those operations are defined by the directory schema and by AD-specific code rather than by generic file-style rights. GUIDs provide stable identifiers that survive renames and localization, allowing an ACE to point at a schema class or attribute (`schemaIDGUID`) or at a control access right (`rightsGUID`) [Microsoft Learn: Control Access Rights (AD DS)](https://learn.microsoft.com/en-us/windows/win32/ad/control-access-rights).

## Diagram

**Figure: How an object-specific ACE's GUID fields resolve to AD rights.**

```mermaid
flowchart TD
    A["Object-specific ACE"] -> M["Mask: CR / VW / RP / WP / CC"]
    A -> O["ObjectType GUID"]
    A -> I["InheritedObjectType GUID"]
    O -> C["Child class or attribute (schema)"]
    O -> P["Property set"]
    O -> E["Extended right (CR)"]
    O -> V["Validated write (VW)"]
    E -> R["controlAccessRight in CN=Extended-Rights, Configuration"]
    I -> K["Inheritance restricted to matching child class"]
```

The diagram distinguishes the ACE's two GUID fields: `ObjectType` selects what the right applies to, while `InheritedObjectType` controls where the ACE propagates. Extended rights and other control access rights are resolved to named objects in the Configuration partition; class and attribute GUIDs come from the schema.

**Sources:** [Microsoft Learn: Object-specific ACEs](https://learn.microsoft.com/en-us/windows/win32/secauthz/object-specific-aces); [Microsoft Learn: Control Access Rights (AD DS)](https://learn.microsoft.com/en-us/windows/win32/ad/control-access-rights); [Microsoft Learn: ACE Strings](https://learn.microsoft.com/en-us/windows/win32/secauthz/ace-strings).

## Where the data lives and how it is read

`controlAccessRight` objects reside in the Configuration partition's Extended-Rights container, and their `validAccesses` value determines the use: `ADS_RIGHT_DS_CONTROL_ACCESS` for extended rights (Send As, Reset Password), read/write-property bits for property sets (Personal-Information), or `ADS_RIGHT_DS_SELF` for validated writes (Self-Membership, Validated-DNS-Host-Name, Validated-SPN) [Microsoft Learn: Control Access Rights (AD DS)](https://learn.microsoft.com/en-us/windows/win32/ad/control-access-rights). Validated writes cannot be newly created because their validation code is not programmatically modifiable [Microsoft Learn: Control Access Rights (AD DS)](https://learn.microsoft.com/en-us/windows/win32/ad/control-access-rights).

In SDDL, the object-specific ACE forms (`OA`, `OD`, `OU`) place GUIDs in the `object_guid` and `inherit_object_guid` fields. Microsoft's ACE Strings documentation gives `CR;ab721a53-…` as Change Password and `CR;00299570-…` as Reset Password [Microsoft Learn: ACE Strings](https://learn.microsoft.com/en-us/windows/win32/secauthz/ace-strings). Resolving an unfamiliar GUID therefore means looking it up in the schema or the Configuration partition — not guessing from the ACE's display name.

## How it works during evaluation and inheritance

An extended right is meaningful only when the ACE's mask contains `CR` (0x100) and `ObjectType` matches the control access right; a validated write requires `VW` (0x8) plus the matching GUID [Microsoft Learn: ADS_RIGHTS_ENUM](https://learn.microsoft.com/en-us/windows/win32/api/iads/ne-iads-ads_rights_enum) [Microsoft Open Specs: MS-ADTS Access Rights](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/990fb975-ab31-4bc1-8b75-5da132cd4584). For property rights, `RP`/`WP` may be scoped to a property or property set by the same field. `AccessCheck` accepts an object-type list for these checks; Microsoft notes AD uses its own object-type rules rather than the generic pseudocode alone [Microsoft Open Specs: MS-DTYP Access Check Pseudocode](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/4f1bbcbb-814a-4c70-a11e-2a5b8779a6f9). On inheritance, an `InheritedObjectType` GUID limits which child classes receive the ACE [Microsoft Learn: ACE Inheritance Rules](https://learn.microsoft.com/en-us/windows/win32/secauthz/ace-inheritance-rules).

## Misconceptions and limitations

- **"A GUID is optional decoration on an extended-right ACE."** Without the matching `ObjectType`, `CR` has no specific operation to control [Microsoft Learn: Object-specific ACEs](https://learn.microsoft.com/en-us/windows/win32/secauthz/object-specific-aces).
- **"Extended rights are stored in each object's ACE as names."** They are stored as GUIDs; the named `controlAccessRight` object is a separate directory object [Microsoft Learn: Control Access Rights (AD DS)](https://learn.microsoft.com/en-us/windows/win32/ad/control-access-rights).

**What this page does not tell you:** it does not provide a complete list of extended-right GUIDs, the schema attribute definitions behind every property set, the full MS-ADTS object-type algorithm, or claim/CAP details. It does not tell you which GUIDs appear in any object's ACL or whether a given principal effectively holds an extended right; inspect the object's descriptor and evaluate a specific right ([[effective-permissions]], [[acl-auditing]]).

## Related concepts

[[object-specific-permissions]] · [[ace]] · [[ace-types]] · [[access-masks]] · [[ad-delegation]] · [[ad-acls]]
