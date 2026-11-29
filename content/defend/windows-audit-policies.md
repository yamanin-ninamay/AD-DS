---
title: "Windows Audit Policies"
section: defend
slug: windows-audit-policies
aliases: ["Advanced Audit Policy"]
summary: "The auditing angle on Windows audit policy: basic categories versus advanced subcategories, where settings are stored, how SACLs and the Force override affect effective state, and how to verify it."
evidence: configured
related:
  - windows-auditing
  - security-event-logs
  - sacl
  - security-policy
  - local-security-policy
  - common-investigation-errors
  - effective-state-verification
refs:
  - title: "Advanced Audit Policy Configuration settings"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/advanced-audit-policy-configuration"
    section: "Category/subcategory tables; event IDs; defaults and volume"
    date: "2025-05-29"
  - title: "System Audit Policy recommendations"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/audit-policy-recommendations"
    section: "Baseline/stronger tables; legend; events to monitor"
    date: "2025-06-13"
  - title: "Advanced security auditing FAQ"
    author: "Microsoft (archived)"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/auditing/advanced-security-auditing-faq"
    section: "Basic vs advanced; merging; DACL vs SACL; rollback"
    date: "2022-05-24"
  - title: "Audit: Force audit policy subcategory settings to override audit policy category settings"
    author: "Microsoft (archived)"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/audit-force-audit-policy-subcategory-settings-to-override"
    section: "Reference; SCENoApplyLegacyAuditPolicy; defaults"
    date: "2017-04-19"
  - title: "AuditPol and Local Security Policy results may differ"
    author: "Microsoft Learn Support"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/auditpol-local-security-policy-results-differ"
    section: "Cause (Audit.csv vs LSA policy); Resolution"
    date: "2026-02-12"
  - title: "AD DS Auditing Step-by-Step Guide"
    author: "Microsoft (archived)"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-R2-and-2008/cc731607(v=ws.10)"
    section: "SACL; schema searchFlags; string limits; event table"
    date: "2012-07-02"
  - title: "auditpol"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/auditpol"
    section: "Sub-commands (/get, /set, /list, /backup, /resourceSACL)"
    date: "2017-10-16"
---

## Overview

Windows audit policy selects *which categories of activity* a computer records: basic policy offers nine settings, while Advanced Audit Policy Configuration offers 40+ subcategories with per-subcategory Success/Failure control. They are mutually incompatible mechanisms, not additive layers. This page is the verification-focused companion to [[windows-auditing]]; records themselves are covered at [[security-event-logs]].

## Where the settings reside

Advanced subcategory settings are stored in the LSA policy database. When delivered by Group Policy they are written to `Audit.csv` in the local GPO and applied by a client-side extension at refresh; basic settings appear directly in the effective audit policy. This is why `secpol.msc`, which shows the local GPO, can disagree with `auditpol /get /category:*`, the supported command for reading the defined (effective) settings. [Microsoft Learn Support: AuditPol and Local Security Policy results may differ](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/auditpol-local-security-policy-results-differ) Subcategories can be enumerated with `auditpol /list /subcategory:*`. [Microsoft Learn: auditpol — subcommands](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/auditpol)

## How the effective audit state is formed

Applying advanced policy through a GPO clears the computer's current audit policy before applying the resulting advanced policy. Microsoft recommends enabling the security option *Audit: Force audit policy subcategory settings to override audit policy category settings* (registry value `SCENoApplyLegacyAuditPolicy`) so legacy categories cannot overwrite subcategory settings; mixing basic and advanced policy otherwise produces unexpected reporting. [Microsoft Learn: Advanced security auditing FAQ — interactions](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/auditing/advanced-security-auditing-faq); [Microsoft Learn: Force audit policy subcategory settings (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/audit-force-audit-policy-subcategory-settings-to-override) At subcategory level, normal GPO merge semantics apply: a higher-precedence OU setting wins over a domain setting. Auditing is per-computer, not per-user; user selectivity comes from the object SACL.

## Policy is not an event

For object access, a matching SACL on the object and the relevant Object Access or DS Access subcategory are both required. Microsoft describes the SACL as the ultimate authority on whether an access check is audited. In AD DS, schema `searchFlags` bit 8 (value 256) can suppress change events for an attribute; string values in change events are truncated by `Maximum Audit String Length` (default 1000, maximum 20480) and binary values appear as `<binary>`. [Microsoft Learn: AD DS Auditing Step-by-Step Guide (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-R2-and-2008/cc731607(v=ws.10)) Event placement is machine-dependent: DS Access events 4662/5136 and Account Logon events 4768/4776 occur on DCs; Logon/Logoff 4624/4625 on the accessed computer. [Microsoft Learn: Advanced Audit Policy Configuration settings — event tables](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/advanced-audit-policy-configuration)

## Misconceptions and version-dependent behavior

- `secpol.msc` is not an effective audit view; it edits the local GPO and has no merged display. [Microsoft Learn Support: AuditPol vs Local Security Policy](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/auditpol-local-security-policy-results-differ)
- Defaults differ by edition and version — for example 4776 and 4662 default to Success on servers but No Auditing on clients — and high-volume subcategories can crowd out other events. Verify locally; do not assume documented defaults. [Microsoft Learn: Advanced Audit Policy Configuration settings — defaults](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/advanced-audit-policy-configuration)
- Rolling back from advanced to basic policy requires setting all subcategories to Not configured, removing `Audit.csv` from SYSVOL, then reconfiguring basic settings. [Microsoft Learn: Advanced security auditing FAQ — rollback](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/auditing/advanced-security-auditing-faq)
- `auditpol /resourceSACL` applies only to Windows 7 / Windows Server 2008 R2; treat this as version-dependent. [Microsoft Learn: auditpol](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/auditpol)

## Verification / defensive relevance

Confirm four things before asserting that an activity should have been recorded: the effective subcategory state (`auditpol /get`), the object SACL, the Force override where advanced policy is used, and the channel/retention state on the machine that would write the event. Recommendation tables such as Appendix L and the System Audit Policy recommendations are starting points, not universal truths; Microsoft recommends establishing a normal baseline and testing changes before deployment. [Microsoft Learn: System Audit Policy recommendations](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/audit-policy-recommendations)

## Limitations — What this page does not tell you

This page does not provide a complete event-ID-to-setting mapping, a SIEM design, or per-edition default tables. It does not tell you whether a given object's SACL actually matches the access you care about, or whether events were retained on a host you did not inspect. Some cited sources are archived and apply to older Windows versions; recheck the Force setting, command availability and defaults against the systems in scope.

## Related concepts

[[windows-auditing]], [[security-event-logs]], [[sacl]], [[security-policy]], [[local-security-policy]], [[common-investigation-errors]], [[effective-state-verification]], [[evidence-source-map]], [[security-baselines]]
