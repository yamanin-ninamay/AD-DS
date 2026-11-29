---
title: "Data Limitations"
section: bh
slug: data-limitations
aliases: ["Collection Limitations"]
summary: "Where BloodHound collection can be incomplete, stale, privilege-gated or dependent on assumptions outside the directory."
evidence: collected
related:
  - what-bh-does-not-represent
  - bh-vs-effective-state
  - collection-scope
  - data-interpretation
  - defensive-use
  - gpo-related-data
refs:
  - title: "SharpHound Data Collection and Permissions"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md"
    section: "AD Structure; Local Groups; URAs; Sessions; Cert Services; CA/DC Registry"
    date: "Current"
  - title: "Least-Privileged Collection in SharpHound"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/enterprise-collection/least-privileged-collection.md"
    section: "Delegation for LDAP, SAM, registry; URA limitation"
    date: "Current"
  - title: "SharpHound Enterprise Cross-Trust Collection"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/enterprise-collection/cross-trust.md"
    section: "Default domain scope; selective authentication; failure conditions"
    date: "Current"
  - title: "Data Reconciliation and Retention"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/enterprise-collection/data-retention.md"
    section: "TTLs; HasSession reconciliation; recycle bin; last-seen"
    date: "Current"
  - title: "SharpHound Community Edition Flags"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/ce-collection/sharphound-flags.md"
    section: "GPOLocalGroup; Session loop; port and stealth options"
    date: "Current"
  - title: "Release Notes v8.0.0"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/release-notes/v8-0-0.md"
    section: "Inherited-ACE lineage; RODC detection; reverted Contains changes"
    date: "2025-07-29"
  - title: "Traversable and Non-Traversable Edge Types"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/edges/traversable-edges.md"
    section: "Traversability; post-processing; DCSync composite"
    date: "Current"
  - title: "BloodHound CE Custom Installation"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/get-started/custom-installation.md"
    section: "Change backend database; graph_driver: pg; Neo4j 4.4"
    date: "Current"
  - title: "Computer (node)"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/nodes/computer.md"
    section: "Node properties; lastLogon versus replicated logon; LAPS; AdminSDHolder; azvmid"
    date: "Current"
  - title: "HasSession (edge)"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/edges/has-session.md"
    section: "Session caveats; short-lived sessions; edge schema"
    date: "Current"
  - title: "BloodHound 2.0"
    author: "Rohan Vazarkar / SpecterOps"
    url: "https://specterops.io/blog/2018/08/07/bloodhound-2-0/"
    section: "JSON/ZIP change; DCSync removal; manual node/edge editing"
    date: "2018-08-07"
---

## Overview

Data limitations are properties of the collection and modeling pipeline, not merely user error. **Evidence layer:** this page evaluates the reliability of **collected**, **inferred** and **modeled** inputs. A BloodHound graph is a point-in-time model of collected data, **not** a live Windows configuration evaluator or an authoritative source of effective permissions. The boundary of what is not represented at all is set out in [[what-bh-does-not-represent]]; the method for reconciling a graph with actual state is in [[bh-vs-effective-state]].

## Why this exists

Every graph is a function of what was queried, from where, with which account and at what time. Two collections of the same environment can yield different graphs without any configuration change. Understanding the inputs prevents an analyst from interpreting an empty result as a negative finding.

## Scope limitations

By default, SharpHound Enterprise collects only from the domain to which its service account belongs. Multi-domain and all-trusting-domain scope must be configured explicitly; selective authentication requires explicit read permissions, and external trusts may require forest search order or an NTLM fallback [SpecterOps: SharpHound Enterprise Cross-Trust Collection](https://bloodhound.specterops.io/collect-data/enterprise-collection/cross-trust.md). Even when a trust exists, end-to-end usability can be blocked by Kerberos encryption-type mismatches, authentication policy silos, IPSec, network access restrictions or selective authentication — conditions the graph does not evaluate. Directory objects in an unscoped domain, dMSA objects with restricted reads and deleted objects outside accessible containers are invisible.

Attributes not in the pinned LDAP property sets are missing unless additional property collection is requested [SpecterOps: SharpHound Data Collection and Permissions](https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md). Values such as `lastLogon` are not authoritative across all domain controllers; the replicated `lastLogonTimestamp` updates only under an approximately 14-day threshold [SpecterOps: Computer node](https://bloodhound.specterops.io/resources/nodes/computer.md).

## Privilege and reachability limitations

Different data categories require different privileges. Authenticated Users can read most directory data and, where AD CS is installed, CA registry values. Remote SAM enumeration of local groups and session APIs generally require local Administrator rights (or Print Operators on Windows Server for session enumeration), and User Rights Assignment collection through `LsaOpenPolicy` is limited to local Administrators with no known least-privilege workaround [SpecterOps: SharpHound Data Collection and Permissions](https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md); [SpecterOps: Least-Privileged Collection in SharpHound](https://bloodhound.specterops.io/collect-data/enterprise-collection/least-privileged-collection.md). Hosts that are offline, excluded, unreachable on port 445 or skipped by stealth options contribute no host-derived edges. A DCOnly collection never contacts member systems, so its local privilege surface is structurally incomplete.

## Four dependency classes worth isolating

| Limitation | What the graph shows | What actually governs the truth |
|---|---|---|
| AD CS registry-authoritative security descriptor | Enrollment and CA-management edges derived partly from AD objects | The CA registry SD is authoritative; it replicates to the AD copy, not the reverse. Without registry collection, some restrictions are assumed absent [SpecterOps: SharpHound Data Collection and Permissions](https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md) |
| `GPOLocalGroup` inference | Local group members suggested from GPO linkage without contacting hosts | Actual membership on each host; policy processing, filtering, loopback and prior applied settings. This is inference, not observation [SpecterOps: SharpHound CE Flags](https://bloodhound.specterops.io/collect-data/ce-collection/sharphound-flags.md) |
| Session TTL and short-lived sessions | `HasSession` edges with "Last Seen" metadata | Enterprise treats these edges as behavior patterns and applies a TTL rather than removing them on the next collection; a session does not guarantee credentials are present [SpecterOps: Data Reconciliation and Retention](https://bloodhound.specterops.io/collect-data/enterprise-collection/data-retention.md); [SpecterOps: HasSession edge](https://bloodhound.specterops.io/resources/edges/has-session.md) |
| Post-processed and composite edges | `DCSync`, `CanRDP`, `ADCSESC*` and refined ownership edges | The underlying collected facts and the version-specific post-processing rules; an edge can disappear if an input was not collected [SpecterOps: Traversable and Non-Traversable Edge Types](https://bloodhound.specterops.io/resources/edges/traversable-edges.md) |

The AD CS case is the sharpest example of a stored-versus-effective mismatch. The AD copy of a CA security descriptor is not authoritative; the registry copy is, and changes flow from registry to AD only [SpecterOps: SharpHound Data Collection and Permissions](https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md). A graph built solely from LDAP can therefore overstate or understate enrollment permissions relative to the CA's effective configuration.

## Temporal limitations

Collections are snapshots. Nodes carry `Last Collected by BloodHound` and `Last Seen by BloodHound`; Enterprise reconciliation removes or retains items according to time-to-live rules — approximately seven days in general and three days for `HasSession`, with a longer retention path associated with the AD recycle bin [SpecterOps: Data Reconciliation and Retention](https://bloodhound.specterops.io/collect-data/enterprise-collection/data-retention.md). The documentation states that a lack of visibility in one collection does not mean an object or edge no longer exists. Session collection can be looped with configurable duration and interval, which improves behavioral sampling but still does not sample every moment [SpecterOps: SharpHound CE Flags](https://bloodhound.specterops.io/collect-data/ce-collection/sharphound-flags.md).

## Version-dependent limitations

Several edges are gated by collector version. Inherited-ACE lineage display requires SharpHound v2.5.4 or later; RODC identification and group `HasSIDHistory` require v2.7.0; RDP accuracy from user rights requires SharpHound Common v3 or later [SpecterOps: Release Notes v8.0.0](https://bloodhound.specterops.io/resources/release-notes/v8-0-0.md); [SpecterOps: SharpHound Data Collection and Permissions](https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md). Version 7.6.0 `Contains` changes were reverted in v8.0 on performance grounds, so containment modeling is release-dependent [SpecterOps: Release Notes v8.0.0](https://bloodhound.specterops.io/resources/release-notes/v8-0-0.md). The DCSync edge was removed in 2.0 and reinstated as a composite [SpecterOps: BloodHound 2.0](https://specterops.io/blog/2018/08/07/bloodhound-2-0/). Graph storage likewise varies across Neo4j 4.4, the optional PostgreSQL graph driver and PostgreSQL 18 in on-premises Enterprise [SpecterOps: BloodHound CE Custom Installation](https://bloodhound.specterops.io/get-started/custom-installation.md).

## Relationships with other components

Scope rules are described in [[collection-scope]], output structure in [[collection-output]], provenance classification in [[data-interpretation]], and verification in [[defensive-use]]. Related policy-specific limits are at [[gpo-related-data]].

## Defensive relevance

State collection metadata and edition alongside any graph-based conclusion. Treat absent edges as unknown, not negative, and confirm high-impact results in the owning system.

## Limitations — What this page does not tell you

This page does not document collector command syntax, every privilege requirement or every version delta. It does not tell you whether your own graph is stale — only which mechanisms can make it so — and it does not provide attack procedures.

## Related concepts

[[what-bh-does-not-represent]], [[bh-vs-effective-state]], [[collection-scope]], [[collection-output]], [[data-interpretation]], [[defensive-use]], [[gpo-related-data]], [[bh-vs-admin-tools]]
