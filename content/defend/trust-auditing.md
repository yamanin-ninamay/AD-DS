---
title: "Trust Auditing"
section: defend
slug: trust-auditing
aliases: ["Trust Review"]
summary: "Auditing trusts means reading the trustedDomain objects and per-trust flags that define direction, transitivity and SID-filtering behavior, then separately verifying that the trust is usable."
related:
  - trust-relationships
  - trust-direction
  - sid-filtering-and-trust-hardening
  - configuration-verification
  - ad-security-auditing
refs:
  - title: "Get-ADTrust"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/powershell/module/activedirectory/get-adtrust?view=windowsserver2025-ps"
    section: "Description; -Filter examples; -Server default rules; Notes"
    date: "2025-05-14"
  - title: "netdom trust"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/netdom-trust"
    section: "Syntax; /quarantine; /enablesidhistory; /selectiveauth; /authtargetvalidation; /verify"
    date: "2025-06-09"
  - title: "Credentials Processes in Windows Authentication"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication"
    section: "Local domains and trusted domains; secure channel"
    date: "2025-06-30"
  - title: "Diagnose AD replication failures"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/diagnose-replication-failures"
    section: "Causes; repadmin /showrepl analysis"
    date: "2026-02-12"
  - title: "dcdiag"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/dcdiag"
    section: "Parameters; known tests; blind spots"
    date: "2023-11-14"
---

## Overview

A careful [[trust-relationships|trust audit]] establishes the configured direction, transitivity and hardening flags of each individual trust, and then verifies whether authentication can actually cross it. The configuration lives in trustedDomain objects and per-trust attributes; usability depends on secure-channel state and name-suffix routing, which the object alone does not prove. Configured flags and operational health are therefore separate findings: the directory records intent, while both ends of the trust determine whether authentication crosses the boundary. [[trust-direction]] and [[sid-filtering-and-trust-hardening]] are the canonical homes for direction and hardening semantics.

## Where the data lives and how it works

Trust configuration is a set of `trustedDomain` objects in the directory plus attributes controlling direction, transitivity, SID filtering and history, selective authentication, TGT delegation, name-suffix routing and authentication-target validation [Microsoft Learn: Get-ADTrust](https://learn.microsoft.com/en-us/powershell/module/activedirectory/get-adtrust?view=windowsserver2025-ps). Secure-channel secrets and trust state reside on DCs; credentials processing distinguishes local domains from trusted domains when building a security context [Microsoft Learn: Credentials Processes in Windows Authentication](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication).

`Get-ADTrust -Filter *` enumerates trusted domain objects in the forest; the `-Server` parameter determines which DC is queried, and its default is derived from the pipeline object, provider drive or the local computer's domain — so the binding target must be pinned for reproducible findings. Per-trust flags are reviewed with `netdom trust <trusting> /domain:<trusted>` followed by the flag name **without a value** to display the current state: `/quarantine`, `/enablesidhistory`, `/foresttransitive`, `/selectiveauth`, `/enabletgtdelegation`, `/authtargetvalidation` and `/namesuffixes` [Microsoft Learn: netdom trust](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/netdom-trust).

Direction matters: `/quarantine:Yes` accepts only SIDs from the directly trusted domain; SID history across forest trusts requires `/enablesidhistory:Yes` on an outbound trust and should be enabled only when the trusted forest's administrators are trusted; selective authentication is valid on outbound forest or external trusts. Disabling authentication-target validation is a documented risk.

## Verification and investigation

After reading the flags, test usability. `netdom trust /verify` checks secure-channel secrets and `/verify /kerberos` tests Kerberos authentication between domains; some operations require Domain Admin rights in both domains and some must run locally, so credentials and location are part of the evidence chain [Microsoft Learn: netdom trust — notes](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/netdom-trust). Note that trust objects replicate like other directory data, so confirm the DC is current with `repadmin /showrepl` and `dcdiag` where health matters [Microsoft Learn: Diagnose AD replication failures](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/diagnose-replication-failures). `netdom trust` cannot create a forest trust; that requires Active Directory Domains and Trusts or PowerShell.

## Common misconceptions

- **A trust object is not a healthy trust.** Existence proves configuration, not secure-channel or name-suffix-routing health.
- **Both ends matter.** Direction determines where selective authentication and SID-history settings are meaningful.
- **Flags shown without a value are current state**, not a request to change them.
- **A passing health test is not proof of full health** — several `dcdiag` tests have documented blind spots [Microsoft Learn: dcdiag](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/dcdiag).

## Limitations — What this page does not tell you

This page does not document bit-level `trustAttributes` semantics, AD LDS differences or the internals of SID filtering and PAC validation; it does not cover forest-trust name-suffix routing configuration beyond enumeration. It cannot tell you whether a trust is usable from a domain whose DCs you did not test, and it does not decide whether a given trust should exist. For graph-based trust data and its limits, see [[trust-collection]] and [[what-bh-does-not-represent]].

## Related concepts

[[trust-relationships]], [[trust-direction]], [[sid-filtering-and-trust-hardening]], [[configuration-verification]], [[ad-security-auditing]], [[domain-trusts]], [[forest-trusts]], [[kerberos-tickets]], [[sids]], [[trust-collection]]
