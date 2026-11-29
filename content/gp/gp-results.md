---
title: "Group Policy Results"
section: gp
slug: gp-results
aliases: ["GPResults", "Actual Policy Report"]
summary: "Group Policy Results is the observed RSoP mode: it reports policy actually applied to a specific user and computer by reading data recorded on the target machine."
evidence: observed
related:
  - rsop
  - gp-modeling
  - gp-results-tool
  - effective-state
  - gpos-and-effective-configuration
  - gp-troubleshooting
refs:
  - title: "Group Policy Modeling and Results in Windows"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results"
    section: "Group Policy Results; Evaluate policy settings from the command line"
    date: "2024-04-16"
  - title: "Use Resultant Set of Policy to Manage Group Policy"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/dn789183(v=ws.11)"
    section: "Introduction; Additional considerations"
    date: "2016-08-31"
  - title: "Applying Group Policy troubleshooting guidance"
    author: "Microsoft Support"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/applying-group-policy-troubleshooting-guidance"
    section: "Determining the instance; gpresult /h; denied GPOs"
    date: "2026-02-12"
  - title: "Using Group Policy Modeling and Group Policy Results to Evaluate Group Policy Settings"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc780305(v=ws.10)"
    section: "Logging mode; Winning GPO; gpresult syntax"
    date: "2009-10-08"
  - title: "Resultant Set of Policy Tools and Settings"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc779663(v=ws.10)?redirectedfrom=MSDN"
    section: "Version compatibility"
    date: "n.d."
---

## Overview

Group Policy Results is the **observed** mode of [[rsop|Resultant Set of Policy]]. It answers: for this user on this computer, which settings were actually applied and which Group Policy Objects (GPOs) supplied them? It is not a simulation and not a general directory query — it reads policy application data recorded on the target machine [Microsoft Learn: Group Policy Modeling and Results in Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results).

## Where the data lives

During processing, client-side extensions log the settings they applied into the target's WMI/CIMOM repository. GPMC queries that repository to build the HTML report; `gpresult.exe` returns the same data from the command line (`gpresult /h` produces the HTML report in current documentation) [Microsoft Learn: Use Resultant Set of Policy to Manage Group Policy](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/dn789183(v=ws.11)). Because the record originates on the client, it includes local GPOs and reflects filtering, loopback, precedence and CSE outcomes that occurred on that machine.

## Prerequisites and scope

Running a Results query requires either the `Remotely access Group Policy Results data` permission on the domain or organizational unit, or local Administrators membership on the target plus network connectivity [Microsoft Learn: Group Policy Modeling and Results in Windows — prerequisites](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results). The report is per user/computer pair: a machine can have multiple relevant results, one for each user who has logged on.

## How to read the result

The report shows applied settings with a **Winning GPO** for each setting, and can show denied or filtered GPOs with the reason. This is the direct way to distinguish configured from effective configuration on a host; see [[gpos-and-effective-configuration]]. For settings whose effective value comes from several contributing GPOs, the "winning GPO" answer is incomplete — additive extensions still need per-setting analysis [Microsoft Learn: Diagnose Scope, Precedence, Filtering, and Targeting](https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope).

The result also has limits as evidence. It records policy application, not the runtime state of every subsystem: a user right is enforced from the token created at logon, and a direct registry edit after the last refresh is a separate layer. Pair the report with the authoritative local source (registry, `Secedit.sdb`, LSA, SAM or service database). [[gp-troubleshooting]] covers denial events that explain missing GPOs.

## Relationship to Modeling

Results observes; [[gp-modeling|Modeling]] simulates. The two share the RSoP query model and both display winning GPOs, but Modeling runs on a domain controller, does not evaluate local GPOs, and uses hypothetical inputs. A Modeling result cannot prove what is applied to a machine; Results is the verification mode [Microsoft Learn: Group Policy Modeling and Results in Windows — Modeling](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results).

## Misconceptions and version-dependent behavior

- **"Results recomputes policy from AD."** It reads application data stored on the target, which is why local GPOs appear.
- **"The report is live."** It is a point-in-time record of processing instances; later changes are not reflected until another refresh and report.
- **"gpresult /z is current syntax."** Older documentation uses `/z` verbose text; current guidance uses `/h` HTML. Do not present legacy output formats as current [Microsoft Learn: Resultant Set of Policy Tools and Settings — version compatibility](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc779663(v=ws.10)?redirectedfrom=MSDN).
- If the reporting computer does not support Group Policy Preferences while the target does, Preferences settings may not appear in the report.

## Limitations — What this page does not tell you

This page does not document GPMC UI navigation, the full `gpresult` switch set, RSoP WMI classes, or how each CSE formats its records. It does not tell you the effective state of a machine without querying it, does not explain why a particular setting is absent, and does not cover MDM/CSP policy sources or runtime token contents; use [[gp-troubleshooting]], [[gp-results-tool]] and the subsystem pages.

## Related concepts

[[rsop]], [[gp-modeling]], [[gp-results-tool]], [[effective-state]], [[gpos-and-effective-configuration]], [[gp-troubleshooting]], [[gp-processing]]
