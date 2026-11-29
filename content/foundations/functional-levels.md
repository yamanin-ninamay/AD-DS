---
title: "Functional Levels"
section: foundations
slug: functional-levels
aliases: ["Domain Functional Level", "Forest Functional Level", "DFL", "FFL"]
summary: "Domain and forest functional levels are directory-stored floors that gate AD DS features and determine which Windows Server versions may run as domain controllers."
related:
  - domain-controllers
  - fsmo-roles
  - directory-partitions
  - rodc
  - ad-schema
  - kerberos-architecture
  - security-principals
refs:
  - title: "Active Directory Domain Services Functional Levels"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/active-directory-functional-levels"
    section: "Interop matrix; 2025 / 2016 / 2012 R2 feature sets; 2019 / 2022 note"
    date: "2025-10-30"
  - title: "Understanding Active Directory Functional Levels"
    author: "Microsoft (Archiveddocs)"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-r2-and-2008/cc754918(v=ws.10)"
    section: "DFL / FFL feature tables (2000–2012 R2); raise guidelines; rollback table"
    date: "2014-06-18"
  - title: "Raise Domain and Forest Functional Levels in AD DS on Windows Server"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/raise-domain-forest-functional-levels"
    section: "Prerequisites; View current functional level; raise procedure"
    date: "2025-07-10"
  - title: "Lower AD DS Domain and Forest Functional Levels in Windows Server"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/lower-domain-forest-functional-levels"
    section: "Supported rollback levels; permissions; PowerShell procedure"
    date: "2026-07-03"
  - title: "Identify Your Functional Level Upgrade"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/identifying-your-functional-level-upgrade"
    section: "Inventory checklist; 2025 / 2016 upgrade paths; 2016 minimum for new forests"
    date: "2024-10-25"
  - title: "[MS-ADTS] Glossary"
    author: "Microsoft Open Specifications"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/b645c125-a7da-4097-84a1-2fa7cea07714"
    section: "DC / domain / forest functional level; mixed mode; RODC"
    date: "2026-10-26"
  - title: "[MS-ADTS] msDS-Behavior-Version: DC Functional Level"
    author: "Microsoft Open Specifications"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/8f0d9838-d9f2-44b8-b018-b41b62c0580c"
    section: "nTDSDSA storage; integer-to-OS table including value 10"
    date: "2026-10-26"
  - title: "[MS-ADTS] msDS-Behavior-Version: Forest Functional Level"
    author: "Microsoft Open Specifications"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/564dc969-6db3-49b3-891a-f2f8d0a68a7f"
    section: "crossRefContainer storage; ≤ any domain level; allowed OS table"
    date: "2026-10-26"
  - title: "[MS-ADTS] BehaviorVersion Updates"
    author: "Microsoft Open Specifications (cindyle)"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/feb24e8c-310c-4ff9-9303-629c7bbebbbb"
    section: "FSMO targets; low-DSA checks; mixed-mode errors; rollback limit"
    date: "2025-11-12"
  - title: "[MS-ADTS] forestFunctionality"
    author: "Microsoft Open Specifications (cindyle)"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/d49624d0-9320-4368-8b0c-a7998ac2abdb"
    section: "Integer values from crossRefContainer"
    date: "2025-04-08"
  - title: "Get-ADDomain (ActiveDirectory)"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/powershell/module/activedirectory/get-addomain"
    section: "DomainMode; SubordinateReferences; example output"
    date: "2016-12-27"
---

## Overview

Functional levels are domain- and forest-wide modes that determine which Active Directory Domain Services (AD DS) features are available and which Windows Server versions may run as [[domain-controllers|domain controllers]]. They constrain neither member servers nor workstations [Microsoft Learn: AD DS Functional Levels](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/active-directory-functional-levels). The setting is stored in the directory as an integer on three distinct objects, so the *configured* mode and the *effective* feature set must be checked separately.

## Why this exists

A new directory capability often depends on behavior that older DCs cannot implement, such as linked-value replication or claims-aware Kerberos. A functional level is the forest's or domain's agreement on a minimum DC capability floor: until every relevant DC supports the behavior, the feature remains gated. This extends the older Windows 2000 mixed/native-mode concept to a versioned ladder [Microsoft Learn: Understanding Active Directory Functional Levels (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-r2-and-2008/cc754918(v=ws.10)).

## Technical definition

Three related but distinct values share the attribute `msDS-Behavior-Version` (attribute ID `1.2.840.113556.1.4.1459`):

- **DC functional level** — the highest level a DC supports, stored on its `nTDSDSA` (or `nTDSDSARO` for an RODC) object in the Configuration NC; it rises on OS upgrade, never decreases, and absence means 0 [Microsoft Learn: MS-ADTS DC Functional Level](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/8f0d9838-d9f2-44b8-b018-b41b62c0580c).
- **Domain functional level (DFL)** — stored on the `domainDNS` root of the domain NC.
- **Forest functional level (FFL)** — stored on `CN=Partitions`, the `crossRefContainer` in the Configuration NC [Microsoft Learn: MS-ADTS Forest Functional Level](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/564dc969-6db3-49b3-891a-f2f8d0a68a7f).

The constraint lattice is asymmetric: a DFL must be ≤ the DC level of every DC hosting a replica of that domain NC; the FFL must be ≤ the DC level of *every* DC in the forest and ≤ each domain's level. A domain may therefore be at a **higher** level than the forest, never lower [Microsoft Learn: MS-ADTS Glossary](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/b645c125-a7da-4097-84a1-2fa7cea07714) [Microsoft Learn: AD DS Functional Levels](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/active-directory-functional-levels).

## Architecture / where the information resides

| Integer | Identifier | DC OS support |
| --- | --- | --- |
| 0 | `DS_BEHAVIOR_WIN2000` | Windows 2000 Server |
| 1 | `DS_BEHAVIOR_WIN2003_WITH_MIXED_DOMAINS` | Windows Server 2003 / R2, mixed domains |
| 2 | `DS_BEHAVIOR_WIN2003` | Windows Server 2003 / R2 |
| 3 | `DS_BEHAVIOR_WIN2008` | Windows Server 2008+ |
| 4 | `DS_BEHAVIOR_WIN2008R2` | Windows Server 2008 R2+ |
| 5 | `DS_BEHAVIOR_WIN2012` | Windows Server 2012+ |
| 6 | `DS_BEHAVIOR_WIN2012R2` | Windows Server 2012 R2+ |
| 7 | `DS_BEHAVIOR_WIN2016` | Windows Server 2016 / 2019 / 2022 |
| 10 | `DS_BEHAVIOR_WIN2025` | Windows Server 2025 only |

There is **no value 8 or 9**: Windows Server 2019 and 2022 reuse the Windows Server 2016 level [Microsoft Learn: AD DS Functional Levels](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/active-directory-functional-levels). `forestFunctionality` returns exactly the integer read from the `crossRefContainer` [Microsoft Learn: MS-ADTS forestFunctionality](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/d49624d0-9320-4368-8b0c-a7998ac2abdb); note that this older protocol page stops at 7, while the current behavior-version pages include 10 — an auditor must use the newer table.

## Relevant components

The PDC emulator accepts DFL changes; the protocol documentation contains a documented inconsistency about forest changes: one MS-ADTS page assigns them to the Domain Naming Master while other Microsoft sources say the operation is performed on the [[fsmo-roles|schema master]] [Microsoft Learn: MS-ADTS Forest Functional Level](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/564dc969-6db3-49b3-891a-f2f8d0a68a7f) [Microsoft Learn: MS-ADTS BehaviorVersion Updates](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/feb24e8c-310c-4ff9-9303-629c7bbebbbb). The [[ad-schema]] holds definitions that can independently gate features; [[replication]] carries level changes; an [[rodc]] has its own `nTDSDSARO` behavior-version object.

## How it works: feature gates

**DFL highlights** [Microsoft Learn: Understanding AD DS Functional Levels (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-r2-and-2008/cc754918(v=ws.10)) [Microsoft Learn: AD DS Functional Levels](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/active-directory-functional-levels):

- Windows 2000 native — universal groups, group nesting, group conversion, SID history (see [[security-principals]]).
- Windows Server 2003 — DC rename, replicated `lastLogonTimestamp`, **constrained delegation**, selective authentication.
- Windows Server 2008 — DFSR SYSVOL, **AES 128/256 Kerberos** (requires a `krbtgt` password change and restart after raising), last interactive logon information, fine-grained password policies.
- Windows Server 2008 R2 — authentication mechanism assurance, automatic SPN management for managed service accounts.
- Windows Server 2012 — claims and compound authentication, Kerberos armoring.
- Windows Server 2012 R2 — DC-side Protected Users protections, authentication policies and silos.
- Windows Server 2016 / 2025 — rolling secrets for smartcard-required accounts, NTLM device restriction; optional 32k database pages in 2025.

**FFL highlights:** 2003 adds forest trusts, domain rename, linked-value replication, [[rodc|RODC]] deployment and schema deactivation; 2008 R2 adds the Active Directory Recycle Bin; 2016 adds PAM using Microsoft Identity Manager; 2019/2022 introduce no new level [Microsoft Learn: Understanding AD DS Functional Levels (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-r2-and-2008/cc754918(v=ws.10)).

**Mixed mode** is a legacy domain state supporting Windows NT 4.0 DCs: it blocks universal groups and nested membership, and raising from below `DS_BEHAVIOR_WIN2003` is rejected while a mixed-mode domain remains [Microsoft Learn: MS-ADTS Glossary](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/b645c125-a7da-4097-84a1-2fa7cea07714).

**Raising and lowering.** All DCs in scope must run at least the target OS, replication must be healthy, and backup/FSMO/GC planning is required [Microsoft Learn: Raise Functional Levels](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/raise-domain-forest-functional-levels). The server checks that no `nTDSDSA` or `nTDSDSARO` has a lower `msDS-Behavior-Version` (`ERROR_DS_LOW_DSA_VERSION`) [Microsoft Learn: MS-ADTS BehaviorVersion Updates](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/feb24e8c-310c-4ff9-9303-629c7bbebbbb). Since Windows Server 2008 R2, lowering is supported with `Set-ADDomainMode` / `Set-ADForestMode`, but the domain cannot drop below the forest level, enabled forest-exclusive features such as Recycle Bin block rollback, and a single Windows Server 2025 DC raises the floor to 2016 [Microsoft Learn: Lower Functional Levels](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/lower-domain-forest-functional-levels).

## Concrete example

A forest reports `Windows2016Forest` and `Windows2016Domain` with 2016 and 2022 DCs — expected, because 2019/2022 share value 7. Promoting a 2025 DC requires domain and forest levels of at least 2016. If the forest is then raised to 2025 (value 10), a rollback cannot go below 2016 while that DC exists, and the rollback must also satisfy the protocol floor of `DS_BEHAVIOR_WIN2008` [Microsoft Learn: Lower Functional Levels](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/lower-domain-forest-functional-levels).

## Diagram

**Figure: Where behavior versions are stored and how they constrain each other.**

```mermaid
flowchart TD
  CFG["Configuration NC"] --> DSA["nTDSDSA / nTDSDSARO: DC level"]
  CFG --> PART["CN=Partitions: forest level"]
  DOM["Domain NC root: domainDNS"] --> DFLV["DFL = msDS-Behavior-Version"]
  DSA --> DCV["Integer 0–7 or 10"]
  PART --> FFLV["FFL = msDS-Behavior-Version"]
  DFLV --> DCV
  FFLV --> DCV
  DCV --> GATE["Feature gates: groups, Kerberos, RODC, Recycle Bin"]
  PDC["PDC emulator FSMO"] --> DOM
  PART --> RULE["FFL ≤ all DC levels and ≤ each DFL"]
  click DSA "domain-controllers.html" "Domain Controllers"
  click PART "directory-partitions.html" "Directory Partitions"
  click PDC "fsmo-roles.html" "FSMO Roles"
  click GATE "kerberos-architecture.html" "Kerberos Architecture"
```

**Legend:** `≤` denotes the documented ordering constraint, not a comparison of OS names; `nTDSDSARO` is the RODC's DC-level object. **Sources:** [Microsoft Learn: MS-ADTS DC Functional Level](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/8f0d9838-d9f2-44b8-b018-b41b62c0580c), [Microsoft Learn: MS-ADTS Forest Functional Level](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/564dc969-6db3-49b3-891a-f2f8d0a68a7f), [Microsoft Learn: AD DS Functional Levels](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/active-directory-functional-levels), [Microsoft Learn: MS-ADTS BehaviorVersion Updates](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/feb24e8c-310c-4ff9-9303-629c7bbebbbb).

## Common misconceptions

- "The functional level is one DC's OS version." It is a floor stored separately for each DC, the domain and the forest.
- "DFL must equal or stay below FFL." The reverse is true: DFL may exceed FFL, never fall below it.
- "2019 and 2022 have their own levels." They report `Windows2016*` modes.
- "Raising upgrades clients or member servers." It does not; it only limits which DC versions may be introduced later.
- "Mixed mode is the Windows 2000 functional level." It is an additional legacy domain state that blocks certain raises.
- "Raising is permanent." Modern releases support constrained lowering.
- "The level alone proves a feature works." Schema version, enabled state and supporting actions such as `krbtgt` refresh can also matter [Microsoft Learn: Understanding AD DS Functional Levels (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-r2-and-2008/cc754918(v=ws.10)).

## Defensive / administrative relevance

Treat the reported mode as **configured state** and verify feature behavior as **effective state**. Inventory domains, DC OS versions, GC and FSMO placement before any change; new forests require Windows Server 2016 or later, and mixed-mode domains or down-level DCs block raises [Microsoft Learn: Identify Your Functional Level Upgrade](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/identifying-your-functional-level-upgrade).

## Verification and investigation

GUI: Active Directory Domains and Trusts shows both levels. PowerShell: `Get-ADDomain | Select-Object DomainMode`, `Get-ADForest | Select-Object ForestMode`, and a loop over `Get-ADForest | Select-Object -ExpandProperty Domains` for every domain [Microsoft Learn: Raise Functional Levels](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/raise-domain-forest-functional-levels). `Get-ADDomain` also returns `SubordinateReferences` including the DNS application partitions [Microsoft Learn: Get-ADDomain](https://learn.microsoft.com/en-us/powershell/module/activedirectory/get-addomain). Directory-level evidence is the `msDS-Behavior-Version` integer on the domain NC root and `CN=Partitions`; corroborate with `Get-ADDomainController` and mixed-mode indicators before concluding a raise is possible.

## Tooling

AD Domains and Trusts, the Active Directory PowerShell module, ADSI Edit / [[ldap|LDAP]] reads of `msDS-Behavior-Version`, and DC inventory tools each expose a different layer: nominal mode, nominal mode, raw source data, and the constraint inputs respectively.

## Limitations — What this page does not tell you

This page does not provide click-by-click raise/lower procedures (see the Microsoft operational articles), per-feature configuration settings, schema-version history, or attack recipes. Feature tables are partly from Windows Server 2008-era archived guidance and are **version-dependent**; verify the current release. The FSMO attribution for forest-level changes is contradictory across Microsoft sources, the older `forestFunctionality` integer table stops at 7, and a functional-level check alone cannot establish that a feature is enabled and functioning. It states no environment-specific level or feature state.

## Related concepts

- [[domain-controllers]]
- [[fsmo-roles]]
- [[directory-partitions]]
- [[rodc]]
- [[ad-schema]]
- [[kerberos-architecture]]
- [[security-principals]]
