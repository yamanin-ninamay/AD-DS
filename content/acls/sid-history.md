---
title: "SID History"
section: acls
slug: sid-history
aliases: ["sIDHistory", "SID migration"]
summary: "sIDHistory retains former SIDs on a migrated security principal so those SIDs can still be placed in access tokens and matched by ACEs."
evidence: configured
related:
  - sids
  - security-tokens
  - effective-permissions
  - trust-relationships
  - ad-acls
refs:
  - title: "Security Identifiers (Windows Server)"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-identifiers"
    section: "How SIDs work; SIDs and globally unique identifiers; SID history logon"
    date: "2026-10-20"
  - title: "SID-History attribute"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/adschema/a-sidhistory"
    section: "Attribute table; per-version implementations"
    date: "2020-12-14"
  - title: "Security Identifiers"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/security-identifiers"
    section: "Uses of SIDs; working with SIDs"
    date: "2025-07-10"
  - title: "Account security posture assessments"
    author: "Microsoft (Defender for Identity)"
    url: "https://learn.microsoft.com/en-us/defender-for-identity/security-posture-assessments/accounts"
    section: "Unsecure SID History attributes"
    date: "n.d."
  - title: "Forest trust SID filtering vs SID history"
    author: "Microsoft Q&A (community answer, lower authority)"
    url: "https://learn.microsoft.com/en-us/answers/questions/5978507/forest-trust-sid-filtering-vs-sid-history-are-thes"
    section: "Quarantine vs EnableSIDHistory distinction"
    date: "2026"
---

## Overview

SID history is a migration bridge between identities and ACLs. When an account is moved or migrated to another domain it receives a new `objectSid`; its former SIDs can be retained in the multivalued `sIDHistory` attribute on the security principal object [Microsoft Learn: SID-History attribute](https://learn.microsoft.com/en-us/windows/win32/adschema/a-sidhistory). Those former SIDs are added to the account's [[security-tokens|access token]] at authentication, so access control entries written against the old SID continue to match [Microsoft Learn: Security Identifiers (Windows Server)](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-identifiers). The attribute is **configured** directory data; the token SIDs derived from it are **effective** authorization inputs.

## Why this exists

Re-ACLing every resource when accounts move between domains is impractical. Windows instead preserves the identity continuity in the authorization substrate: a SID is what an ACE stores, not a display name, and a token can legitimately contain more than one SID for the same principal [Microsoft Learn: Security Identifiers](https://learn.microsoft.com/en-us/windows/win32/secauthz/security-identifiers). This also means history is not self-cleaning — an old SID remains usable in access checks for as long as it is present on the account and in issued tokens.

## Technical definition and storage

`sIDHistory` is an attribute of security-principal objects in Active Directory Domain Services (AD DS) with attribute ID `1.2.840.113556.1.4.609` and schema GUID `17eb4278-d167-11d0-b002-0000f80367c1`. Its schema security descriptor is system-controlled (`O:BAG:BAD:S:`); the attribute was system-only in Windows 2000 and has `System-Only: False` from Windows Server 2003 onward — a version-dependent change to verify in the target forest [Microsoft Learn: SID-History attribute](https://learn.microsoft.com/en-us/windows/win32/adschema/a-sidhistory). The value is a set of SID strings in the same `S-R-I-S-S…` form used by `objectSid` and group SIDs [Microsoft Learn: Security Identifiers (Windows Server)](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-identifiers).

## How it works in an access check

At authentication, the domain authentication service queries AD DS for all SIDs associated with the account — the current SID, historical SIDs from `sIDHistory`, and group SIDs — and returns them to the authentication client, which places them in the access token [Microsoft Learn: Security Identifiers (Windows Server)](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-identifiers). During [[permission-evaluation]], the system compares ACE trustees against *every* enabled SID in the token. Consequently a historical SID can participate in an allow ACE or a deny ACE, and can be matched by an [[object-specific-permissions|object-specific ACE]] in AD DS or by a file/registry DACL elsewhere. Because token contents are fixed at logon, an existing logon session does not automatically reflect a later change to `sIDHistory` [Microsoft Learn: Access Tokens](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-tokens).

## Relationship to trust boundaries

SID history is an authorization bridge, so its security impact depends on trust configuration. Microsoft Defender for Identity flags "unsecure SID History" where a forest trust does not apply SID filtering, because a SID from another forest can be injected and then honored in token-based access evaluation [Microsoft Learn: Account security posture assessments](https://learn.microsoft.com/en-us/defender-for-identity/security-posture-assessments/accounts). SID filtering/quarantine and SID-history enablement are distinct trust settings; a quarantined trust can block historical SIDs from crossing. That finer distinction is corroborated only by a Microsoft Q&A answer, so treat it as lower-confidence detail and verify trust state directly [Microsoft Q&A: Forest trust SID filtering vs SID history](https://learn.microsoft.com/en-us/answers/questions/5978507/forest-trust-sid-filtering-vs-sid-history-are-thes).

## Concrete example

A user is migrated from domain A to domain B. The account's new SID belongs to B; `sIDHistory` holds the A-domain SID. A file server in domain A still has an allow ACE for the A-domain SID. At logon to B, the token carries both SIDs; the file server's access check therefore grants access without any change to the file DACL. Removing the old SID from `sIDHistory` changes the configured state, but existing tokens retain it until a new logon produces a fresh token.

## Common misconceptions

- **"SID history is cosmetic migration metadata."** It is an effective authorization input: any SID in the token, including a historical one, can allow or deny access [Microsoft Learn: Security Identifiers (Windows Server)](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-identifiers).
- **"SID history and group membership are the same kind of token entry."** Both appear as token SIDs, but they originate from different attributes and are managed by different processes; group scope rules do not apply to historical SIDs [Microsoft Learn: Active Directory Security Groups](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-groups).

## Defensive relevance and verification

Read both `objectSid` and `sIDHistory` from the account object and inspect the *live* token with `whoami /groups` or `GetTokenInformation` rather than inferring from migration records. Review historical SIDs as part of [[acl-auditing]] when they reference retired domains or cross a trust boundary; compare the observed token against [[effective-permissions]] conclusions.

## Limitations — What this page does not tell you

This page does not specify which SID sets are carried in a Kerberos PAC versus NTLM or S4U tokens, does not reproduce PAC field layouts, does not describe migration tooling, and does not document the authoritative protocol rules for SID filtering across every trust type. It also does not tell you whether a particular historical SID is sufficient for access — that requires an access check.

## Related concepts

SID history feeds [[security-tokens]], is stored on [[security-principals|security principals]] alongside [[sids|objectSid]], and changes conclusions drawn from [[effective-permissions]].
