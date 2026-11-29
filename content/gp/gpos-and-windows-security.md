---
title: "GPOs and Windows Security"
section: gp
slug: gpos-and-windows-security
aliases: ["Security Settings GPO"]
summary: "Group Policy delivers Windows security configuration through the Security Settings extension, which merges .inf policy and commits it through the security settings engine into LSA, SAM, the Service Control Manager, the registry and file ACLs."
related:
  - security-settings-engine
  - user-rights
  - service-security-model
  - registry-acls
  - file-folder-acls
  - client-side-extensions
refs:
  - title: "Security policy settings"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings"
    section: "Security Settings extension architecture; policy processing; dependencies; persistence"
    date: "2017-04-19"
  - title: "Security Policy Settings Technical Overview"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/jj966251(v=ws.11)"
    section: "When security settings are applied"
    date: "2016-08-31"
  - title: "Description of group policy restricted groups"
    author: "Microsoft Support"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/description-of-group-policy-restricted-groups"
    section: "Members; Member Of; local groups only"
    date: "2026-02-12"
  - title: "Group Policy overview for Windows Server"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-overview"
    section: "What is a Group Policy; Client-side extensions"
    date: "2025-06-10"
---

## Overview

Windows security settings — account policies, audit policy, [[user-rights|user rights]] and security options, firewall and IPsec, public key policies, software restriction / application control and advanced audit policy — can be delivered by a Group Policy Object (GPO). The GPO is only the delivery vehicle in an Active Directory Domain Services (AD DS) domain; the actual change to Windows state happens through the Security Settings [[client-side-extensions|client-side extension]] and the security configuration engine [Microsoft Learn: Security policy settings — Security Settings extension architecture](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings).

## Components and data flow

| Component | Role |
|---|---|
| `Wsecedit.dll` | Authoring side in Group Policy Object Editor |
| `.inf` templates in the GPT | Declarative security settings downloaded from SYSVOL |
| `Scecli.dll` | Client-side extension: downloads policy, merges by precedence, logs application to WMI/RSoP |
| `Scesrv.dll` | Core engine, hosted in `services.exe` as LocalSystem; import, configure, analyze, propagate |
| `Secedit.sdb` | Permanent local database with a table of persistent settings for rollback |

The engine determines applicable policy, the CSE downloads the `.inf` files, settings are merged by [[lsdou|LSDOU]] precedence (non-conflicting settings accumulate), the resultant set is stored in `Secedit.sdb`, and values are applied through the relevant subsystem: LSA for user rights and logon rights, SAM for restricted groups, the Service Control Manager for service startup and permissions, the registry for values and ACLs, and the file system for file/folder ACLs [Microsoft Learn: Security policy settings — policy processing and dependencies](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings). The [[security-settings-engine]] page covers that engine's database and tattooing behavior in depth.

## Links to Windows security subsystems

- **[[user-rights]]:** assignments are committed to the LSA policy database and captured into tokens at logon; a GPO report does not describe a running token.
- **[[service-security-model]]:** service startup mode and security are applied through the Service Control Manager, which is the authoritative store.
- **[[registry-acls]] and [[file-folder-acls]]:** security descriptors set by policy live on the keys and files themselves, not only in the GPO.
- **[[local-security-policy]] / [[security-policy]]:** the local store and the policy-database concept behind `Secedit.sdb`.

## Restricted Groups and domain controllers

Restricted Groups defines required membership: listed members not currently in the group are added, and current members not on the list are removed (except the Administrator in the Administrators group); `Member Of` specifies other groups the restricted group should join. Microsoft explicitly does **not** support using Restricted Groups to manage **domain** groups — it is a client/local group mechanism [Microsoft Learn: Description of group policy restricted groups](https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/description-of-group-policy-restricted-groups). On domain controllers, password, Kerberos and some security options merge only from GPOs linked at the domain root, keeping DC configuration synchronized [Microsoft Learn: Security policy settings — merging on domain controllers](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings).

## Persistence and verification

Security settings can tattoo: after a defining policy stops defining a value, the local database history can restore a previous value, and registry/file security objects keep applied values until explicitly changed. Security settings also have a separate mandatory reapply interval, documented as every 16 hours even without GPO changes [Microsoft Learn: Security Policy Settings Technical Overview](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/jj966251(v=ws.11)). Verification therefore requires both [[gp-results]] for applied policy and the subsystem's own view (`Secedit.sdb`, LSA/SAM/SCM or the object's security descriptor); see [[gpos-and-effective-configuration]].

## Limitations — What this page does not tell you

This page does not enumerate every security setting, give template authoring syntax, describe MDM/CSP coexistence, or detail the internal `Secedit.sdb` schema. It does not tell you a specific host's effective security configuration, which principal's token already captured a right, or whether a tattooed value will be reverted; those require local inspection and are version-dependent. Exact refresh and merging behavior should be verified against the documentation for the OS in use.

## Related concepts

[[security-settings-engine]], [[user-rights]], [[service-security-model]], [[registry-acls]], [[file-folder-acls]], [[client-side-extensions]], [[local-security-policy]], [[gpos-and-effective-configuration]]
