---
title: "Configuration Drift Auditing"
section: defend
slug: configuration-drift-audit
aliases: ["Drift Audit"]
summary: "The auditing and verification angle on configuration drift: comparing an intended reference to stored, effective and observed state, then attributing the difference to a cause."
related:
  - configuration-drift
  - security-baselines
  - configuration-verification
  - effective-state-verification
  - evidence-source-map
  - gp-results
  - default-vs-customized
refs:
  - title: "Security baselines guide"
    author: "Microsoft (officedocspr5)"
    url: "https://learn.microsoft.com/en-us/windows/security/operating-system-security/device-management/windows-security-configuration-framework/windows-security-baselines"
    section: "What is a baseline; baseline principles; where to get"
    date: "2025-08-18"
  - title: "Microsoft Security Compliance Toolkit Guide"
    author: "Microsoft (officedocspr5)"
    url: "https://learn.microsoft.com/en-us/windows/security/operating-system-security/device-management/windows-security-configuration-framework/security-compliance-toolkit-10"
    section: "Policy Analyzer; LGPO; baseline components"
    date: "2025-08-18"
  - title: "secedit commands"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/secedit"
    section: "Parameters; log overwrite behavior; Server Core note"
    date: "2017-10-16"
  - title: "Group Policy processing for Windows"
    author: "Microsoft (Orin-Thomas)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing"
    section: "Processing order; filtering; loopback; refresh; AD and SYSVOL replication"
    date: "2025-06-16"
  - title: "Get-GPResultantSetOfPolicy"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/powershell/module/grouppolicy/get-gpresultantsetofpolicy?view=windowsserver2025-ps"
    section: "Description; examples; Notes (logging results only)"
    date: "2016-12-20"
  - title: "AuditPol and Local Security Policy results may differ"
    author: "Microsoft Learn Support"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/auditpol-local-security-policy-results-differ"
    section: "Cause; Resolution"
    date: "2026-02-12"
---

## Overview

Configuration drift is divergence between intended configuration and observed effective state over time; its mechanism and canonical definition are at [[configuration-drift]]. This page covers only the *auditing angle*: how the divergence is measured, which layer each comparison tool reads, and how the cause is attributed. A drift result is a comparison between two observations, not a statement that a setting is enforced.

## Why this exists

An environment can be compliant with a reference document and still not enforce the setting on a host: the GPO may not have replicated through SYSVOL, a higher-precedence GPO may have won, security filtering may have excluded the host, a local setting may tattoo, or a user's token may predate a rights change. [[security-baselines]] supplies the reference; this page supplies the method for turning a gap into an explained finding.

## Where the compared data lives

A drift check has at least two sides. The **reference** may be a Microsoft SCT baseline GPO backup, a CIS benchmark profile, or an internally captured snapshot. The **current state** exists at several layers: stored intent in directory attributes and SYSVOL GPT files; staged/applied security settings in `Secedit.sdb` and the RSoP store; enforced state in the LSA policy database, object security descriptors and service database; and runtime state in tokens, tickets and event logs. [[configuration-verification]] and [[effective-state-verification]] describe those layers in detail.

## How the comparison works

Policy Analyzer compares sets of GPOs, highlights redundant or internally inconsistent settings, compares GPOs against current local policy and registry settings, and can snapshot a baseline and diff a later snapshot. `secedit /analyze` compares current system settings with a template stored in an `.sdb` database, optionally importing a `.inf` with `/cfg` or replacing stored data with `/overwrite`; results are viewable in the Security Configuration and Analysis snap-in. `secedit /export` and `/validate` support evidence capture and template checking. [Microsoft Learn: Security Compliance Toolkit Guide — Policy Analyzer and LGPO](https://learn.microsoft.com/en-us/windows/security/operating-system-security/device-management/windows-security-configuration-framework/security-compliance-toolkit-10); [Microsoft Learn: secedit commands](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/secedit) Microsoft frames baselines as starting points that require organizational tailoring, and enforces a setting only when it mitigates a contemporary threat without worse operational impact. [Microsoft Learn: Security baselines guide — baseline principles](https://learn.microsoft.com/en-us/windows/security/operating-system-security/device-management/windows-security-configuration-framework/windows-security-baselines)

## Attributing a difference

Once a gap exists, the auditing task is to locate the layer where it appeared:

1. **Authored ≠ replicated** — check AD replication and the SYSVOL/DFSR path separately; the two are independent, and client refresh runs on its own cycle. [Microsoft Learn: Group Policy processing for Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing)
2. **Replicated ≠ effective** — check link order, Enforced and Block Inheritance, security and WMI filtering, loopback, and whether the setting came from the local GPO. RSoP Results and `Get-GPResultantSetOfPolicy` report logging-mode results only; Modeling is a simulation and excludes local GPOs. See [[rsop-and-policy-results]] and [[gp-results]]. [Microsoft Learn: Get-GPResultantSetOfPolicy — Notes](https://learn.microsoft.com/en-us/powershell/module/grouppolicy/get-gpresultantsetofpolicy?view=windowsserver2025-ps)
3. **Effective ≠ observed** — check policy refresh timing, cached credentials and token staleness; `secpol.msc` shows local audit policy while `auditpol /get` reports the effective state. [Microsoft Learn Support: AuditPol vs Local Security Policy](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/auditpol-local-security-policy-results-differ)
4. **Still different** — check tattooing: security settings and registry/file ACLs can persist after the defining policy disappears, so "Not configured" is not the same as "reverted".

## Misconceptions

- A baseline comparison says nothing about whether a setting reached the target or is enforced after filtering.
- `dsacls`-style descriptor dumps and ACL exports are configured evidence; they are not a simulation of token evaluation.
- A passing health test is not proof of semantic correctness; `repadmin` shows replication state, not whether the intended value is right.
- `secedit` logs (`scesrv.log`, `.log`) are overwritten on each analyze/configure/export/import operation, so rerunning a check can destroy prior evidence; the MMC snap-in is unavailable on Server Core. [Microsoft Learn: secedit commands — Remarks](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/secedit)

## Defensive / administrative relevance

Fix the reference version, scope and retrieval time before capturing evidence. Keep each snapshot as an artifact, compare like with like, and verify any attributed cause with a second source at a different layer. Treat [[default-vs-customized]] questions explicitly: a deviation from a baseline is not necessarily a deviation from the environment's intended design.

## Limitations — What this page does not tell you

This page does not define the drift concept itself, supply remediation steps, provide CIS profile content, or certify any baseline as appropriate for your environment. It cannot tell you which GPO won on a host you did not query, or whether a setting tattooed before the snapshot was taken. Version-dependent defaults and archived tool documentation must be verified against the Windows versions in scope.

## Related concepts

[[configuration-drift]], [[security-baselines]], [[configuration-verification]], [[effective-state-verification]], [[evidence-source-map]], [[gp-results]], [[default-vs-customized]], [[common-investigation-errors]], [[windows-audit-policies]]
