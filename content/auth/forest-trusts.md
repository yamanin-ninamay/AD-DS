---
title: "Forest Trusts"
section: auth
slug: forest-trusts
aliases: ["Forest Trust"]
summary: "A forest trust joins two Active Directory forests root-to-root, carrying replicated namespace metadata that lets KDCs route authentication to the correct domain in the partner forest."
evidence: configured
related:
  - trust-relationships
  - domain-trusts
  - trust-direction
  - sid-filtering-and-trust-hardening
  - global-catalog
  - identity-resolution
refs:
  - title: "How trusts work for Microsoft Entra Domain Services"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/entra/identity/domain-services/concepts-forest-trust"
    section: "Forest trusts; TDO contents; Kerberos-based processing of authentication requests over forest trusts (steps 1–10)"
    date: "2025-06-30"
  - title: "Trust types: Active Directory (archived)"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc775736(v=ws.10)"
    section: "Default trusts / Other trusts tables"
    date: "2011-06-06"
  - title: "Enable or Disable an Existing Name Suffix from Routing (archived)"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-R2-and-2008/cc731648(v=ws.11)"
    section: "Overview; Additional considerations"
    date: "2013-02-22"
  - title: "Netdom trust"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/netdom-trust"
    section: "Parameters (namesuffixes, selectiveauth, enablesidhistory)"
    date: "2025-06-09"
---

## Overview

A **forest trust** is an explicitly created relationship between the root domains of two Active Directory Domain Services (AD DS) forests that makes the domains of both forests mutually reachable for authentication. Its distinguishing feature is not merely the link itself but the namespace metadata replicated with it, which lets a KDC decide *which* domain in the partner forest owns a name. General trust storage and referral mechanics live on [[trust-relationships]]; this page covers only the forest-specific aspects.

## Architecture / where the data lives

A forest trust is stored as a TDO in the `System` container. In addition to the usual DNS name and trust attributes, a forest-trust TDO carries trusted namespaces: domain tree names, UPN suffixes, SPN suffixes and SID namespaces. Net Logon maintains the forest trust information (`FTInfo`) record, and the TDO replicates to the [[global-catalog]] so every domain in the forest can route requests toward the partner forest [Microsoft Learn: How trusts work for Microsoft Entra Domain Services](https://learn.microsoft.com/en-us/entra/identity/domain-services/concepts-forest-trust).

Creation is an administrative act between forest roots; it is not implied by [[domain-trusts]]. Microsoft's documented prerequisites include Domain Admins in the forest root or Enterprise Admins, and compatible DNS — a shared DNS root, conditional forwarders or secondary zones [Microsoft Learn: How trusts work for Microsoft Entra Domain Services](https://learn.microsoft.com/en-us/entra/identity/domain-services/concepts-forest-trust). Trusts may be one-way or two-way and may use complete or selective authentication; selective authentication is a trust-level switch ([Netdom trust](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/netdom-trust)).

## How it works

When a forest trust is created, each forest collects the partner's trusted namespaces into the TDO. Before a cross-forest SPN can be resolved, a local DC searches its own domain database, then the GC, then uses the TDO's suffix list as a **routing hint** and issues a referral along the trust path. The client follows referrals until a DC in the resource's domain issues the service ticket [Microsoft Learn: How trusts work for Microsoft Entra Domain Services](https://learn.microsoft.com/en-us/entra/identity/domain-services/concepts-forest-trust). The resulting authorization data is still filtered at the boundary, as described on [[sid-filtering-and-trust-hardening]].

**Figure: Cross-forest referral using replicated namespace data.**

```mermaid
flowchart TD
    C["Client in forest A"] --> L["Local DC searches domain DB"]
    L --> G["GC searches forest-wide data"]
    G --> T["Forest-trust TDO / FTInfo suffixes"]
    T -->|"referral on suffix match"| R["Partner forest root DC"]
    R --> D["Resource domain DC in forest B"]
    D --> S["Service ticket with PAC"]
    S --> K["Token built at resource"]
```

The figure shows that the suffix list is a *routing* input, not an authorization decision. The final token still depends on the resource's own configuration. Related internal pages: [[kerberos-tickets]], [[identity-resolution]], [[security-tokens]].

**Sources:** [Microsoft Learn: How trusts work for Microsoft Entra Domain Services](https://learn.microsoft.com/en-us/entra/identity/domain-services/concepts-forest-trust); [Microsoft Learn: Netdom trust](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/netdom-trust).

## Name-suffix routing

All **unique** (non-subordinate) name suffixes are enabled for routing by default when a forest trust is created. An administrator can enable or disable suffixes per trust; disabling a DNS suffix also disables its children. A suffix that conflicts with a local UPN suffix or one claimed by another trust partner cannot be enabled until the conflict is removed [Microsoft Learn: Enable or Disable an Existing Name Suffix from Routing](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-R2-and-2008/cc731648(v=ws.11)). Overlapping forest names can produce a "Conflicting" routing status and `KDC_ERR_POLICY`; the documented remedies are an exclusion record or replacing the forest trust with an external trust. This routing controls *where a request goes*, not whether an account is permitted.

## Transitivity and direction

A forest trust is transitive across all domains of the two forests but is **not** implicitly transitive to a third forest [Microsoft Learn: Trust types: Active Directory](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc775736(v=ws.10)). Direction is still relative to a side; see [[trust-direction]].

## Misconceptions

- **"Forest trusts are automatic."** They are created administratively; only intra-forest parent–child and tree-root trusts are automatic.
- **"Short SPNs always resolve across a forest."** Short-name SPN resolution across a forest requires FQDN/three-part SPNs or the KFSO feature, and KFSO does not provide Kerberos authentication over external trusts.

## Version-dependent behavior

Microsoft Entra Domain Services supports only forest trusts, with direction-specific limits, and does not support alternate UPN suffixes on trusts; same-suffix sign-in must use `sAMAccountName` [Microsoft Learn: How trusts work for Microsoft Entra Domain Services](https://learn.microsoft.com/en-us/entra/identity/domain-services/concepts-forest-trust). Entra DS behavior is not a general AD DS rule.

## Defensive and verification relevance

Inspect the TDO's namespace list and routing status with [[powershell-ad]] or [[adsi-edit]], and review it through [[trust-auditing]]. Conflicting suffixes surface as referral/KDC errors rather than as an absent trust. A tool such as [[trust-collection]] models collected trust data; it is not a live evaluator of effective cross-forest permission.

## Limitations — What this page does not tell you

This page does **not** give the full ten-step cross-forest exchange, SID-filter action classes, trust-creation command syntax, or the complete set of Entra DS limitations. It does not define SPN registration mechanics ([[service-principal-names]]) or name-to-account mapping ([[identity-resolution]]). See [[trust-relationships]] for the canonical treatment.

## Related concepts

- [[trust-relationships]] — canonical trust concept
- [[domain-trusts]] — domain-level trust types
- [[trust-direction]] — direction and transitivity
- [[sid-filtering-and-trust-hardening]] — boundary filtering and namespace routing
- [[global-catalog]] — replication of trusted namespaces
