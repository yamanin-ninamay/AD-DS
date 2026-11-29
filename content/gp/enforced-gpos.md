---
title: "Enforced GPOs"
section: gp
slug: enforced-gpos
aliases: ["No Override", "Enforced Link"]
summary: "Enforcement is a per-link option that preserves a GPO link through Block Inheritance and prevents lower containers from overriding its settings."
related:
  - gpo-links
  - block-inheritance
  - gp-inheritance
  - link-order
  - gpo-scope
  - gp-processing
refs:
  - title: "Group Policy processing for Windows"
    author: "Microsoft (Orin-Thomas)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing"
    section: "Enforced GPOs; Block Inheritance"
    date: "2025-06-16"
  - title: "[MS-GPOL] Domain SOM Search"
    author: "Microsoft Open Specifications (cindyle)"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/08090b22-bc16-49f4-8e10-f27a8fb16d18"
    section: "GPLinkOptions bitmask and gpOptions"
    date: "2024-10-30"
  - title: "Diagnose Scope, Precedence, Filtering, and Targeting"
    author: "Microsoft Learn Training (Orin-Thomas)"
    url: "https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope"
    section: "Evaluate inheritance controls; link versus container property"
    date: "2026-08-01"
  - title: "Set-GPInheritance (GroupPolicy)"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/powershell/module/grouppolicy/set-gpinheritance?view=windowsserver2025-ps"
    section: "Description and notes: enforced links cannot be blocked"
    date: "n.d."
  - title: "Implement Group Policy Object scope and inheritance"
    author: "Microsoft Learn Training"
    url: "https://learn.microsoft.com/en-us/training/modules/create-configure-group-policy-objects-active-directory/3-implement-object-scope-inheritance"
    section: "Evaluating precedence"
    date: "n.d."
---

## Overview

Enforced is an option on a GPO **link**, historically called **No Override**. An enforced link is not ignored by [[block-inheritance|Block Inheritance]], and its settings cannot be overridden by GPOs in lower containers [Microsoft Learn: Group Policy processing for Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing).

## Where the data lives

Enforcement is one bit in `GPLinkOptions` on a link entry in the SOM's `gPLink` attribute: `0x00000002`. It is not a property of the GPO and not a property of the container. If a disabled bit (`0x1`) and the enforced bit are both present, the link is ignored — the disabled option wins [Microsoft Open Specifications: MS-GPOL Domain SOM Search](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/08090b22-bc16-49f4-8e10-f27a8fb16d18).

| Property | Kind | Stored on | Consequence |
|---|---|---|---|
| Enforced | Link option | `gPLink` entry on a SOM | Survives blocking; resists lower-container override |
| Block Inheritance | Container option | `gpOptions` on a SOM | Ignores non-enforced links from higher SOMs |
| Link order | Link position | Sequence of DNs in `gPLink` | Precedence within the SOM |

## How it works

1. The client collects candidate links at each SOM in the target's path.
2. Where a container sets `gpOptions = 1`, non-enforced links from higher sites, domains and parent OUs are discarded; enforced entries remain.
3. Enforced settings cannot be overridden by non-enforced GPOs lower in the hierarchy. If several enforced links exist at the same SOM, the highest-precedence enforced link wins according to [[link-order|link order]].
4. The GPO must still pass [[security-filtering|security filtering]] and [[wmi-filtering|WMI filtering]], and its [[gpc|GPC]] and [[gpt|GPT]] must be readable. Enforcement affects precedence and inheritance, not access to the policy or success of its processing [Microsoft Learn Training: Diagnose Scope, Precedence, Filtering, and Targeting](https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope).

Because enforcement is per link, one GPO can be enforced at one OU and not enforced at another. This is why "that GPO is enforced" is an incomplete statement: the link must be named [Microsoft Learn: Set-GPInheritance](https://learn.microsoft.com/en-us/powershell/module/grouppolicy/set-gpinheritance?view=windowsserver2025-ps).

## Common misconceptions

- "Enforcement means the setting can never change." It overrides lower-container GPOs for the same single-valued setting; direct local configuration, extension-specific merge behavior and later policy changes still matter.
- "Enforced GPOs ignore filtering." They do not; filtering is a separate stage.
- "Enforcement is a GPO property." It is a link property; the link's container and order must also be known.
- "Enforced equals Block Inheritance." They are opposite-side controls on different objects.

## Defensive and administrative relevance

Enumerate enforced links when auditing why a value cannot be changed at a child OU. Enforcement is frequently used for baseline security settings, but it also makes exceptions harder to implement and can mask a conflicting GPO that appears correctly configured. Combine this review with [[gpo-auditing]] and [[gpos-and-effective-configuration]].

## Verification and investigation

Inspect `gPLink` on each relevant SOM for the `0x2` bit, and use GPMC's link view to see which links are marked Enforced. The GPMC Group Policy Inheritance tab shows the planning precedence but omits site links, security filtering and WMI filtering, so it is not proof of the effective result [Microsoft Learn Training: Implement Group Policy Object scope and inheritance](https://learn.microsoft.com/en-us/training/modules/create-configure-group-policy-objects-active-directory/3-implement-object-scope-inheritance). Confirm with `gpresult /h` on a representative machine.

## Limitations — what this page does not tell you

This page does not tell you the effective value of any setting, whether a particular enforced GPO actually applied on a machine, or how a given extension merges multiple contributing GPOs. It does not document all version-specific behavior of enforcement across Windows releases, nor the exact processing position of enforced versus non-enforced links beyond the documented precedence effects.

## Related concepts

- [[gpo-links]] — where enforcement is stored
- [[block-inheritance]] — the container-level control it resists
- [[gp-inheritance]] — the hierarchy being modified
- [[link-order]] — precedence among enforced links
- [[gpo-scope]] — enforcement within the scope funnel
- [[gp-processing]] — client evaluation of link options
