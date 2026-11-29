---
title: "ACL Collection"
section: bh
slug: acl-collection
aliases: ["BloodHound ACL Collection", "Security Descriptor Collection"]
summary: "How stored security descriptors are collected from AD and converted into modeled privilege edges, and why stored SD is not simulated token evaluation."
evidence: collected
related:
  - ad-acls
  - security-descriptors
  - permission-evaluation
  - effective-permissions
  - graph-modeling
  - data-limitations
  - bh-vs-effective-state
  - what-bh-does-not-represent
refs:
  - title: "SharpHound Data Collection and Permissions"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md"
    section: "AD Structure; ACL collection; OWNER RIGHTS"
    date: "n.d."
  - title: "CommonProperties.cs (SharpHoundCommon)"
    author: "SpecterOps"
    url: "https://raw.githubusercontent.com/SpecterOps/SharpHoundCommon/68a68c6eab5375b46f975274b16ff1acdc35dc48/src/CommonLib/LdapQueries/CommonProperties.cs"
    section: "Pinned LDAP property sets"
    date: "n.d."
  - title: "Documentation index / edge and node inventory"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/_llms/blood-hound.txt"
    section: "ACL edge inventory; OwnsRaw; WriteOwnerRaw; ProtectAdminGroups"
    date: "n.d."
  - title: "Traversable and Non-Traversable Edge Types"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/edges/traversable-edges.md"
    section: "Post-processing; DCSync composite; pathfinding"
    date: "n.d."
  - title: "About BloodHound Edges"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/edges/overview.md"
    section: "Edge direction; properties; abuse info"
    date: "n.d."
  - title: "Release Notes v8.0.0"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/release-notes/v8-0-0.md"
    section: "Inherited-ACE root/path display; SharpHound v2.5.4+"
    date: "2025-07-29"
  - title: "BloodHound Glossary"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/glossary/overview.md"
    section: "Post-Processing; Composite Edge; Attack Path"
    date: "n.d."
  - title: "BloodHound 2.0"
    author: "Rohan Vazarkar / SpecterOps"
    url: "https://specterops.io/blog/2018/08/07/bloodhound-2-0/"
    section: "Legacy ACE filtering; DCSync edge removal"
    date: "2018-08-07"
---

## Overview

ACL collection reads the stored security descriptors of AD DS objects and turns them into a large family of modeled privilege edges. It is the BloodHound counterpart of [[ad-acls]], not of [[permission-evaluation]]. [[security-descriptors]] defines the stored structure; [[effective-permissions]] defines the result of evaluating it.

**Evidence layer:** the input is **collected** descriptor data; the edges are **derived**, **post-processed** and **modeled**. A BloodHound graph is a point-in-time model of collected data — not a live Windows configuration evaluator and not an authoritative source of effective permissions. A stored security descriptor is **not** a simulated token evaluation. See [[what-bh-does-not-represent]], [[data-limitations]] and [[bh-vs-effective-state]].

## Why this exists

An [[ace]] names a trustee SID, an access mask and flags. Alone it says nothing about whether a principal can act: the answer also depends on token composition, deny ACEs, object-type GUIDs, inheritance and ownership. Graph analysis nevertheless needs a stable abstraction of "who can control what", and the ACL family of edges supplies it. The abstraction is useful for finding structural exposure, but it must never be read as the output of an [[permission-evaluation|access check]].

## Source and storage

The collector reads `nTSecurityDescriptor` from users, groups, computers, GPOs, OUs, containers, sites and domain objects through signed LDAP; `ACL`, `Default`, `DCOnly` and `All` methods include it [SpecterOps: Data Collection and Permissions](https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md); [SpecterOps: CommonProperties.cs](https://raw.githubusercontent.com/SpecterOps/SharpHoundCommon/68a68c6eab5375b46f975274b16ff1acdc35dc48/src/CommonLib/LdapQueries/CommonProperties.cs). What is captured is the stored DACL/SACL/owner together with ACE flags and trustee SIDs, including inheritance-related metadata. Descriptors in non-LDAP locations — notably the CA registry, where the effective CA security descriptor lives — are a separate collection path described in [[computer-collection]]; the AD copy is not authoritative in that case.

## Provenance analysis (nine points)

| Aspect | Assessment |
|---|---|
| Source | `nTSecurityDescriptor` on AD objects, read via LDAP; CA-registry descriptors are a separate source. |
| Type | DACL/SACL/owner, ACE flags, trustee SIDs, inheritance metadata. |
| Mechanism | `ACL` collection method; signed LDAP queries by a domain user or delegated reader. |
| Representation | The *stored* descriptor at collection time, not a simulated token evaluation under every condition. |
| Modeling | Abusable-rights edges (e.g. `GenericAll`, `WriteDacl`, `ForceChangePassword`, `AddMember`, `GetChanges`, `WriteGPLink`), several post-processed. |
| Can conclude | Which principals can per the collected ACL control specific objects, and — in sufficiently new versions — where inherited ACEs originate. |
| Cannot conclude | That an ACE is effective for every session, that `WriteDacl` implies control without OWNER RIGHTS restrictions, or that an edge is exploitable without external preconditions. |
| Blind spots | Out-of-scope objects, non-LDAP descriptors, ACEs filtered during collection, and inherited-ACE lineage on older versions. |
| Provenance | **Collected directly** -> **post-processed/calculated** into edges; a subset depends on another source (CA registry). |

*Sources for table points: [SpecterOps: Data Collection and Permissions](https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md); [SpecterOps: Edge Inventory](https://bloodhound.specterops.io/_llms/blood-hound.txt); [SpecterOps: Traversable and Non-Traversable Edge Types](https://bloodhound.specterops.io/resources/edges/traversable-edges.md); [SpecterOps: Release Notes v8.0.0](https://bloodhound.specterops.io/resources/release-notes/v8-0-0.md).*

## From descriptors to edges

The stored descriptor is first mapped to raw edges whose names reflect the underlying right — `GetChanges`, `GetChangesAll`, `OwnsRaw`, `WriteOwnerRaw`. Post-processing then models structural facts that are inherent to the system but not directly collected [SpecterOps: Glossary](https://bloodhound.specterops.io/resources/glossary/overview.md). Two non-traversable edges, `GetChanges` and `GetChangesAll`, become the traversable composite `DCSync` [SpecterOps: Traversable and Non-Traversable Edge Types](https://bloodhound.specterops.io/resources/edges/traversable-edges.md). `OwnsRaw` is refined into `Owns` or `OwnsLimitedRights`, and `WriteOwnerRaw` into `WriteOwner` or `WriteOwnerLimitedRights`, reflecting OWNER RIGHTS handling; `ProtectAdminGroups` models AdminSDHolder protection [SpecterOps: Edge Inventory](https://bloodhound.specterops.io/_llms/blood-hound.txt). Inherited-ACE root and path display requires SharpHound v2.5.4 or newer with a compatible engine [SpecterOps: Release Notes v8.0.0](https://bloodhound.specterops.io/resources/release-notes/v8-0-0.md). Edge direction follows the direction of privilege [SpecterOps: About Edges](https://bloodhound.specterops.io/resources/edges/overview.md).

**Figure: Stored descriptor versus evaluation boundary.**
```mermaid
flowchart LR
  SD["nTSecurityDescriptor on AD object"] --> C["ACL collection via LDAP"]
  C --> J["Collected ACEs and trustee SIDs"]
  J --> R["Raw edges: GetChanges, GetChangesAll, OwnsRaw"]
  R --> P["Post-processing rules"]
  P --> T["Traversable edges: DCSync, Owns"]
  T --> G["BloodHound graph"]
  K["Token and requested access mask"] --> PE["Access check outside the graph"]
  PE -. "not evaluated by collector" .-> G
```

Solid arrows are data flow within the collector and graph pipeline; the dashed arrow is a boundary, not a data flow. The access check consumes a [[security-tokens|token]] and a requested access mask and produces a decision; ACL collection consumes only the stored descriptor. **Sources:** [SpecterOps: Data Collection and Permissions](https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md); [SpecterOps: Traversable and Non-Traversable Edge Types](https://bloodhound.specterops.io/resources/edges/traversable-edges.md); [SpecterOps: Edge Inventory](https://bloodhound.specterops.io/_llms/blood-hound.txt); [SpecterOps: About Edges](https://bloodhound.specterops.io/resources/edges/overview.md).

## Concrete example

An ACE collected on an OU grants a group a write right on a child object's property. The graph can show a modeled edge from that group to the object. It does not tell you whether a particular member's current token contains the group SID as enabled, whether a deny ACE applies, or whether the property write is meaningful for the task at hand. Those are [[permission-evaluation]] and [[effective-permissions]] questions. Legacy 2.0 documentation notes that collection filtered ACEs without `AccessAllowed` and `InheritOnly` ACEs, so older datasets may omit material [SpecterOps: BloodHound 2.0](https://specterops.io/blog/2018/08/07/bloodhound-2-0/).

## Common misconceptions

- "A `GenericAll` edge is effective access." It is a modeled relationship derived from a stored ACE; effective access is calculated by the access check.
- "WriteDacl always means full control." OWNER RIGHTS restrictions are explicitly modeled as limited-rights variants.
- "Non-traversable edges are errors." They are real collected data excluded from pathfinding by design.

## Defensive and administrative relevance

Use ACL edges to locate broad delegated rights and then verify the underlying descriptor with [[adsi-edit]] or [[acl-auditing]]. [[ownership]] and [[inheritance]] explain why an inherited ACE may not appear where an analyst expects it. Treat version-dependent tracking as a reason to check the collector version before concluding that an inherited ACE is absent.

## Limitations — What this page does not tell you

This page does not tell you the effective permissions of any principal. Stored SD is not simulated token evaluation: the collector does not evaluate group expansion in a live token, deny ACEs, integrity levels, privileges, OWNER RIGHTS conditions or runtime policy. It does not establish exploitability, current configuration, or completeness of ACE capture in older versions. A BloodHound graph is a point-in-time model of collected data — not a live Windows configuration evaluator and not an authoritative source of effective permissions. See [[what-bh-does-not-represent]], [[data-limitations]] and [[bh-vs-effective-state]].

## Related concepts

- [[permission-evaluation]] — the actual access-check algorithm.
- [[effective-permissions]] — how effective access is determined.
- [[graph-modeling]] — how collected descriptors become edges.
- [[ad-acls]] — where the stored descriptors live.
