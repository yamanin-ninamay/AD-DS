---
title: "Trust Relationships"
section: auth
slug: trust-relationships
aliases: ["AD Trust", "Trust"]
summary: "A trust is an authentication relationship recorded as a Trusted Domain Object in each participating domain, allowing principals authenticated in one domain to be authorized for resources in another."
evidence: configured
related:
  - domain-trusts
  - forest-trusts
  - trust-direction
  - sid-filtering-and-trust-hardening
  - kerberos-architecture
  - global-catalog
  - security-principals
refs:
  - title: "Trust types: Active Directory (archived)"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc775736(v=ws.10)"
    section: "Default trusts / Other trusts tables"
    date: "2011-06-06"
  - title: "How trusts work for Microsoft Entra Domain Services"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/entra/identity/domain-services/concepts-forest-trust"
    section: "Trust flows; forest trusts; referral processing; Trusted Domain Object; Net Logon"
    date: "2025-06-30"
  - title: "Key Distribution Center — Win32 apps"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthn/key-distribution-center"
    section: "AS/TGS services, krbtgt, trust keys, LSA hosting"
    date: "2018-05-31"
  - title: "TrustDirection Enum (System.DirectoryServices.ActiveDirectory)"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/dotnet/api/system.directoryservices.activedirectory.trustdirection?view=windowsdesktop-10.0"
    section: "Fields; Remarks"
    date: "2025-07-01"
  - title: "TrustType Enum (System.DirectoryServices.ActiveDirectory)"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/dotnet/api/system.directoryservices.activedirectory.trusttype?view=windowsdesktop-9.0"
    section: "Fields"
    date: "2025-07-01"
---

## Overview

A **trust** is an authentication relationship between two Windows domains or forests: it permits a principal authenticated in one boundary to be authenticated and then authorized for resources in the other. Before authenticating across a boundary, Windows checks the trust path between the domain controller (DC) holding the account and the DC holding the resource [Microsoft Learn: Trust types: Active Directory](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc775736(v=ws.10)). This is the canonical page for the *concept* of a trust: what a trust is, where it is stored, how referral processing uses it and what it does not do. The aspects are separated into [[domain-trusts]], [[forest-trusts]], [[trust-direction]] and [[sid-filtering-and-trust-hardening]].

In Active Directory Domain Services (AD DS), a trust is **configured state**: an object and a shared secret maintained by the domain, not a runtime guess. It is an *authentication* path only. A successful cross-boundary authentication does not itself grant access to a resource; authorization still uses SIDs in the token and the resource's [[dacl|DACL]] [Microsoft Learn: How trusts work for Microsoft Entra Domain Services](https://learn.microsoft.com/en-us/entra/identity/domain-services/concepts-forest-trust).

## Why this exists

Domains are separate authentication and replication boundaries, each with its own account database and KDC. Without a recorded relationship, a KDC has no basis for accepting an identity asserted by another KDC and no path along which to refer a client. A trust supplies that relationship: a shared key for inter-realm tickets, a name for the partner and a set of attributes describing direction and transitivity [Microsoft Learn: Key Distribution Center](https://learn.microsoft.com/en-us/windows/win32/secauthn/key-distribution-center).

## Technical definition and where the data lives

A trust is represented by a **Trusted Domain Object (TDO)** in the `System` container of each domain. For a domain trust, the TDO carries the partner's DNS domain name, domain SID, trust type, transitivity flag and reciprocal domain name; a forest-trust TDO additionally carries trusted namespaces (domain tree names, UPN suffixes, SPN suffixes and SID namespaces). TDOs replicate to the [[global-catalog]], so every domain knows about forest-wide trusts [Microsoft Learn: How trusts work for Microsoft Entra Domain Services](https://learn.microsoft.com/en-us/entra/identity/domain-services/concepts-forest-trust).

Each trust has a shared password stored on the TDO and on the corresponding trust account. The trusting domain's PDC emulator changes this password periodically (Microsoft's description uses a 30-day interval), retaining old and new values until the new one authenticates successfully. Kerberos derives inter-realm keys from those trust-account passwords; the KDC itself runs on every DC inside the LSA process [Microsoft Learn: Key Distribution Center](https://learn.microsoft.com/en-us/windows/win32/secauthn/key-distribution-center). Programmatic enumeration exposes these configured values through the `TrustType` and `TrustDirection` enumerations [Microsoft Learn: TrustType Enum](https://learn.microsoft.com/en-us/dotnet/api/system.directoryservices.activedirectory.trusttype?view=windowsdesktop-9.0) [Microsoft Learn: TrustDirection Enum](https://learn.microsoft.com/en-us/dotnet/api/system.directoryservices.activedirectory.trustdirection?view=windowsdesktop-10.0).

## Trust types

| Type | Transitivity | Direction | Purpose |
|---|---|---|---|
| Parent–child | Transitive | Two-way | Created automatically when a child domain joins an existing tree |
| Tree-root | Transitive | Two-way | Created automatically when a new tree is added to a forest |
| Shortcut (cross-link) | Documentation conflict — see below | One- or two-way | Optimizes a long path within a forest |
| External | Non-transitive | One- or two-way | A domain outside the forest, or an NT4 domain; no forest trust |
| Realm | Transitive or non-transitive | One- or two-way | AD domain <-> non-Windows Kerberos V5 realm |
| Forest | Transitive within both forests | One- or two-way | Connects all domains of two forests; created between forest roots only |

The automatic parent–child and tree-root trusts are a consequence of forest structure ([[forests-domains-trees]]); the other types must be created by an administrator [Microsoft Learn: Trust types: Active Directory](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc775736(v=ws.10)).

**Version-dependent / documentation conflict:** the archived trust-types table describes shortcut trusts as *transitive*, while a newer Microsoft training page (seen in search results but not opened for verification) describes them as non-transitive. Do not assert shortcut transitivity categorically; verify the live trust attributes in the target forest.

## How it works

Net Logon maintains an authenticated RPC secure channel over which the domain relationship is negotiated and SIDs for users and groups are obtained and verified. For Kerberos, the local KDC follows referrals: a direct trust produces a referral to the target domain; otherwise a transitive next hop produces an onward referral; with no path, authentication is denied. For NTLM, the resource DC checks its local account database and then passes credentials along the trust path for pass-through validation [Microsoft Learn: How trusts work for Microsoft Entra Domain Services](https://learn.microsoft.com/en-us/entra/identity/domain-services/concepts-forest-trust). The KDC, AS and TGS are entry points in one service on each DC, not separate servers [Microsoft Learn: Key Distribution Center](https://learn.microsoft.com/en-us/windows/win32/secauthn/key-distribution-center).

Direction is always described *relative to one side*: an inbound/incoming trust means another side trusts this one (this side's users reach resources there); an outbound/outgoing trust means this side trusts the other (their users reach resources here). Two-way means both [Microsoft Learn: TrustDirection Enum](https://learn.microsoft.com/en-us/dotnet/api/system.directoryservices.activedirectory.trustdirection?view=windowsdesktop-10.0).

## Diagram

**Figure: Trust path from a client domain to a resource domain.**

```mermaid
flowchart LR
    C["Client in domain A"] --> L["Local DC / KDC"]
    L --> AD["AD DS: account DB + krbtgt key"]
    L --> T["TDO in System container"]
    T --> GC["Global Catalog: trusted namespaces"]
    L -->|"referral across path"| R["DC in trusted domain / forest"]
    R --> S["Resource DC issues service ticket"]
    S --> P["Service builds token from PAC"]
    P --> D["Access check vs resource DACL"]
```

The diagram separates stored configuration (AD account data, TDO, replicated namespaces) from the runtime path (referral, service ticket, token). The resource's authorization decision is deliberately last; a trust contributes identity, not permission. Related internal pages: [[kerberos-tickets]], [[security-tokens]], [[permission-evaluation]].

**Sources:** [Microsoft Learn: How trusts work for Microsoft Entra Domain Services](https://learn.microsoft.com/en-us/entra/identity/domain-services/concepts-forest-trust); [Microsoft Learn: Key Distribution Center](https://learn.microsoft.com/en-us/windows/win32/secauthn/key-distribution-center); [Microsoft Learn: Trust types: Active Directory](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc775736(v=ws.10)).

## Relationships with other components

Trusts constrain which *authenticated identities* can arrive; [[sid-filtering-and-trust-hardening]] constrains which SIDs and namespaces survive the boundary. [[identity-resolution]] determines which account a presented name denotes before the referral starts. [[kerberos-architecture]] supplies the ticket machinery, and [[security-principals]] supplies the identity vocabulary.

## Concrete example

A user in child domain `child.example.com` requests a service ticket for a server in sibling domain `other.example.com`. Both DCs hold the automatic parent–child TDOs. The user's local KDC finds no direct match, refers through the common parent, and the resource domain's KDC issues a service ticket carrying the user's SIDs and group SIDs. The service builds a token and checks the server's [[ad-acls|DACL]]; if no ACE names those SIDs, access is denied despite a successful authentication.

## Common misconceptions

- **"A trust grants access."** It enables authentication across a boundary; resource permissions are a separate decision.
- **"Two-way means transitive."** Two-way describes two partners; transitivity extends a path to third parties. Forest trusts are transitive between the two forests but are not implicitly transitive to a third forest [Microsoft Learn: How trusts work for Microsoft Entra Domain Services](https://learn.microsoft.com/en-us/entra/identity/domain-services/concepts-forest-trust).
- **"Trust direction words describe the remote side."** They describe the side on which you are looking [Microsoft Learn: TrustDirection Enum](https://learn.microsoft.com/en-us/dotnet/api/system.directoryservices.activedirectory.trustdirection?view=windowsdesktop-10.0).

## Defensive / administrative relevance

Verify the configured TDOs, direction, transitivity and enabled name suffixes rather than assuming the defaults created during forest setup. Cross-boundary authorization depends on SID filtering at the boundary ([[sid-filtering-and-trust-hardening]]) and on the effective token at the resource ([[effective-permissions]]). Audit from [[trust-auditing]] and correlate with [[security-event-logs]]; a graph such as [[trust-collection]] models collected trust data, not live policy evaluation.

## Verification and investigation

Read trust objects with [[powershell-ad]] or [[adsi-edit]], inspect the TDO's type/direction attributes, and consult [[microsoft-diagnostic-tools]] for connectivity and DNS checks. Cross-forest name-suffix conflicts surface as KDC policy errors, not as missing trusts.

## Limitations — What this page does not tell you

This page does **not** enumerate every trust-type parameter, give step-by-step trust-creation commands, specify referral message formats, define SID-filter action classes, or enumerate the full cross-forest authentication sequence. Those belong to [[domain-trusts]], [[forest-trusts]], [[trust-direction]], [[sid-filtering-and-trust-hardening]] and [[identity-resolution]]. It does not describe claim transformation internals or version-specific enforcement defaults.

## Related concepts

- [[domain-trusts]] — domain-level trust types
- [[forest-trusts]] — cross-forest trust architecture
- [[trust-direction]] — inbound, outbound and transitivity
- [[sid-filtering-and-trust-hardening]] — boundary SID and namespace controls
- [[kerberos-architecture]] — tickets, KDC and referrals
- [[global-catalog]] — replication of trust and namespace data
- [[security-principals]] — identities carried across the boundary
