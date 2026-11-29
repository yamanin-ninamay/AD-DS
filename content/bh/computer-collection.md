---
title: "Computer Collection"
section: bh
slug: computer-collection
aliases: ["Computer Object Collection", "Host Collection"]
summary: "How computer objects and host-derived configuration — local groups, user rights and registry values — enter the BloodHound dataset."
evidence: collected
related:
  - computers
  - sessions-and-local-groups
  - user-rights
  - ldap-collection
  - collection-scope
  - data-limitations
  - bh-vs-effective-state
  - what-bh-does-not-represent
refs:
  - title: "SharpHound Data Collection and Permissions"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md"
    section: "Local groups; URAs; sessions; CA/DC registry; LDAP services"
    date: "n.d."
  - title: "Computer (node)"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/nodes/computer.md"
    section: "Node properties; LAPS; AdminSDHolder; azvmid"
    date: "n.d."
  - title: "SharpHound Community Edition Flags"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/ce-collection/sharphound-flags.md"
    section: "ComputerOnly; LocalGroup; UserRights; registry methods"
    date: "n.d."
  - title: "Least-Privileged Collection in SharpHound"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/enterprise-collection/least-privileged-collection.md"
    section: "Remote SAM delegation; URA limitation; registry delegation"
    date: "n.d."
  - title: "CanRDP (edge)"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/edges/can-rdp.md"
    section: "URA requirement; no guaranteed privileged execution"
    date: "n.d."
  - title: "ADLocalGroup (node)"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/nodes/ad-local-group.md"
    section: "Representation and naming convention"
    date: "n.d."
---

## Overview

Computer collection has two halves: the directory object and its LDAP attributes, and the host-derived data obtained by contacting domain-joined systems. [[computers]] defines the object; [[sessions-and-local-groups]] covers host-local membership and sessions in detail. This page covers the collection boundary for both halves.

**Evidence layer:** computer attributes and host reads are **collected**; composite edges such as `CanRDP` are **calculated**. A BloodHound graph is a point-in-time model of collected data — not a live Windows configuration evaluator and not an authoritative source of effective permissions. See [[what-bh-does-not-represent]], [[data-limitations]] and [[bh-vs-effective-state]].

## Sources and mechanisms

The computer object contributes `dNSHostName`, `operatingSystem`, `passwordLastSet`, delegation attributes and flags such as LAPS-enabled and AdminSDHolder protection [SpecterOps: Computer node](https://bloodhound.specterops.io/resources/nodes/computer.md). Host reads use remote SAM for the four enumerated local groups (Administrators, Remote Desktop Users, Distributed COM Users, Remote Management Users), LSA calls for user rights, workstation APIs for sessions, and WMI with Remote Registry fallback for registry values [SpecterOps: Data Collection and Permissions](https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md). By default remote SAM enumeration requires Administrator rights on Windows 10 1607 / Server 2016 and later, user-right enumeration is limited to local Administrators with no documented least-privilege alternative, and registry access can be delegated through GPO paths [SpecterOps: Least-Privileged Collection](https://bloodhound.specterops.io/collect-data/enterprise-collection/least-privileged-collection.md). Methods include `ComputerOnly`, `LocalGroup`/`LocalAdmin`/`RDP`/`DCOM`/`PSRemote`, `UserRights`, `Session`/`LoggedOn`, `CARegistry`, `DCRegistry` and `NTLMRegistry` [SpecterOps: SharpHound CE Flags](https://bloodhound.specterops.io/collect-data/ce-collection/sharphound-flags.md).

## Provenance analysis (nine points)

| Aspect | Assessment |
|---|---|
| Source | Computer objects via LDAP; local SAM, LSA, workstation APIs and registry on domain-joined hosts. |
| Type | Local group members, selected user rights, logon observations, CA/DC/NTLM registry values. |
| Mechanism | Remote SAM, `LsaOpenPolicy`/`LsaEnumerateAccountsWithUserRights`, Net APIs, WMI/Remote Registry. |
| Representation | Host-local configuration observed at collection, plus directory attributes as stored. |
| Modeling | `ADLocalGroup` nodes, `MemberOfLocalGroup`, `LocalToComputer`, `RemoteInteractiveLogonRight`, composite `CanRDP`. |
| Can conclude | Which principals were in enumerated local groups and which specific rights were assigned at collection time. |
| Cannot conclude | That RDP access grants administrative rights, that all hosts were sampled, or that registry values match the AD copy. |
| Blind spots | Offline/excluded hosts, non-enumerated local groups, restricted remote SAM/LSA/registry, missing Azure VM ID. |
| Provenance | **Collected directly** when hosts are contacted; **inferred** via `GPOLocalGroup` when only GPO links are available; **calculated** for composite edges. |

*Sources for table points: [SpecterOps: Data Collection and Permissions](https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md); [SpecterOps: Least-Privileged Collection](https://bloodhound.specterops.io/collect-data/enterprise-collection/least-privileged-collection.md); [SpecterOps: SharpHound CE Flags](https://bloodhound.specterops.io/collect-data/ce-collection/sharphound-flags.md); [SpecterOps: ADLocalGroup node](https://bloodhound.specterops.io/resources/nodes/ad-local-group.md); [SpecterOps: CanRDP edge](https://bloodhound.specterops.io/resources/edges/can-rdp.md).*

## Modeling and conditions

Local group nodes are identified by group name plus computer FQDN [SpecterOps: ADLocalGroup node](https://bloodhound.specterops.io/resources/nodes/ad-local-group.md). The `CanRDP` edge combines a local-group fact with a collected user right; its documentation explicitly states that it does not guarantee privileged execution [SpecterOps: CanRDP edge](https://bloodhound.specterops.io/resources/edges/can-rdp.md). Registry collection matters because the CA registry security descriptor holds the effective permissions and replicates to AD, not the reverse [SpecterOps: Data Collection and Permissions](https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md). Where host data is unavailable, `GPOLocalGroup` infers membership from GPO links — a weaker evidence class described in [[gpo-related-data]].

## Limitations — What this page does not tell you

This page does not tell you that a host was reachable, that a modeled remote-access edge is exploitable, or that the effective configuration of a machine matches the collected values. It does not enumerate every local group or user right. A BloodHound graph is a point-in-time model of collected data — not a live Windows configuration evaluator and not an authoritative source of effective permissions. See [[what-bh-does-not-represent]], [[data-limitations]] and [[bh-vs-effective-state]].

## Related concepts

- [[sessions-and-local-groups]] — the canonical local-group and session page.
- [[user-rights]] — the Windows rights that host collection samples.
- [[gpo-related-data]] — the inference path when hosts cannot be contacted.
