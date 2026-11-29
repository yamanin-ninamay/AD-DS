---
title: "Windows LAPS"
section: windows
slug: windows-laps
aliases: ["LAPS", "Local Administrator Password Solution", "msLAPS", "AdmPwd"]
summary: "Windows LAPS rotates local administrator passwords and stores backups on AD DS computer objects or Entra ID devices, with read and decrypt authorization enforced as separate layers."
related:
  - computers
  - ad-acls
  - gpos-and-effective-configuration
  - where-windows-configuration-exists
  - groups
refs:
  - title: "Windows LAPS overview"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/laps/laps-overview"
    section: "Supported platforms; scenarios; join-state restrictions; deprecation; legacy emulation mode"
    date: "2026-09-14"
  - title: "Windows LAPS architecture"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/laps/laps-concepts-overview"
    section: "Architecture; background processing cycle; password encryption; DSRM; tamper protection"
    date: "2025-05-12"
  - title: "Windows LAPS schema and rights extensions for Windows Server Active Directory"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/laps/laps-technical-reference"
    section: "Schema attributes; OIDs; SearchFlags 904; extended right; Windows Server 2025 attribute"
    date: "2025-05-12"
  - title: "Get started with Windows LAPS and Windows Server Active Directory"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/laps/laps-scenarios-windows-server-active-directory"
    section: "DFL/DC OS matrix; permission cmdlets; retrieval; disaster recovery"
    date: "2025-04-11"
  - title: "Configure Policy Settings for Windows LAPS"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/laps/laps-management-policy-settings"
    section: "Registry roots; setting applicability; GPO path; defaults table"
    date: "2025-06-26"
  - title: "[MS-ADA2]: Attribute ms-LAPS-EncryptedPassword"
    author: "Microsoft Open Specifications"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-ada2/b6ea7b78-64da-48d3-87cb-2cff378e4597"
    section: "Binary structure; MS-GKDI group key; JSON payload"
    date: "2024-04-23"
  - title: "Get-LapsADPassword (LAPS)"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/powershell/module/laps/get-lapsadpassword"
    section: "Output fields; decryption status; recovery mode"
    date: "2023-04-10"
---

## Overview

Windows LAPS is a built-in feature that rotates a managed local administrator password and stores a backup under the device's own directory object, so recovery does not depend on a shared static password. It ships with supported Windows releases and cannot be uninstalled [Microsoft Learn: Windows LAPS overview](https://learn.microsoft.com/en-us/windows-server/identity/laps/laps-overview) [Microsoft Learn: Windows LAPS architecture](https://learn.microsoft.com/en-us/windows-server/identity/laps/laps-concepts-overview). This page establishes where the credential and policy reside, how read and decrypt authorization are separated, and what determines effective stored state. Third-party products are out of scope.

## Why this exists

A single administrative password on many computers is a shared secret: knowing it on one device grants access on all of them. Windows LAPS gives each device its own rotating password and separates *reading*, *decrypting* and *forcing expiration* into distinct capabilities [Microsoft Learn: Windows LAPS architecture — user group permissions](https://learn.microsoft.com/en-us/windows-server/identity/laps/laps-concepts-overview).

## Technical definition: two implementations

Two products share a heritage but are separate implementations:

- **Legacy Microsoft LAPS** is a 2016 downloadable MSI: a Group Policy Client Side Extension (CSE) `AdmPwd.dll` invoked on each Group Policy refresh, with its own schema, templates and module [Microsoft Learn: Windows LAPS overview — deprecation](https://learn.microsoft.com/en-us/windows-server/identity/laps/laps-overview).
- **Windows LAPS** is built in, needs no MSI, and is *not* a CSE: it uses a hard-coded hourly task plus GPO change notifications [Microsoft Learn: Windows LAPS architecture — processing cycle](https://learn.microsoft.com/en-us/windows-server/identity/laps/laps-concepts-overview).

Microsoft deprecated legacy LAPS as of Windows 11 23H2. Migration is immediate, side-by-side (different accounts only), or through a temporary **legacy emulation mode** in which native LAPS honors legacy GPO settings; that mode needs legacy schema/ACLs/templates, cannot encrypt or back up to Entra ID, and is ignored on domain controllers [Microsoft Learn: Windows LAPS overview — emulation mode](https://learn.microsoft.com/en-us/windows-server/identity/laps/laps-overview) [Microsoft Learn: Legacy emulation mode](https://learn.microsoft.com/en-us/windows-server/identity/laps/laps-scenarios-legacy).

**Version dependence:** Windows LAPS needs Windows 11 23H2+, or Windows 10 / 11 / Server 2019 / 2022 with the April 11, 2023 update; Automatic Account Management needs Windows 11 24H2 / Server 2025 [Microsoft Learn: Windows LAPS overview — supported platforms](https://learn.microsoft.com/en-us/windows-server/identity/laps/laps-overview).

## Architecture — where the information resides

**In Active Directory Domain Services (AD DS).** The schema is extended once per forest with `Update-LapsADSchema`, adding the attributes and the `mayContain` entries on the computer class. Credentials and metadata live on the managed device's [[computers|computer object]] [Microsoft Learn: LAPS schema and rights extensions](https://learn.microsoft.com/en-us/windows-server/identity/laps/laps-technical-reference). `msLAPS-Password` holds a clear-text JSON string; `msLAPS-EncryptedPassword` and its history hold encrypted passwords; `msLAPS-EncryptedDSRMPassword` and its history hold DSRM passwords; `msLAPS-PasswordExpirationTime` holds scheduled expiration. The encrypted attributes carry `SearchFlags: 904` (RODC filtering, no-value-audit, confidential, preserve-on-delete) and the `ms-LAPS-Encrypted-Password-Attributes` extended right [Microsoft Learn: LAPS schema — extended rights](https://learn.microsoft.com/en-us/windows-server/identity/laps/laps-technical-reference). The blob holds a timestamp, size and reserved bytes before ciphertext produced with CNG DPAPI as AES-256 against an [MS-GKDI] group key; the decrypted payload is the same JSON [Microsoft Open Specifications: MS-ADA2](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-ada2/b6ea7b78-64da-48d3-87cb-2cff378e4597). `msLAPS-CurrentPasswordVersion` is version-dependent: *not* added by `Update-LapsADSchema` but appearing with the first Server 2025 domain controller, for image rollback detection [Microsoft Learn: LAPS schema — Server 2025 attribute](https://learn.microsoft.com/en-us/windows-server/identity/laps/laps-technical-reference).

**In Entra ID.** The backup resides on the Entra device object as `deviceLocalCredential` data (Graph `deviceLocalCredentialInfo`), with separate RBAC actions for metadata and clear-text reads. The tenant-level LAPS device setting must be on; the device posts directly over HTTPS using its device identity, with no Entra Connect dependency [Microsoft Learn: Get started with Windows LAPS and Entra ID](https://learn.microsoft.com/en-us/windows-server/identity/laps/laps-scenarios-azure-active-directory). AD and Entra backup are mutually exclusive, constrained by join state and selected by `BackupDirectory` [Microsoft Learn: Windows LAPS overview — join-state restrictions](https://learn.microsoft.com/en-us/windows-server/identity/laps/laps-overview).

**Policy configuration.** Four registry roots apply in precedence order: LAPS CSP, Windows LAPS GPO, LAPS Local Configuration, then legacy `AdmPwd`. `BackupDirectory` selects the destination (`0` disabled by default, `1` Entra only, `2` AD only) [Microsoft Learn: Configure Policy Settings for Windows LAPS](https://learn.microsoft.com/en-us/windows-server/identity/laps/laps-management-policy-settings). This is configured state in the registry or [[gpos-and-effective-configuration|GPO configuration]]; the credential on the computer object or Entra device is the effective stored result, and the two are verified separately ([[where-windows-configuration-exists]]).

## Authorization: the ACL and decryptor layers

Three concentric capabilities govern the stored value [Microsoft Learn: Windows LAPS architecture — password security layers](https://learn.microsoft.com/en-us/windows-server/identity/laps/laps-concepts-overview):

1. **Expiration writers** may set expiration time, granted with `Set-LapsADResetPasswordPermission`.
2. **Attribute readers** may query LAPS attributes, granted on an organizational unit with `Set-LapsADReadPasswordPermission` as inheritable ACEs in its `nTSecurityDescriptor` ([[ad-acls]]). Domain Admins has both read and reset permissions by default [Microsoft Learn: Get started with Windows LAPS and AD](https://learn.microsoft.com/en-us/windows-server/identity/laps/laps-scenarios-windows-server-active-directory). `Find-LapsADExtendedRights` enumerates holders of the extended right; since all LAPS **password** attributes are marked confidential, a holder of that extended right on the OU can read them [Microsoft Learn: Find-LapsADExtendedRights](https://learn.microsoft.com/en-us/powershell/module/laps/find-lapsadextendedrights).
3. **Authorized decryptors** may decrypt ciphertext. `ADPasswordEncryptionPrincipal` binds decryption to a **single** [[security-principals|principal]] at write time (default: the device's Domain Admins [[groups|group]]); it is recorded cryptographically and cannot be changed for that stored password, so only a wrapper group can authorize multiple decryptors [Microsoft Learn: Windows LAPS architecture — password encryption](https://learn.microsoft.com/en-us/windows-server/identity/laps/laps-concepts-overview).

`Set-LapsADComputerSelfPermission` grants the device [[security-principals|SELF]] update rights needed for rotation and history, but it must never receive decryption rights. Read without decryption yields ciphertext; decryption without read yields nothing to decrypt [Microsoft Learn: Get started with Windows LAPS and AD — decryption tip](https://learn.microsoft.com/en-us/windows-server/identity/laps/laps-scenarios-windows-server-active-directory).

## How it works — processing, DSRM and tamper protection

The hourly task rotates the account and writes the backup; GPO changes can notify it sooner. **Post-authentication reset** bounds a retrieved password's usefulness: `PostAuthenticationResetDelay` (0–24 hours, default 24) then `PostAuthenticationActions` (reset; reset and sign out; reset and reboot; reset, sign out and terminate) [Microsoft Learn: Configure Policy Settings for Windows LAPS](https://learn.microsoft.com/en-us/windows-server/identity/laps/laps-management-policy-settings). Unexpected password changes are rejected with `STATUS_POLICY_CONTROLLED_ACCOUNT` / error 8654 and logged as event 10031 [Microsoft Learn: Use Windows LAPS event logs](https://learn.microsoft.com/en-us/windows-server/identity/laps/laps-management-event-log).

**DSRM backup** is distinct: for domain controllers, `msLAPS-EncryptedDSRMPassword` is stored on the DC's computer object in `OU=Domain Controllers`. It is AD-only, requires encryption, and `ADPasswordEncryptionPrincipal` is ignored because the decryptor is always that domain's Domain Admins. Capability is gated by functional level and DC OS: below a **domain** functional level of Server 2016 there is no encryption or DSRM management; at 2016+ with any pre-2019 DC, encryption works but DSRM management needs Server 2019+ DCs [Microsoft Learn: Get started with Windows LAPS and AD — DFL/DC OS matrix](https://learn.microsoft.com/en-us/windows-server/identity/laps/laps-scenarios-windows-server-active-directory). Windows LAPS is disabled in Safe Mode/DSRM [Microsoft Learn: Windows LAPS architecture](https://learn.microsoft.com/en-us/windows-server/identity/laps/laps-concepts-overview).

**Figure: Windows LAPS storage and layered authorization.**

```mermaid
flowchart LR
  P["Policy: CSP / GPO / local / legacy root"] --> D["Managed device: hourly task"]
  D --> A["Local administrator account: rotated"]
  D --> E[("AD computer object: msLAPS-* attributes")]
  D --> T[("Entra ID device object: deviceLocalCredential")]
  subgraph Layers["Authorization on the stored value"]
    W["Expiration writers"]
    R["Attribute readers: OU DACL"]
    X["Decryptor: embedded in ciphertext"]
  end
  E --> W
  E --> R
  E --> X
```

The destinations are mutually exclusive, selected by `BackupDirectory`. Each stored value is subject to three capabilities: writing expiration, reading through the directory ACL, and decrypting a value whose decryptor was fixed at write time. Domain Admins is the default for all three; the device holds only SELF [Microsoft Learn: Windows LAPS architecture](https://learn.microsoft.com/en-us/windows-server/identity/laps/laps-concepts-overview).

**Sources:** [Microsoft Learn: Windows LAPS architecture](https://learn.microsoft.com/en-us/windows-server/identity/laps/laps-concepts-overview); [Microsoft Learn: LAPS schema and rights extensions](https://learn.microsoft.com/en-us/windows-server/identity/laps/laps-technical-reference); [Microsoft Learn: Get started with Windows LAPS and Entra ID](https://learn.microsoft.com/en-us/windows-server/identity/laps/laps-scenarios-azure-active-directory).

## Common misconceptions

- **`msLAPS-Password` and `msLAPS-EncryptedPassword` are redundant copies.** They are alternative storage modes: clear-text mode and emulation use the former, encryption-enabled deployments the latter [Microsoft Learn: LAPS schema — schema table](https://learn.microsoft.com/en-us/windows-server/identity/laps/laps-technical-reference).
- **"Windows LAPS is a Group Policy CSE."** Legacy LAPS is the CSE; native LAPS runs on its own hourly task [Microsoft Learn: Windows LAPS architecture](https://learn.microsoft.com/en-us/windows-server/identity/laps/laps-concepts-overview).

## Defensive / administrative relevance

Keep the reader, reset and decryptor rings restricted (Domain Admins by default), never grant the device decrypt rights, and enable encryption so directory read access alone is insufficient. Use post-authentication reset and monitor event 10031 [Microsoft Learn: Use Windows LAPS event logs](https://learn.microsoft.com/en-us/windows-server/identity/laps/laps-management-event-log). **Version-dependent contradiction:** the policy reference treats an invalid `ADPasswordEncryptionPrincipal` as a processing failure with no backup, while the CSP reference says it falls back to Domain Admins; the policy article is authoritative for AD mode and the behavior should be validated on the target build [Microsoft Learn: Configure Policy Settings](https://learn.microsoft.com/en-us/windows-server/identity/laps/laps-management-policy-settings) [Microsoft Learn: LAPS CSP](https://learn.microsoft.com/en-us/windows/client-management/mdm/laps-csp).

## Verification and investigation

`Get-LapsADPassword` exposes `Source` (clear-text, encrypted, history, DSRM or legacy), `DecryptionStatus` (`Success`, `Unauthorized`, `NotApplicable`) and `AuthorizedDecryptor` [Microsoft Learn: Get-LapsADPassword](https://learn.microsoft.com/en-us/powershell/module/laps/get-lapsadpassword). Enumerate readers with `Find-LapsADExtendedRights`, confirm configured policy in the registry roots or GPO, and compare it with the observed stored value and event log. A domain controller's LAPS channel contains only DSRM events; client events stay on clients [Microsoft Learn: Use Windows LAPS event logs](https://learn.microsoft.com/en-us/windows-server/identity/laps/laps-management-event-log).

## Limitations — What this page does not tell you

This page does not enumerate every policy setting, event ID or Entra RBAC role (customizable; check effective assignments). It excludes third-party products, credential-theft procedures and undocumented key-management internals. It cannot tell you which policy root is configured in an environment, or whether a principal can decrypt a stored password, without observing cmdlets.

## Related concepts

- [[computers]] — the AD object carrying the LAPS attributes
- [[ad-acls]] — where the inheritable read/reset ACEs are stored
- [[gpos-and-effective-configuration]] — configured policy versus effective stored credential
- [[where-windows-configuration-exists]] — registry and GPO roots for policy
- [[groups]] — Domain Admins as default reader, resetter and decryptor
