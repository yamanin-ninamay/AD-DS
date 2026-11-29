---
title: "Analysis"
section: bh
slug: analysis
aliases: ["Graph Analysis"]
summary: "The query, search and pathfinding layer that operates on a modeled graph, and the Enterprise-only analysis constructs layered on top of it."
evidence: derived
related:
  - path-models
  - graph-modeling
  - data-interpretation
  - data-limitations
  - what-bh-does-not-represent
  - bh-vs-effective-state
refs:
  - title: "Search and pathfinding"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/analyze-data/explore/search.md"
    section: "Pathfinding algorithm; filters; ETAC; OpenGraph limits"
    date: "Current"
  - title: "BloodHound Glossary"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/glossary/overview.md"
    section: "Attack Path; Composite Edge; Finding; Exposure; Impact; Zone"
    date: "Current"
  - title: "Introduction to BloodHound"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/get-started/introduction.md"
    section: "BloodHound Enterprise versus Community Edition; Attack Path Management"
    date: "Current docs (2026)"
  - title: "Release Notes v8.0.0"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/release-notes/v8-0-0.md"
    section: "OpenGraph; structured versus generic behavior"
    date: "2025-07-29"
  - title: "Traversable and Non-Traversable Edge Types"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/edges/traversable-edges.md"
    section: "Traversability; post-processing; DCSync composite"
    date: "Current"
---

## Overview

Analysis is the layer that reads the graph rather than populating it: search, Cypher queries, pathfinding and, in Enterprise, findings and exposure metrics. **Evidence layer:** these outputs are **derived** from previously collected and modeled data. A BloodHound graph is a point-in-time model of collected data, **not** a live Windows configuration evaluator or an authoritative source of effective permissions; see [[what-bh-does-not-represent]], [[data-limitations]] and [[bh-vs-effective-state]].

## Why this exists

A graph of all relationships is too large to inspect manually. Analysis reduces it to reachable chains and candidate choke points, but those reductions depend on modeling choices — edge direction, traversability and which data was collected — rather than on live evaluation of Windows state [SpecterOps: Search and pathfinding](https://bloodhound.specterops.io/analyze-data/explore/search.md).

## How it works

Pathfinding takes a start node and up to three destination nodes and finds the shortest path between each consecutive pair, then combines the results into one graph. Edge types can be filtered and direction reversed; ETAC restricts results to environments the user can access, so two users can see different graphs from the same database [SpecterOps: Search and pathfinding](https://bloodhound.specterops.io/analyze-data/explore/search.md). Only traversable edges participate; a dashed non-traversable edge remains visible in exploration but is excluded from paths [SpecterOps: Traversable and Non-Traversable Edge Types](https://bloodhound.specterops.io/resources/edges/traversable-edges.md). With OpenGraph, pathfinding works only on **structured** graphs; **generic** graphs support Search and Cypher [SpecterOps: Search and pathfinding](https://bloodhound.specterops.io/analyze-data/explore/search.md).

BloodHound defines an Attack Path as a chain of abusable privileges and user behaviors connecting principals [SpecterOps: BloodHound Glossary](https://bloodhound.specterops.io/resources/glossary/overview.md). A path is therefore a reachability statement over modeled edges, not a proof that a chain is currently usable. Analysts should consult [[path-models]] for the semantics of these chains.

## Edition-dependent constructs

Enterprise adds an analysis layer absent from raw collector data: relationship-based and list-based Findings, Exposure and Impact counts and percentages, Choke Points, Tier Zero / Privilege Zones, Metatree and Posture; Community Edition is oriented to testing and validation without those managed-analysis features [SpecterOps: Introduction to BloodHound](https://bloodhound.specterops.io/get-started/introduction.md); [SpecterOps: BloodHound Glossary](https://bloodhound.specterops.io/resources/glossary/overview.md). These are computed metrics over the model, not Windows settings.

## Relationships with other components

Analysis consumes the graph produced by [[data-processing]] and described by [[graph-modeling]]. Interpretation of individual results is the subject of [[data-interpretation]]; comparing a result against actual host or directory state is the subject of [[bh-vs-effective-state]].

## Defensive relevance

Prioritize by metrics only after confirming the underlying collection covered the relevant domains and hosts. [[data-limitations]] lists the dependencies that can make a path incomplete, and [[defensive-use]] describes verification workflows.

## Limitations — What this page does not tell you

This page does not provide query syntax, an exhaustive list of findings, or instructions for exploiting a path. It does not establish exploitability, current session presence, token composition or host-control state, and it does not claim that the shortest path is the only or the most likely chain.

## Related concepts

[[path-models]], [[graph-modeling]], [[graph-relationships]], [[data-processing]], [[data-interpretation]], [[defensive-use]], [[data-limitations]], [[what-bh-does-not-represent]], [[bh-vs-effective-state]]
