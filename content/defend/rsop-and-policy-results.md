---
title: "RSoP and Policy Results"
section: defend
slug: rsop-and-policy-results
aliases: ["Policy Result Verification"]
summary: "Verification aggregation for the Resultant Set of Policy modes: choosing between simulated and observed policy results, recording prerequisites, and interpreting what a report proves."
evidence: observed
related:
  - rsop
  - gp-results
  - gp-modeling
  - gp-results-tool
  - gpos-and-effective-configuration
  - gpo-auditing
  - effective-state-verification
  - evidence-source-map
refs:
  - title: "Group Policy Modeling and Results in Windows"
    author: "Microsoft (Orin-Thomas)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results"
    section: "Modeling vs Results; permissions; local GPO caveat; command line"
    date: "2024-04-16"
  - title: "Use Resultant Set of Policy to Manage Group Policy"
    author: "Microsoft (archived)"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/dn789183(v=ws.11)"
    section: "Introduction (CIMOM/WMI); RSoP modes; Rerun Query"
    date: "2016-08-31"
  - title: "Get-GPResultantSetOfPolicy"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/powershell/module/grouppolicy/get-gpresultantsetofpolicy?view=windowsserver2025-ps"
    section: "Description; examples; Notes (logging results only)"
    date: "2016-12-20"
  - title: "Group Policy processing for Windows"
    author: "Microsoft (Orin-Thomas)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing"
    section: "Processing order; filtering; loopback; refresh; AD and SYSVOL replication"
    date: "2025-06-16"
  - title: "gpresult"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/gpresult"
    section: "Syntax; /h, /x, /scope, /v, /z; Remarks; ARM64 note"
    date: "2023-09-28"
---

## Overview

A policy result is evidence about which settings apply, not proof of what a machine is enforcing right now. The concepts themselves are defined canonically at [[rsop]] (the query engine and modes), [[gp-results]] (observed, target-sourced results) and [[gp-modeling]] (simulated, DC-side planning); tool mechanics are at [[gp-results-tool]] and [[gp-modeling-tool]]. This page only aggregates how to *use* those three sources for verification and how to qualify what each proves. [Microsoft Learn: Group Policy Modeling and Results in Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results)

## Why this exists

"The GPO says X" and "the host has X" are different propositions separated by replication, refresh, precedence, filtering and token creation. Choosing the wrong RSoP mode produces a confident answer to the wrong question — for example, presenting a simulation of a hypothetical user as evidence of a real user's applied settings, or using a saved report after the environment changed. [[gpos-and-effective-configuration]] explains the configured-versus-effective relationship; [[configuration-drift-audit]] shows where a result fits in a drift check.

## Choosing the right source

| Verification question | Correct source | What the report is | Prerequisite to record |
|---|---|---|---|
| What *would* apply to a hypothetical user or computer, site or OU? | GPMC Group Policy Modeling (planning mode) | A calculated simulation by a DC-side service; reports winning GPO and precedence | *Perform Group Policy Modeling analyses* on the domain/OU; simulation inputs (group membership, WMI, loopback, slow link, site, object moves) |
| What *did* apply to an actual user/computer on a host? | GPMC Group Policy Results (logging mode), `gpresult`, `Get-GPResultantSetOfPolicy` | Observed RSoP data requested from the destination computer | *Remotely access Group Policy Results data* or local Administrators membership, plus connectivity |
| What is the current applied security setting on the machine? | `secedit /export` (often with `/mergedpolicy`) | Staged/applied security database state, not a token | Local access and the appropriate database/area |
| What is in this principal's token right now? | `whoami /all` | Runtime token captured at logon | The relevant logon session |

The last two rows are separate sources used for corroboration, defined at [[effective-state-verification]]; a policy result does not replace them. `Get-GPResultantSetOfPolicy` writes RSoP to HTML or XML but provides only logging results — modeling requires GPMC. [Microsoft Learn: Get-GPResultantSetOfPolicy — Notes](https://learn.microsoft.com/en-us/powershell/module/grouppolicy/get-gpresultantsetofpolicy?view=windowsserver2025-ps) `gpresult /h` and `/x` write HTML/XML reports, with `/scope`, `/v` and `/z` controlling detail; remoting requires firewall rules, and `/x` or `/h` cannot be combined with credential parameters. [Microsoft Learn: gpresult — syntax and Remarks](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/gpresult)

## How to qualify a result

1. **Name the mode and target** — simulation versus target-sourced observation, and which host/user was evaluated.
2. **Record prerequisites** — Modeling permissions and simulated inputs; Results permissions, connectivity and local GPO inclusion.
3. **Remember local GPO** — GPMC explicitly warns that Modeling omits local GPOs and can therefore differ from actual results. [Microsoft Learn: Modeling and Results — local GPO caveat](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results)
4. **Treat reports as point-in-time** — a saved console needs **Rerun Query** to refresh, and XML export from a saved console requires rerunning; RSoP draws information from the CIMOM/WMI repository. [Microsoft Learn: Use Resultant Set of Policy to Manage Group Policy (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/dn789183(v=ws.11))
5. **Corroborate across layers** — a GPO can be correct in AD but stale in SYSVOL, because the two replication paths are independent; client refresh follows its own cycle. [Microsoft Learn: Group Policy processing for Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing)

## Common misconceptions

- Modeling is not Results: a simulation is not observed evidence, even when it reports a winning GPO.
- `gpresult /r`'s group list comes from a reporting WMI store, not from the store used to decide which GPOs apply; it can be stale after cached sign-in.
- RSoP reports policy as applied at sign-in; a privileges or group change does not rewrite an existing token.
- A result says which settings were applied, not whether a user exercised a right or whether an event was generated.

## Verification / defensive relevance

Use Results for "what happened on this host", Modeling for "what would happen if", and never substitute one for the other. Attach the report, mode, target, time and prerequisites to the finding. For policy-applied security settings, compare with a database export; for runtime behavior, compare with the current token and the audit policy state described at [[windows-audit-policies]] and [[security-event-logs]]. [[evidence-source-map]] places each of these sources in the wider map.

## Limitations — What this page does not tell you

This page does not redefine RSoP, RSoP modes, GPO storage or client-side extension processing — see the canonical pages named in the Overview. It gives no repair runbooks, no GPO design guidance, no inventory of every setting displayed in a report, and no guarantee that a report reflects a host you did not query. Archived RSoP documentation describes older Windows Server behavior; command availability, remoting requirements and report formats must be verified against the versions in scope.

## Related concepts

[[rsop]], [[gp-results]], [[gp-modeling]], [[gp-results-tool]], [[gpos-and-effective-configuration]], [[gpo-auditing]], [[effective-state-verification]], [[evidence-source-map]], [[gp-processing]], [[policy-refresh]]
