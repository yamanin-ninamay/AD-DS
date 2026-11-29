---
title: "Graph Relationships"
section: bh
slug: graph-relationships
aliases: ["Edge Types", "Relationship Model"]
summary: "A provenance-based view of BloodHound relationships: directly collected, inferred from other sources, calculated composites and analyst annotations."
evidence: modeled
related:
  - edges
  - graph-modeling
  - collection-output
  - data-interpretation
  - data-limitations
  - what-bh-does-not-represent
  - bh-vs-effective-state
refs:
  - title: "About BloodHound Edges"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/edges/overview.md"
    section: "Edge direction; properties; per-edge abuse and opsec notes"
    date: "Current"
  - title: "BloodHound Glossary"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/glossary/overview.md"
    section: "Attack Path; Composite Edge; Post-Processing; Zone"
    date: "Current"
  - title: "GPLink (edge)"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/edges/gp-link.md"
    section: "Scope semantics; Enforced property"
    date: "Current"
  - title: "SharpHound Community Edition Flags"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/ce-collection/sharphound-flags.md"
    section: "GPOLocalGroup and other enumeration options"
    date: "Current"
  - title: "Traversable and Non-Traversable Edge Types"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/edges/traversable-edges.md"
    section: "Traversability; post-processing; DCSync composite"
    date: "Current"
  - title: "Release Notes v8.0.0"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/release-notes/v8-0-0.md"
    section: "OpenGraph; inherited ACEs; RODC; reverted Contains changes"
    date: "2025-07-29"
  - title: "DCSync (edge)"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/edges/dc-sync.md"
    section: "Composite of GetChanges and GetChangesAll"
    date: "Current"
  - title: "BloodHound 2.0"
    author: "Rohan Vazarkar / SpecterOps"
    url: "https://specterops.io/blog/2018/08/07/bloodhound-2-0/"
    section: "JSON/ZIP change; DCSync removal; manual node/edge editing"
    date: "2018-08-07"
---

## Overview

Relationships in a BloodHound graph do not all have the same evidentiary weight. Some restate a single collected fact; some are inferred from a different source; some are calculated by post-processing from multiple facts. **Evidence layer:** this page classifies **modeled** relationships by the provenance of their inputs. A BloodHound graph is a point-in-time model of collected data, **not** a live Windows configuration evaluator or an authoritative source of effective permissions; see [[what-bh-does-not-represent]], [[data-limitations]] and [[bh-vs-effective-state]].

## Why this exists

A single visual language — a line between two nodes — hides the difference between a directly observed group membership, a GPO-derived guess about local group membership and a calculated composite edge. Analysts need that distinction before using a relationship as evidence [SpecterOps: About BloodHound Edges](https://bloodhound.specterops.io/resources/edges/overview.md).

## Provenance classes

| Class | Origin | Example |
|---|---|---|
| Directly modeled | One collected fact mapped to an edge | `MemberOf` from group `member`; `GPLink` from `gPLink` |
| Inferred from another source | Derived from data that is not the target system | `GPOLocalGroup` correlation from GPO links instead of host SAM |
| Calculated from multiple sources | Post-processing combines inputs | `DCSync` from `GetChanges` + `GetChangesAll`; `CanRDP` from group membership + user right |
| Analyst-supplied | Marked in the tool, not collected | Owned / High Value, zone labels, manually added edges |

`GPLink` models **linkage and scope**: the GPO applies its settings to objects in the linked container, with an `Enforced` property on the link [SpecterOps: GPLink edge](https://bloodhound.specterops.io/resources/edges/gp-link.md). It does not model evaluated policy settings; see [[gpo-related-data]] and [[rsop]] for that boundary. `GPOLocalGroup` explicitly attempts GPO-to-computer correlation without contacting the hosts [SpecterOps: SharpHound CE Flags](https://bloodhound.specterops.io/collect-data/ce-collection/sharphound-flags.md), so the resulting local-group view is an inference, not an observation.

**Figure: Relationship provenance.**

```mermaid
flowchart TD
  A["LDAP facts"] --> D["Directly modeled edges"]
  B["Host SAM / sessions / registry"] --> D
  C["GPO link data"] --> E["GPOLocalGroup inference"]
  D --> F["Post-processing"]
  E --> F
  F --> G["Composite edges"]
  H["Analyst marks"] --> I["Annotations in graph"]
  G --> J["Pathfinding"]
  I --> J
```

The diagram shows that pathfinding consumes several provenance classes at once. Directly observed and inferred inputs converge in post-processing; analyst annotations enter outside the collection path. **Sources:** [SpecterOps: BloodHound Glossary](https://bloodhound.specterops.io/resources/glossary/overview.md); [SpecterOps: Traversable and Non-Traversable Edge Types](https://bloodhound.specterops.io/resources/edges/traversable-edges.md); [SpecterOps: SharpHound CE Flags](https://bloodhound.specterops.io/collect-data/ce-collection/sharphound-flags.md).

## Version-dependent behavior

Post-processing rules change. `DCSync` was removed in BloodHound 2.0 as inaccurate and later restored as a traversable composite [SpecterOps: BloodHound 2.0](https://specterops.io/blog/2018/08/07/bloodhound-2-0/); [SpecterOps: DCSync edge](https://bloodhound.specterops.io/resources/edges/dc-sync.md). Version 7.6.0 `Contains` changes were reverted in v8.0 [SpecterOps: Release Notes v8.0.0](https://bloodhound.specterops.io/resources/release-notes/v8-0-0.md). Legacy 2.0 filtered ACEs without `AccessAllowed` and `InheritOnly` ACEs, so older data can differ from a current collection of the same objects [SpecterOps: BloodHound 2.0](https://specterops.io/blog/2018/08/07/bloodhound-2-0/).

## Relationships with other components

Relationship semantics are defined in [[edges]] and [[graph-modeling]], consumed by [[path-models]] and read via [[data-interpretation]]. The separate question of actual access is covered by [[permission-evaluation]].

## Defensive relevance

Record the provenance of any edge used in a report. [[data-limitations]] and [[bh-vs-effective-state]] describe the failure modes of inferred and composite relationships.

## Limitations — What this page does not tell you

This page does not enumerate every edge type, does not document abuse steps, and cannot tell you from a graph image alone which provenance class a specific displayed edge belongs to without consulting edge documentation and collection metadata.

## Related concepts

[[edges]], [[graph-modeling]], [[path-models]], [[data-processing]], [[data-interpretation]], [[data-limitations]], [[what-bh-does-not-represent]], [[bh-vs-effective-state]]
