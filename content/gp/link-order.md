---
title: "Link Order"
section: gp
slug: link-order
aliases: ["GPO Precedence", "Link Priority"]
summary: "Link order is the position of a GPO's DN in a SOM's gPLink list; GPMC order 1 has highest precedence and is processed last."
related:
  - gpo-links
  - lsdou
  - gp-inheritance
  - enforced-gpos
  - gpo-scope
  - gpos-and-effective-configuration
refs:
  - title: "[MS-GPOL] Domain SOM Search"
    author: "Microsoft Open Specifications (cindyle)"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/08090b22-bc16-49f4-8e10-f27a8fb16d18"
    section: "gpLink appearance order defines link order"
    date: "2024-10-30"
  - title: "Group Policy Management Console in Windows"
    author: "Microsoft (Orin-Thomas)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-management-console"
    section: "Change GPO link order"
    date: "2025-05-14"
  - title: "Diagnose Scope, Precedence, Filtering, and Targeting"
    author: "Microsoft Learn Training (Orin-Thomas)"
    url: "https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope"
    section: "Build the candidate list; identify winning plus contributing sources"
    date: "2026-08-01"
  - title: "Group Policy scope in Windows"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-scope"
    section: "GPO conflict resolution; GPLink attribute"
    date: "2025-06-13"
---

## Overview

Link order is the precedence of GPOs linked to the same site, domain or organizational unit. It is distinct from the [[lsdou|site/domain/OU hierarchy]]: hierarchy order selects which containers are processed, while link order selects which GPO wins *within* one container [Microsoft Learn: Group Policy scope in Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-scope).

## Where the data lives

Order is encoded by the sequence of GPO distinguished names in the SOM's `gPLink` attribute; there is no separate precedence number on the GPO. The protocol specification states that appearance order defines link order [Microsoft Open Specifications: MS-GPOL Domain SOM Search](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/08090b22-bc16-49f4-8e10-f27a8fb16d18). GPMC displays the same list with link order 1 at the top.

## How it works

- GPMC link order 1 has the **highest precedence**.
- The client processes lower-precedence links first and the order-1 link **last** within that container.
- For a single-valued managed setting, the last writer wins. Combined with [[gp-inheritance|hierarchy inheritance]], this means the child OU's order-1 link normally supplies the value for a user or computer in that OU [Microsoft Learn Training: Diagnose Scope, Precedence, Filtering, and Targeting](https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope).
- [[enforced-gpos|Enforced]] links and [[block-inheritance|Block Inheritance]] modify which links participate and which values can be overridden, so they must be read together with the numeric order.

| GPMC display | Processing sequence within the SOM | Precedence |
|---|---|---|
| Link order 1 | Last | Highest |
| Link order 2 | Before order 1 | Lower |
| Link order n | Earlier (first among these) | Lowest |

## Version-dependent documentation discrepancy

The "Group Policy scope in Windows" article contains a passage saying GPOs are read left-to-right but applied in reverse, while also stating that the last GPO in the sequence has highest precedence. MS-GPOL states only that appearance order defines link order; the GPMC page and the advanced-troubleshooting module state that order 1 is highest precedence and processed last. Treat the protocol specification and the GPMC/troubleshooting pages as authoritative, flag the contradictory prose as unreliable, and verify the effective order in the environment with a results report [Microsoft Learn: Group Policy Management Console in Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-management-console).

## "Winning GPO" is not the whole story

Precedence determines the source of a single-valued managed registry setting. Extensions that append or merge — scripts, multiple firewall rules, preference items and security settings with their own merge rules — can produce an effective result with several contributing GPOs. The correct diagnostic question is therefore two-part: which GPO has precedence for this setting, and what are this extension's combination semantics [Microsoft Learn Training: Diagnose Scope, Precedence, Filtering, and Targeting](https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope).

## Common misconceptions

- "Order 1 is applied first." It is applied last and therefore wins on conflict.
- "Link order is stored on the GPO." It is stored on the SOM's `gPLink`.
- "Moving a GPO up always changes the effective setting." Only if the setting is single-valued and the competing GPOs both pass filtering and apply to the same target.

## Defensive and administrative relevance

When auditing a setting, record both the link order and the filtering outcome; a higher-precedence GPO that was denied by security or WMI filtering cannot supply the value. [[gpo-auditing]] that records only precedence will overstate the influence of a GPO.

## Verification and investigation

Read link order in GPMC for planning and confirm the actual winning GPO with `gpresult /h` or Group Policy Results. Group Policy Modeling reports precedence for a simulated scenario but omits local GPOs. Compare with [[gpos-and-effective-configuration]] for why a "winning" GPO may still not explain observed local state.

## Limitations — what this page does not tell you

This page does not tell you which setting value is effective on a machine, how a specific extension combines multiple contributions, or the outcome of filtering for a given principal. It does not document cross-domain precedence beyond the documented SOM chain, nor local GPO precedence in modern multi-LGPO scenarios.

## Related concepts

- [[gpo-links]] — the attribute that encodes order
- [[lsdou]] — container-level processing order
- [[gp-inheritance]] — parent-to-child propagation
- [[enforced-gpos]] — enforcement of a link
- [[block-inheritance]] — container-level blocking
- [[gpo-scope]] — order as the last stage of the funnel
