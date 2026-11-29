---
title: "ADSI Edit"
section: tools
slug: adsi-edit
aliases: ["adsiedit.msc", "ADSI Edit snap-in"]
summary: "ADSI Edit is the canonical low-level editor for raw Active Directory attributes and security descriptors; it shows stored values on one replica, not evaluated access or effective policy."
evidence: source
related:
  - security-descriptors
  - ad-acls
  - dacl
  - sacl
  - ace
  - ad-delegation
  - effective-permissions
  - aduc
  - admin-sdholder-and-protected-objects
refs:
  - title: "Active Directory Service Interfaces"
    author: "GrantMeStrength (Microsoft Learn)"
    url: "https://learn.microsoft.com/en-us/windows/win32/adsi/active-directory-service-interfaces-adsi"
    section: "Purpose; Where applicable; Run-time requirements"
    date: "2018-05-31"
  - title: "Security Descriptor Definition Language"
    author: "GrantMeStrength (Microsoft Learn)"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/security-descriptor-definition-language"
    section: "Overview; ACE strings; conditional ACEs"
    date: "2025-07-08"
  - title: "How Security Descriptors are Set on New Directory Objects"
    author: "GrantMeStrength (Microsoft Learn)"
    url: "https://learn.microsoft.com/en-us/windows/win32/ad/how-security-descriptors-are-set-on-new-directory-objects"
    section: "DACL, SACL and owner construction rules"
    date: "2018-05-31"
  - title: "Access is denied error when you try to create NTDS Settings object"
    author: "Microsoft Learn Support"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/access-denied-create-ntds-settings-object"
    section: "Resolution; ADSI Edit Security and Effective Access steps"
    date: "2026-02-12"
  - title: "Change display names of AD users"
    author: "Microsoft Learn Support"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/change-display-names-ad-users"
    section: "Warning on incorrect attribute modification; ADSIEdit instructions"
    date: "2026-02-12"
---

## Overview

ADSI Edit (`adsiedit.msc`) is the low-level MMC snap-in for viewing and changing Active Directory objects at the attribute level. On this site it is the **canonical page for raw security descriptors and attribute editing**: when an audit needs the literal `nTSecurityDescriptor` value, a specific extended-right GUID, or an attribute the form-based consoles do not expose, this is the tool layer meant. Active Directory Service Interfaces (ADSI) is the underlying set of COM interfaces for directory services; Microsoft notes that ADSI clients can run on Windows while Active Directory itself runs on domain controllers [Microsoft Learn: Active Directory Service Interfaces](https://learn.microsoft.com/en-us/windows/win32/adsi/active-directory-service-interfaces-adsi).

## Tool profile

| Aspect | ADSI Edit |
|---|---|
| What it does | Browses naming contexts by distinguished name and edits individual attributes, including security descriptors |
| Subsystem | AD DS directory service reached through ADSI/LDAP from an MMC snap-in |
| Data accessed | Stored attributes on objects in a chosen naming context on a chosen domain controller; rootDSE and partition roots |
| Displays | Raw attribute values, owner/primary group, explicit and inherited ACEs, DACL, SACL, control flags; an Effective Access calculator |
| Does not display | Live access tokens, policy results (RSoP), SYSVOL files, event logs, replication state across DCs, inferred graph relationships |
| Output character | Primarily **raw configured** source data; tree visibility is **filtered** by connection and rights; Effective Access is **calculated** |
| Principal limitation | One naming context/DC per connection; editing raw attributes can cause serious damage |

## Where the data lives and what the tool connects to

The connection dialog selects a naming context (domain, Configuration, Schema, an application partition) or a custom LDAP path, and effectively binds to a domain controller. The object's attributes are the stored values in that directory replica; the distinguished name identifies the object within the partition. ADSI Edit does not read `ntds.dit` as a file and does not fan a query out to every DC. Microsoft's troubleshooting guidance demonstrates connecting to *Default naming context*, opening a domain object's Properties, and using the Security tab's Advanced dialog [Microsoft Learn Support: NTDS Settings access denied](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/access-denied-create-ntds-settings-object).

## What a security descriptor contains

For AD objects the descriptor is stored in the `nTSecurityDescriptor` attribute. It carries the owner SID, primary group SID, a DACL (who may perform which operations), a SACL (which attempts are audited) and control bits such as DACL protection. SDDL is the documented string notation used to describe a security descriptor as text, with separate string elements for its components [Microsoft Learn: Security Descriptor Definition Language](https://learn.microsoft.com/en-us/windows/win32/secauthz/security-descriptor-definition-language). When a descriptor is exported as text by another tool — for example `Get-Acl` rendered with `Format-List`, which exposes an `Audit` field and an `Sddl` field — the string is a portable representation of the same underlying structure, not a new security decision.

Two semantics are easy to get wrong. A **NULL DACL** grants everyone full access; a **DACL with zero ACEs** denies everyone. ACE order matters because evaluation stops once all requested rights are allowed or any requested right is denied. New objects receive descriptors by a documented precedence: an explicitly supplied descriptor (with inheritable ACEs merged from the parent unless the DACL is protected), the `classSchema` default descriptor, the creator token's default DACL, or no DACL; the SACL has a parallel construction path and the owner defaults to the creator token's owner SID [Microsoft Learn: How Security Descriptors are Set on New Directory Objects](https://learn.microsoft.com/en-us/windows/win32/ad/how-security-descriptors-are-set-on-new-directory-objects). An inherited ACE that ADSI Edit displays is therefore stored on this object as a result of creation-time inheritance, not recomputed on every read.

**Figure: What ADSI Edit exposes for one AD object.**
```mermaid
flowchart TD
    A["ADSI Edit snap-in"] --> B["Connection: naming context + DC"]
    B --> C["Object identified by DN"]
    C --> D["Stored attributes"]
    C --> E["nTSecurityDescriptor"]
    E --> F["Owner / primary group"]
    E --> G["DACL: ACEs + flags"]
    E --> H["SACL: audit ACEs"]
    G --> I["Effective Access: calculated for one principal"]
    F --> J["AdminSDHolder / SDProp resets protected objects"]
```
The diagram separates what is stored from what is calculated. The connection node fixes the replica; the object node fixes the scope. Owner, DACL and SACL are descriptor components. Only the Effective Access node is a computation, and it is a per-principal, per-object result — not a live token and not the outcome of a GPO. The AdminSDHolder path explains why an ACE observed on a protected principal can be replaced later by SDProp [Microsoft Learn: Appendix C — Protected Accounts and Groups](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/appendix-c--protected-accounts-and-groups-in-active-directory).

**Sources:** [Microsoft Learn: Security Descriptor Definition Language](https://learn.microsoft.com/en-us/windows/win32/secauthz/security-descriptor-definition-language); [Microsoft Learn: How Security Descriptors are Set on New Directory Objects](https://learn.microsoft.com/en-us/windows/win32/ad/how-security-descriptors-are-set-on-new-directory-objects); [Microsoft Learn: Appendix C — Protected Accounts and Groups](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/appendix-c--protected-accounts-and-groups-in-active-directory).

## What ADSI Edit does not display

- It does not display an access token: no current group list, enabled privilege state, claims or logon SID.
- It does not display effective Group Policy configuration, link precedence or MDM state; those belong to [[gpmc]] and [[gp-results-tool]].
- It does not display event history or prove that an auditable action generated an event. A SACL is only one link in the event-generation chain; the matching audit subcategory and log retention also matter.
- It does not display consistency between replicas. A value shown is the value on the DC selected in the connection.
- Its attribute lists are filtered by the connection and by the caller's rights; a hidden attribute is not necessarily absent from the schema or from another partition.

## Verification and defensive relevance

Microsoft's DC-promotion troubleshooting demonstrates the intended audit pattern: use ADSI Edit to inspect a domain partition's Security -> Advanced -> Effective Access for the account performing a failing operation, then add the missing control-access right if needed [Microsoft Learn Support: NTDS Settings access denied](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/access-denied-create-ntds-settings-object). That sequence combines **configured** evidence (the ACEs) with a **calculated** view (Effective Access) for one identity. For a defensible record, note the DC, DN, descriptor control flags and whether the ACE is explicit or inherited; corroborate with `dsacls` or `Get-Acl` when comparing multiple objects.

## Common misconceptions

- "I can see the ACE, so the user has access" confuses explicit configuration with [[effective-permissions]] after evaluation, group membership and ownership.
- "The attribute editor shows everything" overstates the tool: it shows attributes exposed by the connected directory schema and permitted to the caller, not raw database pages.
- "SACL means auditing is happening" conflates object auditing configuration with the LSA audit policy and event channel prerequisites described in [[windows-auditing]].

## Limitations — What this page does not tell you

This page does not specify the exact Effective Access calculation algorithm; Microsoft documents the procedure, not a full formula. It does not replace [[permission-evaluation]] or [[ad-delegation]] as the conceptual home for ACE semantics, nor [[admin-sdholder-and-protected-objects]] for SDProp timing. It does not describe LDP, offline `ntds.dit` inspection or scripted ADSI programming in depth. Most importantly, raw editing is hazardous: Microsoft warns that incorrect changes to attributes through ADSI Edit or other LDAP v3 clients can cause serious problems that may require reinstallation [Microsoft Learn Support: Change display names of AD users](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/change-display-names-ad-users). Menu labels and editor behavior vary by Windows version; verify before relying on a specific dialog path.

## Related concepts

- [[security-descriptors]] — canonical descriptor anatomy and SDDL concept
- [[dacl]], [[sacl]] and [[ace]] — components visible in the Security editor
- [[ad-acls]] — where directory descriptors reside
- [[ad-delegation]] and [[effective-permissions]] — configuration versus calculated access
- [[aduc]] — form-based editor whose hidden attributes ADSI Edit can expose
