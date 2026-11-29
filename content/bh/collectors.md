---
title: "Collectors"
section: bh
slug: collectors
aliases: ["SharpHound", "AzureHound", "SharpHound CE"]
summary: "The canonical collector page: the separate programs that read directory and host sources and emit data for BloodHound ingestion."
evidence: collected
related:
  - data-collection
  - collection-scope
  - collection-output
  - sharphound-tool
  - bh-architecture
  - data-limitations
  - bh-vs-effective-state
  - what-bh-does-not-represent
refs:
  - title: "SharpHound Community Edition"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/ce-collection/sharphound.md"
    section: "Basic Usage; Session Loop; non-domain-joined note; AV"
    date: "n.d."
  - title: "SharpHound Data Collection and Permissions"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md"
    section: "AD Structure; Local Groups; Sessions; Registry; Cert Services"
    date: "n.d."
  - title: "SharpHoundCommon (GitHub repository)"
    author: "SpecterOps"
    url: "https://github.com/SpecterOps/SharpHoundCommon"
    section: "README: common library used by SharpHound"
    date: "n.d."
  - title: "SharpHound (GitHub repository, 2.X branch)"
    author: "SpecterOps"
    url: "https://github.com/SpecterOps/SharpHound"
    section: "README: CLI arguments; .NET 4.7.2; domain-user context"
    date: "n.d."
  - title: "On-premises BloodHound Enterprise: Architecture"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/on-premises/architecture.md"
    section: "Collector hosts; zero local storage; TLS ingest"
    date: "n.d."
  - title: "Data Collection (overview)"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/overview.md"
    section: "BHE vs CE collection surfaces"
    date: "n.d."
  - title: "Least-Privileged Collection in SharpHound"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/enterprise-collection/least-privileged-collection.md"
    section: "Delegated reads; remote SAM; sessions; registry"
    date: "n.d."
---

## Overview

Collectors are separate programs that read source systems and produce data for a BloodHound instance; they are not the graph engine. [[bh-architecture]] covers the end-to-end pipeline, and [[sharphound-tool]] covers executable mechanics. This page is canonical for the collector families and their data-access boundary.

**Evidence layer:** collector output is **collected** data — point-in-time observations serialized for ingestion. A BloodHound graph built from it is a point-in-time model of collected data, not a live Windows configuration evaluator and not an authoritative source of effective permissions. See [[what-bh-does-not-represent]], [[data-limitations]] and [[bh-vs-effective-state]].

## Why this exists

The analysis engine and the data sources live in different trust contexts. Collectors run where they can reach domain controllers and domain-joined hosts, while the graph store may be a cloud service or an internal server. Separating the roles allows the engine to ingest a fixed data contract rather than query every source directly — and it means the graph can only contain what a collector actually read.

## Collector families

- **SharpHound Community Edition** is described as the official data collector for BloodHound CE, written in C#, using native Windows API functions and LDAP namespace functions against domain controllers and domain-joined Windows systems [SpecterOps: SharpHound CE](https://bloodhound.specterops.io/collect-data/ce-collection/sharphound.md). It runs in the context of a domain user, either through a logon or a mechanism such as RUNAS, and targets .NET 4.7.2 [SpecterOps: SharpHound README](https://github.com/SpecterOps/SharpHound).
- **SharpHound Enterprise** and SharpHound CE "effectively collect the same data" but name their scan types differently [SpecterOps: Data Collection and Permissions](https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md). Edition-specific naming is a documentation trap, not a data difference.
- **AzureHound** covers Entra ID sources at the architectural boundary; this knowledge base treats it only as a boundary, since [[ad-ds-and-entra-id]] is a distinct system.
- **OpenHound** runs on BHE collector hosts for OpenGraph sources such as Jamf, GitHub, Okta or 1Password [SpecterOps: BHE Architecture](https://bloodhound.specterops.io/on-premises/architecture.md). Such data is schema-dependent and is not authoritative for AD permissions.
- **SharpHoundCommon** is the shared open-source library used by SharpHound; its pinned `CommonProperties.cs` defines LDAP property sets per collection method [SpecterOps: SharpHoundCommon](https://github.com/SpecterOps/SharpHoundCommon). This is why attribute coverage can change with the library version.

## How collection reaches the engine

In CE, the collector writes JSON files into a ZIP for manual upload; in BHE, collectors transmit directly over encrypted HTTPS and keep zero local storage of collected data [SpecterOps: SharpHound CE](https://bloodhound.specterops.io/collect-data/ce-collection/sharphound.md); [SpecterOps: BHE Architecture](https://bloodhound.specterops.io/on-premises/architecture.md). Both paths converge at the same ingest contract, described in [[collection-output]]. The decision about *what* to read is made by collection methods — [[data-collection]] and [[collection-scope]] document that selection.

## Privileges and non-domain-joined hosts

Collection does not require Domain Admin membership. Some categories are readable by `Authenticated Users` by default; local groups and user rights need elevated or delegated access, and least-privilege delegation is recommended [SpecterOps: Data Collection and Permissions](https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md); [SpecterOps: Least-Privileged Collection](https://bloodhound.specterops.io/collect-data/enterprise-collection/least-privileged-collection.md). A collector run without the necessary rights produces a partial dataset, not an empty graph — a point developed in [[collection-scope]]. Non-domain-joined collection is possible but is not an officially supported collection method [SpecterOps: SharpHound CE](https://bloodhound.specterops.io/collect-data/ce-collection/sharphound.md). SharpHound CE is commonly flagged by endpoint protection as suspicious; BHE ships a signed service, though scanning behavior may still trigger analytics [SpecterOps: SharpHound CE](https://bloodhound.specterops.io/collect-data/ce-collection/sharphound.md).

## Limitations — What this page does not tell you

This page does not tell you which collector was run in a given dataset, with which method set, from which account, or against which hosts. It does not describe a specific collector's command-line syntax (that is [[sharphound-tool]]), and it does not establish effective permissions or effective host configuration. A BloodHound graph is a point-in-time model of collected data — not a live Windows configuration evaluator and not an authoritative source of effective permissions. See [[what-bh-does-not-represent]], [[data-limitations]] and [[bh-vs-effective-state]].

## Related concepts

- [[data-collection]] — the methods a collector selects.
- [[collection-output]] — the JSON/ZIP contract collectors emit.
- [[data-processing]] — how collector files become graph data.
- [[bh-editions]] — edition differences in collector naming and transport.
