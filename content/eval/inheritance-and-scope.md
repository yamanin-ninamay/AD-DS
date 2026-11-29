---
title: "Inheritance and Scope"
section: eval
slug: inheritance-and-scope
aliases: ["Scope and Inheritance"]
summary: "Inheritance and scope are separate mechanisms — scope selects which objects a configuration reaches, while inheritance copies configuration from a parent — and both must be resolved before an effective state can be observed."
evidence: derived
related:
  - gpo-scope
  - gp-inheritance
  - inheritance
  - configuration-precedence
  - effective-state
  - gpo-links
refs:
  - title: "ACE Inheritance Rules"
    author: "Microsoft (Win32 docs)"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/ace-inheritance-rules"
    section: "Inheritance flag matrix; generic mapping; InheritedObjectType"
    date: "2018-05-31"
  - title: "Group Policy scope in Windows"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-scope"
    section: "Linking; GPO filtering; conflict resolution"
    date: "2025-06-13"
  - title: "[MS-GPOL] Domain SOM Search"
    author: "Microsoft Open Specifications (cindyle)"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/08090b22-bc16-49f4-8e10-f27a8fb16d18"
    section: "gPLink format; GPLinkOptions; gpOptions; link order"
    date: "2024-10-30"
  - title: "Group Policy processing for Windows"
    author: "Microsoft (Orin-Thomas)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing"
    section: "Enforced; Block Inheritance; filtering; loopback"
    date: "2025-06-16"
---

## Overview

Two words are often conflated in AD DS analysis. **Scope** answers "which objects is this configuration eligible to reach?" **Inheritance** answers "which configuration did this object receive from a parent?" A GPO may be in scope but blocked by inheritance; an ACE may be inherited yet inapplicable because its flags do not match the child object class. Both mechanisms produce a derived result that sits between stored configuration and [[effective-state]].

## Why this exists

Directory structures exist to organize objects and delegate administration, not merely to hold them. [[organizational-units|OUs]] group users and computers for delegation and GPO linking, [[sites-and-subnets|sites]] reflect network topology, and parents hold ACLs intended to apply to descendants. Scope and inheritance are the rules that make hierarchy useful; without them, every object would have to be configured individually.

## Two different inheritance mechanisms

**ACL inheritance.** A security descriptor carries control flags and ACE flags that determine propagation to child objects. `OBJECT_INHERIT_ACE`, `CONTAINER_INHERIT_ACE`, `NO_PROPAGATE_INHERIT_ACE` and `INHERIT_ONLY_ACE` combine with object-type GUIDs to decide where an inherited ACE appears; a protected DACL stops propagation [Microsoft Learn: ACE Inheritance Rules](https://learn.microsoft.com/en-us/windows/win32/secauthz/ace-inheritance-rules). The canonical treatment is [[inheritance]]; evaluation of the resulting DACL is [[permission-evaluation]]. The important interconnection is that an inherited ACE is still *stored on the child* once propagation has occurred, so inspecting the child shows it, while its origin is a parent.

**GPO inheritance.** GPOs are linked to a site, domain or OU (the scope of management, or SOM) through `gPLink` on that container; `gpOptions` on a container encodes [[block-inheritance]], and `GPLinkOptions` bits on an individual link encode [[enforced-gpos|enforcement]] [Microsoft Learn: [MS-GPOL] Domain SOM Search](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/08090b22-bc16-49f4-8e10-f27a8fb16d18). Blocking is a container property; enforcement is a link property. Non-enforced inherited links can be blocked, directly linked GPOs cannot, and enforced links survive blocking [Microsoft Learn: Group Policy processing — Enforced and Block Inheritance](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing). Details live at [[gp-inheritance]].

## Scope is not application

Being inside a linked container makes a GPO a candidate, not an applied policy. [[gpo-scope]] covers candidate construction; [[security-filtering]] requires Read and Apply Group Policy on the GPC, and [[wmi-filtering]] requires a true local WQL result [Microsoft Learn: Group Policy scope — GPO filtering](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-scope). Site scope additionally depends on the computer's IP address matching an AD subnet. [[loopback-processing]] can change which GPO list supplies user settings, so a user's effective policy can come from the computer's containers instead of the user's.

The distinction matters for evidence. GPMC's *Group Policy Inheritance* tab reflects link state, order, blocking and enforcement, but it omits site links, security filtering and WMI filtering; it is a planning view, not a result. Group Policy Results on the target machine is the observed view — see [[gp-results]] and [[rsop]].

| Question | Mechanism | Evidence source |
|---|---|---|
| Is a GPO linked here? | `gPLink` on the SOM | GPMC, ADSI Edit / LDAP |
| Is it inherited from a parent? | Container `gpOptions`, link `GPLinkOptions` | GPMC inheritance view, protocol attributes |
| Is it filtered? | GPC DACL, WMI query on client | Group Policy operational log, Results report |
| Did an ACE reach this child? | Inheritance flags on the parent ACE | Security descriptor on the child, `Get-Acl` |
| What is actually in force? | Precedence + CSE application + runtime state | [[gp-results]], object ACL inspection, [[effective-state]] |

## Concrete example

A security group is granted rights by an ACE on an OU and the ACE is marked to propagate to child user objects. A user object under that OU shows the inherited ACE in its security descriptor. Separately, a GPO linked to the same OU has Authenticated Users removed from security filtering and granted to a different group. The user inherits the ACL entry but the GPO is filtered out. The observed result — rights from the ACE, no settings from the GPO — cannot be inferred from hierarchy alone.

## Misconceptions

- **"Child objects have no permissions of their own."** Inherited ACEs are stored on the child and can be combined with explicit entries; see [[inheritance]].
- **"Blocking inheritance blocks everything from above."** Enforced links survive, and links applied directly to the container are unaffected.
- **"Inheritance order equals GPO precedence."** ACL propagation and GPO processing order are unrelated algorithms; GPO precedence is [[lsdou]] plus link order.
- **"A GPO visible in GPMC is in scope for this user."** Filtering and loopback can exclude it.

## Defensive / administrative relevance

Audit inheritance in both domains separately: review child security descriptors for unexpected inherited trustees, and review GPO links with their order, enforcement, blocking and filters. [[acl-auditing]] and [[gpo-auditing]] provide the domain-specific procedures; [[configuration-drift]] tracks later divergence.

## Limitations — What this page does not tell you

This page does not enumerate every ACE flag combination, document the full SOM search protocol, define per-CSE merge behavior, or state the effective configuration of a particular object. It does not tell you why replication delayed a change or whether a specific inherited ACE was intentionally granted; those require history, health checks and observation. `gPLink` ordering details are version-dependent across documentation sets and should be verified against the protocol specification and GPMC.

## Related concepts

[[gpo-scope]], [[gp-inheritance]], [[inheritance]], [[configuration-precedence]], [[effective-state]], [[gpo-links]], [[security-filtering]], [[wmi-filtering]], [[block-inheritance]], [[enforced-gpos]], [[lsdou]], [[gp-results]]
