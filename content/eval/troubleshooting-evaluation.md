---
title: "Evaluation Troubleshooting"
section: eval
slug: troubleshooting-evaluation
aliases: ["Evaluation Troubleshooting"]
summary: "Troubleshooting evaluation is a layer-by-layer method for locating where a configuration or authorization question stopped matching reality: storage, scope, evaluation, application or observation."
evidence: observed
related:
  - evidence-and-verification
  - policy-evaluation
  - group-membership-resolution
  - configuration-conflicts
  - default-vs-customized
  - effective-state
refs:
  - title: "Applying Group Policy troubleshooting guidance"
    author: "Microsoft Support"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/applying-group-policy-troubleshooting-guidance"
    section: "Checklist; ActivityID; events 1129/1006/1030/1058/1053/1097/4016/5016; GPSvc logging"
    date: "2026-02-12"
  - title: "Diagnose Scope, Precedence, Filtering, and Targeting"
    author: "Microsoft Learn Training (Orin-Thomas)"
    url: "https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope"
    section: "Candidate list; inheritance; filtering; loopback; site placement"
    date: "2026-08-01"
  - title: "Diagnose Discovery, Connectivity, Timing, and Performance"
    author: "Microsoft Learn Training (Orin-Thomas)"
    url: "https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/8-diagnose-discovery-timing-performance"
    section: "DC discovery; processing modes; 60-minute limit; slow link"
    date: "2026-08-01"
  - title: "Group membership changes do not update over some VPN connections"
    author: "Microsoft Learn Support (kaushika-msft)"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-client/group-policy/group-membership-changes-not-updating-over-some-vpn-connections"
    section: "Cause; cached context; GP reporting; resolution"
    date: "2026-02-12"
  - title: "AuditPol and Local Security Policy results may differ"
    author: "Microsoft Learn Support (kaushika-msft)"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/auditpol-local-security-policy-results-differ"
    section: "Cause; resolution"
    date: "2026-02-12"
---

## Overview

Evaluation failures look alike from the outside: a setting is missing, a right is absent, or an access check denies an operation. The cause can be at any layer — stored configuration, scope selection, filtering, precedence, extension application, token construction, or the tool used to observe the result. This page is the symptom-oriented counterpart of [[evidence-and-verification]]; it does not redefine the mechanisms, it sequences the questions.

## Why this exists

A single symptom has many possible sources. A missing policy value might be unlinked, filtered, overridden, not yet refreshed, processed by a foreground-only extension, or simply reported by a tool that shows a simulation. Microsoft's troubleshooting guidance divides investigation into discovery/connectivity, authentication, GPO retrieval, GPT retrieval and CSE processing phases, each with characteristic evidence [Microsoft Learn: Applying Group Policy troubleshooting guidance](https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/applying-group-policy-troubleshooting-guidance).

## The diagnostic sequence

**1. Make the claim testable.** Record the principal, the object or host, the setting or right, and the time. Mark whether the question is about authorization (see [[permission-evaluation]]) or about configuration (see [[policy-evaluation]]). Mixing these two produces the most common wrong answer.

**2. Verify the stored layer on a named source.** Inspect the attribute or GPO on the DC actually queried; GPC and GPT replicate independently, and a client may be using a DC in another site [Microsoft Learn: Diagnose Discovery, Connectivity, Timing, and Performance](https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/8-diagnose-discovery-timing-performance). If the value differs between replicas, the problem is [[replication]], not evaluation.

**3. Walk scope and filtering.** Build the candidate GPO list from site, domain and OU links, then apply [[block-inheritance]], [[enforced-gpos]], [[security-filtering]], [[wmi-filtering]] and [[loopback-processing]] in that order; link existence alone proves nothing [Microsoft Learn: Diagnose Scope, Precedence, Filtering, and Targeting](https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope). Verify site placement from the computer's subnet.

**4. Check precedence and extension semantics.** Determine whether the setting is single-valued (last writer wins) or additive (several contributors); see [[configuration-conflicts]]. A GPO that appears in the list may still lose to a later one.

**5. Check processing and timing.** The Group Policy operational log is divided into pre-processing, processing and post-processing phases correlated by an ActivityID. Documented events include 1129 (no DC connectivity), 1006 (authentication failure), 1030 (failed to retrieve settings), 1058 (failed to read GPT files, often replication or name resolution), 1053 (user name resolution failure), 1097 (computer account determination, often time skew), and 4016/5016 (CSE begin/success) [Microsoft Learn: Applying Group Policy troubleshooting guidance — common issues](https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/applying-group-policy-troubleshooting-guidance). Refresh is periodic, and some extensions run only in the foreground, so "not yet applied" is a real category.

**6. Check the runtime context.** A stale token or ticket can invalidate an otherwise correct configuration. Group changes require a new logon; the Group Policy reporting store can be stale and is not what decides applicability [Microsoft Learn: Group membership changes over VPN — resolution](https://learn.microsoft.com/en-us/troubleshoot/windows-client/group-policy/group-membership-changes-not-updating-over-some-vpn-connections). See [[group-membership-resolution]].

**7. Check the observer.** `secpol.msc` shows local GPO, not effective audit settings; `auditpol /get /category:*` reports defined subcategory state [Microsoft Learn: AuditPol and Local Security Policy results may differ](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/auditpol-local-security-policy-results-differ). Group Policy Modeling is a simulation that excludes local GPOs; Results reads the target. See [[evidence-source-map]].

## Symptom-to-layer map

| Symptom | First layer to check | Likely mechanism |
|---|---|---|
| GPO missing from Results but present in GPMC | Scope / filtering | Link disabled, security or WMI filter, wrong site |
| Setting present in Results but not in registry | Application / timing | CSE failure, foreground-only extension, refresh pending |
| Setting correct in registry but behavior wrong | Runtime / consumer | Application reads a different key; see [[direct-vs-policy-configuration]] |
| Group appears in AD but not in token | Token | Change after logon, cached credentials, ticket age |
| Permission denied despite explicit ACE | Authorization | Deny precedence, missing token SID; see [[permission-evaluation]] |
| Host differs from peers with same GPOs | Replication / local state | Stale replica, local policy, tattooing; see [[configuration-drift]] |

## Common misconceptions

- **"gpupdate /force fixes everything."** It does not rebuild tokens, change replication state, or make foreground-only extensions run on background refresh.
- **"The operational log's 'denied GPO' is a bug."** It records the filtering decision and is useful evidence.
- **"Default values explain the difference."** Customization is normal; see [[default-vs-customized]].
- **"No event means no failure."** Generation prerequisites — audit subcategory, SACL, channel, retention — must be proven first.

## Defensive / administrative relevance

Record each layer's result, including negative ones, with target and time. Escalate from stored -> calculated -> observed rather than changing configuration based on one view. [[configuration-verification]] and [[gpo-auditing]] provide domain-specific procedures; [[gp-troubleshooting|Group Policy troubleshooting]] covers tool mechanics.

## Limitations — What this page does not tell you

This page does not provide a complete event-ID catalog, full command syntax, or a fix for any specific environment. It does not tell you the root cause of a symptom you have not investigated, nor does it guarantee that documented refresh intervals apply to your version. Timings, log availability and CSE behavior are version- and configuration-dependent and must be verified in the target environment.

## Related concepts

[[evidence-and-verification]], [[policy-evaluation]], [[group-membership-resolution]], [[configuration-conflicts]], [[default-vs-customized]], [[effective-state]], [[configuration-drift]], [[evidence-source-map]], [[permission-evaluation]], [[gp-results]], [[replication]]
