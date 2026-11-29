---
title: "Default vs Customized Configuration"
section: eval
slug: default-vs-customized
aliases: ["Default Behavior", "Customized Config"]
summary: "Documented defaults and recommended baselines describe an unmodified starting point; they are not evidence of an environment's effective configuration, which must be verified on the queried DC and target host."
evidence: observed
related:
  - configuration-verification
  - security-baselines
  - effective-state
  - configuration-drift
  - evidence-and-verification
  - gp-processing
  - functional-levels
refs:
  - title: "Security baselines guide"
    author: "Microsoft Learn (officedocspr5)"
    url: "https://learn.microsoft.com/en-us/windows/security/operating-system-security/device-management/windows-security-configuration-framework/windows-security-baselines"
    section: "What is a baseline; baseline principles; where to get"
    date: "2025-08-18"
  - title: "Microsoft Security Compliance Toolkit Guide"
    author: "Microsoft Learn (officedocspr5/odocspr)"
    url: "https://learn.microsoft.com/en-us/windows/security/operating-system-security/device-management/windows-security-configuration-framework/security-compliance-toolkit-10"
    section: "What is SCT; Policy Analyzer; LGPO; SetObjectSecurity; GPO2PolicyRules"
    date: "2025-08-18"
  - title: "Group Policy processing for Windows"
    author: "Microsoft (Orin-Thomas)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing"
    section: "Processing order; filtering; refresh; loopback"
    date: "2025-06-16"
  - title: "AuditPol and Local Security Policy results may differ"
    author: "Microsoft Learn Support (kaushika-msft)"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/auditpol-local-security-policy-results-differ"
    section: "Cause; resolution"
    date: "2026-02-12"
  - title: "Appendix C — Protected Accounts and Groups in Active Directory"
    author: "Microsoft Learn (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/appendix-c--protected-accounts-and-groups-in-active-directory"
    section: "AdminSDHolder; SDProp; interval; manual run"
    date: "2025-05-12"
  - title: "Cached domain logon information"
    author: "Microsoft Learn Support (kaushika-msft)"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/user-profiles-and-logon/cached-domain-logon-information"
    section: "Summary; CachedLogonsCount; stale-verifier caution"
    date: "2026-02-12"
---

## Overview

A **default** is behavior or configuration that a product exhibits without explicit customization. A **baseline** is a recommended set of settings published by Microsoft or another authority. Neither is a statement about a particular domain. This page exists because the most common analytical error in AD DS work is reasoning from what a product *normally* does to what a specific machine *actually* does. The canonical treatment of the result is [[effective-state]]; the method for establishing it is [[evidence-and-verification]].

## Why this exists

Active Directory environments are customized continuously: administrators link GPOs, delegate access, modify default groups, apply security templates, install software that writes registry values, and sometimes override settings manually. Defaults describe the starting point before those actions. Baselines describe a recommended target, and Microsoft explicitly frames them as starting points requiring organizational tailoring [Microsoft Learn: Security baselines guide — baseline principles](https://learn.microsoft.com/en-us/windows/security/operating-system-security/device-management/windows-security-configuration-framework/windows-security-baselines). Treat both as hypotheses to test.

## Technical definition: four kinds of "default"

| Kind | Example | Why it is not environment truth |
|---|---|---|
| Product default | Automatic user rights assignments for a new installation | Domain GPOs, local policy and security templates can replace them |
| Documented default group | Domain Admins membership, Builtin Administrators nesting | Membership and protected-object ACLs are routinely customized |
| Baseline recommendation | SCT or CIS setting values | A recommendation is not applied until a tool or GPO applies it |
| UI state | A GPO setting shown as *Not Configured* | Means "no policy value defined here" — other GPOs may define it; the effective value may come from a preference or direct edit |

Microsoft's baseline guidance states that a setting is enforced only when it mitigates a contemporary threat without worse operational impact, and that defaults are enforced only under specific conditions [Microsoft Learn: Security baselines guide](https://learn.microsoft.com/en-us/windows/security/operating-system-security/device-management/windows-security-configuration-framework/windows-security-baselines). CIS benchmarks similarly describe levels and tailoring rather than universal truth [Microsoft Learn: Center for Internet Security (CIS) Benchmarks](https://learn.microsoft.com/en-us/compliance/regulatory/offering-cis-benchmark).

## Why defaults and reality diverge

1. **Policy overrides.** GPO processing applies local, site, domain and OU settings in order, with link order, enforcement and blocking deciding which value wins; filtering can remove a GPO entirely [Microsoft Learn: Group Policy processing for Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing). See [[policy-evaluation]].
2. **Local configuration and direct edits.** Administrators, applications and preferences write to ordinary registry and file locations. A manual change to a managed key is rewritten at refresh, but a change to a preference location can persist; see [[direct-vs-policy-configuration]].
3. **Tattooing.** Security settings are merged into a local security database, so removing a GPO does not necessarily restore a prior default [Microsoft Learn: Security policy settings — persistence](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings). [[security-settings-engine]] covers this mechanism.
4. **Protected-object enforcement.** AdminSDHolder's descriptor is periodically reapplied by SDProp to protected principals, so an ACL edit can be reversed on a schedule [Microsoft Learn: Appendix C — Protected Accounts and Groups](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/appendix-c--protected-accounts-and-groups-in-active-directory). A documented "default" ACL is especially unreliable there.
5. **Replication and refresh timing.** GPC and GPT replicate independently; clients read whichever DC they discover and refresh on their own schedule. A default may be present on one DC but not yet on another — see [[replication]] and [[configuration-drift]].
6. **Version and edition differences.** Default logging, refresh behavior and group scope have changed across Windows versions; documentation itself contains conflicting refresh passages. Domain and forest [[functional-levels]] are another version-dependent state whose feature gates must be read from the environment. Any default claim must carry a version and be verified.
7. **Cached state.** Cached logon verifiers allow sign-in without domain validation, and cached credentials can be stale after a password change [Microsoft Learn: Cached domain logon information — more information](https://learn.microsoft.com/en-us/troubleshoot/windows-server/user-profiles-and-logon/cached-domain-logon-information). The observed behavior can differ from the directory's configured state.
8. **Interface mismatch.** `secpol.msc` shows the local GPO, not the effective audit policy; `auditpol /get /category:*` reports the defined subcategory settings [Microsoft Learn: AuditPol and Local Security Policy results may differ](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/auditpol-local-security-policy-results-differ). A console's "default" label is not proof.

## Concrete example

An auditor reads that Authenticated Users has Read and Apply Group Policy on every GPO by default and concludes a GPO applies to all users. In the environment, Apply was removed from Authenticated Users and granted to a filtered group; the GPO is linked to an OU where the target computer does not reside; and the user's token was built before a membership change. Three separate customizations invalidate the default-based conclusion. The observed result requires scope inspection, filtering evidence and token inspection — see [[policy-evaluation]] and [[group-membership-resolution]].

## Verification method

1. **Name the claim.** Write the exact setting, principal, container and host, and mark it as default, baseline or observed.
2. **Query the stored layer on a named DC.** Use ADUC/ADSI Edit or PowerShell AD tooling with an explicit `-Server` (see [[adsi-edit]], [[powershell-ad]]) so the answer is tied to a replica.
3. **Resolve the calculated layer.** Use [[rsop]]/[[gp-results]] for policy, [[effective-permissions]] for a specific object, or the relevant resultant cmdlet for password policy.
4. **Inspect the observed layer on the host.** Use `gpresult`, `secedit /export`, `auditpol /get`, `whoami /all` or direct registry inspection as appropriate [Microsoft Learn: AuditPol and Local Security Policy results may differ — resolution](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/auditpol-local-security-policy-results-differ).
5. **Compare against a baseline with a tool that can diff.** Policy Analyzer compares GPO sets and snapshots; `secedit /analyze` compares current settings with a template [Microsoft Learn: Microsoft Security Compliance Toolkit Guide — Policy Analyzer](https://learn.microsoft.com/en-us/windows/security/operating-system-security/device-management/windows-security-configuration-framework/security-compliance-toolkit-10). Remember that a baseline comparison tests conformance, not effective behavior on a host.
6. **Record limitations.** Note retrieval time, binding target, privilege context, prerequisites and version. A negative finding ("no GPO", "no event") requires proving the prerequisites for generation.

[[configuration-verification]] and [[security-baselines]] give the domain-specific workflows; [[configuration-drift-audit]] covers recurring comparison.

## Common misconceptions

- **"Microsoft recommends it, so it is configured."** Baselines are distributions of settings, not live policy.
- **"Not Configured means disabled."** It means no value is defined at that node; other sources can supply one.
- **"The console shows the effective value."** Most consoles show a single store; see [[evidence-source-map]].
- **"Defaults are consistent across versions."** They are not; verify against the deployed build.

## Defensive / administrative relevance

Baseline drift detection is useful precisely because it surfaces deviations from an agreed starting point, but a clean report does not prove that a setting reached a host or survived filtering. Correlate baseline results with host observation and health checks; see [[configuration-drift]].

## Limitations — What this page does not tell you

This page does not list any product's default values, reproduce Microsoft or CIS baselines, or provide complete command syntax for every verification tool. It does not tell you whether a specific setting in your environment has been customized; that requires the queries described above. Version-dependent defaults must be confirmed in the deployed environment rather than assumed from documentation.

## Related concepts

[[configuration-verification]], [[security-baselines]], [[effective-state]], [[configuration-drift]], [[evidence-and-verification]], [[gp-processing]], [[configuration-drift-audit]], [[group-membership-resolution]], [[permission-evaluation]], [[security-settings-engine]], [[evidence-source-map]]
