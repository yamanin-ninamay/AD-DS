---
title: "Windows Domain Architecture"
section: foundations
slug: windows-domain-architecture
aliases: ["Domain Architecture"]
summary: "A domain is the AD DS partition that holds an identity and account store, authentication boundary and replication unit; local accounts remain outside it in the local SAM."
related:
  - forests-domains-trees
  - domain-controllers
  - security-principals
  - directory-data-storage
  - sites-and-subnets
  - ad-dns-and-dc-locator
  - functional-levels
refs:
  - title: "Understanding the Active Directory Logical Model"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/understanding-the-active-directory-logical-model"
    section: "Domain"
    date: "2025-09-23"
  - title: "Appendix A - Reviewing Key AD DS Terms"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/appendix-a--reviewing-key-ad-ds-terms"
    section: "Domain definition"
    date: "n.d."
  - title: "Credentials Processes in Windows Authentication"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication"
    section: "LSA / SAM / registry, cached credentials"
    date: "2026-02-16"
  - title: "[MS-ADOD]: Introduction"
    author: "Microsoft OpenSpecs"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adod/9003d65b-05eb-4ba1-a006-dd617476319d"
    section: "Domain NC / domain controllers"
    date: "2024-10-30"
---

## Overview

In Active Directory Domain Services (AD DS), a **domain** is the unit that provides a shared identity and account store, authentication and trust relationships, and an administrative and policy boundary. It is a partition of a forest, not the forest itself: every domain is part of one forest, and the forest — not the domain — is the security boundary [Microsoft Learn: Understanding the AD Logical Model](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/understanding-the-active-directory-logical-model) [Microsoft Learn: Appendix A](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/appendix-a--reviewing-key-ad-ds-terms). This page establishes what the domain *is* architecturally and where its data lives; the forest and tree relationships are treated in [[forests-domains-trees]].

## Why this exists

Windows systems can be organized either as independent workstations (local accounts in each machine's SAM) or as members of a domain, where accounts and policy are centralized on domain controllers (DCs). The domain exists so that identity, authentication and administration can be scoped to a manageable partition while the forest supplies common schema, configuration and global catalog. Understanding the boundary matters because many incorrect conclusions come from assuming that "domain" also means "site", "security boundary", or "everything on the machine".

## Technical definition

A domain has three concrete roles. It is an **identity and account store** holding security principals such as users, groups and computers; an **authentication and trust boundary** whose DCs authenticate principals and whose domains are joined by automatic two-way transitive trusts within the forest; and a **replication unit** whose DCs are peers, each holding a full writable replica of that domain's partition [Microsoft OpenSpecs: MS-ADOD](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adod/9003d65b-05eb-4ba1-a006-dd617476319d). Domain-wide operations (RID allocation, password/lockout handling, infrastructure changes) are single-mastered by the domain-wide [[fsmo-roles]]. A domain's functional level determines available features and is a version-dependent state that must be read from `rootDSE`, not assumed. The feature gates at each domain and forest level are described in [[functional-levels]].

## Architecture / where the information resides

Domain objects — users, groups, computers, OUs, and containers such as Builtin, Domain Controllers, ForeignSecurityPrincipals and LostAndFound — reside in the **domain naming context**, a partition stored in the `NTDS.dit` ESE database and replicated to every DC of that domain [Microsoft Learn: Naming Contexts and Directory Partitions](https://learn.microsoft.com/en-us/windows/win32/ad/naming-contexts-and-partitions). The forest-wide schema and configuration partitions are also present on every DC (see [[directory-partitions]]). Crucially, a domain-joined machine **still has a local SAM database**: local accounts and local security descriptors remain in registry-backed SAM files, and local security policy and cached domain logon credentials live in registry hives such as `HKLM\SECURITY` [Microsoft Learn: Credentials Processes in Windows Authentication](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication). Domain membership centralizes *domain* identities; it does not erase *local* ones.

| Data | Where it lives | Governed by |
|------|----------------|-------------|
| Domain users, groups, computers, OUs | Domain NC in `NTDS.dit` on DCs | AD replication, directory ACLs |
| Forest schema and configuration | Schema/configuration NCs on every DC | Forest-wide replication |
| Local accounts and local groups | Local SAM (registry hives) on each machine | Local security accounts manager |
| Local policy, cached logon credentials | `HKLM\SECURITY` and related hives | Local security policy |

## How it works

A logon for a domain principal is serviced by a DC that holds a writable copy of the domain partition; because all such DCs are peers, any of them can originate a change and replicate it to the others ([[replication]]). The global catalog supplies universal group membership and forest-wide searches when the target is outside the local domain ([[global-catalog]]). Clients locate a nearby DC using site information, which is a physical/topological concept independent of the domain namespace ([[sites-and-subnets]]); that discovery relies on the DC-locator DNS SRV records registered by Net Logon ([[ad-dns-and-dc-locator]]).

## Concrete example

A workstation joined to `corp.example.com` authenticates a domain user against a DC in that domain. The same workstation also has a local `Administrator` account stored in its local SAM — separate from the domain account of the same name — and local policy in its registry. A GPO linked to a domain OU configures settings, but those settings are split between the GPC in AD and the GPT in SYSVOL. None of these four facts can be inferred from the others.

## Misconceptions

- "A domain is a security boundary." The forest is; a compromised domain admin does not automatically administer other domains in the forest.
- "Domain-joined means all accounts are in AD." Local SAM accounts remain on every machine.
- "A domain and a site are the same scope." A domain can span sites; a site can host DCs from multiple domains.

## Defensive / administrative relevance

Banking on defaults is unsafe: functional levels, trust topology and DC placement are environment-specific. Verification starts from the domain NC and `rootDSE` (which exposes the `defaultNamingContext` and `rootDomainNamingContext`), and should use documented administrative tooling such as [[powershell-ad]] or [[aduc]] rather than inferring state from names.

## Limitations — What this page does not tell you

This page does not define object classes, attribute syntax or distinguished-name derivation ([[ad-objects]], [[attributes]]), does not explain Kerberos or NTLM exchange mechanics, does not detail ACL evaluation, and does not enumerate the schema. It states architecture, not the actual configuration of any environment. It is version-dependent where functional levels and local SAM behavior are concerned; verify against the target OS. No attack procedure is in scope.

## Related concepts

- [[forests-domains-trees]]
- [[domain-controllers]]
- [[security-principals]]
- [[directory-data-storage]]
- [[sites-and-subnets]]
