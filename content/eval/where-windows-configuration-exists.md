---
title: "Where Windows Configuration Exists"
section: eval
slug: where-windows-configuration-exists
aliases: ["Windows Config Location"]
summary: "Applied host configuration lives in the registry, file system, service database, local groups and event-log configuration, with runtime state in tokens and tickets — each written by a different channel and observed by a different tool."
evidence: configured
related:
  - where-gpo-configuration-exists
  - where-windows-security-settings-exist
  - registry-policy-and-admx
  - policy-vs-preference
  - direct-vs-policy-configuration
  - effective-state
  - source-vs-result
  - windows-laps
refs:
  - title: "Registry Policy File Format"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/desktop/Policy/registry-policy-file-format"
    section: "Signature and record format; special value names"
    date: "2018-05-31"
  - title: "Define GPOs"
    author: "Microsoft Learn Training"
    url: "https://learn.microsoft.com/en-us/training/modules/implement-group-policy-objects/2-define-gpos"
    section: "Policies and preferences"
    date: "2026-06-05"
  - title: "Service Configuration"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/services/service-configuration"
    section: "QueryServiceConfig and QueryServiceObjectSecurity APIs"
    date: "2018-05-31"
  - title: "Security policy settings"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings"
    section: "Persistence of security settings policy; dependencies on OS technologies"
    date: "2017-04-19"
  - title: "Cached domain logon information"
    author: "Microsoft Support"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/user-profiles-and-logon/cached-domain-logon-information"
    section: "CachedLogonsCount; stale verifier caution"
    date: "2026-02-12"
---

## Overview

Windows configuration is the state a host actually holds: registry values, files and their ACLs, service startup parameters, local group membership, scheduled jobs, audit and event-log settings, and the runtime objects created from them. It is distinct from [[where-gpo-configuration-exists|GPO configuration]] (intent in AD and SYSVOL) and overlaps partly with [[where-windows-security-settings-exist|Windows security settings]] (the security-relevant subset). A value's location often reveals which channel wrote it: managed policy, preference, direct edit, or a local application. [[policy-vs-preference]] and [[direct-vs-policy-configuration]] develop those write paths.

## Where each datum lives

| Datum | Physical location | Owning component / evaluator | Evidence tool |
|---|---|---|---|
| Managed policy values | Reserved `Policies` branches under HKLM and HKCU, written from `registry.pol` by the Registry CSE | Compliant application reads the policy key and disables the corresponding UI | Registry Editor, `gpresult /h`, [[registry-policy-and-admx]] |
| Preference and direct values | Ordinary registry locations and files a user or administrator would edit | Preference CSE in item order; no UI lock | GPMC preference XML, registry inspection |
| Registry key permissions | Security descriptor with the registry key | Registry resource manager | `Get-Acl`, Registry Editor Permissions |
| Files, folders and their ACLs | NTFS volumes; descriptors carried with each object | File-system resource manager | Explorer Security, `Get-Acl` |
| Service configuration and descriptors | Service Control Manager database; startup type, account, binary path and security descriptor | SCM at service creation, query and start | `QueryServiceConfig`, `QueryServiceObjectSecurity`; [[service-security-model]] |
| Local group membership | SAM on members; built-in groups on domain controllers | SAM / LSA; Restricted Groups policy can set members | Local Users and Groups, `whoami /groups`; [[group-membership-resolution]] |
| Security settings and their history | `Secedit.sdb`, LSA policy database, SAM, registry and file-system security objects | Security Settings engine and LSA/SAM/SCM | `secedit /export /mergedpolicy`; [[security-settings-engine]] |
| Event log configuration | Per-log configuration and `.evtx` files under the Windows logs directory | Event log service; retention is per log | `wevtutil gl`, Event Viewer; [[security-event-logs]] |
| Runtime credentials and context | LSASS memory, Kerberos ticket cache, security hive cached verifiers | LSA / LSASS at logon; Kerberos for network access | `whoami /all`, `klist`; [[security-tokens]] |

Managed policy values are rewritten or removed on each refresh, whereas preferences write to normal locations and tattoo by default [Microsoft Learn: Define GPOs](https://learn.microsoft.com/en-us/training/modules/implement-group-policy-objects/2-define-gpos). A direct registry edit to a preference location therefore persists until a refresh overwrites it, while an edit to a managed policy key is normally temporary. `registry.pol` itself uses a binary record format in which the file's `Machine` or `User` location supplies the HKLM/HKCU root [Microsoft Learn: Registry Policy File Format](https://learn.microsoft.com/en-us/previous-versions/windows/desktop/Policy/registry-policy-file-format). A local Administrator password managed by [[windows-laps]] is an example of a host credential whose source is a directory attribute on the computer object rather than the local SAM.

## Storage -> application -> evaluation -> evidence

The chain runs from authored intent (GPC/GPT or a local editor) through client-side application into the host database or registry, then into a process that reads that value, and finally into an observation tool. An event-log setting illustrates the chain well: the audit subcategory is in the LSA policy database, the event channel has its own configuration and retention, and the presence of an event additionally requires a matching object SACL [Microsoft Learn: Advanced security auditing FAQ](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/auditing/advanced-security-auditing-faq). Likewise, a service's descriptor, its logon account and the resources its token can reach are separate questions resolved by separate components [Microsoft Learn: Service Configuration](https://learn.microsoft.com/en-us/windows/win32/services/service-configuration).

**Runtime divergence.** A domain-joined host can hold valid but stale local state: cached logon verifiers, a token fixed at logon, and tickets whose group data is not refreshed from AD on every use [Microsoft Support: Cached domain logon information](https://learn.microsoft.com/en-us/troubleshoot/windows-server/user-profiles-and-logon/cached-domain-logon-information). Security settings can also persist after the defining GPO stops defining them because the local database retains history [Microsoft Learn: Security policy settings](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings). The [[effective-state]] page explains why such values are environment truth even when they no longer match configured intent.

## Limitations — What this page does not tell you

This page does not enumerate all registry policy paths, give scheduled-task internals, list every service right, or describe application-specific configuration stores. It does not determine which source wrote a given value on a particular host, whether that value is enforced after filtering, or whether a process is currently using it. MDM/CSP-managed settings and Entra ID device state are outside scope. Archived Microsoft documentation underpins some architectural claims; exact paths and defaults are version-dependent and should be verified locally. [[configuration-verification]] and [[evidence-source-map]] describe the cross-layer checks needed for a specific finding.

## Related concepts

[[where-gpo-configuration-exists]], [[where-windows-security-settings-exist]], [[where-permissions-exist]], [[registry-policy-and-admx]], [[policy-vs-preference]], [[direct-vs-policy-configuration]], [[default-vs-customized]], [[user-rights]], [[service-security-model]], [[effective-state]], [[configuration-drift]], [[source-vs-result]]
