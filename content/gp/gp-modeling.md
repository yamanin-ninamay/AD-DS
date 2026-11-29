---
title: "Group Policy Modeling"
section: gp
slug: gp-modeling
aliases: ["Policy Modeling", "Simulation"]
summary: "Group Policy Modeling is the simulated RSoP mode: a domain-controller service computes what policy would apply under chosen conditions, without evaluating local GPOs."
evidence: modeled
related:
  - rsop
  - gp-results
  - gp-modeling-tool
  - loopback-processing
  - wmi-filtering
  - gpos-and-effective-configuration
refs:
  - title: "Group Policy Modeling and Results in Windows"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results"
    section: "Group Policy Modeling; Group Policy Results"
    date: "2024-04-16"
  - title: "Use Resultant Set of Policy to Manage Group Policy"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/dn789183(v=ws.11)"
    section: "Introduction; Additional considerations"
    date: "2016-08-31"
  - title: "Deploying Group Policy Using Windows Vista"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-vista/cc766208(v=ws.10)?redirectedfrom=MSDN"
    section: "GPDAS planning mode with virtual CSEs"
    date: "n.d."
  - title: "Implement Group Policy Object scope and inheritance"
    author: "Microsoft Learn Training"
    url: "https://learn.microsoft.com/en-us/training/modules/create-configure-group-policy-objects-active-directory/3-implement-object-scope-inheritance"
    section: "Evaluating precedence; Group Policy Inheritance tab limits"
    date: "n.d."
  - title: "Using Group Policy Modeling and Group Policy Results to Evaluate Group Policy Settings"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc780305(v=ws.10)"
    section: "Planning mode; Winning GPO; no LGPO in modeling"
    date: "2009-10-08"
---

## Overview

Group Policy Modeling is the **simulated** mode of [[rsop|Resultant Set of Policy]], historically called RSoP planning mode. It answers "what policy would apply if this user logged on to this computer under these conditions?" by calculating a result on a domain controller rather than reading a machine's recorded result [Microsoft Learn: Group Policy Modeling and Results in Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results).

## Where and how it runs

Modeling is executed by a service on a domain controller using virtual client-side extensions that reproduce the application logic without writing to a client. The resulting data is stored locally and viewed as an HTML report in GPMC; the report can be saved as a query for later reuse [Microsoft Learn: Deploying Group Policy Using Windows Vista — GPDAS planning mode](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-vista/cc766208(v=ws.10)?redirectedfrom=MSDN). Running an analysis requires the `Perform Group Policy Modeling analyses` permission on the relevant domain or organizational unit.

## Simulation inputs

The administrator supplies the hypothetical context: user and computer containers, site, simulated group membership, slow-link state, [[loopback-processing|loopback mode]], and [[wmi-filtering|WMI filter]] behavior. The simulation then produces settings with a **Winning GPO** per setting; Advanced View shows precedence tabs including GPOs that tried but failed to set a value. This makes Modeling suitable for "what if" questions before moving objects or changing a filter — not for verifying a deployed host [Microsoft Learn: Use Resultant Set of Policy to Manage Group Policy](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/dn789183(v=ws.11)).

## The decisive limitation

Modeling **does not evaluate any local GPOs**. This is a documented design difference, not a defect: a simulated result can never fully reproduce a machine's effective state, because local policy is a real contributor on the client [Microsoft Learn: Group Policy Modeling and Results in Windows — Modeling](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results). For actual verification, [[gp-results]] reads data recorded on the target; for the broader configured-versus-effective distinction, see [[gpos-and-effective-configuration]].

Other differences from observed results include the trust placed in simulated group membership (the real token may be stale until sign-out or restart), and the fact that a target lacking a supporting OS or application ignores settings marked with a "Supported on" requirement.

## Misconceptions and version-dependent behavior

- **"Modeling proves what is applied."** It produces a prediction from directory data and inputs; only Results is evidence of an actual machine state.
- **"Modeling includes everything Results includes."** It omits local GPOs and depends on the accuracy of simulated inputs.
- **"Planning mode still requires a Windows Server 2003 DC."** That is legacy text from older documentation; modern GPMC performs modeling through a DC service. Treat detailed prerequisites as version-dependent and verify against the current documentation for the environment.
- Preferences support in a report depends on the reporting computer's capabilities, not only the target's.

## Limitations — What this page does not tell you

This page does not provide a GPMC walkthrough, enumerate every simulation input, document the internal virtual-CSE implementation, or give exact command-line equivalents. It does not tell you a host's effective settings, whether a real security token matches the simulated membership, or how a specific extension behaves under a hypothetical slow link; use [[gp-results]], [[gp-results-tool]] and local inspection. Cross-domain and site-placement edge cases are environment-dependent.

## Related concepts

[[rsop]], [[gp-results]], [[gp-modeling-tool]], [[loopback-processing]], [[wmi-filtering]], [[gpos-and-effective-configuration]], [[effective-state]]
