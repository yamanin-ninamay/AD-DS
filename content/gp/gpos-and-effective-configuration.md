---
title: "GPOs and Effective Configuration"
section: gp
slug: gpos-and-effective-configuration
aliases: ["Configured vs Effective Policy", "GPO configured vs effective state"]
summary: "GPO configuration is stored intent in the GPC and GPT; effective configuration is what a host actually enforces after discovery, filtering, precedence, extension application and any later local change — the two routinely diverge."
evidence: effective
related:
  - effective-state
  - rsop
  - gp-results
  - configuration-drift
  - direct-vs-policy-configuration
  - security-settings-engine
  - gp-processing
refs:
  - title: "Group Policy processing for Windows"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing"
    section: "Refresh; Filtering; Enforced; Block Inheritance; Loopback"
    date: "2025-06-16"
  - title: "Applying Group Policy troubleshooting guidance"
    author: "Microsoft Support"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/applying-group-policy-troubleshooting-guidance"
    section: "Common issues and solutions; Events 1129, 1006, 1030, 1058, 1053, 1097"
    date: "2026-02-12"
  - title: "Diagnose Scope, Precedence, Filtering, and Targeting"
    author: "Microsoft Learn Training"
    url: "https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope"
    section: "Scope, filtering, precedence and contributing sources"
    date: "2026-08-01"
  - title: "Security policy settings"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings"
    section: "Persistence of security settings policy; Security settings policy processing"
    date: "2017-04-19"
  - title: "Define GPOs"
    author: "Microsoft Learn Training"
    url: "https://learn.microsoft.com/en-us/training/modules/implement-group-policy-objects/2-define-gpos"
    section: "Policies and preferences"
    date: "2026-06-05"
  - title: "Group Policy Modeling and Results in Windows"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results"
    section: "Group Policy Results; Group Policy Modeling"
    date: "2024-04-16"
  - title: "Group Policy Storage"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/group-policy-storage"
    section: "GPC/GPT synchronization; replication"
    date: "2018-05-31"
---

## Overview

An administrator editing a Group Policy Object (GPO) in GPMC sees **configured** state: declarative settings in the GPC (LDAP metadata) and GPT (SYSVOL files) of an Active Directory Domain Services (AD DS) domain. The **effective** state of a machine is what is actually in force on that host after processing — registry values, security policy database entries, local group membership, service configuration and files. [[effective-state|Effective state]] is a per-machine fact; GPO configuration is a domain-wide intention. This page explains the divergence; [[gpo-storage]] covers storage and [[gp-processing]] covers application.

## Why this exists

Audits often begin from the GPMC view and assume it describes the endpoint. It does not. The configured-to-effective path crosses replication, time, scope selection, filtering, precedence, extension-specific application and later local modification. Each step can change or delay the outcome, so reading only the GPO tells you what was intended, not what is true.

## The divergence points

| Cause | Mechanism |
|---|---|
| Replication latency | GPC and GPT replicate independently (AD replication versus FRS/DFSR); a client may read a DC whose SYSVOL copy is stale. "Policy settings from a GPO are applied only when the GPC and GPT are synchronized" [Microsoft Learn: Group Policy Storage](https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/group-policy-storage). |
| Refresh timing | Background refresh is periodic, so a change is not immediate; failure at one refresh is retried later. |
| Scope and link state | An unlinked GPO, disabled link, disabled GPO side or empty side never contributes, even though its settings are visible in the console [Microsoft Learn: Group Policy processing for Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing). |
| Filtering | [[security-filtering|Security filtering]] needs Read plus Apply Group Policy; a [[wmi-filtering|WMI filter]] can return false; group membership changes are frozen in the token until sign-out or restart. |
| Inheritance and loopback | [[block-inheritance|Block Inheritance]], [[enforced-gpos|Enforced]] links and [[loopback-processing|loopback]] change which GPO list supplies user settings. |
| Precedence and extension semantics | [[lsdou|LSDOU]] and link order decide the winner for single-valued settings; additive extensions have several contributors. |
| Processing failure | Connectivity, authentication, DC discovery, GPO/GPT retrieval and CSE faults each have characteristic events (1129, 1006, 1030, 1058, 1053, 1097) [Microsoft Learn: Applying Group Policy troubleshooting guidance](https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/applying-group-policy-troubleshooting-guidance). |
| Foreground-only extensions | Software Installation and Folder Redirection do not run on background refresh; scripts run only at their trigger events. |
| Tattooing | Security settings and preferences can persist after the GPO no longer applies. |
| Direct configuration | A human or application can write the same location a preference writes, or edit a policy key that is later rewritten. |
| Authoring metadata mismatch | GPMC's view depends on ADMX/ADML files in the Central Store or local override; a target that does not meet a setting's "Supported on" requirement ignores it. |

## Four divergences worth examining closely

**Tattooing.** Security settings are stored in a local database with history. If a policy first defines a value and later stops defining it, the setting can take its previous value from the database, and if no previous value exists it may remain as-is; registry and file security objects maintain values applied through Group Policy until something else sets them [Microsoft Learn: Security policy settings — persistence](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings). Preferences also tattoo by default: they write to normal registry or file locations and persist when the GPO falls out of scope unless "Remove this item when it is no longer applied" is configured [Microsoft Learn: Define GPOs — policies and preferences](https://learn.microsoft.com/en-us/training/modules/implement-group-policy-objects/2-define-gpos). Unlinking or deleting a GPO therefore does **not** guarantee a return to the prior state. [[security-settings-engine|Security settings engine]] and [[configuration-drift]] cover the persistence mechanism and its audit angle.

**Refresh failure and delay.** Clients refresh on a timer with a random offset, domain controllers poll more frequently, and security settings have a separate mandatory reapply interval; exact values are version-dependent and configurable. A failed retrieval leaves the previous state in place and retries at the next refresh. A machine that was offline at logon with cached credentials can have a valid session while domain policy retrieval failed, so the effective state is the last successful application, not the currently configured GPO [Microsoft Learn: Group Policy processing for Windows — refresh](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing). [[policy-refresh]] covers timing; [[gp-troubleshooting]] covers the evidence.

**Precedence and contributing sources.** The "closest OU wins" rule holds for single-valued managed registry settings. Startup scripts, firewall rules, preference items and merged security settings can accumulate from several GPOs, so a winning GPO alone does not describe the resultant value [Microsoft Learn: Diagnose Scope, Precedence, Filtering, and Targeting](https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope). This is why a setting can appear correctly configured in one GPO yet be overridden — or supplemented — by another.

**Direct configuration.** Managed policy writes to reserved "Policies" registry branches and is rewritten or removed on each refresh, so a manual edit to a policy key is normally temporary. Preferences and direct configuration write to the same ordinary locations an administrator or application uses, so a manual edit can persist until the next refresh rewrites it [Microsoft Learn: Define GPOs — policies and preferences](https://learn.microsoft.com/en-us/training/modules/implement-group-policy-objects/2-define-gpos). [[direct-vs-policy-configuration]] develops this distinction. The reverse also matters: a local edit can take effect immediately, before the next refresh reconciles it.

## Misconceptions

- **"GPMC shows effective policy."** It shows stored configuration; GPMC's inheritance view also omits site links, security filtering and WMI filtering.
- **"Modeling proves what is applied."** [[gp-modeling|Modeling]] is a DC-side simulation and does not evaluate local GPOs; only [[gp-results|Results]] reports observed data [Microsoft Learn: Group Policy Modeling and Results in Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results).
- **"The token reflects current group membership."** Membership is captured at logon or startup; later changes need a new token.
- **"Security settings always revert when the GPO is removed."** Tattooing makes this false for several subsystems.

## Verification

Establish effective state on the host: [[gp-results|Group Policy Results]] / `gpresult /h` for applied policy and precedence, plus the authoritative local source for the specific setting — registry, `Secedit.sdb` or the appropriate subsystem database. Cross-check at least two layers before calling a value effective. [[rsop]] explains the query model behind these reports.

## Limitations — What this page does not tell you

This page does not enumerate every divergence cause in protocol detail, give exact refresh defaults, list per-CSE merge rules, or determine the state of any particular machine. It does not cover MDM/CSP coexistence, multiple-local-GPO semantics, exact `gpt.ini` version-integer behavior, or BloodHound's linkage-only model of GPOs. Local inspection is required for each specific setting.

## Related concepts

[[effective-state]], [[rsop]], [[gp-results]], [[gp-modeling]], [[configuration-drift]], [[direct-vs-policy-configuration]], [[security-settings-engine]], [[gp-processing]], [[policy-vs-preference]]
