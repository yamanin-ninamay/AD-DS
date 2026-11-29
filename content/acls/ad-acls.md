---
title: "AD ACLs"
section: acls
slug: ad-acls
aliases: ["Directory Object ACL", "DsACL", "DS ACL"]
summary: "AD object ACLs are Windows security descriptors stored in nTSecurityDescriptor on directory objects and evaluated by the domain controller during directory operations."
related:
  - security-descriptors
  - guids-and-extended-rights
  - permission-evaluation
  - file-folder-acls
  - inheritance
  - windows-laps
refs:
  - title: "How Access Control Works in Active Directory Domain Services"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/ad/how-access-control-works-in-active-directory-domain-services"
    section: "Security model outline; ADSI interface table"
    date: "2025-03-12"
  - title: "APIs for Working with Security Descriptors"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/ad/apis-for-working-with-security-descriptors"
    section: "nTSecurityDescriptor; ADSI and raw SECURITY_DESCRIPTOR"
    date: "2025-03-11"
  - title: "ADS_RIGHTS_ENUM"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/api/iads/ne-iads-ads_rights_enum"
    section: "Constants; Remarks on ObjectType and generic rights"
    date: "2024-02-22"
  - title: "Control Access Rights (AD DS)"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/ad/control-access-rights"
    section: "Extended rights; property sets; validated writes"
    date: "2025-03-11"
  - title: "MS-ADTS 5.1.3.2 Access Rights"
    author: "Microsoft Open Specifications"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/990fb975-ab31-4bc1-8b75-5da132cd4584"
    section: "AD access-mask bits; generic mapping; never-stored note"
    date: "2026-08-24"
  - title: "Object-specific ACEs"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/object-specific-aces"
    section: "ObjectType / InheritedObjectType; ACL_REVISION_DS"
    date: "2025-03-12"
---

## Overview

AD ACLs are the security descriptors attached to Active Directory Domain Services (AD DS) objects. They use the same Windows access-control model as files or registry keys — owner, primary group, DACL, SACL, control bits — but are stored as the `nTSecurityDescriptor` attribute of each directory object and evaluated by the domain controller when an LDAP or ADSI operation is performed [Microsoft Learn: How Access Control Works in AD DS](https://learn.microsoft.com/en-us/windows/win32/ad/how-access-control-works-in-active-directory-domain-services); [Microsoft Learn: APIs for Working with Security Descriptors](https://learn.microsoft.com/en-us/windows/win32/ad/apis-for-working-with-security-descriptors). This page covers AD DS object authorization, not Windows resource ACLs and not group membership itself.

## Why this exists

A directory is a collection of securable objects with widely different operations: reading an attribute, creating a child, applying an extended right, joining a computer to a domain. AD DS expresses these as object-specific rights and GUIDs rather than as a new authorization engine [Microsoft Learn: ADS_RIGHTS_ENUM](https://learn.microsoft.com/en-us/windows/win32/api/iads/ne-iads-ads_rights_enum). Because the descriptor lives on the object, the same inheritance machinery that propagates ACEs in a filesystem also propagates delegated administration down an OU subtree (see [[ad-delegation]]).

## Technical definition

AD DS access-mask bits include `CC` Create Child, `DC` Delete Child, `LC` List Contents, `RP` Read Property, `WP` Write Property, `DT` Delete Tree, `LO` List Object, `CR` Control Access, and `VW` validated write, plus standard rights such as `DE`, `RC`, `WD`, and `WO` [Microsoft Learn: ADS_RIGHTS_ENUM](https://learn.microsoft.com/en-us/windows/win32/api/iads/ne-iads-ads_rights_enum). Generic rights are never stored in AD security descriptors: on write they are mapped to specific bits — for example `GR = RC|LC|RP|LO` and `GA` maps to the full set of AD-specific and standard rights [Microsoft Learn: MS-ADTS Access Rights](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/990fb975-ab31-4bc1-8b75-5da132cd4584). An ACL containing object-specific ACEs must use `ACL_REVISION_DS` [Microsoft Learn: Object-specific ACEs](https://learn.microsoft.com/en-us/windows/win32/secauthz/object-specific-aces).

An object-specific ACE carries `ObjectType` and `InheritedObjectType` GUIDs. `ObjectType` may identify a child object class, a property or property set, an extended right, or a validated write; `InheritedObjectType` restricts which child class may inherit the ACE [Microsoft Learn: Object-specific ACEs](https://learn.microsoft.com/en-us/windows/win32/secauthz/object-specific-aces). The definitions live in `controlAccessRight` objects under `CN=Extended-Rights,CN=Configuration`, forest-wide, with `validAccesses` distinguishing extended rights (`CR`), property sets (`RP`/`WP`), and validated writes (`VW`) [Microsoft Learn: Control Access Rights (AD DS)](https://learn.microsoft.com/en-us/windows/win32/ad/control-access-rights).

**Figure: Anatomy of an AD object ACL.**
```mermaid
flowchart TD
  A["AD object (LDAP entry)"] --> B["nTSecurityDescriptor attribute"]
  B --> C["Owner and primary group SIDs"]
  B --> D["DACL: ordered ACEs"]
  B --> E["SACL: audit and control data"]
  D --> F["Object-specific ACE with ObjectType GUID"]
  F --> G["controlAccessRight in Configuration"]
  D --> H["Domain controller access check"]
  C --> H
  H --> I["Allow or deny for the operation"]
```
The diagram shows that the object's descriptor is the single configuration artifact, while GUID resolution and the access check are separate steps. Note that `controlAccessRight` objects define the meaning of a GUID; they do not grant the right. **Sources:** [Microsoft Learn: APIs for Working with Security Descriptors](https://learn.microsoft.com/en-us/windows/win32/ad/apis-for-working-with-security-descriptors), [Microsoft Learn: Object-specific ACEs](https://learn.microsoft.com/en-us/windows/win32/secauthz/object-specific-aces), [Microsoft Learn: Control Access Rights (AD DS)](https://learn.microsoft.com/en-us/windows/win32/ad/control-access-rights).

## Boundaries and relationships

- **Versus resource ACLs.** File, folder, registry, and service descriptors are stored and enforced by their local resource managers; [[file-folder-acls]], [[registry-acls]], and [[service-acls]] use the same DACL/SACL structures but different object-specific rights. Do not infer one from the other.
- **Versus group membership.** A group SID in a token matches an ACE; membership in AD does not itself grant anything. SID history and token attributes also affect matching — see [[security-tokens]] and [[sid-history]].
- **Versus effective access.** An ACE is configured state; whether an operation succeeds is decided by [[permission-evaluation]] and observed through [[effective-permissions]].
- **Inheritance and protection.** ACEs propagated from a parent container are inherited copies; protected objects block them — see [[inheritance]] and, for privileged principals, AdminSDHolder/SDProp [Microsoft Learn: Appendix C — Protected Accounts and Groups](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/appendix-c--protected-accounts-and-groups-in-active-directory).
- **Attribute-level secrets.** AD ACLs also govern who may read a LAPS-managed local Administrator password stored on a computer object ([[windows-laps]]).

## Verification and defensive relevance

Read `nTSecurityDescriptor` through ADSI or LDAP and render SDDL to expose control bits, generic rights already mapped to specific bits, and ACE order [Microsoft Learn: APIs for Working with Security Descriptors](https://learn.microsoft.com/en-us/windows/win32/ad/apis-for-working-with-security-descriptors); resolve GUIDs through the Extended-Rights container. Compare the result with [[acl-auditing]] findings, remembering that `DS_LIST_OBJECT` visibility enforcement is conditional on the `fDoListObject` heuristic and is not enforced by default [Microsoft Learn: MS-ADTS Access Rights](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/990fb975-ab31-4bc1-8b75-5da132cd4584).

## Common misconceptions

- **"Full Control is stored as `GENERIC_ALL`."** AD DS maps generic bits to concrete rights at write time [Microsoft Learn: MS-ADTS Access Rights](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/990fb975-ab31-4bc1-8b75-5da132cd4584).
- **"An extended right is a special checkbox with no underlying right."** It is a `CR` right qualified by a `rightsGUID` resolved through `controlAccessRight` [Microsoft Learn: Control Access Rights (AD DS)](https://learn.microsoft.com/en-us/windows/win32/ad/control-access-rights).

## Limitations — What this page does not tell you

This page does not describe file, registry, or service rights in detail, does not enumerate all AD rights and GUIDs, does not calculate effective access for a specific principal, and does not cover conditional ACEs or Central Access Policy composition. It does not document AD DS's own object-type checking rules in full.

## Related concepts

AD ACLs are [[security-descriptors]] on directory objects, use [[guids-and-extended-rights]], propagate through [[inheritance]], and are resolved by [[permission-evaluation]].
