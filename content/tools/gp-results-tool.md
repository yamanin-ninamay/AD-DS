---
title: "Group Policy Results (tool)"
section: tools
slug: gp-results-tool
aliases: ["gpresult", "GP Results tool"]
summary: "The tool-mode view of RSoP Results: it reports policy settings and winning GPOs recorded on a target computer after Group Policy processing, rather than simulating them."
evidence: observed
related:
  - gp-results
  - gp-modeling
  - rsop
  - gp-processing
  - gpmc
  - gpos-and-effective-configuration
  - rsop-and-policy-results
  - effective-state
refs:
  - title: "Group Policy Modeling and Results in Windows"
    author: "Microsoft (Orin-Thomas)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results"
    section: "Group Policy Results; Evaluate policy settings from the command line"
    date: "2024-04-16"
  - title: "Use Resultant Set of Policy to Manage Group Policy"
    author: "Microsoft (archived)"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/dn789183(v=ws.11)"
    section: "Introduction; Additional considerations"
    date: "2016-08-31"
  - title: "gpresult"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/gpresult"
    section: "Syntax; Parameters; Remarks"
    date: "2023-09-28"
  - title: "Deploying Group Policy Using Windows Vista"
    author: "Microsoft (archived)"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-vista/cc766208(v=ws.10)"
    section: "CIMOM; GPDAS"
    date: "n.d."
  - title: "Applying Group Policy troubleshooting guidance"
    author: "Microsoft Support"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/applying-group-policy-troubleshooting-guidance"
    section: "Troubleshooting checklist; ActivityID; Event IDs 4016 and 5016"
    date: "2026-02-12"
---

## Overview

[[gp-results]] is the canonical concept page for the Results mode of [[rsop]]. This page adds only tool mechanics and limitations. Group Policy Results is invoked either from the [[gpmc]] console or from `gpresult.exe`; both render the same RSoP information that was recorded on a target computer during [[gp-processing]]. It answers "what policy was applied to this user and computer at the last processing instance", not "what would apply" — that is [[gp-modeling-tool|Group Policy Modeling]] — and not "what does this token hold right now" — that is a separate question answered by `whoami`. [Microsoft Learn: Group Policy Modeling and Results in Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results)

## Tool profile

| Aspect | Detail |
|---|---|
| What it does | Queries and renders the RSoP records that client-side extensions wrote on a target machine. |
| Subsystem | Group Policy service and client-side extensions; the WMI/CIMOM RSoP repository; GPMC query path. |
| Data accessed | Applied settings and precedence recorded in the target's CIMOM/WMI store; GPO identity and deny reasons from those records. |
| Displays | Values per setting, "Winning GPO", applied and denied GPO lists, user/computer scope, last processing time. |
| Does not display | Hypothetical state, live token contents, current registry/SAM values, SYSVOL or replication health, settings changed after processing. |
| Output type | **Observed / recorded**; "Winning GPO" is an interpreted ranking and the deny list is filtered by the engine's scope decisions. |
| Limitations | Point-in-time at last processing; can be stale after cached logon; privilege, firewall and OS-version constraints. |

## Where the data comes from

RSoP is a WMI/CIM-based query engine. During processing, client-side extensions write the settings they applied into the destination computer's CIMOM/WMI repository; the Security Settings CSE (`scecli.dll`) specifically logs application of security policy into WMI (RSoP). The Results tool queries that repository on the target rather than recomputing policy from the [[gpc]] and [[gpt]]. [Microsoft Learn: Use Resultant Set of Policy to Manage Group Policy](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/dn789183(v=ws.11)) [Microsoft Learn: Security policy settings - Windows 10](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings)

The tool interacts with three components: the Group Policy service and CSEs on the target (which produced the records), the WMI RSoP provider that stores them, and the reporting host (GPMC or the command line) that renders them. Domain controllers are involved only indirectly: the engine read GPC metadata and GPT files from a DC earlier. Remote use requires the `Remotely access Group Policy Results data` permission on the domain or OU, or local Administrators membership on the target together with network connectivity and the relevant firewall rules. [Microsoft Learn: Group Policy Modeling and Results in Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results) [Microsoft Learn: gpresult](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/gpresult)

## What it displays and how the output is classified

The report lists each managed setting with its value and "Winning GPO", the GPOs that applied, and denied GPOs with the recorded exclusion reason. `gpresult /h` writes HTML and `/x` writes XML; `/scope user|computer` selects scope; `/v` limits detail to precedence 1 while `/z` includes precedence 1 and higher. The operational log, correlated by ActivityID, provides the companion event view (CSE begin 4016, success 5016). [Microsoft Learn: gpresult](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/gpresult) [Microsoft Learn: Applying Group Policy troubleshooting guidance](https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/applying-group-policy-troubleshooting-guidance)

The evidence type is **observed** (a record of what happened), not raw GPO definitions and not a simulated result. "Winning GPO" is **interpreted** from recorded precedence; the denied-GPO list is **filtered** by the engine's own scope, security-filtering and WMI-filtering decisions. Because the values are CSE log entries rather than live reads of the registry or SAM, the report is a structured rendering of stored observations. [Microsoft Learn: Use Resultant Set of Policy to Manage Group Policy](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/dn789183(v=ws.11))

**Figure: Group Policy Results reads recorded RSoP data from the target.**
```mermaid
flowchart LR
  GPC["GPC + GPT on DC"] --> ENG["Group Policy service<br/>on target"]
  LGPO["Local GPO"] --> ENG
  ENG --> CSE["CSEs apply settings<br/>and log to WMI"]
  CSE --> STORE["Target CIMOM / RSoP store"]
  STORE --> TOOL["GPMC Results<br/>or gpresult /h"]
  TOOL --> REPORT["HTML/XML report:<br/>settings, Winning GPO, denials"]
```

The figure shows that Reports are a read of the target's recorded state. Local GPOs are included because they were processed on the real client; the DC-supplied GPC and GPT reach the report only through the earlier processing pass, not through a query made by the Results tool. Denied GPOs appear because the engine recorded the exclusion, not because the tool re-evaluated scope. [Microsoft Learn: Group Policy Modeling and Results in Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results)

**Sources:** [Microsoft Learn: Group Policy Modeling and Results in Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results) · [Microsoft Learn: Use Resultant Set of Policy to Manage Group Policy](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/dn789183(v=ws.11)) · [Microsoft Learn: Security policy settings - Windows 10](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings)

## What this tool does not display

Group Policy Results does not display a hypothetical future state, which is the domain of Modeling. It does not show the current contents of an access token (use `whoami /all` for that), and it does not prove that a registry or SAM value is still what the CSE wrote: security settings can tattoo, persisting after the defining GPO stops defining them. It does not report SYSVOL health, SYSVOL replication latency, or whether the GPC and GPT are synchronized on the DC the client used. It does not enumerate security-filtering or WMI-filtering inputs beyond the recorded deny reason. Preferences settings may be absent if the reporting computer does not support Group Policy Preferences while the target does. [Microsoft Learn: Security policy settings - Windows 10](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings) [Microsoft Learn: Use Resultant Set of Policy to Manage Group Policy](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/dn789183(v=ws.11))

## Limitations

The report is only as fresh as the last processing instance. If a user signed in while no domain controller was reachable, Windows built the security context from cached information, and both `whoami /groups` and `gpresult /r` can report stale group membership until a new sign-in. Group membership changes after token creation are not retroactively reflected. On ARM64, `gpresult /h` works only with the SysWOW64 binary, and `/x` or `/h` cannot be combined with credentials parameters. These are version- and platform-dependent details that should be verified on the target OS. [Microsoft Learn: gpresult](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/gpresult) [Microsoft Learn Support: Group membership changes do not update over some VPN connections](https://learn.microsoft.com/en-us/troubleshoot/windows-client/group-policy/group-membership-changes-not-updating-over-some-vpn-connections)

## Verification and administrative relevance

To establish [[effective-state]], read the machine rather than infer from GPMC: combine Group Policy Results with an independent query of the registry, local security policy, SAM or service configuration for the settings in question. A mismatch between the Results report and the live value is evidence of post-processing drift, tattooing, or a later local edit — not of a reporting error. Use the operational log to separate a GPO that was excluded by scope from one that was processed but produced no value. See [[rsop-and-policy-results]] for the aggregation of these checks. [Microsoft Learn: Applying Group Policy troubleshooting guidance](https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/applying-group-policy-troubleshooting-guidance)

## Related concepts

- [[gp-results]] — canonical concept for this RSoP mode.
- [[gp-modeling]] — the simulated counterpart.
- [[rsop]] — the underlying query/result framework.
- [[gp-processing]] — the processing that produces the recorded records.
- [[gpmc]] — the console that hosts the Results wizard.
- [[gpos-and-effective-configuration]] — configured versus effective policy.
- [[rsop-and-policy-results]] — verification aggregation.
- [[effective-state]] — what is actually in force on a system.
