---
title: "Data Processing"
section: bh
slug: data-processing
aliases: ["Ingestion", "Data Ingestion"]
summary: "How collector output is transmitted, merged into a graph store, and transformed by post-processing into modeled edges."
evidence: modeled
related:
  - collection-output
  - graph-modeling
  - graph-relationships
  - data-limitations
  - what-bh-does-not-represent
  - bh-vs-effective-state
refs:
  - title: "BloodHound JSON Formats"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/integrations/bloodhound-api/json-formats.md"
    section: "data/meta object, methods bitmask, ingest endpoints"
    date: "Current"
  - title: "SharpHound Community Edition"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/ce-collection/sharphound.md"
    section: "Basic Usage; output to disk"
    date: "Current"
  - title: "On-premises BloodHound Enterprise: Architecture"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/on-premises/architecture.md"
    section: "Core components; five-step data flow; PostgreSQL 18; zero local collector storage"
    date: "Current"
  - title: "BloodHound CE Custom Installation"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/get-started/custom-installation.md"
    section: "Change backend database; graph_driver: pg; Neo4j 4.4"
    date: "Current"
  - title: "Traversable and Non-Traversable Edge Types"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/edges/traversable-edges.md"
    section: "Post-processing; DCSync composite example"
    date: "Current"
  - title: "About BloodHound Nodes"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/nodes/overview.md"
    section: "Node concept; Entity Panel; Neo4j wording"
    date: "Current"
  - title: "BloodHound Glossary"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/glossary/overview.md"
    section: "Attack Path; Composite Edge; Post-Processing; Finding; Exposure; Impact; Zone"
    date: "Current"
---

## Overview

Data processing is the stage between a collector writing files and an analyst querying a graph. It is a **modeling** layer: no new directory or host configuration is collected here, but the collected facts are stored, merged and transformed into relationships. **Evidence layer:** this page describes the transition from **collected** data to **derived** and **modeled** relationships. A BloodHound graph is a point-in-time model of collected data, **not** a live Windows configuration evaluator or an authoritative source of effective permissions; see [[what-bh-does-not-represent]], [[data-limitations]] and [[bh-vs-effective-state]].

## Why this exists

Collectors must produce portable, self-describing output because collection and analysis are separate systems and may run on different hosts. The ingestion stage needs to know which collection methods produced a file so it can interpret missing categories correctly; post-processing needs a stable graph into which structural relationships can be written once rather than recomputed on every query [SpecterOps: BloodHound JSON Formats](https://bloodhound.specterops.io/integrations/bloodhound-api/json-formats.md); [SpecterOps: Traversable and Non-Traversable Edge Types](https://bloodhound.specterops.io/resources/edges/traversable-edges.md).

## How it works

Each collector file contains one JSON object type: a `data` array plus a `meta` object carrying `methods` (a bitmask of the collection method), `type`, `count` and `version` [SpecterOps: BloodHound JSON Formats](https://bloodhound.specterops.io/integrations/bloodhound-api/json-formats.md). The `methods` value tells the ingestor which data categories to expect, which is why collection scope directly determines the shape of a finished graph ([[collection-scope]]).

Community Edition collectors write JSON files, zipped, to disk for manual upload; Enterprise collectors transmit over encrypted HTTPS directly to the `/ingest` endpoint with zero local storage of collected data [SpecterOps: SharpHound Community Edition](https://bloodhound.specterops.io/collect-data/ce-collection/sharphound.md); [SpecterOps: On-premises BloodHound Enterprise Architecture](https://bloodhound.specterops.io/on-premises/architecture.md). Ingestion then **merges** the incoming data into the existing graph rather than treating each file as an independent snapshot [SpecterOps: On-premises BloodHound Enterprise Architecture](https://bloodhound.specterops.io/on-premises/architecture.md). Enterprise documentation describes five steps: Collection -> Transmission -> Processing -> Analysis -> Visualization.

**Figure: Collection-to-graph pipeline.**

```mermaid
flowchart LR
  A["AD DS / AD CS via LDAP"] --> B["Collector"]
  C["Host APIs: SAM, sessions, LSA, registry"] --> B
  B --> D["CE: JSON per type in ZIP"]
  B --> E["BHE: HTTPS ingest"]
  D --> F["Merge using meta.methods"]
  E --> F
  F --> G["Graph store"]
  G --> H["Post-processing"]
  H --> I["Explore and pathfinding"]
```

The diagram separates collection inputs from the storage and modeling stages. Only the leftmost two nodes correspond to data obtained from a domain or host; everything to the right is a tool-produced representation. The graph store is deliberately left unlabeled because the backend is deployment-dependent, as explained next. **Sources:** [SpecterOps: BloodHound JSON Formats](https://bloodhound.specterops.io/integrations/bloodhound-api/json-formats.md); [SpecterOps: On-premises BloodHound Enterprise Architecture](https://bloodhound.specterops.io/on-premises/architecture.md); [SpecterOps: Traversable and Non-Traversable Edge Types](https://bloodhound.specterops.io/resources/edges/traversable-edges.md).

## Version-dependent storage and post-processing

The graph backend is not a single fact across products. The current "About BloodHound Nodes" page still describes nodes as stored in a Neo4j database, while Community Edition custom installation offers both Neo4j 4.4 (historical compose file) and an optional PostgreSQL graph driver, and on-premises Enterprise uses PostgreSQL 18 for application data and graph storage [SpecterOps: About BloodHound Nodes](https://bloodhound.specterops.io/resources/nodes/overview.md); [SpecterOps: BloodHound CE Custom Installation](https://bloodhound.specterops.io/get-started/custom-installation.md); [SpecterOps: On-premises BloodHound Enterprise Architecture](https://bloodhound.specterops.io/on-premises/architecture.md). Treat backend statements as version- and deployment-dependent and verify the installed system.

Post-processing is defined as analysis that models structural aspects inherent to a system but not directly collected [SpecterOps: BloodHound Glossary](https://bloodhound.specterops.io/resources/glossary/overview.md). It turns raw ACL properties into modeled edges: `GetChanges` plus `GetChangesAll` become the traversable `DCSync` edge, and `OwnsRaw` / `WriteOwnerRaw` become refined ownership edges [SpecterOps: Traversable and Non-Traversable Edge Types](https://bloodhound.specterops.io/resources/edges/traversable-edges.md). These relationships are calculated outputs, not new observations; details are at [[graph-relationships]].

## Relationships with other components

Processing ends where analysis begins: [[graph-modeling]] defines the node and edge model that ingestion populates, [[collection-output]] describes the input files, and [[data-interpretation]] explains how to assign provenance to a finished edge. Because post-processing depends on version-specific rules, an older collector dataset can silently lack edges present in a newer one.

## Defensive relevance

Anyone reconciling a graph against a directory audit must identify which edges came from post-processing before treating them as evidence of a stored ACE. Both [[data-limitations]] and [[bh-vs-effective-state]] cover the consequences.

## Limitations — What this page does not tell you

This page does not describe collector internals, LDAP query construction, archive layout in full, or how to configure a graph database. It does not assert that every processed relationship corresponds to a live Windows setting. It gives neither exploitability judgments nor a complete list of post-processing rules, which changes between releases.

## Related concepts

[[data-collection]], [[collection-output]], [[graph-modeling]], [[graph-relationships]], [[analysis]], [[data-limitations]], [[what-bh-does-not-represent]], [[bh-vs-effective-state]]
