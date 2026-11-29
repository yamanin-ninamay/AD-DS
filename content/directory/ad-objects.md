---
title: "AD Objects"
section: directory
slug: ad-objects
aliases: ["Directory Object"]
summary: "An AD object is an LDAP entry — a named collection of attribute values constrained by a schema class — whose permanent identity is its objectGUID and whose data resides in the NTDS.dit store on a domain controller."
evidence: source
related:
  - ad-schema
  - attributes
  - object-classes
  - distinguished-names
  - directory-data-storage
  - ldap
refs:
  - title: "[MS-ADTS]: objectClass, RDN, DN, Constructed Attributes, Secret Attributes"
    author: "Microsoft OpenSpecs"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/85397795-f089-4807-89be-24822570bc2c"
    section: "objectClass ordering, RDN/DN derivation, constructed and secret attributes"
    date: "2026-10-26"
  - title: "How the Data Store Works"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772829(v=ws.10)"
    section: "Data Store Architecture, Database Layer, Physical Structure, Object identification (archived)"
    date: "n.d."
  - title: "How Access Control Works in Active Directory Domain Services"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/ad/how-access-control-works-in-active-directory-domain-services"
    section: "Security model; nTSecurityDescriptor"
    date: "2018-05-31"
  - title: "Active Directory Domain Services overview"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/virtual-dc/active-directory-domain-services-overview"
    section: "Overview of directory, schema, GC, query and replication"
    date: "n.d."
  - title: "RFC 4512: Lightweight Directory Access Protocol (LDAP): Directory Information Models"
    author: "K. Zeilenga (Ed.), IETF"
    url: "https://www.rfc-editor.org/rfc/rfc4512"
    section: "§2 Model of Directory User Information"
    date: "2006-06"
---

## Overview

An **AD object** is the unit of directory data: an LDAP entry that is a named collection of [[attributes|attributes]] and values, constrained by an [[object-classes|object class]] defined in the [[ad-schema|schema]]. Active Directory Domain Services (AD DS) presents these entries as a hierarchy — the Directory Information Tree (DIT) — in which each entry has exactly one parent, and a [[distinguished-names|distinguished name]] (DN) identifies it uniquely [Microsoft Learn: RFC 4512 §2](https://www.rfc-editor.org/rfc/rfc4512) [Microsoft Learn: AD DS overview](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/virtual-dc/active-directory-domain-services-overview).

Two distinct ideas must be kept separate. The object's **identity** is its `objectGUID`, assigned at creation and never changed by rename or move; its **names** (`sAMAccountName`, `userPrincipalName`, DN) and its `objectSid` are mutable [Microsoft OpenSpecs: MS-ADTS objectClass, RDN, DN](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/85397795-f089-4807-89be-24822570bc2c). Permanent internal references use the GUID; names support navigation and display, and the SID supports access control (see [[security-principals]]).

## Why this exists

The object abstraction gives AD DS one uniform way to store, name, query and protect fundamentally different things — users, groups, computers, OUs, GPO containers, sites and DNS zones — while still letting the schema declare what each kind may contain. Because definitions are themselves stored as objects in the schema [[directory-partitions|partition]], the same LDAP machinery that reads a user also reads the rules governing users [Microsoft Learn: AD DS overview](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/virtual-dc/active-directory-domain-services-overview).

## Technical definition

Every object carries an ordered `objectClass` value list: `top` first and the most specific **structural** class last, with optional auxiliary classes in between. The most specific structural class determines the object's RDN attribute at creation (`cn` for `user`, `ou` for `organizationalUnit`, `dc` for `domainDNS`) [Microsoft OpenSpecs: MS-ADTS objectClass, RDN, DN](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/85397795-f089-4807-89be-24822570bc2c). The object is also a **securable object**: its authorization state is the `nTSecurityDescriptor` attribute, evaluated by the same Windows access-control model used for files and registry keys [Microsoft Learn: How Access Control Works in AD DS](https://learn.microsoft.com/en-us/windows/win32/ad/how-access-control-works-in-active-directory-domain-services).

A specific set of **secret attributes** (`unicodePwd`, `dBCSPwd`, `ntPwdHistory`, `lmPwdHistory`, `supplementalCredentials`, `currentValue`, `priorValue`, and the incoming/outgoing auth secrets) are directory values protected by extended access checks. They are directory data, not local SAM hashes or LSASS in-memory credentials [Microsoft OpenSpecs: MS-ADTS secret attributes](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/85397795-f089-4807-89be-24822570bc2c).

## Architecture / where the information resides

The DIT is a **logical view** produced by the database layer over flat ESE tables; a stored object is a row whose RDN plus parent reference yields its DN, and there is no stored full DN string to rewrite on rename. Physically, one `NTDS.dit` file per domain controller holds data, link and security-descriptor tables, with transaction logs providing durable writes [Microsoft Learn: How the Data Store Works (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772829(v=ws.10)).

**Figure: Object identity and the storage layers behind one entry.**

```mermaid
flowchart TD
    L["LDAP client"] --> DSA["Directory System Agent (Ntdsa.dll in Lsass.exe)"]
    DSA --> DB["Database layer: DIT over flat tables"]
    DB --> ESE["ESE (Esent.dll): data / link / SD tables"]
    ESE --> DIT["NTDS.dit + EDB logs on one DC"]
    DB --> GUID["objectGUID: permanent identity"]
    DB --> NAME["RDN + parent reference -> DN: constructed-like"]
    DB --> SID["objectSid: domain SID + RID"]
    DB --> SD["nTSecurityDescriptor: owner, DACL, SACL"]
```

The diagram separates what is stored from what is derived. `objectGUID`, attribute values and the reference to the parent are stored state; the DN is computed from the parent chain and RDN, while `distinguishedName` and `name` behave like constructed attributes although they are not declared as such. Relevant internal pages: [[ad-database-concepts]], [[directory-data-storage]], [[security-descriptors]].

**Sources:** [Microsoft OpenSpecs: MS-ADTS objectClass, RDN, DN](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/85397795-f089-4807-89be-24822570bc2c); [Microsoft Learn: How the Data Store Works (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772829(v=ws.10)).

## How it works

AD DS exposes four originating update operations — Add, Modify, Move (LDAP Modify DN) and Delete — each processed as an atomic transaction on the DC that receives it [Microsoft Learn: How the Data Store Works (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772829(v=ws.10)). Because the store is multimaster and attribute-granular, a write made on one DC becomes a replicated update on the others; see [[replication]] for that transport. Reads and updates reach the object through LDAP ([[ldap]], [[ldap-operations]]), not by direct database access.

## Relationships with other components

Objects are grouped by [[directory-partitions|naming contexts]]: domain objects in the domain NC, schema definitions in the schema NC, topology in the configuration NC. Objects under an OU inherit delegated ACEs from that container ([[ad-delegation]]), and group membership is stored as linked attributes on group and principal objects ([[groups]]). A principal's SID references are consumed at logon to build a [[security-tokens|token]].

## Concrete example

A newly created `user` object receives `objectGUID` `{…}` permanently; `cn=Alice` as its RDN; `sAMAccountName=alice` and `userPrincipalName=alice@example.com` that can change; an `objectSid` composed of the domain SID plus a RID drawn from the [[fsmo-roles|RID master]] pool; and a `nTSecurityDescriptor` whose DACL controls directory operations on the object itself — distinct from ACLs on files Alice can access.

## Common misconceptions

- **"The DN is the object's identity."** It is a mutable name. The GUID is the stable reference; renaming an OU does not break references held as GUIDs.
- **"One NTDS.dit per partition."** All naming contexts share the same store and tables on a DC; partitions are replication scopes, not files [Microsoft Learn: How the Data Store Works (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772829(v=ws.10)).

## Defensive / administrative relevance

Because a DN can be renamed and a SID can be reissued after migration, audits of "which object" must key on `objectGUID` and, for authorization, on the SIDs actually present in a live token (including [[sid-history]]) rather than on display names. Secret attributes require extended rights; their presence on an object does not imply that every reader can see the value.

## Verification and investigation

Read the object through LDAP/ADSI or [[powershell-ad|PowerShell AD tooling]] and compare `objectGUID`, `objectClass`, `distinguishedName` and `nTSecurityDescriptor`. Use [[adsi-edit]] for the raw descriptor. Per-attribute replication metadata (`msDS-ReplAttributeMetaData`) reveals which DC last wrote a value — one DC's `whenChanged`/`uSNChanged` is **not** a forest-wide fact.

**Version-dependent behavior:** the archived data-store documentation describes the ESE layout for Windows Server 2003–2012-era systems; the core model is architectural, but exact paths, log details and defaults must be verified on the target OS.

## Limitations — What this page does not tell you

This page describes the object as a data and naming abstraction. It does **not** enumerate every class or attribute, define LDAP protocol mechanics, specify the access-check algorithm, cover offline `NTDS.dit` forensics, or explain how a particular authentication protocol builds a token. Those belong to [[object-classes]], [[attributes]], [[ldap]], [[permission-evaluation]] and [[authentication-fundamentals]].

## Related concepts

- [[ad-schema]] — definitions of what an object may contain
- [[object-classes]] — the structural/auxiliary classes an instance follows
- [[attributes]] — the stored values and their metadata
- [[distinguished-names]] — how names are derived
- [[directory-data-storage]] — the NTDS.dit/ESE physical store
- [[ldap]] — the access protocol that exposes objects
