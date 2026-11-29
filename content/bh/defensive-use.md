---
title: "Defensive Use"
section: bh
slug: defensive-use
aliases: ["BloodHound for Defense"]
summary: "How a point-in-time privilege graph can support defensive triage, prioritization and verification without becoming an authoritative state report."
evidence: derived
related:
  - bh-vs-effective-state
  - data-limitations
  - what-bh-does-not-represent
  - data-interpretation
  - ad-security-auditing
  - evidence-source-map
refs:
  - title: "Introduction to BloodHound"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/get-started/introduction.md"
    section: "BloodHound Enterprise versus CE; Attack Path Management"
    date: "Current docs (2026)"
  - title: "Privileged Collection in SharpHound"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/enterprise-collection/privileged-collection.md"
    section: "Privileged scan analogy; accuracy caveat"
    date: "Current"
  - title: "Least-Privileged Collection in SharpHound"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/enterprise-collection/least-privileged-collection.md"
    section: "Delegated collection; URA limitation"
    date: "Current"
  - title: "Data Reconciliation and Retention"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/enterprise-collection/data-retention.md"
    section: "TTLs; last-seen; reconciliation"
    date: "Current"
  - title: "Search and pathfinding"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/analyze-data/explore/search.md"
    section: "Filters; ETAC; OpenGraph limits"
    date: "Current"
  - title: "BloodHound Glossary"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/glossary/overview.md"
    section: "Findings; Exposure; Impact; Choke Point; Zone"
    date: "Current"
  - title: "SharpHound Community Edition Flags"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/ce-collection/sharphound-flags.md"
    section: "Enumeration options; GPOLocalGroup; output flags"
    date: "Current"
  - title: "SharpHound Data Collection and Permissions"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md"
    section: "AD Structure; Local Groups; URAs; Sessions; Cert Services; CA/DC Registry"
    date: "Current"
  - title: "Traversable and Non-Traversable Edge Types"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/edges/traversable-edges.md"
    section: "Traversability; post-processing; DCSync composite"
    date: "Current"
  - title: "On-premises BloodHound Enterprise: Architecture"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/on-premises/architecture.md"
    section: "Core components; PostgreSQL 18; zero local collector storage; data flow"
    date: "Current"
  - title: "BloodHound CE Custom Installation"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/get-started/custom-installation.md"
    section: "Change backend database; graph_driver: pg; Neo4j 4.4"
    date: "Current"
  - title: "Release Notes v8.0.0"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/release-notes/v8-0-0.md"
    section: "OpenGraph; inherited ACEs; RODC; reverted Contains changes"
    date: "2025-07-29"
  - title: "HasSession (edge)"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/edges/has-session.md"
    section: "Session caveats; short-lived sessions; edge schema"
    date: "Current"
  - title: "CanRDP (edge)"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/edges/can-rdp.md"
    section: "URA requirement; no privilege guarantee"
    date: "Current"
---

## Overview

Defensive use means treating a BloodHound graph as a **derived** index of privilege relationships to be investigated, not as a compliance record. **Evidence layer:** the analysis layer is derived from **collected**, **inferred** and **modeled** inputs; verification results are **observed** or **effective**. A BloodHound graph is a point-in-time model of collected data, **not** a live Windows configuration evaluator or an authoritative source of effective permissions; see [[what-bh-does-not-represent]], [[data-limitations]] and [[bh-vs-effective-state]].

## Why this exists

Directory privileges are distributed across objects, groups, hosts and policy. Graph analysis is useful precisely because it can show reachability that no single console displays. SpecterOps frames Enterprise as continuous Attack Path Management with scheduled collection, reconciliation, findings, remediation guidance and exposure/impact metrics, while Community Edition is oriented to testing and validation [SpecterOps: Introduction to BloodHound](https://bloodhound.specterops.io/get-started/introduction.md). Both depend on collection quality.

## Legitimate defensive questions

A graph can help answer questions about structure: which principals are reachable from a given starting point in the model, which objects recur across many paths, which GPO links or ACLs are unusual relative to a baseline, and whether a known privileged group has additional members not expected from directory review. Enterprise findings, exposure and impact counts, choke points, Tier Zero / Privilege Zones, Metatree and Posture are analysis-layer constructs computed over the model [SpecterOps: BloodHound Glossary](https://bloodhound.specterops.io/resources/glossary/overview.md). They are triage outputs, not findings of Windows fact.

It cannot answer questions that require live evaluation: whether a token currently contains a group, whether a deny ACE or special identity changes an access check, whether a GPO's settings actually reached a host, whether a session still exists, or whether endpoint controls block an action. Those questions belong to [[permission-evaluation]], [[gp-processing]], [[logon-sessions]] and [[effective-state]].

## Collection quality determines defensive value

Privileged collection is compared by SpecterOps to a privileged vulnerability scan: without it the risk picture is "limited and less accurate" [SpecterOps: Privileged Collection in SharpHound](https://bloodhound.specterops.io/collect-data/enterprise-collection/privileged-collection.md). Directory data is broadly readable by Authenticated Users, but local group membership from remote SAM, sessions and User Rights Assignments require elevated or delegated access; URA enumeration has no least-privilege path [SpecterOps: Least-Privileged Collection in SharpHound](https://bloodhound.specterops.io/collect-data/enterprise-collection/least-privileged-collection.md). Hosts that are offline, excluded or outside the configured domain scope contribute nothing. A DCOnly collection cannot observe host-local privilege; `GPOLocalGroup` can only infer it from GPO links [SpecterOps: SharpHound Community Edition Flags](https://bloodhound.specterops.io/collect-data/ce-collection/sharphound-flags.md).

This has a direct defensive consequence: the absence of a path is not evidence of safety. Record collection methods, scope and account privileges with every report, and consult [[collection-scope]] and [[data-limitations]] before drawing conclusions.

## Verification workflow

| Step | Action | Evidence layer produced |
|---|---|---|
| 1 | Define the question and scope; confirm target domains and hosts were collected | Collection metadata |
| 2 | Locate the relevant edge; classify its provenance in [[graph-relationships]] | Modeled / derived |
| 3 | Check collection time and last-seen values; apply retention rules | Temporal metadata |
| 4 | Identify the owning system for the underlying datum | Source layer |
| 5 | Query that system with the appropriate tool from [[evidence-source-map]] | Observed / effective |
| 6 | Record agreement or drift; feed discrepancies into [[configuration-drift]] | Reconciled result |

Step 5 is where graph claims become defensible findings. An ACL edge must be compared with the stored descriptor and, where the question concerns real access, with an access check under [[permission-evaluation]]. A `GPLink` claim must be checked against GPO scope and, if effective settings matter, against RSoP in [[gp-results]]. A session edge must be treated as behavioral: Enterprise applies a TTL and states that `HasSession` edges indicate patterns rather than presence at an exact moment [SpecterOps: Data Reconciliation and Retention](https://bloodhound.specterops.io/collect-data/enterprise-collection/data-retention.md); a session does not guarantee credential material is present [SpecterOps: HasSession edge](https://bloodhound.specterops.io/resources/edges/has-session.md). An AD CS edge must be checked against the CA registry descriptor, which is authoritative over the AD copy [SpecterOps: SharpHound Data Collection and Permissions](https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md).

## Prioritization without overclaiming

Composite edges deserve special caution. `DCSync` is assembled by post-processing from `GetChanges` and `GetChangesAll`, and `CanRDP` requires both local group membership and a user right yet explicitly does not guarantee privileged execution [SpecterOps: Traversable and Non-Traversable Edge Types](https://bloodhound.specterops.io/resources/edges/traversable-edges.md); [SpecterOps: CanRDP edge](https://bloodhound.specterops.io/resources/edges/can-rdp.md). Use such edges to decide what to verify first, not to assert that a condition exists. Version changes matter: edge inventories, inherited-ACE lineage, RODC detection and `Contains` modeling are collector- and release-dependent [SpecterOps: Release Notes v8.0.0](https://bloodhound.specterops.io/resources/release-notes/v8-0-0.md).

Enterprise access controls also shape the defensive view. ETAC limits search and pathfinding to environments a user can access, so a report may be partial even when the database is complete [SpecterOps: Search and pathfinding](https://bloodhound.specterops.io/analyze-data/explore/search.md). Owned and High Value markers are analyst annotations and must not be reported as collected evidence.

## Operational placement

On-premises Enterprise separates the application host from collector hosts and uses PostgreSQL for application data and graph storage; collectors transmit over encrypted HTTPS with no local storage [SpecterOps: On-premises BloodHound Enterprise Architecture](https://bloodhound.specterops.io/on-premises/architecture.md). Community Edition stores ZIP output on disk for manual ingest. Graph storage elsewhere may be Neo4j 4.4 or the optional PostgreSQL graph driver [SpecterOps: BloodHound CE Custom Installation](https://bloodhound.specterops.io/get-started/custom-installation.md). These deployment facts affect data handling, not AD semantics. [[ad-security-auditing]] provides the broader audit context.

## Relationships with other components

[[data-interpretation]] governs how results are read, [[path-models]] qualifies reachability claims, and [[bh-vs-effective-state]] supplies the reconciliation rationale. [[what-bh-does-not-represent]] is the boundary reference.

## Limitations — What this page does not tell you

This page contains no attack recipe, exploitation command or remediation script. It does not certify compliance, does not guarantee that a collection covered every host, and cannot replace host, directory or policy verification. It does not claim that graph tools or administrative tools are universally authoritative.

## Related concepts

[[bh-vs-effective-state]], [[data-limitations]], [[what-bh-does-not-represent]], [[data-interpretation]], [[graph-relationships]], [[path-models]], [[evidence-source-map]], [[configuration-drift]], [[ad-security-auditing]], [[bh-vs-admin-tools]]
