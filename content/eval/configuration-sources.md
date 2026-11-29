---
title: "Configuration Sources"
section: eval
slug: configuration-sources
aliases: ["Config Source"]
summary: "A host's state is built from directory data, GPC and GPT settings, local policy, direct edits, security templates, defaults and runtime inputs — each is a source, not a result."
evidence: source
related:
  - source-vs-result
  - effective-state
  - configuration-precedence
  - where-permissions-exist
  - where-gpo-configuration-exists
  - default-vs-customized
  - evidence-source-map
  - windows-laps
refs:
  - title: "[MS-GPOD] Group Policy Application"
    author: "Microsoft Open Specifications"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/93034e3d-b13f-440c-8fb6-8c2195c7cb53"
    section: "Pull model; domain and site SOM searches; GPO filter evaluation"
    date: "2024-10-30"
  - title: "Security policy settings"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings"
    section: "Policy-based management; processing order; persistence"
    date: "2017-04-19"
  - title: "Credentials Processes in Windows Authentication"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication"
    section: "LSA; SAM; cached credentials and tickets"
    date: "2025-06-30"
  - title: "How Security Descriptors are Set on New Directory Objects"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/ad/how-security-descriptors-are-set-on-new-directory-objects"
    section: "DACL and SACL construction precedence"
    date: "2018-05-31"
  - title: "Security baselines guide"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/security/operating-system-security/device-management/windows-security-configuration-framework/windows-security-baselines"
    section: "What is a baseline; baseline principles"
    date: "2025-08-18"
---

## Overview

A configuration source is an original datum written by some component before any precedence resolution, evaluation or observation. In an Active Directory Domain Services (AD DS) environment the relevant sources include directory attributes and descriptors, both halves of a Group Policy Object (GPO), local policy, direct edits, security templates and baselines, OS defaults, and the runtime material produced at logon. These are **source data** or **configured** values; [[effective-state]] is the result, and [[source-vs-result]] defines the full evidence vocabulary. A local Administrator password managed by [[windows-laps]] is one such directory source, stored on the computer object rather than authored locally.

## Source inventory

| Source | Where stored | Applied / evaluated by | Evidence tool | Limitation |
|---|---|---|---|---|
| Directory data (objects, group links, SIDs, descriptors) | NTDS.dit on domain controllers, reached by LDAP; see [[directory-data-storage]] | DC directory service during LDAP operations and token construction | ADSI Edit, `Get-ADObject`, `dsacls` | One replica and one moment; replication can differ |
| GPC metadata and DACL | `groupPolicyContainer` in `CN=Policies,CN=System` | Core Group Policy engine discovers it by LDAP and evaluates its DACL during filtering | GPMC, ADSI Edit | GPC DACL is not the GPT file ACL |
| GPT settings content | `SYSVOL\Policies\{GUID}` with `registry.pol`, `.inf`, scripts, XML | Client-side extensions after retrieval over SMB | File inspection, GPMC, RSoP | Independent replication path; may be stale relative to the GPC |
| Scope metadata | `gPLink` and `gpOptions` on site, domain or OU objects | Client SOM search builds the candidate list | GPMC, ADSI Edit | Link existence is not application |
| Local policy and direct configuration | Local GPO, registry, files, SAM, SCM database | Local administrator, application, or CSE at refresh | Registry Editor, `secedit /export`, `whoami` | Local edits can be overwritten or can tattoo |
| Security templates and baselines | `.inf` templates and downloaded GPO backups | `secedit` engine or GPMC import; baselines are comparison references | Policy Analyzer, `secedit /analyze` | A baseline is a recommendation, not a host's applied state [Microsoft Learn: Security baselines guide](https://learn.microsoft.com/en-us/windows/security/operating-system-security/device-management/windows-security-configuration-framework/windows-security-baselines) |
| Schema and OS defaults | `classSchema.defaultSecurityDescriptor`, built-in policy defaults | Object creation code and OS initialization | Schema tools, `auditpol`, documented defaults | Defaults are frequently overridden; verify rather than assume [Microsoft Learn: How Security Descriptors are Set on New Directory Objects](https://learn.microsoft.com/en-us/windows/win32/ad/how-security-descriptors-are-set-on-new-directory-objects) |
| Runtime inputs | LSASS tokens, Kerberos tickets, cached verifiers | LSA at logon; SRM and resource managers at access checks | `whoami /all`, `klist` | Fixed at logon; stale after membership changes [Microsoft Learn: Credentials Processes](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication) |

Group Policy is explicitly a **pull** system: the client discovers a domain controller, searches directory and site scope, reads GPC properties, evaluates filters and then invokes extensions [Microsoft Open Specifications: MS-GPOD Group Policy Application](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/93034e3d-b13f-440c-8fb6-8c2195c7cb53). Security settings follow a similar staging path: applicable settings are merged by processing order into a local database and applied through LSA, SAM, the registry and the file system [Microsoft Learn: Security policy settings](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings). Neither path is a single source.

**Figure: Sources converge on one host.**

The figure shows that precedence and evaluation sit between authored sources and any claim about effective state.

```mermaid
flowchart TD
  A["AD objects groups and descriptors"] --> E["Scope and precedence evaluation"]
  B["GPC metadata and DACL"] --> E
  C["GPT registry.pol and .inf"] --> E
  D["Local policy and direct edits"] --> E
  F["OS defaults and baselines"] --> E
  E --> G["Applied host state"]
  G --> H["Runtime token and audit events"]
  H --> I["gpresult whoami and logs"]
  G --> I
```

**Sources:** [MS-GPOD Group Policy Application](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/93034e3d-b13f-440c-8fb6-8c2195c7cb53), [Security policy settings](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings), [Credentials Processes in Windows Authentication](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication).

## Limitations — What this page does not tell you

This is a catalogue of source categories, not an exhaustive list of every setting or a determination of which source won on a given host. It does not cover MDM/CSP sources in depth, Entra ID configuration, per-extension merge rules, or exact replication and refresh timings. Collected tool data is itself a source with its own provenance and is treated separately in [[source-vs-result]] and [[evidence-source-map]]. [[configuration-precedence]] describes how sources compete; [[configuration-drift]] describes how a result can diverge from an expected baseline over time.

## Related concepts

[[source-vs-result]], [[effective-state]], [[configuration-precedence]], [[configuration-drift]], [[default-vs-customized]], [[direct-vs-policy-configuration]], [[where-permissions-exist]], [[where-gpo-configuration-exists]], [[where-windows-configuration-exists]], [[evidence-source-map]], [[security-baselines]]
