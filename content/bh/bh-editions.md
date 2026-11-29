---
title: "Editions and Versions"
section: bh
slug: bh-editions
aliases: ["BloodHound CE", "BloodHound Community Edition", "BloodHound Legacy", "BloodHound Enterprise"]
summary: "Separates BloodHound Enterprise, Community Edition and the deprecated Legacy line, and identifies behavior that changes with product version."
evidence: source
related:
  - bh-architecture
  - collectors
  - collection-output
  - data-limitations
  - bh-vs-effective-state
  - what-bh-does-not-represent
refs:
  - title: "Introduction to BloodHound"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/get-started/introduction.md"
    section: "BloodHound Enterprise vs Community Edition; OpenGraph"
    date: "n.d."
  - title: "BloodHound-Legacy (GitHub repository)"
    author: "SpecterOps"
    url: "https://github.com/SpecterOps/BloodHound-Legacy"
    section: "README: deprecation notice and replacement"
    date: "n.d."
  - title: "Legacy BloodHound documentation index (deprecated)"
    author: "SpecterOps"
    url: "https://bloodhound.readthedocs.io/en/latest/"
    section: "Deprecation notice; version 4.3.1"
    date: "n.d."
  - title: "BloodHound 2.0"
    author: "Rohan Vazarkar / SpecterOps"
    url: "https://specterops.io/blog/2018/08/07/bloodhound-2-0/"
    section: "JSON/ZIP output; DCSync removal; 1.4 and 1.5 history"
    date: "2018-08-07"
  - title: "BloodHound CE Custom Installation"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/get-started/custom-installation.md"
    section: "Change backend database; graph_driver: pg; Neo4j 4.4"
    date: "n.d."
  - title: "Release Notes v8.0.0"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/release-notes/v8-0-0.md"
    section: "OpenGraph; inherited-ACE tracking; reverted Contains changes"
    date: "2025-07-29"
  - title: "On-premises BloodHound Enterprise: Architecture"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/on-premises/architecture.md"
    section: "PostgreSQL; collector hosts; data flow"
    date: "n.d."
  - title: "About BloodHound Nodes"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/nodes/overview.md"
    section: "Node concept; storage wording"
    date: "n.d."
---

## Overview

"BloodHound" names three distinct product lines, and mixing them produces incorrect claims about edges, storage and collection. Current documentation describes **BloodHound Enterprise (BHE)** and **BloodHound Community Edition (BHCE)**; **Legacy BloodHound** is a deprecated predecessor [SpecterOps: Introduction to BloodHound](https://bloodhound.specterops.io/get-started/introduction.md); [SpecterOps: BloodHound-Legacy](https://github.com/SpecterOps/BloodHound-Legacy).

**Evidence layer:** this page is a **source**-level product map. Whatever the edition, a BloodHound graph is a point-in-time model of collected data — not a live Windows configuration evaluator and not an authoritative source of effective permissions. See [[what-bh-does-not-represent]], [[data-limitations]] and [[bh-vs-effective-state]].

## Why this exists

Official documentation for the products coexists on one site while older documentation remains under `bloodhound.readthedocs.io`, deprecated by the legacy documentation site (the version selector referenced in research is 4.3.1; the deprecation notice itself does not carry a date) [SpecterOps: Legacy docs index](https://bloodhound.readthedocs.io/en/latest/). A claim verified against one documentation set may be false for another, so edition and version must be stated before any behavioral assertion.

## The three product lines

**BloodHound Enterprise** is a fully managed SaaS or on-premises application for continuous Attack Path Management: scheduled collection, data reconciliation, exposure and impact metrics, findings, remediation guidance and support [SpecterOps: Introduction to BloodHound](https://bloodhound.specterops.io/get-started/introduction.md). Its on-premises architecture separates a host running the API, UI, ingest and graph analysis from dedicated collector hosts; the collectors keep zero local storage and transmit over encrypted HTTPS [SpecterOps: BHE Architecture](https://bloodhound.specterops.io/on-premises/architecture.md).

**BloodHound Community Edition** is free and open source, oriented to testing and validation, with manual collection and file ingestion and no dedicated support [SpecterOps: Introduction to BloodHound](https://bloodhound.specterops.io/get-started/introduction.md). Its collector writes JSON-in-ZIP to disk. CE custom installation can change the graph backend: documentation describes Neo4j 4.4 in the supplied compose file plus an optional PostgreSQL graph driver (`graph_driver: pg`), recommending PostgreSQL 18 for new installs [SpecterOps: CE Custom Installation](https://bloodhound.specterops.io/get-started/custom-installation.md).

**Legacy BloodHound** covers the 1.x–4.x line. The `BloodHound-Legacy` repository states that v4 has been deprecated, was last updated in 2023, is no longer maintained and was replaced by Community Edition [SpecterOps: BloodHound-Legacy](https://github.com/SpecterOps/BloodHound-Legacy). Detailed 1.x/3.x behaviors should not be asserted from the remaining legacy shell; only the deprecation page, repository notice and the official 2.0 announcement were verifiable.

## Version-dependent behavior

Version changes have repeatedly altered what the graph contains. The 2.0 announcement records that 1.4 introduced ZIP ingestion, 1.5 introduced comma-separated collection methods, and 2.0 (2018) changed collector output to JSON-in-ZIP; 2.0 also **removed** the DCSync edge because it was inaccurate and covered only a small number of cases [SpecterOps: BloodHound 2.0](https://specterops.io/blog/2018/08/07/bloodhound-2-0/). Modern BloodHound models DCSync differently, as a traversable composite edge derived from two non-traversable edges — see [[graph-relationships]]. Release notes for v8.0.0 (2025-07-29) introduce OpenGraph and revert the v7.6.0 `Contains`-edge changes for performance reasons [SpecterOps: v8.0 Release Notes](https://bloodhound.specterops.io/resources/release-notes/v8-0-0.md). OpenGraph extends the graph to non-AD sources, but only *structured* graphs support full search and pathfinding [SpecterOps: Introduction to BloodHound](https://bloodhound.specterops.io/get-started/introduction.md).

The graph backend is likewise deployment-dependent: current node documentation still says Neo4j, CE permits both backends, and on-premises BHE uses PostgreSQL for application data and graph storage [SpecterOps: About Nodes](https://bloodhound.specterops.io/resources/nodes/overview.md); [SpecterOps: BHE Architecture](https://bloodhound.specterops.io/on-premises/architecture.md). This wording should be re-verified before publication because documentation changes.

## Editions compared

| Aspect | BHE | BHCE | Legacy (deprecated) |
|---|---|---|---|
| Delivery | SaaS or on-premises managed app | Free, open source | Deprecated open-source line |
| Collection | Scheduled, direct ingest; scan-type names | Manual JSON-in-ZIP upload; method flags | Historical collection flags |
| Analysis layer | Findings, exposure/impact, posture | Graph analysis, pathfinding | Older edge/query model |
| Graph backend | PostgreSQL (on-premises docs) | Neo4j 4.4 or PostgreSQL driver | Neo4j in legacy docs |

Collection *content* is more stable than collection naming: BHE scan types and CE collection methods are documented as effectively collecting the same data [SpecterOps: Data Collection and Permissions](https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md). See [[collectors]] and [[data-collection]].

## Limitations — What this page does not tell you

This page does not tell you which edition is installed in a given environment, the exact defaults of an unstated release, or whether a particular edge exists in your dataset. Version-dependent behavior must be verified against the documentation for the deployed version. It also does not tell you effective permissions or effective configuration: a BloodHound graph is a point-in-time model of collected data, not a live Windows configuration evaluator and not an authoritative source of effective permissions. See [[what-bh-does-not-represent]], [[data-limitations]] and [[bh-vs-effective-state]].

## Related concepts

- [[bh-architecture]] — the canonical pipeline shared by the current editions.
- [[collection-output]] — where CE and BHE transport paths diverge.
- [[data-limitations]] — edition-independent limits of the collected model.
