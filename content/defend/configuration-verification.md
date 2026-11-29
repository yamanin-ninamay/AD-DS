---
title: "Configuration Verification"
section: defend
slug: configuration-verification
aliases: ["Config Verification"]
summary: "Configuration verification compares the configuration actually stored or effective on a system against an explicit reference, and keeps that comparison distinct from proving what the system enforced."
related:
  - effective-state-verification
  - security-baselines
  - configuration-drift
  - evidence-source-map
  - default-vs-customized
refs:
  - title: "Security baselines guide"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/security/operating-system-security/device-management/windows-security-configuration-framework/windows-security-baselines"
    section: "What is a baseline; baseline principles"
    date: "2025-08-18"
  - title: "Microsoft Security Compliance Toolkit Guide"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/security/operating-system-security/device-management/windows-security-configuration-framework/security-compliance-toolkit-10"
    section: "Policy Analyzer; LGPO; SetObjectSecurity; GPO2PolicyRules"
    date: "2025-08-18"
  - title: "secedit commands"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/secedit"
    section: "Syntax; log files and overwrite behavior; Server Core note"
    date: "2017-10-16"
  - title: "secedit analyze"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/secedit-analyze"
    section: "/db; /cfg; /overwrite; /log; /quiet"
    date: "2017-10-16"
  - title: "Center for Internet Security (CIS) Benchmarks"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/compliance/regulatory/offering-cis-benchmark"
    section: "About CIS; Level 1 and Level 2; FAQ"
    date: "2025-03-21"
  - title: "Group Policy processing for Windows"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing"
    section: "Processing order; filtering; refresh; AD and SYSVOL replication"
    date: "2025-06-16"
---

## Overview

Configuration verification answers the question "does the configuration of this system match the configuration we intend or expect?" It is a **comparison**, not an assertion of effective behavior. The comparison has two sides: a reference (a baseline, a security template, an internal snapshot or the authored GPO) and an observation of stored or effective configuration. [[configuration-drift]] names the divergence this check reveals; this page covers how to perform the check and what it cannot prove.

## Why this exists

"Default" is not "configured", and an authored setting is not an applied one. Environments override defaults, GPOs may not reach a host, and local policy can override or be overridden depending on link order and enforcement. A verification step is the only disciplined way to replace memory and documentation with evidence.

## Technical definition

A **baseline** is a set of recommended settings with explanations of their security implications [Microsoft Learn: Security baselines guide](https://learn.microsoft.com/en-us/windows/security/operating-system-security/device-management/windows-security-configuration-framework/windows-security-baselines). Microsoft ships baselines through the Security Compliance Toolkit (SCT) as GPO backups plus tools — Policy Analyzer, LGPO.exe, SetObjectSecurity.exe and GPO2PolicyRules [Microsoft Learn: Microsoft Security Compliance Toolkit Guide](https://learn.microsoft.com/en-us/windows/security/operating-system-security/device-management/windows-security-configuration-framework/security-compliance-toolkit-10). CIS publishes consensus benchmarks with Level 1 (essential, low disruption) and Level 2 (higher security, possible functionality loss) profiles [Microsoft Learn: CIS Benchmarks](https://learn.microsoft.com/en-us/compliance/regulatory/offering-cis-benchmark). Both describe their baselines as starting points requiring organizational tailoring.

## Where the data lives and how it works

Verification operates on more than one store. Authored GPO settings live in GPC and GPT ([[gpo-storage]]); local security settings live in the local policy store and registry; effective audit state is held in the LSA policy database, distinct from the `Audit.csv` that a client-side extension applies from SYSVOL [Microsoft Learn: AuditPol and Local Security Policy results may differ](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/auditpol-local-security-policy-results-differ). Comparing the wrong pair — for example, a baseline GPO against `secpol.msc` — compares intent against local intent, not against effective state.

The comparison engines are specific. Policy Analyzer compares sets of GPOs, highlights redundant or internally inconsistent settings and differences between versions, compares GPOs against current local policy and registry, and can snapshot a baseline then diff a later snapshot. `secedit /analyze` compares current system settings with a template in an `.sdb` database, optionally importing an `.inf` with `/cfg` or replacing with `/overwrite`, storing results for the Security Configuration and Analysis snap-in [Microsoft Learn: secedit analyze](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/secedit-analyze). `secedit /export` and `/validate` support evidence capture and template checking [Microsoft Learn: secedit commands](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/secedit).

**Figure: Baseline drift verification workflow.**
```mermaid
flowchart TD
  R[Reference: SCT, CIS or internal snapshot] --> C[Comparison engine: Policy Analyzer or secedit analyze]
  O[Observed stored or effective config] --> C
  C --> G[Gap report]
  G --> D[Deployment: GPO or local policy]
  D --> V[Independent verification: RSoP Results, auditpol, named-DC query]
  V -. compliance is not enforcement .-> R
```
The reference and the observation enter the engine independently; the output is a gap report, not a statement of what a host enforced. The dotted return edge marks the central warning: closing a gap does not by itself prove the setting reached the target. Deployment travels through the two GPO paths — AD replication and SYSVOL/DFSR — and the client refresh cycle, which is described as typical rather than guaranteed [Microsoft Learn: Group Policy processing for Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing).

**Sources:** [Microsoft Learn: Microsoft Security Compliance Toolkit Guide](https://learn.microsoft.com/en-us/windows/security/operating-system-security/device-management/windows-security-configuration-framework/security-compliance-toolkit-10); [Microsoft Learn: secedit analyze](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/secedit-analyze); [Microsoft Learn: Group Policy processing for Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing).

## Relationships with other components

Verification sits between [[default-vs-customized]] (is this a default or a deliberate change?), [[security-baselines]] (the reference) and [[configuration-drift]] (the divergence). [[effective-state-verification]] supplies the independent observation that a comparison alone lacks. [[gpo-auditing]] and [[acl-auditing]] supply domain-specific stored observations to compare.

## Concrete example

An organization adopts a baseline GPO for audit settings. Policy Analyzer shows the baseline GPO and the current local policy differ on one subcategory. Running `secedit /analyze` confirms the local store's value, but `auditpol /get /category:*` shows a third value — the effective LSA state — because advanced settings were applied through GPO and legacy category settings were not overridden. Only the effective-state check resolves the discrepancy.

## Common misconceptions

- **A baseline result is not an effective-state assertion.** Policy Analyzer compares GPO sets, local policy and registry; it does not prove a host applied or enforced them.
- **`secedit` logs are overwritten** on each analyze, configure, export or import; rerunning a check can destroy prior evidence [Microsoft Learn: secedit commands — Notes](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/secedit).
- **The `secedit` MMC snap-in is unavailable on Server Core.**
- **Defaults vary by edition and version**; a baseline legend is a starting point, not a universal truth.

## Defensive / administrative relevance

Baseline principles state that a setting is enforced only when it mitigates a contemporary threat without worse operational impact, and that industry-standard baselines are preferred over home-grown ones. Verification should therefore record which reference version was used, which engine produced the comparison, and the time of capture — not just the pass/fail result.

## Verification and investigation

Follow a comparison with independent checks on the target: RSoP Results for policy, `auditpol` for audit state, and a directory query pinned to a named DC for AD settings. Test recommendations in the target environment before production deployment, since high-volume subcategories can crowd out other events and defaults differ.

## Limitations — What this page does not tell you

This page does not declare which baseline is appropriate for an organization, does not provide a complete setting-by-setting mapping, and does not cover offline mounting of `ntds.dit` snapshots. It cannot tell you whether a compiled setting reached a host, whether a GPO was filtered out, or whether an event was generated — those require [[effective-state-verification]] and [[security-event-logs]]. A passing comparison says nothing about hosts not included in the observation.

## Related concepts

[[effective-state-verification]], [[security-baselines]], [[configuration-drift]], [[evidence-source-map]], [[default-vs-customized]], [[gpo-auditing]], [[acl-auditing]], [[configuration-drift-audit]], [[security-policy]], [[source-vs-result]]
