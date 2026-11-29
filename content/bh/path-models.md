---
title: "Path Models"
section: bh
slug: path-models
aliases: ["Attack Paths", "Shortest Path"]
summary: "What a BloodHound path does and does not establish: graph reachability over traversable, modeled edges."
evidence: derived
related:
  - analysis
  - edges
  - graph-relationships
  - data-limitations
  - what-bh-does-not-represent
  - bh-vs-effective-state
refs:
  - title: "Search and pathfinding"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/analyze-data/explore/search.md"
    section: "Shortest path algorithm; up to three destinations; ETAC"
    date: "Current"
  - title: "BloodHound Glossary"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/glossary/overview.md"
    section: "Attack Path; Composite Edge; Post-Processing"
    date: "Current"
  - title: "Traversable and Non-Traversable Edge Types"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/edges/traversable-edges.md"
    section: "Traversability; DCSync composite"
    date: "Current"
  - title: "HasSession (edge)"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/edges/has-session.md"
    section: "Session caveats; patterns of behavior"
    date: "Current"
  - title: "CanRDP (edge)"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/edges/can-rdp.md"
    section: "URA requirement; no privilege guarantee"
    date: "Current"
  - title: "BloodHound 2.0"
    author: "Rohan Vazarkar / SpecterOps"
    url: "https://specterops.io/blog/2018/08/07/bloodhound-2-0/"
    section: "JSON/ZIP change; DCSync removal; manual node/edge editing"
    date: "2018-08-07"
---

## Overview

A path model is a sequence of modeled edges from a start node to a destination. **Evidence layer:** a path is a **derived** result over **modeled** relationships assembled from collected facts. A BloodHound graph is a point-in-time model of collected data, **not** a live Windows configuration evaluator or an authoritative source of effective permissions; see [[what-bh-does-not-represent]], [[data-limitations]] and [[bh-vs-effective-state]].

## Why this exists

Reachability answers a different question from a single permission check: given the collected privileges and behaviors, can one principal's influence reach a high-value target through other principals and hosts? BloodHound calls such a chain an Attack Path [SpecterOps: BloodHound Glossary](https://bloodhound.specterops.io/resources/glossary/overview.md). The term describes a modeling construct, not a validated compromise scenario.

## Technical definition

Pathfinding finds the shortest path between each consecutive pair of up to three destinations and combines the results; edge types can be filtered and direction reversed, and ETAC limits results to accessible environments [SpecterOps: Search and pathfinding](https://bloodhound.specterops.io/analyze-data/explore/search.md). Only traversable edges are included. Non-traversable facts such as `GetChanges` and `GetChangesAll` do not appear as steps; their post-processed composite `DCSync` does [SpecterOps: Traversable and Non-Traversable Edge Types](https://bloodhound.specterops.io/resources/edges/traversable-edges.md).

**Figure: Path as traversable modeled edges.**

```mermaid
flowchart LR
  A["Principal"] -->|MemberOf| B["Group"]
  B -->|AdminTo| C["Computer"]
  D["User"] -->|HasSession| C
  C -->|collection-derived right| E["Directory object"]
  F["GetChanges"] -.-> G["GetChangesAll"]
  G -.-> H["DCSync composite"]
  H --> E
```

Solid lines are traversable steps; dashed lines are non-traversable facts or the post-processing step that assembles them. The lower chain shows why a path can contain an edge with no corresponding direct observation: composite edges are calculated from several inputs [SpecterOps: Traversable and Non-Traversable Edge Types](https://bloodhound.specterops.io/resources/edges/traversable-edges.md). **Sources:** [SpecterOps: Search and pathfinding](https://bloodhound.specterops.io/analyze-data/explore/search.md); [SpecterOps: BloodHound Glossary](https://bloodhound.specterops.io/resources/glossary/overview.md); [SpecterOps: HasSession edge](https://bloodhound.specterops.io/resources/edges/has-session.md).

## What a path does not prove

A short path is not proof of exploitability. The HasSession edge is documented as a pattern of behavior rather than presence at an exact moment, and a session does not guarantee credential material is present [SpecterOps: HasSession edge](https://bloodhound.specterops.io/resources/edges/has-session.md). Other edges carry similar conditions: `CanRDP` explicitly does not guarantee privileged execution [SpecterOps: CanRDP edge](https://bloodhound.specterops.io/resources/edges/can-rdp.md). The graph does not evaluate tokens, deny ACEs, authentication policies, host security controls or network reachability. Path semantics are also version-dependent: the DCSync edge was removed in BloodHound 2.0 and later reinstated as a composite [SpecterOps: BloodHound 2.0](https://specterops.io/blog/2018/08/07/bloodhound-2-0/).

## Relationships with other components

Paths are produced by [[analysis]], built from [[edges]] and [[graph-relationships]], and must be read with [[data-interpretation]]. Compare with [[effective-permissions]] for the distinct question of what a principal can actually access on an object.

## Defensive relevance

Use paths to identify clusters worth verifying, not as automatic evidence of compromise. [[defensive-use]] and [[bh-vs-effective-state]] describe reconciliation against authoritative configuration and observed state; [[data-limitations]] explains why an absent path is not proof of safety.

## Limitations — What this page does not tell you

This page contains no abuse procedure, command or exploit condition. It does not enumerate all path variants, does not claim the shortest path is the likeliest, and does not tell you whether any step is valid in the environment at the time of reading.

## Related concepts

[[analysis]], [[edges]], [[graph-relationships]], [[graph-modeling]], [[data-interpretation]], [[defensive-use]], [[data-limitations]], [[what-bh-does-not-represent]], [[bh-vs-effective-state]]
