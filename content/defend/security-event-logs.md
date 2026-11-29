---
title: "Security Event Logs"
section: defend
slug: security-event-logs
aliases: ["Event Log"]
summary: "Security records as observed evidence: which channel holds them, which machine produces them, what retention does to completeness, and why an empty query is not proof of no activity."
evidence: observed
related:
  - windows-auditing
  - windows-audit-policies
  - sacl
  - evidence-source-map
  - common-investigation-errors
  - effective-state-verification
  - microsoft-diagnostic-tools
refs:
  - title: "Get-WinEvent"
    author: "Microsoft (sdwheeler)"
    url: "https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.diagnostics/get-winevent?view=powershell-7.6"
    section: "Description; examples 1-19; -Force/-Oldest; filters"
    date: "2026-08-12"
  - title: "Appendix L — Events to Monitor"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/appendix-l--events-to-monitor"
    section: "Criticality model; default-logging variation; 1102/4612; legacy IDs"
    date: "2025-05-30"
  - title: "Event Logs"
    author: "Microsoft (archived)"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-R2-and-2008/cc722404(v=ws.11)"
    section: "Windows Logs vs Applications and Services Logs; Admin/Operational/Analytic/Debug; XML"
    date: "2013-02-22"
  - title: "Advanced Audit Policy Configuration settings"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/advanced-audit-policy-configuration"
    section: "Event tables by category; event placement; defaults"
    date: "2025-05-29"
  - title: "Fail to enable analytic or debug event log"
    author: "Microsoft Learn Support"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/system-management-components/error-when-enabling-analytic-debug-event-log"
    section: "Direct-channel query restriction; retention; wevtutil commands"
    date: "2026-02-12"
  - title: "wevtutil"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/wevtutil"
    section: "el/gl/sl/qe/epl/al; /rt, /ca, XPath"
    date: "2022-10-26"
  - title: "Advanced security auditing FAQ"
    author: "Microsoft (archived)"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/auditing/advanced-security-auditing-faq"
    section: "DACL vs SACL; global object access auditing; rollback"
    date: "2022-05-24"
  - title: "Describe basic auditing categories - Training | Microsoft Learn"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/training/modules/implement-windows-server-auditing-diagnostics/2-describe-basic-auditing-categories"
    section: "Illustration source"
    date: "n.d."
---

## Overview

Event records are **observed evidence**: they show what a specific computer logged at a specific time, not what policy says should have been logged. Event presence requires a chain of prerequisites — audit policy, a matching object [[sacl]] where relevant, production on the correct machine, an enabled channel, retention that has not overwritten the record, and a collector reading that machine. The policy side is defined canonically at [[windows-auditing]] and [[windows-audit-policies]]; this page covers the records as an audit source.

## Where the records reside

Classic logs are stored as `.evtx` files under `%SystemRoot%\System32\Winevt\Logs`, with archived `.evtx` and ETW `.etl` files, forwarded events in `ForwardedEvents`, and analytic/debug channels under Applications and Services Logs (hidden in Event Viewer until enabled). Logs fall into **Windows Logs** (Application, Security, Setup, System, ForwardedEvents) and **Applications and Services Logs** with Administrative, Operational, Analytic and Debug channels. [Microsoft Learn: Event Logs — channel types (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-R2-and-2008/cc722404(v=ws.11)) `Get-WinEvent` reads classic logs, channels and traces; `wevtutil el/gl/sl/qe/epl/al` enumerates, configures, queries and exports logs, including retention (`/rt`). [Microsoft Learn: wevtutil — parameters](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/wevtutil)

## Where the event is produced

Event location follows the question: Kerberos ticket events 4768/4769 and credential-validation 4776 are written on the authoritative DC; logon events 4624/4625, 4648 and 4634 on the accessed computer; directory access and change events such as 4662 or 5136 only on DCs for objects with SACLs; process creation 4688 and audit-policy change 4719 on the host where the activity occurred. [Microsoft Learn: Advanced Audit Policy Configuration — event tables](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/advanced-audit-policy-configuration) Collecting only from DCs therefore gives an incomplete picture of logon and process activity.

**Figure: The event-generation chain and its suppression points.**
```mermaid
flowchart LR
  A[Audit subcategory enabled] --> B[Object SACL with matching ACE]
  B --> C[Access or logon on the correct host]
  C --> D[Event written: DC or accessed machine]
  D --> E[Channel: Security, System or Operational]
  E --> F[Retention: circular or archived]
  F --> G[Collector: Get-WinEvent / wevtutil]
  G --> H[Analyst reads the event]
  S[4719 policy change; 4612 lost audits; 1102 cleared log] -.-> H
```
A missing SACL stops the chain at B, and a disabled or circular channel can stop it at E–F. The dashed node groups conditions that remove or invalidate records after generation. The diagram explains chain prerequisites, not event semantics.

**Sources:** [Microsoft Learn: Advanced Audit Policy Configuration settings](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/advanced-audit-policy-configuration); [Microsoft Learn: Advanced security auditing FAQ](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/auditing/advanced-security-auditing-faq); [Microsoft Learn: Get-WinEvent](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.diagnostics/get-winevent?view=powershell-7.6); [Microsoft Learn: wevtutil](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/wevtutil).

## Retrieval and completeness

`Get-WinEvent` filters with `FilterHashtable`, `FilterXml` or `FilterXPath` applied at retrieval, which is more efficient than filtering after the fact; `-ComputerName` targets a remote host, `-Force` exposes analytic/debug logs, and `-Oldest` is required for `.etl` and analytic/debug sources. Provider catalogs can be enumerated with `-ListProvider` or `wevtutil gp`. [Microsoft Learn: Get-WinEvent — examples](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.diagnostics/get-winevent?view=powershell-7.6) An enabled analytic/debug channel configured "overwrite as needed" cannot be queried directly even though logging is still occurring; logs must be disabled or exported first. [Microsoft Learn Support: Fail to enable analytic or debug event log](https://learn.microsoft.com/en-us/troubleshoot/windows-server/system-management-components/error-when-enabling-analytic-debug-event-log)

## Misconceptions and version-dependent behavior

- "No event" is not "no activity": event 1102 marks a cleared log, 4612 marks lost queued audit messages, and `CrashOnAuditFail` changes behavior when logging fails.
- Enabling an Object Access subcategory without a matching SACL produces no object-access events; global object access auditing can add a machine-wide SACL, and the effective SACL is the combination. [Microsoft Learn: Advanced security auditing FAQ — DACL vs SACL](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/auditing/advanced-security-auditing-faq)
- Default logging varies by Windows version and edition, and current and legacy event IDs differ; verify with Appendix L and the local provider catalog rather than from memory. [Microsoft Learn: Appendix L — Events to Monitor](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/appendix-l--events-to-monitor)

## Verification / defensive relevance

Before treating a query result as complete, verify the subcategory state with `auditpol /get`, inspect the object SACL, confirm the channel and retention with `wevtutil gl`, and confirm the host that produced the event. Correlate with [[effective-state-verification]] and avoid the mistakes in [[common-investigation-errors]].

## Limitations — What this page does not tell you

This page does not give a complete event-ID reference, SIEM forwarding or correlation design, log analytics, or forensic timeline methodology. It cannot tell you whether events were lost on a machine you did not query, or whether retention removed records before collection. Archived channel documentation and version-scoped behavior must be rechecked against the Windows versions in scope.

## Illustrations

![Event Viewer Security log listing audit events with event details below](assets/img/event-viewer-security-log.png)

**Image source:** [Describe basic auditing categories - Training | Microsoft Learn](https://learn.microsoft.com/en-us/training/modules/implement-windows-server-auditing-diagnostics/2-describe-basic-auditing-categories) — Microsoft. Microsoft Learn documentation image; CC BY 4.0 with attribution to source page.

## Related concepts

[[windows-auditing]], [[windows-audit-policies]], [[sacl]], [[evidence-source-map]], [[common-investigation-errors]], [[effective-state-verification]], [[microsoft-diagnostic-tools]], [[evidence-sources-and-reliability]]
