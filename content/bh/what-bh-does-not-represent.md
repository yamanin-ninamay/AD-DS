---
title: "What BloodHound Does Not Represent"
section: bh
slug: what-bh-does-not-represent
aliases: ["Blind Spots", "BloodHound Limitations"]
summary: "The categories of Windows and AD state that a BloodHound graph does not model, evaluate or guarantee."
evidence: modeled
related:
  - data-limitations
  - bh-vs-effective-state
  - graph-modeling
  - data-interpretation
  - defensive-use
  - gpo-related-data
refs:
  - title: "SharpHound Data Collection and Permissions"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md"
    section: "AD Structure; Local Groups; URAs; Sessions; Cert Services; CA/DC Registry"
    date: "Current"
  - title: "SharpHound Community Edition Flags"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/ce-collection/sharphound-flags.md"
    section: "Enumeration options including GPOLocalGroup"
    date: "Current"
  - title: "Data Reconciliation and Retention"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/enterprise-collection/data-retention.md"
    section: "HasSession reconciliation; TTLs; last-seen"
    date: "Current"
  - title: "HasSession (edge)"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/edges/has-session.md"
    section: "Session caveats; short-lived sessions"
    date: "Current"
  - title: "Traversable and Non-Traversable Edge Types"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/edges/traversable-edges.md"
    section: "Post-processing; composite edges; DCSync"
    date: "Current"
  - title: "Introduction to BloodHound"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/get-started/introduction.md"
    section: "Enterprise versus Community Edition; analysis scope"
    date: "Current docs (2026)"
  - title: "Privileged Collection in SharpHound"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/enterprise-collection/privileged-collection.md"
    section: "Privileged scan analogy; accuracy caveat"
    date: "Current"
  - title: "Search and pathfinding"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/analyze-data/explore/search.md"
    section: "Pathfinding algorithm; filters; ETAC; OpenGraph limits"
    date: "Current"
  - title: "BloodHound Glossary"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/glossary/overview.md"
    section: "Attack Path; Composite Edge; Post-Processing; Finding; Exposure; Impact; Zone"
    date: "Current"
  - title: "GPLink (edge)"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/edges/gp-link.md"
    section: "Scope semantics; Enforced; edge schema"
    date: "Current"
  - title: "Contains (edge)"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/edges/contains.md"
    section: "Inheritance and linked-GPO containment; edge schema"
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

This page defines the boundary of the BloodHound model. **Evidence layer:** the graph is **collected** data plus **derived** and **modeled** relationships; everything outside those inputs is unrepresented. A BloodHound graph is a point-in-time model of collected data, **not** a live Windows configuration evaluator or an authoritative source of effective permissions. The two adjacent pages — [[data-limitations]] and [[bh-vs-effective-state]] — describe, respectively, gaps inside collection and how to reconcile a graph with actual state.

## Why this exists

Graph tools invite a category error: a drawn line looks like a verified fact about a system. A graph edge is a statement about the tool's model at collection time. SpecterOps itself frames privileged collection as analogous to a privileged vulnerability scan and warns that without it the risk picture is "limited and less accurate" [SpecterOps: Privileged Collection in SharpHound](https://bloodhound.specterops.io/collect-data/enterprise-collection/privileged-collection.md). A limited picture is not a universal one.

## What the graph does contain

The collector reads directory objects and attributes from domain controllers, security descriptors on AD objects, trust objects, GPO objects and links, site topology, local group membership from host SAM, sessions, selected user rights, and registry configuration on certificate authorities, domain controllers and hosts [SpecterOps: SharpHound Data Collection and Permissions](https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md). From those inputs the model builds typed [[nodes]] and [[edges]], including post-processed composites. That is the entire evidence basis for [[analysis]].

**Figure: Represented inputs and unrepresented state.**

```mermaid
flowchart LR
  A["LDAP objects, ACLs, trusts, GPO links"] --> D["BloodHound graph"]
  B["Host SAM, sessions, LSA rights"] --> D
  C["CA / DC registry values"] --> D
  E["SYSVOL settings and RSoP"] --> F["Not evaluated"]
  G["Live tokens and deny ACEs"] --> H["Not evaluated"]
  I["Host controls and reachability"] --> J["Not graph inputs"]
  D --> K["Modeled paths"]
```

The gray area is conceptual: nodes E through J are not graph vertices at all. The figure shows that the right-hand boundary is a modeling boundary, not a storage limitation. **Sources:** [SpecterOps: SharpHound Data Collection and Permissions](https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md); [SpecterOps: GPLink edge](https://bloodhound.specterops.io/resources/edges/gp-link.md); [SpecterOps: Data Reconciliation and Retention](https://bloodhound.specterops.io/collect-data/enterprise-collection/data-retention.md).

## Boundary 1: policy configuration is not effective configuration

Documented GPO data consists of object properties, links, enforcement flags and ACLs. `GPLink` describes scope — the GPO applies its settings to objects in the linked container — and `Contains` models that containment [SpecterOps: GPLink edge](https://bloodhound.specterops.io/resources/edges/gp-link.md); [SpecterOps: Contains edge](https://bloodhound.specterops.io/resources/edges/contains.md). No cited official source states that BloodHound parses SYSVOL template files or computes Resultant Set of Policy. `GPOLocalGroup` is a **GPO-to-computer inference** used to suggest local group members without contacting the hosts [SpecterOps: SharpHound CE Flags](https://bloodhound.specterops.io/collect-data/ce-collection/sharphound-flags.md). It is not an observation of local group membership and cannot account for settings that were applied earlier and later changed, blocked by inheritance, filtered by WMI or security filtering, or modified by loopback processing. [[gpo-related-data]] and [[rsop]] cover the distinct layers.

## Boundary 2: stored descriptors are not effective permissions

ACL-derived edges come from stored security descriptors. They do not simulate the access check for a specific token: deny ACEs, special identities, owner rights restrictions and conditional evaluation are outside the graph model. The AD CS case makes the distinction concrete. The CA registry security descriptor holds the **effective** permissions; changes in the CA registry replicate to the AD copy, but not the other way [SpecterOps: SharpHound Data Collection and Permissions](https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md). If registry collection did not occur, some enrollment restrictions are assumed absent rather than verified — an explicit default assumption in the tool. [[permission-evaluation]] and [[effective-permissions]] describe the real evaluation path.

## Boundary 3: sessions are behavior, not instantaneous presence

A `HasSession` edge records that a user identity was observed on a computer during a collection window. Enterprise documentation states that these edges indicate patterns of behavior rather than a session active at any exact moment, and that sessions can be short-lived [SpecterOps: HasSession edge](https://bloodhound.specterops.io/resources/edges/has-session.md). A session also does not guarantee credential material is present, only possible. Enterprise reconciliation deliberately applies a time-to-live to `HasSession` rather than removing it on the next scan [SpecterOps: Data Reconciliation and Retention](https://bloodhound.specterops.io/collect-data/enterprise-collection/data-retention.md). An absence in one collection "does not assume that an object or edge no longer exists." The TTL means a displayed session edge may outlive the observed logon; it is not a live session query.

## Boundary 4: composite edges are calculations, not observations

Post-processing models structural aspects inherent to a system but not directly collected [SpecterOps: BloodHound Glossary](https://bloodhound.specterops.io/resources/glossary/overview.md). `DCSync` is assembled from two non-traversable facts, `GetChanges` and `GetChangesAll`; `CanRDP` requires both group membership and a user right [SpecterOps: Traversable and Non-Traversable Edge Types](https://bloodhound.specterops.io/resources/edges/traversable-edges.md). Such edges can be absent when an input was not collected, and their rules have changed between versions: BloodHound 2.0 removed the DCSync edge, and modern versions restored it as a composite [SpecterOps: BloodHound 2.0](https://specterops.io/blog/2018/08/07/bloodhound-2-0/).

## Boundary 5: paths are not exploitability proofs

Pathfinding is shortest-path, traversable-only reachability over the model [SpecterOps: Search and pathfinding](https://bloodhound.specterops.io/analyze-data/explore/search.md). It does not evaluate endpoint protection, LSASS protection, network reachability, authentication policy silos, encryption-type mismatches or selectively authenticated trusts. An edge's own documentation frequently lists conditions beyond the edge; `CanRDP` explicitly does not guarantee privileged execution [SpecterOps: CanRDP edge](https://bloodhound.specterops.io/resources/edges/can-rdp.md).

## Additional exclusions

Visibility is access-controlled: ETAC limits search and pathfinding to environments a user can access, so the UI may show a partial graph from a complete database [SpecterOps: Search and pathfinding](https://bloodhound.specterops.io/analyze-data/explore/search.md). Owned and High Value markings and zone rules are analyst-supplied state, not collected evidence. Not all analysis features exist in both editions, so an exposure metric in Enterprise has no Community Edition counterpart [SpecterOps: Introduction to BloodHound](https://bloodhound.specterops.io/get-started/introduction.md).

## Defensive relevance

Use the graph to generate questions, then answer them in the owning system: [[configuration-verification]] for configured state, [[effective-state]] for evaluated outcomes, and [[defensive-use]] for a reconciliation workflow. Never cite a graph edge alone as proof of current effective access.

## Limitations — What this page does not tell you

This page does not provide abuse procedures, does not list every unmodeled Windows setting, and cannot tell you whether a specific edge in your graph is stale without collection metadata. It does not assert that other tools are universally authoritative either; see [[bh-vs-admin-tools]] for a comparison of layers.

## Related concepts

[[what-bh-does-not-represent]], [[data-limitations]], [[bh-vs-effective-state]], [[bh-vs-admin-tools]], [[graph-modeling]], [[data-interpretation]], [[defensive-use]], [[gpo-related-data]], [[path-models]]
