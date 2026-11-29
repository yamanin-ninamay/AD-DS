---
title: "Group Scope and Membership"
section: directory
slug: group-scope-and-membership
aliases: ["Group Scope", "Global Group", "Domain Local Group", "Universal Group", "Nested Groups"]
summary: "Group scope constrains where a group may be used and nested; membership resolution is the separate process that turns stored member links into the SID set of a logon token."
evidence: configured
related:
  - groups
  - group-membership-resolution
  - permission-evaluation
  - security-tokens
  - global-catalog
  - security-principals
  - replication
refs:
  - title: "Active Directory Security Groups"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-groups"
    section: "Group scope table; conversion constraints; nesting; domain-local scope"
    date: "2025-07-02"
  - title: "Directory Data Store"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-2000-server/cc961761(v=technet.10)"
    section: "Linked attributes; forward and back links; searching on back links (archived)"
    date: "2012-07-18"
  - title: "Active Directory Replication Concepts"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/replication/active-directory-replication-concepts"
    section: "Global catalog server; universal group membership caching"
    date: "2025-05-12"
  - title: "Security Identifiers (Windows Server)"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-identifiers"
    section: "SIDs returned at authentication; SID history; group SIDs"
    date: "2025-06-26"
  - title: "How to evaluate effective permissions for resources on remote computers"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/windows-security/access-checks-windows-apis-return-incorrect-results"
    section: "TokenGroups; domain-local group scenario; group recursion"
    date: "2026-02-12"
  - title: "Group class"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/adschema/c-group"
    section: "groupType; member; memberOf; tokenGroups attributes"
    date: "2018-05-31"
---

## Overview

Two questions are often merged but must be kept separate. **Group scope** is a configured property of the [[groups|group object]] that constrains who may be a member, where the group may be used and how it may be nested or converted. **Membership resolution** is the process by which stored links become the set of group SIDs in a logon token — a derived, logon-time result treated canonically in [[group-membership-resolution]]. This page does not define the access-check algorithm; that is [[permission-evaluation]].

## Why this exists

Scope rules let an administrator place accounts in domain-scoped groups for local administration, aggregate identities forest-wide, and grant resource access in the domain that owns the resource. Nesting reduces ACL entries, but only if the scope rules permit the chain [Microsoft Learn: Active Directory Security Groups](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-groups).

## Technical definition: the three scopes

The scope is encoded in the group's `groupType` flags; a fourth, "Builtin Local", describes default groups in `CN=Builtin` [Microsoft Learn: Active Directory Security Groups](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-groups) [Microsoft Learn: Group class](https://learn.microsoft.com/en-us/windows/win32/adschema/c-group). The configured rules are:

| Scope | Possible members | Where rights/permissions can be granted | Possible member of | Conversion constraints |
|---|---|---|---|---|
| **Universal** | Accounts, global groups and other universal groups from any domain in the forest | Any domain in the forest or trusting forests | Other universal groups; domain-local groups; local groups on forest/trusting-forest computers | -> Domain Local if not a member of another universal group; -> Global if it contains no universal group |
| **Global** | Accounts and other global groups from the **same** domain | Any domain in the forest, or trusting domains/forests | Universal groups; same-domain global groups; domain-local groups in any forest or trusting domain | -> Universal if not a member of another global group |
| **Domain Local** | Accounts, global and universal groups from any domain or trusted domain; same-domain domain-local groups | **Within its own domain only** | Other same-domain domain-local groups; local groups on computers in that domain (excluding well-known built-in groups) | -> Universal if it contains no domain-local group |

These are *configured* constraints; whether a resulting token grants access requires [[permission-evaluation]] against a DACL.

## Nesting and how membership is stored

A common design is accounts -> global groups -> universal groups -> domain-local groups -> resource ACLs. Nesting works because the SID of every group in which a principal is transitively a member is placed in the token [Microsoft Learn: Active Directory Security Groups](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-groups). Stored membership is a **linked attribute pair**: `member` is the forward link on the group, `memberOf` the computed back link on the principal. Only forward links can be modified, and back-link results can differ between a domain-port bind and a [[global-catalog|Global Catalog]] bind [Microsoft Learn: Directory Data Store (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-2000-server/cc961761(v=technet.10)). The derived `tokenGroups` and `tokenGroupsGlobalAndUniversal` attributes materialize the SID set used in token construction [Microsoft Learn: Group class](https://learn.microsoft.com/en-us/windows/win32/adschema/c-group).

**Figure: From stored links to a token SID set, with scope boundaries.**

```mermaid
flowchart TD
    U["User account"] --> GG["Global group: same domain"]
    GG --> UG["Universal group: forest-wide"]
    UG --> DL["Domain Local group: resource domain"]
    U --> MEM["member forward link on group"]
    MEM --> BACK["memberOf back link: computed"]
    UG --> GC["Global Catalog: universal membership"]
    MEM --> TGS["tokenGroups / tokenGroupsGlobalAndUniversal"]
    GC --> TGS
    TGS --> TOKEN["SID set in token at logon"]
    DL --> TOKEN
```

The diagram separates stored links (`member`), computed values (`memberOf`, `tokenGroups`) and scope boundaries. It stops at the token: deciding what those SIDs allow is [[permission-evaluation]]; the full expansion algorithm is [[group-membership-resolution]].

**Sources:** [Microsoft Learn: Active Directory Security Groups](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-groups); [Microsoft Learn: Directory Data Store (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-2000-server/cc961761(v=technet.10)); [Microsoft Learn: Active Directory Replication Concepts](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/replication/active-directory-replication-concepts).

## Membership resolution rules

At authentication the domain service returns the principal's SID, SIDs from `sIDHistory` and the group SIDs; these become the token's authorization context [Microsoft Learn: Security Identifiers (Windows Server)](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-identifiers). Two scope-dependent consequences matter for verification:

- **Universal membership** requires a [[global-catalog|Global Catalog]], which holds a partial replica of every domain; sites without a GC can use universal group membership caching [Microsoft Learn: Active Directory Replication Concepts](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/replication/active-directory-replication-concepts).
- **Domain-local membership is resource-domain scoped.** Those SIDs are added to tokens when authenticating in or against the resource domain, which is why a remote effective-access evaluation from another domain can omit them [Microsoft Learn: How to evaluate effective permissions for resources on remote computers](https://learn.microsoft.com/en-us/troubleshoot/windows-server/windows-security/access-checks-windows-apis-return-incorrect-results).

Tokens are snapshots created at logon, so later membership changes do not revise them. The authoritative algorithm is [[group-membership-resolution]]; no access decision is made here.

## Concrete example

User `alice` is a member of a global group in her domain, which is a member of a universal group, which is a member of a domain-local group in the resource domain. The stored facts are `member` links; the derived result is a token with the user SID plus all three group SIDs, provided the resolving DC can see the relevant scopes. Whether a SID satisfies an ACE is a separate question for [[permission-evaluation]].

## Common misconceptions

- **"Any group can be nested into any other."** Scope and conversion constraints restrict both directions.
- **"`memberOf` is a complete, stored list."** It is a computed back link; read the domain NC and the GC if universal memberships matter.
- **"Adding a user to a group changes their live token."** Tokens are logon snapshots; see [[security-tokens]].

## Defensive / administrative relevance

Confirm scope from `groupType`, read forward `member` links and resolve universal membership with a GC. Distribution groups contribute no SIDs. For cross-domain access questions, evaluate in the resource domain or use a resource-aware context, since domain-local groups are the usual omission [Microsoft Learn: How to evaluate effective permissions for resources on remote computers](https://learn.microsoft.com/en-us/troubleshoot/windows-server/windows-security/access-checks-windows-apis-return-incorrect-results).

## Verification and investigation

Use [[powershell-ad]] or [[adsi-edit]] to read `groupType`, `member`, `memberOf` and `tokenGroups`; compare with the live token via `whoami /groups`. See [[group-membership-auditing]] for the audit workflow. Linked-value replication of individual `member` values requires the appropriate forest functional level; at Windows 2000 level the whole attribute replicated [Microsoft Learn: Directory Data Store (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-2000-server/cc961761(v=technet.10)).

## Limitations — What this page does not tell you

This page does **not** define the access-check algorithm, ACE ordering or effective access ([[permission-evaluation]], [[effective-permissions]]); the detailed token expansion algorithm ([[group-membership-resolution]]); the full set of group types and default groups ([[groups]]); or Kerberos PAC field layout ([[kerberos-tickets]]). It does not enumerate every cross-forest trust constraint on group use.

## Related concepts

- [[groups]] — the group object and security versus distribution type
- [[group-membership-resolution]] — authoritative token expansion mechanics
- [[permission-evaluation]] — how a SID set and DACL yield a decision
- [[security-tokens]] — the runtime SID container
- [[global-catalog]] — universal membership and the partial attribute set
- [[security-principals]] — principals that can be group members
- [[replication]] — how linked attributes reach other DCs
