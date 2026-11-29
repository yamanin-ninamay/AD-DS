---
title: "PowerShell AD Tooling"
section: tools
slug: powershell-ad
aliases: ["ActiveDirectory Module", "Get-ADUser", "AD PowerShell"]
summary: "The ActiveDirectory PowerShell module reads and changes directory objects through ADWS/LDAP; most output is raw or filtered directory data, with a small set of calculated result cmdlets."
evidence: source
related:
  - rsat
  - adsi-edit
  - adac
  - ad-objects
  - groups
  - ldap
  - source-vs-result
  - microsoft-diagnostic-tools
refs:
  - title: "ActiveDirectory Module"
    author: "robinharwood (Microsoft Learn)"
    url: "https://learn.microsoft.com/en-us/powershell/module/activedirectory/?view=windowsserver2025-ps"
    section: "Module overview; cmdlet list; RSAT installation note"
    date: "2016-12-27"
  - title: "Advanced AD DS Management Using Active Directory Administrative Center (Level 200)"
    author: "robinharwood (Microsoft Learn)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/adac/advanced-ad-ds-management-using-active-directory-administrative-center--level-200-"
    section: "ADWS port 9389; trace log showing bound domain controller"
    date: "2025-06-26"
  - title: "Get-ADTrust (ActiveDirectory)"
    author: "robinharwood (Microsoft Learn)"
    url: "https://learn.microsoft.com/en-us/powershell/module/activedirectory/get-adtrust?view=windowsserver2025-ps"
    section: "Description; -Server parameter defaults; Notes"
    date: "2016-12-27"
  - title: "Get-ADUserResultantPasswordPolicy (ActiveDirectory)"
    author: "robinharwood (Microsoft Learn)"
    url: "https://learn.microsoft.com/en-us/powershell/module/activedirectory/get-aduserresultantpasswordpolicy?view=windowsserver2025-ps"
    section: "Description; precedence; Notes"
    date: "2016-12-27"
  - title: "Get-Acl (Microsoft.PowerShell.Security)"
    author: "Microsoft Learn / PowerShell"
    url: "https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.security/get-acl?view=powershell-7.6"
    section: "Description; Notes; SDDL and Audit fields"
    date: "2024-01-18"
  - title: "Group membership changes do not update over some VPN connections"
    author: "Microsoft Learn Support"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-client/group-policy/group-membership-changes-not-updating-over-some-vpn-connections"
    section: "Cause; effects on the user security context and Group Policy reporting"
    date: "2026-02-12"
  - title: "Enable Database 32k pages optional feature in Active Directory Domain Services on Windows Server | Microsoft Learn"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/enable-32k-pages-optional-feature"
    section: "Illustration source"
    date: "n.d."
---

## Overview

The ActiveDirectory module for Windows PowerShell is a collection of cmdlets for managing AD DS domains, AD LDS configuration sets and Active Directory Database Mounting Tool instances in one package [Microsoft Learn: ActiveDirectory Module](https://learn.microsoft.com/en-us/powershell/module/activedirectory/?view=windowsserver2025-ps). It is the scriptable counterpart to [[adac]] and [[aduc]], and is acquired through [[rsat]] on clients. This page describes the tool layer: which subsystem it touches, what it returns, and where its output stops being raw directory data.

## Tool profile

| Aspect | ActiveDirectory module |
|---|---|
| What it does | Queries and modifies directory objects, trusts, replication metadata and password-policy objects; resolves a few resultant values |
| Subsystem | AD DS via Active Directory Web Services (ADWS) and LDAP; also AD LDS and database mounting instances |
| Data accessed | Domain objects and attributes from a named DC; replication metadata; trust objects; PSOs |
| Displays | Object property sets (default or `-Properties *`), filtering/search output, resultant PSO, ACL/SDDL via companion cmdlets |
| Does not display | Logon-token contents, local SAM/policy state, SYSVOL files, GPO settings/RSoP, event logs, cross-replica consistency |
| Output character | Mostly **raw configured** attributes; default property sets are **filtered**; resultant cmdlets are **calculated**; no graph inference |
| Principal limitation | Each call binds to one DC by locator rules unless `-Server` is pinned; cmdlet availability/behavior is versioned |

## Subsystem and data path

The cmdlets are not generic Windows queries: they speak to the directory through ADWS on a domain controller. Microsoft's ADAC trace documentation shows ADWS listening on TCP 9389 and management calls such as `Get-ADDomainController -Service:ADWS` followed by a PowerShell drive bound to a specific DC [Microsoft Learn: Advanced AD DS Management Using ADAC](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/adac/advanced-ad-ds-management-using-active-directory-administrative-center--level-200-). The ActiveDirectory module page notes that RSAT is delivered as Features on Demand from Windows 10 version 1809 and that PowerShell 7 compatibility must be checked separately [Microsoft Learn: ActiveDirectory Module](https://learn.microsoft.com/en-us/powershell/module/activedirectory/?view=windowsserver2025-ps).

## What the cmdlets access and display

Common read cmdlets include `Get-ADObject`, `Get-ADUser`, `Get-ADGroup`, `Get-ADComputer`, `Get-ADDomainController`, `Get-ADRootDSE`, `Get-ADTrust` and `Get-ADReplication*` variants, alongside write cmdlets such as `Set-ADUser`, `New-ADObject` and `Remove-ADObject` [Microsoft Learn: ActiveDirectory Module](https://learn.microsoft.com/en-us/powershell/module/activedirectory/?view=windowsserver2025-ps). By default a cmdlet returns a limited property set; `-Properties *` asks for all attributes that the cmdlet can return. The result is **configured source data from one replica**, not a merged forest-wide view.

The `-Server` parameter is the provenance control. Microsoft documents its default as derived from the pipeline object, an Active Directory provider drive, or the domain of the computer running PowerShell [Microsoft Learn: Get-ADTrust](https://learn.microsoft.com/en-us/powershell/module/activedirectory/get-adtrust?view=windowsserver2025-ps). Repeated calls without a pinned DC can therefore answer from different replicas. For directory queries this matters as much as for [[ldap]] searches issued by other tools.

A few cmdlets are deliberately calculated. `Get-ADUserResultantPasswordPolicy` returns the one resultant PSO for a user after direct and group-assignment precedence is resolved [Microsoft Learn: Get-ADUserResultantPasswordPolicy](https://learn.microsoft.com/en-us/powershell/module/activedirectory/get-aduserresultantpasswordpolicy?view=windowsserver2025-ps). Its output is a **calculated** value derived from configured PSO objects, and the cmdlet is documented as not working against an AD snapshot or AD LDS. Security descriptors are a separate path: `Get-Acl` on the AD provider returns a descriptor object whose `Format-List` output includes `Group`, `Audit` and `Sddl`, with SDDL described as containing all descriptor information in a storable, parseable form [Microsoft Learn: Get-Acl](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.security/get-acl?view=powershell-7.6). That is raw descriptor data serialized as text, not an allow/deny decision.

## What PowerShell AD does not display

- It does not report the current access token. A directory change to [[groups|group]] membership does not alter an existing token, and both `whoami /groups` and Group Policy reporting caches can remain stale until sign-in conditions change [Microsoft Learn Support: Group membership changes and VPN connections](https://learn.microsoft.com/en-us/troubleshoot/windows-client/group-policy/group-membership-changes-not-updating-over-some-vpn-connections).
- It does not report GPO settings, link order or RSoP; use [[gpmc]] and [[gp-results-tool]].
- It does not report local security policy, registry values or event logs; those require the corresponding Windows tooling.
- It does not model attack paths or infer relationships between objects; a graph tool's edges are a different evidence layer.
- It does not, by itself, prove that two domain controllers agree.

## Defensive and administrative relevance

For reproducible evidence, pin `-Server` to a named DC, record the cmdlet and its arguments, and separate retrieval from calculation. A sound directory audit captures raw attributes with `Get-ADObject`/`Get-ADUser`, resolves a specific resultant value with the appropriate cmdlet, and then corroborates runtime state on the affected host. This is the same "source versus result" discipline described in [[source-vs-result]] and [[evidence-source-map]].

## Common misconceptions

- "PowerShell is raw, therefore always authoritative": output is limited by the cmdlet's default property set, the caller's rights and the chosen replica.
- "Resultant" means "observed": a resultant PSO is calculated from directory inputs, not read from a live logon session.
- "AD module can check effective permissions": it exposes descriptors via `Get-Acl`, but the canonical per-principal calculation view is discussed in [[effective-permissions]] and [[adsi-edit]].

## Limitations — What this page does not tell you

This page does not enumerate every cmdlet or document ADSI COM scripting, LDP editing or offline `ntds.dit` mounting. It does not explain the access-check algorithm ([[permission-evaluation]]), GPO processing ([[gp-processing]]) or token construction ([[security-tokens]]). Cmdlet names, properties, `-Server` defaults and module compatibility are version-dependent across Windows Server 2016/2019/2022/2025 and PowerShell 5.1/7.x monikers; confirm against the deployed version before relying on a specific invocation.

## Illustrations

![PowerShell console showing Enable-ADOptionalFeature output for an AD DS optional feature](assets/img/powershell-ad-optional-feature.png)

**Image source:** [Enable Database 32k pages optional feature in Active Directory Domain Services on Windows Server | Microsoft Learn](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/enable-32k-pages-optional-feature) — Microsoft. Microsoft Learn documentation image; CC BY 4.0 with attribution to source page.

## Related concepts

- [[adsi-edit]] — raw attribute and descriptor editor for comparison
- [[adac]] — GUI that emits these cmdlets
- [[rsat]] — delivery mechanism for the module on clients
- [[ad-objects]] and [[groups]] — primary directory data types
- [[source-vs-result]] — why a resultant cmdlet is not source data
