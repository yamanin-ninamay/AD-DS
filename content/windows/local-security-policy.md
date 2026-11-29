---
title: "Local Security Policy"
section: windows
slug: local-security-policy
aliases: ["secpol.msc", "Local Policy"]
summary: "The local security policy is the computer's own policy object and its administrative view; this page explains what secpol.msc shows, how it relates to domain GPOs, and why local edits are not necessarily effective policy."
related:
  - security-policy
  - user-rights
  - windows-auditing
  - security-policy-interfaces
  - effective-state
  - configuration-drift
refs:
  - title: "Administer security policy settings"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/administer-security-policy-settings"
    section: "Using the Local Security Policy snap-in; Security templates; precedence; tattooing"
    date: "2017-04-19"
  - title: "Security policy settings"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings"
    section: "Types of security policies; Security settings policy processing; persistence"
    date: "2017-04-19"
  - title: "Configuring User Rights"
    author: "Microsoft TechNet Archive"
    url: "https://learn.microsoft.com/en-us/previous-versions/tn-archive/dd277404(v=technet.10)"
    section: "Configuring local user rights; local vs effective policy"
    date: "2009-03-24"
  - title: "secedit export"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/secedit-export"
    section: "Overview; /db and /mergedpolicy parameters"
    date: "2017-10-16"
  - title: "Configure added LSA protection"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/security/credentials-protection-and-management/configuring-additional-lsa-protection"
    section: "Disable by using local policy note"
    date: "2025-03-25"
---

## Overview

Local security policy is the set of security-relevant rules maintained for the computer itself and exposed through the Local Security Policy snap-in (`secpol.msc`). It covers account policies, local policies (audit policy, [[user-rights]] assignments and security options) and additional areas such as firewall and public key policies [Microsoft Learn: Administer security policy settings — Local Security Policy snap-in](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/administer-security-policy-settings). The broader policy set, its database and its processing engine are described at [[security-policy]].

## Why this exists

Every Windows computer needs a policy object that exists without a domain. On domain members, that local object is also the first layer in Group Policy processing, before site, domain and OU GPOs. Confusing "what I see in `secpol.msc`" with "what this computer enforces" is a common source of incorrect conclusions.

## What the console shows

The Local Security Policy snap-in restricts the view to local policy objects. Microsoft documentation notes that it can display effective policy as read-only while allowing local edits [Microsoft Learn: Configuring User Rights — local user rights](https://learn.microsoft.com/en-us/previous-versions/tn-archive/dd277404(v=technet.10)). Two distinct observations must therefore be kept apart:

| Observation | Meaning |
|---|---|
| Local setting edited in `secpol.msc` | Configured intent in the local policy object |
| Effective view shown by the console | Result of merging local and domain policy for that computer |
| `secedit /export /mergedpolicy` output | Applied security settings staged in the configuration database |
| Token / event observation | Runtime or observed state after application |

A value displayed as effective may come from a domain GPO rather than from the local policy object; a locally edited value can be overwritten at the next policy refresh [Microsoft Learn: Administer security policy settings — precedence](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/administer-security-policy-settings).

## How it works

A security template is a declarative `.inf` file representing a security configuration. It can be imported into a GPO, applied to the local computer, or used as a baseline for analysis [Microsoft Learn: Administer security policy settings — Security templates](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/administer-security-policy-settings). The Security Configuration and Analysis tool compares an analysis database against current system state, flagging settings as matching, mismatched or not defined. `secedit.exe` exposes the same engine from the command line; with no `/db` specified it uses the system database in `%windir%\security\database` [Microsoft Learn: secedit export — Parameters](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/secedit-export).

Settings can tattoo: removal of a defining GPO does not necessarily restore an earlier value, because the local database retains history [Microsoft Learn: Security policy settings — persistence](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings). This makes "the policy is no longer configured" an unsafe inference from a single console view.

## Concrete example

LSA protection may be configured through local policy, domain GPO or an Intune CSP profile. Leaving that policy at **Not Configured** does not necessarily undo a previously enabled setting; Microsoft's guidance is to set it explicitly to **Disabled** [Microsoft Learn: Configure added LSA protection — disable by using local policy](https://learn.microsoft.com/en-us/windows-server/security/credentials-protection-and-management/configuring-additional-lsa-protection). This is a concrete case where "absent configuration" is not the same as "feature off", and it is version-dependent behavior that should be verified on the target host.

## Misconceptions

- Local policy is not the same as effective policy on a domain member; site/domain/OU GPOs have higher precedence under the normal order.
- A local edit is not automatically durable; policy refresh can overwrite it.
- An analysis result flags a difference against a baseline; it is not proof of what a running token holds.

## Defensive relevance and verification

For an audit, capture both the declared local configuration and the merged applied settings, then verify runtime state where relevant: `whoami /priv` for privileges, `auditpol /get` for audit policy and object ACL inspection for descriptor changes. Reconcile discrepancies with [[configuration-drift]] methods. Tool mechanics and limitations are covered at [[security-policy-interfaces]].

## Limitations — What this page does not tell you

This page does not enumerate every setting in the Local Security Policy console, document Group Policy authoring in GPMC, or explain the internal structure of security templates. It does not tell you which source won for a particular setting on a particular host without local verification, and several cited administration pages are archived and describe older Windows versions.

## Related concepts

[[security-policy]], [[user-rights]], [[windows-auditing]], [[security-policy-interfaces]], [[effective-state]], [[configuration-drift]], [[microsoft-diagnostic-tools]], [[lsass]], [[windows-security-architecture]]
