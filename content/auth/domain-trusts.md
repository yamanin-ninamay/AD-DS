---
title: "Domain Trusts"
section: auth
slug: domain-trusts
aliases: ["Domain Trust"]
summary: "Domain trusts connect authentication boundaries below the forest level — automatic parent–child and tree-root trusts, plus administrator-created shortcut, external and realm trusts."
evidence: configured
related:
  - trust-relationships
  - trust-direction
  - forest-trusts
  - forests-domains-trees
  - kerberos-architecture
  - sid-filtering-and-trust-hardening
refs:
  - title: "Trust types: Active Directory (archived)"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc775736(v=ws.10)"
    section: "Default trusts / Other trusts tables"
    date: "2011-06-06"
  - title: "TrustType Enum (System.DirectoryServices.ActiveDirectory)"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/dotnet/api/system.directoryservices.activedirectory.trusttype?view=windowsdesktop-9.0"
    section: "Fields"
    date: "2025-07-01"
  - title: "How trusts work for Microsoft Entra Domain Services"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/entra/identity/domain-services/concepts-forest-trust"
    section: "Trust flows; Kerberos V5 referral processing; NTLM referral processing"
    date: "2025-06-30"
  - title: "Key Distribution Center — Win32 apps"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthn/key-distribution-center"
    section: "Trust keys and inter-realm keys"
    date: "2018-05-31"
---

## Overview

This page covers the trust types that operate at **domain** scope. The general trust concept, its TDO storage and referral machinery are defined once on [[trust-relationships]]; cross-forest trusts are covered on [[forest-trusts]], and direction semantics on [[trust-direction]]. Domain trusts differ from forest trusts in how they are created and in how far their transitivity reaches.

## Where the data lives

Every domain trust is represented by a Trusted Domain Object (TDO) in the `System` container of each participating domain, holding the partner's DNS name, domain SID, trust type and transitivity flag. A shared password on the TDO and its trust account derives the inter-realm keys used by the KDC for referral tickets; the trusting domain's PDC emulator rotates it periodically [Microsoft Learn: Key Distribution Center](https://learn.microsoft.com/en-us/windows/win32/secauthn/key-distribution-center). Programmatic values map to the `TreeRoot`, `ParentChild`, `CrossLink`, `External`, `Forest`, `Kerberos` and `Unknown` fields of the trust-type enumeration [Microsoft Learn: TrustType Enum](https://learn.microsoft.com/en-us/dotnet/api/system.directoryservices.activedirectory.trusttype?view=windowsdesktop-9.0).

## The domain-level trust types

| Type | Created | Transitivity | Direction | Scope |
|---|---|---|---|---|
| Parent–child | Automatically, with a child domain | Transitive | Two-way | Within one tree / forest |
| Tree-root | Automatically, with a new tree | Transitive | Two-way | Within one forest |
| Shortcut (cross-link) | Administrator | See version note | One- or two-way | Within one forest, to shorten a path |
| External | Administrator | Non-transitive | One- or two-way | To a domain outside the forest, or an NT4 domain |
| Realm | Administrator | Transitive or non-transitive | One- or two-way | AD domain <-> non-Windows Kerberos V5 realm |

The first two rows are consequences of [[forests-domains-trees]]: adding a child domain or a new tree establishes the trust without an administrator creating it. The remaining rows are explicit configuration [Microsoft Learn: Trust types: Active Directory](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc775736(v=ws.10)).

**Version-dependent / documentation conflict:** the archived trust-types table describes shortcut trusts as transitive; a newer Microsoft training page describes them as non-transitive. Because the sources disagree, verify the actual trust attributes in the target forest instead of asserting a categorical rule.

## How it works

For Kerberos, a domain trust is used as a referral edge. The local KDC checks for a direct trust to the target realm; if none exists but a transitive path does, it refers the client to the next domain in the path; with no path it denies the request. For NTLM, the resource DC validates credentials itself and then passes them along the trust path for pass-through authentication [Microsoft Learn: How trusts work for Microsoft Entra Domain Services](https://learn.microsoft.com/en-us/entra/identity/domain-services/concepts-forest-trust). Net Logon carries this negotiation over an authenticated RPC secure channel.

An external trust is deliberately **non-transitive**: it reaches only the two named domains, even when each belongs to a larger forest. A realm trust relies on an inter-realm key rather than the Windows PAC/Net Logon semantics in the purely non-Windows case [Microsoft Learn: Key Distribution Center](https://learn.microsoft.com/en-us/windows/win32/secauthn/key-distribution-center). The direction of any of these types is interpreted relative to one side, as explained on [[trust-direction]].

## Relationships and boundary controls

A domain trust carries authenticated identities; it does not change resource permissions. SIDs arriving over external and domain trusts are subject to the trust-boundary behavior described on [[sid-filtering-and-trust-hardening]], which is especially relevant when [[sid-history]] is used after a migration. Name-based routing across forests is a separate, forest-trust mechanism [[forest-trusts]].

## Misconceptions

- **"All domain trusts are automatic."** Only parent–child and tree-root trusts are; shortcut, external and realm trusts require creation by an administrator.
- **"An external trust inherits the forests' relationship."** It does not: external trusts are non-transitive and do not provide forest-style SPN routing.
- **"Trust type and trust direction are the same field."** They are distinct configured attributes; type describes what the relationship is, direction describes who trusts whom from a given side [Microsoft Learn: TrustType Enum](https://learn.microsoft.com/en-us/dotnet/api/system.directoryservices.activedirectory.trusttype?view=windowsdesktop-9.0).

## Defensive and verification relevance

Inspect trust type, transitivity and direction as configured TDO state with [[powershell-ad]] or [[adsi-edit]], and review them through [[trust-auditing]]. Verify DNS name resolution for external partners with [[microsoft-diagnostic-tools]]; a referral failure is not proof that the trust object is absent. Do not infer effective access from the existence of a domain trust — check the target's [[effective-permissions]].

## Limitations — What this page does not tell you

This page does **not** describe forest trusts, the full TDO attribute set, trust-creation procedures, the complete cross-forest referral sequence or SID-filter action classes. It does not resolve the shortcut-transitivity documentation conflict; verify live state. See [[trust-relationships]] for the canonical mechanism, [[forest-trusts]] for forests and [[sid-filtering-and-trust-hardening]] for boundary hardening.

## Related concepts

- [[trust-relationships]] — canonical trust concept and storage
- [[trust-direction]] — inbound/outbound and transitivity
- [[forest-trusts]] — forest-level relationships
- [[forests-domains-trees]] — why automatic trusts exist
- [[kerberos-architecture]] — referrals and inter-realm tickets
