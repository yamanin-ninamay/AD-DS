---
title: "Configuration Precedence"
section: eval
slug: configuration-precedence
aliases: ["Precedence", "Order of Precedence"]
summary: "Precedence is the ordered set of rules that decides which source contributes to a datum: GPO scope and link order, filtering, ACE order, channel semantics and local persistence all determine the eventual result."
evidence: calculated
related:
  - effective-state
  - lsdou
  - link-order
  - permission-evaluation
  - configuration-conflicts
  - direct-vs-policy-configuration
  - policy-vs-preference
  - source-vs-result
refs:
  - title: "[MS-GPOL] GPO Processing Order"
    author: "Microsoft Open Specifications"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/41d4bdd2-352b-46bc-a8a8-5eba011bab52"
    section: "LSDOU for non-enforced GPOs"
    date: "2024-04-23"
  - title: "[MS-GPOL] Domain SOM Search"
    author: "Microsoft Open Specifications"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/08090b22-bc16-49f4-8e10-f27a8fb16d18"
    section: "gpLink format; GPLinkOptions; gpOptions"
    date: "2024-10-30"
  - title: "Diagnose Scope, Precedence, Filtering, and Targeting"
    author: "Microsoft Learn Training"
    url: "https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope"
    section: "Candidate list; winning and contributing sources; inheritance controls"
    date: "2026-08-01"
  - title: "Order of ACEs in a DACL"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/order-of-aces-in-a-dacl"
    section: "Preferred order and API append behavior"
    date: "2018-05-31"
  - title: "MS-DTYP 2.5.3.2 Access Check Algorithm Pseudocode"
    author: "Microsoft Open Specifications"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/4f1bbcbb-814a-4c70-a11e-2a5b8779a6f9"
    section: "ACE walk; NULL and empty DACL; owner rights"
    date: "2024-10-30"
  - title: "Get-ADUserResultantPasswordPolicy"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/powershell/module/activedirectory/get-aduserresultantpasswordpolicy?view=windowsserver2025-ps"
    section: "Resultant PSO precedence algorithm"
    date: "2016-12-27"
  - title: "Security policy settings"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings"
    section: "Processing order; DC merging; persistence"
    date: "2017-04-19"
---

## Overview

Precedence is the rule set that resolves competition between sources. When two Group Policy Objects (GPOs) set the same registry value, when an explicit ACE and an inherited ACE both match a request, or when a direct edit meets a managed policy value, something must decide which contribution matters. The answer is produced by different algorithms in different subsystems; it is a **calculated** result, not a property of any one store. [[effective-state]] is the outcome; [[source-vs-result]] names the evidence layers.

## Why this exists

Reading a single object cannot tell you which value will be enforced. A setting may be authored in several GPOs, filtered out for this principal, overridden by a closer container, merged by an extension, or replaced on the next refresh. Directory permissions depend on ACE order and token contents. Without an explicit precedence model, an auditor mistakes the most visible source for the winning one. [[configuration-conflicts]] catalogs the resulting failure patterns.

## Group Policy order

Scope is established by linking a GPO to a site, domain or organizational unit; the link metadata lives in `gPLink` and `gpOptions` on that scope-of-management object, with the order of GPO DNs in `gPLink` defining link order [Microsoft Open Specifications: MS-GPOL Domain SOM Search](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/08090b22-bc16-49f4-8e10-f27a8fb16d18). Non-enforced GPOs are processed in **LSDOU** order — Local, Site, Domain, Organizational Unit, with parent OUs before child OUs [Microsoft Open Specifications: MS-GPOL GPO Processing Order](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/41d4bdd2-352b-46bc-a8a8-5eba011bab52). Within one container, link order 1 has the highest precedence and is processed last, so it wins a single-valued conflict [Microsoft Learn: Diagnose Scope, Precedence, Filtering, and Targeting](https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope).

Two controls modify that order. [[block-inheritance|Block Inheritance]] is a **container** property (`gpOptions = 1`) that stops non-enforced inherited links; [[enforced-gpos|Enforced]] is a **link** property that survives blocking and resists lower-level overrides. The same GPO can be enforced at one link and not at another [Microsoft Learn: Set-GPInheritance](https://learn.microsoft.com/en-us/powershell/module/grouppolicy/set-gpinheritance?view=windowsserver2025-ps). Filtering is a separate step: [[security-filtering|security filtering]] requires Read plus Apply Group Policy on the GPC, and [[wmi-filtering|WMI filtering]] runs on the client. A filter decides whether a GPO is in the running; it is not itself a precedence rank. [[loopback-processing|Loopback]] changes which GPO list supplies user settings.

The phrase "winning GPO" is only complete for single-valued managed settings. Startup scripts, preference items, firewall rules and security settings may accumulate from several GPOs, so the correct question is both "which has precedence?" and "does this extension use replace, merge, append or ordered processing?" [Microsoft Learn: Diagnose Scope, Precedence, Filtering, and Targeting](https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope). On domain controllers, password, Kerberos and some security options merge only from domain-root-linked GPOs [Microsoft Learn: Security policy settings](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings).

## ACL evaluation order

For permissions, precedence is the order in which ACEs are examined against a token. The preferred order is explicit deny, explicit allow, then inherited ACEs in inheritance generation order with deny before allow within each generation [Microsoft Learn: Order of ACEs in a DACL](https://learn.microsoft.com/en-us/windows/win32/secauthz/order-of-aces-in-a-dacl). Evaluation stops as soon as a matching deny applies or all requested rights have been allowed; rights from multiple allow ACEs accumulate. "Deny overrides" is therefore a practical consequence of first-match termination plus canonical ordering, not a universal independent rule — a completed allow can preempt a later deny. Append-style APIs do not enforce that order themselves [Microsoft Learn: Order of ACEs in a DACL](https://learn.microsoft.com/en-us/windows/win32/secauthz/order-of-aces-in-a-dacl). An absent DACL grants all access while a present, empty DACL denies all, with owner rights handled separately by the algorithm [Microsoft Open Specifications: MS-DTYP Access Check Algorithm](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/4f1bbcbb-814a-4c70-a11e-2a5b8779a6f9). [[permission-evaluation]] is the canonical treatment; [[inheritance]] explains how inherited ACEs arrive.

## Channels, defaults and other resolvers

Three write channels compete on a host. Managed [[registry-policy-and-admx|policy]] uses reserved registry keys and is rewritten or removed at refresh; [[policy-vs-preference|preferences]] use ordinary locations and tattoo; [[direct-vs-policy-configuration|direct edits]] use the same ordinary locations a user would edit and can be overwritten only where policy reasserts the value [Microsoft Learn: Define GPOs](https://learn.microsoft.com/en-us/training/modules/implement-group-policy-objects/2-define-gpos). Security settings add `Secedit.sdb` history: when a policy stops defining a value, a prior stored value may be restored rather than a theoretical default [Microsoft Learn: Security policy settings](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings).

Other resolvers follow the same pattern. Fine-grained password policy precedence prefers a PSO linked directly to the user; where several PSOs apply, the lowest `msDS-PasswordSettingsPrecedence` value wins [Microsoft Learn: Get-ADUserResultantPasswordPolicy](https://learn.microsoft.com/en-us/powershell/module/activedirectory/get-aduserresultantpasswordpolicy?view=windowsserver2025-ps). Group-linked PSOs are compared only when no direct assignment resolves the question. Basic and advanced audit policy are not additive layers; the "Force audit policy subcategory settings" security option decides which mechanism is authoritative [Microsoft Learn: Advanced security auditing FAQ](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/auditing/advanced-security-auditing-faq). In every case, a documented default is only an input; [[default-vs-customized]] explains why it cannot be treated as environment truth.

**Figure: Where precedence is applied.**

Scope selection and extension semantics resolve configuration; a separate ordered evaluation resolves access decisions.

```mermaid
flowchart TD
  A["Local site domain and OU GPOs"] --> F["Candidate list from gPLink"]
  B["Enforced and Block Inheritance"] --> F
  F --> G["Security and WMI filters"]
  G --> H["LSDOU and link order"]
  H --> I["Winner or merged contributors"]
  J["Direct edits and preferences"] --> K["Applied host state"]
  I --> K
  L["Stored ACL and ACE order"] --> M["Access decision for one token"]
  K --> M
```

**Sources:** [MS-GPOL Domain SOM Search](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/08090b22-bc16-49f4-8e10-f27a8fb16d18), [MS-GPOL GPO Processing Order](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/41d4bdd2-352b-46bc-a8a8-5eba011bab52), [Diagnose Scope, Precedence, Filtering, and Targeting](https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope), [Order of ACEs in a DACL](https://learn.microsoft.com/en-us/windows/win32/secauthz/order-of-aces-in-a-dacl), [MS-DTYP Access Check Algorithm](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/4f1bbcbb-814a-4c70-a11e-2a5b8779a6f9).

## Common misconceptions

| Misconception | Accurate model |
|---|---|
| Link order 1 is applied first | It has highest precedence and is processed last within the container. |
| The closest OU always wins | Only for single-valued settings; additive extensions can have several contributors. |
| Any deny always wins | A matching deny wins if examined before the request is fully satisfied; ordering is a convention callers must maintain. |
| Removing the GPO restores the default | Security settings and preferences can tattoo, leaving the prior or last value in place. |

## Verification

Establish the candidate list from `gPLink`, confirm link state and enforcement, then determine the extension's combination rule, and finally inspect the host with [[gp-results]] and the relevant subsystem tool. For permissions, dump the descriptor, check ACE order and inheritance flags, then inspect the current token before evaluating the requested right. [[gp-modeling|Modeling]] is a simulation and omits local GPOs [Microsoft Learn: Group Policy Modeling and Results in Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results).

## Limitations — What this page does not tell you

This page does not list per-CSE merge algorithms in full, give exact refresh intervals, compute a winner for an actual environment, or document conditional-ACE and claim evaluation in depth. It does not cover MDM/CSP precedence, Entra ID policy, or every schema-default rule. The GPMC inheritance view omits site links, security filtering and WMI filtering and is a planning aid only. Some linked Microsoft pages contain version-dependent or internally inconsistent prose about `gPLink` reading direction; the protocol specification and the troubleshooting module are authoritative here.

## Related concepts

[[effective-state]], [[lsdou]], [[link-order]], [[enforced-gpos]], [[block-inheritance]], [[security-filtering]], [[wmi-filtering]], [[loopback-processing]], [[permission-evaluation]], [[ace]], [[inheritance]], [[configuration-conflicts]], [[direct-vs-policy-configuration]], [[default-vs-customized]], [[source-vs-result]]
