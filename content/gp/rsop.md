---
title: "RSoP"
section: gp
slug: rsop
aliases: ["Resultant Set of Policy", "Resultant Set of Policy (RSoP)"]
summary: "Resultant Set of Policy (RSoP) is the WMI/CIM-based query model that reports which policy settings apply — observed from a target in Results mode or simulated on a domain controller in Modeling mode."
related:
  - gp-results
  - gp-modeling
  - gp-results-tool
  - gp-modeling-tool
  - gpos-and-effective-configuration
  - effective-state
refs:
  - title: "Use Resultant Set of Policy to Manage Group Policy"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/dn789183(v=ws.11)"
    section: "Introduction; Additional considerations"
    date: "2016-08-31"
  - title: "Group Policy Modeling and Results in Windows"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results"
    section: "Group Policy Modeling; Group Policy Results; Evaluate policy settings from the command line"
    date: "2024-04-16"
  - title: "Deploying Group Policy Using Windows Vista"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-vista/cc766208(v=ws.10)?redirectedfrom=MSDN"
    section: "CIMOM; GPDAS planning mode with virtual CSEs"
    date: "n.d."
  - title: "Security policy settings"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings"
    section: "Scecli.dll logs application of security policy into WMI (RSoP)"
    date: "2017-04-19"
  - title: "Resultant Set of Policy Tools and Settings"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc779663(v=ws.10)?redirectedfrom=MSDN"
    section: "RSoP extension; planning and logging services; version compatibility"
    date: "n.d."
---

## Overview

Resultant Set of Policy (RSoP) is not a single tool or a single report. It is the query/result model that answers "which policy settings apply, and from which GPO?" — either for a real user/computer (Results, historically called *logging* mode) or for a hypothetical one (Modeling, historically *planning* mode). RSoP is built on WMI/CIM: client-side extensions (CSEs) log the settings they applied into the machine's CIMOM/WMI repository during processing, and a query reads that data back [Microsoft Learn: Use Resultant Set of Policy to Manage Group Policy](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/dn789183(v=ws.11)). This page establishes the concept and its two modes; [[gp-results]] and [[gp-modeling]] describe each mode's semantics, and [[gp-results-tool]] / [[gp-modeling-tool]] describe tool mechanics.

## Why this exists

[[gp-processing]] determines which GPOs apply, but an administrator needs a *result*: a per-setting answer that includes precedence. Recomputing that by hand from GPMC would have to repeat scope, filtering, loopback, link order and extension merge rules. RSoP provides a structured answer in two forms: a record of what happened on a machine, or a prediction of what would happen under chosen conditions [Microsoft Learn: Group Policy Modeling and Results in Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results).

## The two modes

| | Results | Modeling |
|---|---|---|
| Evidence layer | **Observed** — data gathered from the destination computer | **Modeled** — simulated on a domain controller |
| Question answered | What settings are actually in effect for this user/computer? | What would apply under specified conditions? |
| Where processed | On the target; stored in its CIMOM/WMI repository, queried by GPMC | DC-side service using virtual CSEs; results stored on the DC |
| Prerequisites | Remote access to Group Policy Results data on the domain/OU, or local Administrators membership on the target plus connectivity | `Perform Group Policy Modeling analyses` permission on the domain/OU |
| Local GPOs | Included (real client data) | **Not evaluated** |
| Output | HTML report in GPMC; "Winning GPO" per setting; `gpresult.exe` from the command line | HTML report saved as a query; "Winning GPO"; Advanced View precedence tabs |

[Microsoft Learn: Group Policy Modeling and Results in Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results) · [Microsoft Learn: Use Resultant Set of Policy](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/dn789183(v=ws.11))

**Figure: RSoP concept — observed and simulated branches.**
```mermaid
flowchart TD
    P["CSEs apply policy on a client"] --> W["CIMOM / WMI repository"]
    W --> R["Results: observed report"]
    A2["DC-side directory data + hypothetical inputs"] --> M["Modeling: DC-side simulation"]
    R --> RO["Winning GPO; local GPOs included"]
    M --> MO["Winning GPO; local GPOs omitted"]
    RO --> E["Effective state question"]
    MO --> Q["What-if question"]
```
The left branch reads real data written during processing; the right branch recomputes policy from directory data and simulation inputs. Both can report a "Winning GPO", but only the left branch is evidence of an actual machine state. The Security Settings CSE (`scecli.dll`) is one concrete producer of RSoP data: it logs application of security policy into WMI [Microsoft Learn: Security policy settings — Security Settings extension architecture](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings).

**Sources:** [Microsoft Learn: Use Resultant Set of Policy to Manage Group Policy](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/dn789183(v=ws.11)), [Microsoft Learn: Group Policy Modeling and Results in Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results), [Microsoft Learn: Deploying Group Policy Using Windows Vista](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-vista/cc766208(v=ws.10)?redirectedfrom=MSDN).

## How the report is produced

For Results, CSEs write their applied settings into WMI as part of policy processing; GPMC (or `gpresult`) queries that repository rather than replaying GPOs. The report therefore reflects what the client recorded at those processing instances, including settings from local GPOs. For Modeling, a service on a DC uses virtual CSEs to compute a hypothetical result from selected user/computer placement, site, loopback mode, slow-link state, simulated group membership and WMI filters [Microsoft Learn: Deploying Group Policy Using Windows Vista](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-vista/cc766208(v=ws.10)?redirectedfrom=MSDN). The Advanced View can show precedence tabs, including GPOs that tried but failed to set a value.

## Relationships to other layers

RSoP sits between processing and verification. It consumes the output of [[client-side-extensions|CSEs]] and is surfaced through GPMC and command-line tools; it does not itself write configuration. For the distinction from stored configuration, see [[gpos-and-effective-configuration]]: an RSoP report is evidence about a host, while GPMC's GPO editor is evidence about intent. For the runtime effect of a setting, a report still does not replace checking the authoritative local source (registry, SAM, LSA or the service database).

## Misconceptions and version-dependent behavior

- **"RSoP is a tool."** It is a query model; Results and Modeling are modes, and GPMC / `gpresult` are interfaces.
- **"Modeling tells me what is applied."** It does not evaluate local GPOs, so it can never fully reproduce a machine's effective state; treating this as a design difference, not a defect.
- **"A report is live state."** It is a point-in-time record of applied policy; later direct edits are a separate layer.
- Prerequisites and output formats are version-dependent. Legacy planning mode required a Windows Server 2003 DC and specific schema, and older `gpresult` documentation uses `/z` verbose text where current guidance uses `/h` HTML. Do not present legacy requirements or syntax as current [Microsoft Learn: Resultant Set of Policy Tools and Settings](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc779663(v=ws.10)?redirectedfrom=MSDN).
- If the reporting computer does not support Group Policy Preferences while the target does, Preferences settings may be absent from the report.

## Defensive relevance and verification

Use Results to verify an actual host and Modeling only for planning. When a result contradicts GPMC, treat the observed report as the stronger evidence and trace backwards through scope, filtering and refresh. [[gp-troubleshooting]] covers denial events that explain why a GPO is missing from a result.

## Limitations — What this page does not tell you

This page does not document GPMC UI steps, exact command-line switches, every RSoP class in WMI, or how each CSE formats its RSoP data. It does not tell you a specific machine's effective settings without running a report on that machine, does not cover MDM/CSP policy sources, and does not replace checking the local subsystem that enforces a setting.

## Related concepts

[[gp-results]], [[gp-modeling]], [[gp-results-tool]], [[gp-modeling-tool]], [[gpos-and-effective-configuration]], [[effective-state]], [[gp-processing]], [[client-side-extensions]]
