---
title: "Security Descriptors"
section: acls
slug: security-descriptors
aliases: ["Security Descriptor", "SD", "SDDL"]
summary: "The security descriptor is the structure that carries an object's owner, primary group, DACL, SACL and control bits; this page explains its binary layout, SDDL projection and storage in AD DS."
evidence: configured
related:
  - dacl
  - sacl
  - ace
  - acl-fundamentals
  - inheritance
refs:
  - title: "Security Descriptors"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/security-descriptors"
    section: "Components; working with descriptors"
    date: "2025-07-08; updated 2025-07-10"
  - title: "SECURITY_DESCRIPTOR_CONTROL"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/security-descriptor-control"
    section: "Full control-bit table"
    date: "2018-05-31; updated 2025-03-12"
  - title: "MS-DTYP 2.4.6 SECURITY_DESCRIPTOR"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/7d4dac05-9cef-4563-a058-f108abecce1d"
    section: "Self-relative layout; Control bit table"
    date: "Updated 2024-10-30"
  - title: "Security Descriptor String Format"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/security-descriptor-string-format"
    section: "O:/G:/D:/S: format; flag encoding; empty ACL"
    date: "2025-07-08; updated 2025-07-10"
  - title: "APIs for Working with Security Descriptors"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/ad/apis-for-working-with-security-descriptors"
    section: "nTSecurityDescriptor; ADSI vs raw descriptor"
    date: "2018-05-31; updated 2025-03-11"
  - title: "SeSetSecurityDescriptorInfoEx"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-hardware/drivers/ddi/ntifs/nf-ntifs-sesetsecuritydescriptorinfoex"
    section: "AutoInheritFlags; Remarks"
    date: "n.d."
---

## Overview

A security descriptor (SD) is the data structure that holds all security information attached to a securable object: an owner SID, a primary group SID, a DACL, a SACL and a set of control bits [Microsoft Learn: Security Descriptors](https://learn.microsoft.com/en-us/windows/win32/secauthz/security-descriptors). It is the **configured** authorization state of the object — the input to an access check, not the result of one. The same structure is used for AD DS objects, files, registry keys, services and other securable objects; only the object-specific rights and the storage location differ.

## Why this exists

Authorization needs a single carrier for several independent facts: who owns the object, which principals are allowed or denied which rights, which attempts should be audited, and how inherited policy is to be treated. Packing these into one structure lets the resource manager hand a uniform input to the access-check algorithm, and lets the same management APIs operate across different object namespaces [Microsoft Learn: How Access Control Works in AD DS](https://learn.microsoft.com/en-us/windows/win32/ad/how-access-control-works-in-active-directory-domain-services).

## Technical definition

Windows defines two representations. In the **absolute** form, fields point to separately allocated structures. In the **self-relative** form, the descriptor is a contiguous block whose fields contain byte offsets; this is the form required for transport and persistent storage. The MS-DTYP self-relative layout begins with `Revision`, `Sbz1`, `Control`, `OffsetOwner`, `OffsetGroup`, `OffsetSacl` and `OffsetDacl`, followed by the variable-length owner SID, group SID, SACL and DACL [Microsoft Open Specs: MS-DTYP 2.4.6 SECURITY_DESCRIPTOR](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/7d4dac05-9cef-4563-a058-f108abecce1d). Offsets of zero mean the corresponding component is absent.

The control bits are semantically significant, not bookkeeping:

| Control bit | Operational meaning |
|---|---|
| `SE_DACL_PRESENT` / `SE_SACL_PRESENT` | Whether an ACL is present; an absent DACL grants all access |
| `SE_DACL_PROTECTED` / `SE_SACL_PROTECTED` | Inherited ACEs are blocked (the ACL editor's "block inheritance") |
| `SE_DACL_AUTO_INHERIT_REQ` / `SE_DACL_AUTO_INHERITED` | Auto-propagation requested / already applied (Windows 2000+) |
| `SE_DACL_DEFAULTED` / `SE_SACL_DEFAULTED` | ACL was supplied by a default mechanism rather than explicitly set |
| `SE_OWNER_DEFAULTED`, `SE_SELF_RELATIVE`, `SE_RM_CONTROL_VALID` | Defaulted owner, self-relative encoding, resource-manager-specific validity |

[Microsoft Learn: SECURITY_DESCRIPTOR_CONTROL](https://learn.microsoft.com/en-us/windows/win32/secauthz/security-descriptor-control) [Microsoft Open Specs: MS-DTYP 2.4.6](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/7d4dac05-9cef-4563-a058-f108abecce1d). The distinction between `SE_DACL_AUTO_INHERIT_REQ` and `SE_DACL_AUTO_INHERITED` is version-dependent: Windows 2000 and later use these to distinguish auto-propagated ACLs from older NT4-style ACLs.

## Architecture / where the information resides

For an AD DS object, the descriptor is the value of the `nTSecurityDescriptor` attribute on that object; it can be read through ADSI (`IADs::Get` with `IADsSecurityDescriptor`) or as a raw `SECURITY_DESCRIPTOR` via `IDirectoryObject::GetObjectAttributes` [Microsoft Learn: APIs for Working with Security Descriptors](https://learn.microsoft.com/en-us/windows/win32/ad/apis-for-working-with-security-descriptors). It replicates with the directory database. For a file or registry key, the descriptor is stored by the resource manager on the local machine — it is *not* copied into AD DS. The distinction matters: reading an AD object's descriptor tells you about directory access, not about who can open a file on a member server.

## How it works: writing a descriptor

When a new descriptor is applied, the system computes the resulting ACLs rather than blindly replacing them. For an unprotected descriptor, inherited ACEs from the existing descriptor are preserved and non-inherited ACEs are taken from the input; for a protected descriptor, the previous descriptor is ignored and `INHERITED_ACE` flags are cleared, so ACL editors represent the former inherited entries as explicit ones [Microsoft Learn: SeSetSecurityDescriptorInfoEx](https://learn.microsoft.com/en-us/windows-hardware/drivers/ddi/ntifs/nf-ntifs-sesetsecuritydescriptorinfoex). `SE_DACL_AUTO_INHERIT_REQ` requests propagation to existing children, after which `SE_DACL_AUTO_INHERITED` is set on the object and its children [Microsoft Learn: ACE Inheritance](https://learn.microsoft.com/en-us/windows/win32/secauthz/ace-inheritance). Inheritance rules are covered canonically on [[inheritance]].

## SDDL projection

Security Descriptor Definition Language (SDDL) is a textual serialization: `O:` owner, `G:` primary group, `D:` DACL, `S:` SACL, followed by flags such as `P` (protected), `AR` (auto-inherit requested) and `AI` (auto-inherited), then parenthesized ACE strings [Microsoft Learn: Security Descriptor String Format](https://learn.microsoft.com/en-us/windows/win32/secauthz/security-descriptor-string-format). An empty ACL is expressed as `D:` with no ACE entries; SDDL does not directly represent a NULL ACL, and `SE_DACL_PRESENT` is inferred from the presence of the `D:` section. Some tokens are version-dependent: `NO_ACCESS_CONTROL` is unavailable on Windows Server 2003/Vista/2008 and earlier, and `ML`, `XA`/`XD`, `RA`/`SP` and `FL` ACE types appeared in later releases [Microsoft Learn: Security Descriptor String Format](https://learn.microsoft.com/en-us/windows/win32/secauthz/security-descriptor-string-format) [Microsoft Learn: ACE Strings](https://learn.microsoft.com/en-us/windows/win32/secauthz/ace-strings).

## Diagram

**Figure: Security descriptor anatomy and its SDDL projection.**

```mermaid
flowchart TD
    SD["SECURITY_DESCRIPTOR<br/>Revision / Control / offsets"] -> O["Owner SID"]
    SD -> G["Primary group SID"]
    SD -> C["Control bits: P, AR, AI, DEFAULTED"]
    SD -> D["DACL (ordered ACEs)"]
    SD -> S["SACL (audit, label, CAP)"]
    D -> E["ACE: SID + mask + flags"]
    SD -.serialized as.-> T["SDDL: O:...G:...D:PAI(...)S:AI(...)"]
```

The diagram separates the binary structure from its textual projection. Control bits qualify the ACLs: `P` marks protection from inheritance, `AR`/`AI` mark auto-inheritance requested/applied, and `DEFAULTED` indicates a default rather than explicit source. The SDDL string is a rendering of the same descriptor, not an independent policy store.

**Sources:** [Microsoft Open Specs: MS-DTYP 2.4.6 SECURITY_DESCRIPTOR](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/7d4dac05-9cef-4563-a058-f108abecce1d); [Microsoft Learn: SECURITY_DESCRIPTOR_CONTROL](https://learn.microsoft.com/en-us/windows/win32/secauthz/security-descriptor-control); [Microsoft Learn: Security Descriptor String Format](https://learn.microsoft.com/en-us/windows/win32/secauthz/security-descriptor-string-format).

## Concrete example

Reading an AD object's `nTSecurityDescriptor` as SDDL might show `D:PAI(A;CI;RP;;;S-1-5-21-...)` — an explicit ACE granting Read Property to a principal with container inheritance, on a DACL that is protected and auto-inherited. The `P` flag tells the analyst that parent ACEs are not flowing into this object; the `AI` flag tells them auto-propagation has been applied. Those facts are **configured** data. Whether a given token actually obtains read access depends on the access check described on [[permission-evaluation]].

## Common misconceptions

- **"SDDL is a separate permissions database."** It is a string encoding of a descriptor, used for display and programmatic input [Microsoft Learn: Security Descriptor String Format](https://learn.microsoft.com/en-us/windows/win32/secauthz/security-descriptor-string-format).
- **"An empty `D:` section means everyone is denied."** It means an empty, present DACL; an *absent* DACL is the case that grants all access [Microsoft Learn: Null DACLs and Empty DACLs](https://learn.microsoft.com/en-us/windows/win32/secauthz/null-dacls-and-empty-dacls).
- **"The owner has unrestricted power over the object."** Ownership carries implied `READ_CONTROL` and `WRITE_DAC` in the access-check algorithm, not blanket access; an Owner Rights SID can suppress those implied rights [Microsoft Open Specs: MS-DTYP Access Check Pseudocode](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/4f1bbcbb-814a-4c70-a11e-2a5b8779a6f9).

## Defensive / administrative relevance and verification

Compare SDDL control flags with the expected baseline: unexpected `P` flags break inheritance from an OU, unexpected `DEFAULTED` flags can reveal a descriptor produced by a default rather than a deliberate delegation, and SACL changes affect auditing rather than access [Microsoft Learn: SECURITY_DESCRIPTOR_CONTROL](https://learn.microsoft.com/en-us/windows/win32/secauthz/security-descriptor-control). Descriptors are best read via ADSI/`Get-Acl` and compared as raw data; see [[adsi-edit]], [[acl-auditing]], [[ad-acls]].

## Limitations — What this page does not tell you

This page does not evaluate any access request, does not enumerate ACE types or access-mask constants, and does not document the internal AD object-type checking rules. It does not tell you the descriptor of a specific object, whether a group's membership is present in a live token, or how AdminSDHolder/SDProp may overwrite a protected principal's descriptor; see [[ad-delegation]] and [[permission-evaluation]]. The self-relative layout described here is the wire/storage form; in-memory absolute descriptors are laid out differently.

## Related concepts

[[acl-fundamentals]] · [[dacl]] · [[sacl]] · [[ace]] · [[inheritance]] · [[ad-acls]] · [[permission-evaluation]]
