---
title: "Security Filtering"
section: gp
slug: security-filtering
aliases: ["GPO Security Filtering", "gPOSec"]
summary: "Security filtering uses the GPC's AD DACL: a target must be allowed both Read and Apply Group Policy for the whole GPO to be processed."
related:
  - gpc
  - ad-acls
  - permission-evaluation
  - gpo-scope
  - wmi-filtering
  - gpt
  - effective-permissions
refs:
  - title: "Filtering the Scope of a GPO"
    author: "Microsoft (archived SDK docs)"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/filtering-the-scope-of-a-gpo"
    section: "Read and Apply Group Policy; Deny precedence"
    date: "2018-05-31"
  - title: "Group Policy scope in Windows"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-scope"
    section: "GPO filtering"
    date: "2025-06-13"
  - title: "[MS-GPOD] Group Policy Application"
    author: "Microsoft Open Specifications (cindyle)"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/93034e3d-b13f-440c-8fb6-8c2195c7cb53"
    section: "GPO filter evaluation"
    date: "2024-10-30"
  - title: "Diagnose Scope, Precedence, Filtering, and Targeting"
    author: "Microsoft Learn Training (Orin-Thomas)"
    url: "https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope"
    section: "Diagnose security filtering; preserve computer read access; note on filtering"
    date: "2026-08-01"
  - title: "Loopback processing of Group Policy"
    author: "Microsoft Support"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/loopback-processing-of-group-policy"
    section: "More information: filtering caveat"
    date: "2026-02-12"
---

## Overview

Security filtering restricts a GPO to principals that can pass an access check on its [[gpc|GPC]]. Two rights are required together: **Read** and **Apply Group Policy**. By default, Authenticated Users has both on every GPO. Administrators and LocalSystem have broad control but are still Authenticated Users. Filtering applies to the entire GPO, not to individual settings inside it [Microsoft Learn: Filtering the Scope of a GPO](https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/filtering-the-scope-of-a-gpo).

## Where the decision lives

The decision is evaluated against the GPC's DACL in Active Directory Domain Services (AD DS), not against a setting and not against the file ACL of the [[gpt|GPT]]. This is an ordinary AD object access check: the caller's [[security-tokens|security token]] is compared with the [[ad-acls|AD ACL]] to decide whether the requested rights are granted. The general algorithm is described on [[permission-evaluation]]; the result for a particular principal and object is [[effective-permissions|effective permissions]], which is distinct from the explicitly configured ACEs [Microsoft Open Specifications: MS-GPOD Group Policy Application](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/93034e3d-b13f-440c-8fb6-8c2195c7cb53).

| Store | Security descriptor | Role |
|---|---|---|
| GPC (LDAP) | AD DACL | Decides Read + Apply Group Policy for the whole GPO |
| GPT (SYSVOL) | Filesystem ACL | Decides whether the client can read the settings files |

These are separate ACLs on separate objects. A principal may have Apply Group Policy on the GPC but be unable to read the GPT files, or the reverse; Microsoft troubleshooting guidance lists differing GPC and GPT permissions as a cause of failed application [Microsoft Learn Training: Diagnose Scope, Precedence, Filtering, and Targeting](https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope).

## How it works

1. During the GPO search, the client retrieves the candidate GPC's security descriptor along with its path, version and extension list.
2. For computer policy the computer account's context is evaluated; for user policy the user's context is evaluated. A deny [[ace|ACE]] overrides an allow from any other group.
3. If either Read or Apply Group Policy is missing, the GPO is excluded from that processing phase.
4. Only surviving GPOs proceed to [[wmi-filtering|WMI filtering]], ordering and CSE processing.

Common configurations are: clear both ACEs for an excluded group; remove Apply from Authenticated Users and grant it explicitly to targeted groups; or add an explicit Deny for Apply. Microsoft notes that Apply without Read is a failure mode.

## Token freshness and special cases

Group membership is resolved into the token at logon or system start. A membership change generally requires user sign-out and sign-in, or a computer restart; a policy refresh alone does not rebuild the token. This timing behavior is version- and environment-sensitive, especially where universal group membership resolution is involved, and should be verified rather than assumed.

For a user-side GPO, the *computer* must still be able to read the GPT content. Removing Authenticated Users from a user GPO entirely can make the user policy unreadable to the machine; the documented mitigation is to retain Read without Apply for Authenticated Users or Domain Computers. Under [[loopback-processing|loopback processing]], the user's credentials — not the computer's — are still evaluated against the GPO's security filter [Microsoft Support: Loopback processing of Group Policy](https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/loopback-processing-of-group-policy).

## Common misconceptions

- "Filtering applies per setting." It applies to the whole GPO.
- "Apply alone is enough." Read is also required.
- "Filtering is a security boundary." It is not: a principal who can read a GPO can read preference configuration, so secrets must not be placed in preference XML.
- "Changing group membership takes effect at next refresh." The token must be rebuilt.

## Defensive and administrative relevance

Review GPC DACLs for unexpected Apply Group Policy grants, explicit Deny ACEs, and groups whose membership has changed. Security filtering changes who receives policy without changing the linked containers, so an access-control review and a [[gpo-scope|scope]] review answer different questions. See [[gpo-auditing]] for the broader audit.

## Verification and investigation

Inspect the GPC security descriptor with [[adsi-edit|ADSI Edit]] or directory tooling and evaluate it against a representative token. On the machine, `gpresult /h` reports GPOs that were denied and why. Where a GPO appears correctly configured but does not apply, check separately whether the GPT file ACL permits the processing account to read its files.

## Limitations — what this page does not tell you

This page does not tell you the effective permissions of a specific principal in a specific domain, the result of a particular WMI filter, or the effective settings on a machine. It does not enumerate every special identity or document universal-group membership resolution paths. Access-check details such as owner rights and SACL auditing belong to [[ad-acls]] and [[permission-evaluation]], not to this page.

## Related concepts

- [[gpc]] — the object whose DACL is evaluated
- [[ad-acls]] — directory ACL structure
- [[permission-evaluation]] — the access-check algorithm
- [[gpo-scope]] — where filtering sits in the funnel
- [[wmi-filtering]] — the independent filter layer
- [[gpt]] — the separately ACLed file half
