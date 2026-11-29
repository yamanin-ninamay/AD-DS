---
title: "Security Principals"
section: directory
slug: security-principals
aliases: ["Principal", "Account", "Special Identity"]
summary: "A security principal is an entity — user, group, computer, service account or special identity — that can be authenticated and can appear as a trustee in an ACL; its authorization identity in Windows is a SID."
evidence: configured
related:
  - sids
  - groups
  - users
  - computers
  - service-accounts
  - authentication-fundamentals
  - security-descriptors
  - builtin-privileged-groups
refs:
  - title: "Security Identifiers (Windows Server)"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-identifiers"
    section: "What are SIDs; SID architecture; RID allocation; SID history; well-known SIDs"
    date: "2025-06-26"
  - title: "Special Identity Groups"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-special-identities-groups"
    section: "How special identity groups work; Everyone; Owner Rights; Principal Self; Creator Owner/Group"
    date: "2025-07-08"
  - title: "Active Directory Security Groups"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-groups"
    section: "Security vs distribution groups; group scope table; default groups"
    date: "2025-07-02"
  - title: "Access Tokens"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/access-tokens"
    section: "Access token contents; token creation at logon"
    date: "2025-07-08"
  - title: "Well-known SIDs"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/well-known-sids"
    section: "Universal and Windows SID tables; integrity-level RIDs"
    date: "2024-11-25"
---

## Overview

A **security principal** is an entity that can be authenticated and can be named as a trustee in an access-control entry: a user, a group, a computer, a service account, or a special identity supplied by the operating system. In Windows and AD DS the authorization identity is not the display name but a **SID** ([[sids]]); access checks match SIDs in a token against SIDs in an object's [[security-descriptors|DACL]] [Microsoft Learn: Security Identifiers (Windows Server)](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-identifiers).

This page is the canonical home for the *category* "security principal". It defines the kinds, where their identity data lives and how those identities reach an access check. It deliberately does not repeat the mechanics covered by the dedicated pages it links to.

## Why this exists

AD DS needs one authorization vocabulary that works across interactive logon, services, batch jobs and network access. A SID is a stable, non-reused identifier issued by an authority — a DC for domain principals, LSA/local SAM for local accounts — and stored in a security database. SIDs appear in three places: an object's security descriptor (owner and primary group), ACEs (trustee) and access tokens (user and group identities) [Microsoft Learn: Security Identifiers (Win32)](https://learn.microsoft.com/en-us/windows/win32/secauthz/security-identifiers).

## Technical definition

For domain principals, the SID is stored in `objectSid` on the User/Group object in AD DS; for local principals it is held in a protected area of the local registry. Its string form is `S-R-X-Y1-…-Yn`, where the leading subauthorities form the domain identifier and the final subauthority is the RID. RID uniqueness in a domain is maintained by the RID master FSMO allocating blocks to DCs, each used once [Microsoft Learn: Security Identifiers (Windows Server)](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-identifiers).

Domain SIDs therefore look like `S-1-5-21-<domain>-<RID>`; built-in groups use `S-1-5-32-<RID>` and are local in scope, though on DCs they are effectively domain-wide. The built-in privileged groups and Protected Users are described in [[builtin-privileged-groups]]. Well-known SIDs such as `S-1-1-0` (Everyone), `S-1-5-11` (Authenticated Users), `S-1-5-10` (Principal Self), `S-1-3-0` (Creator Owner), `S-1-3-1` (Creator Group), `S-1-3-4` (Owner Rights) and the `S-1-16-*` integrity levels are defined by the OS rather than issued per account [Microsoft Learn: Well-known SIDs](https://learn.microsoft.com/en-us/windows/win32/secauthz/well-known-sids).

## The kinds of principal

| Kind | Canonical page | What is distinct here |
|---|---|---|
| User | [[users]] | An interactive/service identity with credentials and a `userPrincipalName`/`sAMAccountName`. |
| Group | [[groups]] | A container of principals; only security-enabled groups appear in DACLs. Scope and nesting rules are in [[group-scope-and-membership]]. |
| Computer | [[computers]] | A domain account representing a machine; its credentials and SPNs are covered there. |
| Service account | [[service-accounts]] | An account used by a service; managed variants in [[managed-service-accounts]]. |
| Special identity | [[security-principals]] (this page) | Membership decided by the OS at sign-in or access time, not stored as group membership. |

Special identity groups are not modifiable: Interactive, Network, Batch, Service, Anonymous Logon, Authenticated Users and Everyone are assigned by the system, and group scopes do not apply to them [Microsoft Learn: Special Identity Groups](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-special-identities-groups). Creator Owner and Creator Group are placeholders in inheritable ACEs; at inheritance the system substitutes the creator's SID or the creator's primary group SID. Principal Self is substituted at access-check time with the SID of the principal represented by the AD object — the way a schema default security descriptor expresses "the object's own principal" — and Owner Rights can suppress the owner's implicit rights.

## Architecture / where the information resides

**Figure: From principal objects to a SID set in an access check.**

```mermaid
flowchart TD
    DOM["Domain NC: User / Group / Computer objects"] --> OSID["objectSid = domain SID + RID"]
    DOM --> HIST["sIDHistory: former SIDs"]
    DOM --> MEM["member / memberOf links"]
    BUILT["CN=Builtin and well-known SIDs"] --> SIDSET["SID set"]
    OSID --> SIDSET
    HIST --> SIDSET
    MEM --> SIDSET
    SPECIAL["Special identities from logon type"] --> SIDSET
    AUTH["Authentication service"] --> SIDSET
    SIDSET --> TOKEN["Access token at logon"]
    TOKEN --> CHECK["Access check vs object DACL"]
```

The diagram separates *stored* directory data (`objectSid`, `sIDHistory`, group links), *OS-determined* data (special identities, built-in SIDs) and the *runtime* token that the access check actually consumes. Related internal pages: [[security-tokens]], [[sids]], [[ace]].

**Sources:** [Microsoft Learn: Security Identifiers (Windows Server)](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-identifiers); [Microsoft Learn: Access Tokens](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-tokens); [Microsoft Learn: Special Identity Groups](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-special-identities-groups).

## How it works

At authentication the domain service returns the principal's current SID, all SIDs from `sIDHistory`, and group SIDs; these become the token's authorization context. The token also receives SIDs for the logon type (Interactive, Network, Batch, Service), a logon-session SID, privileges and an integrity SID [Microsoft Learn: Access Tokens](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-tokens). Because the token is a snapshot created at logon, later group-membership changes do not automatically update it; a new token is generally required.

A **security group** is a principal used to assign user rights and permissions; a distribution group is not security-enabled and cannot appear in a DACL [Microsoft Learn: Active Directory Security Groups](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-groups). Assigning a principal to a group grants the rights and permissions assigned to that group — but see [[group-membership-resolution]] and [[permission-evaluation]] for how membership becomes an evaluated result.

## Concrete example

After a migration, a user object has `objectSid = S-1-5-21-A-1101` and `sIDHistory` containing `S-1-5-21-B-2202`. At logon both SIDs enter the token, so a resource ACL in the source domain that names `S-1-5-21-B-2202` can still grant access. This is an authorization bridge and an audit concern; see [[sid-history]] for its mechanics and trust-side controls [Microsoft Learn: Security Identifiers (Windows Server)](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-identifiers).

## Common misconceptions

- **"An account name is the identity in an ACL."** ACEs store SIDs; names are localizable and well-known SID names vary by language, so tools should construct SIDs from constants rather than parse names.
- **"AD membership equals effective access."** The evaluated token may differ because of SID history, deny-only SIDs, group scope and restrictions; [[effective-permissions]] covers the distinction.

## Defensive / administrative relevance

Audit keyed on SIDs, and verify the *live* token (`whoami /groups` or `GetTokenInformation`) plus `objectSid`/`sIDHistory` on the account. Group-membership and privilege state must be checked per machine for local scope; see [[user-rights]]. Protected groups are a special case handled in [[groups]].

**Version-dependent behavior:** Windows 2000 and earlier included Anonymous Logon in Everyone; Windows Server 2003 and later exclude it by default (controlled by `everyoneincludesanonymous`). `sIDHistory` is system-only in Windows 2000 but not from Windows Server 2003 onward. Verify these defaults in the target environment rather than assuming them [Microsoft Learn: Special Identity Groups](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-special-identities-groups) [Microsoft Learn: SID-History attribute](https://learn.microsoft.com/en-us/windows/win32/adschema/a-sidhistory).

## Verification and investigation

Read `objectSid` and `sIDHistory` via [[powershell-ad]], resolve group links through [[groups]], inspect the current token, and correlate with the `controlAccessRight` and DACL entries on the target object. For authentication context, start from [[authentication-fundamentals]].

## Limitations — What this page does not tell you

This page does **not** specify SID string parsing algorithms, RID allocation internals, group scope/nesting rules, password or credential mechanics, Kerberos/NTLM flows, or the access-check algorithm. Those live in [[sids]], [[group-scope-and-membership]], [[users]], [[computers]], [[service-accounts]], [[authentication-fundamentals]] and [[permission-evaluation]]. It does not enumerate every well-known SID.

## Related concepts

- [[sids]] — SID structure and uses
- [[groups]] — group objects and security-enabled groups
- [[users]] — user accounts
- [[computers]] — computer accounts
- [[service-accounts]] — service and managed service accounts
- [[authentication-fundamentals]] — how identity is proved
- [[security-descriptors]] — owner, primary group, DACL and SACL
