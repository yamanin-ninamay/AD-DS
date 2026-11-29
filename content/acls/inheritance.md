---
title: "Inheritance"
section: acls
slug: inheritance
aliases: ["ACL Inheritance", "Inheritance Flags", "Protected DACL"]
summary: "ACL inheritance copies ACEs from a parent securable object to children according to ACE flags and descriptor control bits, producing effective and inherit-only copies."
evidence: configured
related:
  - security-descriptors
  - dacl
  - ace
  - permission-evaluation
  - ad-delegation
refs:
  - title: "ACE Inheritance"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/ace-inheritance"
    section: "Inheritance features; protected flags"
    date: "2021-01-07"
  - title: "ACE Inheritance Rules"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/ace-inheritance-rules"
    section: "Inheritance flag matrix; generic mapping; InheritedObjectType"
    date: "2025-03-12"
  - title: "SECURITY_DESCRIPTOR_CONTROL"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/security-descriptor-control"
    section: "Auto-inherit and protected control bits"
    date: "2025-03-12"
  - title: "SeSetSecurityDescriptorInfoEx"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-hardware/drivers/ddi/ntifs/nf-ntifs-sesetsecuritydescriptorinfoex"
    section: "Remarks"
    date: "n.d."
  - title: "Order of ACEs in a DACL"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/order-of-aces-in-a-dacl"
    section: "Preferred order; API append behavior"
    date: "2025-03-12"
---

## Overview

Inheritance propagates access control entries (ACEs) from a parent securable object to its children. Propagation is controlled by ACE header flags and descriptor control bits — not by display names or group scope. The same flags govern the [[dacl|DACL]] and [[sacl|SACL]] [Microsoft Learn: ACE inheritance](https://learn.microsoft.com/en-us/windows/win32/secauthz/ace-inheritance). Inheritance is **configured** state: it describes which ACEs a child holds. Whether a principal can perform an operation is resolved separately by [[permission-evaluation]].

## Why this exists

Without propagation, every object would need its own maintained ACL. One inheritable ACE on a container expresses a rule for a subtree. In Active Directory Domain Services (AD DS), delegation is implemented this way: an ACE on an organizational unit's `nTSecurityDescriptor` flows into child objects [Microsoft Learn: Delegation of Control in AD DS](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/delegation-control-wizard). A newly created file receives a default descriptor inherited from its parent directory [Microsoft Learn: File Security and Access Rights](https://learn.microsoft.com/en-us/windows/win32/fileio/file-security-and-access-rights).

## Technical definition

Four ACE header flags determine propagation, plus one marker flag on the resulting copy [Microsoft Learn: ACE inheritance rules](https://learn.microsoft.com/en-us/windows/win32/secauthz/ace-inheritance-rules):

| Flag | SDDL | Effect |
|---|---|---|
| `OBJECT_INHERIT_ACE` | `OI` | Propagate to noncontainer children |
| `CONTAINER_INHERIT_ACE` | `CI` | Propagate to container children |
| `NO_PROPAGATE_INHERIT_ACE` | `NP` | Do not propagate beyond the immediate children |
| `INHERIT_ONLY_ACE` | `IO` | The ACE affects descendants but not the object holding it |
| `INHERITED_ACE` | `ID` | Marks the copy as inherited rather than explicitly placed |

The rule matrix is asymmetric. `OI` alone gives noncontainers an effective ACE but containers an *inherit-only* copy (unless `NP` is set). `CI` alone affects containers only. `OI`+`CI` gives both effective ACEs, with containers remaining inheritable unless `NP`. No flag means no propagation; the rules apply to DACL and SACL alike [Microsoft Learn: ACE inheritance rules](https://learn.microsoft.com/en-us/windows/win32/secauthz/ace-inheritance-rules).

## Where the data lives and how propagation happens

For AD DS objects the parent descriptor is `nTSecurityDescriptor`; for files and registry keys it is held by the resource manager, not the directory. Control bits record inheritance state: `SE_DACL_AUTO_INHERIT_REQ` requests propagation to existing children, `SE_DACL_AUTO_INHERITED` records that it ran, and `SE_DACL_PROTECTED` / `SE_SACL_PROTECTED` block inheritance [Microsoft Learn: SECURITY_DESCRIPTOR_CONTROL](https://learn.microsoft.com/en-us/windows/win32/secauthz/security-descriptor-control). SDDL renders these as `AR`, `AI`, and `P`.

When an inherited ACE becomes **effective**, generic rights are mapped to the child's specific rights and generic trustees such as Creator Owner are substituted with concrete SIDs. An **inherit-only** copy retains unmapped information for the next generation, so a container can hold two copies of one parent ACE [Microsoft Learn: ACE inheritance rules](https://learn.microsoft.com/en-us/windows/win32/secauthz/ace-inheritance-rules). Object-specific ACEs add `InheritedObjectType` to restrict which child class inherits.

On a descriptor write, an unprotected object keeps inherited ACEs; a protected input discards the old descriptor and clears `INHERITED_ACE` bits [Microsoft Learn: SeSetSecurityDescriptorInfoEx](https://learn.microsoft.com/en-us/windows-hardware/drivers/ddi/ntifs/nf-ntifs-sesetsecuritydescriptorinfoex). In the child DACL, explicit ACEs precede inherited ones; inherited ACEs are ordered by generation, with deny before allow inside each generation [Microsoft Learn: Order of ACEs in a DACL](https://learn.microsoft.com/en-us/windows/win32/secauthz/order-of-aces-in-a-dacl).

## Concrete example

An ACE on a parent OU grants Read Property on user objects to a group, with `OI|CI|ID` and an `InheritedObjectType` for the user class. A child OU receives an effective and an inherit-only copy; user objects below receive an effective ACE; other classes do not inherit it. A protected child with `SE_DACL_PROTECTED` does not receive the ACE. Protected privileged principals are a special case: SDProp resets their descriptors from AdminSDHolder regardless of OU inheritance [Microsoft Learn: Appendix C — Protected Accounts and Groups](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/appendix-c--protected-accounts-and-groups-in-active-directory).

**Figure: Inheritance flow from a parent container to children.**
```mermaid
flowchart TD
  A["Parent container DACL<br/>ACE with OI / CI flags"] --> B{"Child type and flags"}
  B -->|"CI, container"| C["Effective ACE on child OU"]
  B -->|"OI, noncontainer"| D["Effective ACE on user object"]
  B -->|"IO, container"| E["Inherit-only copy"]
  B -->|"NP set"| F["Effective but not propagated"]
  C --> G["Protected boundary stops propagation"]
  D --> H["Ordered child DACL"]
  E --> H
  F --> H
  G --> H
```
One parent ACE produces an effective ACE (checked on the child) and an inherit-only copy (carries the rule further down). `ID` marks both as inherited; `P` marks protection. **Sources:** [Microsoft Learn: ACE inheritance rules](https://learn.microsoft.com/en-us/windows/win32/secauthz/ace-inheritance-rules), [Microsoft Learn: SECURITY_DESCRIPTOR_CONTROL](https://learn.microsoft.com/en-us/windows/win32/secauthz/security-descriptor-control), [Microsoft Learn: Order of ACEs in a DACL](https://learn.microsoft.com/en-us/windows/win32/secauthz/order-of-aces-in-a-dacl).

## Common misconceptions

- **"Inherited ACEs can be edited in place."** An unprotected descriptor preserves inherited ACEs; changing the parent or protecting the child (which clears `INHERITED_ACE`) is required [Microsoft Learn: SeSetSecurityDescriptorInfoEx](https://learn.microsoft.com/en-us/windows-hardware/drivers/ddi/ntifs/nf-ntifs-sesetsecuritydescriptorinfoex).
- **"Inheritance means the principal has effective access."** Inheritance only places ACEs on a child; token SIDs, deny ordering, owner rights, and privileges still decide the outcome in [[permission-evaluation]].

## Defensive relevance and verification

Read SDDL and inspect `P`, `AR`, `AI`, ACE order, and the `ID` marker; compare parent and child descriptors rather than trusting checkboxes. AD DS descriptors can be read via ADSI or LDAP [Microsoft Learn: APIs for Working with Security Descriptors](https://learn.microsoft.com/en-us/windows/win32/ad/apis-for-working-with-security-descriptors); `Get-Acl` serves files. Also check `adminCount`, since stale protection leaves an object without SDProp updates or parent inheritance [Microsoft Learn: Reducing the Active Directory Attack Surface](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/reducing-the-active-directory-attack-surface). See [[acl-auditing]].

## Limitations — What this page does not tell you

This page does not calculate effective access for any principal, does not cover Group Policy inheritance (a distinct mechanism), does not describe how share and filesystem layers combine, and does not explain conditional-ACE evaluation in detail. It also does not enumerate the full set of protected principals or version-specific differences in auto-inheritance behavior.

## Related concepts

Inheritance is one input to [[effective-permissions]] and to [[ad-delegation]]; it depends on [[ace]] flags inside [[security-descriptors]].
