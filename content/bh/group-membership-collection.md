---
title: "Group Membership Collection"
section: bh
slug: group-membership-collection
aliases: ["Membership Collection", "MemberOf Collection"]
summary: "How directory group membership is collected and modeled as MemberOf edges, and why directory membership is not the same as token membership."
evidence: collected
related:
  - groups
  - group-scope-and-membership
  - group-membership-resolution
  - security-tokens
  - ldap-collection
  - data-limitations
  - bh-vs-effective-state
  - what-bh-does-not-represent
refs:
  - title: "SharpHound Data Collection and Permissions"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md"
    section: "Security group membership; member attribute"
    date: "n.d."
  - title: "CommonProperties.cs (SharpHoundCommon)"
    author: "SpecterOps"
    url: "https://raw.githubusercontent.com/SpecterOps/SharpHoundCommon/68a68c6eab5375b46f975274b16ff1acdc35dc48/src/CommonLib/LdapQueries/CommonProperties.cs"
    section: "Pinned membership attributes"
    date: "n.d."
  - title: "About BloodHound Edges"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/edges/overview.md"
    section: "Edge direction; MemberOf semantics"
    date: "n.d."
  - title: "BloodHound Glossary"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/glossary/overview.md"
    section: "Zone; expansion; composite edge"
    date: "n.d."
  - title: "Documentation index / edge and node inventory"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/_llms/blood-hound.txt"
    section: "MemberOf and HasSIDHistory edge inventory"
    date: "n.d."
  - title: "SharpHound Community Edition Flags"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/ce-collection/sharphound-flags.md"
    section: "Group collection method"
    date: "n.d."
---

## Overview

Group membership collection reads the `member` attribute of AD DS group objects through [[ldap-collection]] and models the result as `MemberOf` edges. It is the graph's view of [[groups]] and [[group-scope-and-membership]], not a view of the groups in a running [[security-tokens|token]].

**Evidence layer:** membership is **collected** directory data; `MemberOf` edges are **modeled**, and zone expansion is **calculated**. A BloodHound graph is a point-in-time model of collected data — not a live Windows configuration evaluator and not an authoritative source of effective permissions. See [[what-bh-does-not-represent]], [[data-limitations]] and [[bh-vs-effective-state]].

## Where the data lives and how it is read

The source is the group object's `member` and `primaryGroupID` attributes, plus `sAMAccountName`, `distinguishedName`, canonical name and group type, on domain controllers [SpecterOps: Data Collection and Permissions](https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md); [SpecterOps: CommonProperties.cs](https://raw.githubusercontent.com/SpecterOps/SharpHoundCommon/68a68c6eab5375b46f975274b16ff1acdc35dc48/src/CommonLib/LdapQueries/CommonProperties.cs). The `Group` method is included in `Default`, `DCOnly` and `All` [SpecterOps: SharpHound CE Flags](https://bloodhound.specterops.io/collect-data/ce-collection/sharphound-flags.md). The collector enumerates membership as stored; transitive nesting is a property of the directory graph, not a per-host observation.

## Provenance analysis (nine points)

| Aspect | Assessment |
|---|---|
| Source | AD group objects and their `member` / `primaryGroupID` attributes via LDAP. |
| Type | Enumerated memberships, group type, names and distinguished names. |
| Mechanism | `Group` collection method, included in `Default`, `DCOnly` and `All`. |
| Representation | Directory-level membership as of collection, not token contents. |
| Modeling | `MemberOf` edges (member -> group); zone expansion unrolls nested membership. |
| Can conclude | Directory nesting and which principals inherit group-granted AD privileges. |
| Cannot conclude | That a user's current token contains all those groups; that membership implies local rights on a host. |
| Blind spots | Trusted-domain principals outside scope, later membership changes, restricted reads, SID-history-based membership. |
| Provenance | **Collected directly** via LDAP; zone expansion is **calculated**; SID history is modeled as a separate edge. |

*Sources for table points: [SpecterOps: Data Collection and Permissions](https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md); [SpecterOps: CommonProperties.cs](https://raw.githubusercontent.com/SpecterOps/SharpHoundCommon/68a68c6eab5375b46f975274b16ff1acdc35dc48/src/CommonLib/LdapQueries/CommonProperties.cs); [SpecterOps: About Edges](https://bloodhound.specterops.io/resources/edges/overview.md); [SpecterOps: Glossary](https://bloodhound.specterops.io/resources/glossary/overview.md); [SpecterOps: Edge Inventory](https://bloodhound.specterops.io/_llms/blood-hound.txt).*

## How it is modeled

Edge direction follows privilege: a member points to the group [SpecterOps: About Edges](https://bloodhound.specterops.io/resources/edges/overview.md). Because group nodes can be sources or targets of ACL and local-group edges, a single membership fact participates in many [[graph-relationships|graph relationships]]. Enterprise analysis expands nested membership for Privilege Zones; that expansion is a calculated view over collected edges rather than a new collection [SpecterOps: Glossary](https://bloodhound.specterops.io/resources/glossary/overview.md). Membership expressed through SID history is modeled separately as `HasSIDHistory`, not inferred from `member` [SpecterOps: Edge Inventory](https://bloodhound.specterops.io/_llms/blood-hound.txt).

## Concrete example

A user is a member of Group A, which is a member of Group B, and Group B has an ACE granting a right on an object. The graph shows two `MemberOf` edges and one ACL edge. It does not show whether the user's logon token actually contains Group B: [[group-membership-resolution]] explains that token composition happens at logon and is not re-derived from the directory at query time.

## Limitations — What this page does not tell you

This page does not tell you the contents of any live token, the effect of [[sid-filtering-and-trust-hardening]] across trusts, or whether a principal has local rights on a specific host — that requires [[sessions-and-local-groups]]. It does not capture groups outside collection scope or membership changes after collection. A BloodHound graph is a point-in-time model of collected data — not a live Windows configuration evaluator and not an authoritative source of effective permissions. See [[what-bh-does-not-represent]], [[data-limitations]] and [[bh-vs-effective-state]].

## Related concepts

- [[group-membership-resolution]] — how tokens actually expand groups.
- [[sessions-and-local-groups]] — host-local group membership.
- [[acl-collection]] — the privileges attached to groups.
