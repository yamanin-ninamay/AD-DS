---
title: "Collector Output"
section: bh
slug: collection-output
aliases: ["SharpHound JSON", "ZIP output", "Collection Files"]
summary: "The JSON-in-ZIP data contract a collector emits, its metadata fields, and how CE and BHE deliver it to ingestion."
evidence: collected
related:
  - collection-scope
  - data-processing
  - collectors
  - bh-architecture
  - data-limitations
  - bh-vs-effective-state
  - what-bh-does-not-represent
refs:
  - title: "BloodHound JSON Formats"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/integrations/bloodhound-api/json-formats.md"
    section: "data/meta structure; methods bitmask; type; count; version; ingest endpoints"
    date: "n.d."
  - title: "SharpHound Community Edition"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/ce-collection/sharphound.md"
    section: "ZIP output; upload; non-domain-joined note"
    date: "n.d."
  - title: "On-premises BloodHound Enterprise: Architecture"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/on-premises/architecture.md"
    section: "Collector hosts; zero local storage; HTTPS ingest"
    date: "n.d."
  - title: "About BloodHound Nodes"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/nodes/overview.md"
    section: "Node concept; storage wording"
    date: "n.d."
  - title: "About BloodHound Edges"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/resources/edges/overview.md"
    section: "Edge properties; last seen"
    date: "n.d."
  - title: "Data Reconciliation and Retention"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/enterprise-collection/data-retention.md"
    section: "Last collected; last seen; TTL"
    date: "n.d."
---

## Overview

Collector output is the hand-off contract between [[collectors]] and the graph engine. Each file contains one JSON object type, a `data` array and a `meta` object; multiple files are zipped [SpecterOps: JSON Formats](https://bloodhound.specterops.io/integrations/bloodhound-api/json-formats.md).

**Evidence layer:** these files are **collected** evidence serialized for transport. A BloodHound graph built from them is a point-in-time model of collected data — not a live Windows configuration evaluator and not an authoritative source of effective permissions. See [[what-bh-does-not-represent]], [[data-limitations]] and [[bh-vs-effective-state]].

## File structure

The documented `meta` object carries four fields: `methods`, a bitmask identifying which collection methods ran, so the ingestor knows what data to expect; `type`, the object type of the enclosed records; `count`, the number of records; and `version`, with version 5 shown in the documentation example [SpecterOps: JSON Formats](https://bloodhound.specterops.io/integrations/bloodhound-api/json-formats.md). The bitmask is the primary artifact-level answer to "what was collected?" — see [[collection-scope]]. Output is not a database dump and not a policy report: it is a typed serialization of observed objects, membership, descriptors and host facts.

## Delivery differs by edition

In BloodHound CE the collector writes the ZIP to disk for manual upload through the GUI or the `/file-upload` endpoint [SpecterOps: JSON Formats](https://bloodhound.specterops.io/integrations/bloodhound-api/json-formats.md); [SpecterOps: SharpHound CE](https://bloodhound.specterops.io/collect-data/ce-collection/sharphound.md). BHE collectors transmit directly over encrypted HTTPS to `/ingest` and keep zero local storage of collected data [SpecterOps: BHE Architecture](https://bloodhound.specterops.io/on-premises/architecture.md). Both paths end in ingestion, which merges the files into the graph store; [[data-processing]] covers that merge, and [[bh-editions]] covers product differences.

## What ingestion adds

Output files contain collected facts, not the final graph. Nodes and edges are created from the typed data, and post-processing can add composite relationships such as `DCSync` — a transformation that is not present in the collector file itself [SpecterOps: About Nodes](https://bloodhound.specterops.io/resources/nodes/overview.md); [SpecterOps: About Edges](https://bloodhound.specterops.io/resources/edges/overview.md). Edges carry properties including "Last Seen by BloodHound", while nodes carry last-collected information [SpecterOps: About Edges](https://bloodhound.specterops.io/resources/edges/overview.md); [SpecterOps: Reconciliation and Retention](https://bloodhound.specterops.io/collect-data/enterprise-collection/data-retention.md). Retention reconciles later collections against these timestamps and TTLs; lack of visibility in one collection does not prove deletion.

The format is also a version boundary. Each file declares `version`, and edge modeling changes are gated on collector and engine versions; a dataset from an older collector can silently lack inherited-ACE lineage or newer node types. Retaining the original ZIP alongside any analysis lets a conclusion later be tied to the exact input [SpecterOps: JSON Formats](https://bloodhound.specterops.io/integrations/bloodhound-api/json-formats.md).

## Limitations — What this page does not tell you

This page does not tell you the effective permissions or effective configuration of anything named in the files, and it does not enumerate every field of every object type — the contract is version-specific and should be checked in the official format documentation. It does not establish that the collector reached every source; the `meta.methods` bitmask records intent, not success. A BloodHound graph is a point-in-time model of collected data — not a live Windows configuration evaluator and not an authoritative source of effective permissions. See [[what-bh-does-not-represent]], [[data-limitations]] and [[bh-vs-effective-state]].

## Related concepts

- [[data-collection]] — how the collected facts are selected.
- [[data-processing]] — ingestion and post-processing.
- [[graph-modeling]] — the resulting node and edge model.
