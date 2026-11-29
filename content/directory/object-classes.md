---
title: "Object Classes"
section: directory
slug: object-classes
aliases: ["Class", "Structural Class", "Auxiliary Class"]
summary: "An AD object class is a schema object that declares which attributes an instance may or must contain, its category and naming rules, and its permitted parent classes."
evidence: source
related:
  - ad-schema
  - attributes
  - ad-objects
  - distinguished-names
  - directory-partitions
refs:
  - title: "Characteristics of Object Classes"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/ad/characteristics-of-object-classes"
    section: "classSchema attributes table"
    date: "2018-05-31"
  - title: "Schema Implementation"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/ad/schema-implementation"
    section: "classSchema/attributeSchema, schema container DN, global and irreversible changes"
    date: "2018-05-31"
  - title: "[MS-ADTS]: objectClass, RDN, DN, Constructed Attributes, Secret Attributes"
    author: "Microsoft OpenSpecs"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/85397795-f089-4807-89be-24822570bc2c"
    section: "objectClass ordering; RDN attribute selection by most specific structural class"
    date: "2026-10-26"
  - title: "RFC 4512: Lightweight Directory Access Protocol (LDAP): Directory Information Models"
    author: "K. Zeilenga (Ed.), IETF"
    url: "https://www.rfc-editor.org/rfc/rfc4512"
    section: "§2.4 Object Classes"
    date: "2006-06"
---

## Overview

An **object class** is a schema definition that describes a kind of directory object: which [[attributes]] it may or must contain, where it may be placed in the hierarchy, and which class supplies its naming attribute. LDAP defines abstract, structural and auxiliary classes, with structural classes deriving from `top` [Microsoft Learn: RFC 4512 §2.4](https://www.rfc-editor.org/rfc/rfc4512).

## Why this exists

The class system lets one directory store heterogeneous objects while enforcing consistent shape: every `user` has certain mandatory attributes and an RDN based on `cn`, while every `organizationalUnit` uses `ou`. The rules are stored as objects themselves, so they replicate forest-wide and are read with the same LDAP operations as ordinary data [Microsoft Learn: Schema Implementation](https://learn.microsoft.com/en-us/windows/win32/ad/schema-implementation).

## Where the data lives

Class definitions are instances of `classSchema` in the schema [[directory-partitions|naming context]] (`CN=Schema,CN=Configuration,<forestroot>`), present on every DC. Only the schema master FSMO can write them, and a definition cannot be removed after creation — it can be disabled with `isDefunct`, which does not affect existing instances [Microsoft Learn: Schema Implementation](https://learn.microsoft.com/en-us/windows/win32/ad/schema-implementation).

## Technical definition

Key `classSchema` properties [Microsoft Learn: Characteristics of Object Classes](https://learn.microsoft.com/en-us/windows/win32/ad/characteristics-of-object-classes):

| Property | Function |
|---|---|
| `lDAPDisplayName`, `governsID`, `schemaIDGUID` | LDAP-visible name, OID, and GUID used in object-specific ACEs |
| `objectClassCategory` | Structural (1), abstract (2) or auxiliary (3) |
| `subClassOf`, `auxiliaryClass` / `systemAuxiliaryClass` | Inheritance and attached auxiliary classes |
| `mustContain` / `systemMustContain`, `mayContain` / `systemMayContain` | Mandatory and optional attributes |
| `rDnAttId` | RDN attribute when it is not `cn` |
| `possSuperiors` / `systemPossSuperiors` | Legal parent classes |
| `defaultObjectCategory`, `defaultSecurityDescriptor` | Default category value and initial descriptor |
| `isDefunct`, `systemOnly` | Disabled state and system-controlled definition |

## How it works

On an [[ad-objects|instance]], the `objectClass` attribute is an ordered list: `top` first, any auxiliary classes, and the most specific structural class last. AD does not allow an object to have two structural classes. The most specific structural class determines the object's RDN attribute at creation — `cn` for `user`, `ou` for `organizationalUnit`, `dc` for `domainDNS` — and that RDN plus the parent reference yields the [[distinguished-names|DN]] without storing a full DN string [Microsoft OpenSpecs: MS-ADTS objectClass, RDN, DN](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/85397795-f089-4807-89be-24822570bc2c).

Because schema changes are global and additions are irreversible, an incorrectly defined class cannot simply be deleted. Replication of other partitions is blocked until schema versions agree between source and destination, so a schema change has forest-wide operational consequences [Microsoft Learn: Schema Implementation](https://learn.microsoft.com/en-us/windows/win32/ad/schema-implementation).

## Concrete example

Creating a `user` under an OU: `possSuperiors` permits `organizationalUnit` as parent; `mustContain` requires `cn`; the RDN becomes `cn=<name>`; any `auxiliaryClass` adds its optional attributes; and `defaultSecurityDescriptor` supplies the initial ACL. The DIT hierarchy is therefore a consequence of class rules, not a free-form tree.

## Common misconceptions

- **"objectClass lists the object's attributes."** It names the classes the instance conforms to; the attributes come from those classes' `mustContain`/`mayContain` definitions.
- **"A disabled class disappears."** `isDefunct=TRUE` prevents new instances but leaves existing ones intact [Microsoft Learn: Schema Implementation](https://learn.microsoft.com/en-us/windows/win32/ad/schema-implementation).

## Verification and investigation

Read `classSchema` objects via [[powershell-ad]] or [[adsi-edit]], checking `objectClassCategory`, `rDnAttId`, `mustContain`/`mayContain` and `possSuperiors`. On an instance, inspect the ordered `objectClass` values. Request operational attributes explicitly, since a default search result may omit them.

## Limitations — What this page does not tell you

This page does not enumerate built-in classes, explain attribute syntax in detail ([[attributes]]), document schema-extension procedures, describe how a default security descriptor is evaluated ([[security-descriptors]]), or cover replication topology ([[replication]]).

## Related concepts

- [[ad-schema]] — the forest-wide definition store
- [[attributes]] — what classes require and permit
- [[ad-objects]] — instances of a class
- [[distinguished-names]] — RDN derived from the structural class
- [[directory-partitions]] — where the schema NC resides
