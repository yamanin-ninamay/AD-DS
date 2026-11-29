---
title: "Data Interpretation"
section: bh
slug: data-interpretation
aliases: ["Interpreting Graph Data"]
summary: "A provenance-first method for reading BloodHound results: what was collected, what was inferred, what was calculated and what was annotated."
evidence: inferred
related:
  - data-limitations
  - what-bh-does-not-represent
  - bh-vs-effective-state
  - graph-relationships
  - data-processing
  - defensive-use
refs:
  - title: "About BloodHound Edges"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/edges/overview.md"
    section: "Edge direction; properties; per-edge documentation"
    date: "Current"
  - title: "BloodHound Glossary"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/glossary/overview.md"
    section: "Composite Edge; Post-Processing; Attack Path"
    date: "Current"
  - title: "Data Reconciliation and Retention"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/enterprise-collection/data-retention.md"
    section: "Last seen; TTLs; reconciliation"
    date: "Current"
  - title: "SharpHound Data Collection and Permissions"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md"
    section: "Source categories; CA registry effective SD"
    date: "Current"
  - title: "SharpHound Community Edition Flags"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/ce-collection/sharphound-flags.md"
    section: "Enumeration options; GPOLocalGroup; output flags"
    date: "Current"
  - title: "Release Notes v8.0.0"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/release-notes/v8-0-0.md"
    section: "OpenGraph; inherited ACEs; RODC; reverted Contains changes"
    date: "2025-07-29"
---

## Overview

Interpreting a graph means assigning provenance and temporal scope to every displayed element before drawing a conclusion. **Evidence layer:** this page is about **inferred** and **modeled** readings of **collected** data. A BloodHound graph is a point-in-time model of collected data, **not** a live Windows configuration evaluator or an authoritative source of effective permissions; see [[what-bh-does-not-represent]], [[data-limitations]] and [[bh-vs-effective-state]].

## Why this exists

The UI presents an edge, a node property and an analyst mark in the same visual style. They are not the same kind of evidence. Without a provenance check, an inference from GPO links can be reported as observed local membership, or a composite edge can be reported as a stored ACE [SpecterOps: About BloodHound Edges](https://bloodhound.specterops.io/resources/edges/overview.md).

## A reading procedure

1. **Identify the source category.** Directory attributes, ACLs and trusts come from LDAP; local groups, sessions and user rights come from host APIs; certificate-authority and domain-controller settings come from registry or WMI [SpecterOps: SharpHound Data Collection and Permissions](https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md). If the collection method did not run, the corresponding evidence is absent.
2. **Classify the relationship.** Use the provenance classes in [[graph-relationships]]: direct mapping, inference from another source, calculated composite or analyst-supplied annotation. Post-processing models structural aspects not collected as data [SpecterOps: BloodHound Glossary](https://bloodhound.specterops.io/resources/glossary/overview.md).
3. **Read direction correctly.** Edge direction indicates the direction of privilege or attack in the model; it is not a statement that an action happened [SpecterOps: About BloodHound Edges](https://bloodhound.specterops.io/resources/edges/overview.md).
4. **Check time.** Nodes and edges carry collection and last-seen metadata. Retention rules can keep a `HasSession` edge after the observed logon has ended, because sessions are modeled as behavior with a TTL [SpecterOps: Data Reconciliation and Retention](https://bloodhound.specterops.io/collect-data/enterprise-collection/data-retention.md).
5. **Check version.** Edge inventories and modeling rules change: DCSync was removed and later restored as a composite, `Contains` changes were reverted in v8.0, and several indicators require newer collectors [SpecterOps: Release Notes v8.0.0](https://bloodhound.specterops.io/resources/release-notes/v8-0-0.md).
6. **Verify externally.** Reconcile with the owning system as described in [[bh-vs-effective-state]].

## Common interpretation errors

- Treating `GPOLocalGroup` output as observed membership. It is inferred from GPO linkage without contacting hosts [SpecterOps: SharpHound Community Edition Flags](https://bloodhound.specterops.io/collect-data/ce-collection/sharphound-flags.md).
- Treating the AD copy of a CA security descriptor as authoritative. The registry descriptor is authoritative and replicates to AD, not the reverse [SpecterOps: SharpHound Data Collection and Permissions](https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md).
- Treating a traversable path as exploitability. Pathfinding is a reachability query over modeled edges, not a token evaluation or host-control check; see [[path-models]].
- Treating absence as negative. An uncollected domain, offline host or version-gated edge produces silence, not a false result.
- Treating Owned / High Value labels as collected state. They are annotations stored in the tool.

## Relationships with other components

[[data-processing]] explains how values reach the graph, [[graph-relationships]] supplies the provenance taxonomy, [[analysis]] produces the results being read, and [[defensive-use]] applies the procedure. [[data-limitations]] enumerates the specific gaps that interpretation must account for.

## Defensive relevance

Report conclusions with their evidence layer attached: "modeled relationship from collection X, verified/unverified in system Y." This prevents a triage signal from being promoted to an authoritative finding.

## Limitations — What this page does not tell you

This page does not list every edge's semantics, provide attack procedures or replace per-edge documentation. It cannot infer collection coverage from a graph image alone; collection metadata is required. It does not claim that either the graph or a verification tool is universally authoritative.

## Related concepts

[[data-limitations]], [[what-bh-does-not-represent]], [[bh-vs-effective-state]], [[graph-relationships]], [[data-processing]], [[analysis]], [[path-models]], [[defensive-use]]
