---
title: "BloodHound (tool)"
section: tools
slug: bloodhound-tool
aliases: ["BloodHound UI"]
summary: "The BloodHound interface mechanics: how ingested graph data is queried, displayed and annotated, and what the UI cannot establish about live Windows state."
evidence: modeled
related:
  - bh-architecture
  - bh-editions
  - graph-modeling
  - analysis
  - data-limitations
  - what-bh-does-not-represent
  - bh-vs-effective-state
  - defensive-use
refs:
  - title: "Introduction to BloodHound"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/get-started/introduction.md"
    section: "BloodHound Enterprise vs CE; OpenGraph"
    date: "n.d."
  - title: "About BloodHound Nodes"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/nodes/overview.md"
    section: "Node concept; Entity Panel"
    date: "n.d."
  - title: "About BloodHound Edges"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/edges/overview.md"
    section: "Edge direction; properties"
    date: "n.d."
  - title: "Traversable and Non-Traversable Edge Types"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/edges/traversable-edges.md"
    section: "Traversability; post-processing; DCSync example"
    date: "n.d."
  - title: "Search and pathfinding"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/analyze-data/explore/search.md"
    section: "Pathfinding algorithm; filters; ETAC"
    date: "n.d."
---

## Overview

[[bh-architecture]] is the canonical page for BloodHound's architecture, editions and collection pipeline. This page covers **UI mechanics only**: what an analyst sees after data has been ingested, how that view is produced, and the boundary between the graph and the environment it describes. The interface operates on a stored graph, not on a live directory or host. A BloodHound graph is a **point-in-time model of collected data**, not a live Windows configuration evaluator and not an authoritative source of effective permissions. [SpecterOps: Introduction to BloodHound](https://bloodhound.specterops.io/get-started/introduction.md)

## Tool profile

| Aspect | Detail |
|---|---|
| What it does | Queries and visualizes an ingested graph of nodes and edges; runs search and pathfinding; stores analyst annotations. |
| Subsystem | Web UI plus the graph store (Neo4j historically/optionally, PostgreSQL current/preferred). |
| Data accessed | Collector-produced JSON already ingested and merged; node and edge properties including last-seen metadata. |
| Displays | [[nodes|Nodes]], [[edges|edges]], traversability, entity panels, shortest paths, and (in Enterprise) findings and exposure metrics. |
| Does not display | Raw collector JSON, live sessions, live tokens, GPO settings or RSoP, exploitability guarantees. |
| Output type | **Modeled / inferred** view over collected data, plus **analyst-supplied** annotations (Owned, High Value, zone tags). |
| Limitations | Point-in-time; version-dependent edges; access-controlled visibility; no effective-state evaluation. |

## What the UI reads and shows

The GUI queries the graph database to populate views and insight panels, such as privilege relationships or applicable GPOs, for a selected node. Edge direction indicates the direction of privilege or attack, per the vendor's edge reference; edge properties include source, target and "Last Seen by BloodHound". Solid edges are traversable and dashed edges are non-traversable; pathfinding includes only traversable edges. [SpecterOps: About BloodHound Nodes](https://bloodhound.specterops.io/resources/nodes/overview.md) [SpecterOps: About BloodHound Edges](https://bloodhound.specterops.io/resources/edges/overview.md) [SpecterOps: Traversable and Non-Traversable Edge Types](https://bloodhound.specterops.io/resources/edges/traversable-edges.md)

Search and pathfinding are graph queries, not live checks: pathfinding finds the shortest path between a start node and up to three destinations, can filter edge types and reverse direction, and is restricted by environment-based access control to environments the user may see. Post-processing can create composite edges that were never directly collected — for example, DCSync is assembled from the two non-traversable rights GetChanges and GetChangesAll. [SpecterOps: Search and pathfinding](https://bloodhound.specterops.io/analyze-data/explore/search.md) [SpecterOps: Traversable and Non-Traversable Edge Types](https://bloodhound.specterops.io/resources/edges/traversable-edges.md)

The interface also exposes analyst-supplied state. Owned and High Value markers and zone or label tagging are saved in the database alongside collected facts, so a displayed marker is not evidence from the environment. Enterprise adds analysis-layer constructs absent from collected data — Findings, Exposure and Impact counts, Choke Points, tier-zero zones and posture — while Community Edition does not. [SpecterOps: Introduction to BloodHound](https://bloodhound.specterops.io/get-started/introduction.md)

## Evidence layer and what the UI does not establish

Everything displayed is **modeled** or **inferred** from data collected earlier by a collector such as SharpHound. It is not raw source data and not a calculated effective-state result. The UI does not display the collector's JSON structure or its `meta` fields; it does not show a live user session, the contents of a security token, or whether a principal's privilege is enabled at this moment. It does not parse SYSVOL policy files or compute RSoP, so a GPO node represents linkage and scope rather than effective settings. It does not guarantee that an edge is exploitable: the vendor explicitly qualifies edges such as `CanRDP` and `HasSession`. [SpecterOps: About BloodHound Edges](https://bloodhound.specterops.io/resources/edges/overview.md)

The graph is therefore a visibility aid, not a verdict. For the boundaries of the model see [[what-bh-does-not-represent]] and [[data-limitations]]; for the distinction between a modeled relationship and what a machine actually enforces see [[bh-vs-effective-state]]. [SpecterOps: Search and pathfinding](https://bloodhound.specterops.io/analyze-data/explore/search.md)

## Limitations

Visibility depends on collection scope and access control, so a UI view may be partial. Edge inventories and backend details are version- and edition-dependent: the graph store is described as Neo4j in older or optional configurations and PostgreSQL in current or Enterprise deployments. Some modeling changes require newer collector versions. These details should be re-verified against the deployed edition rather than assumed. [SpecterOps: Introduction to BloodHound](https://bloodhound.specterops.io/get-started/introduction.md)

## Common misconceptions

"A path proves a compromise chain" confuses graph reachability with exploitability. "A missing edge proves an absent relationship" ignores collection scope and retention. "BloodHound is a configuration scanner" is incorrect — it is not a universal Windows configuration evaluator and not an authoritative source of effective permissions. [SpecterOps: Introduction to BloodHound](https://bloodhound.specterops.io/get-started/introduction.md)

## Related concepts

- [[bh-architecture]] — canonical architecture page.
- [[bh-editions]] — edition and version differences.
- [[graph-modeling]] — how ingested data becomes nodes and edges.
- [[analysis]] — analysis-layer constructs.
- [[data-limitations]] — limits of collection and representation.
- [[what-bh-does-not-represent]] — explicit blind spots.
- [[bh-vs-effective-state]] — graph versus enforced state.
- [[defensive-use]] — defensive interpretation of the model.
