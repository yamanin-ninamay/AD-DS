---
title: "Direct vs Policy Configuration"
section: eval
slug: direct-vs-policy-configuration
aliases: ["Direct Config", "Policy Config"]
summary: "Direct configuration and managed policy write to different stores with different persistence rules; the source that supplied a value cannot be inferred from the value alone."
evidence: configured
related:
  - policy-vs-preference
  - registry-policy-and-admx
  - security-settings-engine
  - local-security-policy
  - effective-state
  - configuration-conflicts
refs:
  - title: "Define GPOs"
    author: "Microsoft Learn Training (Orin-Thomas)"
    url: "https://learn.microsoft.com/en-us/training/modules/implement-group-policy-objects/2-define-gpos"
    section: "Policies vs Preferences; registry keys; Not Configured / Enabled / Disabled"
    date: "2026-06-05"
  - title: "Group Policy preferences in Windows"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-preferences"
    section: "Client-side extensions; common configurations; item-level targeting"
    date: "2025-06-16"
  - title: "Implementing Registry-Based Group Policy for Applications"
    author: "Microsoft (archived, Windows 2000 Server)"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-2000-server/bb742499(v=technet.10)"
    section: "Table 2: results of Group Policy settings and preferences"
    date: "2009-12-09"
  - title: "Security policy settings"
    author: "Microsoft (archived Windows client docs)"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings"
    section: "Architecture; processing order; persistence"
    date: "2017-04-19"
  - title: "Administer security policy settings"
    author: "Microsoft (archived Windows client docs)"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/administer-security-policy-settings"
    section: "Methods of administration; templates; precedence; tattooing"
    date: "2017-04-19"
---

## Overview

The same observable setting — a registry value, a user-rights assignment, a service configuration — can originate from a managed GPO setting, a Group Policy Preference, a local GPO, a security template, or a direct edit by an administrator or application. These channels differ in *where* they write and in *whether they persist* when policy is removed. Establishing the source is part of [[evidence-and-verification]], not something the value itself reveals.

## Why this exists

Managed policy and preferences solve different problems. Managed policy reserves specific registry locations under the Policies keys so that the setting can be reasserted and removed deterministically; preferences write to the same locations a human would use, so they can configure legacy applications that have no policy key [Microsoft Learn: Define GPOs — policies and preferences](https://learn.microsoft.com/en-us/training/modules/implement-group-policy-objects/2-define-gpos). Direct configuration bypasses both channels.

## Where each channel writes

| Channel | Storage / write location | Behavior after GPO is removed | Evidence type |
|---|---|---|---|
| Managed registry policy | Reserved `Policies` key under HKLM/HKCU, from `registry.pol` | Value is removed or rewritten on refresh | Configured -> effective |
| Preference | Normal registry location / file / item XML | Persists unless "remove when no longer applied" is set | Configured / applied once |
| Direct edit | Same normal location a user or application would write | Persists independently of policy | Configured / observed |
| Security settings | LSA policy database, SAM, descriptor store, `Secedit.sdb` | Can tattoo; prior default is not necessarily restored | Staged -> effective |
| Local GPO | Local GPT/security database on the machine | Applies unless overridden by domain policy | Configured |

ADMX/ADML files define authoring metadata and registry mapping; they are not applied configuration, and their content in the Central Store can differ from a GPO's effective result [Microsoft Learn: Group Policy settings show as Extra Registry Settings — ADMX/ADML versions](https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/group-policy-settings-show-as-extra-registry-settings). The path from ADMX through [[registry-policy-and-admx|`registry.pol`]] to the local registry is described there.

## How precedence behaves

1. **Managed policy reasserts itself.** The registry CSE removes and rewrites managed Policies values on each refresh, so a manual edit to a managed key is overwritten [Microsoft Learn: Define GPOs](https://learn.microsoft.com/en-us/training/modules/implement-group-policy-objects/2-define-gpos).
2. **Preferences and direct edits share space.** A preference item writes to an ordinary location where a human or application may also write. The next refresh rewrites it unless item-level options say otherwise; with "Apply once and do not reapply", the value remains user-modifiable [Microsoft Learn: Group Policy preferences — common configurations](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-preferences).
3. **Policy beats preference for the same behavior when both exist.** They normally occupy different keys; the managed value determines behavior, and removing the policy exposes the preference value again [Microsoft Learn: Implementing Registry-Based Group Policy for Applications — Table 2](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-2000-server/bb742499(v=technet.10)). This is a conflict-resolution rule, discussed more generally at [[configuration-conflicts]].
4. **Security settings are special.** They are merged into a local security database and can persist after the GPO no longer applies; enforcement order and [[security-settings-engine|tattooing]] matter more than simple key ownership [Microsoft Learn: Security policy settings — persistence](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings). [[user-rights]] and [[local-security-policy]] describe the stores involved.
5. **User rights are not registry values.** A right assigned by policy lands in the LSA policy database and becomes a token privilege or logon capability at next logon, so a registry-only check cannot confirm it [Microsoft Learn: Administer security policy settings](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/administer-security-policy-settings).

## Concrete example

An application reads `HKCU\Software\Vendor\Setting`. A preference item sets it to `A`; an administrator edits it to `B` on one workstation. Both are ordinary registry writes, so the administrator's value survives until a refresh reapplies the preference. A managed policy for the same application writes to a separate Policies key and remains authoritative. A report that lists only the GPO would say `A` even though the currently observed value is `B`, and a report that lists only the registry would not identify which source last wrote it.

## Misconceptions

- **"If a GPO defines it, the machine has it."** The GPO may be out of scope, filtered, or not yet refreshed; see [[policy-evaluation]].
- **"A manual edit proves no policy."** It may be a preference location, not a managed key.
- **"Unlinking restores the default."** Preferences and security settings can tattoo; see [[configuration-drift]].
- **"Managed and preference settings conflict in one key."** They usually use different keys and affect behavior through different paths.

## Defensive / administrative relevance

To attribute a value, combine policy attribution ([[gp-results]] / `gpresult`), local policy and security database inspection (`secedit /export`, `auditpol`), and direct registry or file inspection. Compare at least two layers; a single tool rarely states the source. Refresh timing and foreground-only extensions mean "typical" intervals are not guarantees.

## Limitations — What this page does not tell you

This page does not enumerate all preference item types, give a complete list of managed Policies keys, or define application-specific precedence between keys. It does not tell you who changed a value or when; that requires audit evidence on the host. Behavior of security-setting persistence is version- and configuration-dependent and should be verified with local observation.

## Related concepts

[[policy-vs-preference]], [[registry-policy-and-admx]], [[security-settings-engine]], [[local-security-policy]], [[effective-state]], [[configuration-conflicts]], [[gp-results]], [[user-rights]], [[gpos-and-effective-configuration]], [[configuration-drift]]
