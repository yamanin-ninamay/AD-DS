---
title: "SIDs"
section: windows
slug: sids
aliases: ["Security Identifier", "SID", "Well-known SID"]
summary: "A SID is the immutable identifier carried in tokens and ACEs; this page covers well-known and special-identity SIDs, where they are stored, and how placeholder SIDs are resolved during evaluation."
related:
  - security-principals
  - security-tokens
  - sid-history
  - groups
  - permission-evaluation
  - windows-security-architecture
refs:
  - title: "Security Principals"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-principals"
    section: "Security identifiers; Accounts and security groups; Access tokens"
    date: "2025-07-08"
  - title: "Special Identity Groups"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-special-identities-groups"
    section: "How special identity groups work; Default special identity groups; Creator Owner; Principal Self; Owner Rights"
    date: "2025-07-08"
  - title: "Access Tokens"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/access-tokens"
    section: "Access token contents"
    date: "2025-07-08"
  - title: "Active Directory Security Groups"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-groups"
    section: "Group scope; Default security groups"
    date: "2025-07-02"
  - title: "whoami"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/whoami"
    section: "Parameters (/all, /groups)"
    date: "2025-05-23"
---

## Overview

A security identifier (SID) is the unique, immutable identifier assigned to a security principal and used inside tokens and ACEs instead of a display name. Canonical coverage of principals themselves is at [[security-principals]]; this page covers SID mechanics: well-known values, special identities, storage locations and the placeholder SIDs resolved at access-check time.

## Why this exists

Names change; identifiers must not. Renaming an account does not change its SID, so an ACE that names the SID continues to match after a rename. Conversely, deleting and recreating an account with the same name produces a different SID and does not inherit the old ACEs. [[sid-history]] documents the deliberate exception where former SIDs are carried on an attribute for migrated principals.

## Technical definition

**Well-known SIDs** have constant values across operating systems and identify generic users and groups. **Special identities** are groups whose membership is assigned by the operating system according to context; they cannot be viewed or modified as ordinary groups [Microsoft Learn: Special Identity Groups — How they work](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-special-identities-groups). Examples documented by Microsoft include Everyone (`S-1-1-0`), Network (`S-1-5-2`), Batch (`S-1-5-3`), Interactive (`S-1-5-4`), Service (`S-1-5-6`), Anonymous Logon (`S-1-5-7`), Authenticated Users (`S-1-5-11`), Remote Interactive Logon (`S-1-5-14`, a subset of Interactive), LocalSystem (`S-1-5-18`), LocalService (`S-1-5-19`) and NetworkService (`S-1-5-20`) [Microsoft Learn: Special Identity Groups — default identities](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-special-identities-groups).

These values encode *how* or *where* a principal authenticated. They are usable in user-rights assignments, ACLs and audit filters, but their membership is computed rather than administered.

## Where the data lives

Domain principals are AD DS objects; local principals live in the local SAM database. Well-known identities appear as Foreign Security Principal objects under `CN=WellKnown Security Principals,CN=Configuration,<forestRootDomain>`, with some groups in `CN=Users` [Microsoft Learn: Security Principals — Accounts and security groups](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-principals). Note that this is directory metadata about the identity; the effective membership of a special identity is established at logon and carried in the [[security-tokens|token]] [Microsoft Learn: Security Principals — Access tokens](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-principals).

## How it works

At sign-in, authentication yields the user SID plus a list of group SIDs, and LSA builds the token from these plus local policy rights [Microsoft Learn: Security Principals — Access tokens](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-principals). Both tokens and ACEs therefore carry SIDs, which is how authentication output feeds [[permission-evaluation]].

Some SIDs are placeholders substituted at evaluation time rather than fixed token members:

- **Creator Owner / Creator Group** are replaced by the owner SID and primary-group SID on inherited ACEs.
- **Principal Self** is replaced by the SID of the principal represented by the AD object.
- **Owner Rights**, when present in an ACE, suppresses the owner's implicit `READ_CONTROL` and `WRITE_DAC` rights [Microsoft Learn: Special Identity Groups — Creator Owner, Principal Self, Owner Rights](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-special-identities-groups).

## Relationships with other components

Group SIDs in the token come from [[groups]] and [[group-scope-and-membership]] resolution; the classic cross-domain pattern is a Global group nested into a Domain Local group that is placed in a resource ACL [Microsoft Learn: Active Directory Security Groups — group scope table](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-groups). Special identities have no group scope: scope rules do not apply to them. Some protected administrative principals have their ACLs reapplied by AdminSDHolder, which is a descriptor-maintenance mechanism distinct from SID assignment [Microsoft Learn: Active Directory Security Groups — AdminSDHolder](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-groups).

## Concrete example

An ACE granting Read to Authenticated Users matches a token that includes `S-1-5-11`. The SID is not looked up live in a group; it was placed in the token at logon. If the same token is used for a Network logon, the identity SID set differs because Network (`S-1-5-2`) is assigned by the system according to the logon path.

## Misconceptions and version-dependent behavior

- A SID is not a username and an ACE trustee is not a display name.
- Special-identity membership is computed, not administered; do not expect to edit it in a group console.
- Since Windows Server 2003, Anonymous Logon is excluded from Everyone by default; older behavior differs and a registry value can re-include it [Microsoft Learn: Special Identity Groups — Everyone](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-special-identities-groups). This is version-dependent behavior that should be verified on the target build.
- Microsoft warns against adding service and computer accounts to the Protected Users security group because it provides no local protection for them and authentication can fail [Microsoft Learn: Credentials Protection and Management — Protected Users](https://learn.microsoft.com/en-us/windows-server/security/credentials-protection-and-management/credentials-protection-and-management).

## Verification and investigation

`whoami /all` and `whoami /groups` display SIDs present in the current token [Microsoft Learn: whoami — Parameters](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/whoami). Directory objects expose their SID attributes through directory tooling. A token observation is **observed evidence** for one logon, not a statement about all sessions of that account.

## Limitations — What this page does not tell you

This page does not document the binary SID structure, how RIDs are allocated by FSMO roles, SID filtering across trusts, SID migration procedures beyond [[sid-history]], or the full set of authentication-mechanism SIDs. It does not tell you whether a particular SID will be enabled in a specific token on a future logon; that depends on the logon path and current membership.

## Related concepts

[[security-principals]], [[security-tokens]], [[sid-history]], [[groups]], [[group-scope-and-membership]], [[permission-evaluation]], [[windows-security-architecture]], [[ownership]], [[effective-permissions]]
