---
title: "SharpHound (tool)"
section: tools
slug: sharphound-tool
aliases: ["SharpHound Collector"]
summary: "The SharpHound collector executable, its collection methods and its JSON-in-ZIP output — the collected-data layer that feeds BloodHound, not an analysis or configuration-evaluation tool."
evidence: collected
related:
  - collectors
  - data-collection
  - collection-output
  - collection-scope
  - bh-architecture
  - data-limitations
  - what-bh-does-not-represent
  - bh-vs-effective-state
refs:
  - title: "SharpHound Community Edition"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/ce-collection/sharphound.md"
    section: "Basic Usage; Session Loop; non-domain-joined note"
    date: "n.d."
  - title: "SharpHound Community Edition Flags"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/ce-collection/sharphound-flags.md"
    section: "Enumeration, output, loop, connection and performance flags"
    date: "n.d."
  - title: "SharpHound Data Collection and Permissions"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md"
    section: "AD structure; local groups; URAs; sessions; registry; CA/DC registry"
    date: "n.d."
  - title: "BloodHound JSON Formats"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/integrations/bloodhound-api/json-formats.md"
    section: "data/meta structure; methods, type, count, version"
    date: "n.d."
  - title: "Data Reconciliation and Retention"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/enterprise-collection/data-retention.md"
    section: "HasSession reconciliation; TTLs; last-seen"
    date: "n.d."
  - title: "SharpHound Enterprise Cross-Trust Collection"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/enterprise-collection/cross-trust.md"
    section: "Default scope; multi-domain; external trusts"
    date: "n.d."
---

## Overview

[[collectors]] is the canonical page for collector families. This page covers only the SharpHound executable, its documented options and its output. SharpHound Community Edition is described by SpecterOps as the official data collector for BloodHound CE, written in C#, using native Windows API functions and LDAP namespace functions to collect data from domain controllers and domain-joined Windows systems. It depends on the SharpHoundCommon library, which pins the LDAP attribute sets used by each collection method. [SpecterOps: SharpHound Community Edition](https://bloodhound.specterops.io/collect-data/ce-collection/sharphound.md) [SpecterOps: SharpHound Data Collection and Permissions](https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md)

SharpHound is a **collector**, not an analyzer and not a configuration evaluator. It gathers facts and writes them to files; the graph, edges and paths are produced later by ingestion and post-processing in [[bh-architecture]]. The evidence layer produced here is **collected** source data — with one documented exception, the `GPOLocalGroup` method, which infers local group membership from GPO links rather than observing hosts. [SpecterOps: SharpHound Community Edition Flags](https://bloodhound.specterops.io/collect-data/ce-collection/sharphound-flags.md)

## Tool profile

| Aspect | Detail |
|---|---|
| What it does | Runs collection methods against AD and domain-joined hosts, then writes collected data as JSON files in a ZIP. |
| Subsystem | LDAP to DCs; remote SAM; NetWkstaUserEnum; LsaOpenPolicy; WMI and remote registry. |
| Data accessed | Directory objects and ACLs, group membership, trusts, GPO links, sites, local groups, user rights, sessions, selected registry values. |
| Displays | No graphical display; a console/status stream and output files. Each JSON file carries a `data` array and a `meta` object. |
| Does not display | Graph edges, paths, findings, effective permissions, live state; no analysis UI. |
| Output type | **Collected** source data; one JSON object type per file, with `methods` bitmask, `type`, `count` and `version` in `meta`. |
| Limitations | Scope is explicit; privileged data needs elevated rights; version-gated fields; AV/EDR interaction. |

## Execution context and options

SharpHound CE must run from the context of a domain user, either through a logon or a method such as RunAs, and targets .NET Framework 4.7.2. Non-domain-joined collection is possible but is not an officially supported collection method. The service account does not need Domain Admin membership; least-privilege delegation is recommended, while privileged collection yields a more complete but higher-impact picture. [SpecterOps: SharpHound Community Edition](https://bloodhound.specterops.io/collect-data/ce-collection/sharphound.md) [SpecterOps: SharpHound Data Collection and Permissions](https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md)

Scope is selected by collection methods. `Default` mixes DC-side LDAP with host collection; `All` performs all methods; `DCOnly` never contacts member systems but attempts GPO-to-computer local-group correlation; `ComputerOnly` collects sessions, local groups, user rights and registry data without DC-side data. Specialized methods include `Group`, `ACL`, `Trusts`, `Container`, `Site`, `GPOLocalGroup`, `ObjectProps`, `SPNTargets`, `UserRights`, `Session`, `LoggedOn`, `CARegistry`, `DCRegistry`, `CertServices`, `LdapServices`, `NTLMRegistry` and the local-group variants `LocalAdmin`, `RDP`, `DCOM` and `PSRemote`. Documented flags include `--CollectAllProperties` for attributes outside pinned sets and `--Loop` with duration/interval options for repeated session sampling. [SpecterOps: SharpHound Community Edition Flags](https://bloodhound.specterops.io/collect-data/ce-collection/sharphound-flags.md)

Cross-trust scope is not automatic: by default collection covers only the domain of the service account. Multi-domain or trusting-domain scope must be configured, and selective authentication or external trusts require additional configuration. [SpecterOps: SharpHound Enterprise Cross-Trust Collection](https://bloodhound.specterops.io/collect-data/enterprise-collection/cross-trust.md)

**Figure: SharpHound collection methods to output files.**
```mermaid
flowchart LR
  CTX["Domain user context<br/>.NET 4.7.2"] --> EXE["SharpHound executable"]
  M["Method flags<br/>Default / All / DCOnly / ComputerOnly"] --> EXE
  EXE --> LDAP["LDAP to DC<br/>objects, ACLs, groups, trusts, links"]
  EXE --> HOST["Host APIs<br/>SAM, sessions, LSA, registry"]
  LDAP --> JSON["JSON per type<br/>data[] + meta"]
  HOST --> JSON
  JSON --> ZIP["ZIP on disk (CE)"]
  JSON --> ING["HTTPS ingest (BHE)"]
```

The figure keeps the collector boundary explicit: no analysis step appears. Directory LDAP and host APIs feed JSON files; Community Edition writes a ZIP to disk for manual upload, while Enterprise sends data over encrypted HTTPS. The `meta.methods` bitmask tells the ingestor which categories to expect. [SpecterOps: BloodHound JSON Formats](https://bloodhound.specterops.io/integrations/bloodhound-api/json-formats.md)

**Sources:** [SpecterOps: SharpHound Community Edition](https://bloodhound.specterops.io/collect-data/ce-collection/sharphound.md) · [SpecterOps: SharpHound Community Edition Flags](https://bloodhound.specterops.io/collect-data/ce-collection/sharphound-flags.md) · [SpecterOps: BloodHound JSON Formats](https://bloodhound.specterops.io/integrations/bloodhound-api/json-formats.md)

## What it does not collect or establish

SharpHound does not parse SYSVOL policy files and does not compute RSoP, so it cannot establish effective GPO settings. It does not simulate token evaluation: an ACL record is a collected security descriptor, not the result of an access check for a particular logon session. It does not collect every user right — documented collection covers specific rights such as `SeRemoteInteractiveLogonRight` — and URA collection requires local Administrator rights. It does not establish exploitability, current session presence, or runtime host controls. [SpecterOps: SharpHound Data Collection and Permissions](https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md)

Critically, SharpHound and its graph are not a live Windows configuration evaluator and not an authoritative source of effective permissions. For the model's blind spots see [[what-bh-does-not-represent]] and [[data-limitations]]; for the difference between a collected edge and enforced state see [[bh-vs-effective-state]].

## Limitations

Collection is point-in-time and scope-limited. Offline or excluded hosts, restricted remote SAM or remote registry access, and unscoped domains create blind spots. Several modeling fields are version-gated on collector or Common versions, so older datasets can silently lack them. Community Edition executables are commonly flagged by antivirus or EDR products. Retention and TTL rules later reconcile or expire collected records; absence in one collection does not imply an object or edge no longer exists. [SpecterOps: Data Reconciliation and Retention](https://bloodhound.specterops.io/collect-data/enterprise-collection/data-retention.md)

## Related concepts

- [[collectors]] — canonical collector-family page.
- [[data-collection]] — the collection pipeline.
- [[collection-output]] — JSON-in-ZIP output structure.
- [[collection-scope]] — method and permission dependencies.
- [[bh-architecture]] — architecture that consumes the output.
- [[data-limitations]] — collection limitations.
- [[what-bh-does-not-represent]] — blind spots in the model.
- [[bh-vs-effective-state]] — graph versus enforced state.
