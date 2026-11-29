---
title: "Group Policy Processing"
section: gp
slug: gp-processing
aliases: ["Policy Processing", "GPO Application"]
summary: "Group Policy processing is the client-side pull pipeline that discovers a domain controller, builds a filtered GPO list in LSDOU order and hands that list to client-side extensions, which write configuration into the operating system."
related:
  - lsdou
  - client-side-extensions
  - security-filtering
  - wmi-filtering
  - policy-refresh
  - gpos-and-effective-configuration
  - gp-results
refs:
  - title: "[MS-GPOD] Group Policy Application"
    author: "Microsoft Open Specifications"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/93034e3d-b13f-440c-8fb6-8c2195c7cb53"
    section: "Pull model; two modes; DC/DN/SOM/GPO search; filtering; PolicyChange"
    date: "2024-10-30"
  - title: "Group Policy processing for Windows"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing"
    section: "How Group Policy processing works; Group Policy refresh; Group Policy Filtering"
    date: "2025-06-16"
  - title: "Client-side Processing of Group Policy"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/client-side-processing-of-group-policy"
    section: "GetGPOList; CSE invocation in GPO list order"
    date: "2018-05-31"
  - title: "Diagnose Scope, Precedence, Filtering, and Targeting"
    author: "Microsoft Learn Training"
    url: "https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope"
    section: "Build the candidate list; filtering; precedence"
    date: "2026-08-01"
  - title: "Diagnose Discovery, Connectivity, Timing, and Performance"
    author: "Microsoft Learn Training"
    url: "https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/8-diagnose-discovery-timing-performance"
    section: "DC discovery; processing modes; 60-minute limit"
    date: "2026-08-01"
  - title: "Group Policy overview for Windows Server"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-overview"
    section: "What is a Group Policy; Client-side extensions"
    date: "2025-06-10"
---

## Overview

Group Policy processing is the sequence by which a Windows client turns stored Group Policy Object (GPO) configuration into local state. It is a **pull** protocol: the client discovers a domain controller (DC), queries Active Directory Domain Services (AD DS) and SYSVOL, constructs an ordered list of applicable GPOs, then invokes the components that understand each setting family [Microsoft Learn: [MS-GPOD] Group Policy Application](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/93034e3d-b13f-440c-8fb6-8c2195c7cb53). The core engine decides *which* GPOs and extensions apply; [[client-side-extensions|client-side extensions (CSEs)]] decide *how* their settings are written.

## Why this exists

A GPO is only stored intent: its [[gpc|GPC]] in AD DS and its [[gpt|GPT]] in SYSVOL. Something must select relevant GPOs, resolve conflicts, transport the files and translate declarative settings into registry values, security descriptors, services and scripts. Processing is that translation layer, split so the engine need not understand every extension's file format [Microsoft Learn: Group Policy overview for Windows Server — client-side extensions](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-overview).

## Two application modes

MS-GPOD defines **computer policy mode** (target: the domain computer account) and **user policy mode** (target: the domain user account). They are two modes of the same engine, not two separate systems. Computer policy is applied at startup and on background refresh; user policy is applied at logon and on background refresh. The two modes write to different registry hives, and [[loopback-processing|loopback]] is the setting that can redirect which GPO list supplies user configuration [Microsoft Learn: [MS-GPOD] Group Policy Application — two modes](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/93034e3d-b13f-440c-8fb6-8c2195c7cb53).

## How it works

The protocol-level sequence is:

1. **Trigger.** Foreground processing starts at computer startup or user sign-in; background processing starts on the refresh timer or an on-demand request.
2. **DC discovery.** The client identifies its AD site, queries DNS SRV records, selects a DC, authenticates and reaches LDAP and SYSVOL. A client can use a DC in another site, which changes which SYSVOL replica it reads.
3. **DN discovery.** The client determines the distinguished name of the processing target (computer or user).
4. **SOM searches.** A site scope-of-management search and a domain/OU subtree search retrieve `gpLink` and `gpOptions` from each site, domain and OU.
5. **GPO search.** For each linked GPO, the client reads GPC attributes: file-system path, version, status, extension GUID lists and security descriptor.
6. **GPO filter evaluation.** Enabled/disabled state, "empty" status and security filtering are evaluated; the target needs both Read and Apply Group Policy on the GPC [Microsoft Learn: Group Policy processing for Windows — Group Policy Filtering](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing).
7. **WMI filter evaluation.** A linked WQL query, if any, is executed locally; a false result filters the GPO, while a provider error or timeout is a processing failure.
8. **Link-speed detection.** The client estimates bandwidth under the processing security context; this can change CSE behavior.
9. **CSE invocation.** The infrastructure checks each registered CSE for stored data in the applicable GPOs and calls those with data, passing the list in processing order [Microsoft Learn: Client-side Processing of Group Policy](https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/client-side-processing-of-group-policy).
10. **Completion.** A `PolicyChange` event ends the instance; CSEs record what they applied into WMI/RSoP.

**Figure: Group Policy client processing pipeline.**
```mermaid
flowchart TD
    T["Startup, logon or refresh"] --> D["DC discovery: site, DNS, LDAP, SMB"]
    D --> N["Target DN discovery"]
    N --> S["Site and domain/OU SOM searches"]
    S --> G["GPO search: GPC attributes and version"]
    G --> F["Security and WMI filtering"]
    F --> L["Ordered GPO list: LSDOU and link order"]
    L --> C["CSE invocation in list order"]
    C --> O["Registry, SAM, LSA, SCM, files, scripts"]
    C --> E["PolicyChange and RSoP logging"]
```
Boxes 1–9 correspond to the list above. The two critical gates are filtering, which decides *whether* a GPO is in the list, and ordering, which decides *which* GPO supplies a single-valued setting. The right-hand outputs are written by extensions, not by the core engine. A processing instance has a documented 60-minute time limit that is not configurable [Microsoft Learn: Diagnose Discovery, Connectivity, Timing, and Performance](https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/8-diagnose-discovery-timing-performance).

**Sources:** [Microsoft Learn: [MS-GPOD] Group Policy Application](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/93034e3d-b13f-440c-8fb6-8c2195c7cb53), [Microsoft Learn: Client-side Processing of Group Policy](https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/client-side-processing-of-group-policy), [Microsoft Learn: Group Policy processing for Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing).

## Scope, filtering and precedence are separate questions

The clean diagnostic model is a funnel: [[gpo-scope|scope]] produces candidate GPOs from links; [[security-filtering|security filtering]] and [[wmi-filtering|WMI filtering]] remove candidates; [[lsdou|precedence]] and per-extension semantics determine the resultant value [Microsoft Learn: Diagnose Scope, Precedence, Filtering, and Targeting](https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope). Security filtering applies to the whole GPO, not individual settings, and group membership is frozen in the security token until the next sign-in or restart. Precedence is meaningful for single-valued managed settings; additive extensions can have multiple contributors.

## Concrete example

At logon, a user in `OU=Research` signs in to a computer in `OU=Workstations`. Computer policy used the computer account and its OU chain at startup. User policy now builds a second list from the user's OU chain, filters it with the user's token, and applies user CSEs in [[lsdou|LSDOU]] order. If the computer has loopback enabled in Replace mode, the second list is replaced by the computer's list; in Merge mode, the computer's list is appended and its user settings win on conflict. [[gp-results|Group Policy Results]] can then report what actually applied to that user/computer pair.

## Misconceptions and version-dependent behavior

- **"Processing pushes settings from a DC."** It is client-side pull; the client chooses which DC to contact.
- **"A linked GPO is an applied GPO."** Links create candidates; filtering, version synchronization and CSE success determine the remainder.
- **"Refresh reapplies everything."** Most CSEs reapply only when a GPO or the GPO list changed; see [[policy-refresh]].
- Processing details such as the exact DC discovery attempts and site cache lifetime come from Vista-era material and should be treated as historical detail; the current conceptual model is stable, but implementation specifics are version-dependent.
- Event identifiers and log names are version-dependent; interpret an event with its full description and error code.

## Defensive relevance and verification

Processing failures leave phase-specific evidence: connectivity, authentication, GPO retrieval, GPT retrieval and CSE processing each have characteristic events. The operational log correlates a processing instance by ActivityID, and `gpresult /h` reports observed policy. Use [[gp-troubleshooting]] for the evidence map; never infer a machine's state solely from GPMC.

## Limitations — What this page does not tell you

This page describes the documented processing model, not a specific host's outcome. It does not define per-CSE internal algorithms, full protocol wire formats, DC Locator internals, slow-link threshold defaults, or the exact semantics of "empty" GPOs. It does not tell you whether a GPO applied on a given machine, how often it refreshes, or what runtime access its token holds; those need local observation.

## Related concepts

[[lsdou]], [[client-side-extensions]], [[security-filtering]], [[wmi-filtering]], [[policy-refresh]], [[gpos-and-effective-configuration]], [[gp-results]], [[gpc]], [[gpt]]
