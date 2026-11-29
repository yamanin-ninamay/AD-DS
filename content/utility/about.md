---
title: "About / Methodology"
section: reference
slug: about
aliases: ["Methodology", "Scope", "How this site is built"]
summary: "Scope, research method, terminology policy and architectural decisions behind this knowledge base."
related:
  - references
  - glossary
  - source-vs-result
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
  - title: "RFC 4120 — The Kerberos Network Authentication Service (V5)"
    author: "IETF"
    url: "https://www.rfc-editor.org/rfc/rfc4120"
    section: "Abstract / protocol overview"
    date: "2005"
---

## Purpose

This site is a technical reference and learning environment for understanding how a real Windows Active Directory environment works internally. It was built to replace three common failure modes in security education: isolated definitions, single-topic deep dives presented as the whole system, and tool documentation presented as authoritative configuration truth.

## Method

1. **Research first.** Seven independent research domains were investigated before any content was authored: AD architecture/data model, AD security/ACLs/authorization, Group Policy, Windows security evaluation, BloodHound/data collection, authentication/identity/trusts, and defensive verification.
2. **Authoritative sourcing.** Sources were prioritised in the order listed on [[references]]. Each was opened and verified; snippets were not trusted. Claims about evaluation behavior, defaults and tool behavior cite original sources.
3. **Central architecture.** One layered model, one canonical page per concept, one glossary and one style guide prevent inconsistent terminology across domains. See [[source-vs-result]] for the model and [[glossary]] for terminology.
4. **Independent review.** The architecture, technical accuracy, citations, UI/navigation and the built site are reviewed independently before completion.

## What this site is not

- It is not a penetration-testing playbook. Mechanisms and verification are explained; attack recipes are not.
- It is not an assertion about any specific environment. Defaults are labelled as defaults, and the reader is directed to evidence sources for the environment under investigation.
- It does not present BloodHound as a universal Windows configuration scanner. [[data-limitations]] and [[what-bh-does-not-represent]] document what the graph cannot show.
- It does not treat documentation as a substitute for observation. [[evidence-sources-and-reliability]] explains the limits of each source.

## Technical construction

The site is a static, dependency-light knowledge base. Content is authored as Markdown with structured YAML frontmatter; a Python build script validates slugs, internal links and references before generating one HTML page per concept. Navigation, search index, glossary tables, reference aggregation and the diagram index are all generated from central data files. Diagrams are authored as Mermaid text and rendered locally, with source text always available. There is no server-side component and no external runtime dependency.

## Image attribution and licensing

Illustrations are either original technical schematics produced for this knowledge base or screenshots reproduced from official Microsoft Learn documentation (CC BY 4.0 with attribution to the source page) and the official BloodHound documentation. Every embedded image carries an adjacent source line, and its source page is also recorded in that page's reference list. Product UI and trademarks remain the property of their owners; reproduced images do not imply endorsement.

One archived TechNet-era ADSI Edit image was deliberately excluded because its source page does not state explicit reuse terms. The BloodHound documentation image is attributed to SpecterOps; its documentation page does not state a license, so verify reuse terms before any publication beyond this attributed educational use.

## Limitations and maintenance

Documentation and tool behaviour change. Version-dependent claims are marked. When a source is archived or superseded, the page says so. Corrections should be made in the content Markdown and rebuilt, not by editing generated HTML.
