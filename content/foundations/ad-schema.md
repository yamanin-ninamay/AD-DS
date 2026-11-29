---
title: "AD Schema"
section: foundations
slug: ad-schema
aliases: ["Schema", "Object Class", "Attribute Schema"]
summary: "The forest-wide set of class and attribute definitions stored as directory objects, and the schema metadata that determines syntax, naming, replication and Global Catalog membership."
evidence: configured
related:
  - object-classes
  - attributes
  - directory-partitions
  - global-catalog
  - fsmo-roles
refs:
  - title: "Schema Implementation"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/ad/schema-implementation"
    section: "classSchema/attributeSchema, global and irreversible changes"
    date: "2025-03-12"
  - title: "Characteristics of Object Classes"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/ad/characteristics-of-object-classes"
    section: "classSchema attributes table"
    date: "2025-03-11"
  - title: "[MS-ADTS]: Attributes"
    author: "Microsoft OpenSpecs"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/cf133d47-b358-4add-81d3-15ea1cff9cd9"
    section: "attributeSchema table: linkID, systemFlags, searchFlags"
    date: "2026-08-24"
  - title: "[MS-ADTS]: System Flags"
    author: "Microsoft OpenSpecs"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/1e38247d-8234-4273-9de3-bbf313548631"
    section: "FLAG_ATTR_NOT_REPLICATED; FLAG_ATTR_REQ_PARTIAL_SET_MEMBER"
    date: "n.d."
  - title: "Determining an Attribute Type"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/ad/determining-an-attribute-type"
    section: "LDAP filters for non-replicated, indexed and PAS attributes"
    date: "n.d."
  - title: "How the Active Directory Replication Model Works"
    author: "Microsoft (archived)"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772726(v=ws.10)"
    section: "Effect of Schema Changes on Replication"
    date: "n.d."
---

## Overview

The Active Directory Domain Services (AD DS) schema defines which object classes and attributes may exist, their syntax, naming and constraints. Its distinguishing feature is that definitions are themselves directory objects — instances of `classSchema` and `attributeSchema` in `CN=Schema,CN=Configuration,<forestroot>` — so schema manipulation uses the same LDAP operations as other objects. [Microsoft Learn: Schema Implementation](https://learn.microsoft.com/en-us/windows/win32/ad/schema-implementation)

## Why this exists

A replicated, multi-master directory needs one shared contract for what an object is and which values its attributes may hold. One schema per forest ensures every domain controller (DC) interprets identifiers and GUIDs identically.

## Technical definition

A `classSchema` describes a class; an `attributeSchema` describes an attribute. [Microsoft Learn: Characteristics of Object Classes](https://learn.microsoft.com/en-us/windows/win32/ad/characteristics-of-object-classes) [Microsoft Learn: [MS-ADTS] Attributes](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/cf133d47-b358-4add-81d3-15ea1cff9cd9)

| Property | Applies to | Establishes |
|---|---|---|
| `lDAPDisplayName`, `attributeID` / `governsID`, `schemaIDGUID` | both | LDAP name, OID, GUID used in security descriptors |
| `subClassOf`, `objectClassCategory`, `auxiliaryClass` | class | structural/abstract/auxiliary category, inheritance |
| `mustContain`, `mayContain`, `possSuperiors`, `rDnAttId` | class | mandatory/optional attributes, legal parents, RDN attribute |
| `attributeSyntax`, `oMSyntax`, `isSingleValued`, `rangeLower` / `rangeUpper` | attribute | syntax, multiplicity, range |
| `linkID`, `searchFlags`, `systemFlags`, `isMemberOfPartialAttributeSet` | attribute | link direction, indexing/secrets, replication and PAS behavior |

## Architecture / where the information resides

The schema naming context replicates to every DC, so all hold an identical writable copy of the definitions, but only the schema master FSMO holder may write them ([[fsmo-roles]]). Its DN is anchored to the forest root domain. Physically, schema objects are rows in the same `NTDS.dit` tables as other objects — a partition is a replication scope, not a file ([[directory-partitions]]).

## Relevant components

Definitions are consumed by [[object-classes]] and [[attributes]]; `schemaIDGUID` scopes rights to a class or attribute ([[guids-and-extended-rights]]); PAS membership feeds [[global-catalog]]; schema versions gate [[replication]].

## How it works

A schema write must originate on the schema master and then replicate forest-wide. Changes are global and **additions are irreversible**: a class or attribute can be disabled with `isDefunct` but not removed, and disabling does not affect existing instances. [Microsoft Learn: Schema Implementation](https://learn.microsoft.com/en-us/windows/win32/ad/schema-implementation) Replication of other partitions is blocked until source and destination agree on schema versions — documented in an archived source applying to Windows Server 2003–2012 era behavior, so re-verify on newer systems. [Microsoft Learn: How the Active Directory Replication Model Works (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772726(v=ws.10))

Three metadata details are easily misread:

- `FLAG_ATTR_NOT_REPLICATED (0x1)` in `systemFlags` means the attribute is **not replicated** (for example `whenChanged`); back links receive it automatically if unset on Add. [Microsoft Learn: [MS-ADTS] System Flags](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/1e38247d-8234-4273-9de3-bbf313548631)
- `FLAG_ATTR_REQ_PARTIAL_SET_MEMBER (0x2)` forces PAS membership regardless of `isMemberOfPartialAttributeSet`; `FLAG_ATTR_IS_CONSTRUCTED (0x4)` marks constructed attributes.
- `searchFlags` encodes indexing, ANR, `fCONFIDENTIAL` and `fRODCFilteredAttribute`; `linkID` distinguishes forward links (even, writable) from computed back links (odd).

## Concrete example

Adding a custom attribute to `user` requires an `attributeSchema` on the schema master, a PAS flag if forest-wide searches must return it, and a class definition whose `mayContain` includes it. Because additions cannot be undone, a mistaken syntax cannot simply be deleted; the object must be disabled.

## Common misconceptions

- The schema is **not** a static file; it is replicated directory data.
- `isDefunct` is **not** deletion, and it does not remove existing values.
- PAS membership does **not** imply values replicate between GCs.

## Defensive / administrative relevance

Schema extensions are high-impact forest-wide changes. The sets of non-replicated, confidential and RODC-filtered attributes must be read from this forest's own schema, not memorized from defaults. [Microsoft Learn: Determining an Attribute Type](https://learn.microsoft.com/en-us/windows/win32/ad/determining-an-attribute-type)

## Verification and investigation

Query `attributeSchema`/`classSchema` with LDAP filters on `systemFlags`, `searchFlags` and `isMemberOfPartialAttributeSet` to establish **configured** state. `subschemaSubentry` in rootDSE points to the subschema entry. Compare across DCs, since schema versions must converge first.

## Tooling

[[adsi-edit]] exposes raw schema objects; [[powershell-ad]] and LDAP clients support filtered queries. These show definitions, not instance values.

## Limitations — What this page does not tell you

This page does not cover how values are used in access checks, schema extension design, the operational procedure for extending the schema, RODC filtered sets in depth, AD LDS differences or attack techniques. Archived sources are version-dependent.

## Related concepts

- [[object-classes]]
- [[attributes]]
- [[directory-partitions]]
- [[global-catalog]]
- [[fsmo-roles]]

## References

- Microsoft, *Schema Implementation*, "global and irreversible changes", 2025-03-12.
- Microsoft, *Characteristics of Object Classes*, "classSchema attributes table", 2025-03-11.
- Microsoft OpenSpecs, *[MS-ADTS]: Attributes*, "attributeSchema table", 2026-08-24.
- Microsoft OpenSpecs, *[MS-ADTS]: System Flags*, "replication and PAS flags", n.d.
- Microsoft, *Determining an Attribute Type*, "LDAP filters", n.d.
- Microsoft (archived), *How the Active Directory Replication Model Works*, "Effect of Schema Changes", n.d.
