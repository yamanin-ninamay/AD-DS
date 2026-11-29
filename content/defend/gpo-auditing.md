---
title: "GPO Auditing"
section: defend
slug: gpo-auditing
aliases: ["Policy Audit"]
summary: "Auditing Group Policy means inspecting GPMC, GPC and GPT as authored configuration and keeping that separate from Group Policy Results (observed) and Group Policy Modeling (simulated)."
related:
  - gpo-storage
  - gp-results
  - gp-modeling
  - gpos-and-effective-configuration
  - configuration-verification
refs:
  - title: "Group Policy Modeling and Results in Windows"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results"
    section: "Modeling vs Results; permissions; local GPO caveat; gpresult"
    date: "2024-04-16"
  - title: "Group Policy processing for Windows"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing"
    section: "Processing order; Enforced; Block Inheritance; filtering; loopback; refresh"
    date: "2025-06-16"
  - title: "Use Resultant Set of Policy to Manage Group Policy (archived)"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/dn789183(v=ws.11)"
    section: "Introduction (CIMOM/WMI); RSoP modes; Rerun Query"
    date: "2016-08-31"
  - title: "Get-GPResultantSetOfPolicy"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/powershell/module/grouppolicy/get-gpresultantsetofpolicy?view=windowsserver2025-ps"
    section: "Description; examples; Notes (logging only)"
    date: "2025-05-14"
---

## Overview

Group Policy auditing separates three artifacts that are routinely confused. GPMC, the GPC and the GPT hold **authored configuration**: what the organization declared. [[gp-results]] reports **observed** policy actually applied to a user or computer on a host. [[gp-modeling]] reports a **simulated** net effect calculated on a domain controller. This page follows the evidence-source map for the Group Policy domain and states what each source cannot show.

## Where the data lives and how it works

A Group Policy Object (GPO) is stored in two places: the GPC (an LDAP object in AD holding metadata, version and extension registration) and the GPT (settings files in SYSVOL). [[gpo-storage]] and [[gpmc]] describe these stores. [[gpmc]] also exposes links, link order, Enforced, Block Inheritance, security filtering and WMI filtering — the authored scope that determines which computers and users are *intended* to receive the settings. Link existence is not application: [[gpo-links]] and [[gpo-scope]] cover scope, while [[security-filtering]] and [[wmi-filtering]] can remove a GPO from the result.

RSoP is a query engine that reports results in two modes [Microsoft Learn: Use Resultant Set of Policy to Manage Group Policy](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/dn789183(v=ws.11)):

| Mode | Evidence layer | Data source | What it cannot show |
|---|---|---|---|
| GPMC Group Policy Modeling (planning) | Simulated / calculated | DC-side service; can simulate membership, WMI, loopback, slow link, site and object moves | Local GPOs; observed results on a real host |
| GPMC Group Policy Results (logging) | Observed | RSoP data obtained from the destination computer | Hypothetical placements; future refresh results |

Modeling requires *Perform Group Policy Modeling analyses* on the domain or OU; Results requires *Remotely access Group Policy Results data* or local Administrators membership plus connectivity [Microsoft Learn: Group Policy Modeling and Results in Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results). `gpresult.exe` returns the same data as the Results Wizard; `Get-GPResultantSetOfPolicy` writes RSoP to HTML or XML but explicitly provides only the logging results — modeling requires GPMC [Microsoft Learn: Get-GPResultantSetOfPolicy — Notes](https://learn.microsoft.com/en-us/powershell/module/grouppolicy/get-gpresultantsetofpolicy?view=windowsserver2025-ps).

## Verification and investigation

First inspect authored state in GPMC: link order, Enforced, Block Inheritance, security and WMI filters, and the GPO settings in GPC and GPT. Then choose the result mode by question. Use Modeling to ask "what would apply if this user were in this OU?" — remembering it omits local GPOs. Use Results to ask "what actually applied to this host?" Saved reports are point-in-time and need Rerun Query to refresh; an old console can otherwise show stale results.

When a GPO has not reached a host, check the two independent replication paths — AD replication and SYSVOL/DFSR — plus the client refresh cycle. Typical figures are AD under a minute intra-site, DFSR 15 minutes, and a 90±30 minute client refresh (5 minutes on DCs); these are defaults, not guarantees, and some CSEs process only in the foreground [Microsoft Learn: Group Policy processing for Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing).

## Common misconceptions

- **Modeling is not Results.** A simulation on a DC is not observed evidence; GPMC warns that Modeling omits local GPOs and can differ from actual results.
- **GPC is not GPT.** The GPC is LDAP metadata; the GPT holds the settings files in SYSVOL — a healthy GPC does not prove the GPT replicated.
- **Link existence is not application.** Loopback, filtering and precedence can change the outcome; see [[loopback-processing]] and [[lsdou]].
- **A saved report is a snapshot**, not a live view; rerun the query before relying on it.

## Limitations — What this page does not tell you

This page does not provide a complete setting-by-setting description of every CSE, does not cover Group Policy Preferences in depth (see [[policy-vs-preference]]), and does not decide which settings are desirable. It cannot tell you what applied to a host you did not query, what a future refresh will produce, or whether a GPO was filtered out on a machine outside the report's scope. BloodHound's GPO data models linkage and scope, not RSoP — see [[gpo-related-data]] and [[what-bh-does-not-represent]].

## Related concepts

[[gpo-storage]], [[gp-results]], [[gp-modeling]], [[gpos-and-effective-configuration]], [[configuration-verification]], [[gpmc]], [[gpc]], [[gpt]], [[gpo-links]], [[rsop-and-policy-results]]
