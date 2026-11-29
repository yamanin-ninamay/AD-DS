---
title: "Evidence and Verification"
section: eval
slug: evidence-and-verification
aliases: ["Verification Methodology"]
summary: "Verification is the practice of matching a question to the evidence layer that can answer it, then corroborating stored, calculated and observed state before making a claim."
evidence: observed
related:
  - evidence-source-map
  - evidence-sources-and-reliability
  - source-vs-result
  - effective-state
  - configuration-verification
  - bh-vs-effective-state
refs:
  - title: "Group Policy Modeling and Results in Windows"
    author: "Microsoft (Orin-Thomas)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results"
    section: "Modeling vs Results; prerequisites; local GPO caveat"
    date: "2024-04-16"
  - title: "gpresult"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/gpresult"
    section: "Parameters (/h, /r, /x, /scope); remarks"
    date: "2023-09-28"
  - title: "secedit export"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/secedit-export"
    section: "Syntax; /db, /mergedpolicy, /cfg, /areas"
    date: "2017-10-16"
  - title: "AuditPol and Local Security Policy results may differ"
    author: "Microsoft Learn Support (kaushika-msft)"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/auditpol-local-security-policy-results-differ"
    section: "Cause; resolution"
    date: "2026-02-12"
  - title: "Group membership changes do not update over some VPN connections"
    author: "Microsoft Learn Support (kaushika-msft)"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-client/group-policy/group-membership-changes-not-updating-over-some-vpn-connections"
    section: "Cached context; TGT details; GP reporting; resolution"
    date: "2026-02-12"
  - title: "How Security Descriptors are Set on New Directory Objects"
    author: "Microsoft Learn / Win32 (GrantMeStrength)"
    url: "https://learn.microsoft.com/en-us/windows/win32/ad/how-security-descriptors-are-set-on-new-directory-objects"
    section: "DACL/SACL construction precedence; owner rules"
    date: "2018-05-31"
---

## Overview

Evidence and verification answer one question: *what kind of proof supports this claim?* A directory attribute, an RSoP report, a token dump and an event log entry describe different layers of the same environment. [[evidence-source-map]] provides the question-to-source index; [[evidence-sources-and-reliability]] evaluates how much trust each source deserves. This page supplies the method that connects them to [[effective-state]].

## Why this exists

Tools do not label their evidence layer. GPMC can show authored policy, a *simulated* result, or an *observed* result depending on which dialog is used; ADUC can show a raw attribute or a calculated effective-permissions result; `secpol.msc` can show a local GPO while the effective audit setting differs [Microsoft Learn: Group Policy Modeling and Results in Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results); [Microsoft Learn: AuditPol and Local Security Policy results may differ](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/auditpol-local-security-policy-results-differ). Reporting the wrong layer as "reality" produces confident false findings.

## Technical definition: four layers

1. **Authored / stored** — the literal attribute, GPO setting or template value. Evidence type: **source data** or **configured**.
2. **Replicated to a named DC** — the same value as seen on the replica actually queried. Still source data, but with a binding target and time.
3. **Calculated / effective** — a result resolved by an engine: RSoP, resultant password policy, effective permissions. Evidence type: **derived** or **calculated**; see [[source-vs-result]].
4. **Observed / runtime** — the setting or security context in force on a host or in a logon session: a token, an LSA policy database entry, a registry value, an event. Evidence type: **observed**.

A discrepancy between layers is itself diagnostic. Authored ≠ replicated suggests replication or scope problems; replicated ≠ effective suggests filtering, precedence or inheritance; effective ≠ observed suggests refresh latency, cached credentials or local configuration. [[configuration-conflicts]] and [[default-vs-customized]] use the same distinction.

## How verification works

**Step 1 — State the question precisely.** "Does this user have access?" is not verifiable; "which SIDs in this logon's token matched the DACL of this object at this time?" is. The precision determines the source.

**Step 2 — Bind the source.** Name the DC or host, the retrieval time, the privilege context, and the prerequisites. AD and SYSVOL replicate separately, and a client may read a DC in another site; see [[replication]] and [[policy-evaluation]].

**Step 3 — Choose the layer-aligned tool.**

| Question | Source | What it cannot tell you |
|---|---|---|
| Literal AD attribute value | ADUC Attribute Editor, ADSI Edit, PowerShell AD with explicit `-Server` | One replica only; not effective permissions |
| Explicit ACL entries | ADUC Advanced Security Settings, `Get-Acl`, dsacls | ACE semantics are not token evaluation; see [[permission-evaluation]] |
| Effective access for one principal on one object | ADUC Effective Permissions | Per-object calculation, not the live token |
| Group SIDs in a live session | `whoami /all`, `/groups` | One token, fixed until next logon; see [[group-membership-resolution]] |
| What policy actually applied | Group Policy Results, `gpresult /h` | Requires Results rights or local admin; report can be stale |
| What policy *would* apply | Group Policy Modeling | Simulation; excludes local GPOs |
| Applied security settings on a host | `secedit /export /mergedpolicy` | Merged database snapshot; not privilege enablement |
| Effective audit policy on a host | `auditpol /get` | Reports the audit settings LSA enforces, not which GPO assigned them |
| Observed behavior | Event Viewer, `Get-WinEvent` | Requires audit subcategory + SACL + enabled channel + retained log |

Group Policy Results requests data from the target, whereas Modeling simulates against DC-side data — a distinction Microsoft documents explicitly [Microsoft Learn: Group Policy Modeling and Results — Modeling vs Results](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results). `gpresult /h` produces an HTML RSoP report, while `/r` gives a summary and `/scope` limits computer or user scope [Microsoft Learn: gpresult — parameters](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/gpresult). `secedit /export` can merge policy into its output, but repeated analyze/configure operations overwrite its logs, so evidence must be captured before rerunning a check [Microsoft Learn: secedit export — syntax](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/secedit-export).

**Step 4 — Corroborate across two layers.** A claim about effective policy should combine policy attribution with host state; a claim about access should combine stored ACL and token evidence; a claim about group change should combine directory membership with token and ticket state. The Group Policy reporting store used by `gpresult /r` is not the store that decides GPO applicability and may be stale after background processing or cached logon [Microsoft Learn: Group membership changes over VPN — GP reporting](https://learn.microsoft.com/en-us/troubleshoot/windows-client/group-policy/group-membership-changes-not-updating-over-some-vpn-connections).

**Step 5 — Record limitations with the finding.** Include source layer, binding target, time, prerequisites verified and what the source cannot show. Negative findings are the least reliable: "no event", "no GPO" and "no group" each require proving that the corresponding generation or query prerequisites existed.

**Figure: A verification claim and its evidence chain.**
```mermaid
flowchart TD
  Q["Precise question: principal, object, host, time"] --> S["Stored layer: LDAP / GPC / GPT, named DC"]
  Q --> R["Runtime layer: host, token, tickets, logs"]
  S --> C["Calculated layer: RSoP / effective permissions"]
  C --> X["Two-layer corroboration"]
  R --> X
  X --> L["Finding with target, time, prerequisites, gaps"]
  H["Health checks: replication, DC discovery"] -.-> S
  H -.-> R
```
The two paths converge only after each has been evaluated on its own terms. Health checks (dashed) do not answer the question but determine whether the other evidence is trustworthy. [[evidence-source-map]] lists per-question sources; [[evidence-sources-and-reliability]] explains why a graph or console view is weaker evidence than the underlying configuration.

**Sources:** [Microsoft Learn: Group Policy Modeling and Results in Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results); [Microsoft Learn: gpresult](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/gpresult); [Microsoft Learn: secedit export](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/secedit-export); [Microsoft Learn: AuditPol and Local Security Policy results may differ](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/auditpol-local-security-policy-results-differ).

## Concrete example

A report claims that a user "has" a logon right. Stored evidence from a GPO shows the right assigned to a group; RSoP confirms the GPO applied. But the user signed in before the membership change, so the existing token does not hold the privilege. Only `whoami /priv` on the affected session reveals held versus enabled state, and a new logon is needed to refresh the token [Microsoft Learn: whoami — /priv](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/whoami). Each source was correct for its own layer.

## Common misconceptions

- **"One authoritative console exists."** Each interface shows one store or one calculation; see [[evidence-source-map]].
- **"A BloodHound edge proves effective access."** A graph is a point-in-time model of collected data, not a live evaluator; see [[bh-vs-effective-state]] and [[what-bh-does-not-represent]].
- **"Modeling proves what applied."** It is a simulation and excludes local GPOs.
- **"No evidence means no configuration."** Prerequisites may have suppressed the evidence.

## Defensive / administrative relevance

Verification records should be reproducible: question, source, target, time, privileges, scope, prerequisites and limitations. [[configuration-verification]], [[effective-state-verification]] and [[gpo-auditing]] apply this discipline to specific domains; [[configuration-drift]] uses snapshots over time.

## Limitations — What this page does not tell you

This page does not provide a complete command reference, enumerate every event ID, or determine which evidence is sufficient for a compliance decision. It does not tell you the current state of any environment, the meaning of a specific log entry, or whether a tool result is complete on a given version; those require source-specific checks and corroboration. Tool behavior and default logging are version-dependent.

## Related concepts

[[evidence-source-map]], [[evidence-sources-and-reliability]], [[source-vs-result]], [[effective-state]], [[configuration-verification]], [[bh-vs-effective-state]], [[what-bh-does-not-represent]], [[permission-evaluation]], [[policy-evaluation]], [[configuration-drift]], [[effective-state-verification]]
