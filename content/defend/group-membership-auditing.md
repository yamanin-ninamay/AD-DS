---
title: "Group Membership Auditing"
section: defend
slug: group-membership-auditing
aliases: ["Membership Review"]
summary: "Auditing group membership requires separating the directory's recorded membership from the group SIDs in a live token, then accounting for cached logon, ticket age and stale reporting caches."
related:
  - group-scope-and-membership
  - group-membership-resolution
  - security-tokens
  - delegation-auditing
  - effective-state-verification
refs:
  - title: "Group membership changes do not update over some VPN connections"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-client/group-policy/group-membership-changes-not-updating-over-some-vpn-connections"
    section: "Cause; cached context; TGT details; GP reporting; workarounds"
    date: "2026-02-12"
  - title: "Cached domain logon information"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/user-profiles-and-logon/cached-domain-logon-information"
    section: "CachedLogonsCount; stale-verifier caution"
    date: "2026-02-12"
  - title: "whoami"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/whoami"
    section: "Syntax; /all, /groups, /priv, /claims"
    date: "2025-05-23"
  - title: "Credentials Processes in Windows Authentication"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication"
    section: "LSA; cached credentials; SAM; local and trusted domains"
    date: "2025-06-30"
  - title: "Advanced Audit Policy Configuration settings"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/advanced-audit-policy-configuration"
    section: "Account Logon, Logon and Detailed Tracking subcategories"
    date: "2025-05-29"
---

## Overview

A membership audit answers two different questions: what membership does the directory record, and what group SIDs does a running session actually carry? [[group-scope-and-membership]] and [[group-membership-resolution]] describe the directory side; this page covers the verification of both sides and the reasons they diverge.

## Where the data lives and how it works

Directory membership is stored on group objects in AD and is read with `Get-ADGroupMember` and related queries pinned to a named DC. The access token, by contrast, lives in LSASS for the logon session and is built at logon from the user SID, group SIDs, special identities, privileges and claims [Microsoft Learn: Credentials Processes in Windows Authentication](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication). `whoami /all` (with `/groups`, `/priv` and `/claims`) reports that token [Microsoft Learn: whoami](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/whoami).

The two diverge when sign-in occurs while no DC is reachable: Windows builds the security context from cached information and does not update it until the next sign-in [Microsoft Learn: Group membership changes do not update over some VPN connections](https://learn.microsoft.com/en-us/troubleshoot/windows-client/group-policy/group-membership-changes-not-updating-over-some-vpn-connections). Network logons obtain fresh group data from a DC, unlike interactive logons from cache. A Kerberos TGT carries group information current at its creation (typically a 10-hour lifetime, renewable up to 10 days), and the TGS uses TGT groups rather than re-querying AD.

## Verification and investigation

Triangulate the layers. Query the directory for group membership on a specific DC; inspect the live token with `whoami /all`, and tickets with `klist`; then treat reporting caches separately. `gpresult /r` reports the group membership stored in the Group Policy service's WMI repository, and that store is not used to decide which GPOs apply — it is reporting-only and may be stale while policy ran in the background or from cache. Lock/unlock may refresh the cache but does not change an existing security context or running sessions; the supported refresh is to lock and unlock while connected, then sign out and sign back in. `runas` does not solve it [Microsoft Learn: Group membership changes — workarounds](https://learn.microsoft.com/en-us/troubleshoot/windows-client/group-policy/group-membership-changes-not-updating-over-some-vpn-connections).

Cached credentials are controlled by `CachedLogonsCount` (default 10, valid 0–50) and permit local logon without DC contact; the cached verifier is not updated when a password changes [Microsoft Learn: Cached domain logon information](https://learn.microsoft.com/en-us/troubleshoot/windows-server/user-profiles-and-logon/cached-domain-logon-information). Event evidence complements the snapshots: audit subcategories record credential validation, logon and group-membership events on the computer where credentials are authoritative or where access occurs [Microsoft Learn: Advanced Audit Policy Configuration settings](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/advanced-audit-policy-configuration).

## Common misconceptions

- **Directory membership is not token membership.** A newly added group appears in AD immediately but in an existing token only after a new logon.
- **`whoami` and `gpresult /r` are not interchangeable.** One reports the live token; the other reports a reporting cache.
- **Nested groups matter.** A delegation ACE or resource ACE naming a group applies through the expanded group SIDs in the token — see [[delegation-auditing]] and [[permission-evaluation]].
- **Cached logon is not offline authorization.** It permits logon but not access to network resources requiring domain validation.

## Limitations — What this page does not tell you

This page does not document every group scope rule (see [[group-scope-and-membership]]), does not cover SID filtering across trusts (see [[sid-filtering-and-trust-hardening]]), and cannot tell you the membership on a DC you did not query or the token of a session you did not inspect. It does not decide whether a given membership is appropriate, and it does not provide a complete event-ID-to-setting mapping for every audit subcategory.

## Related concepts

[[group-scope-and-membership]], [[group-membership-resolution]], [[security-tokens]], [[delegation-auditing]], [[effective-state-verification]], [[groups]], [[sids]], [[logon-sessions]], [[kerberos-tickets]], [[sid-history]]
