---
title: "BloodHound vs Administrative Tools"
section: bh
slug: bh-vs-admin-tools
aliases: ["Tool Comparison"]
summary: "A layer-by-layer comparison of a BloodHound graph with ADUC, GPMC, ADSI Edit and RSoP, without treating any one view as universally authoritative."
evidence: modeled
related:
  - bh-vs-effective-state
  - data-limitations
  - what-bh-does-not-represent
  - aduc
  - gpmc
  - adsi-edit
  - rsop
refs:
  - title: "SharpHound Data Collection and Permissions"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md"
    section: "LDAP attribute sets; local groups; URAs; registry sources"
    date: "Current"
  - title: "GPO (node)"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/nodes/gpo.md"
    section: "GPO Path; GPO Status; properties"
    date: "Current"
  - title: "GPLink (edge)"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/edges/gp-link.md"
    section: "Linkage and scope semantics; Enforced"
    date: "Current"
  - title: "SharpHound Community Edition Flags"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/ce-collection/sharphound-flags.md"
    section: "GPOLocalGroup inference; collection methods"
    date: "Current"
---

## Overview

A BloodHound graph, Active Directory Users and Computers (ADUC), the Group Policy Management Console (GPMC), ADSI Edit and Resultant Set of Policy (RSoP) are views of different layers, not competing copies of the same truth. **Evidence layer:** the graph is **modeled** and **derived**; administrative consoles show **configured** directory or policy data, and RSoP reports **effective** or simulated results. A BloodHound graph is a point-in-time model of collected data, **not** a live Windows configuration evaluator or an authoritative source of effective permissions; see [[what-bh-does-not-represent]], [[data-limitations]] and [[bh-vs-effective-state]].

## Why this exists

Analysts often ask which tool is "correct". The answer depends on the question. A console that reads an attribute directly and a graph that models reachability over many objects can both be correct while disagreeing in appearance.

## Comparison

| View | Data accessed | What it shows | What it does not show |
|---|---|---|---|
| [[aduc]] | Directory objects via LDAP | Accounts, groups and their configured attributes and membership | Evaluated access, host-local privilege, effective policy |
| [[adsi-edit]] | Raw directory attributes including `nTSecurityDescriptor` | Stored security descriptors and attribute values | Access-check results; effective permissions for a token |
| [[gpmc]] | GPC metadata, links, scope and RSoP launch points | GPO objects, links, enforcement and filtering configuration | The full host result without an RSoP report; graph reachability |
| [[rsop]] / [[gp-results]] | Policy inputs plus observed or simulated host data | Resultant policy for a user/computer | AD privilege topology; guarantee of future application |
| BloodHound | Collector output from LDAP, host APIs and registry | Modeled nodes, directed edges and paths | Live evaluation, SYSVOL settings, current sessions, exploitability |

ADSI Edit displays raw values such as the `nTSecurityDescriptor` attribute that BloodHound reads to build ACL-derived edges [SpecterOps: SharpHound Data Collection and Permissions](https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md). The edge is a selection and modeling of ACE patterns; the raw descriptor is the configured input. Neither is an effective access result — that requires [[permission-evaluation]] and [[effective-permissions]].

## Group Policy example

A GPO node in BloodHound carries a path, status and links, and a `GPLink` edge expresses that the GPO applies its settings to objects in the linked container, with an `Enforced` flag [SpecterOps: GPO node](https://bloodhound.specterops.io/resources/nodes/gpo.md); [SpecterOps: GPLink edge](https://bloodhound.specterops.io/resources/edges/gp-link.md). GPMC shows the same linkage configuration and provides the entry point to RSoP reports. RSoP answers what settings actually resulted for a user and computer; BloodHound does not compute that result. `GPOLocalGroup` is an inference from GPO links rather than an observation on hosts [SpecterOps: SharpHound CE Flags](https://bloodhound.specterops.io/collect-data/ce-collection/sharphound-flags.md), and [[gpo-related-data]] describes the boundary in detail.

## Neither side is universally authoritative

Administrative tools have their own limits. A console shows the directory value at query time, not what a cached token contains; RSoP Results is an observation at report time, and Modeling is a simulation, not an outcome. Registry-authoritative settings such as the CA security descriptor can differ from the AD copy [SpecterOps: SharpHound Data Collection and Permissions](https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md). The correct approach is layer matching: choose the tool whose evidence layer matches the question, then cross-check. [[evidence-source-map]] catalogues that mapping.

## Relationships with other components

[[bh-vs-effective-state]] provides the reconciliation method; [[data-limitations]] and [[what-bh-does-not-represent]] bound the graph side; [[defensive-use]] applies the comparison in practice.

## Defensive relevance

When reporting, name both the source view and its layer. "Graph edge from collected ACL, confirmed in the stored descriptor" is a defensible statement; "tool X is authoritative" is not.

## Limitations — What this page does not tell you

This page does not provide operating instructions for any console, does not enumerate every field in each tool and gives no attack procedures. It does not assert that any listed tool is universally authoritative for all questions, nor that a graph result is invalid merely because it differs from a console view.

## Related concepts

[[bh-vs-effective-state]], [[data-limitations]], [[what-bh-does-not-represent]], [[aduc]], [[adsi-edit]], [[gpmc]], [[rsop]], [[gp-results]], [[permission-evaluation]], [[evidence-source-map]]
