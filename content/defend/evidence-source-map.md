---
title: "Evidence Source Map"
section: defend
slug: evidence-source-map
aliases: ["Question-to-Evidence Map"]
summary: "A hub mapping each investigative question type to the evidence source that can answer it, the layer that source reveals, and the limitation that prevents a single observation from being conclusive."
related:
  - evidence-and-verification
  - evidence-sources-and-reliability
  - source-vs-result
  - common-investigation-errors
  - effective-state-verification
  - windows-auditing
  - microsoft-diagnostic-tools
refs:
  - title: "Group Policy Modeling and Results in Windows"
    author: "Microsoft (Orin-Thomas)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results"
    section: "Modeling vs Results; permissions; local GPO caveat; gpresult"
    date: "2024-04-16"
  - title: "AuditPol and Local Security Policy results may differ"
    author: "Microsoft Learn Support"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/auditpol-local-security-policy-results-differ"
    section: "Cause (Audit.csv vs LSA); Resolution (auditpol /get /category:*)"
    date: "2026-02-12"
  - title: "Get-WinEvent"
    author: "Microsoft (sdwheeler)"
    url: "https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.diagnostics/get-winevent?view=powershell-7.6"
    section: "Description; examples 1-19; -Force/-Oldest; filter parameters"
    date: "2026-08-12"
  - title: "Advanced Audit Policy Configuration settings"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/advanced-audit-policy-configuration"
    section: "Categories/subcategories; event placement; defaults and volume"
    date: "2025-05-29"
  - title: "dcdiag"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/dcdiag"
    section: "Known tests; blind spots; /s: target"
    date: "2023-11-14"
  - title: "Microsoft Security Compliance Toolkit Guide"
    author: "Microsoft (officedocspr5)"
    url: "https://learn.microsoft.com/en-us/windows/security/operating-system-security/device-management/windows-security-configuration-framework/security-compliance-toolkit-10"
    section: "Policy Analyzer; LGPO; baseline components"
    date: "2025-08-18"
  - title: "Get-ADTrust"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/powershell/module/activedirectory/get-adtrust?view=windowsserver2025-ps"
    section: "Description; -Server default rules; Notes"
    date: "2016-12-27"
---

## Overview

An investigation usually fails because a source answers a different question than the one asked, not because the source is broken. This page is the lookup hub: for each common question type it names the evidence source that addresses the question, the layer that source exposes, and the limitation that makes a single observation insufficient. The mechanisms behind each answer live on canonical pages — for example [[effective-permissions]], [[rsop]], [[windows-auditing]] and [[configuration-drift]] — and are not redefined here. [Microsoft Learn: Group Policy Modeling and Results in Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results)

## Why this exists

Active Directory Domain Services (AD DS) evidence is distributed across stores: directory attributes in `ntds.dit` on each domain controller (DC), Group Policy Template files in SYSVOL, the LSA policy database and `Secedit.sdb` on each host, object security descriptors, access tokens and tickets in memory, and events in channels. No interface spans all of them: a GPO editor shows authored intent, a directory query one replica, RSoP a calculation, and an event an observation on one machine. [[evidence-and-verification]] supplies the method; this table the source selection.

## How to read the map

State the proposition first — "this value is stored on this DC", "this setting will apply on this host", or "this event occurred on this machine" — then choose the row whose output type matches. Four layers are used: **stored/authored**, **replicated-on-a-named-DC**, **calculated/effective** and **observed/runtime** ([[source-vs-result]]; [[evidence-sources-and-reliability]]). Corroborate high-stakes claims in two layers; a discrepancy between layers is diagnostic. For example, `secpol.msc` shows the local GPO, while `auditpol /get` reports LSA-enforced state. [Microsoft Learn Support: AuditPol and Local Security Policy results may differ](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/auditpol-local-security-policy-results-differ)

## The map

| Question type | Correct evidence source | What it shows | Limitations |
|---|---|---|---|
| What value is literally stored on an AD object? | ADUC Attribute Editor, [[adsi-edit]], `Get-ADObject -Properties *` with explicit `-Server` | Raw attribute values on the queried DC's replica | One replica only; ADWS required for ADAC/module; GUI display cap and client-side filtering |
| Is directory state consistent across DCs? | `repadmin /showrepl`, `/replsum`, `/csv`; `dcdiag /e /s:<DC>` | Last success/failure, latency, connectivity, role and DNS health | Replication state is not semantic correctness; several `dcdiag` tests have documented blind spots [Microsoft Learn: dcdiag — known tests](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/dcdiag) |
| What rights are explicitly on an object? | `dsacls "<DN>" /A`, `Get-Acl` on the AD drive, ADUC Security -> Advanced | ACEs, owner, SACL and inheritance flags in the descriptor | `dsacls` output is unsorted; a descriptor is not a token evaluation; schema defaults may be implicit |
| What effective rights does one principal have on one object? | ADUC Advanced Security Settings -> Effective Permissions | A calculated result for that principal/object pair | Per-object and per-principal; not the live logon token; must be repeated over scope |
| Which GPOs are linked to a container? | [[gpmc]] links, link order, Enforced, Block Inheritance, security/WMI filters | Authored intent and scope of management | A link is not an application; filtering and loopback can change the result |
| What *would* apply to a hypothetical user or computer? | GPMC Group Policy Modeling (planning mode) | Simulated net effect, winning GPO and precedence | Calculated on a DC; excludes local GPOs; requires Modeling permission [Microsoft Learn: Modeling and Results](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results) |
| What *actually* applied to a host or user? | GPMC Group Policy Results, `gpresult /h|/r`, `Get-GPResultantSetOfPolicy` | Applied settings, winning GPO, denied GPOs | Results permission or local admin required; reporting store can lag; the cmdlet is logging-mode only |
| Why has a GPO not reached a host? | AD replication status + SYSVOL/DFSR status + client refresh timing | Two independent replication paths and refresh cycles | Typical timings are not guarantees; some extensions process only in the foreground |
| Is a setting domain-controlled or local? | GPMC Results (Winning GPO) versus `secedit /export`, LGPO export and the local GPO | Attribution and local override | Modeling ignores local GPOs; security settings can tattoo |
| What is the effective audit configuration? | `auditpol /get /category:*`, `/list /subcategory:*` | LSA-enforced subcategory state | `secpol.msc` shows only the local GPO; basic and advanced policy do not merge cleanly [Microsoft Learn Support: AuditPol vs Local Security Policy](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/auditpol-local-security-policy-results-differ) |
| Why are no object-access events appearing? | Audit subcategory + object SACL + schema `searchFlags` bit 8 + channel retention | The complete event-generation chain | Every link can suppress events; DS Access events occur only on DCs |
| What is in the Security or operational logs? | Event Viewer, `Get-WinEvent` filters, archived `.evtx`, `ForwardedEvents` | Chronological events from the machine that produced them | Circular overwrite, clearing (1102), lost audits (4612), wrong-host collection [Microsoft Learn: Get-WinEvent](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.diagnostics/get-winevent?view=powershell-7.6) |
| Is a host baseline-compliant? | SCT baselines, Policy Analyzer, `secedit /analyze`, LGPO export | Drift versus a reference set | Baseline comparison is not an effective-state assertion; `secedit` logs are overwritten on rerun [Microsoft Learn: Security Compliance Toolkit Guide](https://learn.microsoft.com/en-us/windows/security/operating-system-security/device-management/windows-security-configuration-framework/security-compliance-toolkit-10) |

**Figure: Selecting an evidence source by question layer.**
```mermaid
flowchart TD
  A[Question about AD DS or a host] --> B{Which layer is asserted?}
  B -->|stored| C[Directory query or GPO editor: one source]
  B -->|replicated| D[repadmin / dcdiag on a named DC]
  B -->|calculated| E[RSoP Results, effective permissions, resultant PSO]
  B -->|observed| F[whoami, auditpol, event channels]
  C --> G[Record target, time, privilege, scope]
  D --> G
  E --> G
  F --> G
  G --> H[Corroborate across two layers]
```
The branches are output types, not competing tools. Stored and replicated answers describe data; calculated answers describe what a documented engine derives; observed answers describe what a host or logon session actually did. The final node is the discipline described at [[evidence-sources-and-reliability]]: every finding is qualified by its binding target, retrieval time, privilege context and scope.

**Sources:** [Microsoft Learn: Group Policy Modeling and Results in Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results); [Microsoft Learn Support: AuditPol and Local Security Policy results may differ](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/auditpol-local-security-policy-results-differ); [Microsoft Learn: dcdiag](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/dcdiag); [Microsoft Learn: Get-WinEvent](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.diagnostics/get-winevent?view=powershell-7.6).

## Domain-specific decision rules

- **Directory questions** bind to a named DC and name the partition; health checks use [[microsoft-diagnostic-tools]].
- **Group Policy questions** separate authored links ([[gpo-auditing]]), simulated effect ([[gp-modeling]]) and observed effect ([[gp-results]]); refresh timing belongs in the finding.
- **Windows security questions** distinguish GPO-delivered settings, the local [[security-policy]] database and runtime token state; see [[windows-audit-policies]].
- **Event questions** verify the generation chain before treating absence as negative ([[security-event-logs]]).

## Common misconceptions

- "I queried the domain" is not a DC identity; tool binding follows locator rules unless a target is pinned.
- A GUI display is not necessarily a server-side result: [[adac]]-style views can filter on the client and cap displayed objects.
- A baseline report is a comparison, not proof that a setting was applied or enforced.
- Modeling and Results are different RSoP modes; neither substitutes for the other.

## Defensive / administrative relevance

Record the question, exact source, binding target, retrieval time, privilege context, scope, prerequisites verified, and limitations for each finding. Corroborate with a directory query, an effective-state engine and a runtime observation when the claim matters. Negative findings are the least reliable because each link in the generation or query chain must be proven.

## Limitations — What this page does not tell you

This page does not define RSoP, security descriptors, access-check evaluation or event internals — those have canonical pages. It gives no repair runbooks, no complete tool catalog, no event-ID reference and no command syntax beyond documented diagnostic examples. It cannot establish which DC your environment actually selected, whether your logs were cleared before collection, or whether a baseline applies to your organization; those must be verified in the target environment. Version-dependent defaults and archived documentation must be rechecked against the operating systems in scope.

## Related concepts

[[evidence-and-verification]], [[evidence-sources-and-reliability]], [[source-vs-result]], [[common-investigation-errors]], [[effective-state-verification]], [[windows-auditing]], [[microsoft-diagnostic-tools]], [[gpo-auditing]], [[configuration-drift]]
