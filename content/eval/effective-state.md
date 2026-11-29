---
title: "Effective State"
section: eval
slug: effective-state
aliases: ["Effective Configuration", "Actual State"]
summary: "Effective state is what a system actually enforces after sources, precedence, evaluation and time have acted — a per-machine, per-principal and per-moment fact that no single console displays in full."
evidence: effective
related:
  - gpos-and-effective-configuration
  - permission-evaluation
  - effective-permissions
  - gp-results
  - configuration-precedence
  - source-vs-result
  - configuration-verification
  - bh-vs-effective-state
refs:
  - title: "MS-DTYP 2.5.3.2 Access Check Algorithm Pseudocode"
    author: "Microsoft Open Specifications"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/4f1bbcbb-814a-4c70-a11e-2a5b8779a6f9"
    section: "NULL and empty DACL; owner rights; ACE evaluation; CAP"
    date: "2024-10-30"
  - title: "Security policy settings"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings"
    section: "Processing order; security settings policy processing; persistence"
    date: "2017-04-19"
  - title: "Group Policy Modeling and Results in Windows"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results"
    section: "Group Policy Results; Group Policy Modeling; local GPO caveat"
    date: "2024-04-16"
  - title: "Access Tokens"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/access-tokens"
    section: "Token contents; token creation at logon"
    date: "2025-07-08"
  - title: "Group membership changes do not update over some VPN connections"
    author: "Microsoft Support"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-client/group-policy/group-membership-changes-not-updating-over-some-vpn-connections"
    section: "Cached security context; effects on Group Policy reporting"
    date: "2026-02-12"
  - title: "AuditPol and Local Security Policy results may differ"
    author: "Microsoft Support"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/auditpol-local-security-policy-results-differ"
    section: "Cause and resolution"
    date: "2026-02-12"
---

## Overview

Effective state is the configuration or security decision that is actually in force on a system at a given moment. It is the end of a chain: stored source data is selected and filtered, competing settings are resolved, a component applies the result, an evaluator combines it with a security context, and an observer reports a subset of that result. [[source-vs-result]] classifies each link; [[gpos-and-effective-configuration]] covers the Group Policy half of the divergence in detail. Effective state is not a stored attribute and cannot be read from a single administrative console.

## Why this exists

Administrators commonly say "the GPO says X" or "the ACL grants X" when they mean "the host enforces X." Those are different claims. A GPO stores intent in the [[gpc|GPC]] and [[gpt|GPT]]; an ACL stores an instruction in a descriptor; a policy database stores a staged value. Only after discovery, filtering, precedence, application and evaluation does an outcome exist — and that outcome may be altered later by a direct edit, a refresh, a new logon or a tattooed value.

## Technical definition

Three qualifiers make the term precise:

1. **Per-machine or per-object.** A registry value is effective on one host; a DACL decision is effective on one object.
2. **Per-principal.** [[effective-permissions|Effective access]] is computed for one token, one object and a requested right. The same descriptor can yield different answers for different principals.
3. **Per-moment.** A token is fixed at logon, a policy is refreshed on a timer, and audit events exist only if their prerequisites held when the access occurred.

The access-check algorithm makes the third point concrete: it walks ACEs in order, stops when all requested rights are allowed or a matching deny is encountered, ignores disabled group SIDs, and treats an absent DACL differently from an empty one [Microsoft Open Specifications: MS-DTYP Access Check Algorithm Pseudocode](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/4f1bbcbb-814a-4c70-a11e-2a5b8779a6f9). That decision is **calculated**, not stored. [[permission-evaluation]] is the canonical algorithm page.

## Direct configuration, policy and GPO order

Configuration reaches a host through several channels. Managed policy writes to reserved registry branches, is reapplied each refresh and is removed when the GPO falls out of scope; preferences write to ordinary locations and tattoo by default; a direct edit writes to the same ordinary location a preference uses and can persist until the next refresh [Microsoft Learn: Define GPOs](https://learn.microsoft.com/en-us/training/modules/implement-group-policy-objects/2-define-gpos). [[direct-vs-policy-configuration]] compares the channels; [[policy-vs-preference]] explains why they occupy different keys.

For managed settings, [[configuration-precedence|precedence]] follows local -> site -> domain -> OU (parent before child), with link order deciding the winner inside a scope container and Enforced and Block Inheritance modifying the candidate list. "Last writer wins" applies to single-valued settings; scripts, preference items, firewall rules and merged security settings can have several contributing sources [Microsoft Learn: Security policy settings](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings). A direct local edit may therefore be overwritten at the next refresh — or may survive if it was written to an unmanaged preference location.

## ACL evaluation as effective state

Directory and resource ACLs are evaluated by different components but share the same model. A stored ACE is a configured instruction; the effective result also depends on inheritance flags, ACE order, owner rights, SID history, deny-only or disabled group SIDs, and token composition [Microsoft Learn: Access Tokens](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-tokens). Adding a user to a group changes directory state immediately but does not rewrite an existing token; the effective authorization in a running session remains the old one until a new logon [Microsoft Support: Group membership changes do not update over some VPN connections](https://learn.microsoft.com/en-us/troubleshoot/windows-client/group-policy/group-membership-changes-not-updating-over-some-vpn-connections). [[group-membership-resolution]] describes the path from AD membership to the SIDs an access check sees.

## Why theoretical defaults are not environment truth

Defaults describe what happens without customization; they are not statements about a particular environment. Schema default security descriptors are superseded by explicit descriptors and inherited ACEs when objects are created [Microsoft Learn: How Security Descriptors are Set on New Directory Objects](https://learn.microsoft.com/en-us/windows/win32/ad/how-security-descriptors-are-set-on-new-directory-objects). Security settings can persist after a GPO stops defining them because the local database retains history, so removing a policy does not necessarily restore a documented default [Microsoft Learn: Security policy settings — persistence](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings). Audit defaults differ by edition and version, and `secpol.msc` shows local policy rather than the effective audit state; `auditpol /get /category:*` is the supported way to view defined settings [Microsoft Support: AuditPol and Local Security Policy results may differ](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/auditpol-local-security-policy-results-differ). [[default-vs-customized]] and [[configuration-drift]] develop this point.

**Figure: From stored sources to observed effective state.**

Arrows denote dependencies, not replication paths; the evidence boxes report only part of the chain.

```mermaid
flowchart TD
  A["Stored GPO settings GPC and GPT"] --> D["Scope and precedence resolution"]
  B["Direct edits and local policy"] --> D
  C["Schema and OS defaults"] --> D
  D --> E["Applied registry LSA SAM state"]
  F["AD descriptor and live token"] --> G["AccessCheck decision"]
  E --> G
  E --> H["Runtime token and tickets"]
  G --> I["Effective access for one principal"]
  H --> I
  I --> J["gpresult whoami auditpol logs"]
```

**Sources:** [MS-DTYP Access Check Algorithm](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/4f1bbcbb-814a-4c70-a11e-2a5b8779a6f9), [Security policy settings](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings), [Access Tokens](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-tokens), [Group membership changes over VPN connections](https://learn.microsoft.com/en-us/troubleshoot/windows-client/group-policy/group-membership-changes-not-updating-over-some-vpn-connections).

## Evidence mapping

| Question | Tool / source | Layer observed |
|---|---|---|
| Which policy was applied and with what precedence? | [[gp-results|Group Policy Results]], `gpresult /h` | Observed RSoP from the target |
| What would apply under hypothetical conditions? | [[gp-modeling|Group Policy Modeling]] | Simulated; omits local GPOs [Microsoft Learn: Group Policy Modeling and Results](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results) |
| What security settings are stored on the machine? | `secedit /export /mergedpolicy` | Staged/applied database state |
| What does this session's token contain? | `whoami /all`, `/groups`, `/priv` | Live token for one logon |
| What did the system observe? | Security and operational event logs | Point-in-time events with prerequisites |
| What can this principal do on this object now? | Effective Permissions / resource-aware access check | Calculated for one context |

## Defensive and administrative relevance

Treat effective-state claims as a conclusion requiring at least two layers of corroboration: an authored or replicated source, the engine that resolved it, and an observation on the affected host. [[effective-state-verification]] and [[configuration-verification]] give the verification discipline. A BloodHound graph is a point-in-time model of collected data, not a live Windows configuration evaluator or an authoritative source of effective permissions; see [[bh-vs-effective-state]] and [[what-bh-does-not-represent]].

## Limitations — What this page does not tell you

This page does not determine the effective state of any named machine, enumerate all CSE merge rules, give exact refresh defaults, or compute access for a specific principal. It does not cover MDM/CSP policy, application-level enforcement, network controls, or Entra ID conditional access. Archived Microsoft sources describe older UI and version behavior; defaults must be re-verified for current builds. No Microsoft source reviewed presents a single all-in-one effective-state view, so cross-tool correlation is a method rather than a product feature.

## Related concepts

[[gpos-and-effective-configuration]], [[permission-evaluation]], [[effective-permissions]], [[gp-results]], [[gp-modeling]], [[rsop]], [[configuration-precedence]], [[source-vs-result]], [[configuration-conflicts]], [[default-vs-customized]], [[configuration-drift]], [[bh-vs-effective-state]]
