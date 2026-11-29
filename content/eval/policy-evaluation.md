---
title: "Policy Evaluation"
section: eval
slug: policy-evaluation
aliases: ["GPO Evaluation"]
summary: "Policy evaluation is the client-side pipeline that turns stored Group Policy configuration into the settings actually applied to one computer or user; it is not the access-check algorithm."
evidence: calculated
related:
  - permission-evaluation
  - gp-processing
  - gpo-scope
  - lsdou
  - client-side-extensions
  - gpos-and-effective-configuration
  - rsop
refs:
  - title: "Group Policy processing for Windows"
    author: "Microsoft (Orin-Thomas)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing"
    section: "How processing works; Filtering; Loopback; Refresh"
    date: "2025-06-16"
  - title: "[MS-GPOD] Group Policy Application"
    author: "Microsoft Open Specifications (cindyle)"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/93034e3d-b13f-440c-8fb6-8c2195c7cb53"
    section: "Pull model; SOM/GPO search; filtering; PolicyChange"
    date: "2024-10-30"
  - title: "Diagnose Scope, Precedence, Filtering, and Targeting"
    author: "Microsoft Learn Training (Orin-Thomas)"
    url: "https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope"
    section: "Build the candidate list; winning plus contributing sources; security and WMI filtering"
    date: "2026-08-01"
  - title: "Client-side Processing of Group Policy"
    author: "Microsoft (archived SDK docs)"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/client-side-processing-of-group-policy"
    section: "GetGPOList; CSE invocation by GPO list order"
    date: "2018-05-31"
  - title: "[MS-GPOL] GPO Processing Order"
    author: "Microsoft Open Specifications (cindyle)"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/41d4bdd2-352b-46bc-a8a8-5eba011bab52"
    section: "Full body (LSDOU for non-enforced GPOs)"
    date: "2024-04-23"
---

## Overview

Policy evaluation is the sequence by which a Windows client turns Group Policy Object (GPO) *configuration* into applied settings for a specific computer and user. It spans storage, scope selection, filtering, ordering, extension processing and observation. It is deliberately distinct from [[permission-evaluation]]: that canonical page explains the access-check algorithm that compares a [[security-tokens|security token]] with a security descriptor. Policy evaluation calls an ACL-based check only at one step — deciding whether a target may read and apply a GPO — and does not redefine access checks.

## Why this exists

GPMC displays authored intent: a GPO contains settings, but nothing in the GPO alone says whether a given machine will ever process them. Group Policy is a **pull** protocol; the client discovers a domain controller, reads directory and SYSVOL data, builds its own GPO list and applies settings locally [Microsoft Learn: [MS-GPOD] Group Policy Application](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/93034e3d-b13f-440c-8fb6-8c2195c7cb53). The effective result therefore depends on client state as well as on stored configuration.

## Where the inputs live

The two halves of a GPO are the [[gpc]] in the domain partition and the [[gpt]] under SYSVOL; evaluation uses the GPC for metadata, security descriptor, version and extension registrations, and the GPT for settings files [Microsoft Learn: Group Policy processing — how processing works](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing). Scope metadata (`gPLink`, `gpOptions`) lives on the site, domain or OU, not on the GPO — see [[gpo-links]] and [[gpo-scope]]. WMI filter text lives in AD and is linked from the GPC's `gPCWQLFilter`.

## How it works

1. **Candidate list.** The client performs site, domain and OU scope-of-management searches, walking the target's distinguished name upward, and adds links according to [[lsdou|LSDOU]] and [[link-order|link order]]; [[block-inheritance]] and [[enforced-gpos]] remove or protect entries before the list is fixed [Microsoft Learn: Diagnose Scope, Precedence, Filtering, and Targeting](https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope).
2. **Filtering.** Each GPO must pass [[security-filtering]] (the target needs both Read and Apply Group Policy on the GPC) and, where present, [[wmi-filtering]] (a WQL query returning at least one object on the client). These checks apply to the whole GPO, not to individual settings [Microsoft Learn: Group Policy processing — Group Policy Filtering](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing). Deny entries in the GPC DACL override Allow entries; the GPC DACL is **not** the GPT file ACL [Microsoft Learn: Group Policy scope — GPO filtering](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-scope). [[loopback-processing]] can replace the *user* list with the computer's list.
3. **Extension dispatch.** The core engine retrieves an ordered list and invokes a [[client-side-extensions|CSE]] only when that extension has data in at least one GPO; the CSE receives the list in processing order [Microsoft Learn: Client-side Processing of Group Policy](https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/client-side-processing-of-group-policy). `gPCMachineExtensionNames` / `gPCUserExtensionNames` in the GPC declare which extensions are relevant.
4. **Application.** Registry policy travels from ADMX/ADML authoring through `registry.pol` into reserved Policies keys; security settings are merged by the [[security-settings-engine]] into local state [Microsoft Learn: Security policy settings — Security Settings extension architecture](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings). These are writes to local configuration, not decisions about access.
5. **Observation.** [[rsop]] reports the result: Group Policy Results reads observed data from the target, while Modeling simulates a hypothesis and omits local GPOs [Microsoft Learn: Group Policy Modeling and Results in Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results). The evaluated outcome is one input to [[effective-state]].

**Figure: Policy evaluation pipeline from stored GPO to observed setting.**
```mermaid
flowchart TD
  A["GPC (LDAP) + GPT (SYSVOL)"] --> B["SOM links: site, domain, OU"]
  B --> C["LSDOU + link order + inheritance controls"]
  C --> D["Security filter: Read + Apply"]
  D --> E["WMI filter evaluates true"]
  E --> F["Ordered GPO list"]
  F --> G["CSE dispatch by extension GUID"]
  G --> H["registry.pol / security .inf"]
  H --> I["Local policy and registry state"]
  I --> J["RSoP Results / gpresult observation"]
```
The diagram traces one setting's path. Each gate (D, E) can remove a GPO without changing its stored configuration; the ordered list (F) is rebuilt per target, so two machines linked to the same GPOs can evaluate differently. CSE merge behavior is extension-specific, which is why the last writer is not always the only contributor.

**Sources:** [Microsoft Learn: [MS-GPOD] Group Policy Application](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/93034e3d-b13f-440c-8fb6-8c2195c7cb53); [Microsoft Learn: Group Policy processing for Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing); [Microsoft Learn: Group Policy Modeling and Results](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results).

## Common misconceptions

- **"A linked GPO applies."** Linkage only makes the GPO a candidate; filtering, loopback, refresh timing and processing failures can all exclude it [Microsoft Learn: Applying Group Policy troubleshooting guidance](https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/applying-group-policy-troubleshooting-guidance).
- **"The winning GPO explains every setting."** For single-valued managed settings last writer wins, but scripts, firewall rules and preference items can have several contributing GPOs [Microsoft Learn: Diagnose Scope, Precedence, Filtering, and Targeting — winning and contributing sources](https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope).
- **"Computer settings override user settings in one list."** Computer and user configuration are processed in separate phases and write to different hives; loopback changes which list supplies user settings.
- **"Refresh updates the token."** A policy refresh does not rebuild a security token; group changes become visible at next logon (see [[group-membership-resolution]]).

## Defensive / administrative relevance

When a setting looks wrong, separate the questions: is the value authored (GPMC/GPC/GPT), in scope and unfiltered, chosen by precedence, successfully applied by its CSE, and currently present on the host? [[configuration-conflicts]] and [[troubleshooting-evaluation]] cover the failure modes; [[evidence-and-verification]] maps each question to a source.

## Limitations — What this page does not tell you

This page does not define the access-check algorithm (see [[permission-evaluation]]), enumerate every CSE's merge rules, document protocol wire formats in full, or state what applies to a particular machine. It does not cover MDM/Intune policy except where it overlaps registry-based policy, and it does not guarantee refresh intervals, which are version- and configuration-dependent.

## Related concepts

[[permission-evaluation]], [[gp-processing]], [[gpo-scope]], [[lsdou]], [[client-side-extensions]], [[gpos-and-effective-configuration]], [[rsop]], [[gp-results]], [[gpo-storage]], [[effective-state]], [[group-membership-resolution]]
