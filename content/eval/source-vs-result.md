---
title: "Source versus Result"
section: eval
slug: source-vs-result
aliases: ["Data Source vs Calculated Result", "Raw vs Derived"]
summary: "The evidence vocabulary for the whole knowledge base: source data, configured, derived, calculated, collected, observed, inferred, modeled and effective are different layers, and a tool's output belongs to one of them."
evidence: derived
related:
  - effective-state
  - configuration-sources
  - configuration-precedence
  - evidence-sources-and-reliability
  - evidence-source-map
  - what-bh-does-not-represent
  - bh-vs-effective-state
  - about
refs:
  - title: "[MS-GPOD] Group Policy Application"
    author: "Microsoft Open Specifications"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/93034e3d-b13f-440c-8fb6-8c2195c7cb53"
    section: "Pull model; discovery, SOM/GPO search; filtering; PolicyChange"
    date: "2024-10-30"
  - title: "MS-DTYP 2.5.3.2 Access Check Algorithm Pseudocode"
    author: "Microsoft Open Specifications"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/4f1bbcbb-814a-4c70-a11e-2a5b8779a6f9"
    section: "Access check evaluation; NULL versus empty DACL"
    date: "2024-10-30"
  - title: "Group Policy Modeling and Results in Windows"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results"
    section: "Modeling versus Results; local GPO caveat"
    date: "2024-04-16"
  - title: "AuditPol and Local Security Policy results may differ"
    author: "Microsoft Support"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/auditpol-local-security-policy-results-differ"
    section: "Cause and resolution"
    date: "2026-02-12"
  - title: "SharpHound Data Collection and Permissions"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md"
    section: "AD structure, local groups, URAs, sessions and registry collection"
    date: "n.d."
  - title: "Data Reconciliation and Retention"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/enterprise-collection/data-retention.md"
    section: "Last seen; TTL; absence in one collection"
    date: "n.d."
---

## Overview

Most incorrect conclusions about Active Directory come from treating one evidence layer as another. A Group Policy setting in GPMC is **configured intent**; a DACL is a **stored instruction**; an access decision is **calculated** at evaluation time; a session's token is **observed runtime state**; a graph edge is **modeled** from collected facts. This page is the vocabulary hub for those distinctions and is the companion to [[about]] and [[evidence-sources-and-reliability]]. Every question in this knowledge base should be answerable as: *which datum, in which layer, from which source, observed by which tool, with which limitation?*

## Why this exists

Interfaces rarely label their layer. `secpol.msc` displays local policy, not effective audit state, and Microsoft directs investigators to `auditpol /get /category:*` for defined settings [Microsoft Support: AuditPol and Local Security Policy results may differ](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/auditpol-local-security-policy-results-differ). Group Policy Modeling simulates a result on a domain controller while Group Policy Results reads data from the target, and Modeling does not evaluate local GPOs [Microsoft Learn: Group Policy Modeling and Results in Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results). A BloodHound edge may be assembled from several collected facts after ingestion. Without a shared vocabulary, these outputs get compared as if they were the same kind of statement.

## The evidence vocabulary

| Label | Definition | Typical example | What it does not establish |
|---|---|---|---|
| **Source data** | The original datum as stored by its owning component, before evaluation or calculation | `nTSecurityDescriptor` on an object; `gPLink` on an OU; a registry value | What any principal can do with it |
| **Configured** | An explicit authored setting that expresses intent, still in its store | A GPO setting in [[gpo-storage|GPC/GPT]]; an explicit ACE; a security template value | That the setting reached a host or won a conflict |
| **Derived** | A value produced from source data by a documented transformation that is not itself a security decision | SDDL rendering of a descriptor; "Last Logon (Replicated)" interpretation; a computed membership expansion | A runtime authorization decision |
| **Calculated** | A result computed by an evaluation algorithm from inputs | [[effective-permissions|Effective access]] from token plus descriptor; [[rsop|RSoP]] precedence result | That the inputs were current or that the decision persists |
| **Collected** | Data gathered from a system at a point in time by a tool | SharpHound JSON from LDAP, remote SAM, LSA or WMI/registry queries [SpecterOps: SharpHound Data Collection and Permissions](https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md) | That the condition still holds after collection |
| **Observed** | Evidence from a real system or session at a point in time | `whoami /all`, `auditpol /get`, event 4624, Group Policy Results | All sessions, all hosts, or the configuration that produced it |
| **Inferred** | A conclusion suggested by data but not directly asserted by a source | Local group membership inferred from GPO links by `GPOLocalGroup`; "patterns of behavior" from session observations | Direct observation of the target host or current session |
| **Modeled** | A representation created by a tool's data model, possibly by post-processing | A BloodHound `GPLink` or composite `DCSync` edge | A live configuration evaluation or proof of exploitability |
| **Effective** | What is actually in force on a system after sources, precedence, evaluation and time have acted | A registry value enforced on a host; an allow decision for one token and one object | Any other host, principal or moment |

The labels are not ranks of trust. A **collected** descriptor can be more authoritative for a stored fact than a **modeled** edge is for a relationship, while an **observed** token is authoritative only for the session it came from. Reliability belongs to a claim plus its evidence chain, not to a tool in isolation; [[evidence-source-map]] and [[evidence-sources-and-reliability]] develop the method.

## The seven-layer model

The site uses a seven-layer model to keep storage, transport, selection, enforcement, evaluation, result and evidence distinct. Each arrow changes the evidence type; none of the later layers is a mere copy of the first.

![Boundary between stored configuration, evaluation, effective state and tool evidence](assets/img/evidence-boundary.svg)

**Image source:** Original illustration produced for this knowledge base; see the cited Microsoft Learn sources on this page for the underlying model.

**Figure: Seven layers from storage to tool view.**

A datum's meaning changes at each step.

```mermaid
flowchart LR
  L1["L1 Storage source NTDS.dit SYSVOL registry SAM"] --> L2["L2 Transport AD and SYSVOL replication LDAP"]
  L2 --> L3["L3 Scope selection links filters group scope"]
  L3 --> L4["L4 Application CSEs LSA SAM SCM ACL enforcement"]
  L4 --> L5["L5 Evaluation access check LSDOU precedence"]
  L5 --> L6["L6 Effective or observed result"]
  L6 --> L7["L7 Evidence tool view console report graph"]
```

**Sources:** [MS-GPOD Group Policy Application](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/93034e3d-b13f-440c-8fb6-8c2195c7cb53), [MS-DTYP Access Check Algorithm](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/4f1bbcbb-814a-4c70-a11e-2a5b8779a6f9), [Group Policy Modeling and Results in Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results).

Layer 1 holds the datum: [[directory-data-storage|NTDS.dit]] and LDAP attributes, [[sysvol|SYSVOL]] GPT files, the registry, local SAM and file-system security descriptors. Layer 2 moves it by AD replication, DFSR/FRS or LDAP query; replication latency alone can make two observations of the "same" configured value disagree. Layer 3 selects targets through GPO links, security and WMI filters, and group scope. Layer 4 applies configuration through client-side extensions and enforces it through LSA, SAM, the SCM and resource managers [Microsoft Open Specifications: MS-GPOD Group Policy Application](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/93034e3d-b13f-440c-8fb6-8c2195c7cb53). Layer 5 computes a decision — the access check walks ACEs in order against a token and stops on deny or full satisfaction [Microsoft Open Specifications: MS-DTYP Access Check Algorithm](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/4f1bbcbb-814a-4c70-a11e-2a5b8779a6f9); GPO processing resolves [[configuration-precedence|precedence]]. Layer 6 is the [[effective-state|effective or observed result]] on one system. Layer 7 is a tool's partial view: a console, a report or a graph.

## Worked traces

**A permission question.** [[where-permissions-exist|Stored]] ACEs in `nTSecurityDescriptor` are configured instructions. The token is collected at logon from directory and local SIDs, and is **observed** by `whoami /groups`. The [[permission-evaluation|access check]] **calculates** an allow or deny for a requested right. ADUC's Effective Permissions view reports that calculation for one selected principal; it is not a live token and a remote evaluation context can omit resource-domain groups. A BloodHound ACL edge is a **modeled** view of stored descriptors, not a simulation of that decision; see [[acl-collection]] and [[what-bh-does-not-represent]].

**A policy question.** [[where-gpo-configuration-exists|GPMC]] shows configured GPO settings split between GPC and GPT. After discovery, filtering, [[lsdou|LSDOU]] and link order, a CSE applies values to the registry or a local database. Group Policy Results **observes** what applied on that host; Modeling **simulates** what would apply and omits local GPOs [Microsoft Learn: Group Policy Modeling and Results](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results). Security settings may tattoo, so the observed value can outlive the configured one [Microsoft Learn: Security policy settings](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings).

**A visibility question.** SharpHound data is **collected** at a point in time; composite edges are **modeled** and session edges are behavioral aggregations. Reconciliation and TTL rules mean that a missing object or edge in one collection does not prove it no longer exists [SpecterOps: Data Reconciliation and Retention](https://bloodhound.specterops.io/collect-data/enterprise-collection/data-retention.md). A graph is therefore a point-in-time model of collected data, **not** a live Windows configuration evaluator or an authoritative source of effective permissions. [[bh-architecture]], [[data-limitations]] and [[bh-vs-effective-state]] cover that boundary.

## Defensive relevance

For each finding, record the question, the datum, the binding target (which domain controller or host), retrieval time, privilege context, prerequisites checked and the evidence label. A discrepancy between layers is itself diagnostic: configured ≠ replicated points toward replication or scope; replicated ≠ effective toward filtering, precedence or timing; effective ≠ observed toward refresh latency, tokens or cached credentials. [[configuration-verification]], [[effective-state-verification]] and [[evidence-and-verification]] apply this discipline.

## Limitations — What this page does not tell you

This page defines a vocabulary and a model; it does not determine the state of any environment, assign a universal trust ranking to tools, enumerate all collector methods, or specify per-CSE merge rules. It does not cover MDM/CSP or Entra ID evidence, nor does it replace the canonical mechanism pages for access control and Group Policy. "Effective" here always means effective on a specified system for a specified principal at a specified time. Methodological choices such as cross-tool corroboration are recommendations derived from documentation, not a single product feature.

## Related concepts

[[about]], [[evidence-sources-and-reliability]], [[evidence-source-map]], [[what-bh-does-not-represent]], [[bh-vs-effective-state]], [[effective-state]], [[configuration-sources]], [[configuration-precedence]], [[configuration-conflicts]], [[effective-permissions]], [[rsop]], [[data-interpretation]], [[graph-modeling]], [[default-vs-customized]]
