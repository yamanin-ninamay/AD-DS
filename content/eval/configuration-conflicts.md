---
title: "Configuration Conflicts"
section: eval
slug: configuration-conflicts
aliases: ["Policy Conflict", "Config Conflict"]
summary: "A configuration conflict is two applicable settings or security entries that cannot both determine one outcome; resolution is layer-specific and depends on evaluation rules, not on which source looks more authoritative."
evidence: calculated
related:
  - configuration-precedence
  - permission-evaluation
  - inheritance-and-scope
  - direct-vs-policy-configuration
  - gpos-and-effective-configuration
  - effective-state
refs:
  - title: "Order of ACEs in a DACL"
    author: "Microsoft (Win32 docs)"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/order-of-aces-in-a-dacl"
    section: "Preferred order; evaluation sequence"
    date: "2018-05-31"
  - title: "Group Policy scope in Windows"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-scope"
    section: "GPO conflict resolution"
    date: "2025-06-13"
  - title: "Diagnose Scope, Precedence, Filtering, and Targeting"
    author: "Microsoft Learn Training (Orin-Thomas)"
    url: "https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope"
    section: "Winning versus contributing sources; inheritance controls"
    date: "2026-08-01"
  - title: "AuditPol and Local Security Policy results may differ"
    author: "Microsoft Learn Support (kaushika-msft)"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/auditpol-local-security-policy-results-differ"
    section: "Cause; resolution"
    date: "2026-02-12"
---

## Overview

A conflict exists whenever two applicable sources claim the same security or configuration outcome: two ACEs naming a principal, two GPOs defining one registry value, a policy and a preference writing to related settings, or a local setting and a domain policy. There is no single "conflict resolver" in Windows. Each layer has its own rules, and the correct analysis names the layer before naming the winner — see [[configuration-precedence]] for the general precedence model and [[effective-state]] for the resulting state.

## Why this exists

Conflicts are normal in layered systems. [[inheritance|ACL inheritance]] deliberately propagates entries from parents; [[gp-inheritance|GPO inheritance]] deliberately propagates settings from higher containers; and local configuration can be written by an administrator, an application or a [[policy-vs-preference|preference]]. Without deterministic resolution, outcomes would depend on query or processing order.

## How conflicts are resolved by layer

| Layer | Conflicting inputs | Resolution rule | Canonical detail |
|---|---|---|---|
| DACL / SACL | Explicit vs inherited ACEs; Allow vs Deny | Ordered evaluation of ACEs; deny entries placed before allows; ownership has separate rights | [[permission-evaluation]], [[inheritance]], [[sacl]] |
| GPO single-valued settings | Several GPOs set the same managed value | [[lsdou|LSDOU]] + [[link-order|link order]]; last applied wins; [[enforced-gpos|Enforced]] links survive [[block-inheritance|blocking]] | [[configuration-precedence]], [[gpos-and-effective-configuration]] |
| GPO additive/ordered extensions | Scripts, rules, preference items | Several contributors; extension decides append, merge or replace | [[client-side-extensions]] |
| Policy vs preference / direct edit | Managed Policies key vs regular registry location | Policy owns the managed key and is rewritten on refresh; a preference or manual edit persists at the unmanaged location | [[direct-vs-policy-configuration]] |
| Local vs domain security settings | Local GPO / security database vs domain GPO | Processing order and enforcement; security settings can tattoo via `Secedit.sdb` | [[security-settings-engine]], [[local-security-policy]] |
| Audit policy | Basic vs advanced policy categories, local view vs effective state | Subcategory state in LSA wins; `secpol.msc` shows local GPO only | [[windows-auditing]] |

For DACLs, the preferred order is explicit Deny, explicit Allow, inherited Deny, inherited Allow, and the access check walks the list in order [Microsoft Learn: Order of ACEs in a DACL](https://learn.microsoft.com/en-us/windows/win32/secauthz/order-of-aces-in-a-dacl). That is a *configuration* rule; the *calculated* outcome for a token is described at [[permission-evaluation]] and [[effective-permissions]].

For GPOs, the "winning GPO" concept is meaningful only for single-valued managed settings. Microsoft's troubleshooting guidance requires analysts to identify both winning and contributing sources, because a firewall rule set or script list can legitimately come from several GPOs [Microsoft Learn: Diagnose Scope, Precedence, Filtering, and Targeting — winning plus contributing sources](https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope). A GPO that is highest in link order may still be filtered out entirely by [[security-filtering]] or [[wmi-filtering]], so precedence must be computed *after* filtering [Microsoft Learn: Group Policy scope — conflict resolution](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-scope).

**Figure: Separate conflict arenas and their resolvers.**
```mermaid
flowchart TD
  A["Two applicable claims to one outcome"] --> B{"Which layer?"}
  B -->|Security descriptor| C["Ordered ACE evaluation + token"]
  B -->|Managed policy value| D["Filter, then LSDOU + link order"]
  B -->|Additive extension| E["All contributors retained"]
  B -->|Policy vs preference| F["Managed key wins; unmanaged persists"]
  B -->|Local vs domain| G["Enforcement + refresh + tattoo rules"]
  C --> H["Effective result on one object or host"]
  D --> H
  E --> H
  F --> H
  G --> H
```
The first decision is classification: applying GPO precedence to an ACE, or applying deny precedence to a registry policy, produces a confident but wrong answer. Each path ends in an effective result that must be observed separately; see [[evidence-and-verification]].

**Sources:** [Microsoft Learn: Order of ACEs in a DACL](https://learn.microsoft.com/en-us/windows/win32/secauthz/order-of-aces-in-a-dacl); [Microsoft Learn: Group Policy scope in Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-scope); [Microsoft Learn: Diagnose Scope, Precedence, Filtering, and Targeting](https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope).

## Concrete example

Two GPOs set the same single-valued registry policy: one linked at the domain, one at the OU containing the computer. Both pass filtering. The OU GPO is processed later and supplies the value. Meanwhile, a preference item in the domain GPO writes a different, unmanaged registry value used by an older version of the application. Inspecting only the managed value suggests "no conflict", while the application may still read the preference value. [[gpos-and-effective-configuration]] explains why authored GPO state and the machine's registry can diverge further through refresh timing.

## Common misconceptions

- **"Deny always wins everywhere."** Deny precedence is an ACE/DACL rule; GPO security filtering uses an ACL check but GPO precedence itself is not a deny-wins contest [Microsoft Learn: Filtering the Scope of a GPO](https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/filtering-the-scope-of-a-gpo).
- **"One winning GPO explains all settings."** Additive extensions have multiple contributors.
- **"`secpol.msc` shows the effective audit policy."** It displays the local GPO; `auditpol /get /category:*` reports defined subcategory settings [Microsoft Learn: AuditPol and Local Security Policy results may differ](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/auditpol-local-security-policy-results-differ).
- **"Removing a GPO restores the previous value."** Security settings and preferences can tattoo, and policy removal may expose a preference value.

## Defensive / administrative relevance

Record the arena, the two claims, the resolver, and the observed result. Use [[rsop]] or [[gp-results]] for policy attribution and object-level tools for ACLs; do not infer one from the other. [[troubleshooting-evaluation]] applies this workflow to symptoms.

## Limitations — What this page does not tell you

This page does not implement the full access-check algorithm, enumerate all CSE merge rules, or decide which source is correct for a given business requirement. It does not tell you whether a conflicting value has already reached a specific host; that requires observation, and audit-policy behavior in particular is version- and configuration-dependent.

## Related concepts

[[configuration-precedence]], [[permission-evaluation]], [[inheritance-and-scope]], [[direct-vs-policy-configuration]], [[gpos-and-effective-configuration]], [[effective-state]], [[rsop]], [[security-filtering]], [[enforced-gpos]], [[security-settings-engine]]
