---
title: "Effective Permissions"
section: acls
slug: effective-permissions
aliases: ["Effective Access", "Effective Rights"]
summary: "Effective permissions are the access a specific principal obtains from an access check, not the ACEs literally configured in a stored descriptor."
evidence: effective
related:
  - permission-evaluation
  - dacl
  - security-tokens
  - acl-auditing
  - file-folder-acls
refs:
  - title: "How to evaluate effective permissions for resources on remote computers"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/windows-security/access-checks-windows-apis-return-incorrect-results"
    section: "Authz/S4U problem; remedies; UseGroupRecursion; SMB layers"
    date: "2026-02-19"
  - title: "MS-DTYP 2.5.3.2 Access Check Algorithm Pseudocode"
    author: "Microsoft Open Specifications"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/4f1bbcbb-814a-4c70-a11e-2a5b8779a6f9"
    section: "On entrance; sequential evaluation; MAXIMUM_ALLOWED; CAP intersection"
    date: "2024-10-30"
  - title: "APIs for Working with Security Descriptors"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/ad/apis-for-working-with-security-descriptors"
    section: "nTSecurityDescriptor; ADSI and raw SECURITY_DESCRIPTOR"
    date: "2025-03-11"
  - title: "Access Tokens"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/access-tokens"
    section: "Token contents; logon snapshot"
    date: "2025-07-10"
  - title: "SID Attributes in an Access Token"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/sid-attributes-in-an-access-token"
    section: "SE_GROUP_ENABLED, SE_GROUP_USE_FOR_DENY_ONLY, AdjustTokenGroups"
    date: "2025-03-12"
  - title: "Security Descriptor String Format"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/security-descriptor-string-format"
    section: "O:/G:/D:/S: components and control flags"
    date: "2025-07-10"
  - title: "Restricted Tokens"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/restricted-tokens"
    section: "Restricted token access checks"
    date: "n.d."
  - title: "Troubleshoot Microsoft Entra Connect objects and attributes | Microsoft Learn"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/troubleshoot/entra/entra-id/user-prov-sync/troubleshoot-aad-connect-objects-attributes"
    section: "Illustration source"
    date: "n.d."
---

## Overview

Effective permissions are the rights a particular principal actually obtains when the system evaluates a security descriptor against that principal's token and a requested access mask. They are an **effective** result, not a configured one. The ACEs stored in a [[dacl|DACL]] are inputs; they are not the answer by themselves. This page explains *how to determine* that result for a principal and why a literal reading of ACEs is unreliable. The canonical description of the evaluation algorithm itself — token plus descriptor plus requested rights, ACE ordering, NULL and empty DACLs, deny precedence, inheritance, ownership, AdminSDHolder, and verification — is [[permission-evaluation]].

## Why this exists

Two objects with visually identical ACL settings can produce different outcomes. One may have inherited ACEs that a console view collapses into a checkbox; another may be protected and ignore parent ACEs; a third may be evaluated with a token that lacks a resource-domain group or contains a deny-only SID. AD DS adds extended rights and property-set GUIDs, and resource objects add their own layers (for example, SMB share permissions plus filesystem permissions). Determination therefore requires gathering several kinds of evidence and evaluating them in the right context [Microsoft Learn: How to evaluate effective permissions for resources on remote computers](https://learn.microsoft.com/en-us/troubleshoot/windows-server/windows-security/access-checks-windows-apis-return-incorrect-results).

## Technical definition

`AccessCheck` receives a token, a security descriptor, a requested access mask, and optionally an object-type list and `PrincipalSelfSubstitute` parameter [Microsoft Learn: MS-DTYP Access Check Algorithm Pseudocode](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/4f1bbcbb-814a-4c70-a11e-2a5b8779a6f9). The result is a granted-access mask or a denial for the *specific request*. A conclusion about "full control" is only meaningful if the requested mask is defined: generic bits are mapped per object type, and AD DS never stores generic bits in its descriptors [Microsoft Learn: MS-ADTS Access Rights](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/990fb975-ab31-4bc1-8b75-5da132cd4584). `MAXIMUM_ALLOWED` mode evaluates all ACEs and returns the difference between allowed and denied bits, but Microsoft discourages relying on it for audits [Microsoft Learn: MS-DTYP Access Check Algorithm Pseudocode](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/4f1bbcbb-814a-4c70-a11e-2a5b8779a6f9). Request the concrete right you care about instead.

## The inputs that must be collected

| Input | Where it comes from | Why a configured ACL alone is insufficient |
|---|---|---|
| Stored descriptor | `nTSecurityDescriptor` for AD DS objects; resource-manager descriptor for files, registry keys, services | Contains control bits, ACE order, inherited copies, Owner Rights; SDDL reveals `P`, `AR`, `AI` [Microsoft Learn: Security Descriptor String Format](https://learn.microsoft.com/en-us/windows/win32/secauthz/security-descriptor-string-format) |
| Live token | Logon session; `whoami /groups` or `GetTokenInformation` | Token is a logon snapshot: SID history, logon-type SIDs, deny-only and disabled SIDs, privileges, integrity SID [Microsoft Learn: Access Tokens](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-tokens) |
| Group resolution | AD DS membership and computed `tokenGroups`; resource domain | Domain-local group membership is resource-domain scoped; cross-domain evaluation can miss it [Microsoft Learn: How to evaluate effective permissions for resources on remote computers](https://learn.microsoft.com/en-us/troubleshoot/windows-server/windows-security/access-checks-windows-apis-return-incorrect-results) |
| Requested rights | Operation being investigated | An extended right or property set depends on an `ObjectType` GUID, not just on a generic checkbox |
| Evaluation context | Machine or domain where the check runs | Remote Authz with S4U obtains a token relative to the administrative station, not the resource server [Microsoft Learn: How to evaluate effective permissions for resources on remote computers](https://learn.microsoft.com/en-us/troubleshoot/windows-server/windows-security/access-checks-windows-apis-return-incorrect-results) |

SID attributes matter in a way no ACL view shows: a SID without `SE_GROUP_ENABLED` is ignored for allow ACEs, while `SE_GROUP_USE_FOR_DENY_ONLY` makes deny ACEs apply but not allow ACEs [Microsoft Learn: SID Attributes in an Access Token](https://learn.microsoft.com/en-us/windows/win32/secauthz/sid-attributes-in-an-access-token). A restricted token triggers two checks that must both pass [Microsoft Learn: Restricted Tokens](https://learn.microsoft.com/en-us/windows/win32/secauthz/restricted-tokens). Owner rights, mandatory-integrity checks, and any applicable Central Access Policy can also change the outcome [Microsoft Learn: MS-DTYP Access Check Algorithm Pseudocode](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/4f1bbcbb-814a-4c70-a11e-2a5b8779a6f9).

**Figure: Inputs to an effective-access determination.**
```mermaid
flowchart LR
  A["Stored descriptor / SDDL"] --> D["Effective-access evaluation"]
  B["Live token: SIDs and attributes"] --> D
  C["Resource-aware context"] --> D
  D --> E["Specific requested right"]
  E --> F["Allow or deny result"]
```
The three inputs are independent evidence sources. A descriptor read from LDAP describes configuration; the token describes the principal's current security context; the evaluation context determines which group SIDs and policy layers are present. Only their combination yields a result. **Sources:** [Microsoft Learn: APIs for Working with Security Descriptors](https://learn.microsoft.com/en-us/windows/win32/ad/apis-for-working-with-security-descriptors), [Microsoft Learn: Access Tokens](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-tokens), [Microsoft Learn: How to evaluate effective permissions for resources on remote computers](https://learn.microsoft.com/en-us/troubleshoot/windows-server/windows-security/access-checks-windows-apis-return-incorrect-results).

## Determination procedure

1. Read the stored descriptor (`nTSecurityDescriptor` through ADSI/LDAP, or `Get-Acl` for a file) and render SDDL to see owner, control flags, and ACE order [Microsoft Learn: APIs for Working with Security Descriptors](https://learn.microsoft.com/en-us/windows/win32/ad/apis-for-working-with-security-descriptors).
2. Resolve AD DS GUIDs (`ObjectType`, `rightsGUID`) through `controlAccessRight` objects so the requested operation is identified correctly [Microsoft Learn: Control Access Rights (AD DS)](https://learn.microsoft.com/en-us/windows/win32/ad/control-access-rights).
3. Inspect the live token of the principal, including SID history, enabled/deny-only attributes, and integrity level — not just AD group membership [Microsoft Learn: SID Attributes in an Access Token](https://learn.microsoft.com/en-us/windows/win32/secauthz/sid-attributes-in-an-access-token).
4. Evaluate with a context that reflects the resource: Microsoft documents `AuthzInitializeRemoteResourceManager` with a resource-server handle, running the tool on a domain controller or resource server with the relevant naming context, using Access Control Assistance Operators, or setting `UseGroupRecursion = 1` where the required `TokenGroups` read and SAM RPC access exist [Microsoft Learn: How to evaluate effective permissions for resources on remote computers](https://learn.microsoft.com/en-us/troubleshoot/windows-server/windows-security/access-checks-windows-apis-return-incorrect-results).
5. For SMB resources, account for both share-level and filesystem-level permissions; Windows Server 2012 R2 added an Authz RPC interface that can evaluate relative to the resource server and display both layers [Microsoft Learn: How to evaluate effective permissions for resources on remote computers](https://learn.microsoft.com/en-us/troubleshoot/windows-server/windows-security/access-checks-windows-apis-return-incorrect-results).

## Common misconceptions

- **"The Effective Access tab is authoritative wherever it is run."** Remote S4U evaluation can omit resource-domain local groups; correctness depends on context [Microsoft Learn: How to evaluate effective permissions for resources on remote computers](https://learn.microsoft.com/en-us/troubleshoot/windows-server/windows-security/access-checks-windows-apis-return-incorrect-results).
- **"Configured ACEs are the effective permissions."** Inheritance, deny ordering, owner rights, disabled SIDs, SID history, and policy layers all intervene; an ACE list is a configuration view, not a result.
- **"One test proves access everywhere."** Tokens are local snapshots and privileges are local to each computer, so results must be tied to a machine and logon session [Microsoft Learn: Privileges](https://learn.microsoft.com/en-us/windows/win32/secauthz/privileges).

## Defensive relevance

Treat an effective-access result as observed evidence for one principal, one right, one object, and one context. Record the descriptor version, token SID set, and tool context so the result can be reproduced. Use [[acl-auditing]] for configuration review and [[effective-state-verification]] for comparison against observed state. Graph-derived relationships in BloodHound are modeled, not effective access; see [[bh-vs-effective-state]].

## Limitations — What this page does not tell you

This page does not restate the full access-check algorithm, does not define generic-right mapping tables, does not provide share-permission setup guidance, and does not assert an exact formula for combining share and NTFS permissions — Microsoft documents that both layers are evaluated but the opened source states the composition only in general terms. It does not evaluate any particular principal, and it does not replace testing the actual operation on the actual resource.

## Illustrations

![Advanced Security Settings with the Effective Access tab selected for an AD object](assets/img/ad-effective-access.png)

**Image source:** [Troubleshoot Microsoft Entra Connect objects and attributes | Microsoft Learn](https://learn.microsoft.com/en-us/troubleshoot/entra/entra-id/user-prov-sync/troubleshoot-aad-connect-objects-attributes) — Microsoft. Microsoft Learn documentation image; CC BY 4.0 with attribution to source page.

## Related concepts

Determination feeds on [[security-tokens]], [[dacl]] configuration, and [[file-folder-acls]] layers; the algorithm it invokes is [[permission-evaluation]].
