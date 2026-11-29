---
title: "GPO-Related Data"
section: bh
slug: gpo-related-data
aliases: ["BloodHound GPO Limitation", "GPO Link Collection"]
summary: "What BloodHound collects about Group Policy Objects — links, scope, status and ACLs — and why that model is not RSoP or effective configuration."
evidence: collected
related:
  - gpo-structure
  - gpo-links
  - rsop
  - gpos-and-effective-configuration
  - gp-processing
  - data-limitations
  - bh-vs-effective-state
  - what-bh-does-not-represent
refs:
  - title: "GPO (node)"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/nodes/gpo.md"
    section: "GPO Path; GPO Status; properties"
    date: "n.d."
  - title: "GPLink (edge)"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/edges/gp-link.md"
    section: "Scope semantics; Enforced; edge schema"
    date: "n.d."
  - title: "Contains (edge)"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/edges/contains.md"
    section: "Containment; linked GPOs; inheritance"
    date: "n.d."
  - title: "SharpHound Community Edition Flags"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/ce-collection/sharphound-flags.md"
    section: "Container; Site; GPOLocalGroup methods"
    date: "n.d."
  - title: "SharpHound Data Collection and Permissions"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md"
    section: "GPO and container attributes; sites"
    date: "n.d."
  - title: "CommonProperties.cs (SharpHoundCommon)"
    author: "SpecterOps"
    url: "https://raw.githubusercontent.com/SpecterOps/SharpHoundCommon/68a68c6eab5375b46f975274b16ff1acdc35dc48/src/CommonLib/LdapQueries/CommonProperties.cs"
    section: "Pinned GPO and gPLink attributes"
    date: "n.d."
  - title: "Release Notes v8.0.0"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/release-notes/v8-0-0.md"
    section: "Reverted Contains changes"
    date: "2025-07-29"
  - title: "Documentation index / edge and node inventory"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/_llms/blood-hound.txt"
    section: "GPLink, Contains, WriteGPLink and GPOLocalGroup inventory"
    date: "n.d."
  - title: "gPOptions attribute"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/adschema/a-gpoptions"
    section: "LDAP display name"
    date: "n.d."
---

## Overview

BloodHound's Group Policy Object (GPO) data is directory metadata: the GPO object, its path and status, its links, and the ACLs on those objects. It is not the settings stored in the Group Policy Template (GPT), and it is not the computed Resultant Set of Policy (RSoP). [[gpo-structure]] defines GPO storage; [[rsop]] and [[gpos-and-effective-configuration]] define the effective-result layer.

**Evidence layer:** GPO object and link attributes are **collected**; `GPLink` and `Contains` are **modeled**; `GPOLocalGroup` results are **inferred** from link data. A BloodHound graph is a point-in-time model of collected data — not a live Windows configuration evaluator and not an authoritative source of effective permissions. BloodHound models GPO **linkage and scope**, not RSoP and not effective configuration. See [[what-bh-does-not-represent]], [[data-limitations]] and [[bh-vs-effective-state]].

## Why this exists

Group Policy is often the mechanism that decides which principals become local administrators on which machines. That makes GPO links and the ability to modify them security-relevant, even without reading the settings inside the GPO. The graph therefore models the linkage and the control relationships around GPOs; it deliberately does not pretend to reproduce the processing engine in [[gp-processing]].

Storage adds a second boundary. [[gpc]] is the LDAP object whose metadata and link properties the collector reads; [[gpt]] is the SYSVOL folder holding `registry.pol`, scripts and security settings. The `gPCFileSysPath` value names that folder but is not a read of its contents [SpecterOps: GPO node](https://bloodhound.specterops.io/resources/nodes/gpo.md). A GPO node can therefore be present and linked while the graph says nothing about what a client will actually apply. [[gpo-storage]] describes the two halves, and [[gpos-and-windows-security]] describes security settings that remain outside the graph.

## Where the data lives

The collector reads AD GPO objects — `gPCFileSysPath`, `displayName`, `name`, `objectGUID`, `whenCreated`, `description` — and the `gPLink` and `gpOptions` attributes on site, domain and OU objects through [[ldap-collection]] [SpecterOps: GPO node](https://bloodhound.specterops.io/resources/nodes/gpo.md); [SpecterOps: CommonProperties.cs](https://raw.githubusercontent.com/SpecterOps/SharpHoundCommon/68a68c6eab5375b46f975274b16ff1acdc35dc48/src/CommonLib/LdapQueries/CommonProperties.cs). SharpHoundCommon uses an internal constant named `GroupPolicyOptions` whose value is the LDAP string `gpoptions`; the AD attribute itself is `gPOptions`/`gpOptions` [Microsoft Learn: gPOptions attribute](https://learn.microsoft.com/en-us/windows/win32/adschema/a-gpoptions). The `Container` method collects the OU tree and links; site-scoped links come from the configuration partition; `GPOLocalGroup` is a DC-only method [SpecterOps: SharpHound CE Flags](https://bloodhound.specterops.io/collect-data/ce-collection/sharphound-flags.md). GPO object ACLs arrive through [[acl-collection]]. The path attribute points at SYSVOL, but the files it names are not parsed by the collector in any opened source.

## Provenance analysis (nine points)

| Aspect | Assessment |
|---|---|
| Source | AD GPO objects and SOM objects (`gPLink`, `gpOptions`) via LDAP. |
| Type | Display name, GUID, path, status, creation time, link targets, `Enforced` flag, ACLs, hierarchy. |
| Mechanism | `Container`, `Site`, `GPOLocalGroup` and LDAP-oriented combined methods. |
| Representation | Linkage and scope as recorded in AD, not evaluated settings. |
| Modeling | `GPLink` (GPO -> Domain/OU/Site, traversable, with `Enforced`), `Contains`, `WriteGPLink`. |
| Can conclude | Which GPOs are linked where, which links are enforced, and which principals can modify GPOs or links. |
| Cannot conclude | That a GPO sets a specific local group, script or security setting, or its effective precedence. |
| Blind spots | SYSVOL/GPT contents, security and WMI filtering, loopback processing, precedence, disabled portions. |
| Provenance | **Collected directly** for object/link data; **modeled/post-processed** for edges; **inferred** for `GPOLocalGroup`. |

*Sources for table points: [SpecterOps: GPO node](https://bloodhound.specterops.io/resources/nodes/gpo.md); [SpecterOps: GPLink edge](https://bloodhound.specterops.io/resources/edges/gp-link.md); [SpecterOps: Contains edge](https://bloodhound.specterops.io/resources/edges/contains.md); [SpecterOps: SharpHound CE Flags](https://bloodhound.specterops.io/collect-data/ce-collection/sharphound-flags.md); [SpecterOps: Data Collection and Permissions](https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md); [SpecterOps: Edge Inventory](https://bloodhound.specterops.io/_llms/blood-hound.txt).*

## How it is modeled

A GPO node carries the collected path and status; a `GPLink` edge connects it to the domain, OU or site where it is linked, with an `Enforced` property [SpecterOps: GPLink edge](https://bloodhound.specterops.io/resources/edges/gp-link.md). `Contains` models the container hierarchy and supports both linked-GPO scope and inherited-ACE reasoning [SpecterOps: Contains edge](https://bloodhound.specterops.io/resources/edges/contains.md). ACL-derived edges such as `WriteGPLink` represent control over the link itself [SpecterOps: Edge Inventory](https://bloodhound.specterops.io/_llms/blood-hound.txt). `GPOLocalGroup` attempts GPO-to-computer correlation to infer local-group membership without contacting hosts — an inference whose provenance differs from directly sampled SAM data [SpecterOps: SharpHound CE Flags](https://bloodhound.specterops.io/collect-data/ce-collection/sharphound-flags.md); see [[sessions-and-local-groups]].

Containment modeling is version-dependent: v7.6.0 changes were reverted in v8.0 for performance reasons [SpecterOps: Release Notes v8.0.0](https://bloodhound.specterops.io/resources/release-notes/v8-0-0.md). GPO status values are stored as properties, but no opened source states that disabled portions are fully applied in analysis.

## What the model does not evaluate

No cited official source states that BloodHound parses GPT files in SYSVOL, computes [[lsdou|LSDOU]] precedence, applies [[security-filtering]] or [[wmi-filtering]], or simulates [[loopback-processing]]. Those steps belong to [[gp-processing]] and produce the [[rsop]] result reported by [[gp-results-tool]] or simulated by [[gp-modeling-tool]]. The graph's phrase "applies its settings to objects in the linked container" describes scope, not computed settings [SpecterOps: GPLink edge](https://bloodhound.specterops.io/resources/edges/gp-link.md). A GPO that appears in scope may be filtered out, overridden, or simply not yet refreshed on a client.

## Concrete example

A GPO is linked to an OU with `Enforced` set, and a principal holds a right to modify that link. The graph shows the GPO node, the `GPLink`, and a `WriteGPLink` edge. It cannot tell you which settings the GPO contains, whether its user half is disabled, or what the effective configuration of a workstation in that OU is. For that, use [[gpmc]] and [[gp-results-tool]] as described in [[gpos-and-effective-configuration]].

## Limitations — What this page does not tell you

This page does not tell you effective policy on any computer, the contents of [[gpt|GPT]] files, or which settings will win after precedence and filtering. BloodHound models GPO linkage and scope, not RSoP; it is not a live Windows configuration evaluator and not an authoritative source of effective permissions. A BloodHound graph is a point-in-time model of collected data. See [[what-bh-does-not-represent]], [[data-limitations]] and [[bh-vs-effective-state]].

## Related concepts

- [[rsop]] — the actual computed policy result.
- [[gpos-and-effective-configuration]] — configured versus effective policy.
- [[gpo-links]] — where link metadata is stored.
- [[acl-collection]] — the ACLs on GPO objects.
