---
title: "Attributes"
section: directory
slug: attributes
aliases: ["AD Attribute", "Property"]
summary: "An AD attribute is a named, typed value holder on a directory object; its definition in the schema controls syntax, multiplicity, replication scope, indexing and confidentiality."
evidence: source
related:
  - ad-schema
  - object-classes
  - ad-objects
  - directory-partitions
  - global-catalog
refs:
  - title: "[MS-ADTS]: Attributes"
    author: "Microsoft OpenSpecs"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/cf133d47-b358-4add-81d3-15ea1cff9cd9"
    section: "attributeSchema table: attributeID, linkID, systemFlags, searchFlags, isMemberOfPartialAttributeSet"
    date: "2026-08-24"
  - title: "[MS-ADTS]: System Flags"
    author: "Microsoft OpenSpecs"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/1e38247d-8234-4273-9de3-bbf313548631"
    section: "FLAG_ATTR_NOT_REPLICATED / _REQ_PARTIAL_SET_MEMBER / _IS_CONSTRUCTED / _IS_OPERATIONAL"
    date: "n.d."
  - title: "Schema Implementation"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/ad/schema-implementation"
    section: "attributeSchema objects; schema container DN; global and irreversible changes"
    date: "2018-05-31"
  - title: "Determining an Attribute Type"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/ad/determining-an-attribute-type"
    section: "LDAP filters for non-replicated, indexed and PAS attributes"
    date: "2018-05-31"
---

## Overview

An **attribute** is the typed data element of an [[ad-objects|AD object]]: an attribute description paired with one or more values. Which attributes an object may or must hold is declared by its [[object-classes|class]] in the [[ad-schema|schema]]; the values themselves are stored in the directory database ([[directory-data-storage]]) or computed at read time [Microsoft OpenSpecs: MS-ADTS Attributes](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/cf133d47-b358-4add-81d3-15ea1cff9cd9).

## Why this exists

Separating an attribute's *definition* from its *values* lets a forest-wide schema enforce data types and naming while individual objects carry only the values that apply. Because definitions are themselves directory objects, the same LDAP tooling reads both the rule and the data.

## Where the data lives

Definitions are instances of `attributeSchema` in `CN=Schema,CN=Configuration,<forestroot>`, replicated to every DC; values live with the object in `NTDS.dit`, with linked values in the link table. Only the schema master FSMO can write the schema, and additions are irreversible — a definition can be disabled with `isDefunct` but not removed [Microsoft Learn: Schema Implementation](https://learn.microsoft.com/en-us/windows/win32/ad/schema-implementation).

## Technical definition

Key `attributeSchema` properties [Microsoft OpenSpecs: MS-ADTS Attributes](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/cf133d47-b358-4add-81d3-15ea1cff9cd9):

| Property | What it controls |
|---|---|
| `attributeID` (OID), `lDAPDisplayName`, `schemaIDGUID` | Identity, LDAP-visible name, and the GUID used in object-specific ACEs |
| `attributeSyntax`, `oMSyntax`, `oMObjectClass` | Data type/syntax of values |
| `isSingleValued`, `rangeLower`, `rangeUpper` | Multiplicity and bounds |
| `linkID` | Linked attribute: even = forward link (writable), odd = back link (computed) |
| `isMemberOfPartialAttributeSet` | Whether values replicate to the [[global-catalog|Global Catalog]] |
| `systemFlags`, `searchFlags` | Replication/construction flags and indexing/confidentiality behavior |

## How it works

**`systemFlags` bits** determine replication and visibility: `FLAG_ATTR_NOT_REPLICATED (0x1)` means the attribute is not replicated (e.g. `lastLogon`, `whenChanged`); `FLAG_ATTR_REQ_PARTIAL_SET_MEMBER (0x2)` forces PAS membership; `FLAG_ATTR_IS_CONSTRUCTED (0x4)` marks a computed attribute; `FLAG_ATTR_IS_OPERATIONAL` makes it operational. Back links automatically receive `FLAG_ATTR_NOT_REPLICATED` if not set on Add [Microsoft OpenSpecs: MS-ADTS System Flags](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/1e38247d-8234-4273-9de3-bbf313548631).

**`searchFlags` bits** include `fATTINDEX` (indexed), `fANR`, `fPRESERVEONDELETE`, `fCONFIDENTIAL` (extended access check to read), `fRODCFilteredAttribute` and `fPARTITIONSECRET` [Microsoft OpenSpecs: MS-ADTS Attributes](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/cf133d47-b358-4add-81d3-15ea1cff9cd9).

**Linked attributes:** only forward links such as `member` can be modified; `memberOf` is a computed back link. Its apparent value differs between a domain-port (389) and GC-port (3268) bind, so "all group memberships" may require both [Microsoft Learn: Determining an Attribute Type](https://learn.microsoft.com/en-us/windows/win32/ad/determining-an-attribute-type).

**Constructed and secret attributes:** `distinguishedName` and `name` behave like constructed attributes — they contribute no stored state and are derived from the parent chain and RDN. Operational attributes are not returned unless explicitly requested. A defined set of secret attributes (`unicodePwd`, `supplementalCredentials`, password histories) is protected by extended access checks and is not the same as local SAM or LSASS credential material [Microsoft OpenSpecs: MS-ADTS objectClass, RDN, DN](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/85397795-f089-4807-89be-24822570bc2c).

## Common misconceptions

- **"Every attribute replicates and is in the GC."** PAS membership and replication are independent; non-replicated attributes can still be in the PAS, in which case a GC exposes only its local value [Microsoft OpenSpecs: MS-ADTS Attributes](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/cf133d47-b358-4add-81d3-15ea1cff9cd9).
- **"An empty result means the value is absent."** Operational attributes and back links may need to be explicitly requested; a confidential attribute may be hidden by an extended access check.

## Verification and investigation

Query `attributeSchema` objects in the schema NC for `systemFlags`, `searchFlags` and `isMemberOfPartialAttributeSet`; `subschemaSubentry` in rootDSE points to the subschema entry. Use LDAP controls or [[powershell-ad]] to request operational attributes explicitly, and compare back-link results across the domain and GC ports.

## Limitations — What this page does not tell you

This page does not enumerate the full default attribute set, define each syntax, document ACL mechanics for confidential attributes ([[guids-and-extended-rights]]), or explain replication transports ([[replication]]). It does not provide a list of which attributes are secret; derive that from the protocol definition.

## Related concepts

- [[ad-schema]] — where attribute definitions reside
- [[object-classes]] — which attributes a class requires or permits
- [[ad-objects]] — the entries carrying values
- [[directory-partitions]] — the schema NC
- [[global-catalog]] — partial attribute set
