---
title: "Forests, Domains and Trees"
section: foundations
slug: forests-domains-trees
aliases: ["Forest", "Domain", "Tree"]
summary: "The forest is the AD DS security boundary sharing schema, configuration and global catalog; domains are partitions and trees are only contiguous-name groupings, not storage units."
related:
  - ad-overview
  - organizational-units
  - trust-relationships
  - forest-trusts
  - directory-partitions
  - global-catalog
refs:
  - title: "Understanding the Active Directory Logical Model"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/understanding-the-active-directory-logical-model"
    section: "Forest / Domain / Organizational units"
    date: "2025-09-23"
  - title: "Appendix A - Reviewing Key AD DS Terms"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/appendix-a--reviewing-key-ad-ds-terms"
    section: "Active Directory forest / domain"
    date: "n.d."
  - title: "Active Directory Architecture (Windows 2000)"
    author: "Microsoft (archived)"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-2000-server/bb727030(v=technet.10)"
    section: "Trees / Forests"
    date: "n.d."
  - title: "How the Data Store Works"
    author: "Microsoft (archived)"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772829(v=ws.10)"
    section: "Forest Root Domain / Directory Partition Hierarchy"
    date: "n.d."
---

## Overview

A **forest** is a collection of one or more domains that share a common logical structure, a single schema, a single configuration container and a single global catalog; domains in the same forest are linked by automatic two-way transitive trusts. Each forest is one instance of the directory and defines the **security boundary** [Microsoft Learn: Understanding the AD Logical Model](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/understanding-the-active-directory-logical-model) [Microsoft Learn: Appendix A](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/appendix-a--reviewing-key-ad-ds-terms). A **domain** is a partition of that forest with its own account store and replication unit. A **tree** is one or more domains with contiguous DNS names. Below the domain, organizational units (OUs) group objects for delegation and policy ([[organizational-units]]).

## Why this exists

These three levels answer three different questions. The forest answers "what shares a schema and a trust fabric?" The domain answers "where is the account store and the replication unit?" The tree answers "which domains have contiguous names?" Conflating them produces wrong assumptions about policy scope and administrative reach — for example, assuming a child domain inherits its parent's administrators or GPOs, which it does not.

## Technical definition

The first domain created is the **forest root** (and the root of its tree). Child domains are named by prepending labels to the parent's DNS name, and the parent–child relationship is a **naming and trust relation only**: a parent administrator is not automatically an administrator of the child, and parent policies do not automatically apply [Microsoft Learn: Active Directory Architecture — Trees](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-2000-server/bb727030(v=technet.10)). The forest-wide schema and configuration partitions are anchored at the forest root's DN, for example `CN=Configuration,DC=<forestroot>` and `CN=Schema,CN=Configuration,DC=<forestroot>` [Microsoft Learn: How the Data Store Works — Forest Root Domain (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772829(v=ws.10)).

## Architecture / where the information resides

Forest-wide data lives in the schema and configuration naming contexts, replicated to every DC in the forest; domain objects live in each domain partition, replicated to the DCs of that domain ([[directory-partitions]]). The set of domains and application partitions is recorded as `crossRef` objects in `CN=Partitions,CN=Configuration,<forestroot>`, which also identifies replica locations. Automatic intra-forest trusts are represented as trust objects; cross-forest relationships are explicit [[forest-trusts]] and are not automatic. A [[global-catalog]] holds a partial replica of every domain partition in the forest.

## Diagram

**Figure: Logical structure — forest boundary, trees, domains and OUs.**

```mermaid
flowchart TD
  F["Forest — security boundary<br/>shared schema, configuration, GC"] --> T1["Tree: corp.example.com"]
  F --> T2["Tree: example.net"]
  T1 --> D1["Domain: corp.example.com<br/>forest root"]
  T1 --> D2["Domain: eu.corp.example.com<br/>child"]
  D1 --> OU1["OU: Users"]
  D2 --> OU2["OU: Servers"]
  D1 <-->|"two-way transitive trust"| D2
  click F "forests-domains-trees.html" "Forests, Domains and Trees"
  click D1 "windows-domain-architecture.html" "Domains"
  click OU1 "organizational-units.html" "Organizational Units"
```

The forest node marks the boundary inside which schema, configuration and the global catalog are shared. Trees group domains by contiguous DNS names; the arrow between the two domains is the automatic two-way transitive trust, while the arrows from domains to OUs show containment (OUs exist inside a domain, not across domains). **Sources:** [Microsoft Learn: Understanding the AD Logical Model](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/understanding-the-active-directory-logical-model), [Microsoft Learn: Active Directory Architecture (Windows 2000, archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-2000-server/bb727030(v=technet.10)), [Microsoft Learn: AD Replication Concepts](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/replication/active-directory-replication-concepts).

## Concrete example

A forest rooted at `corp.example.com` can contain a child `eu.corp.example.com` and a separate tree `example.net`. All three share the schema and global catalog, and all domains are joined by automatic two-way transitive trusts. An administrator of `eu.corp.example.com` is not automatically an administrator of `corp.example.com`, and a GPO linked in the parent does not apply to the child.

## Misconceptions

- "A tree is a storage or replication boundary." It is not; it is a naming/trust grouping with no separate store.
- "The domain is the security boundary." The forest is; trust within a forest is automatic and transitive.
- "A child domain inherits parent administration and policy." It does not.

## Defensive / administrative relevance

Never infer domain boundaries from DNS names alone. Enumerate partitions via the configuration NC `crossRef` objects and read `rootDomainNamingContext` from `rootDSE`; verify [[trust-direction]] and trust scope with documented tooling rather than assuming transitivity across a forest trust.

## Limitations — What this page does not tell you

This page does not define the schema's contents, the mechanics of Kerberos cross-domain authentication, Group Policy inheritance precedence, or replication metadata. The deep data-store source is archived (Windows 2003-era, "Applies To" Windows Server 2003–2012); the model is presented as architectural but exact defaults should be re-verified on the target OS. This page states structure, not the actual domain layout of any environment, and contains no attack procedures.

## Related concepts

- [[ad-overview]]
- [[organizational-units]]
- [[trust-relationships]]
- [[forest-trusts]]
- [[directory-partitions]]
- [[global-catalog]]
