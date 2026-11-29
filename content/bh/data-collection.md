---
title: "Data Collection"
section: bh
slug: data-collection
aliases: ["Collection Methods", "Collection Types"]
summary: "The pipeline page describing how collectors select directory and host sources, and what each method family does and does not cover."
evidence: collected
related:
  - collectors
  - collection-scope
  - ldap-collection
  - collection-output
  - data-limitations
  - bh-vs-effective-state
  - what-bh-does-not-represent
refs:
  - title: "SharpHound Community Edition Flags"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/ce-collection/sharphound-flags.md"
    section: "Enumeration, output, loop, connection and performance flags"
    date: "n.d."
  - title: "SharpHound Data Collection and Permissions"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md"
    section: "Method-to-source mapping; permissions by data category"
    date: "n.d."
  - title: "SharpHound Community Edition"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/ce-collection/sharphound.md"
    section: "Basic Usage; Session Loop"
    date: "n.d."
  - title: "Data Collection (overview)"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/overview.md"
    section: "BHE vs CE collection surfaces; data quality"
    date: "n.d."
  - title: "Least-Privileged Collection in SharpHound"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/enterprise-collection/least-privileged-collection.md"
    section: "Delegated reads; elevated host APIs"
    date: "n.d."
  - title: "SharpHound (GitHub repository, 2.X branch)"
    author: "SpecterOps"
    url: "https://github.com/SpecterOps/SharpHound"
    section: "README: CLI arguments and domain-user context"
    date: "n.d."
---

## Overview

Data collection is the selection and retrieval of source data by a [[collectors|collector]]. In BloodHound CE the selection is expressed as collection methods; BHE uses scan-type names that are documented as collecting effectively the same data [SpecterOps: Data Collection](https://bloodhound.specterops.io/collect-data/overview.md); [SpecterOps: Data Collection and Permissions](https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md).

**Evidence layer:** everything in this stage is **collected** evidence. A BloodHound graph is a point-in-time model of collected data — not a live Windows configuration evaluator and not an authoritative source of effective permissions. See [[what-bh-does-not-represent]], [[data-limitations]] and [[bh-vs-effective-state]].

## Why this exists

No single API exposes all the facts a privilege graph needs. Directory object attributes and security descriptors come from LDAP; local group membership comes from remote SAM; logon observations come from workstation APIs; user rights come from LSA; registry configuration comes from WMI or Remote Registry [SpecterOps: Data Collection and Permissions](https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md). Method families exist so an operator can choose which sources to touch, with which privileges and with what coverage trade-off.

## Method families

The CE flags document enumerates combined and specialized methods [SpecterOps: SharpHound CE Flags](https://bloodhound.specterops.io/collect-data/ce-collection/sharphound-flags.md):

| Method | Principal source | Host contact |
|---|---|---|
| `Default` | Directory LDAP plus common host data | Yes |
| `DCOnly` | Domain controllers only; no member systems | No |
| `ComputerOnly` | Host-derived data only | Yes |
| `Session` / `LoggedOn` | Logon observations | Yes |
| `All` | Every supported method | Yes |
| Specialized | `ACL`, `Group`, `Trusts`, `Site`, `Container`, `GPOLocalGroup`, `UserRights`, `CARegistry`, `DCRegistry`, `CertServices`, and others | Varies |

`Default`, `DCOnly` and `All` include the LDAP-oriented categories; `Default` and `All` also reach member systems [SpecterOps: SharpHound CE Flags](https://bloodhound.specterops.io/collect-data/ce-collection/sharphound-flags.md). `DCOnly` nevertheless attempts a GPO-to-computer local-group correlation without touching hosts — an inference documented in [[gpo-related-data]] [SpecterOps: SharpHound CE Flags](https://bloodhound.specterops.io/collect-data/ce-collection/sharphound-flags.md).

**Figure: Method families and their sources.**
```mermaid
flowchart TD
  D["Domain controllers via LDAP"] --> DC["DCOnly"]
  D --> DF["Default"]
  H["Domain-joined hosts"] --> DF
  H --> CO["ComputerOnly"]
  H --> SE["Session / LoggedOn"]
  DC --> J["Collected JSON per type"]
  DF --> J
  CO --> J
  SE --> J
  AL["All"] --> J
  SP["Specialized methods: ACL, Group, Trusts, Site, registry"] --> J
```

The diagram separates source systems from method families and shows that all roads end in the same serialized collected data. It does not show evaluation: none of these methods computes an access decision or an RSoP. **Sources:** [SpecterOps: SharpHound CE Flags](https://bloodhound.specterops.io/collect-data/ce-collection/sharphound-flags.md); [SpecterOps: Data Collection and Permissions](https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md); [SpecterOps: Data Collection overview](https://bloodhound.specterops.io/collect-data/overview.md).

## How collection proceeds

A collector runs in a domain-user context, queries the configured domain controllers and, where the method set requires it, contacts member systems [SpecterOps: SharpHound README](https://github.com/SpecterOps/SharpHound). Elevated data requires elevated or delegated rights: by default, remote SAM calls require Administrator rights on Windows 10 1607 / Server 2016 and later, user-right enumeration requires local Administrators, and session enumeration is privileged [SpecterOps: Data Collection and Permissions](https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md); [SpecterOps: Least-Privileged Collection](https://bloodhound.specterops.io/collect-data/enterprise-collection/least-privileged-collection.md). In CE, session collection may be looped, with a documented default loop duration of two hours [SpecterOps: SharpHound CE](https://bloodhound.specterops.io/collect-data/ce-collection/sharphound.md). Results are written as JSON objects and zipped for ingestion — see [[collection-output]].

## Limitations — What this page does not tell you

This page does not tell you which method set was used for an existing dataset, whether every targeted host answered, or whether the resulting graph is complete. Collection is scope- and privilege-dependent; see [[collection-scope]] and [[data-limitations]]. It does not tell you effective permissions or effective configuration: a BloodHound graph is a point-in-time model of collected data — not a live Windows configuration evaluator and not an authoritative source of effective permissions. See [[what-bh-does-not-represent]] and [[bh-vs-effective-state]].

## Related concepts

- [[ldap-collection]] — the directory half of collection.
- [[computer-collection]] — the host half.
- [[collection-output]] — serialization and ingest.
- [[data-processing]] — what happens after collection.
