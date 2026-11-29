---
title: "Where Windows Security Settings Exist"
section: eval
slug: where-windows-security-settings-exist
aliases: ["Windows Security Settings"]
summary: "Windows security settings are split across the LSA policy database, SAM, Secedit.sdb, Audit.csv, object security descriptors and event channels — no single console shows all of them as effective state."
evidence: configured
related:
  - security-policy
  - user-rights
  - windows-auditing
  - security-settings-engine
  - effective-state
  - where-windows-configuration-exists
  - evidence-sources-and-reliability
refs:
  - title: "Security policy settings"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings"
    section: "Security Settings extension architecture; persistence; processing order"
    date: "2017-04-19"
  - title: "Credentials Processes in Windows Authentication"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication"
    section: "Local Security Authority; SAM database; cached credentials and LSA secrets"
    date: "2025-06-30"
  - title: "secedit export"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/secedit-export"
    section: "Parameters /db, /mergedpolicy, /areas"
    date: "2017-10-16"
  - title: "AuditPol and Local Security Policy results may differ"
    author: "Microsoft Support"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/auditpol-local-security-policy-results-differ"
    section: "Cause and resolution"
    date: "2026-02-12"
  - title: "Advanced security auditing FAQ"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/auditing/advanced-security-auditing-faq"
    section: "Basic versus advanced; DACL versus SACL; global object access auditing"
    date: "2022-05-24"
---

## Overview

"Windows security settings" covers several computer-scoped rule sets: [[user-rights|logon rights and privileges]], audit policy, security options, account policies, [[file-folder-acls|file]] and [[registry-acls|registry]] security, restricted groups, service startup and security, and public-key policies. They are delivered by local policy, Group Policy or security templates and enforced by different subsystems — LSA, SAM, the Service Control Manager, the registry and the file system [Microsoft Learn: Security policy settings](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings). [[security-policy]] is the canonical concept page; this page is the location map.

## Where each datum lives

| Datum | Physical location | Owning component / evaluator | Evidence tool |
|---|---|---|---|
| User rights and privileges | LSA policy database, exposed through `HKLM\SECURITY`; GPO values arrive in `.inf` files from SYSVOL | LSA copies rights into the token at logon; SRM checks them at runtime | `whoami /priv`, `secedit /export /areas USER_RIGHTS` [Microsoft Learn: Credentials Processes](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication) |
| Local accounts and groups | SAM database on each computer; local groups on a domain controller are not the same as domain groups | SAM enforces local account policy and group membership | Local Users and Groups, SAM APIs |
| Applied security configuration and rollback history | `Secedit.sdb`, a permanent local database with a settings table | Security Settings engine (`scesrv.dll`) merges and applies; `scecli.dll` is the Group Policy CSE | `secedit /export`, `/analyze` [Microsoft Learn: secedit export](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/secedit-export) |
| Local Group Policy authored values | Local GPO files, including `Audit.csv` for advanced audit subcategories | Local Group Policy editor / CSE at refresh | [[security-policy-interfaces|secpol.msc]] |
| Effective audit categories and subcategories | LSA policy database; basic and advanced policy are separate mechanisms | Audit subsystem generates events according to the effective policy | `auditpol /get /category:*` [Microsoft Support: AuditPol and Local Security Policy results may differ](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/auditpol-local-security-policy-results-differ) |
| Whether an object access is audited | Object SACL, plus a global object access auditing policy where configured | Access check evaluates the SACL; event production also needs the matching audit subcategory | ADUC Auditing tab, SDDL, `auditpol /resourceSACL` [Microsoft Learn: Advanced security auditing FAQ](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/auditing/advanced-security-auditing-faq) |
| Service startup and permissions | SCM database; each service object has its own security descriptor | SCM checks descriptors at `OpenSCManager` / `OpenService` | `QueryServiceObjectSecurity`; see [[service-security-model]] |
| Registry values and their ACLs | Registry hives; managed policy values under reserved `Policies` branches | Registry resource manager; CSE writes values at refresh | Registry Editor, `Get-Acl`; see [[registry-acls]] |
| Event logs and channels | `%SystemRoot%\System32\Winevt\Logs\*.evtx`, channel configuration and retention settings | Event log service and providers | Event Viewer, `Get-WinEvent`, `wevtutil`; see [[security-event-logs]] |
| Credentials for active logon sessions | LSASS memory, cached verifiers in the security hive, on-disk LSA secrets | LSA / LSASS | Diagnostic tooling only at a high level; see [[credential-architecture]] |

## Storage -> application -> evaluation -> evidence

Group Policy security settings are downloaded from SYSVOL as text `.inf` templates, merged by processing order into `Secedit.sdb`, and then applied through LSA, SAM, the SCM, the registry and the file system [Microsoft Learn: Security policy settings](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings). That staged path explains why three tools can disagree without any of them being broken: [[gp-results|Group Policy Results]] reports which policy was applied and with what precedence; `secedit /export /mergedpolicy` reports the stored applied settings; `whoami /all` reports one current token [Microsoft Learn: gpresult](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/gpresult) · [Microsoft Learn: whoami](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/whoami). Auditing adds a further prerequisite: a policy setting alone does not create events without a matching SACL and an enabled channel. [[effective-state-verification]] and [[evidence-source-map]] describe how to correlate these layers.

Two timing effects matter. Rights and group changes affect an account at its **next logon**, not immediately, because tokens are built at logon [Microsoft Learn: Access this computer from the network](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/access-this-computer-from-the-network). Security settings can **tattoo**: when a policy stops defining a value, the local database may retain the previous value rather than reverting to a theoretical default [Microsoft Learn: Security policy settings — persistence](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings). See [[security-settings-engine]] and [[configuration-drift]].

## Limitations — What this page does not tell you

This page does not give exact refresh intervals, list all user rights and audit subcategories, provide every registry policy path, or describe credential memory layouts. It does not determine which setting won on a particular host, whether a privilege is enabled in another session, or whether an event was generated. Archived Microsoft documentation underlies some of the architectural detail; UI labels and defaults are version-dependent and must be verified on the operating systems in scope. It does not cover MDM/CSP management or Entra ID device state.

## Related concepts

[[security-policy]], [[local-security-policy]], [[user-rights]], [[windows-auditing]], [[windows-security-objects]], [[security-settings-engine]], [[security-policy-interfaces]], [[service-security-model]], [[where-windows-configuration-exists]], [[where-permissions-exist]], [[effective-state]], [[evidence-sources-and-reliability]]
