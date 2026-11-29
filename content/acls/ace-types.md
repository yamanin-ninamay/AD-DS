---
title: "ACE Types"
section: acls
slug: ace-types
aliases: ["Access Allowed ACE", "Access Denied ACE", "Audit ACE", "Conditional ACE"]
summary: "Catalogs ACE types by the ACL they belong in, the object types that support them and how their semantics differ, including object-specific, callback/conditional and mandatory-label variants."
evidence: configured
related:
  - ace
  - dacl
  - sacl
  - object-specific-permissions
  - permission-evaluation
refs:
  - title: "Access Control Entries"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/access-control-entries"
    section: "Type table; common fields"
    date: "2025-07-08; updated 2025-07-10"
  - title: "Object-specific ACEs"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/object-specific-aces"
    section: "Three types; ACL_REVISION_DS"
    date: "2018-05-31; updated 2025-03-12"
  - title: "ACE Strings"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/ace-strings"
    section: "ACE type table; resource-attribute examples"
    date: "2023-02-21; updated 2025-03-12"
  - title: "MS-DTYP Conditional ACEs"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/10dc22eb-788d-4343-b556-0b6969fe58ca"
    section: "CALLBACK definition; eligible ACE types"
    date: "Updated 2024-10-30"
  - title: "SDDL for Conditional ACEs"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/security-descriptor-definition-language-for-conditional-aces-"
    section: "Evaluation table; UNKNOWN"
    date: "2018-05-31; updated 2025-04-15"
---

## Overview

The ACE type field determines what an entry *does*: grant access, refuse access, request auditing, attach an integrity label, or carry application data. All securable objects support a small basic set; directory service objects add object-specific variants; newer Windows releases add callback, mandatory-label and resource-attribute forms [Microsoft Learn: Access Control Entries](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-control-entries) [Microsoft Learn: ACE Strings](https://learn.microsoft.com/en-us/windows/win32/secauthz/ace-strings). The type is **configured** data; the effect of a type is realized during evaluation ([[permission-evaluation]]).

## Where the types live

| Type family | SDDL | ACL | Purpose |
|---|---|---|---|
| Access allowed / denied | `A`, `D` | DACL | Grant or deny a mask to a trustee |
| Object-specific allowed / denied / audit | `OA`, `OD`, `OU` | DACL or SACL | Add `ObjectType` and `InheritedObjectType` GUID scoping |
| System audit / system alarm object | `AU`, `AL` | SACL | Generate audit records; alarm object ACEs are not supported for DS objects |
| Callback / conditional | `XA`, `XD`, `XU`, … | DACL or SACL | Carry a conditional expression evaluated during the check |
| Mandatory label | `ML` | SACL | Carry the object's integrity level |
| Resource attribute / scoped policy ID | `RA`, `SP` | SACL | Supply claims and central access policy metadata |

[Microsoft Learn: Access Control Entries](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-control-entries) [Microsoft Learn: ACE Strings](https://learn.microsoft.com/en-us/windows/win32/secauthz/ace-strings). Any ACL containing an object-specific ACE must use revision `ACL_REVISION_DS`; system-alarm object ACEs are not supported on directory service objects [Microsoft Learn: Object-specific ACEs](https://learn.microsoft.com/en-us/windows/win32/secauthz/object-specific-aces).

## Diagram

**Figure: ACE types grouped by the ACL that carries them.**

```mermaid
flowchart TD
    SD["Security descriptor"] -> D["DACL"]
    SD -> S["SACL"]
    D -> A["A: allow"]
    D -> X["D: deny"]
    D -> O["OA / OD: object-specific"]
    S -> U["AU / OU: audit"]
    S -> M["ML: mandatory label"]
    O -> G["ObjectType + InheritedObjectType GUIDs"]
```

The diagram places each type where it is valid. Allow and deny types change authorization; audit, mandatory-label and resource-attribute types affect auditing, integrity and central policy. Object-specific types are common to both ACLs and are what make AD rights such as Reset Password expressible — see [[guids-and-extended-rights]].

**Sources:** [Microsoft Learn: Access Control Entries](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-control-entries); [Microsoft Learn: Object-specific ACEs](https://learn.microsoft.com/en-us/windows/win32/secauthz/object-specific-aces); [Microsoft Learn: ACE Strings](https://learn.microsoft.com/en-us/windows/win32/secauthz/ace-strings).

## Conditional ACE semantics

A callback ACE becomes *conditional* when its first four `ApplicationData` bytes are `0x61 0x72 0x74 0x78` and the remainder is a conditional expression [Microsoft Open Specs: MS-DTYP Conditional ACEs](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/10dc22eb-788d-4343-b556-0b6969fe58ca). Expressions can reference client claims (`@User.Title`) and resource claims (`@Resource.Project`), use `exists`, `Member_of{SIDs}`, comparisons, `Contains`, `Any_of` and boolean operators with defined precedence [Microsoft Learn: SDDL for Conditional ACEs](https://learn.microsoft.com/en-us/windows/win32/secauthz/security-descriptor-definition-language-for-conditional-aces-). Evaluation is three-valued: on UNKNOWN, a conditional deny is enforced but a conditional allow is ignored — missing claims therefore fail closed for denies and are skipped for allows [Microsoft Learn: SDDL for Conditional ACEs](https://learn.microsoft.com/en-us/windows/win32/secauthz/security-descriptor-definition-language-for-conditional-aces-).

## Version-dependent behavior

ACE types and SDDL tokens have been added over time: `ML` and `XA`/`XD` are not available on older systems, `RA`/`SP` appeared with Windows 7 / Server 2008 R2, and `FL` with Server 2016 / Windows 10 1607 [Microsoft Learn: ACE Strings](https://learn.microsoft.com/en-us/windows/win32/secauthz/ace-strings). `NO_ACCESS_CONTROL` is unavailable on Server 2003/Vista/2008 and earlier [Microsoft Learn: Security Descriptor String Format](https://learn.microsoft.com/en-us/windows/win32/secauthz/security-descriptor-string-format). Conclusions about which types an environment can use must be tied to the OS version.

## Misconceptions and limitations

- **"All ACE types are valid in both ACLs."** Allow/deny types belong in a DACL; audit, mandatory-label and resource-attribute types live in the SACL [Microsoft Learn: Access Control Entries](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-control-entries).
- **"Conditional deny always wins."** It depends on expression evaluation and three-valued logic, as well as ACE order [Microsoft Learn: SDDL for Conditional ACEs](https://learn.microsoft.com/en-us/windows/win32/secauthz/security-descriptor-definition-language-for-conditional-aces-).

**What this page does not tell you:** it does not list every SDDL shorthand, explain the numeric mask bits ([[access-masks]]), enumerate extended-right GUIDs ([[guids-and-extended-rights]]), or describe claim issuance, CAP authoring or the binary conditional-expression grammar. It does not tell you which types are present in any object's descriptor; Microsoft's conditional-ACE documentation defers deeper grammar to MS-DTYP §2.5.1.1.

## Related concepts

[[ace]] · [[dacl]] · [[sacl]] · [[object-specific-permissions]] · [[permission-evaluation]] · [[guids-and-extended-rights]]
