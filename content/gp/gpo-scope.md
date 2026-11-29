---
title: "GPO Scope"
section: gp
slug: gpo-scope
aliases: ["Policy Scope"]
summary: "GPO scope is the set of users and computers a policy can reach, determined by SOM links and then narrowed by security filtering, WMI filtering and precedence."
related:
  - gpo-links
  - security-filtering
  - wmi-filtering
  - gp-inheritance
  - lsdou
  - gp-processing
  - gpos-and-effective-configuration
refs:
  - title: "Group Policy scope in Windows"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-scope"
    section: "What is a scope?; Linking; GPO filtering; GPO conflict resolution"
    date: "2025-06-13"
  - title: "Diagnose Scope, Precedence, Filtering, and Targeting"
    author: "Microsoft Learn Training (Orin-Thomas)"
    url: "https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope"
    section: "Build the candidate list; diagnose scope, filtering and targeting"
    date: "2026-08-01"
  - title: "[MS-GPOL] Domain SOM Search"
    author: "Microsoft Open Specifications (cindyle)"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/08090b22-bc16-49f4-8e10-f27a8fb16d18"
    section: "gpLink and gpOptions format; subtree search"
    date: "2024-10-30"
  - title: "Group Policy processing for Windows"
    author: "Microsoft (Orin-Thomas)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing"
    section: "How processing works; filtering; Enforced; Block Inheritance"
    date: "2025-06-16"
  - title: "Implement Group Policy Object scope and inheritance"
    author: "Microsoft Learn Training"
    url: "https://learn.microsoft.com/en-us/training/modules/create-configure-group-policy-objects-active-directory/3-implement-object-scope-inheritance"
    section: "Evaluating precedence; Group Policy Inheritance tab limitations"
    date: "n.d."
---

## Overview

Scope of management is the set of users and computers to which a [[gpo-structure|Group Policy Object]] can apply. It begins with a link between the GPO and a site, domain or organizational unit, and is then narrowed by filtering and precedence before any setting is written. A link makes a GPO a candidate; scope in the effective sense is the outcome of the whole funnel, not just the link [Microsoft Learn: Group Policy scope in Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-scope).

## Why this exists

Administrators need one policy to apply to many objects without duplicating it on every account. Linking to containers achieves that, but containers alone are too coarse: a site may hold mixed machine roles, and an OU may contain principals that should not receive a setting. Filtering and targeting refine the selection at evaluation time rather than requiring more GPOs.

## Technical definition

Scope has four distinct questions, each answered from different data:

| Question | Layer | Data source |
|---|---|---|
| Which containers are linked? | Selection | `gPLink` / `gpOptions` on site, domain and OU objects |
| Which principals pass the GPO's access check? | Filtering | DACL on the [[gpc\|GPC]] |
| Does the target machine match the WQL condition? | Filtering | `gPCWQLFilter` link and the WMI filter object |
| Which GPO wins for a single-valued setting? | Precedence | [[lsdou\|LSDOU]], [[link-order\|link order]], enforcement and CSE merge rules |

These are sequential, not interchangeable. A GPO can be in scope by link and still be excluded by filtering; it can pass filtering and still lose a value to a higher-precedence GPO.

## Where the data lives

Link metadata lives on the SOM object, never on the GPO itself. A GPO cannot be linked directly to a user or computer object. Site membership is derived from the computer's IP address matching an [[sites-and-subnets|AD subnet]] object; domain and OU membership comes from the object's distinguished name path. The client performs a subtree LDAP search from the domain root toward the object's parent, reading `gpLink` and `gpOptions` at each level, plus a separate site SOM search [Microsoft Open Specifications: MS-GPOL Domain SOM Search](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/08090b22-bc16-49f4-8e10-f27a8fb16d18).

## How it works — building the candidate list

1. **Placement.** The client determines its site and its OU path. For a DN such as `CN=Kim Askers,OU=Managers,OU=Research,OU=RandD,DC=corp,DC=contoso,DC=com`, the SOM chain is `OU=Managers`, `OU=Research`, `OU=RandD`, `DC=corp`, plus the site [Microsoft Learn: Group Policy scope in Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-scope).
2. **Candidate collection.** Enabled links in `gPLink` at each SOM are collected. [[gp-inheritance|Inherited non-enforced links]] from higher containers may be removed by [[block-inheritance|Block Inheritance]], while [[enforced-gpos|enforced links]] survive it.
3. **Security filtering.** The GPC DACL must allow the processing principal both Read and Apply Group Policy. Deny overrides Allow, and group membership is fixed in the security token until sign-out or restart [Microsoft Learn Training: Diagnose Scope, Precedence, Filtering, and Targeting](https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope).
4. **WMI filtering.** Any attached [[wmi-filtering|WMI filter]] must evaluate true on the destination computer. A false result excludes the GPO; a query failure is a processing failure, not a filter decision.
5. **Ordering and precedence.** Non-enforced GPOs are processed Local, Site, Domain, OU, child OU; within a SOM, link order 1 has highest precedence and is applied last. For a single-valued managed setting, the last writer wins. Additive or ordered extensions may have several contributing sources, so "winning GPO" alone is incomplete.
6. **Result.** CSEs write local state. What a machine actually holds is effective configuration, which can later diverge through tattooing or direct changes; see [[gpos-and-effective-configuration]].

## Diagram

**Figure: From candidate list to effective setting — the scope funnel.**

```mermaid
flowchart TB
  A["Site, domain and OU links in gPLink"] --> B["Candidate GPO list"]
  B --> C["Inheritance controls: block and enforced"]
  C --> D["Security filter: Read and Apply GP on GPC"]
  D --> E["WMI filter: true on target"]
  E --> F["Ordering: LSDOU and link order"]
  F --> G["CSE merge semantics"]
  G --> H["Effective setting on machine"]
  I["User and computer location"] --> A
```

The funnel makes the key point visual: a link is only the entry condition. Each subsequent stage can remove GPOs or change which one supplies a value, and the final node is local state rather than a directory attribute.

**Sources:** [Microsoft Learn Training: Diagnose Scope, Precedence, Filtering, and Targeting](https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope); [Microsoft Learn: Group Policy scope in Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-scope); [Microsoft Open Specifications: MS-GPOL Domain SOM Search](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/08090b22-bc16-49f4-8e10-f27a8fb16d18).

## Relevant components

[[organizational-units|Organizational units]] are the most common SOM for user and computer targeting. [[groups|Groups]] appear in security filtering through the security token. [[gpc|GPC]] metadata and [[gpt|GPT]] content are both required before a selected GPO can apply. [[loopback-processing|Loopback processing]] changes which GPO list supplies user settings and therefore changes the scope outcome for users on a given computer.

## Common misconceptions

- "Scope is decided at link time." Filtering and precedence happen at client processing time.
- "The GPMC Inheritance tab is the result." It omits site-linked policies, security filtering and WMI filtering [Microsoft Learn Training: Implement Group Policy Object scope and inheritance](https://learn.microsoft.com/en-us/training/modules/create-configure-group-policy-objects-active-directory/3-implement-object-scope-inheritance).
- "`gPLink` is read directly left-to-right to determine precedence." Appearance order defines link order, but GPMC order 1 is highest precedence and is processed last. One Learn article's reverse-reading prose is internally inconsistent; the protocol specification and GPMC documentation are authoritative.
- "If a GPO is in scope, every setting in it applies." Each CSE may merge, append or ignore settings independently.

## Defensive and administrative relevance

Scope review should be performed from both ends: which GPOs are linked to a container, and which GPOs actually applied to a representative principal. The first is configured evidence; the second is observed evidence. Security filtering is not a security boundary — a principal who can read a GPO can read preference configuration [Microsoft Learn Training: Diagnose Scope, Precedence, Filtering, and Targeting](https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope).

## Verification and investigation

Use GPMC's Group Policy Inheritance view for planning and `gpresult /h` or Group Policy Results for the observed result. Group Policy Modeling simulates scope under hypothetical placement or membership, but does not evaluate local GPOs [Microsoft Learn: Group Policy Modeling and Results in Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results).

## Limitations — what this page does not tell you

This page does not tell you the effective settings on any specific machine, the exact outcome of a particular WMI query, or the value produced by a given CSE's merge rules. It does not document cross-domain or forest-trust scope behavior in detail, nor does it establish that a site-to-subnet mapping is correct in a given environment.

## Related concepts

- [[gpo-links]] — link storage and per-link options
- [[security-filtering]] — Read and Apply Group Policy
- [[wmi-filtering]] — WQL-based targeting
- [[gp-inheritance]] — inheritance of linked policy
- [[lsdou]] — processing order
- [[gp-processing]] — the client pipeline
- [[gpos-and-effective-configuration]] — scope versus result
