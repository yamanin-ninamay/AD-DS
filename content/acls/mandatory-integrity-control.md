---
title: "Mandatory Integrity Control (MIC)"
section: acls
slug: mandatory-integrity-control
aliases: ["MIC", "Integrity Level", "Mandatory Label"]
summary: "Mandatory Integrity Control adds a mandatory integrity SID in the token and a mandatory label in the object's SACL, and is evaluated before the DACL — a DACL allow cannot overcome a mandatory-policy denial."
evidence: configured
related:
  - security-tokens
  - permission-evaluation
  - sacl
  - ace-types
  - security-descriptors
  - effective-permissions
refs:
  - title: "Mandatory Integrity Control"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/mandatory-integrity-control"
    section: "Overview; integrity labels; mandatory policy; process creation"
    date: "2025-07-08"
  - title: "[MS-DTYP]: MandatoryIntegrityCheck Algorithm Pseudocode"
    author: "Microsoft Open Specifications"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/ae69a089-473d-4c23-bf3d-7a12a9d11123"
    section: "Full algorithm"
    date: "n.d."
  - title: "Well-known SIDs"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/well-known-sids"
    section: "Integrity-level RIDs (S-1-16-*)"
    date: "2024-11-25"
  - title: "Access Tokens"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/access-tokens"
    section: "Access token contents"
    date: "2025-07-08"
---

## Overview

Mandatory Integrity Control (MIC) supplements discretionary access control with a mandatory layer: integrity levels assigned to principals in their [[security-tokens|access token]] and to objects through a mandatory label in the [[sacl|SACL]]. The mandatory check is performed **before** the object's [[dacl|DACL]] is evaluated [Microsoft Learn: Mandatory Integrity Control — overview](https://learn.microsoft.com/en-us/windows/win32/secauthz/mandatory-integrity-control). MIC is *configured* data in the token and the descriptor; the outcome for a specific operation is *effective* access, determined by [[permission-evaluation]].

## Why this exists

A discretionary DACL expresses the owner's choices. It cannot by itself express a system-enforced rule that a lower-trust process must not write to a higher-trust object regardless of what the owner allowed. MIC supplies that rule, separating integrity enforcement from the owner's allow/deny decisions. The canonical case in the documentation is a low-integrity principal that cannot write to a medium-integrity object even when that object's DACL allows write [Microsoft Learn: Mandatory Integrity Control — overview](https://learn.microsoft.com/en-us/windows/win32/secauthz/mandatory-integrity-control).

## Technical definition

Windows defines the levels untrusted, low, medium, high and system. Integrity-level identities are well-known SIDs under `S-1-16-*` [Microsoft Learn: Well-known SIDs — integrity RIDs](https://learn.microsoft.com/en-us/windows/win32/secauthz/well-known-sids). Standard users run at Medium, elevated users at High, and services at System; a new process runs at the minimum of its user's and file's integrity [Microsoft Learn: Mandatory Integrity Control — process creation](https://learn.microsoft.com/en-us/windows/win32/secauthz/mandatory-integrity-control). An object without an explicit integrity label is treated as Medium.

Two data structures carry the mechanism:

- **Token side:** an integrity SID plus a `TOKEN_MANDATORY_POLICY` set by LSA when the token is created [Microsoft Learn: Mandatory Integrity Control — mandatory policy](https://learn.microsoft.com/en-us/windows/win32/secauthz/mandatory-integrity-control). The policy selects no-write-up, no-read-up or no-execute-up behavior; the default is `NO_WRITE_UP`. Token composition is covered on [[security-tokens]].
- **Object side:** a `SYSTEM_MANDATORY_LABEL_ACE` in the SACL. Its access mask encodes `NO_WRITE_UP`, `NO_READ_UP` and `NO_EXECUTE_UP` restrictions for callers of lower integrity. This is a mandatory-label ACE type in the [[ace-types|ACE type]] vocabulary and is stored with the object's [[security-descriptors|security descriptor]], not in AD DS.

The normative comparison and dominance logic appears in the MS-DTYP pseudocode, which also shows that `SeRelabelPrivilege` contributes write-owner behavior [Microsoft Learn: MS-DTYP — MandatoryIntegrityCheck](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/ae69a089-473d-4c23-bf3d-7a12a9d11123).

## Where the data lives and how evaluation proceeds

The integrity SID and mandatory policy live in the token (a kernel object produced at logon); the mandatory label lives in the object's SACL. During an access request the system first compares caller integrity with the object label under the token's mandatory policy. If the mandatory check denies the requested access, evaluation stops: a matching DACL allow does not restore it. Only if the mandatory check permits does the ordinary DACL walk begin — matching enabled SIDs against ACE trustees, accumulating allows, honoring denies and ending in implicit deny [Microsoft Learn: Access Tokens — contents](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-tokens).

**Figure: Mandatory check before the DACL.**
```mermaid
flowchart TD
  A["Process / thread token<br/>user SIDs + groups + integrity SID + mandatory policy"] --> B{"MandatoryIntegrityCheck<br/>against SACL label"}
  L["Object security descriptor<br/>SYSTEM_MANDATORY_LABEL_ACE + DACL"] --> B
  B -->|"Denied: write up / read up / execute up"| D["Access denied"]
  B -->|"Permitted"| C{"DACL access check<br/>against enabled token SIDs"}
  C -->|"Deny or no allow"| D
  C -->|"All requested rights allowed"| E["Effective access granted"]
```
The diagram shows why the two layers cannot be merged: the mandatory check constrains the DACL result, rather than being another ACE in it. **Sources:** [Microsoft Learn: Mandatory Integrity Control](https://learn.microsoft.com/en-us/windows/win32/secauthz/mandatory-integrity-control), [Microsoft Learn: MS-DTYP — MandatoryIntegrityCheck](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/ae69a089-473d-4c23-bf3d-7a12a9d11123), [Microsoft Learn: Access Tokens](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-tokens).

## Relationship to [[permission-evaluation]]

MIC is a precondition inside the broader access check, not a substitute for it. [[permission-evaluation]] combines token SIDs, descriptor ACEs, generic mapping, owner rights and optional central access policy; MIC constrains that result at the front. Consequently [[effective-permissions]] reported by a DACL-only view can overstate what a low-integrity caller can actually do, and a DACL editor that shows a "Allow Write" ACE does not tell the whole story.

## Concrete example

A process running at Low integrity requests write access to an object labeled Medium whose DACL grants write to the caller's group. The token's default `NO_WRITE_UP` policy denies the request before any DACL ACE is consulted; the grant is never reached. A Medium or High caller making the same request passes the mandatory layer, and the DACL then decides the outcome [Microsoft Learn: Mandatory Integrity Control](https://learn.microsoft.com/en-us/windows/win32/secauthz/mandatory-integrity-control).

## Common misconceptions

- **"An integrity level is an AD group or a delegation right."** It is a mandatory SID in the token and a label in a local object's SACL; AD object authorization is dominated by DACL evaluation. Do not conflate integrity with [[ad-delegation]].
- **"The SACL is only for auditing."** It also carries the mandatory label, although its other primary use is audit ACEs.
- **"A DACL allow always wins if it is first."** Ordering matters within the DACL, but a mandatory denial happens earlier.

## Defensive relevance and verification

Read the integrity SID from the live token (for example via `whoami /groups`, which shows group SIDs including integrity) and inspect the object's SDDL for the `ML` mandatory label rather than inferring it from the DACL. Treat the result as environment-specific: unlabeled objects default to Medium, and policy behavior is version-dependent where documented details differ [Microsoft Learn: ACE Strings — mandatory-label ACE](https://learn.microsoft.com/en-us/windows/win32/secauthz/ace-strings).

## Limitations — What this page does not tell you

This page does not enumerate integrity SID values, give the full MS-DTYP pseudocode, describe AppContainer or sandbox-specific integrity behaviors, or calculate effective access for any principal. It does not state any host's current token or label state without local inspection, and it provides no bypass or elevation techniques. AD delegation and BloodHound's [[acl-collection]] are separate topics; a collected descriptor is not a mandatory-policy evaluation.

## Related concepts

The token side is [[security-tokens]]; the object side is [[sacl]] and [[ace-types]] within [[security-descriptors]]; the decision point is [[permission-evaluation]] and its result is [[effective-permissions]].
