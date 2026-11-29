---
title: "Group Membership Resolution"
section: eval
slug: group-membership-resolution
aliases: ["Membership Resolution", "Token Group Expansion"]
summary: "Group membership resolution is the process that turns directory and local group records into the set of SIDs a security token carries into access checks — a point-in-time result, not a live directory query."
evidence: effective
related:
  - security-tokens
  - groups
  - group-membership-collection
  - permission-evaluation
  - group-scope-and-membership
  - kerberos-tickets
  - security-principals
refs:
  - title: "Active Directory Security Groups"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-groups"
    section: "Group scope table; nested groups; default groups"
    date: "2025-07-02"
  - title: "Access Tokens"
    author: "Microsoft (Win32 docs)"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/access-tokens"
    section: "Access token contents; primary and impersonation tokens"
    date: "2025-07-08"
  - title: "Security Principals"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-principals"
    section: "Accounts and security groups; authorization components"
    date: "2025-07-08"
  - title: "Group membership changes do not update over some VPN connections"
    author: "Microsoft Learn Support (kaushika-msft)"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-client/group-policy/group-membership-changes-not-updating-over-some-vpn-connections"
    section: "Cause; cached context; TGT details; GP reporting; resolution"
    date: "2026-02-12"
  - title: "[MS-PAC] KERB_VALIDATION_INFO"
    author: "Microsoft Open Specifications"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/69e86ccc-85e3-41b9-b514-7d969cd0ed73"
    section: "§2.5 structure fields"
    date: "2024-04-23"
  - title: "SharpHound Data Collection and Permissions"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md"
    section: "AD Structure; Local Groups; group membership"
    date: "n.d."
---

## Overview

Group membership resolution converts stored membership records into the group SIDs that appear in a [[security-tokens|security token]]. It is the bridge between the identity question path — [[users]] -> [[security-principals]] -> [[groups]] -> token — and [[permission-evaluation]], which compares those SIDs with ACE trustees. The result is **effective, point-in-time state**: changing a group's `member` attribute does not rewrite a token that already exists.

## Why this exists

A directory query can enumerate group membership, but access checks cannot perform a fresh recursive LDAP search on every file open. Windows therefore resolves membership when a security context is created and stores the resulting SIDs in the token [Microsoft Learn: Access Tokens — access token contents](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-tokens). This makes evaluation fast and deterministic, and it also creates the staleness that dominates membership troubleshooting.

## Technical definition

Resolution has three related but distinct outputs:

| Output | What it represents | Evidence type |
|---|---|---|
| Directory membership (`member`, `primaryGroupID`) | Stored relationship on the group/user object in AD DS | Source data / configured |
| Transitive "effective membership" | All groups reachable through nesting, as computed by a directory or graph tool | Derived / calculated |
| Token group SIDs | The SIDs captured for one logon, including special identities and local groups | Effective, observed at logon |

Only the third row is consumed by the SRM during an access check. The first two are inputs to it. [[group-membership-collection]] describes how a collector sees the first row; this page explains how it becomes the third.

## Architecture / where the information resides

Domain group objects and their links live in the AD DS domain partition and are queried over LDAP; local user accounts and local groups reside in SAM on each member computer [Microsoft Learn: Security Principals — accounts and security groups](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-principals). Domain controllers do not have a local SAM group set in the same sense: the Builtin container's groups are domain entities. Special identities (for example Everyone or Authenticated Users) are not stored as membership lists; the system adds their SIDs when a token is built [Microsoft Learn: Special Identity Groups — how they work](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-special-identities-groups).

For network authentication, group data can also travel inside the Kerberos [[kerberos-tickets|PAC]]: `KERB_VALIDATION_INFO` carries group membership fields produced by the KDC, and the service uses them when constructing the client's token [Microsoft Learn: [MS-PAC] KERB_VALIDATION_INFO](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/69e86ccc-85e3-41b9-b514-7d969cd0ed73). This is a snapshot of the KDC's view at ticket issuance, not a fresh directory read.

## How it works

1. **Authentication establishes identity.** LSA resolves the presented name to an account and obtains the account's SIDs; see [[identity-resolution]] and [[logon-sessions]].
2. **Scope rules constrain nesting.** [[group-scope-and-membership|Group scope]] determines what may be a member and where the group can be used. Global groups commonly hold accounts from one domain and are nested into Domain Local groups in the resource domain, which are then placed in resource ACLs. Universal groups are used across domains; distribution groups are not security-enabled and cannot grant access. Enterprise Admins' scope has varied with functional mode, so version-dependent claims must be verified [Microsoft Learn: Active Directory Security Groups — group scope table](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-groups).
3. **Nesting is expanded.** A group that contains another group contributes that group's SID to the token; expansion is recursive, and SID history can add former SIDs of migrated principals. Side attributes on token SIDs record which entries are enabled, deny-only or owner SIDs, and disabled or deny-only SIDs are treated differently at evaluation time [Microsoft Learn: SID Attributes in an Access Token](https://learn.microsoft.com/en-us/windows/win32/secauthz/sid-attributes-in-an-access-token).
4. **Local groups are added.** SAM membership on the target computer contributes local group SIDs; this is why a domain account can become a member of the built-in Administrators group on one host but not another. Domain Admins is a default member of that local group on domain-joined machines [Microsoft Learn: Active Directory Security Groups — default groups](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-groups).
5. **Privileges are added separately.** Rights from [[user-rights]] become token privileges with held/enabled state; they are not group SIDs, and privilege checks follow different rules [Microsoft Learn: Privileges — privilege state](https://learn.microsoft.com/en-us/windows/win32/secauthz/privileges).
6. **The token is frozen for that logon.** A membership change becomes visible when a new token is created. User changes generally require sign-out and sign-in; computer changes generally require a restart — a policy refresh alone does not rebuild tokens [Microsoft Learn: Group membership changes do not update over some VPN connections — resolution](https://learn.microsoft.com/en-us/troubleshoot/windows-client/group-policy/group-membership-changes-not-updating-over-some-vpn-connections).

**Figure: From stored membership to the SIDs used in an access check.**
```mermaid
flowchart TD
  A["AD group objects (member, scope)"] --> D["Token construction in LSA"]
  B["SAM local groups on this host"] --> D
  C["PAC group SIDs from logon ticket"] --> D
  D --> E["Recursive expansion + special identities"]
  E --> F["Token SIDs with attributes (enabled / deny-only)"]
  F --> G["ACE trustee comparison in SRM"]
  H["Directory change after logon"] -.-> I["Existing token unchanged"]
  I -.-> F
```
Solid arrows show the construction path; the dashed branch is the temporal limitation. The same directory membership can therefore produce different results on two hosts (different local groups) or at two times (different logon instants). ACE trustee comparison is described at [[permission-evaluation]]; this diagram stops at the token boundary.

**Sources:** [Microsoft Learn: Security Principals](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-principals); [Microsoft Learn: Active Directory Security Groups](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-groups); [Microsoft Learn: Access Tokens](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-tokens); [Microsoft Learn: [MS-PAC] KERB_VALIDATION_INFO](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-pac/69e86ccc-85e3-41b9-b514-7d969cd0ed73).

## Replication, caching and temporal influences

Directory changes reach other domain controllers through [[replication]], so the DC that answers a logon may still hold the old membership; this is an environment-specific timing question, not a property of group scope. On the client, a TGT carries group information current at its creation, and service ticket issuance uses the TGT rather than re-querying AD [Microsoft Learn: Group membership changes over VPN — Kerberos tickets](https://learn.microsoft.com/en-us/troubleshoot/windows-client/group-policy/group-membership-changes-not-updating-over-some-vpn-connections). Cached logon verifiers allow interactive sign-in without domain validation, which further decouples "logged on" from "current directory state" [Microsoft Learn: Cached domain logon information](https://learn.microsoft.com/en-us/troubleshoot/windows-server/user-profiles-and-logon/cached-domain-logon-information).

## Relationships with other components

[[groups]] defines what a group is; [[group-scope-and-membership]] defines nesting legality; [[security-tokens]] is the runtime container; [[permission-evaluation]] and [[effective-permissions]] consume the SIDs; [[group-membership-collection]] models directory-level relationships for BloodHound. [[policy-evaluation]] applies the same staleness rule to GPO security filtering, which is evaluated against the current token.

## Concrete example

An administrator adds a user to a security group in AD. Directory inspection immediately shows the new `member` link. The user's existing `whoami /groups` output does not contain the new SID because the token was built at sign-in. After sign-out and sign-in against a DC that has replicated the change, the SID appears and an ACE naming that group can match. If the user instead signs in from cached credentials while offline, the group change remains invisible in the token until a domain-connected logon rebuilds it [Microsoft Learn: whoami — /groups](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/whoami).

## Common misconceptions

- **"Nested membership shown by a graph tool is what the token contains."** BloodHound models directory-level membership; token caching, deny-only SIDs and identity mapping are not evaluated [SpecterOps: SharpHound Data Collection and Permissions](https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md).
- **"Group membership grants access by itself."** Membership supplies a SID; a security descriptor must still grant rights to that SID.
- **"A policy refresh updates membership."** The Group Policy reporting store can be stale and is not used to decide GPO applicability in the way a token is.
- **"All groups in the directory are usable everywhere."** Scope and trust rules constrain where a group can be nested and where its SID can be accepted.

## Defensive / administrative relevance

When validating a privilege change, inspect three layers separately: the stored membership on a named DC, the effective/observed token on the affected host (`whoami /all`, `/groups`), and ticket state where network authentication is involved. [[group-membership-auditing]] covers recurring review; [[configuration-drift]] covers the difference between intended and observed membership over time.

## Limitations — What this page does not tell you

This page does not enumerate every default group, describe the full Kerberos PAC layout, explain SID filtering or trust hardening in depth (see [[sid-filtering-and-trust-hardening]]), or provide a complete replication troubleshooting procedure. It does not tell you the token contents of any session you have not inspected, nor does it guarantee that a specific group change has replicated to a particular DC. Claims SID attributes and PAC fields are version- and configuration-dependent.

## Related concepts

[[security-tokens]], [[groups]], [[group-membership-collection]], [[permission-evaluation]], [[group-scope-and-membership]], [[kerberos-tickets]], [[security-principals]], [[effective-permissions]], [[user-rights]], [[policy-evaluation]], [[replication]], [[microsoft-diagnostic-tools|whoami]]
