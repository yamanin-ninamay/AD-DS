---
title: "Security Baselines"
section: defend
slug: security-baselines
aliases: ["Security Compliance Toolkit", "CIS Benchmark"]
summary: "Recommended reference sets of security settings and the comparison tools that use them, with the distinction between baseline compliance and effective enforcement on a host."
related:
  - configuration-drift-audit
  - configuration-drift
  - default-vs-customized
  - configuration-verification
  - security-policy
  - effective-state-verification
  - microsoft-diagnostic-tools
refs:
  - title: "Security baselines guide"
    author: "Microsoft (officedocspr5)"
    url: "https://learn.microsoft.com/en-us/windows/security/operating-system-security/device-management/windows-security-configuration-framework/windows-security-baselines"
    section: "What is a baseline; baseline principles; where to get"
    date: "2025-08-18"
  - title: "Microsoft Security Compliance Toolkit Guide"
    author: "Microsoft (officedocspr5)"
    url: "https://learn.microsoft.com/en-us/windows/security/operating-system-security/device-management/windows-security-configuration-framework/security-compliance-toolkit-10"
    section: "What is the SCT; Policy Analyzer; LGPO; SetObjectSecurity; GPO2PolicyRules"
    date: "2025-08-18"
  - title: "Center for Internet Security (CIS) Benchmarks"
    author: "Microsoft (briasmitatms)"
    url: "https://learn.microsoft.com/en-us/compliance/regulatory/offering-cis-benchmark"
    section: "About CIS; Level 1/2 profiles; FAQ (starting point)"
    date: "2025-03-21"
  - title: "secedit analyze"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/secedit-analyze"
    section: "Syntax; /db; /cfg; /overwrite; /log; /quiet"
    date: "2017-10-16"
  - title: "secedit commands"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/secedit"
    section: "Parameters; log overwrite behavior; Server Core note"
    date: "2017-10-16"
---

## Overview

A security baseline is a set of recommended settings with explanations of their security implications. It is a **reference**, not a description of any particular machine: comparison against a baseline measures drift, not effective behavior. Microsoft's Security Compliance Toolkit (SCT) and the CIS Benchmarks are the two most commonly referenced families; the auditing use of a baseline is developed at [[configuration-drift-audit]].

## Why this exists

"Is this host configured the way we intend?" cannot be answered from a single tool because security settings arrive from OS defaults, direct local edits, local GPO, site/domain/OU GPOs, templates processed by `secedit`, and — where used — MDM/CSP. A baseline supplies a stable comparison point across that mixture. [[default-vs-customized]] explains why a documented default is not proof of current state.

## Where the reference lives

Microsoft SCT ships downloadable baselines as GPO backups plus tools: **Policy Analyzer**, **LGPO.exe**, **SetObjectSecurity.exe** and **GPO2PolicyRules**. Baselines are published for Windows 11, Windows 10, Windows Server 2016/2019/2022/2025, Office and Edge. [Microsoft Learn: Security Compliance Toolkit Guide](https://learn.microsoft.com/en-us/windows/security/operating-system-security/device-management/windows-security-configuration-framework/security-compliance-toolkit-10) CIS publishes consensus benchmarks with **Level 1** (essential, low-disruption) and **Level 2** (higher security, possible functionality loss) profiles covering products including Windows 11 and Windows Server 2022. Both organizations describe their recommendations as starting points requiring organizational tailoring. [Microsoft Learn: CIS Benchmarks](https://learn.microsoft.com/en-us/compliance/regulatory/offering-cis-benchmark)

## How baselines are used in an audit

- **Set-to-set comparison** — Policy Analyzer compares GPO sets, surfaces redundant or internally inconsistent settings, and shows differences between versions or sets.
- **Set-to-host comparison** — Policy Analyzer and `secedit /analyze` compare a reference against current local policy and registry settings; `secedit /analyze` reads a template stored in an `.sdb` database, optionally importing a `.inf` with `/cfg` or replacing stored data with `/overwrite`. [Microsoft Learn: secedit analyze — syntax](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/secedit-analyze)
- **Snapshot-and-diff** — a baseline can be snapshotted and a later snapshot compared, which is the basis of drift detection rather than a one-time compliance check.
- **Capture and validation** — `secedit /export` and `/validate` support evidence capture and template checking; `/mergedpolicy` merges domain and local policy for export.

Microsoft's baseline principles state that a setting is enforced only when it mitigates a contemporary threat without a worse operational impact, and that defaults are enforced only when non-administrators could set them insecurely or administrators are likely to choose poorly. [Microsoft Learn: Security baselines guide — baseline principles](https://learn.microsoft.com/en-us/windows/security/operating-system-security/device-management/windows-security-configuration-framework/windows-security-baselines)

## Misconceptions

- **Baseline-compliant ≠ effective.** A comparison does not prove the setting reached the target, won precedence, or is enforced after filtering; independent verification uses [[effective-state-verification]] and [[rsop-and-policy-results]].
- **The tools are not interchangeable.** `gpresult` shows which policy applied; `secedit /export` shows a database snapshot; `whoami /all` shows one token; audit policy requires its own effective-state check. [[security-policy]] separates the local store from domain-delivered settings.
- **Evidence can be destroyed by rerunning a check.** `secedit` logs are overwritten on each analyze/configure/export/import operation, and the MMC snap-in is unavailable on Server Core. [Microsoft Learn: secedit commands — Remarks](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/secedit)

## Verification / defensive relevance

Record the baseline publisher, version and profile, the comparison tool and its arguments, the host or GPO set compared, and the retrieval time. Preserve logs and snapshots before rerunning an analysis. Treat any deviation as a question to attribute — replication, filtering, precedence, local override or tattooing — rather than as a conclusion about enforcement.

## Limitations — What this page does not tell you

This page does not reproduce baseline settings, provide CIS profile content, certify a baseline for a specific organization, or give deployment runbooks. It cannot tell you whether a host applied a setting or whether a token reflects it; version and edition defaults must be verified locally. Archived or version-scoped documentation should be rechecked against the Windows versions in scope.

## Related concepts

[[configuration-drift-audit]], [[configuration-drift]], [[default-vs-customized]], [[configuration-verification]], [[security-policy]], [[effective-state-verification]], [[microsoft-diagnostic-tools]], [[windows-audit-policies]], [[evidence-source-map]]
