---
title: "Policy Refresh"
section: gp
slug: policy-refresh
aliases: ["Background Refresh", "gpupdate"]
summary: "Policy refresh is the periodic or on-demand repetition of Group Policy processing; its default timing, change detection and foreground-only extensions explain why GPO changes are not immediate."
related:
  - gp-processing
  - gp-troubleshooting
  - gp-results
  - client-side-extensions
  - gpos-and-effective-configuration
refs:
  - title: "Group Policy processing for Windows"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing"
    section: "How Group Policy processing works; Group Policy refresh; Trigger Group Policy update"
    date: "2025-06-16"
  - title: "Background Refresh of Group Policy"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/background-refresh-of-group-policy"
    section: "Change detection; foreground-only extensions; gpupdate; caution"
    date: "2018-05-31"
  - title: "[MS-GPOL] Computer Policy Refresh Interval"
    author: "Microsoft Open Specifications"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/11b6dc18-8d8a-48d3-b15d-bbc056e01235"
    section: "Default 5 minutes on DCs versus 90 minutes plus offset elsewhere"
    date: "n.d."
  - title: "Group Policy refresh interval for computers"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/ms813077(v=msdn.10)?redirectedfrom=MSDN"
    section: "90-minute default; 0–64,800 range; 0 = 7 seconds; random offset"
    date: "2017-05-04"
  - title: "Security policy settings"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings"
    section: "When security settings are applied"
    date: "2017-04-19"
  - title: "Diagnose Discovery, Connectivity, Timing, and Performance"
    author: "Microsoft Learn Training"
    url: "https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/8-diagnose-discovery-timing-performance"
    section: "Processing modes; disconnected processing; 60-minute limit"
    date: "2026-08-01"
---

## Overview

Policy refresh repeats [[gp-processing|Group Policy processing]] after the initial foreground pass. Foreground processing occurs at computer startup and user logon; background refresh occurs asynchronously afterwards on a timer or an on-demand request [Microsoft Learn: Group Policy processing for Windows — refresh](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing). Refresh is the reason a GPO edit propagates without a restart — and the reason it is not instantaneous.

## Timing

| Item | Documented value |
|---|---|
| Background refresh, clients and member servers | Every **90 minutes**, plus a random offset of **0–30 minutes** |
| Setting the refresh interval to 0 | Refresh rate becomes **7 seconds** |
| Domain controllers | Computer policy checked every **5 minutes** |
| Security settings | Additionally re-applied every **16 hours** even when no GPO changed |
| Per processing instance | **60-minute** limit, not configurable |
| Allowed interval policy range | 0–64,800 minutes |

[Microsoft Learn: [MS-GPOL] Computer Policy Refresh Interval](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/11b6dc18-8d8a-48d3-b15d-bbc056e01235) · [Microsoft Learn: Group Policy refresh interval for computers](https://learn.microsoft.com/en-us/previous-versions/ms813077(v=msdn.10)?redirectedfrom=MSDN) · [Microsoft Learn: Security policy settings — when settings are applied](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings)

These are defaults and protocol values, not guarantees: policy can override them, "Disable background refresh of Group Policy" makes the interval setting ignored, and SYSVOL replication latency can delay the appearance of a changed GPT independently of the client timer.

## What actually runs

Refresh does not replay every operation. By default, a CSE reapplies its settings only if it detects a change to one of its GPOs or to its GPO list [Microsoft Learn: Group Policy processing for Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing). Extension families also differ:

- **Registry and security settings** are applied periodically.
- **Folder Redirection** runs only at user logon.
- **Software Installation** runs only at startup and logon, avoiding attempts to modify a running application.
- **Scripts** are processed on background refresh, but individual scripts run only at startup, shutdown, logon or logoff [Microsoft Learn: Background Refresh of Group Policy](https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/background-refresh-of-group-policy).

Foreground processing can be synchronous or asynchronous under Fast Logon Optimization; "Always wait for the network at computer startup and logon" forces synchronous behavior, though enabling it globally is discouraged as a blanket troubleshooting measure. Disconnected sign-in with cached credentials can succeed while domain policy retrieval fails, leaving the previous effective state until a later refresh succeeds [Microsoft Learn: Diagnose Discovery, Connectivity, Timing, and Performance](https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/8-diagnose-discovery-timing-performance).

## On-demand refresh

`gpupdate.exe`, `Invoke-GPUpdate`, and GPMC's "Group Policy Update" action on an organizational unit request an out-of-cycle refresh; applications can call `RefreshPolicy`. A server cannot force a client to apply policy on demand — the client performs the pull [Microsoft Learn: Group Policy processing for Windows — trigger Group Policy update](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing).

## Misconceptions and version-dependent behavior

- **"Refresh is exactly every 90 minutes."** The default includes a random 0–30 minute offset; DCs use 5 minutes, and security settings have a separate 16-hour reapply.
- **"A refresh rewrites everything."** Change detection and foreground-only extensions mean many operations are skipped.
- **"gpupdate replaces a restart."** It does not rebuild security tokens or rerun foreground-only extensions such as Software Installation.
- Exact intervals, the 7-second special case and script timing are documented across current and archived sources; treat precise figures as version- and configuration-dependent and verify on the target OS.

## Limitations — What this page does not tell you

This page does not document every refresh-related policy setting, the internal change-detection algorithm per CSE, or `gpupdate` command-line options in full. It does not tell you when a particular machine last refreshed, whether its next refresh will succeed, or whether a specific setting has become effective; use [[gp-results]] and [[gp-troubleshooting]] for that. Slow-link behavior and replication scheduling are environment-specific.

## Related concepts

[[gp-processing]], [[gp-troubleshooting]], [[gp-results]], [[client-side-extensions]], [[gpos-and-effective-configuration]], [[rsop]]
