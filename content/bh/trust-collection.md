---
title: "Trust Collection"
section: bh
slug: trust-collection
aliases: ["BloodHound Trust Collection", "Trust Object Collection"]
summary: "How AD trust objects are collected and modeled as trust edges, and why a directory trust record does not prove usable cross-domain access."
evidence: collected
related:
  - trust-relationships
  - domain-trusts
  - trust-direction
  - sid-filtering-and-trust-hardening
  - collection-scope
  - data-limitations
  - bh-vs-effective-state
  - what-bh-does-not-represent
refs:
  - title: "SharpHound Data Collection and Permissions"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md"
    section: "Trusts; LDAP attributes"
    date: "n.d."
  - title: "SharpHound Enterprise Cross-Trust Collection"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/enterprise-collection/cross-trust.md"
    section: "Default scope; multi-domain; selective auth; external trusts; failure conditions"
    date: "n.d."
  - title: "CommonProperties.cs (SharpHoundCommon)"
    author: "SpecterOps"
    url: "https://raw.githubusercontent.com/SpecterOps/SharpHoundCommon/68a68c6eab5375b46f975274b16ff1acdc35dc48/src/CommonLib/LdapQueries/CommonProperties.cs"
    section: "Pinned trust attributes"
    date: "n.d."
  - title: "Documentation index / edge and node inventory"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/_llms/blood-hound.txt"
    section: "Trust edge inventory: SameForestTrust, CrossForestTrust, SpoofSIDHistory"
    date: "n.d."
  - title: "SharpHound Community Edition Flags"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/ce-collection/sharphound-flags.md"
    section: "Trusts collection method"
    date: "n.d."
---

## Overview

Trust collection reads AD trust objects through [[ldap-collection]] and models their direction, type and attributes as edges between domains or forests. It is the graph view of [[trust-relationships]], [[domain-trusts]] and [[forest-trusts]].

**Evidence layer:** trust attributes are **collected**; trust-abuse edges are **calculated/post-processed**. A BloodHound graph is a point-in-time model of collected data — not a live Windows configuration evaluator and not an authoritative source of effective permissions. See [[what-bh-does-not-represent]], [[data-limitations]] and [[bh-vs-effective-state]].

## Where the data lives and how it is read

The source is trust objects on domain controllers, queried by LDAP; the `Trusts` method is included in `Default`, `DCOnly` and `All` [SpecterOps: Data Collection and Permissions](https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md); [SpecterOps: SharpHound CE Flags](https://bloodhound.specterops.io/collect-data/ce-collection/sharphound-flags.md). The pinned property sets include `trustAttributes`, `securityIdentifier`, `trustDirection`, `trustType` and `canonicalName` [SpecterOps: CommonProperties.cs](https://raw.githubusercontent.com/SpecterOps/SharpHoundCommon/68a68c6eab5375b46f975274b16ff1acdc35dc48/src/CommonLib/LdapQueries/CommonProperties.cs). Trust keys and TGT-delegation-related configuration are also modeled where applicable [SpecterOps: Edge Inventory](https://bloodhound.specterops.io/_llms/blood-hound.txt).

## Provenance analysis (nine points)

| Aspect | Assessment |
|---|---|
| Source | AD trust objects via LDAP to a domain controller. |
| Type | Trust attributes, SID, direction, type, canonical name, and related keys. |
| Mechanism | `Trusts` method within `Default`, `DCOnly` and `All`. |
| Representation | Trust topology as recorded in AD at collection time, bounded by collection scope. |
| Modeling | `SameForestTrust`, `CrossForestTrust`, `SpoofSIDHistory`, `AbuseTGTDelegation`, `HasTrustKeys`. |
| Can conclude | Trust direction and type, SID-filtering weakness indicators, and where cross-trust collection is needed. |
| Cannot conclude | End-to-end usability given network restrictions, Kerberos encryption types, silos, IPSec or selective authentication. |
| Blind spots | Domains outside scope, unenabled transitive trusts, external trusts needing special auth, one-way directions. |
| Provenance | **Collected directly** (LDAP attributes); abuse edges are **calculated/post-processed**. |

*Sources for table points: [SpecterOps: Data Collection and Permissions](https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md); [SpecterOps: CommonProperties.cs](https://raw.githubusercontent.com/SpecterOps/SharpHoundCommon/68a68c6eab5375b46f975274b16ff1acdc35dc48/src/CommonLib/LdapQueries/CommonProperties.cs); [SpecterOps: Cross-Trust Collection](https://bloodhound.specterops.io/collect-data/enterprise-collection/cross-trust.md); [SpecterOps: Edge Inventory](https://bloodhound.specterops.io/_llms/blood-hound.txt).*

## Scope is not automatic

By default the collector collects only from the domain of its service account; multi-domain or all-trusting-domain scope must be configured explicitly [SpecterOps: Cross-Trust Collection](https://bloodhound.specterops.io/collect-data/enterprise-collection/cross-trust.md). Selective authentication requires explicit read permissions, and external trusts require a forest search order or disabling `ForceLDAPKerberosAuth` for NTLM fallback [SpecterOps: Cross-Trust Collection](https://bloodhound.specterops.io/collect-data/enterprise-collection/cross-trust.md). [[collection-scope]] covers the general selection mechanics; [[sid-filtering-and-trust-hardening]] covers the hardening meaning of the attributes that the graph only surfaces.

Direction is a further boundary. A one-way trust is recorded with its direction, and that direction determines which side can enumerate the other; transitive trust paths are a separate question. The graph stores the attribute, not evidence of a successful cross-domain query [SpecterOps: CommonProperties.cs](https://raw.githubusercontent.com/SpecterOps/SharpHoundCommon/68a68c6eab5375b46f975274b16ff1acdc35dc48/src/CommonLib/LdapQueries/CommonProperties.cs); [SpecterOps: Cross-Trust Collection](https://bloodhound.specterops.io/collect-data/enterprise-collection/cross-trust.md).

## Limitations — What this page does not tell you

This page does not tell you whether a trust is usable for authentication in practice, whether all trusting domains were collected, or what the effective authorization across a trust is. Network access, encryption-type mismatches, authentication policy silos and IPSec are outside the graph. A BloodHound graph is a point-in-time model of collected data — not a live Windows configuration evaluator and not an authoritative source of effective permissions. See [[what-bh-does-not-represent]], [[data-limitations]] and [[bh-vs-effective-state]].

## Related concepts

- [[trust-direction]] — the direction recorded in the collected attribute.
- [[collection-scope]] — how domains enter or leave the dataset.
- [[graph-relationships]] — how trust facts become edges.
