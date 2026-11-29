---
title: "Collection Scope"
section: bh
slug: collection-scope
aliases: ["Collection Dependencies", "Scope", "Collection Coverage"]
summary: "The set of domains, hosts, objects, attributes, privileges and time windows that bound collected evidence, and the consequences of each boundary."
evidence: collected
related:
  - data-collection
  - collectors
  - data-limitations
  - what-bh-does-not-represent
  - bh-vs-effective-state
  - ldap-collection
  - sessions-and-local-groups
refs:
  - title: "SharpHound Community Edition Flags"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/ce-collection/sharphound-flags.md"
    section: "Enumeration, output, connection and performance flags"
    date: "n.d."
  - title: "SharpHound Enterprise Cross-Trust Collection"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/enterprise-collection/cross-trust.md"
    section: "Default scope; multi-domain; selective auth; external trusts"
    date: "n.d."
  - title: "Least-Privileged Collection in SharpHound"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/enterprise-collection/least-privileged-collection.md"
    section: "Delegated reads; dMSA; remote SAM; sessions; registry"
    date: "n.d."
  - title: "Privileged Collection in SharpHound"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/enterprise-collection/privileged-collection.md"
    section: "Privileged scan analogy; accuracy caveat"
    date: "n.d."
  - title: "SharpHound Data Collection and Permissions"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md"
    section: "Permissions by data category; host API requirements"
    date: "n.d."
  - title: "Data Reconciliation and Retention"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/enterprise-collection/data-retention.md"
    section: "Last seen; TTLs; absence semantics"
    date: "n.d."
  - title: "Search and pathfinding"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/analyze-data/explore/search.md"
    section: "ETAC; user-visible graph scope"
    date: "n.d."
  - title: "CommonProperties.cs (SharpHoundCommon)"
    author: "SpecterOps"
    url: "https://raw.githubusercontent.com/SpecterOps/SharpHoundCommon/68a68c6eab5375b46f975274b16ff1acdc35dc48/src/CommonLib/LdapQueries/CommonProperties.cs"
    section: "Pinned LDAP property sets"
    date: "n.d."
  - title: "BloodHound JSON Formats"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/integrations/bloodhound-api/json-formats.md"
    section: "meta.methods bitmask; type; count; version"
    date: "n.d."
---

## Overview

Collection scope is the set of boundaries that decide what a collector can put into a dataset: which domains and trusts, which hosts, which objects and attributes, which methods, which privileges, and which time window. It is the most important determinant of graph completeness.

**Evidence layer:** scope governs **collected** evidence and therefore every derived or modeled result built upon it. A BloodHound graph is a point-in-time model of collected data — not a live Windows configuration evaluator and not an authoritative source of effective permissions. See [[what-bh-does-not-represent]], [[data-limitations]] and [[bh-vs-effective-state]].

## Why this exists

A graph cannot contain a fact nobody collected. SpecterOps compares privileged collection to a privileged vulnerability scan and warns that without it the picture of risk is "limited and less accurate" [SpecterOps: Privileged Collection](https://bloodhound.specterops.io/collect-data/enterprise-collection/privileged-collection.md). Understanding scope is therefore a prerequisite for interpreting absence: a missing edge is not evidence that the underlying relationship vanished.

## Six dimensions of scope

1. **Domain and trust scope.** By default SharpHound Enterprise collects only from the domain of its service account. Multi-domain or all-trusting-domain scope must be configured explicitly; selective authentication requires explicit read permissions; external trusts require a forest search order or disabling `ForceLDAPKerberosAuth` for NTLM fallback [SpecterOps: Cross-Trust Collection](https://bloodhound.specterops.io/collect-data/enterprise-collection/cross-trust.md). Even then, encryption-type mismatches, authentication silos, IPSec and network restrictions can block trust use — see [[trust-collection]].
2. **Host scope.** Host contact is governed by method choice and flags: `DCOnly` never touches member systems, `ComputerOnly` does not collect directory data, and the flags document includes exclusions such as `--ExcludeDCs`, `--ComputerFile` and stealth/port-check controls [SpecterOps: SharpHound CE Flags](https://bloodhound.specterops.io/collect-data/ce-collection/sharphound-flags.md). Offline hosts and port-445 pre-check timeouts simply do not answer.
3. **Object and attribute scope.** LDAP reads are limited to pinned property sets in `CommonProperties.cs` unless an all-properties option is used [SpecterOps: CommonProperties.cs](https://raw.githubusercontent.com/SpecterOps/SharpHoundCommon/68a68c6eab5375b46f975274b16ff1acdc35dc48/src/CommonLib/LdapQueries/CommonProperties.cs); [SpecterOps: SharpHound CE Flags](https://bloodhound.specterops.io/collect-data/ce-collection/sharphound-flags.md). dMSA objects and the Deleted Objects container need extra delegation [SpecterOps: Least-Privileged Collection](https://bloodhound.specterops.io/collect-data/enterprise-collection/least-privileged-collection.md).
4. **Method scope.** `Default` mixes directory LDAP with common host data; `All` runs every supported method; `Session` and `LoggedOn` differ in privilege expectations [SpecterOps: SharpHound CE Flags](https://bloodhound.specterops.io/collect-data/ce-collection/sharphound-flags.md); [[data-collection]] maps methods to sources.
5. **Privilege scope.** Most directory data is readable by `Authenticated Users`. Local groups require Administrator rights by default on newer Windows versions, user-right enumeration is limited to local Administrators with no documented least-privilege alternative, and session enumeration is privileged; delegation is possible for remote SAM and registry access [SpecterOps: Data Collection and Permissions](https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md); [SpecterOps: Least-Privileged Collection](https://bloodhound.specterops.io/collect-data/enterprise-collection/least-privileged-collection.md). Running as a domain user does not make the account Domain Admin, but it also does not unlock elevated host APIs.
6. **Temporal and visibility scope.** Nodes carry last-collected and last-seen values; BHE reconciliation keeps most data on a TTL and treats `HasSession` separately because it represents behavior [SpecterOps: Reconciliation and Retention](https://bloodhound.specterops.io/collect-data/enterprise-collection/data-retention.md). ETAC limits search and pathfinding to environments the UI user may access, so two users can see different graphs from the same data [SpecterOps: Search and pathfinding](https://bloodhound.specterops.io/analyze-data/explore/search.md).

These dimensions compound rather than substitute for one another. A domain can be in scope while its host data is not; a host can be contacted while user-right collection fails for lack of local Administrator rights; an object can be readable while the attributes of interest fall outside the pinned property set. Each gap removes evidence without producing an explicit "not collected" marker in the graph. The practical indicators are the collector's metadata and the timestamps attached to nodes and edges [SpecterOps: JSON Formats](https://bloodhound.specterops.io/integrations/bloodhound-api/json-formats.md); [SpecterOps: Reconciliation and Retention](https://bloodhound.specterops.io/collect-data/enterprise-collection/data-retention.md).

**Figure: Scope filters before any graph modeling.**
```mermaid
flowchart TD
  F["Forests and domains in the environment"] --> D["Configured domain / trust scope"]
  D --> O["Objects and pinned attributes readable by the account"]
  O --> H["Hosts reachable by the chosen methods"]
  H --> P["Host APIs allowed by privileges"]
  P --> T["Observations within the collection window"]
  T --> J["Collected JSON"]
  J --> G["Modeled graph"]
  E["Analyst exclusions and ETAC"] -.-> G
```

Solid arrows narrow what can be collected; the dashed arrow marks post-collection filtering that changes what is *displayed* without changing what was collected. **Sources:** [SpecterOps: Cross-Trust Collection](https://bloodhound.specterops.io/collect-data/enterprise-collection/cross-trust.md); [SpecterOps: SharpHound CE Flags](https://bloodhound.specterops.io/collect-data/ce-collection/sharphound-flags.md); [SpecterOps: Least-Privileged Collection](https://bloodhound.specterops.io/collect-data/enterprise-collection/least-privileged-collection.md); [SpecterOps: Reconciliation and Retention](https://bloodhound.specterops.io/collect-data/enterprise-collection/data-retention.md); [SpecterOps: Search and pathfinding](https://bloodhound.specterops.io/analyze-data/explore/search.md).

## Consequences for interpretation

Within scope, collected data supports conclusions about what existed and how it was configured at collection time. Outside scope it supports no conclusion at all. A principal absent from a restricted domain, a host that did not answer, or an attribute missing from a pinned set produces the same visible result: nothing in the graph. [[data-interpretation]] develops this asymmetry; [[evidence-sources-and-reliability]] compares it with other evidence sources.

## Verification and investigation

Inspect the `meta.methods` bitmask in collector output to learn what a dataset was asked to collect [SpecterOps: JSON Formats](https://bloodhound.specterops.io/integrations/bloodhound-api/json-formats.md). Compare node last-collected and last-seen timestamps, check trust and host exclusions, and confirm the collector version because modeling features are version-gated. Verify important findings with [[adsi-edit]], [[gpmc]] or [[gp-results-tool]] rather than relying on an empty graph.

## Limitations — What this page does not tell you

This page does not tell you whether an environment is complete, whether excluded hosts exist, or whether a missing edge means a relationship is gone. It does not evaluate effective permissions or effective host configuration. A BloodHound graph is a point-in-time model of collected data — not a live Windows configuration evaluator and not an authoritative source of effective permissions. See [[what-bh-does-not-represent]], [[data-limitations]] and [[bh-vs-effective-state]].

## Related concepts

- [[collection-output]] — the metadata that records which methods ran.
- [[trust-collection]] — where domain scope bites hardest.
- [[data-limitations]] — the consequences of incomplete visibility.
