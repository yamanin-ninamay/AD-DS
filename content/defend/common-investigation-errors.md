---
title: "Common Investigation Errors"
section: defend
slug: common-investigation-errors
aliases: ["Investigation Mistakes"]
summary: "Six recurring ways an AD or Windows audit reaches a confident but wrong conclusion: wrong DC, replication latency, cached data, local-versus-domain confusion, scope mistakes and stale logs."
related:
  - evidence-source-map
  - evidence-sources-and-reliability
  - replication
  - sysvol
  - windows-auditing
  - security-event-logs
  - effective-state-verification
refs:
  - title: "Group membership changes do not update over some VPN connections"
    author: "Microsoft Learn Support"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-client/group-policy/group-membership-changes-not-updating-over-some-vpn-connections"
    section: "Cause; security context; Kerberos TGT; Group Policy reporting store; resolution"
    date: "2026-02-12"
  - title: "Diagnose AD replication failures"
    author: "Microsoft Learn Support"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/diagnose-replication-failures"
    section: "Symptoms/causes; repadmin /showrepl analysis; dependencies"
    date: "2026-02-12"
  - title: "dcdiag"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/dcdiag"
    section: "Known tests and blind spots; /s: target"
    date: "2023-11-14"
  - title: "Group Policy processing for Windows"
    author: "Microsoft (Orin-Thomas)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing"
    section: "Order; Enforced/Block Inheritance; filtering; loopback; refresh; AD and SYSVOL replication"
    date: "2025-06-16"
  - title: "AuditPol and Local Security Policy results may differ"
    author: "Microsoft Learn Support"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/auditpol-local-security-policy-results-differ"
    section: "Cause (Audit.csv vs LSA); Resolution"
    date: "2026-02-12"
  - title: "Cached domain logon information"
    author: "Microsoft Learn Support"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/user-profiles-and-logon/cached-domain-logon-information"
    section: "CachedLogonsCount; cached verifier; offline logon limitations"
    date: "2026-02-12"
  - title: "Appendix L — Events to Monitor"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/appendix-l--events-to-monitor"
    section: "Default-logging variation; current vs legacy IDs; 1102/4612"
    date: "2025-05-30"
  - title: "Get-ADTrust"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/powershell/module/activedirectory/get-adtrust?view=windowsserver2025-ps"
    section: "-Server default rules; Notes"
    date: "2016-12-27"
  - title: "Advanced AD DS Management Using Active Directory Administrative Center (Level 200)"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/adac/advanced-ad-ds-management-using-active-directory-administrative-center--level-200-"
    section: "PowerShell History Viewer; trace log; ADWS"
    date: "2025-06-26"
  - title: "Get-WinEvent"
    author: "Microsoft (sdwheeler)"
    url: "https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.diagnostics/get-winevent?view=powershell-7.6"
    section: "Examples; -Force/-Oldest; filter parameters"
    date: "2026-08-12"
---

## Overview

Most false audit conclusions are not caused by a broken tool but by a layer mismatch: the investigator asks about one store, observes another, and treats the output as if it answered the original question. This page catalogs six recurring mismatches — wrong domain controller (DC), replication latency, cached data, local versus domain state, scope confusion and stale logs — and names the check that exposes each. The general method is at [[evidence-and-verification]]; source selection is at [[evidence-source-map]].

## Why this exists

Active Directory Domain Services (AD DS) is replicated, policy is refreshed, logon contexts are created at sign-in, and logs are retained locally. Those properties make correct observations legitimately different from one another. A discrepancy between layers is diagnostic: authored ≠ replicated points to replication or binding; replicated ≠ effective points to filtering, precedence or loopback; effective ≠ observed points to refresh latency, caching or local state. [[evidence-sources-and-reliability]] classifies the observations; this page explains how they get misread.

## 1. Wrong domain controller

"I queried the domain" is not a DC identity. The `ActiveDirectory` PowerShell module derives its default `-Server` from the pipeline object, an AD provider drive, or the domain of the computer running the command; ADUC can be pinned with Change Domain Controller, and ADAC's trace log records the DC actually contacted. [Microsoft Learn: Get-ADTrust — -Server default rules](https://learn.microsoft.com/en-us/powershell/module/activedirectory/get-adtrust?view=windowsserver2025-ps); [Microsoft Learn: ADAC Level 200 — trace log](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/adac/advanced-ad-ds-management-using-active-directory-administrative-center--level-200-) Repeated observations without a pinned target can come from different replicas. The corrective check is to name the target in the finding and re-query a second DC before asserting a forest-wide fact. See [[domain-controllers]] for the role of replicas.

## 2. Replication latency

Directory changes and Group Policy files use **two independent paths**. AD replication is typically under a minute within a site; SYSVOL/DFSR replication is documented at 15 minutes within a site and intersite on a schedule with a 15-minute minimum. Clients then refresh policy on their own cycle, with documented defaults around 90 minutes plus jitter; DCs poll more frequently. These are typical values, not guarantees. [Microsoft Learn: Group Policy processing for Windows — refresh and replication](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing) `repadmin /showrepl` and `/replsum` expose last success/failure per partner, but replication state is not semantic correctness. `dcdiag` adds health tests with documented blind spots: Advertising can pass with KDC port 88 blocked, CutoffServers reports nothing for an unreachable DC, Topology ignores partner availability and schedules, and the tool defaults to the local DC unless `/s:` is specified. [Microsoft Learn: dcdiag — known tests](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/dcdiag); [Microsoft Learn Support: Diagnose AD replication failures](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/diagnose-replication-failures) The corrective check is to test both paths and the client refresh state, not just one directory read. See [[replication]] and [[sysvol]].

## 3. Cached data

A domain-joined host can hold state that is valid locally but stale relative to the directory: cached logon verifiers, the Group Policy reporting store, an access token and Kerberos tickets. `CachedLogonsCount` defaults to 10 (valid range 0–50) and permits logon without DC contact; the verifier is not refreshed when a password changes in the cloud. [Microsoft Learn Support: Cached domain logon information](https://learn.microsoft.com/en-us/troubleshoot/windows-server/user-profiles-and-logon/cached-domain-logon-information) If a user signs in while no DC is reachable, Windows builds the security context from cached information and does not update it until the next sign-in; `whoami /groups` and `gpresult /r` can then both report stale groups. The WMI store behind `gpresult /r` is reporting-only and is **not** the input used to decide which GPOs apply. Lock/unlock may refresh the cache without updating an existing security context or running sessions. A TGT carries group information current at its creation (typically a 10-hour lifetime, renewable up to 10 days), and the TGS uses the TGT rather than re-querying AD; network logons do obtain fresh group data. [Microsoft Learn Support: Group membership changes do not update over some VPN connections](https://learn.microsoft.com/en-us/troubleshoot/windows-client/group-policy/group-membership-changes-not-updating-over-some-vpn-connections) The corrective check is to compare a DC-side directory query, the current token and ticket times, and to obtain a fresh sign-in where the question is about a running session.

## 4. Local versus domain state

`secpol.msc` edits and displays the **local GPO**, not the effective audit policy; GPO-delivered advanced settings are written to `Audit.csv` in SYSVOL and applied later by a client-side extension, so the two views can differ by design. `auditpol /get /category:*` is the supported way to read the defined (effective) audit settings. [Microsoft Learn Support: AuditPol and Local Security Policy results may differ](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/auditpol-local-security-policy-results-differ) The same split applies to user rights and security options: `Secedit.sdb` retains configuration history, so settings can **tattoo** — persist after the defining GPO stops defining them — and registry/file ACLs persist until changed. "Not configured" therefore does not mean "reverted". Domain GPOs at site/domain/OU level can override local settings, while enforcement and link order decide which wins. See [[security-policy]], [[local-security-policy]] and [[security-settings-engine]]. The corrective check is to attribute each value to local GPO, domain GPO, template or direct edit before calling it effective; [[effective-state-verification]] treats that attribution explicitly.

## 5. Scope confusion

Scope errors come in two forms. For Group Policy, a link is not an application: security filtering applies to the whole GPO, WMI filters are evaluated on the destination computer, Enforced beats lower-level overrides, Block Inheritance is overridden by Enforced links, and loopback Replace discards the user's normal GPO list while Merge appends computer-side GPOs. [Microsoft Learn: Group Policy processing for Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing) For delegation, the Delegation of Control Wizard grants at the selected container **and all descendants**, while SDProp resets protected principals to the AdminSDHolder descriptor and `adminCount` residue can block later inheritance. The corrective check is to state the container, the principal and the processing mode in the finding, then verify with a scope-appropriate source rather than extrapolating from one object.

## 6. Stale or incomplete logs

Event absence is weak evidence unless the generation chain is intact: subcategory enabled, matching [[sacl]] where object access is involved, event written on the authoritative machine, channel enabled, log not overwritten or cleared, and collector reading that machine. Most logs use circular retention; event 1102 indicates the audit log was cleared, 4612 indicates queued audit messages were lost, and an enabled analytic/debug channel with "overwrite as needed" can refuse direct queries while logging continues. Appendix L warns that default logging varies by version and edition and that current and legacy event IDs differ. [Microsoft Learn: Get-WinEvent — examples and -Force](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.diagnostics/get-winevent?view=powershell-7.6); [Microsoft Learn: Appendix L — Events to Monitor](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/appendix-l--events-to-monitor) The corrective check is to verify retention, channel state and host identity, and to use documented event catalogs before concluding that activity did not occur. See [[security-event-logs]] and [[windows-audit-policies]].

## Defensive / administrative relevance

Write findings as "claim — source — target — time — prerequisites — limitation". Make the negative claims carry the heaviest proof burden. Corroborate a directory observation with an effective-state result and a runtime observation when the finding will drive a change.

## Limitations — What this page does not tell you

This page does not provide repair runbooks, exact refresh timers for a specific environment, event-ID tables, or a complete list of every way a tool can mislead. It cannot tell you which DC your tools selected, whether a cached verifier is currently in use, or whether a particular log was cleared before collection. Several cited documents are archived or version-scoped; verify command availability, defaults and event IDs against the Windows versions in scope.

## Related concepts

[[evidence-source-map]], [[evidence-sources-and-reliability]], [[replication]], [[sysvol]], [[windows-auditing]], [[security-event-logs]], [[effective-state-verification]], [[domain-controllers]], [[security-policy]], [[configuration-drift-audit]]
