---
title: "Nodes"
section: bh
slug: nodes
aliases: ["Graph Nodes"]
summary: "The typed entities a BloodHound graph represents, which of their properties are collected, and which are calculated or analyst-supplied."
evidence: modeled
related:
  - graph-modeling
  - edges
  - collection-output
  - data-limitations
  - what-bh-does-not-represent
  - bh-vs-effective-state
refs:
  - title: "About BloodHound Nodes"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/nodes/overview.md"
    section: "Node concept; Entity Panel; Neo4j wording"
    date: "Current"
  - title: "Computer (node)"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/nodes/computer.md"
    section: "Node properties; lastLogon versus replicated logon; LAPS; AdminSDHolder; azvmid"
    date: "Current"
  - title: "GPO (node)"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/nodes/gpo.md"
    section: "GPO Path; GPO Status; properties"
    date: "Current"
  - title: "ADLocalGroup (node)"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/nodes/ad-local-group.md"
    section: "Representation; name convention; in/out edges"
    date: "Current"
  - title: "SharpHound Data Collection and Permissions"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md"
    section: "AD Structure; Local Groups; URAs; Sessions; Cert Services; CA/DC Registry"
    date: "Current"
  - title: "Data Reconciliation and Retention"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/enterprise-collection/data-retention.md"
    section: "HasSession reconciliation; TTLs; recycle bin; last-seen"
    date: "Current"
  - title: "BloodHound CE Custom Installation"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/get-started/custom-installation.md"
    section: "Change backend database; graph_driver: pg; Neo4j 4.4"
    date: "Current"
  - title: "Release Notes v8.0.0"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/release-notes/v8-0-0.md"
    section: "OpenGraph; inherited ACEs; RODC; reverted Contains changes"
    date: "2025-07-29"
  - title: "CommonProperties.cs (SharpHoundCommon)"
    author: "SpecterOps"
    url: "https://raw.githubusercontent.com/SpecterOps/SharpHoundCommon/68a68c6eab5375b46f975274b16ff1acdc35dc48/src/CommonLib/LdapQueries/CommonProperties.cs"
    section: "Pinned LDAP property sets per collection method"
    date: "Pinned commit 68a68c6e"
  - title: "BloodHound 2.0"
    author: "Rohan Vazarkar / SpecterOps"
    url: "https://specterops.io/blog/2018/08/07/bloodhound-2-0/"
    section: "JSON/ZIP change; DCSync removal; manual node/edge editing"
    date: "2018-08-07"
---

## Overview

A node is a typed vertex representing an entity that the collector could observe or the model could define. **Evidence layer:** node properties are mostly **collected** from directory LDAP, host APIs or registry, while node types, some displayed values and high-value markers are **modeled**, **derived** or analyst-supplied. A BloodHound graph is a point-in-time model of collected data, **not** a live Windows configuration evaluator or an authoritative source of effective permissions; see [[what-bh-does-not-represent]], [[data-limitations]] and [[bh-vs-effective-state]].

## Why this exists

Directory objects, hosts and policy containers are different kinds of thing. Giving each a distinct type lets the graph express which relationships are meaningful — a GPO links to a container, a computer hosts sessions, a local group belongs to a computer — instead of a flat list of names [SpecterOps: About BloodHound Nodes](https://bloodhound.specterops.io/resources/nodes/overview.md).

## Technical definition

Documented node types include User, Computer, Group, Domain, OU, Container, GPO, Site, SiteServer, SiteSubnet, certificate-related nodes and `ADLocalGroup` [SpecterOps: About BloodHound Nodes](https://bloodhound.specterops.io/resources/nodes/overview.md); [SpecterOps: ADLocalGroup node](https://bloodhound.specterops.io/resources/nodes/ad-local-group.md). Local group identity is formed from the group name plus the computer FQDN, because an identical name on two hosts is a different entity [SpecterOps: ADLocalGroup node](https://bloodhound.specterops.io/resources/nodes/ad-local-group.md).

## Where the properties come from

Directory-derived properties come from pinned LDAP attribute sets: `objectSid`, `objectGUID`, `distinguishedName`, `sAMAccountName`, `userAccountControl`, `operatingSystem`, `passwordLastSet`, `servicePrincipalName`, `gPCFileSysPath`, `gpOptions` and many others [SpecterOps: SharpHound Data Collection and Permissions](https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md); [SpecterOps: CommonProperties.cs](https://raw.githubusercontent.com/SpecterOps/SharpHoundCommon/68a68c6eab5375b46f975274b16ff1acdc35dc48/src/CommonLib/LdapQueries/CommonProperties.cs). GPO nodes carry `displayName`, GUID, description, a GPO Path from `gPCFileSysPath` and a GPO Status [SpecterOps: GPO node](https://bloodhound.specterops.io/resources/nodes/gpo.md). These are stored values as read at collection time, not evaluated settings — the GPO-status field is recorded but not fully applied in analysis.

Some displayed properties are **calculated**. The Computer node distinguishes `lastLogon` from the replicated `lastLogonTimestamp`, which only updates under a roughly 14-day threshold; LAPS-enabled, AdminSDHolder-protected and delegation flags are derived indicators [SpecterOps: Computer node](https://bloodhound.specterops.io/resources/nodes/computer.md). Owned and High Value markings are analyst-supplied annotations rather than collected facts, a distinction inherited from Legacy tools and retained in current editions [SpecterOps: BloodHound 2.0](https://specterops.io/blog/2018/08/07/bloodhound-2-0/).

Node records also carry `Last Collected by BloodHound` and `Last Seen by BloodHound`, which describe observation history and are subject to retention rules, not current truth [SpecterOps: Data Reconciliation and Retention](https://bloodhound.specterops.io/collect-data/enterprise-collection/data-retention.md).

## Version-dependent behavior

Where nodes are physically stored depends on edition and release. Current node documentation still says Neo4j, whereas Community Edition custom installation offers Neo4j 4.4 and an optional PostgreSQL graph driver, and on-premises Enterprise uses PostgreSQL 18 [SpecterOps: About BloodHound Nodes](https://bloodhound.specterops.io/resources/nodes/overview.md); [SpecterOps: BloodHound CE Custom Installation](https://bloodhound.specterops.io/get-started/custom-installation.md). Some node indicators are collector-version-gated: RODC identification requires SharpHound v2.7.0 [SpecterOps: Release Notes v8.0.0](https://bloodhound.specterops.io/resources/release-notes/v8-0-0.md). Older datasets may simply omit them.

## Relationships with other components

Nodes are endpoints for [[edges]]; the rules that decide which nodes and edge kinds exist are at [[graph-modeling]]. A node's properties do not establish effective access: [[permission-evaluation]] and [[effective-permissions]] describe that separate layer.

## Defensive relevance

Treat a node property as a lead to verify in the owning system. [[data-limitations]] lists categories where the collected value can differ from effective configuration, and [[bh-vs-effective-state]] shows how to reconcile them.

## Limitations — What this page does not tell you

This page does not enumerate every node property or every type in every release, does not explain how to edit nodes, and does not claim a node's presence proves the corresponding object currently exists. It does not describe runtime process state, patch level, reachability or token contents.

## Related concepts

[[graph-modeling]], [[edges]], [[graph-relationships]], [[collection-output]], [[collection-scope]], [[data-limitations]], [[what-bh-does-not-represent]], [[bh-vs-effective-state]]
