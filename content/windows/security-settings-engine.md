---
title: "Security Settings Engine and Secedit.sdb"
section: windows
slug: security-settings-engine
aliases: ["Security Settings Engine", "scecli", "Secedit.sdb", "Tattooing"]
summary: "The Security Settings client-side extension merges declarative .inf policy into a local security database and applies it through LSA, SAM, the service manager, the registry and the file system — which is why configured Group Policy state is not the same as a machine's effective state."
evidence: effective
related:
  - client-side-extensions
  - gpos-and-effective-configuration
  - user-rights
  - local-security-policy
  - security-policy
  - gpo-storage
  - effective-state
refs:
  - title: "Security policy settings"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings"
    section: "Security Settings extension architecture; security settings policy processing; dependencies on other operating system technologies; persistence; when security settings are applied"
    date: "2017-04-19"
  - title: "Administer security policy settings"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/administer-security-policy-settings"
    section: "Security templates; precedence of a policy; analyzing security; tattooing"
    date: "2017-04-19"
  - title: "secedit export"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/secedit-export"
    section: "Overview; /db, /mergedpolicy, /areas"
    date: "2017-10-16"
  - title: "Client-side Processing of Group Policy"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/client-side-processing-of-group-policy"
    section: "Body"
    date: "2018-05-31"
  - title: "[MS-AZOD]: Glossary"
    author: "Microsoft Open Specifications"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-azod/9baf9127-2ffb-4dda-aa45-0efcf409cee5"
    section: "Local Security Authority (LSA) database"
    date: "2024-10-30"
---

## Overview

The Security Settings engine is the component that turns declarative Group Policy security configuration into operating-system state. A Group Policy Object (GPO) does not itself change a user right, a group membership or a file descriptor; it carries a text-based `.inf` security template in its Group Policy Template in SYSVOL. The Security Settings [[client-side-extensions|client-side extension (CSE)]] downloads that template, merges it with other applicable policy and commits the result through the subsystems that own each setting [Microsoft Learn: Security policy settings — Security Settings extension architecture](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings). This page describes that bridge; [[security-policy]] describes the policy set itself and [[local-security-policy]] describes the local policy object.

The central distinction is **configured versus effective**. The GPO's `.inf` is *configured* intent. `Secedit.sdb` is a *staged* resultant record on the machine. The values actually enforced by LSA, SAM, the Service Control Manager, the registry and the file system are *effective* state. These three are routinely different.

## Why this exists

Windows receives security settings from several independent sources: operating-system defaults, direct local edits, a local GPO, site/domain/OU GPOs and standalone security templates applied by `secedit`. A single merge-and-commit point is needed so that conflicting sources produce one deterministic result and so that the previous value can be restored when policy changes. The Security Configuration Manager tool set provides that point, and its persistence behavior is the reason a removed setting does not reliably revert [Microsoft Learn: Administer security policy settings — tattooing](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/administer-security-policy-settings).

## Where the information resides

| Layer | Location | Evidence type |
|---|---|---|
| Declared | GPC metadata in Active Directory Domain Services (AD DS) and `.inf` files in the SYSVOL GPT | Configured |
| Staged | `Secedit.sdb` in `%windir%\security\database`, with a table of persistent settings used for rollback | Derived / stored |
| Enforced | LSA policy database, SAM, SCM configuration, registry and object security descriptors | Effective |

The GPC and the GPT are distinct stores with distinct ACLs, and a client can see one without being able to read the other — a documented cause of policy-application failure. See [[gpo-storage]] and [[gpos-and-effective-configuration]] [Microsoft Learn: Security policy settings — GPO storage](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings).

## Relevant components

The extension is implemented as a pair. `scecli.dll` is the client-side interface: it implements the Group Policy CSE, downloads applicable policy files from SYSVOL, merges them and logs application to WMI/RSoP; it is also used by `secedit.exe`. `scesrv.dll` is the core engine, hosted in `services.exe` running as LocalSystem; it performs import, configure, analysis and policy propagation by calling LSA, SAM and registry APIs [Microsoft Learn: Security policy settings — Security Settings extension architecture](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings). Authoring lives in the Group Policy Object Editor side (`wsecedit.dll`), which is metadata, not applied configuration. LSA's policy database is the authoritative local store for account rights and privileges [Microsoft Learn: MS-AZOD — LSA database](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-azod/9baf9127-2ffb-4dda-aa45-0efcf409cee5).

## How it works

The core engine decides *which* GPOs apply; a CSE is invoked only when one of those GPOs contains data for that extension [Microsoft Learn: Client-side Processing of Group Policy](https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/client-side-processing-of-group-policy). The Security Settings CSE then:

1. Downloads the applicable `.inf` security templates from SYSVOL.
2. Merges them in local -> site -> domain -> OU (parent to child) precedence order. Conflicting settings are resolved by precedence; non-conflicting settings are cumulative. Enforced links and Block Inheritance change which contributions are present [Microsoft Learn: Security policy settings — processing order](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings).
3. Stores the resultant policy in `Secedit.sdb`. On domain controllers, password, Kerberos and some security options merge only from domain-root-linked GPOs, keeping domain controllers synchronized.
4. Applies each setting through its owning subsystem: **LSA** for [[user-rights]] and logon rights, **SAM** for restricted-group membership, the **Service Control Manager** for service startup and security, the **registry** for values and ACLs, and the **file system** for file/folder ACLs [Microsoft Learn: Security policy settings — dependencies on other operating system technologies](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings).

**Figure: Security settings from GPO configuration to effective OS state.**
```mermaid
flowchart LR
  A["GPC metadata in AD DS"] --> B["GPT .inf on SYSVOL"]
  B --> C["scecli.dll CSE<br/>download and merge"]
  C --> D["Secedit.sdb<br/>staged resultant"]
  D --> E["scesrv.dll in services.exe"]
  E --> F["LSA / SAM"]
  E --> G["SCM / registry / file system"]
  F --> H["Effective machine state"]
  G --> H
  H -. "history retained for rollback" .-> D
```
The dashed edge is tattooing: because the local database retains prior values, a setting removed from policy is restored from history rather than cleared, and registry or file ACLs persist until something else changes them [Microsoft Learn: Security policy settings — persistence](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings). **Sources:** [Microsoft Learn: Security policy settings](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings), [Microsoft Learn: Client-side Processing of Group Policy](https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/client-side-processing-of-group-policy), [Microsoft Learn: MS-AZOD — LSA database](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-azod/9baf9127-2ffb-4dda-aa45-0efcf409cee5).

## Relationships with other components

Within the [[client-side-extensions]] family, this CSE is the security counterpart of the registry-policy path [[registry-policy-and-admx]]: one writes registry values from `registry.pol`, the other writes security settings and applies them through system APIs. It is the transport half of [[gpos-and-effective-configuration]] and the mechanism that populates [[security-policy]]. Its outputs feed [[user-rights]] (LSA account rights), [[local-security-policy]] (the local store), and resource ACLs such as [[registry-acls]] and [[file-folder-acls]]. [[effective-state]] is the resulting layer and must be verified locally.

## Concrete example

An administrator removes a user-right assignment from an OU-linked GPO. The GPO now *configures* nothing for that right. At the next refresh, `Secedit.sdb` retains the previous value, so the machine continues to *enforce* it; meanwhile a fresh token created at the next logon is where the right is actually consumed. `gpresult` reports which GPOs applied, `secedit /export /mergedpolicy /areas USER_RIGHTS` reports the merged stored setting, and `whoami /all` reports what a current token holds — three tools answering three different questions [Microsoft Learn: secedit export — /mergedpolicy and /areas](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/secedit-export).

## Common misconceptions

- **"Unlinking a GPO reverts its security settings."** Not reliably: tattooing preserves the earlier value, and registry/file ACLs persist until explicitly changed [Microsoft Learn: Security policy settings — persistence](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings).
- **"`Secedit.sdb` is the effective state."** It is a stored resultant, not a live token or a live LSA/SAM check.
- **"A rights change takes effect immediately for everyone."** A policy change needs no restart, but it becomes effective for an account the next time that account logs on, because rights are captured in the token.

## Defensive relevance and verification

Cross-check layers rather than relying on one tool: `gpresult` for policy and precedence, `secedit /export /mergedpolicy` for applied security settings, ACL inspection for descriptors, and `whoami /all` for token state. Local edits take effect immediately but can be overwritten at the next refresh. Refresh intervals in Microsoft documentation differ by role and version and are configurable, so exact values should be verified locally rather than assumed [Microsoft Learn: Administer security policy settings — when settings are applied](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/administer-security-policy-settings).

## Limitations — What this page does not tell you

This page does not enumerate every security setting, specify current refresh defaults, document the internal schema of `Secedit.sdb`, or describe MDM/CSP delivery in depth. It does not state what any particular host's effective policy is without local verification, and it does not cover BloodHound's modeling of GPOs (a graph-model limitation documented on its own pages). It provides no abuse or evasion procedures.

## Related concepts

The engine is the application stage of [[client-side-extensions]] and [[gpo-storage]]; its result is compared with configured intent on [[gpos-and-effective-configuration]] and [[effective-state]]. Its outputs are [[user-rights]], [[local-security-policy]], [[security-policy]], [[registry-acls]] and [[file-folder-acls]].
