---
title: "Common Misconceptions"
section: acls
slug: common-misconceptions
aliases: ["Permission Myths"]
summary: "A claim-by-claim correction of recurring errors about ACLs, tokens, ownership, inheritance, delegation and effective access."
related:
  - permission-evaluation
  - effective-permissions
  - dacl
  - security-tokens
  - ad-delegation
refs:
  - title: "Null DACLs and Empty DACLs"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/null-dacls-and-empty-dacls"
    section: "Full text"
    date: "2025-03-12"
  - title: "How AccessCheck Works"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/how-dacls-control-access-to-an-object"
    section: "DACLs; sequential evaluation"
    date: "2025-03-12"
  - title: "Access Tokens"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/access-tokens"
    section: "Token contents; logon snapshot"
    date: "2025-07-10"
  - title: "MS-ADTS 5.1.3.2 Access Rights"
    author: "Microsoft Open Specifications"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/990fb975-ab31-4bc1-8b75-5da132cd4584"
    section: "Generic mapping; never-stored note; LO heuristic"
    date: "2026-08-24"
  - title: "Active Directory Security Groups"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-groups"
    section: "Security versus distribution groups; group scope"
    date: "2026-10-30"
  - title: "How to evaluate effective permissions for resources on remote computers"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/windows-security/access-checks-windows-apis-return-incorrect-results"
    section: "S4U token problem; remedies"
    date: "2026-02-19"
---

## Overview

This page collects recurring errors in reasoning about Windows and Active Directory Domain Services (AD DS) permissions. Each row states a misconception and the accurate model, with a citation to the primary source. It is a navigation and correction aid, not a substitute for [[permission-evaluation]] (the algorithm) or [[effective-permissions]] (the determination for a principal).

## Claim-by-claim corrections

| Misconception | Accurate model | Source |
|---|---|---|
| "No ACEs means nobody can access." | A NULL or absent DACL grants all access; an empty **present** DACL denies all except the owner's implicit rights. Opposite outcomes. | [Microsoft Learn: Null DACLs and Empty DACLs](https://learn.microsoft.com/en-us/windows/win32/secauthz/null-dacls-and-empty-dacls) |
| "Windows evaluates all ACEs and any deny wins." | Evaluation stops early. A completed allow can satisfy the request before a later deny is examined; canonical ordering makes denies effective in practice. | [Microsoft Learn: How AccessCheck Works](https://learn.microsoft.com/en-us/windows/win32/secauthz/how-dacls-control-access-to-an-object); [Microsoft Learn: Order of ACEs in a DACL](https://learn.microsoft.com/en-us/windows/win32/secauthz/order-of-aces-in-a-dacl) |
| "`GENERIC_ALL` is stored as a bit in `nTSecurityDescriptor`." | AD DS maps generic bits to specific rights when the descriptor is written and never stores them; two "Full Control" entries can differ in concrete bits. | [Microsoft Learn: MS-ADTS Access Rights](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/990fb975-ab31-4bc1-8b75-5da132cd4584) |
| "AD group membership equals effective token membership." | The token is built at logon and includes SID history, logon-type SIDs, deny-only and disabled SIDs, privileges and an integrity SID. Later membership changes do not retrofit live tokens. | [Microsoft Learn: Access Tokens](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-tokens); [Microsoft Learn: SID Attributes in an Access Token](https://learn.microsoft.com/en-us/windows/win32/secauthz/sid-attributes-in-an-access-token) |
| "Nested groups always confer permissions." | Distribution groups are not security-enabled, cannot appear in DACLs, and do not contribute SIDs to a token. | [Microsoft Learn: Active Directory Security Groups](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-groups) |
| "SID history is just migration metadata." | Historical SIDs in `sIDHistory` are placed in the token and can allow or deny access until removed and tokens are refreshed. | [Microsoft Learn: Security Identifiers (Windows Server)](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-identifiers) |
| "The owner has full control over the object." | The owner is implicitly granted `READ_CONTROL` and `WRITE_DAC`; data access still depends on DACL ACEs, and an Owner Rights ACE can suppress the implicit rights. | [Microsoft Learn: MS-DTYP Access Check Algorithm Pseudocode](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/4f1bbcbb-814a-4c70-a11e-2a5b8779a6f9); [Microsoft Learn: Special Identity Groups](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-special-identities-groups) |
| "Delegating at an OU cannot affect privileged accounts." | SDProp resets ACLs of protected accounts and groups from AdminSDHolder; stale `adminCount` can leave an object without parent inheritance after unprotection. | [Microsoft Learn: Appendix C — Protected Accounts and Groups](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/appendix-c--protected-accounts-and-groups-in-active-directory); [Microsoft Learn: Reducing the Active Directory Attack Surface](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/reducing-the-active-directory-attack-surface) |
| "Inherited ACEs can be freely edited in place." | An unprotected descriptor preserves inherited ACEs; editing the parent or protecting the child (which clears `INHERITED_ACE`) is required. | [Microsoft Learn: SeSetSecurityDescriptorInfoEx](https://learn.microsoft.com/en-us/windows-hardware/drivers/ddi/ntifs/nf-ntifs-sesetsecuritydescriptorinfoex) |
| "The Effective Access tab is authoritative wherever it is run." | Remote Authz with S4U obtains a token relative to the administrative station and can omit resource-domain local groups; resource-aware contexts are required. | [Microsoft Learn: How to evaluate effective permissions for resources on remote computers](https://learn.microsoft.com/en-us/troubleshoot/windows-server/windows-security/access-checks-windows-apis-return-incorrect-results) |
| "AD rights and file rights are interchangeable." | The same security-descriptor model is used, but AD DS rights are `CC/DC/RP/WP/CR/…` with GUIDs; files use `FILE_*` rights and their own generic mapping. | [Microsoft Learn: ADS_RIGHTS_ENUM](https://learn.microsoft.com/en-us/windows/win32/api/iads/ne-iads-ads_rights_enum); [Microsoft Learn: Generic Access Rights](https://learn.microsoft.com/en-us/windows/win32/secauthz/generic-access-rights) |
| "A DACL allow beats any integrity policy." | Mandatory Integrity Control is evaluated before the DACL; a lower-integrity subject cannot write up even with an explicit allow. | [Microsoft Learn: Mandatory Integrity Control](https://learn.microsoft.com/en-us/windows/win32/secauthz/mandatory-integrity-control) |
| "Reading the SACL is like reading the DACL." | Reading the SACL needs `ACCESS_SYSTEM_SECURITY`, granted only with the appropriate privilege; reading the DACL needs `READ_CONTROL`. | [Microsoft Learn: Access Mask Format](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-mask-format); [Microsoft Learn: MS-DTYP Access Check Algorithm Pseudocode](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/4f1bbcbb-814a-4c70-a11e-2a5b8779a6f9) |

## How to use these corrections

The errors divide into three families. **Configuration errors** confuse what is stored: NULL versus empty DACLs, generic versus specific rights, inherited versus explicit ACEs, AD versus resource descriptors. **Evaluation errors** confuse how the stored data is applied: deny precedence, early termination, integrity checks, owner short-circuits, SID attributes. **Evidence errors** confuse which layer a tool shows: a console ACL, a collected ACL dataset, a modeled graph edge, and an observed effective result are different kinds of evidence. Resolve the family first, then use [[acl-auditing]] for configuration, [[permission-evaluation]] for the algorithm, and [[effective-permissions]] for a principal-specific answer. Inheritance mistakes are covered in [[inheritance]], delegation mistakes in [[ad-delegation]], and SID-related mistakes in [[sid-history]].

## Defensive relevance

Treat each row as a review question rather than a fact to memorize. For example, when a grant seems ineffective, check ACE order and the live token before changing the DACL; when a protected account ignores OU delegation, check `adminCount` and the AdminSDHolder template rather than rewriting the OU ACL. Record which evidence source supports each conclusion — see [[evidence-sources-and-reliability]].

## Limitations — What this page does not tell you

This list is not exhaustive and is not a diagnostic procedure. It does not cover conditional ACE evaluation in depth, version-specific defaults for every Windows release, Group Policy processing errors, or Kerberos delegation. It does not determine whether any particular principal has access to any particular object, and it does not replace reading the primary sources linked above.

## Related concepts

See [[dacl]], [[security-tokens]], [[groups]], [[ownership]], and [[where-permissions-exist]] for the underlying mechanisms behind these corrections.
