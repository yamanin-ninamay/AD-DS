---
title: "Graph Modeling"
section: bh
slug: graph-modeling
aliases: ["Graph Model"]
summary: "How collected facts become typed nodes and traversable relationships, and which parts of that transformation are version-dependent."
evidence: modeled
related:
  - nodes
  - edges
  - graph-relationships
  - data-processing
  - data-limitations
  - what-bh-does-not-represent
  - bh-vs-effective-state
refs:
  - title: "About BloodHound Nodes"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/nodes/overview.md"
    section: "Node concept; Neo4j wording; Entity Panel"
    date: "Current"
  - title: "About BloodHound Edges"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/edges/overview.md"
    section: "Direction; properties; per-edge schema"
    date: "Current"
  - title: "Traversable and Non-Traversable Edge Types"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/edges/traversable-edges.md"
    section: "Traversability; post-processing; DCSync composite"
    date: "Current"
  - title: "BloodHound Glossary"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/glossary/overview.md"
    section: "Post-Processing; Composite Edge; Attack Path; Zone"
    date: "Current"
  - title: "BloodHound CE Custom Installation"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/get-started/custom-installation.md"
    section: "graph_driver: pg; Neo4j 4.4 compose file"
    date: "Current"
  - title: "Release Notes v8.0.0"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/release-notes/v8-0-0.md"
    section: "OpenGraph; inherited ACEs; RODC; reverted Contains changes"
    date: "2025-07-29"
  - title: "SharpHound Data Collection and Permissions"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md"
    section: "AD Structure; Local Groups; URAs; Sessions; Cert Services; CA/DC Registry"
    date: "Current"
  - title: "Search and pathfinding"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/analyze-data/explore/search.md"
    section: "Pathfinding algorithm; filters; ETAC; OpenGraph limits"
    date: "Current"
  - title: "On-premises BloodHound Enterprise: Architecture"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/on-premises/architecture.md"
    section: "Core components; PostgreSQL 18; zero local collector storage; data flow"
    date: "Current"
  - title: "ADLocalGroup (node)"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/nodes/ad-local-group.md"
    section: "Representation; name convention; in/out edges"
    date: "Current"
  - title: "BloodHound 2.0"
    author: "Rohan Vazarkar / SpecterOps"
    url: "https://specterops.io/blog/2018/08/07/bloodhound-2-0/"
    section: "JSON/ZIP change; DCSync removal; manual node/edge editing"
    date: "2018-08-07"
  - title: "Documentation index / edge and node inventory"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/_llms/blood-hound.txt"
    section: "Full node/edge inventory; post-processing edges"
    date: "Current"
---

## Overview

Graph modeling is the transformation of collector output into a typed graph of nodes and directed edges, followed by post-processing that adds relationships not present as direct observations. **Evidence layer:** the model is **modeled** and **derived**; its inputs are **collected** directory and host data. A BloodHound graph is a point-in-time model of collected data, **not** a live Windows configuration evaluator or an authoritative source of effective permissions; see [[what-bh-does-not-represent]], [[data-limitations]] and [[bh-vs-effective-state]].

## Why this exists

Raw collector output is a set of object records keyed by type. To answer reachability questions, the tool needs a consistent vocabulary of entity kinds, edge directions and traversal rules. That vocabulary is a design decision of the tool, not a property of Active Directory Domain Services (AD DS) [SpecterOps: About BloodHound Nodes](https://bloodhound.specterops.io/resources/nodes/overview.md); [SpecterOps: About BloodHound Edges](https://bloodhound.specterops.io/resources/edges/overview.md).

## Technical definition

Nodes represent principals and other objects; the GUI queries the store to populate insight panels such as privilege and applicable GPOs [SpecterOps: About BloodHound Nodes](https://bloodhound.specterops.io/resources/nodes/overview.md). Edges connect nodes with a source, a target and "Last Seen by BloodHound" metadata; direction always indicates the direction of attack or privilege [SpecterOps: About BloodHound Edges](https://bloodhound.specterops.io/resources/edges/overview.md). The graph therefore encodes a directed privilege topology, not a symmetric "related to" map.

## The modeling layers

**Figure: From collected facts to analyzed paths.**

```mermaid
flowchart TD
  A["LDAP objects and ACLs"] --> D["Typed nodes"]
  B["SAM, sessions, registry"] --> D
  D --> E["Direct edges: MemberOf, GPLink, AdminTo"]
  E --> F["Post-processing"]
  G["Structural rules"] --> F
  F --> H["Composite edges: DCSync, CanRDP"]
  H --> I["Traversable-only pathfinding"]
  J["Analyst marks"] --> I
```

Only the first two boxes correspond to collected evidence. Typed nodes and direct edges are a mapping of that evidence into the tool's schema; composite edges are calculations; analyst marks come from outside collection. **Sources:** [SpecterOps: About BloodHound Nodes](https://bloodhound.specterops.io/resources/nodes/overview.md); [SpecterOps: Traversable and Non-Traversable Edge Types](https://bloodhound.specterops.io/resources/edges/traversable-edges.md); [SpecterOps: BloodHound Glossary](https://bloodhound.specterops.io/resources/glossary/overview.md).

### Direct mapping

Directory facts map close to one-to-one: `member` becomes `MemberOf`, `gPLink` becomes `GPLink`, local group membership becomes `MemberOfLocalGroup` plus `LocalToComputer`, and stored security descriptors become a family of abusable-rights edges [SpecterOps: About BloodHound Edges](https://bloodhound.specterops.io/resources/edges/overview.md); [SpecterOps: ADLocalGroup node](https://bloodhound.specterops.io/resources/nodes/ad-local-group.md). Even here the edge is a **modeled** statement: it selects certain ACE patterns and omits others, and earlier versions filtered specific ACE categories [SpecterOps: BloodHound 2.0](https://specterops.io/blog/2018/08/07/bloodhound-2-0/).

### Post-processing

The glossary defines post-processing as analysis that models structural aspects inherent to a system but not directly collected [SpecterOps: BloodHound Glossary](https://bloodhound.specterops.io/resources/glossary/overview.md). `GetChanges` and `GetChangesAll` are non-traversable; post-processing combines them into the traversable `DCSync` composite [SpecterOps: Traversable and Non-Traversable Edge Types](https://bloodhound.specterops.io/resources/edges/traversable-edges.md). Ownership and user-right edges receive similar refinement: `OwnsRaw` becomes `Owns` or `OwnsLimitedRights`, and `WriteOwnerRaw` is narrowed accordingly. `ProtectAdminGroups` models AdminSDHolder tattooing as a structural relationship [SpecterOps: BloodHound documentation index](https://bloodhound.specterops.io/_llms/blood-hound.txt). Zone "expansion" unrolls nested membership for Privilege Zones — a calculated operation over modeled edges, not a new collection [SpecterOps: BloodHound Glossary](https://bloodhound.specterops.io/resources/glossary/overview.md).

### Traversability

Edges are traversable when the source's control over the target is sufficient to use the target's outgoing edges; otherwise they are non-traversable. Pathfinding includes only traversable edges, shown as solid lines, while dashed edges remain visible for inspection [SpecterOps: Traversable and Non-Traversable Edge Types](https://bloodhound.specterops.io/resources/edges/traversable-edges.md). This rule is a modeling abstraction: it does not evaluate tokens, deny ACEs or host controls. [[path-models]] explains the consequence.

## Storage and version dependence

The physical graph store is not uniform. Current node documentation still says Neo4j; Community Edition custom installation shows both a Neo4j 4.4 compose file and an optional PostgreSQL graph driver (`graph_driver: pg`) recommended for new installs, while on-premises Enterprise uses PostgreSQL 18 for application data and graph storage [SpecterOps: About BloodHound Nodes](https://bloodhound.specterops.io/resources/nodes/overview.md); [SpecterOps: BloodHound CE Custom Installation](https://bloodhound.specterops.io/get-started/custom-installation.md); [SpecterOps: On-premises BloodHound Enterprise Architecture](https://bloodhound.specterops.io/on-premises/architecture.md). These are deployment facts, not differences in AD semantics.

Modeling rules themselves drift. BloodHound 2.0 removed the DCSync edge as inaccurate; modern versions reintroduced it as a composite [SpecterOps: BloodHound 2.0](https://specterops.io/blog/2018/08/07/bloodhound-2-0/). Changes to `Contains` introduced in v7.6.0 were reverted in v8.0 for performance reasons [SpecterOps: Release Notes v8.0.0](https://bloodhound.specterops.io/resources/release-notes/v8-0-0.md). Inherited-ACE lineage requires SharpHound v2.5.4+, RODC identification and group `HasSIDHistory` require v2.7.0, and accurate URA-based RDP edges require SharpHound Common v3+ [SpecterOps: Release Notes v8.0.0](https://bloodhound.specterops.io/resources/release-notes/v8-0-0.md); [SpecterOps: SharpHound Data Collection and Permissions](https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md). Older datasets may silently lack these relationships.

OpenGraph extends the same graph to non-AD sources through extension schemas: **structured** graphs support full analysis, while **generic** graphs support only Search and Cypher [SpecterOps: Release Notes v8.0.0](https://bloodhound.specterops.io/resources/release-notes/v8-0-0.md); [SpecterOps: Search and pathfinding](https://bloodhound.specterops.io/analyze-data/explore/search.md). AD conclusions cannot be transferred to those sources without inspecting the extension definition.

## Relationships with other components

[[data-processing]] produces the store this model occupies; [[nodes]] and [[edges]] are its vocabulary; [[graph-relationships]] classifies provenance; [[data-interpretation]] governs how results are read.

## Defensive relevance

Document the engine version, collector version and collection method whenever a graph result informs a decision. [[defensive-use]] and [[data-limitations]] explain how to verify modeled conclusions.

## Limitations — What this page does not tell you

This page does not document query syntax, database administration or the full edge catalog. It does not claim that the model reflects current Windows configuration, that a traversable edge is exploitable, or that every release treats a given relationship identically. It provides no attack procedure.

## Related concepts

[[nodes]], [[edges]], [[graph-relationships]], [[data-processing]], [[analysis]], [[path-models]], [[data-limitations]], [[what-bh-does-not-represent]], [[bh-vs-effective-state]]
