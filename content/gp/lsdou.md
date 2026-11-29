---
title: "LSDOU"
section: gp
slug: lsdou
aliases: ["Local Site Domain OU", "Group Policy Processing Order"]
summary: "LSDOU is the fixed local -> site -> domain -> organizational unit order in which non-enforced Group Policy Objects are processed; it decides precedence for single-valued managed settings, not the merge behavior of additive extensions."
related:
  - link-order
  - gp-inheritance
  - enforced-gpos
  - block-inheritance
  - gp-processing
  - gpo-scope
  - loopback-processing
refs:
  - title: "[MS-GPOL] GPO Processing Order"
    author: "Microsoft Open Specifications"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/41d4bdd2-352b-46bc-a8a8-5eba011bab52"
    section: "GPO Processing Order"
    date: "2024-04-23"
  - title: "Group Policy processing for Windows"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing"
    section: "How Group Policy processing works; Enforced; Block Inheritance; Loopback"
    date: "2025-06-16"
  - title: "Diagnose Scope, Precedence, Filtering, and Targeting"
    author: "Microsoft Learn Training"
    url: "https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope"
    section: "Build the candidate list; Evaluate inheritance controls; Identify winning plus contributing sources"
    date: "2026-08-01"
  - title: "Group Policy scope in Windows"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-scope"
    section: "Linking; GPO conflict resolution"
    date: "2025-06-13"
  - title: "[MS-GPOL] Domain SOM Search"
    author: "Microsoft Open Specifications"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/08090b22-bc16-49f4-8e10-f27a8fb16d18"
    section: "gpLink and gpOptions format; link order"
    date: "2024-10-30"
  - title: "Group Policy Management Console in Windows"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-management-console"
    section: "Change GPO link order"
    date: "2025-05-14"
---

## Overview

LSDOU stands for Local, Site, Domain, Organizational Unit. It is the fixed sequence in which non-enforced Group Policy Objects (GPOs) are processed in an Active Directory Domain Services (AD DS) domain, and it is the basis of GPO precedence [Microsoft Learn: [MS-GPOL] GPO Processing Order](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/41d4bdd2-352b-46bc-a8a8-5eba011bab52). Because later application overwrites earlier application, a setting defined in an OU-linked GPO normally prevails over the same setting defined at the domain or site level. The order is a processing property, not stored in the GPO.

## Why this exists

Several GPOs can target the same user or computer at the same time. Without a deterministic ordering rule, a single-valued setting's value would depend on network timing. LSDOU turns applicable GPOs into an ordered list, making precedence reproducible [Microsoft Learn: Group Policy scope in Windows — GPO conflict resolution](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-scope).

## How the list is assembled

The client derives the order from the target's location:

1. The **local GPO** is processed first, for both computer and user policy.
2. **Site-linked GPOs** are discovered through a site SOM search; site membership depends on the computer's IP address matching an AD subnet.
3. **Domain-linked GPOs** are discovered through a domain SOM search that walks the object's distinguished name upward.
4. **OU-linked GPOs** follow, with the highest-level parent OU first and the OU containing the object last.
5. Within any one site, domain or OU, multiple links are processed in the administrator's [[link-order|link order]]; the link shown as order 1 has the highest precedence and is processed **last** [Microsoft Learn: Group Policy processing for Windows — how processing works](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing).

Scope metadata lives on the *scope of management* object, not on the GPO: `gPLink` and `gpOptions` on the site, domain or OU [Microsoft Learn: [MS-GPOL] Domain SOM Search](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/08090b22-bc16-49f4-8e10-f27a8fb16d18). The order in which GPO distinguished names appear in `gPLink` defines link order, with `GPLinkOptions` carrying per-link state bits.

## Inheritance controls modify the order

Two controls change which entries survive in the ordered list. [[block-inheritance|Block Inheritance]] is a **container** property (`gpOptions = 1`): a container refuses non-enforced links inherited from higher sites, domains or parent OUs, but it does not block GPOs linked directly to that container and does not block enforced parent links. [[enforced-gpos|Enforced]] is a **link** property (`GPLinkOptions` bit `0x2`): the link survives blocking, and its settings cannot be overridden by GPOs in lower containers. Because enforcement is per link, the same GPO can be enforced at one scope of management and not at another [Microsoft Learn: Diagnose Scope, Precedence, Filtering, and Targeting — inheritance controls](https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope).

**Figure: LSDOU processing stack and precedence.**
```mermaid
flowchart TD
    L["Local GPO"] --> S["Site-linked GPOs"]
    S --> D["Domain-linked GPOs"]
    D --> P["Parent OU GPOs"]
    P --> C["Child OU GPOs"]
    C --> W["Later GPO wins for a single value"]
    B["Block Inheritance: container property"] -.-> S
    B -.-> D
    E["Enforced: link property"] -.-> P
    W --> R["Resultant setting"]
```
The stack is processed top to bottom; a setting applied lower in the stack overwrites an earlier value when the setting is single-valued. Dashed arrows annotate the two controls that remove or protect entries: Block Inheritance acts on inherited container links, while Enforced acts on a specific link. The GPMC *Group Policy Inheritance* tab reflects link state, order, blocking and enforcement, but it still omits site links, security filtering and WMI filtering, so it is a planning aid rather than the effective result [Microsoft Learn: Implement Group Policy Object scope and inheritance — evaluating precedence](https://learn.microsoft.com/en-us/training/modules/create-configure-group-policy-objects-active-directory/3-implement-object-scope-inheritance).

**Sources:** [Microsoft Learn: [MS-GPOL] GPO Processing Order](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/41d4bdd2-352b-46bc-a8a8-5eba011bab52), [Microsoft Learn: Diagnose Scope, Precedence, Filtering, and Targeting](https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope), [Microsoft Learn: Group Policy scope in Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-scope).

## "Winning GPO" is not universal

LSDOU plus link order identifies the last writer, which is meaningful for **single-valued managed registry settings**. It does not fully describe extensions whose results are additive, ordered or merged. Startup scripts, multiple firewall rules, multiple preference items and security settings with extension-specific merge rules can all have several contributing GPOs; a correct analysis names both the winning GPO and every contributor [Microsoft Learn: Diagnose Scope, Precedence, Filtering, and Targeting — winning and contributing sources](https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope). The common statement that computer settings override user settings is a conflict-resolution generalization: computer and user policy are processed in separate phases and write to different registry hives, not as one combined list [Microsoft Learn: Group Policy processing for Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing).

## Concrete example

For `CN=Kim Askers,OU=Managers,OU=Research,OU=RandD,DC=corp,DC=contoso,DC=com`, the domain/OU scope-of-management chain is `OU=Managers`, `OU=Research`, `OU=RandD`, `DC=corp`, plus the computer's site [Microsoft Learn: Group Policy scope in Windows — linking](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-scope). Processing order is local -> site -> `DC=corp` -> `OU=RandD` -> `OU=Research` -> `OU=Managers`; within `OU=Managers`, the GPO shown as link order 1 is applied last. If three of those GPOs define the same single-valued policy, the order-1 OU GPO supplies the effective value. [[loopback-processing|Loopback processing]] can change which user GPO list is used, so the user-side result may come from a different chain than the computer-side result.

## Misconceptions and version-dependent behavior

- **"Link order 1 is applied first."** It has the highest precedence and is applied last within its scope of management [Microsoft Learn: Group Policy Management Console in Windows — change link order](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-management-console).
- **"Order can be read left-to-right from `gPLink`."** Appearance order defines link order, but one Learn prose passage describes a contradictory reverse reading. The protocol specification and GPMC documentation are the reliable references for precedence.
- **"Block Inheritance blocks every parent GPO."** It blocks only non-enforced inherited links; enforced links and directly linked GPOs remain.
- Earlier documentation states that each device has exactly one local GPO; modern Windows versions may expose more than one local policy store, so do not assume a single local entry without verification on the host.

## Defensive relevance and verification

Precedence is a frequent source of false conclusions in audits: a GPO visible in GPMC may be present but overridden, filtered or unlinked. Use [[gp-results]] or the `gpresult /h` report to see which GPO actually supplied a setting on a specific machine, and correlate with the Group Policy operational log when a GPO was denied [Microsoft Learn: Applying Group Policy troubleshooting guidance](https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/applying-group-policy-troubleshooting-guidance). Treat [[gpo-scope|scope]], filtering and precedence as separate questions rather than one.

## Limitations — What this page does not tell you

This page does not enumerate every GPO attribute, document the internal algorithm that builds the candidate list in protocol detail, define the exact per-CSE merge rules, or describe loopback in depth. It does not tell you the effective policy of a particular machine, the exact version integer semantics of `gpt.ini`, or whether a specific additive setting has one or several contributors; those require extension-specific analysis and local observation.

## Related concepts

[[link-order]], [[gp-inheritance]], [[enforced-gpos]], [[block-inheritance]], [[gp-processing]], [[gpo-scope]], [[loopback-processing]], [[gpos-and-effective-configuration]]
