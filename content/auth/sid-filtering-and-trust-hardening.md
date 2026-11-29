---
title: "SID Filtering and Trust Hardening"
section: auth
slug: sid-filtering-and-trust-hardening
aliases: ["SID Filtering", "Trust Hardening", "Name Suffix Routing"]
summary: "SID filtering removes SIDs from a PAC at a trust boundary according to boundary type, while name-suffix routing and selective authentication constrain where cross-boundary requests are routed and honored."
evidence: configured
related:
  - trust-relationships
  - forest-trusts
  - domain-trusts
  - sid-history
  - sids
  - kerberos-tickets
refs:
  - title: "[MS-PAC]: SID Filtering and Claims Transformation"
    author: "Microsoft Open Specifications"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/55fc19f2-55ba-4251-8a6a-103dd7c66280"
    section: "§4.1.2.2 (boundary types, SID action classes, FtInfo)"
    date: "2023-06-27"
  - title: "Netdom trust"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/netdom-trust"
    section: "Parameters (quarantine, enablesidhistory, namesuffixes, selectiveauth)"
    date: "2025-06-09"
  - title: "Enable or Disable an Existing Name Suffix from Routing (archived)"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-R2-and-2008/cc731648(v=ws.11)"
    section: "Overview; Additional considerations"
    date: "2013-02-22"
  - title: "Overlapping Forest Names cause problems once Forest Trusts are established (KB2744558)"
    author: "Microsoft Support (archived)"
    url: "https://learn.microsoft.com/en-us/previous-versions/troubleshoot/windows-server/overlapping-forest-names-problem-forest-trust-established"
    section: "Symptoms / Cause / Resolution"
    date: "2026-02-12"
  - title: "Forest.SetSidFilteringStatus(String, Boolean)"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/dotnet/api/system.directoryservices.activedirectory.forest.setsidfilteringstatus?view=windowsdesktop-11.0"
    section: "Definition; Remarks"
    date: "2025-07-01"
  - title: "SID Filtering Dialog Box — Securing External Trusts (archived)"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-r2-and-2008/dd145367(v=ws.11)"
    section: "Understanding the threat; How SID filtering works; Impact"
    date: "2013-02-22"
  - title: "Configuring SID Filtering Settings (archived)"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772633(v=ws.10)"
    section: "SID filtering configuration"
    date: "n.d."
---

## Overview

A trust permits authentication to cross a boundary; hardening controls what is allowed to cross with it. **SID filtering** removes SIDs from a Kerberos PAC according to the type of boundary being crossed. **Name-suffix routing (NSR)** decides which name suffixes a forest trust will route toward the partner. They address different questions — which *authorization identifiers* are honored and which *names* are routed — and are implemented as separate configured settings [Microsoft Learn: [MS-PAC] SID Filtering and Claims Transformation](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/55fc19f2-55ba-4251-8a6a-103dd7c66280) [Microsoft Learn: Netdom trust](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/netdom-trust).

## Where the data lives

The inputs are the PAC inside the ticket, `sIDHistory` on the account object ([[sid-history]]) and trust attributes on the TDO. Forest-trust TDOs hold `FTInfo`, which lists trusted namespaces and, by default, all domains in the trusted forest — or an explicitly limited subset. Trust state is also exposed through managed APIs such as `Forest.SetSidFilteringStatus` [Microsoft Learn: Forest.SetSidFilteringStatus](https://learn.microsoft.com/en-us/dotnet/api/system.directoryservices.activedirectory.forest.setsidfilteringstatus?view=windowsdesktop-11.0).

## How SID filtering works

[MS-PAC] §4.1.2.2 defines boundary types — Member, WithinDomain, WithinForest, QuarantinedWithinForest, CrossForest, External, QuarantinedExternal and PIM — and classes of SID action. `AlwaysFilter` SIDs (for example the built-in Administrators RID 544, `krbtgt` RID 502 and well-known NT Authority SIDs) never cross any boundary; `ForestSpecific` SIDs are filtered at quarantined, cross-forest and external boundaries; `DomainSpecific` SIDs that appear to be from the *local* domain are filtered out of incoming PACs; `NeverFilter` SIDs pass. Cross-forest and external trusts should also transform claims so that incoming claims matching local claims are explicitly allowed [Microsoft Learn: [MS-PAC] SID Filtering and Claims Transformation](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/55fc19f2-55ba-4251-8a6a-103dd7c66280).

**Figure: PAC entering a trust boundary.**

```mermaid
flowchart TD
    P["Incoming PAC from trusted side"] --> B["Classify boundary type"]
    B --> A["AlwaysFilter: never crosses"]
    B --> F["ForestSpecific / DomainSpecific"]
    B --> N["NeverFilter"]
    A --> R["Resulting SID set in token"]
    F --> R
    N --> R
    Q["Quarantine / SID-history settings"] --> B
    R --> D["Resource access check"]
```

The diagram shows filtering as a transformation between an inbound PAC and the SIDs the resource will evaluate. Related internal pages: [[sids]], [[security-tokens]], [[permission-evaluation]].

**Sources:** [Microsoft Learn: [MS-PAC] SID Filtering and Claims Transformation](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/55fc19f2-55ba-4251-8a6a-103dd7c66280); [Microsoft Learn: Netdom trust](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/netdom-trust).

## SID history interaction

`SID history` exists to preserve access after a domain migration; filtering determines whether those old SIDs remain effective on the far side of a boundary. Without filtering, an administrator in a trusted domain can introduce a privileged SID from the trusting domain into `sIDHistory` and obtain rights there — the threat model behind the feature, described here at an architectural level only [Microsoft Learn: SID Filtering Dialog Box (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-r2-and-2008/dd145367(v=ws.11)).

The switches are **not synonyms**: `netdom trust /quarantine` applies to domain and external trusts (quarantine accepts only SIDs from the directly trusted domain), while `/enablesidhistory` applies to *outbound forest trusts*. Other trust-level switches include `/selectiveauth`, `/enabletgtdelegation` and `/authtargetvalidation` [Microsoft Learn: Netdom trust](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/netdom-trust). Quarantining should not be applied to forest trusts, and historically not to intra-forest trusts below the Windows Server 2003 forest functional level, because it strips SIDs those relationships need [Microsoft Learn: Configuring SID Filtering Settings (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772633(v=ws.10)).

## Name-suffix routing as a control

Unique (non-subordinate) suffixes are enabled for routing by default when a forest trust is created. Disabling a DNS suffix also disables its children; a suffix in conflict with a local UPN suffix or another trust's claim cannot be enabled until the conflict is resolved [Microsoft Learn: Enable or Disable an Existing Name Suffix from Routing](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-R2-and-2008/cc731648(v=ws.11)). Overlapping forest names can yield a "Conflicting" routing status and `KDC_ERR_POLICY`; documented remedies are an exclusion record or replacing the forest trust with an external trust [Microsoft Learn: KB2744558](https://learn.microsoft.com/en-us/previous-versions/troubleshoot/windows-server/overlapping-forest-names-problem-forest-trust-established). NSR controls routing, not whether the account itself is permitted.

## Misconceptions

- **"SID filtering equals disabling SID history."** They are different switches valid for different trust types.
- **"A conflicting suffix is an authentication failure caused by a bad password."** It is a routing/policy failure visible in KDC errors.

## Version-dependent behavior

New external trusts created by Windows Server 2003-era DCs enforce SID-filter quarantining by default; archived guidance should not be generalized to every current forest trust. Exact PAC-signature validation enforcement defaults have changed over successive Windows releases and are **not** asserted here. Verify trust attributes in the target environment [Microsoft Learn: Forest.SetSidFilteringStatus](https://learn.microsoft.com/en-us/dotnet/api/system.directoryservices.activedirectory.forest.setsidfilteringstatus?view=windowsdesktop-11.0).

## Defensive and verification relevance

Review trust attributes with [[powershell-ad]] and [[trust-auditing]], and correlate routing failures with [[security-event-logs]]. A collected view such as [[trust-collection]] models trust data; it does not simulate boundary filtering.

## Limitations — What this page does not tell you

This page does **not** provide configuration recipes, PAC wire-format details, claim-transformation rules, exact PAC-validation enforcement defaults, or the semantics of `Get-ADTrust` fields. It does not restate the general trust model ([[trust-relationships]]), forest trust creation ([[forest-trusts]]) or SPN resolution ([[service-principal-names]]).

## Related concepts

- [[trust-relationships]] — canonical trust concept
- [[forest-trusts]] — forest trusts and trusted namespaces
- [[domain-trusts]] — external and domain-level trusts
- [[sid-history]] — why legacy SIDs exist
- [[sids]] — SID structure and uses
- [[kerberos-tickets]] — the PAC inside the ticket
