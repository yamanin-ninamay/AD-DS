---
title: "Active Directory Administrative Center"
section: tools
slug: adac
aliases: ["ADAC", "dsac.exe"]
summary: "ADAC is a PowerShell-backed GUI for directory objects, Recycle Bin and fine-grained password policies; its views are filtered or calculated, and it depends on ADWS on a domain controller."
evidence: source
related:
  - aduc
  - adsi-edit
  - powershell-ad
  - rsat
  - ad-objects
  - groups
refs:
  - title: "Advanced AD DS Management Using Active Directory Administrative Center (Level 200)"
    author: "robinharwood (Microsoft Learn)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/adac/advanced-ad-ds-management-using-active-directory-administrative-center--level-200-"
    section: "Architecture; Storage and filtering; FGPP; PowerShell History Viewer; Troubleshooting AD DS management"
    date: "2025-06-26"
  - title: "ActiveDirectory Module"
    author: "robinharwood (Microsoft Learn)"
    url: "https://learn.microsoft.com/en-us/powershell/module/activedirectory/?view=windowsserver2025-ps"
    section: "Module overview; RSAT installation note"
    date: "2016-12-27"
  - title: "Get-ADUserResultantPasswordPolicy (ActiveDirectory)"
    author: "robinharwood (Microsoft Learn)"
    url: "https://learn.microsoft.com/en-us/powershell/module/activedirectory/get-aduserresultantpasswordpolicy?view=windowsserver2025-ps"
    section: "Description; RSoP precedence; Notes"
    date: "2016-12-27"
  - title: "Access is denied error when you try to create NTDS Settings object"
    author: "Microsoft Learn Support"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/access-denied-create-ntds-settings-object"
    section: "Resolution; ADSI Edit Effective Access"
    date: "2026-02-12"
  - title: "Manage objects and their properties in AD DS - Training | Microsoft Learn"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/training/modules/introduction-to-ad-ds/6-manage-objects-active-directory"
    section: "Illustration source"
    date: "n.d."
  - title: "AD DS Simplified Administration | Microsoft Learn"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/ad-ds-simplified-administration"
    section: "Illustration source"
    date: "n.d."
---

## Overview

Active Directory Administrative Center (`dsac.exe`, ADAC) is a management GUI layered over the Active Directory PowerShell module. Microsoft describes the underlying architecture as a set of UI assemblies and the Active Directory management DLLs, with operations expressed as cmdlets [Microsoft Learn: Advanced AD DS Management Using ADAC](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/adac/advanced-ad-ds-management-using-active-directory-administrative-center--level-200-). Unlike [[aduc]], its distinctive functions are the Recycle Bin, fine-grained password policy (FGPP) editors and a PowerShell History Viewer that reveals the literal commands it ran.

ADAC reads and writes [[ad-objects]] in domain partitions; it is not a policy-evaluation engine and not a raw descriptor editor. The canonical concept for the policy database is [[security-policy]] elsewhere on this site; ADAC does not expose local policy.

## Tool profile

| Aspect | ADAC |
|---|---|
| What it does | Manages directory objects, restores deleted objects, edits and resolves FGPP, records PowerShell commands |
| Subsystem | AD DS via Active Directory Web Services (ADWS), backed by the ActiveDirectory module |
| Data accessed | Domain-partition objects and attributes, deleted objects, password-settings objects |
| Displays | Filtered management lists, property editors, Deleted Objects container, directly associated and resultant password settings, cmdlet history |
| Does not display | Live tokens, effective object access, GPO settings/RSoP, SYSVOL contents, non-domain partition deleted objects |
| Output character | **Filtered** list views and **interpreted** forms; resultant password settings are **calculated**; history is verbatim command text |
| Principal limitation | ADWS dependency, client-side filtering with a 20,000-object default, one domain controller per traced operation |

## Subsystem and data path

ADAC requires Active Directory Web Services on a reachable domain controller; Microsoft identifies port 9389 and the ADWS service as prerequisites, with explicit errors when no DC runs it [Microsoft Learn: Advanced AD DS Management Using ADAC](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/adac/advanced-ad-ds-management-using-active-directory-administrative-center--level-200-). The console's trace log records the `Get-AD*` calls and the specific DC contacted, for example `Get-ADDomainController -Service:ADWS`, then a `New-PSDrive` bound to `dc1.corp.contoso.com` [Microsoft Learn: Advanced AD DS Management Using ADAC](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/adac/advanced-ad-ds-management-using-active-directory-administrative-center--level-200-). A "GUI observation" is therefore a sequence of module calls against one replica. The same module is available directly through [[powershell-ad]] and is installed as part of [[rsat]].

## What ADAC displays — and what it hides

The management list shows objects from a selected container, but the console artificially limits a container view to 20,000 objects by default (configurable up to 100,000) and relies on client-side filtering [Microsoft Learn: Advanced AD DS Management Using ADAC](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/adac/advanced-ad-ds-management-using-active-directory-administrative-center--level-200-). An apparently empty result is not proof of absence; a server-side search is the documented workaround for the Deleted Objects container. Recycled objects past `msDS-deletedObjectLifetime` are not shown at all.

Property pages expose *Directly Associated Password Settings* (explicit assignments), whereas *View resultant password settings* shows the FGPP that applies through explicit or implicit group assignment [Microsoft Learn: Advanced AD DS Management Using ADAC](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/adac/advanced-ad-ds-management-using-active-directory-administrative-center--level-200-). The latter is a **calculated** result produced by precedence resolution; the underlying algorithm is documented with the module cmdlet [Microsoft Learn: Get-ADUserResultantPasswordPolicy](https://learn.microsoft.com/en-us/powershell/module/activedirectory/get-aduserresultantpasswordpolicy?view=windowsserver2025-ps).

ADAC does not display a live logon token, an object's effective access for an arbitrary principal, GPO settings, SYSVOL files or security log events. Effective access on a partition is demonstrated with [[adsi-edit]] in Microsoft's DC-promotion troubleshooting guidance [Microsoft Learn Support: NTDS Settings access denied](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/access-denied-create-ntds-settings-object). For GPO layers use [[gpmc]] and [[gp-results-tool]].

## How it works

1. ADAC discovers a DC advertising ADWS and binds an AD PS drive to it.
2. UI actions generate literal ActiveDirectory cmdlets; the History Viewer records them with arguments, including `Get-*` reads when "Show All" is selected.
3. Recycle Bin restore works only for domain partitions and cannot restore a whole subtree in one action; parents must be restored before children.
4. FGPP editors write password-settings objects in `CN=Password Settings Container,CN=System,<domain DN>`; the resultant view resolves precedence across directly and indirectly assigned policies.

Because each step is a directory operation, replication latency applies: Microsoft warns that Recycle Bin enablement is not fully functional until all DCs replicate the configuration change [Microsoft Learn: Advanced AD DS Management Using ADAC](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/adac/advanced-ad-ds-management-using-active-directory-administrative-center--level-200-).

## Verification and defensive relevance

The PowerShell History Viewer is unusually useful for evidence provenance: it turns a GUI action into a reproducible command line, and the trace log can identify the contacted DC. When a GUI result looks wrong, compare the emitted cmdlet, the bound DC and the raw attribute view in [[adsi-edit]] before concluding that data is absent or permissions are wrong.

## Common misconceptions

- "ADAC result" is not one evidence type: lists are filtered, forms are interpreted, and resultant password settings are calculated.
- ADAC's Recycle Bin is not a general forest-wide restore tool: configuration, Domain DNS and Forest DNS partitions require other methods.
## Limitations — What this page does not tell you

This page does not document the FGPP precedence algorithm in full, the access-check algorithm, or SYSVOL/GPO processing; see [[permission-evaluation]], [[gp-processing]] and [[gpos-and-effective-configuration]]. It does not provide a raw security-descriptor workflow — [[adsi-edit]] is canonical. Object caps, client-side filtering, ADWS dependency and partition restrictions must be re-verified on the target Windows build.

## Illustrations

![Active Directory Administrative Center with the IT OU selected in the contoso.com domain](assets/img/adac-overview.png)

**Image source:** [Manage objects and their properties in AD DS - Training | Microsoft Learn](https://learn.microsoft.com/en-us/training/modules/introduction-to-ad-ds/6-manage-objects-active-directory) — Microsoft. Microsoft Learn documentation image; CC BY 4.0 with attribution to source page.


![ADAC Password Settings editor used to create a fine-grained password policy](assets/img/adac-fine-grained-password-policy.png)

**Image source:** [AD DS Simplified Administration | Microsoft Learn](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/ad-ds-simplified-administration) — Microsoft. Microsoft Learn documentation image; CC BY 4.0 with attribution to source page.

## Related concepts

- [[aduc]] — the form-based console ADAC supplements
- [[powershell-ad]] — the module underneath ADAC
- [[adsi-edit]] — raw attribute and descriptor view
- [[rsat]] — how the tools are acquired on clients
- [[ad-objects]] and [[groups]] — the directory data ADAC manages
