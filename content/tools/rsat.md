---
title: "RSAT"
section: tools
slug: rsat
aliases: ["Remote Server Administration Tools", "RSAT tools"]
summary: "RSAT is a delivery package of MMC snap-ins, PowerShell modules and command-line tools for remote administration; it produces no evidence of its own and adds no evaluation capability."
related:
  - aduc
  - adac
  - gpmc
  - powershell-ad
  - adsi-edit
  - microsoft-diagnostic-tools
refs:
  - title: "Install and Manage Remote Server Administration Tools in Windows"
    author: "robinharwood (Microsoft Learn)"
    url: "https://learn.microsoft.com/en-us/windows-server/administration/install-remote-server-administration-tools"
    section: "What are RSAT; Available tools; Prerequisites; Install RSAT"
    date: "2025-08-22"
  - title: "Remote Server Administration Tools (KB 2693643)"
    author: "Microsoft Learn Support"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/system-management-components/remote-server-administration-tools"
    section: "Introduction; AD DS and AD LDS tools; Windows 10 1809 or later"
    date: "2026-02-24"
  - title: "ActiveDirectory Module"
    author: "robinharwood (Microsoft Learn)"
    url: "https://learn.microsoft.com/en-us/powershell/module/activedirectory/?view=windowsserver2025-ps"
    section: "Module overview; RSAT installation note"
    date: "2016-12-27"
  - title: "Group Policy Management Console in Windows"
    author: "Orin-Thomas (Microsoft Learn)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-management-console"
    section: "Overview; GPMC included with Windows Server and RSAT"
    date: "2025-05-14"
  - title: "Manage User Accounts with Active Directory Users and Computers in Windows Server"
    author: "Orin-Thomas (Microsoft Learn)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage-user-accounts-in-windows-server"
    section: "Prerequisites; console availability"
    date: "2025-06-30"
---

## Overview

Remote Server Administration Tools (RSAT) is not a single analyzer or console. Microsoft defines it as a collection that includes Server Manager, MMC snap-ins, PowerShell modules and command-line tools used to manage Windows Server roles and features from a Windows client or another server [Microsoft Learn: Install and Manage RSAT](https://learn.microsoft.com/en-us/windows-server/administration/install-remote-server-administration-tools). Its relevance to this knowledge base is packaging and access: it is how an administrator obtains [[aduc]], [[adac]], [[gpmc]], [[adsi-edit]] and [[powershell-ad]] on a management workstation.

## Tool profile

| Aspect | RSAT |
|---|---|
| What it does | Installs and enables remote administration tools for server roles and features |
| Subsystem | Client/Server feature and capability installation; no security-evaluation subsystem of its own |
| Data accessed | Local feature/capability state; the data accessed later depends on the individual tool |
| Displays | Installed tools in Windows Tools or Server Manager; no directory or policy data |
| Does not display | Directory objects, ACLs, GPO settings, RSoP, tokens, policy results or event records |
| Output character | **Not applicable** to evidence: RSAT emits no data. Its tools range from **raw** (ADSI Edit) to **calculated** (Modeling) to **observed** (Results) |
| Principal limitation | Availability depends on OS edition/version; installation grants tools, not permissions or connectivity |

## What is included

Microsoft's tool matrix lists the AD DS and AD LDS tools as including Active Directory Administrative Center, Active Directory Domains and Trusts, Active Directory Sites and Services, Active Directory Users and Computers, ADSI Edit, the ActiveDirectory PowerShell module, and command-line utilities such as LDP.exe, RepAdmin.exe, DCDiag.exe and DSACLs.exe [Microsoft Learn Support: Remote Server Administration Tools](https://learn.microsoft.com/en-us/troubleshoot/windows-server/system-management-components/remote-server-administration-tools). GPMC is documented as included with Windows Server and RSAT [Microsoft Learn: Group Policy Management Console](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-management-console), and ADUC requires AD DS/AD LDS management components to be installed [Microsoft Learn: Manage user accounts in ADUC](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage-user-accounts-in-windows-server).

## How it works

On Windows Server, the tools are installed with Server Manager or `Install-WindowsFeature` (for example `RSAT-AD-Tools -IncludeAllSubFeature`). On Windows 10 version 1809 and later and Windows 11, RSAT is a set of Features on Demand added through *Optional features* or `Add-WindowsCapability`; the module documentation states that the older separate-package model changed with the Windows 10 October 2018 Update [Microsoft Learn: ActiveDirectory Module](https://learn.microsoft.com/en-us/powershell/module/activedirectory/?view=windowsserver2025-ps). Microsoft's prerequisites list Windows 10/11 Pro or Enterprise, administrative privileges locally, administrative privileges on the remote server for the service being managed, and network connectivity [Microsoft Learn: Install and Manage RSAT](https://learn.microsoft.com/en-us/windows-server/administration/install-remote-server-administration-tools).

## What RSAT does not tell you

Installing RSAT does not establish which domain controller a snap-in will bind to, whether ADWS is reachable, or whether the account holds rights to read or change a given object. Those are properties of each tool and of the directory. RSAT does not make a client an authoritative source: a console opened from a workstation still shows one DC's view, subject to replication. It does not evaluate effective permissions, effective policy, or token state, and it does not itself collect audit evidence. For those questions move to the specific tool pages listed below or to [[microsoft-diagnostic-tools]].

## Common misconceptions

- "RSAT installed" is not "AD administration possible": permissions, domain join/Trust state and port access remain prerequisites.
- "RSAT tools are all GUI": the package includes PowerShell modules and CLI utilities whose output shapes differ from the snap-ins.
- A tool's presence does not define its evidence layer. ADSI Edit shows configured raw data; GPMC Modeling calculates a simulation; GPMC Results reads applied state.

## Limitations — What this page does not tell you

This page does not document every RSAT tool or every installation path; version, edition, architecture (including Arm64 availability) and feature names change. It does not describe the internal data model of any snap-in, and it does not replace the canonical pages for [[adsi-edit]], [[gpmc]] or [[powershell-ad]]. Archived KB material mixes older Windows 7/10 instructions with current Feature-on-Demand behavior; verify the installation method against the client build in use.

## Related concepts

- [[aduc]] and [[adac]] — directory GUI tools delivered through RSAT
- [[gpmc]] — Group Policy console delivered through RSAT
- [[adsi-edit]] — low-level editor delivered through RSAT
- [[powershell-ad]] — ActiveDirectory module installed with the AD DS tools
- [[microsoft-diagnostic-tools]] — CLI diagnostics such as `repadmin` and `dcdiag`
