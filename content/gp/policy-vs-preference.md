---
title: "Policy vs Preference"
section: gp
slug: policy-vs-preference
aliases: ["GPP", "Group Policy Preferences"]
summary: "Managed policy settings write to reserved registry branches, are enforced and self-revert; preferences write to ordinary locations, tattoo by default and add item-level targeting."
related:
  - registry-policy-and-admx
  - gpos-and-effective-configuration
  - client-side-extensions
  - direct-vs-policy-configuration
  - security-filtering
refs:
  - title: "Define GPOs"
    author: "Microsoft Learn Training"
    url: "https://learn.microsoft.com/en-us/training/modules/implement-group-policy-objects/2-define-gpos"
    section: "Policies and preferences; The Policies node; The Preferences node"
    date: "2026-06-05"
  - title: "Group Policy preferences in Windows"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-preferences"
    section: "Client-side extensions; Common configurations; Item-level targeting"
    date: "2025-06-16"
  - title: "Implementing Registry-Based Group Policy for Applications"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-2000-server/bb742499(v=technet.10)"
    section: "Policy versus Preference; Table 2"
    date: "2009-12-09"
  - title: "[MS-GPPREF] Overview"
    author: "Microsoft Open Specifications"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gppref/b8aff061-5014-484a-84c3-0165be5fb4b1"
    section: "Preferences applied as non-policy; CSE GUID pairs"
    date: "n.d."
  - title: "Diagnose Scope, Precedence, Filtering, and Targeting"
    author: "Microsoft Learn Training"
    url: "https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope"
    section: "Note on filtering"
    date: "2026-08-01"
---

## Overview

Within a Group Policy Object (GPO), **Policies** are managed settings and **Preferences** are unmanaged settings. Both deploy through Group Policy, but they differ in registry destination, enforcement, persistence and targeting. The distinction is a frequent source of confusion because "preference" is still delivered by a GPO while its write path is deliberately unmanaged [Microsoft Learn: Define GPOs — policies and preferences](https://learn.microsoft.com/en-us/training/modules/implement-group-policy-objects/2-define-gpos).

## Comparison

| Property | Policy | Preference |
|---|---|---|
| Registry target | Reserved, restricted "Policies" branches under HKLM/HKCU | Same locations an administrator or user would set manually |
| User interface | Compliant application disables the corresponding UI | UI remains available |
| Enforcement | Enforced; rewritten each refresh; reverted when the GPO is out of scope | Not enforced; reapplied by default; **tattoos** by default |
| Conditional application | GPO-level [[security-filtering|security filtering]] and [[wmi-filtering|WMI filtering]] only | Adds item-level targeting (group, OS, IP range, registry, file, environment variable, LDAP query, and others) |
| Actions | Enabled / Disabled / Not Configured | Create, Replace, Update, Delete; "Apply once and do not reapply"; "Remove this item when it is no longer applied" |
| Coverage | Settings that exist as policy | Also mapped drives, shortcuts, scheduled tasks and local group membership |

[Microsoft Learn: Group Policy preferences in Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-preferences) · [Microsoft Learn: Define GPOs](https://learn.microsoft.com/en-us/training/modules/implement-group-policy-objects/2-define-gpos)

## How each is applied

Registry policy is authored through ADMX metadata into `registry.pol` and applied by the [[registry-policy-and-admx|Registry client-side extension]] into reserved policy keys. A compliant application reads the key and removes the user's ability to change the setting. Preferences are authored as XML and processed by one of roughly twenty preference CSEs; each extension receives the list of changed and out-of-scope GPOs and processes items sequentially, with item-level targeting able to block an item [Microsoft Learn: Group Policy processing for Windows — Group Policy Preference client-side extensions](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing). Preferences are modeled as non-policy application in the protocol documentation [Microsoft Learn: [MS-GPPREF] Overview](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gppref/b8aff061-5014-484a-84c3-0165be5fb4b1).

## Precedence and persistence

When a policy and a preference address the same behavior, they occupy **different registry keys**; the policy determines behavior and the preference resurfaces if the policy is disabled or removed [Microsoft Learn: Implementing Registry-Based Group Policy for Applications — Table 2](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-2000-server/bb742499(v=technet.10)). Preferences tattoo by default: removing the GPO does not remove the value unless "Remove this item when it is no longer applied" is selected. Managed policy values, by contrast, are removed or rewritten when the GPO leaves scope. These opposing behaviors are a major cause of divergence described in [[gpos-and-effective-configuration]] and a form of [[direct-vs-policy-configuration|direct versus policy configuration]] overlap.

## Misconceptions and version-dependent behavior

- **"Preferences are just another policy setting."** They share deployment but not enforcement or persistence semantics.
- **"Filtering protects preference secrets."** It is not a security boundary: a principal who can read a GPO can read preference configuration, so secrets must never be placed in preference XML [Microsoft Learn: Diagnose Scope, Precedence, Filtering, and Targeting](https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope).
- **"The preference wins because it is applied later."** Not generally; for registry-backed behavior, the policy's reserved key governs while both exist.
- The number of preference CSEs and specific item options are version-dependent; the managed/unmanaged distinction is stable.

## Limitations — What this page does not tell you

This page does not enumerate preference items or item-level-targeting operators, document `groups.xml` internals or deprecated preference features, or provide an authoring procedure. It does not tell you whether a specific preference tattooed on a host, whether a policy and preference coexist there, or what value an application actually reads; verify with [[gp-results]] and the local registry.

## Related concepts

[[registry-policy-and-admx]], [[gpos-and-effective-configuration]], [[client-side-extensions]], [[direct-vs-policy-configuration]], [[security-filtering]], [[effective-state]]
