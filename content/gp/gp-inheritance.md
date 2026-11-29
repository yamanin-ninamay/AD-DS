---
title: "GPO Inheritance"
section: gp
slug: gp-inheritance
aliases: ["GPO Inheritance"]
summary: "GPO inheritance is the propagation of linked policy down the site, domain and OU hierarchy through processing order; it is not ACL inheritance."
related:
  - lsdou
  - gpo-links
  - block-inheritance
  - enforced-gpos
  - link-order
  - inheritance
  - gpo-scope
refs:
  - title: "[MS-GPOL] GPO Processing Order"
    author: "Microsoft Open Specifications (cindyle)"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/41d4bdd2-352b-46bc-a8a8-5eba011bab52"
    section: "LSDOU order for non-enforced GPOs"
    date: "2024-04-23"
  - title: "[MS-GPOL] Domain SOM Search"
    author: "Microsoft Open Specifications (cindyle)"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/08090b22-bc16-49f4-8e10-f27a8fb16d18"
    section: "gpLink format; gpOptions; link options"
    date: "2024-10-30"
  - title: "Group Policy processing for Windows"
    author: "Microsoft (Orin-Thomas)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing"
    section: "Enforced GPOs; Block Inheritance"
    date: "2025-06-16"
  - title: "Diagnose Scope, Precedence, Filtering, and Targeting"
    author: "Microsoft Learn Training (Orin-Thomas)"
    url: "https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope"
    section: "Evaluate inheritance controls; build the candidate list"
    date: "2026-08-01"
  - title: "Implement Group Policy Object scope and inheritance"
    author: "Microsoft Learn Training"
    url: "https://learn.microsoft.com/en-us/training/modules/create-configure-group-policy-objects-active-directory/3-implement-object-scope-inheritance"
    section: "Evaluating precedence; Inheritance tab limitations"
    date: "n.d."
---

## Overview

GPO inheritance is the fact that a policy linked to a parent container affects objects in descendant containers. It is a consequence of [[lsdou|processing order]]: the client walks from the site and domain down through each parent [[organizational-units|organizational unit]] to the object's own OU, applying GPOs along the way [Microsoft Open Specifications: MS-GPOL GPO Processing Order](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/41d4bdd2-352b-46bc-a8a8-5eba011bab52).

**This is not [[inheritance|ACL inheritance]].** ACL inheritance propagates ACEs from a parent securable object to children according to inheritance flags. GPO inheritance copies no settings and no security descriptor down the tree; it is a processing rule that makes a client consider links found at higher containers. The two mechanisms are unrelated and are documented on separate pages.

## Where the information lives

Nothing called "inherited policy" is stored on a child object. The only stored data is link metadata: `gPLink` and `gpOptions` on each site, domain or OU object, plus the [[gpc|GPC]] and [[gpt|GPT]] in the GPO's home domain [Microsoft Open Specifications: MS-GPOL Domain SOM Search](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/08090b22-bc16-49f4-8e10-f27a8fb16d18). Inheritance is therefore a *derived* behavior of the evaluation, not a configured datum.

## How it works

1. The client determines the target's site and the OU path from its distinguished name.
2. It collects enabled links at the site, domain and each OU from the domain root downward. A GPO linked to a parent OU is thus included when processing a user or computer in a child OU.
3. GPOs are processed Local -> Site -> Domain -> parent OU -> child OU. Within each container, [[link-order|link order]] applies. Non-enforced GPOs follow this order; enforcement changes which links survive and which values can be overridden [Microsoft Learn: Group Policy processing for Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing).
4. For a single-valued managed registry setting, the last writer wins, so a child-OU GPO normally overrides a parent-OU GPO. Additive and ordered extensions may combine contributions from several GPOs, in which case no single "winner" exists [Microsoft Learn Training: Diagnose Scope, Precedence, Filtering, and Targeting](https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope).

## Controls on inheritance

| Control | Kind | Stored in | Effect |
|---|---|---|---|
| [[block-inheritance\|Block Inheritance]] | Container property | `gpOptions = 1` on the SOM | Ignores non-enforced links from higher containers; does not block links at the container itself or enforced parent links |
| [[enforced-gpos\|Enforced]] | Link property | `GPLinkOptions 0x2` on an entry in `gPLink` | Link survives blocking and its settings cannot be overridden by lower containers; same GPO may be enforced on one link but not another |

The container-versus-link distinction is the central operational detail: blocking and enforcement act on different objects [Microsoft Learn Training: Diagnose Scope, Precedence, Filtering, and Targeting](https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope).

## Common misconceptions

- "Inherited GPO settings are copied into child OUs." They are not; only link metadata exists.
- "GPO inheritance is the same as the [[inheritance|inheritance flags]] on an ACE." Different store, different mechanism, different result.
- "The GPMC Inheritance tab is authoritative." It shows net precedence including link state, order, blocking and enforcement, but omits site-linked policies, [[security-filtering|security filtering]] and [[wmi-filtering|WMI filtering]] [Microsoft Learn Training: Implement Group Policy Object scope and inheritance](https://learn.microsoft.com/en-us/training/modules/create-configure-group-policy-objects-active-directory/3-implement-object-scope-inheritance).

## Defensive and administrative relevance

When explaining why a machine received a setting, identify the SOM that supplied it: the value may come from a GPO linked several levels above. When explaining why it did not, check whether blocking, filtering, an unlinked GPO or a higher-precedence value is responsible. [[gpo-auditing]] should record link placement and inheritance controls together.

## Verification and investigation

Read `gpOptions` and `gPLink` on each SOM in the object's path, then compare with `gpresult /h` or Group Policy Results for a real principal. Treat the inheritance tab as a planning aid only.

## Limitations — what this page does not tell you

This page does not tell you the effective value of any setting on a particular machine, how a specific CSE merges additive data, or whether loopback changes the GPO list for a user. It does not document ACL inheritance, the internal format of `gpOptions` beyond the documented flag value, or site placement correctness.

## Related concepts

- [[lsdou]] — the processing order that produces inheritance
- [[gpo-links]] — where link metadata is stored
- [[block-inheritance]] — the container-level control
- [[enforced-gpos]] — the link-level control
- [[link-order]] — precedence within one container
- [[inheritance]] — the unrelated ACL concept
- [[gpo-scope]] — inheritance as part of scope
