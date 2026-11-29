---
title: "BloodHound vs Effective State"
section: bh
slug: bh-vs-effective-state
aliases: ["Graph vs Reality"]
summary: "Why a modeled relationship is not an effective permission, an evaluated policy result or a live host state, and how to reconcile the two layers."
evidence: modeled
related:
  - what-bh-does-not-represent
  - data-limitations
  - effective-state
  - effective-permissions
  - permission-evaluation
  - rsop
  - defensive-use
refs:
  - title: "Data Reconciliation and Retention"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/enterprise-collection/data-retention.md"
    section: "Last collected / last seen; TTLs; reconciliation semantics"
    date: "Current"
  - title: "SharpHound Data Collection and Permissions"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md"
    section: "CA registry SD authoritative; URA collection; LDAP properties"
    date: "Current"
  - title: "GPLink (edge)"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/edges/gp-link.md"
    section: "Link scope semantics; Enforced"
    date: "Current"
  - title: "HasSession (edge)"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/edges/has-session.md"
    section: "Behavior patterns; short-lived sessions; credentials only possible"
    date: "Current"
  - title: "Traversable and Non-Traversable Edge Types"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/edges/traversable-edges.md"
    section: "Post-processing; composite DCSync"
    date: "Current"
  - title: "BloodHound CE Custom Installation"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/get-started/custom-installation.md"
    section: "Neo4j 4.4 versus PostgreSQL graph driver"
    date: "Current"
  - title: "On-premises BloodHound Enterprise: Architecture"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/on-premises/architecture.md"
    section: "Core components; PostgreSQL 18; zero local collector storage; data flow"
    date: "Current"
  - title: "CanRDP (edge)"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/edges/can-rdp.md"
    section: "URA requirement; no privilege guarantee"
    date: "Current"
---

## Overview

A BloodHound edge and an effective state answer different questions. An edge says that the tool's model, built from data collected at a previous time, contains a relationship of a given type. An effective state says what a system actually enforces now, after evaluation of tokens, security descriptors, policy precedence and local configuration. **Evidence layer:** this page contrasts **modeled/derived** graph evidence with **effective** and **observed** evidence. A BloodHound graph is a point-in-time model of collected data, **not** a live Windows configuration evaluator or an authoritative source of effective permissions; see [[what-bh-does-not-represent]] and [[data-limitations]] for the boundaries.

## Why this exists

The words "can" and "has" in graph edge names invite an effective-state reading. `AdminTo` sounds like a present capability; `HasSession` sounds like a current logon; `GPLink` sounds like applied settings. Each is actually a modeling shorthand with documented conditions and a collection timestamp. Confusing the layers produces reports that overstate access and missed changes that the graph could not see.

## Technical definition of the layers

The canonical layered model used throughout this knowledge base separates storage, transport, scope, enforcement, evaluation, effective/observed state and tool views in [[source-vs-result]] and [[evidence-source-map]]. Directory data in NTDS.dit or returned by LDAP is **source data**. A [[security-descriptors|security descriptor]] with an explicit ACE is **configured**. The outcome of an access check against a [[security-tokens|token]] is **effective** and is described in [[permission-evaluation]] and [[effective-permissions]]. A BloodHound edge is a **modeled** statement derived from a subset of those inputs. It sits in the last layer, alongside other tool views in [[bh-vs-admin-tools]].

## Comparison

| Question | BloodHound graph | Effective-state evidence |
|---|---|---|
| Can this principal change that AD object? | An ACL-derived edge from the stored descriptor | An access check for a specific token under [[permission-evaluation]] |
| Is this user logged on here now? | `HasSession` from a collection window, retained with a TTL | Live logon session enumeration or Logon/Logoff events in [[windows-auditing]] |
| Does this GPO apply to this host? | `GPLink` plus `Contains` for linkage and scope | RSoP Results in [[gp-results]], evaluated by [[gp-processing]] |
| Are these certificate enrollment rights real? | AD CS edges from LDAP plus optional registry inputs | CA registry security descriptor, which is authoritative over the AD copy |
| Is this path usable? | Shortest traversable path over modeled edges | Host controls, network reachability, policy conditions — external to the graph |

`GPLink` documentation describes scope: a GPO linked to a site, domain or OU applies its settings to objects in the linked container, with an `Enforced` property [SpecterOps: GPLink edge](https://bloodhound.specterops.io/resources/edges/gp-link.md). It does not report the Resultant Set of Policy. [[gpos-and-effective-configuration]] and [[rsop]] cover evaluation of GPO configuration into effective settings. The boundary is described further in [[gpo-related-data]].

## Temporal mismatch

A graph record carries `Last Collected by BloodHound` and `Last Seen by BloodHound`. Enterprise reconciliation uses those values on subsequent collections, but deliberately applies a time-to-live to `HasSession` because sessions represent behavior rather than an exact moment [SpecterOps: Data Reconciliation and Retention](https://bloodhound.specterops.io/collect-data/enterprise-collection/data-retention.md). Absence in one collection does not prove deletion. A session edge may therefore remain after the logon ends, or be absent although a later logon occurred between collection passes [SpecterOps: HasSession edge](https://bloodhound.specterops.io/resources/edges/has-session.md). BloodHound explicitly says a session does not guarantee credential material is present, only possible. Live session state is a separate observation; [[logon-sessions]] describes what a logon session actually is.

## Configuration-source mismatch

Some effective configuration lives outside the directory. The CA registry security descriptor holds effective CA permissions, and changes replicate to the AD copy but not the reverse [SpecterOps: SharpHound Data Collection and Permissions](https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md). If registry data was not collected, certain enrollment restrictions are assumed absent. A graph built only from LDAP therefore reflects the non-authoritative copy. Similarly, User Rights Assignments come from LSA on each host and require Administrator rights to enumerate [SpecterOps: SharpHound Data Collection and Permissions](https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md); they are not stored in AD. [[user-rights]] is the canonical home for those rights.

## Calculation mismatch

Post-processing calculates relationships that have no single source record. `DCSync` is assembled from the non-traversable `GetChanges` and `GetChangesAll` edges [SpecterOps: Traversable and Non-Traversable Edge Types](https://bloodhound.specterops.io/resources/edges/traversable-edges.md), and `CanRDP` combines local group membership with a user right; its documentation explicitly says it does not guarantee privileged execution [SpecterOps: CanRDP edge](https://bloodhound.specterops.io/resources/edges/can-rdp.md). Such calculations are valid within the model but must not be reported as direct Windows configuration. Their presence also depends on collector and engine versions; see [[data-limitations]]. Backend differences between Neo4j 4.4, the optional PostgreSQL graph driver in Community Edition and PostgreSQL 18 in on-premises Enterprise affect storage and query performance, not AD semantics [SpecterOps: BloodHound CE Custom Installation](https://bloodhound.specterops.io/get-started/custom-installation.md); [SpecterOps: On-premises BloodHound Enterprise Architecture](https://bloodhound.specterops.io/on-premises/architecture.md).

## Reconciliation procedure

For any graph result that matters: record collection time and methods; identify the provenance class in [[graph-relationships]]; determine which source system owns the underlying datum; query that system with the appropriate tool; then compare the observed result with the modeled claim. Configuration drift between the two is expected and is described in [[configuration-drift]]. Verification tooling is catalogued in [[evidence-source-map]]. [[defensive-use]] applies this workflow to prioritization.

## Relationships with other components

[[effective-state]] is the canonical home for the evaluated-outcome concept; [[data-interpretation]] explains provenance labels; [[what-bh-does-not-represent]] lists what is outside the graph entirely.

## Defensive relevance

Never present a graph edge as proof of current effective access without a corresponding check in the owning system. This is a matter of evidence quality, not of distrusting either source.

## Limitations — What this page does not tell you

This page does not provide commands, exploit conditions or a complete mapping of every edge to an evaluation rule. It does not assert that any tool is universally authoritative: each reveals a particular layer, and [[bh-vs-admin-tools]] compares them. It also cannot tell you the current state of your environment without a fresh collection and verification.

## Related concepts

[[bh-vs-effective-state]], [[what-bh-does-not-represent]], [[data-limitations]], [[source-vs-result]], [[evidence-source-map]], [[effective-state]], [[effective-permissions]], [[permission-evaluation]], [[rsop]], [[defensive-use]], [[bh-vs-admin-tools]]
