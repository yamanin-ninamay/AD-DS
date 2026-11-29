---
title: "Effective State Verification"
section: defend
slug: effective-state-verification
aliases: ["Effective State Check"]
summary: "Effective state verification establishes what a host or logon session actually applied or used, distinguishing calculated results from observed runtime evidence and accounting for cached credentials and token staleness."
related:
  - effective-state
  - configuration-verification
  - gp-results
  - gp-modeling
  - security-tokens
refs:
  - title: "Group Policy Modeling and Results in Windows"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results"
    section: "Modeling vs Results; permissions; local GPO caveat; gpresult"
    date: "2024-04-16"
  - title: "whoami"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/whoami"
    section: "Syntax; /all, /groups, /priv, /claims"
    date: "2025-05-23"
  - title: "Group membership changes do not update over some VPN connections"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-client/group-policy/group-membership-changes-not-updating-over-some-vpn-connections"
    section: "Cause; cached context; TGT details; GP reporting; workarounds"
    date: "2026-02-12"
  - title: "Cached domain logon information"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/user-profiles-and-logon/cached-domain-logon-information"
    section: "CachedLogonsCount; stale-verifier caution"
    date: "2026-02-12"
  - title: "Get-ADUserResultantPasswordPolicy"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/powershell/module/activedirectory/get-aduserresultantpasswordpolicy?view=windowsserver2025-ps"
    section: "RSoP precedence algorithm; Notes"
    date: "2025-05-14"
  - title: "AuditPol and Local Security Policy results may differ"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/auditpol-local-security-policy-results-differ"
    section: "Cause; Resolution"
    date: "2026-02-12"
---

## Overview

Effective state verification answers "what is actually in force on this host or in this logon session, right now?" It operates at the bottom rungs of the evidence ladder described in [[ad-security-auditing]]: the **calculated** layer (a value resolved from multiple sources) and the **observed** layer (what a machine or session actually applied or used). It must not be confused with [[configuration-verification]], which compares stored configuration against a reference.

## Why this exists

An authored value, a calculated result and an observed runtime value can all legitimately differ. A GPO can be correct in AD but stale in SYSVOL; a setting can apply at the next refresh rather than the current one; a token can still carry groups from an earlier sign-in. Verification that stops at the directory or the GPO editor therefore proves intent, not reality.

## Technical definition

**Calculated** results include RSoP ([[rsop]]), the resultant password policy and effective permissions. **Observed** evidence includes the access token reported by `whoami /all`, Kerberos tickets, RSoP Results and event logs [Microsoft Learn: whoami — /all](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/whoami). The two are distinct: [[gp-modeling]] *calculates a simulated net effect* using a service on a DC, while [[gp-results]] *obtains actual RSoP data from the destination computer* [Microsoft Learn: Group Policy Modeling and Results in Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results).

## Where the data lives and how it works

Observed runtime evidence is local to the machine or session: the token in LSASS, cached logon verifiers, the Kerberos ticket cache, the Group Policy WMI store and the event logs. Calculated results are produced by engines that read directory and policy sources — a DC-side modeling service, the RSoP query engine, the password-policy precedence algorithm. `Get-ADUserResultantPasswordPolicy` resolves the resultant PSO for a user using precedence rules and exposes it as `msDS-ResultantPSO` [Microsoft Learn: Get-ADUserResultantPasswordPolicy](https://learn.microsoft.com/en-us/powershell/module/activedirectory/get-aduserresultantpasswordpolicy?view=windowsserver2025-ps).

A critical distinction is that `gpresult /r` groups come from the Group Policy service's WMI store, which is **reporting-only** and is not used to decide which GPOs apply [Microsoft Learn: Group membership changes do not update over some VPN connections — GP reporting](https://learn.microsoft.com/en-us/troubleshoot/windows-client/group-policy/group-membership-changes-not-updating-over-some-vpn-connections). Similarly, `auditpol /get /category:*` reports the LSA-enforced effective audit policy, while `secpol.msc` displays only the local GPO and has no merged effective view [Microsoft Learn: AuditPol and Local Security Policy results may differ](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/auditpol-local-security-policy-results-differ).

**Figure: Directory state versus local state over time.**
```mermaid
flowchart TD
  A[AD: authoritative attributes on a DC] -->|online sign-in| T[Token built at logon]
  C[Cached verifier and GP cache] -->|offline sign-in| T
  T --> W[whoami /all: observed groups and privileges]
  T --> K[TGT and service tickets via klist]
  A --> R[Resultant policy or PSO calculation]
  R --> G[gpresult /h or auditpol: applied state]
  T -. fixed until next sign-in .-> W
```
The left column is directory and calculated state; the right is local, observed state. Online sign-in draws group data from a DC, offline sign-in draws on cache. The token (T) is fixed until the next sign-in, so observed groups can be stale even when the directory has changed; RSoP Results and `auditpol` observe what was applied, not what would apply.

**Sources:** [Microsoft Learn: Group membership changes do not update over some VPN connections](https://learn.microsoft.com/en-us/troubleshoot/windows-client/group-policy/group-membership-changes-not-updating-over-some-vpn-connections); [Microsoft Learn: Cached domain logon information](https://learn.microsoft.com/en-us/troubleshoot/windows-server/user-profiles-and-logon/cached-domain-logon-information); [Microsoft Learn: Group Policy Modeling and Results in Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results).

## Relationships with other components

This page is the verification counterpart of [[gpos-and-effective-configuration]] and [[effective-state]]. It depends on [[group-membership-resolution]] and [[security-tokens]] to interpret tokens, on [[kerberos-tickets]] for ticket age, and on [[rsop-and-policy-results]] for aggregation of policy evidence. [[configuration-verification]] supplies the comparison step; this page supplies the independent observation.

## Concrete example

An administrator adds a user to a privileged group in AD. `Get-ADGroupMember` immediately shows the new membership (directory state). On a workstation where the user signed in over a VPN while no DC was reachable, `whoami /groups` and `gpresult /r` both still show the old groups — the security context was built from cached information. Network logons obtain fresh group data from a DC, but the existing session and its tickets do not change. The supported refresh requires locking and unlocking while connected, then sign-out and sign-in; `runas` does not solve it.

## Common misconceptions

- **Modeling is not Results.** Modeling omits local GPOs and is a DC-side simulation; treating it as observed evidence is a category error.
- **The WMI group store is not the decision input.** `gpresult /r` reporting can be stale precisely when policy ran in the background or from cache.
- **Cached logon permits offline logon but no network validation.** The cached verifier default is 10 (valid 0–50) and can be stale after a password change [Microsoft Learn: Cached domain logon information](https://learn.microsoft.com/en-us/troubleshoot/windows-server/user-profiles-and-logon/cached-domain-logon-information).
- **A TGT carries group data current at its creation** (typically 10 hours, renewable up to 10 days); the TGS uses TGT groups rather than re-querying AD.

## Defensive / administrative relevance

Report effective-state findings with the target host, user session, retrieval time and privilege context. Corroborate across layers: directory query on a named DC, calculated engine, runtime observation and health checks. Version-dependent defaults and cmdlet parameters must be re-checked against the target build rather than assumed.

## Verification and investigation

Choose the mode deliberately: Modeling to predict, Results to observe. `gpresult.exe` returns the same data as the Results Wizard; `Get-GPResultantSetOfPolicy` writes RSoP to HTML or XML but provides only logging results — modeling requires GPMC [Microsoft Learn: Get-GPResultantSetOfPolicy — Notes](https://learn.microsoft.com/en-us/powershell/module/grouppolicy/get-gpresultantsetofpolicy?view=windowsserver2025-ps). Saved reports are point-in-time and need Rerun Query to refresh.

## Limitations — What this page does not tell you

This page does not provide a complete command reference, does not cover every CSE's foreground-only behavior and does not assert that a host you did not query is correct. It cannot tell you what a future refresh will apply (that is [[gp-modeling]]), nor what the directory contains on replicas you did not query (that is [[ad-security-auditing]] and [[replication]]). It does not decide whether an observed value is desirable.

## Related concepts

[[effective-state]], [[configuration-verification]], [[gp-results]], [[gp-modeling]], [[security-tokens]], [[group-membership-resolution]], [[rsop-and-policy-results]], [[kerberos-tickets]], [[gpos-and-effective-configuration]], [[what-bh-does-not-represent]]
