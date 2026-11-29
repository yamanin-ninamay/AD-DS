---
title: "Group Policy Troubleshooting"
section: gp
slug: gp-troubleshooting
aliases: ["Group Policy Troubleshooting"]
summary: "Group Policy troubleshooting maps a failure to the processing phase that produced it — discovery, authentication, GPO retrieval, GPT retrieval or extension processing — using operational-log events and RSoP evidence."
related:
  - gp-processing
  - gp-results
  - policy-refresh
  - gpos-and-effective-configuration
  - gp-results-tool
  - security-filtering
refs:
  - title: "Applying Group Policy troubleshooting guidance"
    author: "Microsoft Support"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/applying-group-policy-troubleshooting-guidance"
    section: "Common issues and solutions; troubleshooting checklist; ActivityID; GPSvc logging"
    date: "2026-02-12"
  - title: "Diagnose Scope, Precedence, Filtering, and Targeting"
    author: "Microsoft Learn Training"
    url: "https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope"
    section: "Diagnose security filtering, WMI filtering, loopback and site placement"
    date: "2026-08-01"
  - title: "Diagnose Discovery, Connectivity, Timing, and Performance"
    author: "Microsoft Learn Training"
    url: "https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/8-diagnose-discovery-timing-performance"
    section: "DC discovery; processing modes; 60-minute limit"
    date: "2026-08-01"
  - title: "Group Policy processing for Windows"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing"
    section: "How Group Policy processing works; Group Policy refresh"
    date: "2025-06-16"
  - title: "Group Policy Storage"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/group-policy-storage"
    section: "GPC/GPT synchronization; replication"
    date: "2018-05-31"
---

## Overview

Group Policy processing is a pipeline with distinct failure points, so effective troubleshooting is phase-based rather than setting-based. The same symptom — a setting that did not apply — can come from discovery, authentication, GPO retrieval, GPT retrieval, filtering, or a client-side extension. This page describes the evidence each phase leaves; it is not a step-by-step remediation script.

## Architecture of the evidence

The Group Policy operational log divides a processing instance into pre-processing, processing and post-processing phases correlated by a unique **ActivityID**. Events carry a `User` field that distinguishes computer processing (`SYSTEM`) from user processing. `gpresult /h` produces the HTML [[rsop|RSoP]] report for observed data, and verbose GPSvc debug logging (`GPSvcDebugLevel`, `gpsvc.log`) is available for deeper detail [Microsoft Learn: Applying Group Policy troubleshooting guidance](https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/applying-group-policy-troubleshooting-guidance).

| Event | Documented meaning |
|---|---|
| 1129 | Failure due to lack of network connectivity to a DC (for example, LDAP 389 blocked) |
| 1006 | Could not authenticate to AD on a DC (LDAP bind failed) |
| 1030 | Failed to retrieve new Group Policy settings; retry at next refresh |
| 1058 | Failed to read a file (`gpt.ini` / GPT) from a DC — name resolution, FRS/DFSR latency or DFS client state |
| 1053 | Could not resolve the user name; DC replication latency or OU read permissions |
| 1097 | Could not determine the computer account; often a time skew greater than five minutes |
| 4016 / 5016 | CSE processing begin / successful completion |

Event identifiers are version-dependent; always read the full description and Details-tab error code rather than relying on the number alone [Microsoft Learn: Applying Group Policy troubleshooting guidance — common issues](https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/applying-group-policy-troubleshooting-guidance).

## Mapping a symptom to a phase

**No GPOs at all** points to discovery or connectivity: DNS SRV records, site placement, LDAP and SMB reachability, and time synchronization [Microsoft Learn: Diagnose Discovery, Connectivity, Timing, and Performance](https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/8-diagnose-discovery-timing-performance). **Some GPOs missing** points to [[security-filtering|security filtering]] (Read plus Apply Group Policy, Deny overriding Allow, stale token after group change), [[wmi-filtering|WMI filtering]] (false result versus provider error or timeout), link state, or inheritance controls [Microsoft Learn: Diagnose Scope, Precedence, Filtering, and Targeting](https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope). **GPO listed but settings absent** points to GPC/GPT version mismatch or SYSVOL replication latency — settings apply only when the two halves are synchronized [Microsoft Learn: Group Policy Storage](https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/group-policy-storage) — or to a CSE fault shown by 4016/5016. **Correct report, wrong value** points to precedence, contributing sources, or a later direct edit; see [[gpos-and-effective-configuration]].

A "denied GPO" entry in the operational log or [[gp-results-tool|gpresult]] is useful precisely because it states *why* the GPO was excluded. That is the difference between assumed and effective configuration.

## Misconceptions and version-dependent behavior

- **"A GPO is applied if it appears in GPMC."** Appearance shows stored configuration and links, not filtering, replication, CSE success or refresh timing.
- **"WMI filter failure just skips the GPO."** A false query result is a filtering decision; a query error or timeout is a processing failure. Protocol-level behavior for LDAP retrieval failure differs from local evaluation failure and is version/layer-specific.
- **"The GPMC Inheritance tab is authoritative."** It omits site links, security filtering and WMI filtering.
- **"Event ID alone identifies the cause."** Interpret with the full event text, error code, ActivityID and processing context.

## Limitations — What this page does not tell you

This page does not list every event ID, provide `gpupdate` syntax, document DNS/DC Locator internals, or give a remediation procedure for each failure. It does not tell you what caused a failure on a specific machine without that machine's logs and reports, does not enumerate slow-link thresholds per CSE, and does not cover third-party CSEs or MDM/CSP processing. Local and version-specific verification is required.

## Related concepts

[[gp-processing]], [[gp-results]], [[policy-refresh]], [[gpos-and-effective-configuration]], [[gp-results-tool]], [[security-filtering]], [[wmi-filtering]], [[client-side-extensions]]
