---
title: "Active Directory Internals & Security"
section: home
slug: index
aliases: ["Home", "AD knowledge base", "AD internals"]
summary: "A research-driven technical reference for how real Active Directory environments store, apply, evaluate and expose configuration and permissions."
related:
  - ad-overview
  - gp-processing
  - bh-architecture
refs:
  - title: "Active Directory Domain Services overview"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/virtual-dc/active-directory-domain-services-overview"
    section: "Overview"
    date: "2025-03-10"
  - title: "BloodHound Documentation"
    author: "SpecterOps"
    url: "https://bloodhound.readthedocs.io/en/latest/"
    section: "Documentation home"
    date: "n.d."
  - title: "Access control"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/access-control"
    section: "Access control concepts"
    date: "n.d."
---

## Overview

This knowledge base explains how a Windows Active Directory environment **actually works internally** — not how a simplified diagram says it works. It is organised around one question that recurs at every layer:

> Where does a given piece of information live, which component applies it, which component evaluates it, what is the resulting effective state, and what can a given tool or data source tell us about it?

Active Directory Domain Services (AD DS) is a directory service: a structured, replicated store of information about objects on a network, queried primarily through LDAP and secured through Windows authentication and access control. The directory holds users, groups, computers and policy metadata — but a large amount of the configuration that determines what a machine or user can actually do lives **outside** the directory, in registry policy, local security policy, service control manager descriptors, filesystems and SYSVOL files. Confusing these stores is the root of most investigation errors.

This site therefore treats each mechanism as a chain of layers rather than an isolated article. Every major page identifies the storage layer, the mechanism that applies or enforces the setting, the evaluation process, the effective result, the tools that reveal it, and the limitations of each evidence source.

![Schematic of the Active Directory ecosystem showing stores, evaluators and observers](assets/img/ad-ecosystem.svg)

**Image source:** Original illustration produced for this knowledge base; architectural basis: [Microsoft Learn: Active Directory Domain Services overview](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/virtual-dc/active-directory-domain-services-overview).

**Figure: The seven-layer model used throughout this knowledge base.**

```mermaid
flowchart TD
  L1["L1 · STORAGE / SOURCE<br/>NTDS.dit · SYSVOL/GPT · registry · local SAM"]
  L2["L2 · TRANSPORT / REPLICATION<br/>AD replication · DFSR · LDAP"]
  L3["L3 · SCOPE / SELECTION<br/>GPO links · security/WMI filtering · group scope"]
  L4["L4 · APPLICATION / ENFORCEMENT<br/>Client-side extensions · LSA · ACL checks"]
  L5["L5 · EVALUATION<br/>Access check · token composition · LSDOU"]
  L6["L6 · EFFECTIVE / OBSERVED<br/>gpresult · whoami · effective access · event logs"]
  L7["L7 · EVIDENCE / TOOL VIEW<br/>GPMC · ADUC · ADSI Edit · SharpHound -> BloodHound"]
  L1 --> L2 --> L3 --> L4 --> L5 --> L6 --> L7
  click L1 "directory-data-storage.html" "Where directory data lives"
  click L2 "replication.html" "Replication and transport"
  click L3 "gpo-scope.html" "Scope and selection"
  click L4 "client-side-extensions.html" "Application and enforcement"
  click L5 "permission-evaluation.html" "Evaluation"
  click L6 "effective-state.html" "Effective and observed state"
  click L7 "evidence-sources-and-reliability.html" "Evidence and tool views"
```

**Sources:** [Microsoft Learn: Active Directory Domain Services overview](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/virtual-dc/active-directory-domain-services-overview); [Microsoft Learn: Access control](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-control); [SpecterOps: BloodHound Documentation](https://bloodhound.readthedocs.io/en/latest/).

Each layer has its own evidence type and reliability. Directory data is *stored*; a GPO is *configured*; a BloodHound edge is *modeled* from collected data; `gpresult` reports an *observed* result; effective access is *calculated* from a token and a security descriptor. None of these is interchangeable. See [[source-vs-result]] for the full distinction.

## The ten knowledge domains

{{DOMAIN_CARDS}}

## Before you start

There are no formal prerequisites. The first section defines the foundations and the glossary is linked throughout. A small baseline helps:

- **Windows basics:** what a user account, group, file share and registry key are.
- **Networking basics:** what DNS does and what an IP subnet is — useful for sites, replication and trusts.
- **Security basics:** the idea that access is granted or denied to identities, not to people by name.

If you already administer AD, skip directly to [[source-vs-result]] — it states the central distinction the rest of the site builds on. If you are new, follow the pathways below in order and use the [[glossary]] whenever a term is unfamiliar. Press `/` anywhere to search.

## Learning pathways

{{LEARNING_PATHS}}

## Start here: the distinctions that matter most

| Question | Correct starting point | Common wrong assumption |
|---|---|---|
| "Who can change this AD object?" | [[ad-acls]] -> [[dacl]] -> [[permission-evaluation]] | Reading group names without evaluating ACEs |
| "Which GPO applies to this user?" | [[gpo-scope]] -> [[lsdou]] -> [[gp-results]] | Assuming link order alone decides the result |
| "Is this setting really configured?" | [[evidence-and-verification]] -> [[effective-state]] | Believing the documented default |
| "What does BloodHound show?" | [[bh-architecture]] -> [[data-limitations]] | Treating the graph as a live config scanner |
| "How does this identity get access across domains?" | [[security-principals]] -> [[security-tokens]] -> [[trust-relationships]] | Conflating authentication with authorization |

## How to use this site

- Pages are grouped into expandable sections in the sidebar. Use `/` to focus search; search covers page titles, aliases, definitions, headings and body text.
- Diagrams are clickable: selecting a component opens its canonical page. Every figure has a textual explanation and sources, and its source text is available via "Diagram source".
- The [[glossary]] defines every term consistently, and [[references]] collects all cited sources with author, URL, section and date. [[about]] explains the methodology and source hierarchy.

## Limitations

This site describes architecture and verification methodology. It does not provide attack recipes, environment-specific configuration values, or a substitute for inspecting the environment you are responsible for. Defaults are described as defaults and must always be verified — see [[default-vs-customized]].

**What this page does not tell you:** the configuration of any particular environment. It provides the model and the evidence sources needed to investigate one.
