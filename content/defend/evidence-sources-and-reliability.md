---
title: "Evidence Sources and Reliability"
section: defend
slug: evidence-sources-and-reliability
aliases: ["Evidence Reliability"]
summary: "Classifies audit evidence as raw, derived, calculated, observed or inferred, and ties reliability to the claim and its chain rather than to a tool."
related:
  - evidence-source-map
  - evidence-and-verification
  - source-vs-result
  - common-investigation-errors
  - effective-state-verification
  - windows-auditing
  - bh-vs-effective-state
refs:
  - title: "Group Policy Modeling and Results in Windows"
    author: "Microsoft (Orin-Thomas)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results"
    section: "Modeling vs Results; local GPO caveat; permissions"
    date: "2024-04-16"
  - title: "AuditPol and Local Security Policy results may differ"
    author: "Microsoft Learn Support"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/auditpol-local-security-policy-results-differ"
    section: "Cause (Audit.csv vs LSA policy); Resolution"
    date: "2026-02-12"
  - title: "Group membership changes do not update over some VPN connections"
    author: "Microsoft Learn Support"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-client/group-policy/group-membership-changes-not-updating-over-some-vpn-connections"
    section: "Cause; effects on the user security context; GP reporting store"
    date: "2026-02-12"
  - title: "Get-Acl"
    author: "Microsoft (sdwheeler)"
    url: "https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.security/get-acl?view=powershell-7.6"
    section: "Description; Sddl; Audit; Notes"
    date: "2024-01-18"
  - title: "Advanced AD DS Management Using Active Directory Administrative Center (Level 200)"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/adac/advanced-ad-ds-management-using-active-directory-administrative-center--level-200-"
    section: "PowerShell History Viewer; trace log; 20k limit; ADWS"
    date: "2025-06-26"
  - title: "Appendix L — Events to Monitor"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/appendix-l--events-to-monitor"
    section: "Criticality model; default-logging variation; event 1102/4612"
    date: "2025-05-30"
  - title: "Advanced security auditing FAQ"
    author: "Microsoft (archived)"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/auditing/advanced-security-auditing-faq"
    section: "Basic vs advanced; DACL vs SACL; global object access auditing"
    date: "2022-05-24"
---

## Overview

Reliability is a property of a claim together with its evidence chain, not of a tool. The same `Get-ADObject` output is strong evidence for "this attribute has this value on DC1 at this moment" and weak evidence for "this is the effective configuration on every host". This page classifies evidence by *how it was produced* — raw/source data, derived, calculated, observed or inferred — and states what each class can and cannot support. Source selection by question is the job of [[evidence-source-map]].

## Why this exists

Interfaces hide their layer. The Active Directory Administrative Center PowerShell History Viewer shows that a "GUI observation" is a sequence of `Get-AD*` calls bound to one DC, and its trace log records which DC was contacted; ADAC also requires ADWS on a DC and caps container views at 20,000 objects by default. [Microsoft Learn: Advanced AD DS Management Using ADAC (Level 200)](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/adac/advanced-ad-ds-management-using-active-directory-administrative-center--level-200-) Likewise, `secpol.msc` displays the local GPO while `auditpol /get /category:*` reports the LSA-enforced policy, because GPO-delivered advanced settings are staged in `Audit.csv` and applied later by a client-side extension. [Microsoft Learn Support: AuditPol and Local Security Policy results may differ](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/auditpol-local-security-policy-results-differ) Without a class label, an auditor can present a view as a fact.

## The five classes

| Class | How it is produced | Typical examples | What it supports | Main failure mode |
|---|---|---|---|---|
| **Raw / source data** | Literal value written by its owning component | `nTSecurityDescriptor` via [[adsi-edit]]; `Get-ADObject -Properties *` with `-Server`; GPT files in SYSVOL; registry or LSA database values | "This value is stored here, on this replica, now" | Says nothing about evaluation or other replicas; requires knowing the binding target |
| **Derived** | Documented transformation or projection of source data, not a security decision | SDDL strings from `Get-Acl`; `secedit /export` output; replication metadata; ADAC's resultant password settings view | Offline comparison, change tracking, human-readable form | Projection may omit semantics; an `.inf` snapshot is not a live token [Microsoft Learn: Get-Acl — Notes and Sddl](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.security/get-acl?view=powershell-7.6) |
| **Calculated** | An engine resolves precedence, inheritance, filtering or group membership | [[effective-permissions]] for a chosen principal; RSoP Results or Modeling; resultant password policy (`msDS-ResultantPSO`); combined effective SACL | "Given these inputs, this engine derives this outcome" | Per-object/per-principal; Modeling is a DC-side simulation that excludes local GPOs [Microsoft Learn: Modeling and Results](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results) |
| **Observed** | A host or log records what it actually used or did at a point in time | `whoami /all` token contents; `auditpol /get`; 4624 or 4662 event records; `gpresult` reporting output | "This is what existed on this machine or session at that instant" | Point-in-time and cache-dependent; a token is fixed at logon and a reporting store may lag [Microsoft Learn Support: Group membership changes over VPN connections](https://learn.microsoft.com/en-us/troubleshoot/windows-client/group-policy/group-membership-changes-not-updating-over-some-vpn-connections) |
| **Inferred** | A conclusion that goes beyond what the source directly asserts | A BloodHound edge, "no event means no activity", "defaults were never changed" | Hypotheses to test against other layers | Weakest class; a point-in-time model is not an authoritative effective-state evaluator — see [[bh-vs-effective-state]] |

The classes form a chain of increasing distance from the stored datum, not a ranking of quality. A raw value can be exactly right and still answer the wrong question; an observed event can be decisive when the question is "did this host log this action".

**Figure: How evidence moves away from the source.**
```mermaid
flowchart LR
  A[Stored datum: ntds.dit, GPT, registry, LSA DB] --> B[Derived: SDDL, exported .inf, metadata]
  B --> C[Calculated: effective access, RSoP, resultant PSO]
  C --> D[Observed: token, auditpol output, event record]
  D --> E[Inferred: conclusion beyond the source assertion]
  E --> F[Reliability check: target, time, prerequisite, corroboration]
```
Each arrow adds a transformation or an observation with its own assumptions. Reliability decreases when a claim skips a needed link — for example, treating a simulated RSoP result as observed behavior — and increases when the chain is explicit and cross-checked. The classes are defined further at [[source-vs-result]].

**Sources:** [Microsoft Learn: Advanced AD DS Management Using ADAC (Level 200)](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/adac/advanced-ad-ds-management-using-active-directory-administrative-center--level-200-); [Microsoft Learn Support: AuditPol and Local Security Policy results may differ](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/auditpol-local-security-policy-results-differ); [Microsoft Learn: Group Policy Modeling and Results in Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results); [Microsoft Learn: Get-Acl](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.security/get-acl?view=powershell-7.6).

## A six-check discipline

1. **Source layer** — is the claim about stored, calculated or observed state? Label it before recording the output.
2. **Target** — which DC, host or logon session produced it? Pin `-Server`, ADUC's domain controller, or `dcdiag /s:`.
3. **Time** — account for AD and SYSVOL replication, client refresh (90±30 minutes in documented defaults), token and TGT lifetime, and log retention.
4. **Prerequisites** — verify the audit subcategory *and* object SACL *and* enabled channel before accepting an absence; ADWS is required for ADAC and the AD PowerShell module; an SACL needs `ACCESS_SYSTEM_SECURITY` to read. [Microsoft Learn: Advanced security auditing FAQ — DACL vs SACL](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/auditing/advanced-security-auditing-faq)
5. **Completeness** — check circular logs, hidden analytic/debug channels, GUI result caps and unsorted `dsacls` output.
6. **Corroboration** — combine directory data, an effective-state engine, runtime evidence and health checks; confirm version/edition defaults rather than assuming them. Appendix L explicitly warns that default logging varies and that current and legacy event IDs differ. [Microsoft Learn: Appendix L — Events to Monitor](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/appendix-l--events-to-monitor)

## Common misconceptions

- **Negative findings are the least reliable.** "No event", "no GPO" and "no group" each require proving that the corresponding generation or query prerequisite held.
- **A token is not a directory query.** Group changes are not written into an existing token; `whoami /groups` and `gpresult /r` can both be stale after a cached sign-in, while network logons obtain fresh group data from a DC. [Microsoft Learn Support: Group membership changes over VPN connections](https://learn.microsoft.com/en-us/troubleshoot/windows-client/group-policy/group-membership-changes-not-updating-over-some-vpn-connections)
- **A saved report is a snapshot.** A previously run console must be re-queried to refresh RSoP data.
- **A DACL and a SACL answer different questions.** The first authorizes; the second selects which accesses generate audit records.

## Defensive / administrative relevance

For each finding, record: question, exact source, binding target, retrieval time, privilege context, scope, prerequisites verified and limitations. Treat a single-tool result as one layer. Use [[effective-state-verification]] to cross-check applied security settings against runtime state, and [[common-investigation-errors]] to recognize the failure modes that most often invert a conclusion.

## Limitations — What this page does not tell you

This page does not provide repair procedures, a complete catalog of tool outputs, event-ID mappings or a mathematical model of effective access evaluation. It does not tell you whether your environment's defaults were customized, whether your collector read the correct host, or whether a particular graph edge reflects current configuration; those require environment-specific checks. Some cited sources are archived or version-scoped, so defaults, command availability and tool behavior must be verified against the Windows versions in scope.

## Related concepts

[[evidence-source-map]], [[evidence-and-verification]], [[source-vs-result]], [[common-investigation-errors]], [[effective-state-verification]], [[windows-auditing]], [[bh-vs-effective-state]], [[windows-audit-policies]], [[security-event-logs]]
