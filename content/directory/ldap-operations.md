---
title: "LDAP Queries and Operations"
section: directory
slug: ldap-operations
aliases: ["LDAP search", "LDAP filter", "Base DN", "Scope"]
summary: "LDAP operations are the atomic requests a client sends over a session — bind, search, add, modify, modify DN, delete — with base DN, scope and filter governing which AD objects a search returns."
evidence: source
related:
  - ldap
  - distinguished-names
  - ad-objects
  - attributes
  - directory-partitions
refs:
  - title: "RFC 4511: Lightweight Directory Access Protocol (LDAP): The Protocol"
    author: "J. Sermersheim (Ed.), IETF"
    url: "https://www.rfc-editor.org/rfc/rfc4511"
    section: "§3 Protocol Model; §4.2 Bind; §4.5 Search; §4.6–4.9 Update operations"
    date: "2006-06"
  - title: "RFC 4512: Lightweight Directory Access Protocol (LDAP): Directory Information Models"
    author: "K. Zeilenga (Ed.), IETF"
    url: "https://www.rfc-editor.org/rfc/rfc4512"
    section: "§2 Model of Directory User Information; §3.4 Operational Attributes"
    date: "2006-06"
  - title: "[MS-ADTS]: rootDSE Attributes"
    author: "Microsoft OpenSpecs"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/96f7b086-1ca3-4764-9a08-33f8f7a543db"
    section: "supportedLDAPVersion, supportedControl, supportedExtension, read-only attributes"
    date: "n.d."
  - title: "How the Data Store Works"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772829(v=ws.10)"
    section: "Originating Updates; LDAP Information Model (archived)"
    date: "n.d."
---

## Overview

LDAP operations are the individual requests exchanged between a client and a directory server in an LDAP session. The protocol defines bind (establish authentication), search (retrieve entries), add, modify, modify DN (move/rename) and delete, plus compare, abandon, extended operations and StartTLS [IETF: RFC 4511 §4](https://www.rfc-editor.org/rfc/rfc4511). Each operation is processed as an **atomic action**, leaving the directory in a consistent state [IETF: RFC 4511 §3](https://www.rfc-editor.org/rfc/rfc4511).

This page covers operation mechanics: base DN, scope, filters and update requests. Protocol-level context, ports and discovery are in [[ldap]].

## Where the information resides

Operations act on [[ad-objects|entries]] in the [[directory-partitions|naming contexts]] hosted by the contacted DC. The base DN of an operation is discovered from rootDSE attributes such as `defaultNamingContext` and `namingContexts`, which are read-only and per-server [Microsoft OpenSpecs: MS-ADTS rootDSE Attributes](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/96f7b086-1ca3-4764-9a08-33f8f7a543db). rootDSE also advertises `supportedLDAPVersion`, `supportedControl` and `supportedExtension`, so capabilities must be read rather than assumed.

## How it works

### Bind

The Bind operation exchanges authentication information; it is the "authenticate" operation of LDAP, with simple or SASL choices, and the client's declared version is carried in the request [IETF: RFC 4511 §4.2](https://www.rfc-editor.org/rfc/rfc4511). AD-specific bind semantics are in [[ldap-authentication]]. Unbind terminates the session; it is not the inverse of Bind [IETF: RFC 4511 §4.3](https://www.rfc-editor.org/rfc/rfc4511).

### Search: base DN, scope and filter

A search request supplies a `baseObject` DN, a scope, an alias-dereferencing policy, limits, a filter and an attribute selection [IETF: RFC 4511 §4.5](https://www.rfc-editor.org/rfc/rfc4511):

| Scope | Semantics |
|---|---|
| `baseObject` | Only the entry named by the base DN |
| `singleLevel` | Immediate subordinates of the base entry |
| `wholeSubtree` | The base entry and all its subordinates |

The filter is a Boolean expression built from equality, substring, present, greater/less-or-equal, approximate and extensible-match assertions combined with AND/OR/NOT [IETF: RFC 4511 §4.5.1](https://www.rfc-editor.org/rfc/rfc4511). AD applies its own schema and access checks to each candidate entry.

**Operational attributes** (e.g. `createTimestamp`, `modifyTimestamp`, `namingContexts`) are not returned unless explicitly requested, and constructed attributes cannot be used in filters [IETF: RFC 4512 §3.4](https://www.rfc-editor.org/rfc/rfc4512) [Microsoft Learn: How the Data Store Works (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772829(v=ws.10)). If the base object is located but other servers must be contacted to complete the search, continuation references are returned rather than a referral [IETF: RFC 4511 §4.1.10](https://www.rfc-editor.org/rfc/rfc4511).

### Update operations

AD's four originating update operations are Add, Modify, Move (LDAP Modify DN) and Delete; each is an atomic transaction, and the DC accepting it originates the update for [[replication]] [Microsoft Learn: How the Data Store Works (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772829(v=ws.10)). LDAP also defines Compare and extended operations [IETF: RFC 4511 §4.6–4.9](https://www.rfc-editor.org/rfc/rfc4511).

## Concrete example

A search for users in a domain uses `defaultNamingContext` as the base DN, `wholeSubtree` scope, a filter testing for the `user` object class, and an explicit attribute selection. Because `objectClass` filtering depends on schema definitions ([[object-classes]]) and results are constrained by the DACL on each object, a returned row is an **observed** view of configured directory data, not proof of effective access.

## Common misconceptions

- **"A search returns all attributes."** Operational and constructed values require explicit requests; confidential attributes may be withheld by an extended access check.
- **"An update on any DC is immediately global."** It is an originating write on that DC; other DCs converge through replication, so reads from different DCs can differ temporarily.

## Verification and investigation

Read rootDSE first to obtain base DNs and supported features. Use [[powershell-ad]] or [[adsi-edit]] to request operational attributes explicitly and compare results across DCs. Correlate any returned values with their schema flags in [[attributes]] before drawing conclusions about replication scope.

## Limitations — What this page does not tell you

This page does **not** document filter syntax for every AD attribute, LDAP URL string encoding, SASL mechanism selection ([[ldap-authentication]]), the access-check algorithm ([[permission-evaluation]]), or replication conflict resolution ([[replication]]). It does not provide client-library syntax or examples of modifying privileged attributes.

## Related concepts

- [[ldap]] — protocol role, ports and rootDSE discovery
- [[distinguished-names]] — base DN and entry naming
- [[ad-objects]] — entries targeted by operations
- [[attributes]] — attribute selection and operational attributes
- [[directory-partitions]] — where base DNs terminate
