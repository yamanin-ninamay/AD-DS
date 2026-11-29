---
title: "AD Security Auditing"
section: defend
slug: ad-security-auditing
aliases: ["AD Audit"]
summary: "Determining actual Active Directory security configuration requires separating authored, replicated, calculated and observed evidence; this page maps questions to the correct evidence source and its limits."
related:
  - evidence-source-map
  - evidence-sources-and-reliability
  - configuration-verification
  - effective-state-verification
  - common-investigation-errors
refs:
  - title: "Group Policy Modeling and Results in Windows"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results"
    section: "Group Policy Modeling / Group Policy Results; local GPO caveat; gpresult"
    date: "2024-04-16"
  - title: "AuditPol and Local Security Policy results may differ"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/auditpol-local-security-policy-results-differ"
    section: "Cause; Resolution"
    date: "2026-02-12"
  - title: "Advanced Audit Policy Configuration settings"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/advanced-audit-policy-configuration"
    section: "Categories and subcategories; event placement; defaults"
    date: "2025-05-29"
  - title: "Advanced AD DS Management Using Active Directory Administrative Center (Level 200)"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/adac/advanced-ad-ds-management-using-active-directory-administrative-center--level-200-"
    section: "ADWS troubleshooting; trace log; 20k limit; PowerShell History"
    date: "2025-06-26"
  - title: "Diagnose AD replication failures"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/diagnose-replication-failures"
    section: "Causes; repadmin /showrepl analysis"
    date: "2026-02-12"
  - title: "Get-ADTrust"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/powershell/module/activedirectory/get-adtrust?view=windowsserver2025-ps"
    section: "Description; -Server parameter default rules"
    date: "2025-05-14"
---

## Overview

Active Directory Domain Services (AD DS) security auditing establishes **what is actually configured**, as distinct from what is documented, assumed or theoretically default. A finding is meaningful only when the investigator knows which layer of configuration truth it describes. This page is the hub: it gives the four-layer model, the question-to-evidence map and the reliability rules used by [[acl-auditing]], [[gpo-auditing]] and [[trust-auditing]].

## Why this exists

Most AD "security checks" fail because a tool is asked a question it cannot answer: a directory query returns one replica's stored value, an effective-permissions view a calculation, a results report what one host observed. Without a model, auditors conflate GPO *configuration* with [[effective-state]] or treat a model as observed evidence.

## Technical definition — four layers of configuration truth

1. **Authored / stored** — the literal value written in a directory attribute, Group Policy Object (GPO), security template or local policy store.
2. **Replicated / stored on a specific domain controller (DC)** — the same value as seen on the particular DC the tool bound to.
3. **Calculated / effective** — the result of resolving precedence, inheritance, filtering or multiple contributing objects (RSoP, resultant password policy, effective permissions).
4. **Observed / runtime** — the setting or security context actually in force on a host or logon session (access token, Kerberos ticket, audit event).

This ladder is the backbone of [[evidence-source-map]] and [[source-vs-result]]. A discrepancy between adjacent layers is itself evidence: authored ≠ replicated points at replication or scope; replicated ≠ effective points at filtering, precedence, loopback or inheritance; effective ≠ observed points at refresh latency, cached credentials or token staleness.

## Architecture — where the information resides

Stored AD configuration resides in `ntds.dit` on DCs and is reached through LDAP or ADWS; the ADWS layer on port 9389 is required by ADAC and the ActiveDirectory PowerShell module [Microsoft Learn: Advanced AD DS Management Using ADAC](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/adac/advanced-ad-ds-management-using-active-directory-administrative-center--level-200-). GPO definitions are split between AD (`groupPolicyContainer`, the GPC) and SYSVOL (`groupPolicyFiles`, the GPT) — see [[gpo-storage]]. Audit settings live in the LSA policy database and in `Audit.csv` in the local GPO [Microsoft Learn: AuditPol and Local Security Policy results may differ](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/auditpol-local-security-policy-results-differ). Runtime evidence lives in tokens, tickets and event logs on the observed machine.

## Relevant components — question-to-evidence map

| Question | Correct evidence source | What it shows | What it cannot show |
|---|---|---|---|
| What value is literally stored on an object? | ADUC Attribute Editor, [[adsi-edit]], `Get-ADObject` with explicit `-Server` | Raw attribute values on the queried DC | Other replicas; calculated or inherited values |
| Which DC answered? | ADAC trace log, `Get-ADDomainController`, ADUC Change Domain Controller | Actual binding target | It must be enabled; locator can change between operations |
| Is directory state consistent forest-wide? | `repadmin /showrepl`, `/replsum`; `dcdiag /s:<DC>` | Last success/failure, connectivity and health [Microsoft Learn: Diagnose AD replication failures](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/diagnose-replication-failures) | Semantic correctness; some `dcdiag` tests have blind spots |
| What permissions are explicitly on an object? | `dsacls`, `Get-Acl`, ADUC Security -> Advanced | ACEs, owner, SACL, inheritance flags | Effective access for a live token |
| What is the effective audit state? | `auditpol /get /category:*` | LSA-enforced subcategory state | Local GPO intent, which `secpol.msc` alone displays |
| What would apply to a hypothetical user? | GPMC Group Policy Modeling | Simulated net effect on a DC | Local GPOs; observed results [Microsoft Learn: Group Policy Modeling and Results](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results) |
| What actually applied to a host? | GPMC Group Policy Results, `gpresult` | Applied settings from the target | Future or hypothetical placements |
| What are the current trust settings? | `Get-ADTrust`, `netdom trust` flags | Direction, transitivity, SID-filtering flags | Secure-channel health without `/verify` |

## How it works — triangulation

The method is to ask the same question at three layers and compare. Query directory state from a *named* DC (pin `-Server`, because its default is derived from the pipeline object, provider drive or local domain [Microsoft Learn: Get-ADTrust — -Server](https://learn.microsoft.com/en-us/powershell/module/activedirectory/get-adtrust?view=windowsserver2025-ps)); calculate the effective result with the appropriate engine; then check runtime evidence on the affected host. GUI observations are themselves front ends to this path: the ADAC trace log shows a "GUI observation" is a sequence of `Get-AD*` calls bound to one DC, making "which DC?" an explicit provenance question.

**Figure: Four-layer evidence ladder.**
```mermaid
flowchart TD
  A[Authored or stored value] --> B[Replicated value on a named DC]
  B --> C[Calculated or effective result]
  C --> D[Observed runtime state on a host]
  B -. auth replication .-> X{Discrepancy?}
  C -. filtering precedence .-> X
  D -. refresh cache .-> X
```
The vertical path is the normal flow of a datum from authoring to observation. The dotted edges label what a mismatch implies: replication or scope between A and B, filtering or precedence between B and C, and refresh latency, cached credentials or token staleness between C and D. A finding is reported with the layer it occupies, never as if it were all four.

**Sources:** [Microsoft Learn: Group Policy Modeling and Results in Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results); [Microsoft Learn: AuditPol and Local Security Policy results may differ](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/auditpol-local-security-policy-results-differ); [Microsoft Learn: Diagnose AD replication failures](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/diagnose-replication-failures).

## Relationships with other components

The domain pages specialize this ladder: [[acl-auditing]] separates descriptors from calculated access; [[delegation-auditing]] adds protected-object resets; [[group-membership-auditing]] follows membership into tokens; [[gpo-auditing]] separates authoring, storage and result; [[trust-auditing]] pairs objects with verification. [[configuration-verification]] compares against a reference; [[effective-state-verification]] checks the lower layers.

## Concrete example

A setting is missing on a workstation. GPMC shows it authored (layer 1); the GPC is current but the SYSVOL half has not replicated (layer 2, [[gpo-storage]]); Modeling predicts it would apply while Results shows it absent (layers 3 and 4 diverge across the two replication paths and the 90±30 minute refresh). Any single observation taken as the whole answer is false.

## Common misconceptions

- **"Default" is not "configured."** Advanced audit defaults differ between client and server editions; verify with `auditpol`, not memory [Microsoft Learn: Advanced Audit Policy Configuration — defaults](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/advanced-audit-policy-configuration).
- **Modeling is not Results.** Modeling is a DC-side simulation that omits local GPOs; Results reads the target — treating a model as observed evidence is a category error.
- **A GUI result may be incomplete.** ADAC defaults to a 20,000-object view with client-side filtering, so "not shown" is not "not present."
- **"I queried the domain" is not a DC identity.** Without pinning the target, repeated observations may come from different replicas.

## Defensive / administrative relevance

Record a finding as a claim plus an evidence chain: question, exact source, binding target, retrieval time, privilege context, scope, prerequisites verified and limitations. Reliability attaches to the claim and chain, not to a tool.

## Verification and investigation

Apply the six-check discipline of [[evidence-sources-and-reliability]]: source layer, target, time window, prerequisites, completeness and corroboration. Negative findings are least reliable — proving "no event" or "no group" requires proving its generation prerequisites held.

## Tooling

Interfaces map to layers: [[adsi-edit]], [[powershell-ad]] and [[aduc]] for stored state; `repadmin` and [[microsoft-diagnostic-tools]] for DC health; RSoP and effective-permissions views for calculations; [[gpmc]] and event logs for observed state. [[bloodhound-tool]] is a point-in-time collected-data model, not a live evaluator — see [[what-bh-does-not-represent]].

## Limitations — What this page does not tell you

This page does not decide which settings are secure, give per-object findings, or replace the domain audit pages. It cannot tell you whether a datum was correct on a DC you did not query, whether an event was lost from a circular log, or whether a model matches a host you did not test. Version-dependent behavior (audit defaults, refresh timings, cmdlet parameters) must be confirmed against the target build.

## Related concepts

[[evidence-source-map]], [[evidence-sources-and-reliability]], [[configuration-verification]], [[effective-state-verification]], [[common-investigation-errors]], [[acl-auditing]], [[gpo-auditing]], [[trust-auditing]], [[source-vs-result]], [[what-bh-does-not-represent]]
