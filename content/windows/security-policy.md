---
title: "Security Policy"
section: windows
slug: security-policy
aliases: ["Security Policy Database", "Local Security Policy"]
summary: "Security policy is the computer's effective rule set for security-relevant settings; this page covers its storage, configuration engine, precedence merge and the difference between declared, staged and applied state."
evidence: effective
related:
  - local-security-policy
  - user-rights
  - windows-auditing
  - effective-state
  - gpo-storage
  - windows-security-architecture
refs:
  - title: "Security policy settings"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings"
    section: "Overview; GPO storage; Security Settings extension architecture; processing order; persistence"
    date: "2017-04-19"
  - title: "Administer security policy settings"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/administer-security-policy-settings"
    section: "Security templates; precedence; analyzing security; tattooing"
    date: "2017-04-19"
  - title: "secedit export"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/secedit-export"
    section: "Overview; /db, /mergedpolicy, /cfg, /areas"
    date: "2017-10-16"
  - title: "gpresult"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/gpresult"
    section: "Overview; Remarks"
    date: "2023-09-28"
  - title: "[MS-AZOD]: Glossary"
    author: "Microsoft Open Specifications"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-azod/9baf9127-2ffb-4dda-aa45-0efcf409cee5"
    section: "Local Security Authority (LSA) database"
    date: "2024-10-30"
  - title: "Describe basic auditing categories - Training | Microsoft Learn"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/training/modules/implement-windows-server-auditing-diagnostics/2-describe-basic-auditing-categories"
    section: "Illustration source"
    date: "n.d."
---

## Overview

Security policy is the set of security-relevant rules in force on a computer; a **security setting** is one such rule, a GPO is a delivery vehicle, and a **security template** is a declarative `.inf` file describing settings [Microsoft Learn: Security policy settings — overview](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings). Its scope includes account policies, local policies (audit policy, [[user-rights]] and security options), firewall and IPsec settings, public key policies, software restriction/AppLocker and advanced audit policy. This page is about the policy set and its processing engine; [[local-security-policy]] covers the local policy object and its administrative view.

## Why this exists

A Windows host can receive security settings from several independent sources: OS defaults, direct local configuration, a local GPO, site/domain/OU GPOs, security templates applied by `secedit`, and MDM/CSP where used. Without a single merge-and-commit point, two sources could set the same rule differently. The security configuration engine is that point.

## Where the information resides

- **Declared state:** GPC metadata in AD DS and GPT files in SYSVOL, including security-setting `.inf` files; standalone `.inf` security templates [Microsoft Learn: Security policy settings — GPO storage](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings).
- **Staged state:** `Secedit.sdb` in `%windir%\security\database`, a permanent configuration database with a rollback table; WMI/RSoP records of application.
- **Enforced state:** LSA policy database, SAM, registry, SCM and object security descriptors; audit policy and event-log channel configuration [Microsoft Learn: MS-AZOD — LSA database](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-azod/9baf9127-2ffb-4dda-aa45-0efcf409cee5).

This three-way split is the key distinction: a GPO declaration, a database snapshot and what the OS enforces are not the same datum.

## Relevant components and how it works

The Security Settings extension belongs to the Security Configuration Manager tool set. `scecli.dll` is the client-side extension: it downloads applicable policy files from SYSVOL, merges them by precedence and logs application to WMI/RSoP; it is also used by `secedit.exe`. `scesrv.dll`, hosted in `services.exe` running as LocalSystem, is the core engine for import, configure, analyze and policy propagation, calling LSA, SAM and registry APIs. The resultant policy is stored in `Secedit.sdb` and then applied to the computer [Microsoft Learn: Security policy settings — Security Settings extension architecture](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings).

Processing order is local GPO -> site -> domain -> OU, parent to child. Later GPOs override earlier conflicting settings while non-conflicting settings accumulate; Enforced links and Block Inheritance alter the outcome [Microsoft Learn: Security policy settings — processing order](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings). On domain controllers, password, Kerberos and some security options merge only from GPOs linked at the domain root; locally made LSA/SAM changes can be filtered into the Default Domain Controllers Policy GPO for replication [Microsoft Learn: Security policy settings — DC merging](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings).

## Concrete example

An administrator changes a rights assignment in an OU-linked GPO. `gpresult` reports that the GPO applied with its precedence [Microsoft Learn: gpresult — Remarks](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/gpresult); `secedit /export /mergedpolicy` reports the merged setting stored on the machine [Microsoft Learn: secedit export — /mergedpolicy](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/secedit-export); but the account's next token is what determines the runtime capability, because rights are captured at logon. Three tools, three layers, one change.

## Misconceptions and version-dependent behavior

- **"Not configured" does not mean "reverted".** Security settings can tattoo: the local database retains history, so a setting may persist after the defining policy stops defining it. Registry and file ACLs set by policy persist until explicitly changed [Microsoft Learn: Security policy settings — persistence](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings).
- Local edits take effect immediately but can be overwritten at the next refresh.
- Refresh intervals are documented inconsistently across Microsoft pages (roughly 90 minutes on workstations/servers, 5 minutes on DCs, longer mandatory refresh passages and a random offset), and are configurable [Microsoft Learn: Administer security policy settings — when settings are applied](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/administer-security-policy-settings). Treat exact values as version-dependent and verify locally.
- Several policy-administration sources are archived; their conceptual model remains authoritative, but UI and version statements must not be generalized to current builds.

## Defensive relevance and verification

Use the tool aligned to the layer: `gpresult` for declared policy and precedence, `secedit /export /mergedpolicy` for applied security settings, ACL inspection for object security, `whoami /all` for token state and `auditpol /get` for audit policy. Cross-check at least two layers before documenting an "effective" configuration.

## Limitations — What this page does not tell you

This page does not enumerate every security setting, document MDM/CSP processing in depth, specify current refresh defaults, or describe the internal format of `Secedit.sdb`. It does not tell you what a specific host's effective policy is without local verification, and it does not cover BloodHound's representation of GPOs (a graph-model limitation documented elsewhere).

## Illustrations

![Local Security Policy console with the Audit Policy node and success/failure settings](assets/img/secpol-local-policy-audit.png)

**Image source:** [Describe basic auditing categories - Training | Microsoft Learn](https://learn.microsoft.com/en-us/training/modules/implement-windows-server-auditing-diagnostics/2-describe-basic-auditing-categories) — Microsoft. Microsoft Learn documentation image; CC BY 4.0 with attribution to source page.

## Related concepts

[[local-security-policy]], [[user-rights]], [[windows-auditing]], [[effective-state]], [[gpo-storage]], [[windows-security-architecture]], [[client-side-extensions]], [[configuration-precedence]], [[gp-results-tool]], [[microsoft-diagnostic-tools]]
