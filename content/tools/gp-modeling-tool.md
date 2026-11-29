---
title: "Group Policy Modeling (tool)"
section: tools
slug: gp-modeling-tool
aliases: ["Policy Modeling Tool"]
summary: "The tool-mode view of RSoP Modeling: a domain-controller-side simulation of which policy would apply under specified conditions, not a record of what was applied."
evidence: modeled
related:
  - gp-modeling
  - gp-results
  - rsop
  - gpmc
  - gpo-scope
  - security-filtering
  - wmi-filtering
  - gpos-and-effective-configuration
refs:
  - title: "Group Policy Modeling and Results in Windows"
    author: "Microsoft (Orin-Thomas)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results"
    section: "Group Policy Modeling; Group Policy Results"
    date: "2024-04-16"
  - title: "Using Group Policy Modeling and Group Policy Results to Evaluate Group Policy Settings"
    author: "Microsoft (archived, WS2003)"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc780305(v=ws.10)"
    section: "Planning vs logging mode; Winning GPO; no LGPO in modeling"
    date: "2009-10-08"
  - title: "Use Resultant Set of Policy to Manage Group Policy"
    author: "Microsoft (archived)"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/dn789183(v=ws.11)"
    section: "Introduction; Additional considerations"
    date: "2016-08-31"
  - title: "Deploying Group Policy Using Windows Vista"
    author: "Microsoft (archived)"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-vista/cc766208(v=ws.10)"
    section: "CIMOM; GPDAS planning mode with virtual CSEs"
    date: "n.d."
---

## Overview

[[gp-modeling]] is the canonical concept page for the Modeling (historically "planning") mode of [[rsop]]. This page describes only the tool mechanics and limitations. Group Policy Modeling runs from the [[gpmc]] console and simulates which policy settings *would* apply to a hypothetical user and computer, under conditions the operator specifies. It is a planning aid, not a measurement: the output is a model, whereas [[gp-results-tool|Group Policy Results]] is a record of what was actually applied on a real machine. [Microsoft Learn: Group Policy Modeling and Results in Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results)

## Tool profile

| Aspect | Detail |
|---|---|
| What it does | Runs a DC-side "what-if" simulation of policy scope and precedence for a chosen user/computer placement. |
| Subsystem | Domain-controller planning service (GPDAS) with virtual client-side extensions; results stored in a local CIMOM on the DC. |
| Data accessed | Directory-side GPOs, links and SOM placement, simulated group membership, site, slow-link state, loopback mode and WMI filters. |
| Displays | Simulated settings with "Winning GPO"; Advanced View precedence tabs including GPOs that tried but failed to set a value. |
| Does not display | Local GPOs, observed machine state, live token contents, SYSVOL health, real logon outcomes. |
| Output type | **Modeled / simulated**; ranking is derived from a calculation, not from recorded application. |
| Limitations | Ignores local GPOs; depends on the accuracy of simulated inputs; not proof of what is applied. |

## How the tool works

Modeling is executed on a domain controller by a planning-mode service (documented historically as GPDAS using virtual CSEs), and the resulting simulation is stored in a local CIMOM repository on that DC. The console then queries that repository. This is the structural difference from Results, which reads WMI records written by real CSEs on the target computer. [Microsoft Learn: Deploying Group Policy Using Windows Vista](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-vista/cc766208(v=ws.10)) [Microsoft Learn: Use Resultant Set of Policy to Manage Group Policy](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/dn789183(v=ws.11))

The operator supplies the simulation inputs: the user and computer containers (site, domain, OU), a slow-link assumption, loopback processing mode, simulated security-group membership, and WMI filter behavior. These inputs are what the [[gpo-scope|scope]] and [[security-filtering|filtering]] evaluation runs against. The prerequisite is the `Perform Group Policy Modeling analyses` permission on the relevant domain or OU; no access to the target machine is required because no target machine is contacted. [Microsoft Learn: Group Policy Modeling and Results in Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results)

The report shows a "Winning GPO" per simulated setting, but Advanced View precedence tabs additionally include GPOs that tried and failed to set a value. That makes Modeling useful for understanding *why* a setting would win under a proposed placement, including [[wmi-filtering]], block inheritance and enforced links. [Microsoft Learn: Group Policy Modeling and Results in Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results)

## What the output is — and is not

The values are **modeled**: computed by a DC-side service from directory data plus operator-supplied assumptions. They are neither raw GPO definitions nor observed settings. A match with a real machine is a coincidence of inputs, not evidence that the simulation measured it.

**What this tool does not display.** Modeling does not evaluate any local GPO — documented explicitly by Microsoft — so it can never fully reproduce a computer's effective state. It does not show the contents of a live access token, the current registry or SAM, SYSVOL or DFSR replica health, or whether a real logon succeeded. It does not reflect a GPO whose GPT file exists only on a replica the client has not yet received, because simulation reads directory-side objects, not the client's download result. [Microsoft Learn: Group Policy Modeling and Results in Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results)

## Limitations

Simulation fidelity is bounded by the inputs: if simulated group membership differs from a real token, predicted filtering diverges. Legacy requirements varied by OS — planning mode historically required a Windows Server 2003 DC, while modern GPMC simulates through a DC service. Verify version-dependent details before relying on a report. [Microsoft Learn: Using Group Policy Modeling and Group Policy Results to Evaluate Group Policy Settings](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc780305(v=ws.10))

## Common misconceptions

"Modeling tells me what is applied" is incorrect. It tells what *would* apply given the specified inputs. "Modeling and Results are two views of the same data" is also incorrect: they have different data sources and different prerequisites. See [[gp-results]] and [[source-vs-result]] for the source-versus-result distinction.

## Defensive and administrative relevance

Use Modeling to predict the effect of moving an object, changing group membership, adding a WMI filter, enabling loopback, or simulating a slow link. Use [[gp-results-tool]] and machine queries to verify reality afterward. Treating a simulation as verification is a documented source of false conclusions about [[gpos-and-effective-configuration]]. [Microsoft Learn: Group Policy Modeling and Results in Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results)

## Related concepts

- [[gp-modeling]] — canonical concept for this RSoP mode.
- [[gp-results]] — the observed counterpart.
- [[rsop]] — the underlying query/result framework.
- [[gpmc]] — the console that hosts the Modeling wizard.
- [[gpo-scope]] — scope inputs consumed by the simulation.
- [[security-filtering]] — filtering evaluated by the simulation.
- [[wmi-filtering]] — filter behavior supplied as an input.
- [[gpos-and-effective-configuration]] — configured versus effective policy.
