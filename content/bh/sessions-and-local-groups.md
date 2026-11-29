---
title: "Sessions and Local Groups"
section: bh
slug: sessions-and-local-groups
aliases: ["Session Collection", "Local Group Collection", "Logged On"]
summary: "How observed logon sessions and host-local group membership are collected, modeled and aged out, and why neither represents a current security context."
evidence: observed
related:
  - logon-sessions
  - security-tokens
  - computer-collection
  - gpo-related-data
  - data-limitations
  - bh-vs-effective-state
  - what-bh-does-not-represent
refs:
  - title: "SharpHound Data Collection and Permissions"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md"
    section: "Sessions; local groups; NTLM and remote SAM"
    date: "n.d."
  - title: "HasSession (edge)"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/edges/has-session.md"
    section: "Caveats: only possible; short-lived sessions"
    date: "n.d."
  - title: "ADLocalGroup (node)"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/nodes/ad-local-group.md"
    section: "Representation; name convention; edges"
    date: "n.d."
  - title: "Data Reconciliation and Retention"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/enterprise-collection/data-retention.md"
    section: "HasSession TTL; reconciliation; last seen"
    date: "n.d."
  - title: "SharpHound Community Edition Flags"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/ce-collection/sharphound-flags.md"
    section: "Session; LoggedOn; LocalGroup; loop flags"
    date: "n.d."
  - title: "Least-Privileged Collection in SharpHound"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/enterprise-collection/least-privileged-collection.md"
    section: "Session and remote SAM permissions"
    date: "n.d."
  - title: "SharpHound Community Edition"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/ce-collection/sharphound.md"
    section: "Session Loop; two-hour default"
    date: "n.d."
---

## Overview

Sessions and local groups are host-derived facts that directory structure alone cannot reveal. Observed logons become `HasSession` edges; members of enumerated local groups become `ADLocalGroup` nodes with `MemberOfLocalGroup` and `LocalToComputer` edges [SpecterOps: HasSession edge](https://bloodhound.specterops.io/resources/edges/has-session.md); [SpecterOps: ADLocalGroup node](https://bloodhound.specterops.io/resources/nodes/ad-local-group.md). [[logon-sessions]] defines the Windows concept; [[security-tokens]] defines the context created at logon.

**Evidence layer:** sessions are **observed** at collection time; `HasSession` is a **behavioral inference** with time-to-live semantics; local groups are **collected** when hosts are contacted and **inferred** under `GPOLocalGroup`. A BloodHound graph is a point-in-time model of collected data — not a live Windows configuration evaluator and not an authoritative source of effective permissions. See [[what-bh-does-not-represent]], [[data-limitations]] and [[bh-vs-effective-state]].

## Where the data lives and how it is read

Local group membership is read from remote SAM for Administrators, Remote Desktop Users, Distributed COM Users and Remote Management Users; by default Windows 10 1607 / Server 2016 and later require Administrator rights for remote SAM calls, though this can be delegated with the GPO "Network access: Restrict clients allowed to make remote calls to SAM" [SpecterOps: Data Collection and Permissions](https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md); [SpecterOps: Least-Privileged Collection](https://bloodhound.specterops.io/collect-data/enterprise-collection/least-privileged-collection.md). Sessions are read through workstation enumeration APIs; the permissions documentation names `NetWkstaUserEnum` as privileged, while CE flags also expose NetSessionEnum-oriented overrides [SpecterOps: Data Collection and Permissions](https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md); [SpecterOps: SharpHound CE Flags](https://bloodhound.specterops.io/collect-data/ce-collection/sharphound-flags.md). The exact API-to-flag mapping is not fully documented in the opened sources and should not be asserted beyond those statements. CE can loop session collection with a documented two-hour default duration [SpecterOps: SharpHound CE](https://bloodhound.specterops.io/collect-data/ce-collection/sharphound.md).

## Provenance analysis (nine points)

| Aspect | Assessment |
|---|---|
| Source | Session APIs and local SAM on domain-joined Windows systems. |
| Type | Observed user-on-host presence; members of four enumerated local groups. |
| Mechanism | `Session`/`LoggedOn`, `LocalGroup`/`LocalAdmin`/`RDP`/`DCOM`/`PSRemote` methods; `GPOLocalGroup` as DC-only inference. |
| Representation | Observations during collection windows, not instantaneous state. |
| Modeling | `HasSession` (Computer -> User), `ADLocalGroup`, `MemberOfLocalGroup`, `LocalToComputer`, `AdminTo`/`CanRDP`/`ExecuteDCOM`/`CanPSRemote`. |
| Can conclude | A user was observed on a host, and which principals were in enumerated local groups at collection time. |
| Cannot conclude | That credentials are present, that the session is still active, or that local admin implies code execution in every case. |
| Blind spots | Offline or excluded hosts, non-interactive logons, custom local groups, restricted remote SAM, stealth/exclusion options. |
| Provenance | **Observed/collected directly** when hosts are contacted; `HasSession` is **aggregated with TTL**; `GPOLocalGroup` is **inferred from GPO links**. |

*Sources for table points: [SpecterOps: Data Collection and Permissions](https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md); [SpecterOps: HasSession edge](https://bloodhound.specterops.io/resources/edges/has-session.md); [SpecterOps: ADLocalGroup node](https://bloodhound.specterops.io/resources/nodes/ad-local-group.md); [SpecterOps: Reconciliation and Retention](https://bloodhound.specterops.io/collect-data/enterprise-collection/data-retention.md); [SpecterOps: SharpHound CE Flags](https://bloodhound.specterops.io/collect-data/ce-collection/sharphound-flags.md).*

## Temporariness and retention

SpecterOps states that a session does not guarantee credential material is present, only possible, and that sessions can be short-lived and represent only those present at collection time [SpecterOps: HasSession edge](https://bloodhound.specterops.io/resources/edges/has-session.md). BHE describes `HasSession` as indicating patterns of behavior rather than a session active at any exact moment, and reconciles it on a time-to-live rather than the general reconciliation used for other data [SpecterOps: Reconciliation and Retention](https://bloodhound.specterops.io/collect-data/enterprise-collection/data-retention.md). A logon session in Windows ends when the security context is destroyed; the graph edge can outlive it. Neither fact is a live [[security-tokens|token]] observation.

## Limitations — What this page does not tell you

This page does not tell you who is logged on now, whether credentials are extractable, or whether a remote-access edge yields privileged execution. It does not cover local groups outside the four enumerated sets. A BloodHound graph is a point-in-time model of collected data — not a live Windows configuration evaluator and not an authoritative source of effective permissions. See [[what-bh-does-not-represent]], [[data-limitations]] and [[bh-vs-effective-state]].

## Related concepts

- [[logon-sessions]] — the Windows logon session concept.
- [[security-tokens]] — the token created for a logon session.
- [[computer-collection]] — the host-side collection boundary.
