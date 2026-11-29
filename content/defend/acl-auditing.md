---
title: "ACL Auditing"
section: defend
slug: acl-auditing
aliases: ["Permission Audit"]
summary: "Auditing ACLs means separating the raw security descriptor actually stored on an object from the calculated effective permissions for a principal, and knowing which interface shows each."
related:
  - effective-permissions
  - security-descriptors
  - ad-acls
  - permission-evaluation
  - delegation-auditing
refs:
  - title: "Dsacls"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/cc771151(v=ws.11)"
    section: "Purpose; /A; permission statements; output not sorted"
    date: "2016-08-31"
  - title: "Get-Acl"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.security/get-acl?view=powershell-7.6"
    section: "Description; SDDL; Audit; Notes"
    date: "2024-01-18"
  - title: "Security Descriptor Definition Language"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/security-descriptor-definition-language"
    section: "Overview"
    date: "2025-07-08"
  - title: "How Security Descriptors are Set on New Directory Objects"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/ad/how-security-descriptors-are-set-on-new-directory-objects"
    section: "DACL/SACL construction precedence; owner rules"
    date: "2018-05-31"
  - title: "Troubleshoot password writeback access rights and permissions"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/troubleshoot/entra/entra-id/user-prov-sync/password-writeback-access-rights-permissions"
    section: "ADUC Effective Permissions; dsacls; Get-Acl to XML; preferred DC"
    date: "2022-06-02"
  - title: "Access control lists"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/access-control-lists"
    section: "DACLs and SACLs; NULL vs empty DACL"
    date: "n.d."
---

## Overview

An ACL audit establishes the access-control configuration that is actually stored on a securable object, then — separately — what a chosen principal can actually access. The two answers come from different evidence layers and must not be conflated. [[security-descriptors]] are the **configured** source data; [[effective-permissions]] are a **calculated** result; the live [[security-tokens|access token]] is **observed**. This page follows the evidence-source map for the ACL domain.

## Where the data lives and how it works

For AD objects the descriptor is the `nTSecurityDescriptor` attribute, holding owner, primary group, DACL (authorization) and SACL (auditing), often expressed as SDDL [Microsoft Learn: Security Descriptor Definition Language](https://learn.microsoft.com/en-us/windows/win32/secauthz/security-descriptor-definition-language). New objects receive DACLs by a defined precedence: an explicit descriptor (with inheritable ACEs merged from the parent unless `SE_DACL_PROTECTED` is set), then `classSchema` default DACL, then the creator token's default DACL, then no DACL [Microsoft Learn: How Security Descriptors are Set on New Directory Objects](https://learn.microsoft.com/en-us/windows/win32/ad/how-security-descriptors-are-set-on-new-directory-objects).

To read the **raw stored descriptor**, `dsacls "<DN>" /A` dumps ACEs plus owner and auditing information and can target a remote DC; it is the documented command-line equivalent of the ADUC Security tab [Microsoft Learn: Dsacls](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/cc771151(v=ws.11)). `Get-Acl` returns a descriptor object whose `Sddl` property contains all descriptor information in storable, parseable form, and with the AD provider it can be exported to XML for offline comparison [Microsoft Learn: Get-Acl](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.security/get-acl?view=powershell-7.6).

To read **calculated access**, ADUC Advanced Security Settings -> Effective Permissions computes rights for a *selected principal on that one object* [Microsoft Learn: Troubleshoot password writeback access rights and permissions — ADUC Effective Permissions](https://learn.microsoft.com/en-us/troubleshoot/entra/entra-id/user-prov-sync/password-writeback-access-rights-permissions). [[permission-evaluation]] describes the access-check algorithm that produces this result.

**Figure: Stored descriptor versus calculated access.**
```mermaid
flowchart TD
  A[nTSecurityDescriptor] --> B[Explicit ACEs and inherited ACEs]
  B --> C[dsacls or Get-Acl SDDL: stored view]
  B --> D{Effective Permissions view: selected principal}
  E[Principal token groups] --> D
  D --> F[Calculated rights on this object only]
  G[Live logon token] --> H[Observed access now]
```
The stored view (C) shows what is configured; the calculated view (F) combines the descriptor with a principal's group SIDs; the observed view (H) depends on a token fixed at logon. The three are distinct outputs, not three labels for one fact.

**Sources:** [Microsoft Learn: Dsacls](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/cc771151(v=ws.11)); [Microsoft Learn: Get-Acl](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.security/get-acl?view=powershell-7.6); [Microsoft Learn: How Security Descriptors are Set on New Directory Objects](https://learn.microsoft.com/en-us/windows/win32/ad/how-security-descriptors-are-set-on-new-directory-objects).

## Misconceptions and limitations

- **Raw ACL ≠ effective access.** A stored ACE is configured intent; [[permission-evaluation]] decides allow or deny from the ACE order, the token and the requested rights.
- **Absence is permissive, empty is restrictive.** No DACL grants everyone full access; a DACL with zero ACEs denies everyone [Microsoft Learn: Access control lists](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-control-lists).
- **`dsacls` output is not sorted**, which Microsoft notes makes it unsuitable for comparing permissions between objects [Microsoft Learn: Troubleshoot password writeback access rights and permissions — command prompt method](https://learn.microsoft.com/en-us/troubleshoot/entra/entra-id/user-prov-sync/password-writeback-access-rights-permissions).
- **"Allow" in the Effective Permissions tab is not what the user can do right now** — the live token was built at logon and does not retroactively change with group membership [Microsoft Learn: Group membership changes do not update over some VPN connections](https://learn.microsoft.com/en-us/troubleshoot/windows-client/group-policy/group-membership-changes-not-updating-over-some-vpn-connections).
- **Protected objects may be reset.** SDProp runs on the PDC emulator by default and resets protected-object ACLs to match AdminSDHolder; `adminCount` residue can later block inheritance — see [[admin-sdholder-and-protected-objects]] and [[delegation-auditing]].

## Verification / defensive relevance

Pin the query to a named DC (for example the ADUC preferred DC) because ACL changes replicate like any other directory change. Capture raw descriptors (SDDL or XML) for offline diffing rather than relying on unsorted text, and repeat Effective Permissions across the relevant objects and principals — it is a per-object, per-principal calculation.

## Limitations — What this page does not tell you

This page does not document the ADUC effective-permissions calculation formula (Microsoft demonstrates the procedure but does not publish the algorithm), does not enumerate every extended right or GUID, and does not report on file, registry or service resource ACLs, which live in [[file-folder-acls]], [[registry-acls]] and [[service-acls]]. It cannot tell you what a running session can access; that requires the live token, not a descriptor.

## Related concepts

[[effective-permissions]], [[security-descriptors]], [[ad-acls]], [[permission-evaluation]], [[delegation-auditing]], [[dacl]], [[sacl]], [[ace]], [[inheritance]], [[admin-sdholder-and-protected-objects]]
