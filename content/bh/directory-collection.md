---
title: "Directory Collection"
section: bh
slug: directory-collection
aliases: ["Object Collection", "AD Object Collection"]
summary: "How collected LDAP objects become directory nodes and containment relationships, and which directory facts the graph cannot establish."
evidence: collected
related:
  - ad-objects
  - ldap-collection
  - graph-modeling
  - computer-collection
  - data-limitations
  - bh-vs-effective-state
  - what-bh-does-not-represent
refs:
  - title: "SharpHound Data Collection and Permissions"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md"
    section: "AD Structure; enumerated objects per container"
    date: "n.d."
  - title: "CommonProperties.cs (SharpHoundCommon)"
    author: "SpecterOps"
    url: "https://raw.githubusercontent.com/SpecterOps/SharpHoundCommon/68a68c6eab5375b46f975274b16ff1acdc35dc48/src/CommonLib/LdapQueries/CommonProperties.cs"
    section: "Pinned LDAP property sets"
    date: "n.d."
  - title: "Computer (node)"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/nodes/computer.md"
    section: "Node properties: lastLogon, LAPS, AdminSDHolder, azvmid"
    date: "n.d."
  - title: "Domain (node)"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/nodes/domain.md"
    section: "Domain properties; functional level"
    date: "n.d."
  - title: "About BloodHound Nodes"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/nodes/overview.md"
    section: "Node concept; Entity Panel"
    date: "n.d."
  - title: "Data Reconciliation and Retention"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/enterprise-collection/data-retention.md"
    section: "Last collected / last seen; absence semantics"
    date: "n.d."
  - title: "Release Notes v8.0.0"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/release-notes/v8-0-0.md"
    section: "Reverted Contains changes; inherited-ACE tracking"
    date: "2025-07-29"
---

## Overview

Directory collection is the retrieval of Active Directory Domain Services (AD DS) objects — users, groups, computers, GPOs, OUs, containers, sites and domain objects — and their properties through [[ldap-collection]]. The collector enumerates objects in every scoped container and reads pinned attribute sets [SpecterOps: Data Collection and Permissions](https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md); [SpecterOps: CommonProperties.cs](https://raw.githubusercontent.com/SpecterOps/SharpHoundCommon/68a68c6eab5375b46f975274b16ff1acdc35dc48/src/CommonLib/LdapQueries/CommonProperties.cs).

**Evidence layer:** this is **collected** directory data, later rendered as **modeled** nodes. A BloodHound graph is a point-in-time model of collected data — not a live Windows configuration evaluator and not an authoritative source of effective permissions. See [[what-bh-does-not-represent]], [[data-limitations]] and [[bh-vs-effective-state]].

## Where the data lives

The source is the Domain Naming Context and Configuration Naming Context on domain controllers, reached by LDAP with `Default`, `DCOnly` and `All` methods [SpecterOps: Data Collection and Permissions](https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md). Attributes are those pinned by the collector library, including `objectSid`, `objectGUID`, `distinguishedName`, `userAccountControl`, `dNSHostName`, `operatingSystem`, `passwordLastSet`, `sIDHistory`, `servicePrincipalName`, `adminCount`, `gPCFileSysPath`, `domainFunctionalLevel` and `machineAccountQuota` [SpecterOps: CommonProperties.cs](https://raw.githubusercontent.com/SpecterOps/SharpHoundCommon/68a68c6eab5375b46f975274b16ff1acdc35dc48/src/CommonLib/LdapQueries/CommonProperties.cs). Security descriptors are handled separately — see [[acl-collection]].

## Provenance analysis (nine points)

| Aspect | Assessment |
|---|---|
| Source | Domain controllers; Domain and Configuration naming contexts. |
| Type | Object identity, lifecycle metadata, configuration attributes and container hierarchy. |
| Mechanism | Signed LDAP enumeration of scoped containers; `Default`, `DCOnly`, `All`, `ObjectProps`. |
| Representation | Snapshot of objects and attributes as stored in AD at collection time. |
| Modeling | Typed nodes (User, Computer, Group, Domain, OU, Container, GPO, Site) and `Contains` containment. |
| Can conclude | Which objects existed, their reported attributes, hierarchy and basic delegation/LAPS indicators. |
| Cannot conclude | That a host is reachable or patched; that `lastLogon` is authoritative across DCs; that missing objects never existed. |
| Blind spots | Out-of-scope domains, restricted dMSA and Deleted Objects reads, attributes outside pinned sets. |
| Provenance | **Collected directly** via LDAP; LAPS-enabled, AdminSDHolder protection and High Value markings are **derived**. |

*Sources for table points: [SpecterOps: Data Collection and Permissions](https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md); [SpecterOps: CommonProperties.cs](https://raw.githubusercontent.com/SpecterOps/SharpHoundCommon/68a68c6eab5375b46f975274b16ff1acdc35dc48/src/CommonLib/LdapQueries/CommonProperties.cs); [SpecterOps: Computer node](https://bloodhound.specterops.io/resources/nodes/computer.md); [SpecterOps: Domain node](https://bloodhound.specterops.io/resources/nodes/domain.md); [SpecterOps: About Nodes](https://bloodhound.specterops.io/resources/nodes/overview.md); [SpecterOps: Reconciliation and Retention](https://bloodhound.specterops.io/collect-data/enterprise-collection/data-retention.md).*

## How collection becomes nodes

The ingestor maps collected object types to [[nodes]]: the Computer node exposes reported operating system, LAPS and AdminSDHolder indicators, while the Domain node exposes functional level [SpecterOps: Computer node](https://bloodhound.specterops.io/resources/nodes/computer.md); [SpecterOps: Domain node](https://bloodhound.specterops.io/resources/nodes/domain.md). Container relationships become [[edges|edges]] such as `Contains`, which is version-dependent: v7.6.0 changes were reverted in v8.0 for performance [SpecterOps: v8.0 Release Notes](https://bloodhound.specterops.io/resources/release-notes/v8-0-0.md). A valuable distinction is that `lastLogon` is not the replicated `lastLogonTimestamp`; the latter updates only under a documented threshold, so neither is a live logon indicator [SpecterOps: Computer node](https://bloodhound.specterops.io/resources/nodes/computer.md). Reconciliation uses `last collected` and `last seen` values, and lack of visibility in one collection does not mean an object ceased to exist [SpecterOps: Reconciliation and Retention](https://bloodhound.specterops.io/collect-data/enterprise-collection/data-retention.md).

## Limitations — What this page does not tell you

This page does not tell you the effective state of a host, the current privilege of a principal, or the contents of SYSVOL policy files. It does not establish that a reported operating system or logon timestamp is current. A BloodHound graph is a point-in-time model of collected data — not a live Windows configuration evaluator and not an authoritative source of effective permissions. See [[what-bh-does-not-represent]], [[data-limitations]] and [[bh-vs-effective-state]].

## Related concepts

- [[ad-objects]] — the directory objects this collection mirrors.
- [[ldap-collection]] — the mechanism that retrieves them.
- [[graph-modeling]] — the transformation into typed nodes.
