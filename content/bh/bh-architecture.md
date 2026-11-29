---
title: "BloodHound Architecture"
section: bh
slug: bh-architecture
aliases: ["BloodHound", "BH"]
summary: "The canonical architecture page: a collector-to-graph pipeline that models collected Active Directory evidence as nodes and edges for path analysis."
evidence: modeled
related:
  - collectors
  - data-collection
  - data-processing
  - graph-modeling
  - bh-editions
  - bh-vs-effective-state
  - what-bh-does-not-represent
  - data-limitations
refs:
  - title: "Introduction to BloodHound"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/get-started/introduction.md"
    section: "BloodHound Enterprise vs Community Edition; OpenGraph; Attack Path Management"
    date: "n.d."
  - title: "On-premises BloodHound Enterprise: Architecture"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/on-premises/architecture.md"
    section: "Core components; data flow; PostgreSQL; collector hosts"
    date: "n.d."
  - title: "BloodHound JSON Formats"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/integrations/bloodhound-api/json-formats.md"
    section: "data/meta structure; methods bitmask; ingest endpoints"
    date: "n.d."
  - title: "About BloodHound Nodes"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/nodes/overview.md"
    section: "Node concept; storage wording; Entity Panel"
    date: "n.d."
  - title: "About BloodHound Edges"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/edges/overview.md"
    section: "Edge direction; properties; traversability"
    date: "n.d."
  - title: "BloodHound-Legacy (GitHub repository)"
    author: "SpecterOps"
    url: "https://github.com/SpecterOps/BloodHound-Legacy"
    section: "README: v4 deprecation and replacement by Community Edition"
    date: "n.d."
  - title: "Traversable and Non-Traversable Edge Types"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/edges/traversable-edges.md"
    section: "Post-processing; traversability; DCSync composite"
    date: "n.d."
  - title: "BloodHound Glossary"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/glossary/overview.md"
    section: "Attack Path; Composite Edge; Post-Processing; Finding"
    date: "n.d."
  - title: "SharpHound Data Collection and Permissions"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md"
    section: "AD Structure; local groups; sessions; registry"
    date: "n.d."
  - title: "SharpHound Community Edition"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/ce-collection/sharphound.md"
    section: "Basic Usage; native Windows API and LDAP namespace functions"
    date: "n.d."
  - title: "Search and pathfinding | BloodHound Documentation"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/analyze-data/explore/search"
    section: "Illustration source"
    date: "n.d."
---

## Overview

BloodHound is a graph-analysis system for identity and privilege relationships. SpecterOps describes it as using graph theory to reveal hidden and often unintended relationships in Active Directory and Entra ID, and its unit of analysis is the **Attack Path** — a chain of abusable privileges and user behaviors connecting principals [SpecterOps: Introduction to BloodHound](https://bloodhound.specterops.io/get-started/introduction.md); [SpecterOps: Glossary](https://bloodhound.specterops.io/resources/glossary/overview.md). This page establishes the pipeline and evidence layers. [[bloodhound-tool]] covers UI mechanics only, [[collectors]] is canonical for collector families, and [[bh-editions]] separates product variants.

**Evidence layer:** the graph is **modeled** output built from **collected** source data. A BloodHound graph is a point-in-time model of collected data, not a live Windows configuration evaluator and not an authoritative source of effective permissions. See [[what-bh-does-not-represent]], [[data-limitations]] and [[bh-vs-effective-state]].

## Why this exists

Directory data answers "what objects exist and how are they configured?" Windows answers "what happens at logon and at an access check?" Neither answer alone describes how a chain of individually legitimate relationships can connect a low-privilege principal to a high-value target. BloodHound supplies a third view: a graph whose vertices are principals and objects, and whose edges represent modeled privilege relationships. [[permission-evaluation]] and [[group-membership-resolution]] evaluate one step at a time; graph traversal makes cross-object chains visible.

## Product and lineage boundary

Current documentation covers two products. BloodHound Enterprise (BHE) is a managed SaaS or on-premises application for continuous Attack Path Management with scheduled collection, reconciliation, findings and remediation guidance. BloodHound Community Edition (BHCE) is free and open source, assessment-oriented, and uses manual collection and file ingestion [SpecterOps: Introduction to BloodHound](https://bloodhound.specterops.io/get-started/introduction.md). Legacy BloodHound (1.x–4.x) is a deprecated, separate product line [SpecterOps: BloodHound-Legacy](https://github.com/SpecterOps/BloodHound-Legacy). Edge models are not stable across releases; [[bh-editions]] records the details.

## Architecture: where each layer resides

The pipeline is best read as five stages, each at a different evidence layer.

1. **Source systems (source data / configured).** Active Directory Domain Services (AD DS) directory data from domain controllers over LDAP, host-local configuration from domain-joined systems (local groups, sessions, user rights, registry), and, in newer products, non-AD sources through OpenGraph collectors [SpecterOps: Data Collection and Permissions](https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md).
2. **Collection (collected).** SharpHound CE uses native Windows API and LDAP namespace functions as a domain user [SpecterOps: SharpHound CE](https://bloodhound.specterops.io/collect-data/ce-collection/sharphound.md).
3. **Transport and output (collected, serialized).** CE writes one JSON type per file in a ZIP with a `meta` object; BHE transmits over HTTPS with zero local storage [SpecterOps: JSON Formats](https://bloodhound.specterops.io/integrations/bloodhound-api/json-formats.md); [SpecterOps: BHE Architecture](https://bloodhound.specterops.io/on-premises/architecture.md). [[collection-output]] and [[data-collection]] describe this stage.
4. **Ingestion and storage (merged collected data).** Ingestion merges files into a graph store. The backend is version- and deployment-dependent: the current node documentation still says Neo4j, CE custom installation offers Neo4j 4.4 or an optional PostgreSQL graph driver, and on-premises BHE uses PostgreSQL for application data and graph storage [SpecterOps: About Nodes](https://bloodhound.specterops.io/resources/nodes/overview.md); [SpecterOps: BHE Architecture](https://bloodhound.specterops.io/on-premises/architecture.md). Do not treat either backend as universal.
5. **Modeling and analysis (derived, inferred, modeled).** Post-processing models structural facts that are not directly collected, producing composite edges; pathfinding then searches traversable edges only [SpecterOps: Traversable and Non-Traversable Edge Types](https://bloodhound.specterops.io/resources/edges/traversable-edges.md). [[data-processing]], [[graph-modeling]] and [[path-models]] cover these stages.

## How it works

Collectors do not decide edges; they emit typed JSON describing observed objects, descriptors and membership. The ingestor maps these into [[nodes]] and raw [[edges]]. Post-processing then applies rules — for example, `GetChanges` plus `GetChangesAll` become the traversable `DCSync` composite edge, while the two inputs remain non-traversable [SpecterOps: Traversable and Non-Traversable Edge Types](https://bloodhound.specterops.io/resources/edges/traversable-edges.md). Edge direction indicates the direction of privilege, so a path reads as a sequence of relationships rather than an executed sequence of actions [SpecterOps: About Edges](https://bloodhound.specterops.io/resources/edges/overview.md). Findings, Exposure/Impact and Privilege Zones belong to the BHE analysis layer, not raw collector output [SpecterOps: Introduction to BloodHound](https://bloodhound.specterops.io/get-started/introduction.md); [SpecterOps: Glossary](https://bloodhound.specterops.io/resources/glossary/overview.md).

**Figure: Collector-to-graph pipeline.**
```mermaid
flowchart LR
  AD["AD DS / host / registry sources"] --> C["Collector: SharpHound"]
  C --> J["JSON files in ZIP (CE)"]
  C --> I["HTTPS ingest (BHE)"]
  J --> G["Graph store: Neo4j or PostgreSQL"]
  I --> G
  G --> P["Post-processing: composite edges"]
  P --> Q["Nodes and edges"]
  Q --> F["Pathfinding / analysis"]
  U["Analyst markup: Owned, High Value"] --> Q
```

Collector output is evidence; `Owned` and `High Value` markers are analyst-supplied labels stored in the same graph. Pathfinding operates on the modeled result, not the source systems. **Sources:** [SpecterOps: Introduction to BloodHound](https://bloodhound.specterops.io/get-started/introduction.md); [SpecterOps: BHE Architecture](https://bloodhound.specterops.io/on-premises/architecture.md); [SpecterOps: JSON Formats](https://bloodhound.specterops.io/integrations/bloodhound-api/json-formats.md); [SpecterOps: Traversable and Non-Traversable Edge Types](https://bloodhound.specterops.io/resources/edges/traversable-edges.md).

## Relationships with other components

The graph is one [[evidence-source-map|evidence view]] beside [[adsi-edit]], [[gpmc]] and [[gp-results-tool]]. Collected ACL data overlaps [[ad-acls]] but stops at stored descriptors; collected group data overlaps [[groups]] but stops at the `member` attribute; collected host data overlaps [[user-rights]] but is limited to the rights SharpHound reads. Every overlap is partial, which is why [[bh-vs-admin-tools]] and [[bh-vs-effective-state]] exist.

## Concrete example

A computer object carries an ACE granting a principal a right to modify it; the same principal is a member of a group that is a local administrator on that computer. The collector reads the descriptor via LDAP and the local group membership via remote SAM. The graph stores an ACL edge and an `AdminTo` edge. It does **not** run a token check: the principal's current logon token, deny ACEs and host controls are outside the model. [[acl-collection]] and [[sessions-and-local-groups]] document those boundaries.

## Common misconceptions

- "The graph shows effective access." It shows modeled relationships derived from collected descriptors; [[permission-evaluation]] performs the actual decision.
- "Every edge is traversable." Non-traversable edges are excluded from pathfinding even though they are real modeled data.
- "Collectors read everything Windows knows." They read a defined set of APIs and attributes; [[collection-scope]] lists the limits.

## Defensive and administrative relevance

Use the graph to find structural exposure, then verify candidates against [[defensive-use]] and [[evidence-sources-and-reliability]]. SpecterOps compares privileged collection to a privileged vulnerability scan; without it the risk picture is "limited and less accurate".

## Verification and investigation

Compare a modeled edge with the underlying attribute in [[adsi-edit]] or a directory query, and compare any permission claim with [[effective-permissions]] or [[gp-results-tool]]. Note collection timestamps: a relationship that is absent from one collection is not proof that it no longer exists.

## Tooling

[[sharphound-tool]] describes the executable; [[bloodhound-tool]] describes the interface.

## Limitations — What this page does not tell you

This architecture page does not tell you the effective permissions of any principal, the effective policy on any host, whether a modeled path is exploitable, or whether source data was complete. A BloodHound graph is a point-in-time model of collected data — not a live Windows configuration evaluator and not an authoritative source of effective permissions. Version-specific edge behavior and graph-backend choices must be verified for the deployed edition. See [[what-bh-does-not-represent]], [[data-limitations]] and [[bh-vs-effective-state]].

## Illustrations

![BloodHound Explore view of a modeled path. This is a point-in-time graph model, not an effective-permission evaluation.](assets/img/bloodhound-graph-path.png)

**Image source:** [Search and pathfinding | BloodHound Documentation](https://bloodhound.specterops.io/analyze-data/explore/search) — SpecterOps. Official SpecterOps BloodHound documentation image; no explicit license stated on the docs page - attribute to source and confirm reuse terms before publication.

## Related concepts

- [[collectors]] — the collector families that produce the input data.
- [[data-collection]] — collection methods and their mechanics.
- [[data-processing]] — ingestion and post-processing stages.
- [[graph-modeling]] — how collected facts become nodes and edges.
- [[bh-editions]] — CE, Enterprise and Legacy differences.
- [[bh-vs-effective-state]] — why the graph is not effective state.
