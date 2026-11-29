---
title: "LDAP Collection"
section: bh
slug: ldap-collection
aliases: ["LDAP Collection Method", "LDAP Query Collection"]
summary: "How the collector reads directory objects, attributes and security descriptors from domain controllers, and what those reads can and cannot establish."
evidence: collected
related:
  - ldap
  - directory-collection
  - acl-collection
  - data-collection
  - collection-scope
  - data-limitations
  - bh-vs-effective-state
  - what-bh-does-not-represent
refs:
  - title: "SharpHound Data Collection and Permissions"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md"
    section: "AD Structure; permissions; LDAP queries"
    date: "n.d."
  - title: "CommonProperties.cs (SharpHoundCommon)"
    author: "SpecterOps"
    url: "https://raw.githubusercontent.com/SpecterOps/SharpHoundCommon/68a68c6eab5375b46f975274b16ff1acdc35dc48/src/CommonLib/LdapQueries/CommonProperties.cs"
    section: "Pinned LDAP property sets per collection method"
    date: "n.d."
  - title: "Least-Privileged Collection in SharpHound"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/enterprise-collection/least-privileged-collection.md"
    section: "Delegated reads; dMSA; Deleted Objects container"
    date: "n.d."
  - title: "SharpHound Community Edition Flags"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/ce-collection/sharphound-flags.md"
    section: "Enumeration options; CollectAllProperties"
    date: "n.d."
  - title: "SharpHound Common (GitHub repository)"
    author: "SpecterOps"
    url: "https://github.com/SpecterOps/SharpHoundCommon"
    section: "README: common library used by SharpHound"
    date: "n.d."
  - title: "About BloodHound Nodes"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/nodes/overview.md"
    section: "Node concept; derived display values"
    date: "n.d."
  - title: "Computer (node)"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/nodes/computer.md"
    section: "lastLogon vs replicated timestamp; LAPS; AdminSDHolder"
    date: "n.d."
---

## Overview

LDAP collection is the directory half of BloodHound collection: signed LDAP queries against a domain controller retrieve the objects, attributes and security descriptors that become most graph nodes. [[ldap]] and [[ldap-operations]] define the protocol; this page defines what the collector asks for. [[directory-collection]] covers the resulting object view.

**Evidence layer:** LDAP results are **collected** source data. A BloodHound graph is a point-in-time model of collected data — not a live Windows configuration evaluator and not an authoritative source of effective permissions. See [[what-bh-does-not-represent]], [[data-limitations]] and [[bh-vs-effective-state]].

## What is read and how

SharpHound uses LDAP namespace functions against domain controllers as a domain user; `Authenticated Users` can read most of the relevant data by default [SpecterOps: Data Collection and Permissions](https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md). The property sets are pinned in `CommonProperties.cs` in SharpHoundCommon, the shared library maintained by the BloodHound Enterprise Engineering team [SpecterOps: SharpHoundCommon](https://github.com/SpecterOps/SharpHoundCommon); [SpecterOps: CommonProperties.cs](https://raw.githubusercontent.com/SpecterOps/SharpHoundCommon/68a68c6eab5375b46f975274b16ff1acdc35dc48/src/CommonLib/LdapQueries/CommonProperties.cs). Those sets include identity attributes (`objectSid`, `objectGUID`, `distinguishedName`, `sAMAccountName`), lifecycle fields (`passwordLastSet`, `lastLogon`, `lastLogonTimestamp`), delegation fields (`msDS-AllowedToDelegateTo`, `msDS-AllowedToActOnBehalfOfOtherIdentity`), GPO metadata (`gPCFileSysPath`, `gpOptions`) and trust attributes (`trustAttributes`, `trustDirection`, `trustType`). Restricted environments need delegated `Read Property` and `Read Permissions`; dMSA objects and the Deleted Objects container require additional delegation [SpecterOps: Least-Privileged Collection](https://bloodhound.specterops.io/collect-data/enterprise-collection/least-privileged-collection.md). By default only attributes in the pinned sets are collected; the flags document exposes an all-properties option [SpecterOps: SharpHound CE Flags](https://bloodhound.specterops.io/collect-data/ce-collection/sharphound-flags.md).

## Provenance analysis (nine points)

| Aspect | Assessment |
|---|---|
| Source | AD DS domain controllers, Domain and Configuration naming contexts, via LDAP. |
| Type | Object identity, lifecycle, delegation, GPC metadata, trust attributes, group `member`, and `nTSecurityDescriptor`. |
| Mechanism | Signed LDAP searches by a domain-user collector; combined methods such as `Default`, `DCOnly`, `All`. |
| Representation | Point-in-time directory values as stored in AD — not host state or application state. |
| Modeling | Typed nodes, `MemberOf`, `Contains`, `GPLink`, trust and ACL family edges derived later. |
| Can conclude | Which objects existed, their attributes, container hierarchy and group nesting at collection time. |
| Cannot conclude | Current runtime state, host patch level, or authoritative logon time: `lastLogon` is not the replicated `lastLogonTimestamp` (~14-day threshold). |
| Blind spots | Unscoped domains, restricted dMSA/deleted objects, and attributes outside pinned sets. |
| Provenance | Mostly **collected directly**; displayed interpretations (replicated last logon, LAPS-enabled, High Value) are **derived/calculated**. |

*Sources for table points: [SpecterOps: Data Collection and Permissions](https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md); [SpecterOps: CommonProperties.cs](https://raw.githubusercontent.com/SpecterOps/SharpHoundCommon/68a68c6eab5375b46f975274b16ff1acdc35dc48/src/CommonLib/LdapQueries/CommonProperties.cs); [SpecterOps: Least-Privileged Collection](https://bloodhound.specterops.io/collect-data/enterprise-collection/least-privileged-collection.md); [SpecterOps: SharpHound CE Flags](https://bloodhound.specterops.io/collect-data/ce-collection/sharphound-flags.md); [SpecterOps: About Nodes](https://bloodhound.specterops.io/resources/nodes/overview.md); [SpecterOps: Computer node](https://bloodhound.specterops.io/resources/nodes/computer.md); [SpecterOps: Documentation index](https://bloodhound.specterops.io/_llms/blood-hound.txt).*

## Limitations — What this page does not tell you

This page does not tell you the effective access of any principal, the effective configuration of any host, or whether an LDAP-read attribute is still current. It does not enumerate every attribute the collector can read — the pinned property sets are version-dependent and must be checked for the deployed collector. A BloodHound graph is a point-in-time model of collected data — not a live Windows configuration evaluator and not an authoritative source of effective permissions. See [[what-bh-does-not-represent]], [[data-limitations]] and [[bh-vs-effective-state]].

## Related concepts

- [[directory-collection]] — how LDAP objects appear as nodes.
- [[acl-collection]] — the security-descriptor subset of LDAP collection.
- [[collection-scope]] — which domains and objects LDAP actually reaches.
