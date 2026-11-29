---
title: "Distinguished Names"
section: directory
slug: distinguished-names
aliases: ["DN", "RDN", "canonicalName"]
summary: "A distinguished name is the unambiguous path to an AD object, formed by concatenating relative distinguished names up to the naming context; it is a derived name, not the object's permanent identity."
evidence: derived
related:
  - ad-objects
  - ldap
  - ldap-operations
  - ad-schema
  - directory-partitions
refs:
  - title: "[MS-ADTS]: objectClass, RDN, DN, Constructed Attributes, Secret Attributes"
    author: "Microsoft OpenSpecs"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/85397795-f089-4807-89be-24822570bc2c"
    section: "RDN/DN derivation; constructed attributes; AD subset of LDAP naming"
    date: "2026-10-26"
  - title: "RFC 4512: Lightweight Directory Access Protocol (LDAP): Directory Information Models"
    author: "K. Zeilenga (Ed.), IETF"
    url: "https://www.rfc-editor.org/rfc/rfc4512"
    section: "§2.2 DIT; §2.3 Naming; §3.3 objectClass"
    date: "2006-06"
  - title: "How the Data Store Works"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772829(v=ws.10)"
    section: "Database Layer; Object identification (archived)"
    date: "n.d."
  - title: "Serverless Binding and RootDSE"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/ad/serverless-binding-and-rootdse"
    section: "rootDSE as namespace discovery point"
    date: "2018-05-31"
---

## Overview

A **distinguished name (DN)** is the unambiguous name of an [[ad-objects|entry]] in the directory information tree. It is built from right to left by concatenating relative distinguished names (RDNs) — each an attribute-value assertion such as `cn=Alice` or `ou=Users` — up to the root of a [[directory-partitions|naming context]], for example `CN=Alice,OU=Users,DC=corp,DC=example,DC=com` [Microsoft Learn: RFC 4512 §2](https://www.rfc-editor.org/rfc/rfc4512).

## Why this exists

DNs make entries addressable by [[ldap|LDAP]] clients: a [[ldap-operations|search or update]] names its base object by DN, and referrals between partitions carry DNs. Unlike the permanent `objectGUID`, a DN is a *name* and changes when the object or an ancestor is renamed or moved [Microsoft OpenSpecs: MS-ADTS RDN/DN](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/85397795-f089-4807-89be-24822570bc2c).

## Where the data lives

The full DN string is **not stored** with the object. The database layer stores the object's RDN plus a reference to its parent; the DN is computed by walking that parent chain. Consequently `distinguishedName` and `name` behave like constructed attributes — they contribute no stored state — which is why a subtree rename does not require rewriting a stored DN on every child [Microsoft Learn: How the Data Store Works (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772829(v=ws.10)) [Microsoft OpenSpecs: MS-ADTS RDN/DN](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/85397795-f089-4807-89be-24822570bc2c).

## Technical definition

| Term | Meaning |
|---|---|
| RDN | `attribute=value` pair, unique among siblings under the same parent |
| DN | Ordered sequence of RDNs from the entry to the partition root |
| RDN attribute | Chosen from the object's most specific structural [[object-classes|class]]: `cn` for `user`, `ou` for `organizationalUnit`, `dc` for `domainDNS` |
| Naming context | The subtree root at which the DN chain terminates |

AD requires sibling RDN *value parts* to be distinct. AD's RDN definition is a subset of LDAP's: multi-valued RDNs such as `cn=X+employeeID=Y` are valid LDAP but not valid AD names [Microsoft OpenSpecs: MS-ADTS RDN/DN](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/85397795-f089-4807-89be-24822570bc2c).

## How it works

When an object is created, its most specific structural class determines the RDN attribute, and the entry is placed under a parent permitted by that class's `possSuperiors` rule. LDAP then addresses the entry by the computed DN. rootDSE — the per-server "table of contents" — supplies `defaultNamingContext`, `schemaNamingContext`, `configurationNamingContext` and `rootDomainNamingContext`, which are the DN anchors clients use rather than hard-coded strings [Microsoft Learn: Serverless Binding and RootDSE](https://learn.microsoft.com/en-us/windows/win32/ad/serverless-binding-and-rootdse).

## Concrete example

`CN=Alice,OU=Users,DC=corp,DC=example,DC=com` decomposes into RDNs `CN=Alice`, `OU=Users`, `DC=corp`, `DC=example`, `DC=com`. Moving Alice to another OU changes her DN and `canonicalName`, but her `objectGUID` remains the same — a distinction that matters when references are stored across objects.

## Common misconceptions

- **"DN is a permanent identifier."** It is mutable; the GUID is permanent and `objectSid` can be reissued after migration.
- **"DNs include every DC in the forest."** A DN terminates at its naming context; cross-domain references use referrals discovered through partition metadata, not a single forest-wide DN string [Microsoft Learn: RFC 4512 §2](https://www.rfc-editor.org/rfc/rfc4512).

## Verification and investigation

Use rootDSE to discover partition DNs, then bind with a DN from that result. Compare `distinguishedName`, `name` and `objectGUID` via [[powershell-ad]] or [[adsi-edit]] before and after a rename to confirm which values changed.

## Limitations — What this page does not tell you

This page does not specify DN escaping rules for special characters, detail every naming attribute, document LDAP search syntax ([[ldap-operations]]), or explain how references are repaired across domains ([[replication]]).

## Related concepts

- [[ad-objects]] — the entries DNs identify
- [[ldap]] — the protocol that uses DNs
- [[ldap-operations]] — base DN in searches and updates
- [[ad-schema]] — where RDN rules are defined
- [[directory-partitions]] — the subtree roots DN chains terminate at
