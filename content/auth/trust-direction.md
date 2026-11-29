---
title: "Trust Direction"
section: auth
slug: trust-direction
aliases: ["One-way Trust", "Two-way Trust", "Transitive Trust"]
summary: "Trust direction is always interpreted relative to one side: an inbound trust means this side is trusted, an outbound trust means this side trusts the other; transitivity is a separate property."
evidence: configured
related:
  - trust-relationships
  - domain-trusts
  - forest-trusts
  - forests-domains-trees
  - kerberos-architecture
refs:
  - title: "TrustDirection Enum (System.DirectoryServices.ActiveDirectory)"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/dotnet/api/system.directoryservices.activedirectory.trustdirection?view=windowsdesktop-10.0"
    section: "Fields; Remarks"
    date: "2025-07-01"
  - title: "Appendix: New Trust Wizard Pages — Domain and Forest Trusts (archived)"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-r2-and-2008/cc794933(v=ws.10)"
    section: "Direction of Trust; Sides of Trust"
    date: "2012-07-02"
  - title: "Trust types: Active Directory (archived)"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc775736(v=ws.10)"
    section: "Default trusts / Other trusts tables"
    date: "2011-06-06"
  - title: "How trusts work for Microsoft Entra Domain Services"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/entra/identity/domain-services/concepts-forest-trust"
    section: "Kerberos V5 referral processing; NTLM referral processing; forest trusts"
    date: "2025-06-30"
---

## Overview

Trust direction answers a narrow question: *from the viewpoint of this side, whose users can reach whose resources?* It is one configured attribute among several on the trust object; it is not the same as trust type or transitivity. The canonical storage and referral model are on [[trust-relationships]]; this page covers only directional semantics.

## Technical definition

The `TrustDirection` enumeration exposes four values: `Inbound`, `Outbound`, `Bidirectional` and `Disabled`. Microsoft's remarks define them relative to a single side: an **inbound** trust means the other side trusts this one; an **outbound** trust means this side trusts the other; bidirectional means both [Microsoft Learn: TrustDirection Enum](https://learn.microsoft.com/en-us/dotnet/api/system.directoryservices.activedirectory.trustdirection?view=windowsdesktop-10.0). In the New Trust Wizard, "one-way incoming" means local users access the other domain's resources, while "one-way outgoing" means remote users access local resources [Microsoft Learn: Appendix: New Trust Wizard Pages](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-r2-and-2008/cc794933(v=ws.10)).

Equivalently: with an outbound trust from A to B, users in B can authenticate to resources in A; with an inbound trust from A's perspective, users in A can authenticate to resources in B. The words therefore flip when you change which side you are describing.

**Figure: One trust observed from two sides.**

```mermaid
flowchart LR
    A["Domain A"] -->|"outbound from A"| B["Domain B"]
    B -->|"inbound as seen from A"| A
    B --> C["Domain C via transitive path"]
    A --> D["Local resource in A"]
    B --> E["Local resource in B"]
    F["Success still requires a matching DACL"] --> D
    F --> E
```

The two labeled arrows describe the *same* one-way relationship; transitivity would be a separate edge extending the path to C. Authentication reaching a resource does not create access. Related internal pages: [[domain-trusts]], [[forest-trusts]], [[permission-evaluation]].

**Sources:** [Microsoft Learn: TrustDirection Enum](https://learn.microsoft.com/en-us/dotnet/api/system.directoryservices.activedirectory.trustdirection?view=windowsdesktop-10.0); [Microsoft Learn: Appendix: New Trust Wizard Pages](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-r2-and-2008/cc794933(v=ws.10)); [Microsoft Learn: How trusts work for Microsoft Entra Domain Services](https://learn.microsoft.com/en-us/entra/identity/domain-services/concepts-forest-trust).

## Direction versus transitivity

**Two-way** describes both directions between two partners; **transitive** describes whether the relationship extends along a path to other domains. These are independent properties. The automatic parent–child and tree-root trusts within a forest are two-way and transitive, so a user in any domain can be authenticated by any other domain in the forest [Microsoft Learn: Trust types: Active Directory](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc775736(v=ws.10)). A forest trust is transitive across both forests but is not implicitly transitive to a third forest, even when both forests trust that third forest — direction and transitivity do not create a triangle automatically [Microsoft Learn: How trusts work for Microsoft Entra Domain Services](https://learn.microsoft.com/en-us/entra/identity/domain-services/concepts-forest-trust).

External trusts are non-transitive and may be one-way or two-way; realm trusts may be either transitive or non-transitive, also one- or two-way. Shortcut trust transitivity has conflicting documentation, so verify live attributes rather than relying on the archived table (see [[domain-trusts]]).

## How direction affects processing

For Kerberos, the direction of the trust determines whether a KDC will create a referral toward the target realm. A direct trust produces a referral to the target; a transitive path produces an onward referral; no path means denial [Microsoft Learn: How trusts work for Microsoft Entra Domain Services](https://learn.microsoft.com/en-us/entra/identity/domain-services/concepts-forest-trust). For NTLM, the resource DC performs pass-through validation along the trust path, so the practical direction is the one that lets the resource domain reach an account domain. Direction therefore constrains *authentication*; [[sid-filtering-and-trust-hardening]] constrains what authorization data survives once it arrives.

## Misconceptions

- **"Inbound means users leave this domain."** It does — but only because *another* side trusts this one. Outbound means remote users arrive here.
- **"Direction is symmetric by default."** Only two-way trusts are; created external and forest trusts can be one-way.
- **"A transitive trust is a two-way trust."** Not necessarily; transitivity can extend a one-way path, and a two-way trust can be non-transitive.

## Version-dependent behavior

Wizard wording and the enumeration fields come from different generations of Microsoft documentation (archived WS2008 wizard pages versus current .NET API docs). Entra Domain Services supports only forest trusts with direction-specific limits; that is a product constraint, not a general AD DS rule. Verify the direction field on the TDO in the target environment.

## Defensive and verification relevance

Read the direction attribute with [[powershell-ad]] or [[adsi-edit]] and review it in [[trust-auditing]]. An unexpected inbound trust changes which accounts can *attempt* authentication against local resources; the effective outcome still depends on the token and [[effective-permissions]]. A collected graph edge from [[trust-collection]] is a model of that configuration, not a live check.

## Limitations — What this page does not tell you

This page does **not** cover TDO storage internals, trust creation, namespace routing, SID filtering, the full referral sequence or the shortcut-transitivity conflict. Those are on [[trust-relationships]], [[domain-trusts]], [[forest-trusts]] and [[sid-filtering-and-trust-hardening]]. It does not enumerate every wizard page.

## Related concepts

- [[trust-relationships]] — canonical trust concept
- [[domain-trusts]] — domain trust types
- [[forest-trusts]] — forest trust behavior
- [[forests-domains-trees]] — automatic two-way transitive trusts
- [[kerberos-architecture]] — referrals and realm relationships
