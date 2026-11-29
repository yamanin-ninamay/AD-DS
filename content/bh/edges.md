---
title: "Edges"
section: bh
slug: edges
aliases: ["Graph Edges", "Relationships"]
summary: "How BloodHound represents relationships between nodes, including direction, properties, traversability and composite construction."
evidence: modeled
related:
  - nodes
  - graph-relationships
  - path-models
  - data-limitations
  - what-bh-does-not-represent
  - bh-vs-effective-state
refs:
  - title: "About BloodHound Edges"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/edges/overview.md"
    section: "Edge direction; properties; per-edge schema"
    date: "Current"
  - title: "Traversable and Non-Traversable Edge Types"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/edges/traversable-edges.md"
    section: "Traversability; post-processing; DCSync"
    date: "Current"
  - title: "DCSync (edge)"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/edges/dc-sync.md"
    section: "Composite of GetChanges and GetChangesAll"
    date: "Current"
  - title: "CanRDP (edge)"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/edges/can-rdp.md"
    section: "URA requirement; no privilege guarantee"
    date: "Current"
  - title: "SharpHound Data Collection and Permissions"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md"
    section: "AD Structure; Local Groups; URAs; Sessions; Cert Services; CA/DC Registry"
    date: "Current"
  - title: "Release Notes v8.0.0"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/release-notes/v8-0-0.md"
    section: "OpenGraph; inherited ACEs; RODC; reverted Contains changes"
    date: "2025-07-29"
  - title: "GPLink (edge)"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/edges/gp-link.md"
    section: "Scope semantics; Enforced; edge schema"
    date: "Current"
  - title: "BloodHound 2.0"
    author: "Rohan Vazarkar / SpecterOps"
    url: "https://specterops.io/blog/2018/08/07/bloodhound-2-0/"
    section: "JSON/ZIP change; DCSync removal; manual node/edge editing"
    date: "2018-08-07"
---

## Overview

An edge is a **modeled** relationship between two nodes. It compresses one or more collected facts into a typed connection that the analysis layer can traverse or display. **Evidence layer:** edges are modeled relationships built from **collected** directory, ACL, host and registry data; some are **calculated** or **inferred** rather than direct observations. A BloodHound graph is a point-in-time model of collected data, **not** a live Windows configuration evaluator or an authoritative source of effective permissions; see [[what-bh-does-not-represent]], [[data-limitations]] and [[bh-vs-effective-state]].

## Why this exists

A directory attribute such as `member` or an ACE trustee SID names a relationship, but it does not by itself describe reachability. Typed edges normalize these facts so a graph can answer reachability questions consistently across LDAP-derived and host-derived data [SpecterOps: About BloodHound Edges](https://bloodhound.specterops.io/resources/edges/overview.md).

## Technical definition

Every edge has a source node, a target node and metadata including "Last Seen by BloodHound." The documented convention is that edge direction always indicates the direction of attack or privilege: `MemberOf` runs from member to group, `AdminTo` from principal to computer, `GPLink` from GPO to the site, domain or OU where it is linked [SpecterOps: About BloodHound Edges](https://bloodhound.specterops.io/resources/edges/overview.md); [SpecterOps: GPLink edge](https://bloodhound.specterops.io/resources/edges/gp-link.md). Direction is a modeling choice, not an assertion that a session is active.

## Traversable and non-traversable edges

Edges are either **traversable** — the source can take control of the target to a degree that allows the target's outgoing edges to be used — or **non-traversable**. The UI shows traversable edges as solid lines and non-traversable edges as dashed lines, and pathfinding includes only traversable edges [SpecterOps: Traversable and Non-Traversable Edge Types](https://bloodhound.specterops.io/resources/edges/traversable-edges.md). `GetChanges` and `GetChangesAll` are non-traversable facts; post-processing combines them into the traversable `DCSync` edge [SpecterOps: DCSync edge](https://bloodhound.specterops.io/resources/edges/dc-sync.md). `CanRDP` is another composed edge: it requires both local group membership and the `SeRemoteInteractiveLogonRight` user right, and its documentation explicitly states it does not guarantee privileged execution [SpecterOps: CanRDP edge](https://bloodhound.specterops.io/resources/edges/can-rdp.md).

## Version-dependent behavior

Edge inventories are not stable across releases. BloodHound 2.0 removed the DCSync edge as inaccurate; modern versions reinstate it as a post-processed composite [SpecterOps: BloodHound 2.0](https://specterops.io/blog/2018/08/07/bloodhound-2-0/); [SpecterOps: DCSync edge](https://bloodhound.specterops.io/resources/edges/dc-sync.md). Version 7.6.0 changes to `Contains` were reverted in v8.0 for performance reasons, and inherited-ACE lineage display requires SharpHound v2.5.4 or later [SpecterOps: Release Notes v8.0.0](https://bloodhound.specterops.io/resources/release-notes/v8-0-0.md). Before SharpHound Common v3, RDP capability was inferred from group membership alone — a documented historical inaccuracy [SpecterOps: SharpHound Data Collection and Permissions](https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md).

## Relationships with other components

Edges are defined by [[graph-modeling]], attached to [[nodes]], consumed by [[path-models]] and interpreted in [[data-interpretation]]. An ACL-derived edge reflects a stored security descriptor, not a token evaluation; see [[permission-evaluation]] for that distinct process.

## Defensive relevance

An edge is a triage signal, not a finding of fact about current effective access. [[data-limitations]] and [[bh-vs-effective-state]] cover where the underlying data may be stale, assumed or registry-authoritative elsewhere.

## Limitations — What this page does not tell you

This page does not list every edge type or their abuse details, does not assert that an edge is exploitable, and does not document host conditions such as endpoint controls, network reachability or authentication policy silos. It does not tell you whether the edge still exists in the environment today.

## Related concepts

[[nodes]], [[graph-modeling]], [[graph-relationships]], [[analysis]], [[path-models]], [[data-limitations]], [[what-bh-does-not-represent]], [[bh-vs-effective-state]]
