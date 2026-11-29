---
title: "Microsoft Diagnostic Tools"
section: tools
slug: microsoft-diagnostic-tools
aliases: ["dcdiag", "repadmin", "whoami", "secedit"]
summary: "A factual profile of documented Windows diagnostic commands — whoami, secedit, repadmin and dcdiag — and the distinct evidence layer each one reports."
related:
  - evidence-source-map
  - evidence-sources-and-reliability
  - source-vs-result
  - security-tokens
  - security-policy
  - replication
  - domain-controllers
  - effective-state-verification
refs:
  - title: "whoami"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/whoami"
    section: "Syntax; Parameters"
    date: "2025-05-23"
  - title: "secedit"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/secedit"
    section: "Syntax; Remarks; log files"
    date: "2017-10-16"
  - title: "secedit export"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/secedit-export"
    section: "Parameters: /db, /mergedpolicy, /cfg, /areas"
    date: "2017-10-16"
  - title: "dcdiag"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/dcdiag"
    section: "Parameters; known tests; blind spots"
    date: "2023-11-14"
  - title: "Diagnose AD replication failures"
    author: "Microsoft Support"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/diagnose-replication-failures"
    section: "repadmin /showrepl analysis; dependencies"
    date: "2026-02-12"
  - title: "Privileges"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/privileges"
    section: "Privilege state and LUIDs"
    date: "2018-05-31"
  - title: "Troubleshoot Microsoft Entra Connect objects and attributes | Microsoft Learn"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/troubleshoot/entra/entra-id/user-prov-sync/troubleshoot-aad-connect-objects-attributes"
    section: "Illustration source"
    date: "n.d."
---

## Overview

Microsoft ships several command-line diagnostic tools that report different layers of an Active Directory Domain Services (AD DS) environment. They are frequently confused because all produce text that looks like "the configuration", but each answers a different question: `whoami` reports a current access token, `secedit` reports settings held in the local security configuration database, `repadmin` reports replication state between domain controllers, and `dcdiag` runs a framework of domain-controller health tests. None of them is a general effective-state engine, and using one as a proxy for another is the principal source of false conclusions. [Microsoft Learn: whoami](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/whoami) [Microsoft Learn: secedit](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/secedit) [Microsoft Learn: dcdiag](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/dcdiag)

## Tool profile

| Aspect | Detail |
|---|---|
| What it does | Reports token, security-policy database, replication and DC-health state through separate documented commands. |
| Subsystem | LSA/LSASS and tokens; Security Configuration Manager and Secedit.sdb; directory replication; DC tests and event logs. |
| Data accessed | Current token contents; local security database and templates; per-replica replication metadata; DC services, DNS and logs. |
| Displays | Text output: SIDs, privileges and claims; exported security settings; last success/failure per replica; named test results. |
| Does not display | Another layer's state — no token in `secedit`, no GPO application list in `whoami`, no semantic correctness in `repadmin`. |
| Output type | Mostly **observed / reported** snapshots; `secedit /analyze` adds a comparison result; `dcdiag` adds **interpreted** pass/fail tests. |
| Limitations | Point-in-time, privilege-dependent, command-specific blind spots; logs can be overwritten. |

## whoami — the current token

`whoami` reports identity, groups, claims and privileges from the *current access token*. `whoami /all` dumps the whole token; `/groups` and `/priv` show subsets, `/claims` shows claims and `/logonid` shows the logon identifier. Privileges are displayed with their state, and most privileges are disabled by default, so presence in a token is not the same as being enabled. [Microsoft Learn: whoami](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/whoami) [Microsoft Learn: Privileges](https://learn.microsoft.com/en-us/windows/win32/secauthz/privileges)

It interacts with the token produced at logon by [[lsass|LSASS]] — the bridge from authentication to authorization described in [[security-tokens]]. It does not display which GPOs applied (that is RSoP), nor the security settings assigned by policy (that is `secedit`), and it does not reflect a group-membership change made after the token was built: the change becomes effective at the next sign-in. A sign-in that used cached credentials can therefore leave both `whoami /groups` and `gpresult /r` stale. [Microsoft Learn Support: Group membership changes do not update over some VPN connections](https://learn.microsoft.com/en-us/troubleshoot/windows-client/group-policy/group-membership-changes-not-updating-over-some-vpn-connections)

## secedit — the local security database

`secedit` is the command-line interface to the security configuration engine. Documented verbs include `/export`, `/configure`, `/analyze`, `/import`, `/validate` and `/generaterollback`. Without a `/db` parameter the system database in `%windir%\security\database` is used; `/mergedpolicy` merges domain and local security settings for export, and `/areas` scopes an operation to `securitypolicy`, `group_mgmt`, `user_rights`, `regkeys`, `filestore` or `services`. [Microsoft Learn: secedit](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/secedit) [Microsoft Learn: secedit export](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/secedit-export)

Its data source is [[security-policy|local security policy]] as recorded in Secedit.sdb and the LSA policy database, not the access token and not the GPO list. `secedit /export /mergedpolicy /areas USER_RIGHTS` captures currently applied merged user-rights assignments, which is a different question from which GPO supplied them. An exported `.inf` is a database snapshot, not a live token; it cannot show which privileges are enabled in a running process. `secedit /analyze` compares current settings with a template and reports match, mismatch or not-defined. The `scesrv.log` and analysis logs are overwritten on each run, and the snap-in is unavailable on Server Core. [Microsoft Learn: secedit](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/secedit)

## repadmin — replication state

`repadmin` reports [[replication|directory replication]] between domain controllers. Documented commands include `repadmin /showrepl` and `repadmin /replsum` for last success/failure per replica, and `repadmin /showrepl * /csv` for output that can be filtered in a spreadsheet. It reads replication metadata on each DC — USNs, invocation IDs, connection objects and last results. [Microsoft Learn Support: Diagnose AD replication failures](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/diagnose-replication-failures)

It displays transport-level state, not semantic correctness: a healthy replication report does not prove that an ACL, group or password value is correct, and AD replication is separate from SYSVOL replication, which a GPO also depends on. [Microsoft Learn Support: Diagnose AD replication failures](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/diagnose-replication-failures)

## dcdiag — domain-controller health tests

`dcdiag` runs a framework of named tests against domain controllers. Documented tests include Connectivity, Advertising, Replications, CutoffServers, KnowsOfRoleHolders, NCSecDesc, NetLogons, ObjectsReplicated, DfsrEvent (last 24 hours), KccEvent (last 15 minutes) and SystemLog (last 60 minutes); Topology and CheckSecurityError are not run by default, and DNS tests are requested explicitly. It defaults to the local DC; `/s:` targets a named DC and `/e` covers the enterprise. Administrative rights are required. [Microsoft Learn: dcdiag](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/dcdiag)

Its blind spots are documented: Advertising can pass while port 88 is blocked, CutoffServers reports nothing for an unreachable DC, Topology does not validate partner availability or schedules, and KnowsOfRoleHolders does not check consistency across all DCs. A passing test is therefore not proof of full health. [Microsoft Learn: dcdiag](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/dcdiag)

**Figure: Four diagnostic commands, four evidence layers.**
```mermaid
flowchart LR
  TOKEN["Access token (LSASS)"] --> W["whoami"]
  SDB["Secedit.sdb / LSA policy"] --> S["secedit"]
  REPL["Replication metadata per DC"] --> R["repadmin"]
  HEALTH["DC services, DNS, logs"] --> D["dcdiag"]
  W --> OUT["Observed text reports"]
  S --> OUT
  R --> OUT
  D --> OUT
  OUT --> E["Verification conclusion"]
```

The figure maps each command to its own source layer; the reports converge only in an analyst's conclusion, not in the tools themselves. Mixing them produces the common error of treating a replication result as a proof of configuration correctness or a token dump as proof of policy application. [Microsoft Learn Support: Diagnose AD replication failures](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/diagnose-replication-failures)

**Sources:** [Microsoft Learn: whoami](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/whoami) · [Microsoft Learn: secedit](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/secedit) · [Microsoft Learn Support: Diagnose AD replication failures](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/diagnose-replication-failures) · [Microsoft Learn: dcdiag](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/dcdiag)

## What these tools do not tell you

Collectively they do not produce a single unified effective-state answer. `whoami` does not tell which policy assigned a right; `secedit` does not tell whether a privilege is enabled or which GPO won; `repadmin` does not tell whether a replicated value is correct or whether SYSVOL is current; `dcdiag` does not prove end-to-end service availability. They also do not evaluate [[permission-evaluation|access checks]] against a specific object: that requires token and security-descriptor analysis. [Microsoft Learn: secedit export](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/secedit-export)

## Limitations

All outputs are point-in-time and privilege-dependent. Command syntax and test sets are version-dependent — the `dcdiag` article applies to Windows Server 2016/2019/2022, and test names may differ on newer releases. Log files used by `secedit` are overwritten on rerun. See [[evidence-sources-and-reliability]] for how to weigh these reports against other evidence. [Microsoft Learn: dcdiag](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/dcdiag) [Microsoft Learn: secedit](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/secedit)

## Illustrations

![Command prompt showing repadmin /replsummary replication status output](assets/img/repadmin-replsummary.png)

**Image source:** [Troubleshoot Microsoft Entra Connect objects and attributes | Microsoft Learn](https://learn.microsoft.com/en-us/troubleshoot/entra/entra-id/user-prov-sync/troubleshoot-aad-connect-objects-attributes) — Microsoft. Microsoft Learn documentation image; CC BY 4.0 with attribution to source page.

## Related concepts

- [[evidence-source-map]] — which question needs which evidence.
- [[evidence-sources-and-reliability]] — reliability of each source.
- [[source-vs-result]] — raw source versus calculated result.
- [[security-tokens]] — what `whoami` reports.
- [[security-policy]] — what `secedit` reports.
- [[replication]] — what `repadmin` reports.
- [[domain-controllers]] — what `dcdiag` tests.
- [[effective-state-verification]] — combining sources for verification.
