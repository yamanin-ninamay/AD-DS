---
title: "AD DS and Entra ID"
section: foundations
slug: ad-ds-and-entra-id
aliases: ["Azure AD", "Microsoft Entra ID", "Hybrid Identity", "Entra Connect"]
summary: "How the on-premises AD DS directory and the cloud Entra ID directory differ, and what Microsoft Entra Connect Sync and Cloud Sync do and do not carry between them."
evidence: configured
related:
  - ad-overview
  - directory-data-storage
  - identity-lifecycle
  - authentication-fundamentals
  - global-catalog
refs:
  - title: "Understand Microsoft Entra Connect Sync"
    author: "Microsoft Entra docs (boscoMW)"
    url: "https://learn.microsoft.com/en-us/entra/identity/hybrid/connect/how-to-connect-sync-whatis"
    section: "Sync engine and service; Cloud Sync replacing Connect Sync"
    date: "2026-11-19"
  - title: "Attributes synchronized by Microsoft Entra Connect"
    author: "Microsoft Entra docs (boscoMW)"
    url: "https://learn.microsoft.com/en-us/entra/identity/hybrid/connect/reference-connect-sync-attributes-synchronized"
    section: "Attribute lists by app; mechanical properties; writeback"
    date: "2026-11-19"
  - title: "Configure user Source of Authority (SOA) in Microsoft Entra ID"
    author: "Microsoft Entra docs (omondiatieno)"
    url: "https://learn.microsoft.com/en-us/entra/identity/hybrid/how-to-user-source-of-authority-configure"
    section: "isCloudManaged / onPremisesSyncEnabled / blockOnPremisesSync"
    date: "2026-11-02"
  - title: "Microsoft Entra Connect: Design concepts"
    author: "Microsoft Entra docs"
    url: "https://learn.microsoft.com/en-us/entra/identity/hybrid/connect/plan-connect-design-concepts"
    section: "sourceAnchor = immutableId"
    date: "n.d."
  - title: "Configure Microsoft Entra Connect for an existing tenant"
    author: "Microsoft Entra docs"
    url: "https://learn.microsoft.com/en-us/entra/identity/hybrid/connect/how-to-connect-install-existing-tenant"
    section: "Hard match and soft match; sourceAnchor / UPN / proxyAddresses"
    date: "n.d."
  - title: "[MS-ADOD]: Introduction"
    author: "Microsoft OpenSpecs"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adod/9003d65b-05eb-4ba1-a006-dd617476319d"
    section: "AD DS architecture; domain NCs; FSMO roles"
    date: "2024-10-30"
  - title: "Microsoft Entra Connect Sync: Understanding the default configuration"
    author: "Microsoft Entra docs"
    url: "https://learn.microsoft.com/en-us/entra/identity/hybrid/connect/concept-azure-ad-connect-sync-default-configuration"
    section: "sourceAnchor and accountEnabled requirements"
    date: "n.d."
  - title: "Microsoft Entra Connect Synchronization Service Manager Operations - Microsoft Entra ID | Microsoft Learn"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/entra/identity/hybrid/connect/how-to-connect-sync-service-manager-ui-operations"
    section: "Illustration source"
    date: "n.d."
---

## Overview

Active Directory Domain Services (AD DS) and Microsoft Entra ID are **separate directories** with separate stores, schemas and authority models. AD DS is the on-premises domain directory, accessed through LDAP and replicated between domain controllers (DCs) ([[ad-overview]]). Entra ID is Microsoft's cloud identity service — formerly Azure AD, a name still seen in older documentation. Sync links them as a selected attribute flow, not a replica of AD DS in the cloud. [Microsoft Learn: Understand Microsoft Entra Connect Sync](https://learn.microsoft.com/en-us/entra/identity/hybrid/connect/how-to-connect-sync-whatis)

## Why this exists

Organizations using both on-premises domains and cloud services need one identity to mean the same thing in both. Sync projects chosen objects and attributes into the cloud directory and maintains a correlation between the copies. It does not make the directories architecturally equivalent — assuming equivalence is the root of many errors about where a fact lives.

## Technical definition: two distinct directories

| Dimension | On-premises AD DS | Microsoft Entra ID |
|---|---|---|
| Service model | Directory service running on DCs | Cloud identity service |
| Data store | `NTDS.dit` ESE database on each DC (see [[directory-data-storage]]) | Service-managed cloud directory store |
| Access protocol | LDAP v3, plus replication RPC between DCs | Graph/HTTP-based management interfaces |
| Structure | Forest, domains, trees, OUs, sites | Tenant with cloud users, groups and devices |
| Schema | Forest-wide `classSchema`/`attributeSchema` objects (see [[ad-schema]]) | Separate service-defined directory schema |
| Replicated partitions | Schema, configuration, domain and application partitions; GC partial replicas (see [[directory-partitions]] and [[global-catalog]]) | Not AD naming contexts |
| Single-master roles | Five FSMO roles (see [[fsmo-roles]]) | No AD FSMO role model |
| Policy | GPO configuration in GPC plus GPT in SYSVOL | Separate cloud policy/configuration surfaces |
| Authentication | Kerberos/NTLM against DCs and trusts | Cloud authentication against the tenant |

Entra ID does **not** host AD DS domain naming contexts, forest schema or configuration partitions, SYSVOL, AD Group Policy processing, Kerberos domain trust topology, FSMO roles, KCC replication topology or `NTDS.dit`. These are AD DS-specific constructs. [Microsoft Learn: [MS-ADOD] Introduction](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adod/9003d65b-05eb-4ba1-a006-dd617476319d)

## Architecture / where the information resides

In a hybrid deployment, identity data exists on both sides: on-premises objects stay in the domain partition on DCs; synced cloud objects hold a mirrored subset of properties in the tenant. The sync engine runs on-premises (Connect Sync) or through a provisioning agent (Cloud Sync), with a service side in Entra ID. Microsoft states Cloud Sync is replacing Connect Sync, which will be retired after full functional parity; **no fixed date** is given, so the transition is time-dependent. [Microsoft Learn: Understand Microsoft Entra Connect Sync](https://learn.microsoft.com/en-us/entra/identity/hybrid/connect/how-to-connect-sync-whatis)

## Relevant components

- **Scope filtering**: domains, OUs, objects and attributes can be filtered; deselecting attributes can break Microsoft 365 features. The default configuration synchronizes the set required for a full global address list and related workloads. [Microsoft Learn: Attributes synchronized by Microsoft Entra Connect](https://learn.microsoft.com/en-us/entra/identity/hybrid/connect/reference-connect-sync-attributes-synchronized)
- **Correlation attributes**: `sourceAnchor` (also called `immutableId`), by default derived from `ms-DS-ConsistencyGUID` or `objectGUID`; it cannot change during the object's lifetime. `objectSID` and `pwdLastSet` are "mechanical" attributes used to maintain the relation and token invalidation. [Microsoft Learn: Connect design concepts](https://learn.microsoft.com/en-us/entra/identity/hybrid/connect/plan-connect-design-concepts) [Microsoft Learn: Attributes synchronized by Microsoft Entra Connect](https://learn.microsoft.com/en-us/entra/identity/hybrid/connect/reference-connect-sync-attributes-synchronized)
- **Identity lifecycle**: provisioning and deprovisioning in both directories belong to [[identity-lifecycle]]; authentication protocol details belong to [[authentication-fundamentals]].

## How it works

New incoming cloud objects are matched to on-premises objects by a **hard match** on `sourceAnchor`, or by a **soft match** on `userPrincipalName` or primary SMTP `proxyAddresses`. [Microsoft Learn: Configure Microsoft Entra Connect for an existing tenant](https://learn.microsoft.com/en-us/entra/identity/hybrid/connect/how-to-connect-install-existing-tenant) The default configuration has requirements around `sourceAnchor` and `accountEnabled` that must be satisfied for an object to be synchronized. [Microsoft Learn: Understanding the default configuration](https://learn.microsoft.com/en-us/entra/identity/hybrid/connect/concept-azure-ad-connect-sync-default-configuration)

After first sync, **source of authority (SoA)** for a synced object is normally on-premises AD DS: the cloud object is read-only except for licensing unless writeback or SoA transfer is configured. SoA is observable through Graph: synced objects have `isCloudManaged=false`, `onPremisesSyncEnabled=true`; cloud-managed ones have `isCloudManaged=true`, `onPremisesSyncEnabled=null`, with `blockOnPremisesSync` set on the connector-space object when authority is cloud-side. [Microsoft Learn: Configure user Source of Authority](https://learn.microsoft.com/en-us/entra/identity/hybrid/how-to-user-source-of-authority-configure) SoA transfer is explicit and per-object with version prerequisites; "synced therefore on-premises SoA" is a **default, not an invariant**.

Synchronized user attributes include `cn`, `displayName`, `userPrincipalName`, `sAMAccountName`, `objectSID`, `pwdLastSet`, `sourceAnchor` and `usageLocation`, plus sets used by Exchange, SharePoint, Teams, Intune and third-party applications. Synchronized device attributes include `objectGUID`, `objectSID`, `userCertificate`, `operatingSystem` and `deviceTrustType`. Writeback can return certain attributes **to** AD DS in Exchange hybrid, device writeback and password writeback scenarios. [Microsoft Learn: Attributes synchronized by Microsoft Entra Connect](https://learn.microsoft.com/en-us/entra/identity/hybrid/connect/reference-connect-sync-attributes-synchronized) The authoritative attribute list is the documented one for the deployed sync product and feature set, not a memorized short list.

## Concrete example

A user is created in an on-premises domain. Connect Sync projects the user into the tenant using `sourceAnchor` as the immutable correlation key, and flows a selected set of attributes. An administrator edits `displayName` in the cloud; the edit is rejected or overwritten because the SoA is on-premises. The same administrator edits the attribute on the DC, and the next sync cycle carries it to Entra ID. The cloud object is a **projection**, not a second writable replica.

## Common misconceptions

- Entra ID sync is **not** AD replication: it uses different protocols, a different schema, and a selected attribute set.
- Entra ID is **not** "AD in the cloud": there are no domain NCs, FSMO roles, KCC topology or SYSVOL in the tenant.
- Not every AD attribute flows to Entra ID, and local SAM databases, registry policy and LSASS credential material (see [[windows-security-architecture]]) do not flow at all.
- Writeback does **not** mean the cloud is authoritative for all objects; it is selective and scenario-specific.

## Defensive / administrative relevance

Determining "which directory owns this identity" is an authoritative question, not a naming question. Attribute deselection and SoA transfer both change what the cloud can assert about a principal, so both are audit-worthy configuration changes. Because sync is periodic, a cloud value can lag an on-premises change; observe both sides before concluding that a value is inconsistent.

## Verification and investigation

On-premises, read `sourceAnchor`/`ms-DS-ConsistencyGUID`, `objectSID` and the attributes selected for sync from the DC (see [[powershell-ad]]). In the tenant, inspect `isCloudManaged`, `onPremisesSyncEnabled` and `blockOnPremisesSync` on the corresponding object, and verify which attributes are actually present. These are **configured** and **observed** states on two independent systems; a single query on one side cannot establish the whole hybrid picture.

## Tooling

[[powershell-ad]] and LDAP views for the on-premises object; Entra/Graph tooling for the cloud object. Any identity correlation requires comparing both.

## Limitations — What this page does not tell you

This page gives no Connect/Cloud Sync installation procedures, password hash synchronization or pass-through authentication mechanics, conditional access, Graph API syntax or attack techniques. It does not enumerate the full synchronized attribute set — that list is product- and feature-dependent. Cloud Sync retirement timing and SoA prerequisites are version-dependent.

## Illustrations

![Microsoft Entra Connect Synchronization Service Manager Operations tab showing sync run history](assets/img/entra-connect-operations.png)

**Image source:** [Microsoft Entra Connect Synchronization Service Manager Operations - Microsoft Entra ID | Microsoft Learn](https://learn.microsoft.com/en-us/entra/identity/hybrid/connect/how-to-connect-sync-service-manager-ui-operations) — Microsoft. Microsoft Learn documentation image; CC BY 4.0 with attribution to source page.

## Related concepts

- [[ad-overview]]
- [[directory-data-storage]]
- [[identity-lifecycle]]
- [[authentication-fundamentals]]
- [[global-catalog]]

## References

- Microsoft Entra docs (boscoMW), *Understand Microsoft Entra Connect Sync*, "Sync engine and service; Cloud Sync replacing Connect Sync", 2026-11-19.
- Microsoft Entra docs (boscoMW), *Attributes synchronized by Microsoft Entra Connect*, "Attribute lists; mechanical properties; writeback", 2026-11-19.
- Microsoft Entra docs (omondiatieno), *Configure user Source of Authority (SOA) in Microsoft Entra ID*, "isCloudManaged / onPremisesSyncEnabled / blockOnPremisesSync", 2026-11-02.
- Microsoft Entra docs, *Microsoft Entra Connect: Design concepts*, "sourceAnchor = immutableId", n.d.
- Microsoft Entra docs, *Configure Microsoft Entra Connect for an existing tenant*, "Hard match and soft match", n.d.
- Microsoft OpenSpecs, *[MS-ADOD]: Introduction*, "AD DS architecture; domain NCs; FSMO roles", 2024-10-30.
- Microsoft Entra docs, *Microsoft Entra Connect Sync: Understanding the default configuration*, "sourceAnchor and accountEnabled requirements", n.d.
