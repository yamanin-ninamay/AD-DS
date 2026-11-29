---
title: "LDAP"
section: directory
slug: ldap
aliases: ["Lightweight Directory Access Protocol", "LDAP bind", "LDAP URL"]
summary: "LDAP is the primary network access protocol through which clients read and modify AD DS directory data; it exposes a logical DIT over the DC's NTDS.dit store and is distinct from replication transport."
evidence: source
related:
  - ldap-operations
  - distinguished-names
  - ad-objects
  - directory-partitions
  - global-catalog
  - ldap-authentication
refs:
  - title: "RFC 4512: Lightweight Directory Access Protocol (LDAP): Directory Information Models"
    author: "K. Zeilenga (Ed.), IETF"
    url: "https://www.rfc-editor.org/rfc/rfc4512"
    section: "§2 Model of Directory User Information; §2.4 Object Classes; §3.4 Operational Attributes"
    date: "2006-06"
  - title: "[MS-ADTS]: rootDSE Attributes"
    author: "Microsoft OpenSpecs"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/96f7b086-1ca3-4764-9a08-33f8f7a543db"
    section: "All rootDSE attributes; read-only/operational; version support"
    date: "n.d."
  - title: "Serverless Binding and RootDSE"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/ad/serverless-binding-and-rootdse"
    section: "rootDSE as namespace discovery point; serverless binding"
    date: "2018-05-31"
  - title: "[MS-ADOD]: Introduction"
    author: "Microsoft OpenSpecs"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adod/9003d65b-05eb-4ba1-a006-dd617476319d"
    section: "Core protocol LDAP v3; directory replication; GC"
    date: "2024-10-30"
  - title: "How the Data Store Works"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772829(v=ws.10)"
    section: "Data Store Protocols; LDAP Information Model (archived)"
    date: "n.d."
---

## Overview

LDAP (Lightweight Directory Access Protocol) is the primary **directory access** protocol in AD DS: clients bind to a domain controller, search for [[ad-objects|entries]] by [[distinguished-names|DN]], read their [[attributes]], and submit Add/Modify/Move/Delete updates [Microsoft OpenSpecs: MS-ADOD Introduction](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adod/9003d65b-05eb-4ba1-a006-dd617476319d). It is not the replication protocol: DC-to-DC synchronization uses DRS RPC (MS-DRSR), with MS-SAMS for urgent changes, even though both mechanisms ultimately operate on the same store.

AD DS supports LDAP v2 (RFC 1777) and LDAP v3 (the RFC 4510 series); **LDAP v3 is the interoperable standard** and supports controls, extended operations and SASL mechanisms [Microsoft Learn: How the Data Store Works (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772829(v=ws.10)). LDAP runs over TCP: the default port is **389**, the Global Catalog uses **3268**, and GC over SSL uses **3269** [Microsoft OpenSpecs: MS-ADOD Introduction](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adod/9003d65b-05eb-4ba1-a006-dd617476319d).

## Why this exists

LDAP gives applications a protocol-level, implementation-independent way to query directory data without reading `NTDS.dit` directly. The database layer translates between the flat ESE tables and the hierarchical DIT, so a client sees entries, attributes and object classes rather than rows and indexes [Microsoft Learn: How the Data Store Works (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772829(v=ws.10)).

## Technical definition

The LDAP information model defines entries in a DIT; an entry consists of an attribute description plus one or more values; each entry has exactly one parent; an RDN is an attribute-value assertion unique among siblings; and a DN is the recursive concatenation of RDNs to the partition root. [[object-classes|Object classes]] may be abstract, structural or auxiliary, with structural classes deriving from `top` [Microsoft Learn: RFC 4512 §2](https://www.rfc-editor.org/rfc/rfc4512).

Two attribute categories matter to a query. **Operational attributes** (for example `createTimestamp`, `modifyTimestamp`, `namingContexts`) are not returned by a normal read and must be explicitly requested; AD's `distinguishedName` and `name` behave like constructed attributes even though they are not formally declared as such [Microsoft Learn: RFC 4512 §3.4](https://www.rfc-editor.org/rfc/rfc4512) [Microsoft OpenSpecs: MS-ADTS objectClass, RDN, DN](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/85397795-f089-4807-89be-24822570bc2c). Constructed attributes cannot be used in search filters.

## Architecture / where the information resides

**Figure: LDAP as the client-facing view over one DC's directory store.**

```mermaid
flowchart TD
    C["LDAP client / application"] -->|"bind + search/update"| R["rootDSE on one DC"]
    R -->|"namingContexts / defaultNamingContext"| NC["Directory partitions: domain, configuration, schema"]
    R -->|"dsServiceName / serverName"| DS["NTDS Settings object"]
    C -->|"query port 389"| DSA["Directory System Agent"]
    C -->|"query port 3268/3269"| GC["Global Catalog partial replica"]
    DSA --> DB["Database layer -> ESE -> NTDS.dit"]
    DB --> SD["nTSecurityDescriptor: access check on each operation"]
```

The diagram shows that a client first discovers *which* partitions a given DC hosts through rootDSE, then addresses entries inside those partitions; reads and writes pass through the DC's DSA and are checked against each object's security descriptor. The GC is a distinct read-only port exposing a partial attribute set across the forest. See also [[directory-partitions]], [[global-catalog]], [[security-descriptors]].

**Sources:** [Microsoft Learn: Serverless Binding and RootDSE](https://learn.microsoft.com/en-us/windows/win32/ad/serverless-binding-and-rootdse); [Microsoft OpenSpecs: MS-ADTS rootDSE Attributes](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/96f7b086-1ca3-4764-9a08-33f8f7a543db).

## Relevant components

**rootDSE** is the root of the DIT *on one directory server*. It is not part of any namespace and has no schema class; it exists to describe that server and its DIT. Key attributes include `namingContexts`, `defaultNamingContext`, `rootDomainNamingContext`, `schemaNamingContext`, `configurationNamingContext`, `dsServiceName`, `serverName`, `highestCommittedUSN`, `isGlobalCatalogReady` and functional levels. All rootDSE attributes are read-only; write attempts return `unwillingToPerform` [Microsoft OpenSpecs: MS-ADTS rootDSE Attributes](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/96f7b086-1ca3-4764-9a08-33f8f7a543db).

Binding can be **serverless** (`LDAP://rootDSE`), in which case a DC from the caller's domain/site is selected; this is the documented discovery point for namespace information rather than an assumption about any particular DC [Microsoft Learn: Serverless Binding and RootDSE](https://learn.microsoft.com/en-us/windows/win32/ad/serverless-binding-and-rootdse).

## How it works

A client establishes an LDAP session, binds (see [[ldap-authentication]] for bind semantics), submits requests with a base DN and scope, and receives results plus any referrals to other partitions or domains. The actual request set — search filters, update operations and result codes — is covered in [[ldap-operations]]. Because AD DS is multimaster, the DC that accepts a write originates the update and replicates it; a client reading from a different DC may temporarily observe the older value.

## Relationships with other components

LDAP exposes the schema NC and configuration NC as ordinary entries, so the same protocol can read `attributeSchema`/`classSchema` definitions ([[ad-schema]]), `crossRef` partition records ([[directory-partitions]]) and `controlAccessRight` objects. [[replication]] transports changes between DCs; LDAP exposes the result to clients. Access to any entry is gated by the DACL on its `nTSecurityDescriptor` ([[ad-acls]]).

## Concrete example

To discover the domain partition on the DC it reaches, a client binds to `LDAP://rootDSE`, reads `defaultNamingContext` and then uses that DN as the base for searches. Reading `namingContexts` separately reveals schema, configuration and any application partitions. A different DC can return a different `highestCommittedUSN` or NC list, so results are per-server observations.

## Common misconceptions

- **"LDAP is how DCs replicate."** Replication is a separate RPC-based protocol; LDAP is client access [Microsoft OpenSpecs: MS-ADOD Introduction](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adod/9003d65b-05eb-4ba1-a006-dd617476319d).
- **"rootDSE is part of the domain tree."** It is outside every namespace and describes one server [Microsoft Learn: Serverless Binding and RootDSE](https://learn.microsoft.com/en-us/windows/win32/ad/serverless-binding-and-rootdse).

## Defensive / administrative relevance

Queries should be scoped against discovered NCs rather than hard-coded DNs, and audit results should note which DC was contacted. Because some attributes are operational or constructed, absence from a default result set does not prove absence from the directory.

**Version-dependent behavior:** LDAP v2 is legacy; v3 is the interoperable standard. The availability of specific controls, extensions and SASL mechanisms is server- and version-dependent and should be read from rootDSE operational attributes (`supportedControl`, `supportedExtension`, `supportedSASLMechanisms`) rather than assumed.

## Verification and investigation

Read rootDSE (`Get-ADRootDSE` or an LDAP browser) to confirm NCs, GC readiness and supported features. Use [[powershell-ad]] or [[adsi-edit]] to request operational attributes explicitly, and compare results from multiple DCs before treating a value as forest-wide.

## Limitations — What this page does not tell you

This page establishes LDAP's role, information model, ports and discovery surface. It does **not** detail search syntax and update operations ([[ldap-operations]]), bind/credential mechanics ([[ldap-authentication]]), schema field semantics ([[ad-schema]]), replication internals ([[replication]]), or authorization evaluation ([[permission-evaluation]]). It also does not document vendor-specific client libraries.

## Related concepts

- [[ldap-operations]] — bind, search and update requests
- [[distinguished-names]] — naming within the DIT
- [[ad-objects]] — the entries LDAP exposes
- [[directory-partitions]] — the NCs discovered through rootDSE
- [[global-catalog]] — the forest-wide partial replica
- [[ldap-authentication]] — how binds establish identity
