---
title: "Security Policy Interfaces"
section: tools
slug: security-policy-interfaces
aliases: ["secpol.msc", "Local Security Policy Tool", "Security Templates snap-in"]
summary: "This page covers the local security-policy UI toolset only: secpol.msc, Security Templates and Security Configuration and Analysis; the policy database concept lives in security-policy."
evidence: configured
related:
  - security-policy
  - local-security-policy
  - user-rights
  - windows-auditing
  - security-settings-engine
  - microsoft-diagnostic-tools
refs:
  - title: "Administer security policy settings"
    author: "Microsoft Learn (archived Windows client docs)"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/administer-security-policy-settings"
    section: "Using the Local Security Policy snap-in; security templates; precedence; tattooing"
    date: "2017-04-19"
  - title: "Security policy settings"
    author: "Microsoft Learn (archived Windows client docs)"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings"
    section: "Security Settings extension architecture; processing; persistence"
    date: "2017-04-19"
  - title: "AuditPol and Local Security Policy results may differ (KB 2573113)"
    author: "Microsoft Learn Support"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/auditpol-local-security-policy-results-differ"
    section: "Cause; Resolution; auditpol /get /category:*"
    date: "2026-02-12"
  - title: "secedit commands"
    author: "robinharwood (Microsoft Learn)"
    url: "https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/secedit"
    section: "Syntax; logs; analyzed/exported settings"
    date: "2017-10-16"
  - title: "Advanced security auditing FAQ"
    author: "Microsoft Learn (archived Windows client docs)"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/auditing/advanced-security-auditing-faq"
    section: "Basic vs advanced audit policy; DACL vs SACL"
    date: "2022-05-24"
---

## Overview

The canonical concept for the local security database is [[security-policy]], and the canonical page for the local store is [[local-security-policy]]. This page covers **only the local policy UI tooling**: the Security Policy snap-in (`secpol.msc`), the Security Templates snap-in, the Security Configuration and Analysis snap-in, and the local Group Policy editor surface used for security settings. Microsoft identifies `secpol.msc` as an MMC snap-in designed to manage *only* security policy settings, and places it inside the Security Configuration Manager tool set alongside security templates, the Security Settings extension to Group Policy, and `secedit.exe` [Microsoft Learn: Administer security policy settings](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/administer-security-policy-settings).

## Tool profile

| Aspect | Local security-policy interfaces |
|---|---|
| What they do | Edit local security settings, author `.inf` templates, and compare a template against current system settings |
| Subsystem | Security Configuration Manager / Security Settings engine, with eventual application through LSA, SAM and registry APIs |
| Data accessed | Local GPO configuration, `Secedit.sdb`, security templates, local account-policy and audit/user-rights settings |
| Displays | Account Policies, Local Policies, Advanced Audit Policy Configuration and related local sections; analysis flags for template mismatches |
| Does not display | Effective audit state from `auditpol`, Winning GPO, live token privileges, object SACL contents, event history, domain GPO precedence |
| Output character | **Configured** local values; Security Configuration and Analysis produces a **derived comparison** against a template; no inference |
| Principal limitation | No merged "effective settings" view; domain GPO can override local edits at refresh; settings can tattoo |

## What the interfaces access and display

Microsoft's list of what `secpol.msc` restricts its view to includes Account Policies, Local Policies, Windows Firewall with Advanced Security, Network List Manager Policies, Public Key Policies, Software Restriction Policies, Application Control Policies and IP Security Policies on Local Computer [Microsoft Learn: Administer security policy settings](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/administer-security-policy-settings). Advanced Audit Policy Configuration is also surfaced there as a UI section, but that is not the same as the LSA-enforced effective audit state.

Security Templates creates declarative `.inf` files covering account policies, audit policy, [[user-rights|user-rights assignment]], security options, event-log settings, restricted groups, services, registry permissions and file permissions. Security Configuration and Analysis compares a template-derived analysis database with current system state and flags matches, mismatches, undefined entries and missing objects [Microsoft Learn: Administer security policy settings](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/administer-security-policy-settings). The `secedit` command line exposes the same engine's configure, analyze, import, export, validate and rollback functions [Microsoft Learn: secedit commands](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/secedit). These are the local-tool layer; domain GPO authoring belongs to [[gpmc]].

## What these interfaces do not display

- `secpol.msc` has no effective-settings view. Microsoft states that AuditPol and Local Security Policy results can differ, and gives `auditpol /get /category:*` as the supported way to see defined audit settings [Microsoft Learn Support: AuditPol and Local Security Policy results differ](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/auditpol-local-security-policy-results-differ).
- They do not show which GPO won on a host; that is RSoP ([[gp-results-tool]]).
- They do not show a logon token's held-versus-enabled privileges, or whether a right has reached an existing session. Rights changes take effect for an account at its next logon.
- They do not show object ACLs or SACLs. Auditing a file or directory needs both a policy subcategory and a matching object SACL [Microsoft Learn: Advanced security auditing FAQ](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/auditing/advanced-security-auditing-faq).
- They do not show event records, retention or clearing history; use [[security-event-logs]] tooling.

## How it works and why local state diverges

Local edits take effect immediately but can be overwritten at the next Group Policy refresh when a domain GPO defines the same setting; precedence runs OU -> domain -> site -> local computer in the archived documentation [Microsoft Learn: Administer security policy settings](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/administer-security-policy-settings). Security settings can also *tattoo*: when a policy stops defining a setting, the local database may retain the previous value rather than reverting, especially for registry and file settings [Microsoft Learn: Administer security policy settings](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/administer-security-policy-settings). The engine and database that stage these values are described in [[security-settings-engine]].

## Verification and defensive relevance

For an audit claim about a host, separate the questions: what the local UI shows, what a template comparison reports, what `secedit /export /mergedpolicy` staged, what RSoP says was applied, what `auditpol` reports as effective audit policy, and what the token or event log actually demonstrates. The UI alone cannot answer the last three. Note also that `secedit` logs are overwritten on each operation, so an earlier analysis file can be destroyed by rerunning a check [Microsoft Learn: secedit commands](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/secedit).

## Limitations — What this page does not tell you

This page does not define the policy database itself ([[security-policy]]), enumerate all security settings, or explain GPO processing. It does not cover basic-versus-advanced audit interaction in full, event generation, or the local registry values behind every UI entry. Much of the Microsoft documentation for these interfaces is archived, so dialog names and refresh timings are version-dependent; verify on the target build. The Security Configuration and Analysis snap-in is unavailable on Server Core, and a local template comparison is not proof that a setting is enforced or applied by domain policy.

## Related concepts

- [[security-policy]] — canonical policy-database concept
- [[local-security-policy]] — canonical local store
- [[user-rights]] — logon rights and privileges configured through these interfaces
- [[windows-auditing]] and [[windows-audit-policies]] — audit policy and its effective state
- [[security-settings-engine]] — `scecli.dll`, `Secedit.sdb` and tattooing
- [[microsoft-diagnostic-tools]] — `auditpol`, `gpresult` and `whoami` verification tools
