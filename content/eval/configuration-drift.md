---
title: "Configuration Drift"
section: eval
slug: configuration-drift
aliases: ["Drift"]
summary: "Configuration drift is divergence between an intended or previously observed configuration and the current effective state; it is a comparison over time, not a single tool's finding."
evidence: observed
related:
  - configuration-drift-audit
  - default-vs-customized
  - security-baselines
  - effective-state
  - configuration-verification
  - evidence-and-verification
refs:
  - title: "Security baselines guide"
    author: "Microsoft Learn (officedocspr5)"
    url: "https://learn.microsoft.com/en-us/windows/security/operating-system-security/device-management/windows-security-configuration-framework/windows-security-baselines"
    section: "What is a baseline; baseline principles"
    date: "2025-08-18"
  - title: "Microsoft Security Compliance Toolkit Guide"
    author: "Microsoft Learn (officedocspr5/odocspr)"
    url: "https://learn.microsoft.com/en-us/windows/security/operating-system-security/device-management/windows-security-configuration-framework/security-compliance-toolkit-10"
    section: "Policy Analyzer; snapshot diff; LGPO; SetObjectSecurity"
    date: "2025-08-18"
  - title: "secedit analyze"
    author: "Microsoft Learn (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/secedit-analyze"
    section: "Syntax; /db; /cfg; /overwrite; /log"
    date: "2017-10-16"
  - title: "secedit commands"
    author: "Microsoft Learn (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/secedit"
    section: "Parameters; log overwrite behavior; Server Core note"
    date: "2017-10-16"
  - title: "Group Policy processing for Windows"
    author: "Microsoft (Orin-Thomas)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing"
    section: "Refresh; filtering; replication; persistence"
    date: "2025-06-16"
---

## Overview

Configuration drift is the difference between a reference — a documented baseline, an approved GPO set, or a prior snapshot — and the configuration or effective state observed later. This is the canonical page for the concept. [[configuration-drift-audit]] addresses the auditing workflow; [[security-baselines]] describes reference material; [[default-vs-customized]] explains why product defaults are poor references. Drift is measured against a chosen reference, so a finding must always name that reference.

## Why this exists

Domain state changes for legitimate reasons (new GPOs, delegation changes, software installs) and for illegitimate ones (manual edits, incomplete rollbacks, stale replicas). Without a comparison against a reference, an administrator sees only current values and cannot tell whether a security decision still holds. Microsoft's baseline guidance presents baselines as starting points that require tailoring; a comparison to them detects divergence, not correctness for a specific environment [Microsoft Learn: Security baselines guide](https://learn.microsoft.com/en-us/windows/security/operating-system-security/device-management/windows-security-configuration-framework/windows-security-baselines).

## Technical definition

Three comparisons are often called "drift" and must be separated:

| Comparison | Reference | Tooling example | Evidence layer |
|---|---|---|---|
| Authored vs baseline | SCT/CIS or internal GPO set | Policy Analyzer, GPO backups | Configured vs recommended |
| Stored vs observed | Directory/GPO value at time T vs host state now | `secedit /export`, `auditpol /get`, registry inspection | Configured vs observed |
| Snapshot vs later snapshot | Captured state at time T | Policy Analyzer snapshots, exported templates | Observed over time |

None of these alone establishes whether a setting reached a machine through filtering and precedence; that requires [[policy-evaluation]] and [[effective-state]]. A baseline comparison says nothing about whether a GPO was applied on a specific host.

## How drift occurs

- **Manual change:** a direct edit to a preference location or local policy persists until a refresh rewrites it; see [[direct-vs-policy-configuration]].
- **Tattooing:** security settings and preferences persist after the GPO that created them is removed or unlinked; see [[security-settings-engine]].
- **Scope and filtering changes:** altering a link, security filter or WMI filter changes which hosts receive a value without changing the GPO's settings.
- **Replication and refresh timing:** GPC and GPT replicate independently, and clients refresh on their own schedule, so two hosts can temporarily disagree [Microsoft Learn: Group Policy processing — refresh and replication](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing).
- **Protected-object reset:** AdminSDHolder/SDProp periodically reapplies a descriptor to protected principals, reversing local ACL changes; see [[admin-sdholder-and-protected-objects]].
- **Membership and token staleness:** directory membership changes do not rewrite existing tokens; see [[group-membership-resolution]].

## Detection method

Microsoft's Security Compliance Toolkit ships Policy Analyzer, LGPO.exe, SetObjectSecurity.exe and GPO2PolicyRules [Microsoft Learn: Microsoft Security Compliance Toolkit Guide](https://learn.microsoft.com/en-us/windows/security/operating-system-security/device-management/windows-security-configuration-framework/security-compliance-toolkit-10). Policy Analyzer compares sets of GPOs, highlights redundant or inconsistent settings, compares GPOs against current local policy and registry state, and can snapshot a baseline then diff a later snapshot. `secedit /analyze` compares the current system with a template stored in an `.sdb` database, optionally importing an `.inf` with `/cfg` [Microsoft Learn: secedit analyze — syntax](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/secedit-analyze). Results are stored in the database and viewed in the Security Configuration and Analysis snap-in.

Two procedural cautions matter for evidence quality. `secedit` logs are **overwritten** on each analyze/configure/export/import, so earlier evidence can be destroyed by rerunning a check; and the snap-in is unavailable on Server Core [Microsoft Learn: secedit commands — remarks](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/secedit). Capture output before rerunning. [[evidence-and-verification]] gives the general discipline of naming source, target, time and prerequisites for every finding.

## Concrete example

A baseline GPO sets a user-rights assignment. Policy Analyzer shows the GPO value unchanged from the approved set, but `secedit /export` on one host shows a different setting because a local security template was applied earlier and tattooed the database. The drift is real at the host layer but invisible in the authored layer — the reason a comparison must name its layer.

## Common misconceptions

- **"Drift means someone changed a GPO."** The GPO may be unchanged while the host diverged through local state, refresh timing or tattooing.
- **"A baseline-compliant report proves compliance in force."** It tests conformance to a reference, not application after filtering (see [[default-vs-customized]]).
- **"One snapshot is a trend."** Drift is inherently comparative over time.
- **"The tool's default comparison is authoritative."** Baselines from Microsoft and CIS are starting points requiring tailoring.

## Defensive / administrative relevance

Treat drift detection as a change-control signal: record the reference, capture evidence with explicit targets and timestamps, then investigate the layer that diverged using [[configuration-verification]] and [[gpo-auditing]]. [[configuration-drift-audit]] covers recurring comparison and reporting.

## Limitations — What this page does not tell you

This page does not publish baseline values, provide a complete Policy Analyzer or `secedit` command reference, or decide which divergence is acceptable in an environment. It does not tell you *why* a difference appeared; attribution requires event history, change records and host observation. Baseline content, tool availability and some `secedit` behavior are version-dependent and must be verified in the deployed environment.

## Related concepts

[[configuration-drift-audit]], [[default-vs-customized]], [[security-baselines]], [[effective-state]], [[configuration-verification]], [[evidence-and-verification]], [[gpo-auditing]], [[security-settings-engine]], [[policy-evaluation]], [[direct-vs-policy-configuration]]
