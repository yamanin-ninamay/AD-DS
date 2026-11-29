---
title: "Organizational Units"
section: foundations
slug: organizational-units
aliases: ["OU", "OUs"]
summary: "An organizational unit is a domain-partition container used to organize objects, delegate administration through its ACL, and link Group Policy Objects."
related:
  - forests-domains-trees
  - gpo-links
  - ad-delegation
  - ad-acls
  - directory-partitions
refs:
  - title: "Understanding the Active Directory Logical Model"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/understanding-the-active-directory-logical-model"
    section: "Organizational units"
    date: "2025-09-23"
  - title: "Group Policy overview for Windows Server"
    author: "Microsoft (Orin-Thomas/roharwoo)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-overview"
    section: "Scope of management / GPO links"
    date: "2026-04-16"
  - title: "Naming Contexts and Directory Partitions"
    author: "Microsoft (Win32 docs)"
    url: "https://learn.microsoft.com/en-us/windows/win32/ad/naming-contexts-and-partitions"
    section: "Domain partition contents"
    date: "2025-03-12"
  - title: "Appendix A - Reviewing Key AD DS Terms"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/appendix-a--reviewing-key-ad-ds-terms"
    section: "Domain / OU terms"
    date: "n.d."
---

## Overview

An **organizational unit (OU)** is a container object inside a domain that groups directory objects for two purposes: delegating administrative authority and applying Group Policy. It is an object of class `organizationalUnit`, named by an `ou` relative distinguished name, and it can contain users, groups, computers and other OUs [Microsoft Learn: Understanding the AD Logical Model](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/understanding-the-active-directory-logical-model). An OU is not a security boundary, a replication unit, or a principal — it is a container whose access control and policy links produce the effects administrators rely on.

## Why this exists

Flat domains do not scale administratively. OUs create a hierarchy inside a domain so that a helpdesk can be granted rights over one subtree without being granted them forest-wide, and so that a GPO can target a subset of users or computers. The two mechanisms are independent: delegation is expressed by ACLs on the OU and its children ([[ad-delegation]]), while policy application is expressed by GPO links that form the "SOM" (scope of management) [Microsoft Learn: Group Policy overview](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-overview).

## Architecture / where the information resides

OU objects and their **security descriptors** (including DACLs whose ACEs encode delegated rights) live in the domain naming context in `NTDS.dit`, replicated to all DCs of the domain ([[directory-partitions]], [[security-descriptors]]). A link to a Group Policy Object (GPO) is stored as the `gPLink` attribute on the OU, referencing a Group Policy Container (GPC) object in AD; the GPO's actual settings files (the Group Policy Template, GPT) live in SYSVOL and replicate by a separate engine. Delegated ACEs propagate to descendants according to [[inheritance]] flags, and the rights a principal ultimately has are a matter of [[effective-permissions]] after evaluation — not merely the explicitly configured ACEs.

| Concern | Where the datum lives | Mechanism |
|---------|----------------------|-----------|
| OU object and its ACL | Domain NC in `NTDS.dit` | Directory replication, DACL evaluation |
| Delegated rights | ACEs in the OU's security descriptor | [[ad-delegation]], [[inheritance]] |
| GPO link | `gPLink` attribute on the OU | [[gpo-links]], LSDOU processing |
| GPO settings | GPT files in SYSVOL | FRS/DFSR replication, CSEs |

## How it works

When a principal acts on an object in an OU, the system evaluates the applicable ACEs; inheritance determines which ACEs from parent OUs reach the object. When a user or computer logs on, Group Policy processing walks the GPO links from site through domain to OU in LSDOU order, and client-side extensions apply the resultant settings. The OU therefore participates at two different layers: **authorization** (ACL evaluation) and **scope selection** (GPO links). It does not itself authenticate anyone.

## Concrete example

An `HR` OU holds HR users and a helpdesk group. An ACE on the OU grants that group the "Reset Password" extended right on descendant user objects, so the right follows the subtree. A GPO linked to the OU applies a password policy to those users. An administrator who inspects only the OU's explicit ACEs has not established effective access — inherited ACEs and ownership also matter — and an administrator who inspects only the GPO link has not established the effective configuration on a machine.

## Misconceptions

- "An OU is a security boundary." The forest is; an OU only scopes delegated ACLs and GPO links.
- "OUs control logon." They do not; they organize objects and policy, not authentication.
- "An OU is a replication boundary." Replication scope is the partition; an OU is just a subtree inside a domain NC.
- "A linked GPO equals applied configuration." Scope, filtering and link order intervene ([[gpo-scope]], [[link-order]]).

## Defensive / administrative relevance

Review OU ACLs for inherited and explicit ACEs, verify GPO links and their order, and distinguish configured delegation from effective access with the tooling in [[adsi-edit]] or [[powershell-ad]]. Default inheritance and default security descriptors are version- and environment-dependent; verify rather than assume.

## Limitations — What this page does not tell you

This page does not define the access-check algorithm, enumerate extended rights, explain GPO processing order in detail, or describe object class/attribute schema. It states architecture and relationships, not the actual ACLs or links of any environment, and it includes no attack procedures.

## Related concepts

- [[forests-domains-trees]]
- [[gpo-links]]
- [[ad-delegation]]
- [[ad-acls]]
- [[directory-partitions]]
