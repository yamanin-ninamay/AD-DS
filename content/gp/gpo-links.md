---
title: "GPO Links"
section: gp
slug: gpo-links
aliases: ["GPO Link", "gPLink"]
summary: "A GPO link is metadata on a site, domain or OU that places a GPO in scope; link order and per-link options are encoded in the SOM's gPLink attribute."
related:
  - gpo-scope
  - link-order
  - gpo-structure
  - organizational-units
  - sites-and-subnets
  - gp-processing
  - gp-inheritance
refs:
  - title: "[MS-GPOL] Domain SOM Search"
    author: "Microsoft Open Specifications (cindyle)"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/08090b22-bc16-49f4-8e10-f27a8fb16d18"
    section: "gpLink format; GPLinkOptions bitmask; gpOptions"
    date: "2024-10-30"
  - title: "Group Policy scope in Windows"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-scope"
    section: "What is a scope?; Linking; GPLink attribute"
    date: "2025-06-13"
  - title: "Group Policy Management Console in Windows"
    author: "Microsoft (Orin-Thomas)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-management-console"
    section: "Link a GPO; Unlink a GPO; Change GPO link order"
    date: "2025-05-14"
  - title: "Diagnose Scope, Precedence, Filtering, and Targeting"
    author: "Microsoft Learn Training (Orin-Thomas)"
    url: "https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope"
    section: "Build the candidate list; evaluate inheritance controls"
    date: "2026-08-01"
---

## Overview

A GPO link is the association between a [[gpo-structure|Group Policy Object]] and a scope of management (SOM): a [[sites-and-subnets|site]], the domain, or an [[organizational-units|organizational unit]]. A GPO cannot be linked directly to a user or computer object. Linking makes the GPO a *candidate*; whether its settings apply still depends on filtering, precedence and application [Microsoft Learn: Group Policy scope in Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-scope).

## Where the data lives

Link metadata is stored on the SOM object, not on the GPO. The `gPLink` attribute contains an ordered list of GPO distinguished names with per-link options, and `gpOptions` on the same object holds the Block Inheritance flag [Microsoft Open Specifications: MS-GPOL Domain SOM Search](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/08090b22-bc16-49f4-8e10-f27a8fb16d18).

```
[<GPO DN_1>;<GPLinkOptions_1>][<GPO DN_2>;<GPLinkOptions_2>]...[<GPO DN_n>;<GPLinkOptions_n>]
```

| `GPLinkOptions` | Meaning |
|---|---|
| `0x00000000` | Link enabled, not enforced |
| `0x00000001` | Link disabled / ignored |
| `0x00000002` | Link enforced |
| `0x00000003` | Link disabled; ignored wins over enforced |

Each link on a multiply-linked GPO has its own options. That is how the same GPO can be enforced at one SOM and not enforced at another.

## How it works

The client reads `gPLink` and `gpOptions` for each SOM in the target's path: site links from a site search, then domain and OU links from a subtree search up to the domain root. The appearance order of GPO DNs in `gPLink` defines [[link-order|link order]]. GPMC displays link order 1 as highest precedence, and that link is processed *last* within a SOM so it wins for single-valued settings [Microsoft Learn: Group Policy Management Console in Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-management-console).

**Version-dependent documentation discrepancy.** The "Group Policy scope in Windows" article contains prose describing GPOs as read left-to-right but applied in reverse, while also saying the last GPO has highest precedence. The protocol specification states only that appearance order defines link order, and the GPMC and advanced-troubleshooting pages state that order 1 is highest precedence and processed last. Treat the protocol specification and GPMC documentation as authoritative and the contradictory prose as unreliable; verify link order in the environment rather than relying on that sentence.

## Relationships

- A link is not the GPO. Unlinking does not delete the GPO, and deleting a GPO in its home domain does not remove links held in other domains.
- A link is not [[gpo-scope|scope]] on its own: [[security-filtering|security filtering]] and [[wmi-filtering|WMI filtering]] further narrow the candidate list.
- [[enforced-gpos|Enforcement]] is a property of the link; [[block-inheritance|Block Inheritance]] is a property of the container. See [[gp-inheritance]].

## Common misconceptions

- "Link order 1 is applied first." It is applied last and has highest precedence.
- "Disabled link means deleted GPO." The GPO and its settings remain in storage.
- "Links live with the GPO." They live on site, domain and OU objects.

## Verification and investigation

Inspect `gPLink` and `gpOptions` on the SOM object with directory tools such as [[adsi-edit|ADSI Edit]], or use GPMC's linked-GPO view. GPMC's Group Policy Inheritance tab is a planning aid: it does not incorporate site-linked policies, security filtering or WMI filtering [Microsoft Learn Training: Implement Group Policy Object scope and inheritance](https://learn.microsoft.com/en-us/training/modules/create-configure-group-policy-objects-active-directory/3-implement-object-scope-inheritance). `gpresult /h` shows what actually applied.

## Limitations — what this page does not tell you

This page does not tell you whether a linked GPO's settings actually reach a particular user or computer, the exact version semantics of every link option in all Windows releases, or the health of the underlying [[gpc|GPC]] and [[gpt|GPT]]. It does not enumerate site-link behavior across domains or document cross-domain linking performance in detail.

## Related concepts

- [[gpo-scope]] — how links combine with filtering
- [[link-order]] — precedence within a SOM
- [[gpo-structure]] — the linked object
- [[organizational-units]] and [[sites-and-subnets]] — the SOMs
- [[gp-inheritance]] — how links propagate down the hierarchy
- [[gp-processing]] — how the client reads links
