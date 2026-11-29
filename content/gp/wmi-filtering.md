---
title: "WMI Filtering"
section: gp
slug: wmi-filtering
aliases: ["WMI Filter", "WQL Filter"]
summary: "A WMI filter is a WQL query linked to a GPO that must return a result on the client before that GPO is processed."
related:
  - gpo-scope
  - security-filtering
  - gpc
  - gp-processing
  - gp-troubleshooting
  - gpos-and-effective-configuration
refs:
  - title: "[MS-GPOL] WMI Filter Evaluation"
    author: "Microsoft Open Specifications (cindyle)"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/494e3623-391d-40ba-a648-672119a07b5f"
    section: "Steps 1-4: gPCWQLFilter, msWMI-Parm2, failure handling"
    date: "n.d."
  - title: "Create WMI Filters for the GPO"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/security/operating-system-security/network-security/windows-firewall/create-wmi-filters-for-the-gpo"
    section: "Procedure; WQL examples; ProductType 1/2/3"
    date: "2016-09-06"
  - title: "Group Policy processing for Windows"
    author: "Microsoft (Orin-Thomas)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing"
    section: "Group Policy Filtering"
    date: "2025-06-16"
  - title: "Diagnose Scope, Precedence, Filtering, and Targeting"
    author: "Microsoft Learn Training (Orin-Thomas)"
    url: "https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope"
    section: "Diagnose WMI filtering; note on broad providers"
    date: "2026-08-01"
  - title: "Group policy with WMI filters can be denied or cause slow logon/boot"
    author: "Microsoft Support"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/group-policy-wmi-filters-denied-slow-logon-boot"
    section: "Timeouts; query scoping"
    date: "2026-02-12"
---

## Overview

A WMI filter is a Windows Management Instrumentation Query Language (WQL) query attached to a [[gpo-structure|Group Policy Object]]. The GPO is processed only if the query evaluates true on the destination computer. It is one of the filtering stages in [[gpo-scope]], independent of [[security-filtering]], and it is evaluated locally by the client [Microsoft Learn: Group Policy processing for Windows](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing).

## Where the data lives

The filter itself is an object in Active Directory Domain Services (AD DS); the WQL text is stored in `msWMI-Parm2`. The link from a GPO to a filter is recorded in the [[gpc|GPC]] attribute `gPCWQLFilter` as a filter ID and domain. A GPO has at most one WMI filter, while a single filter can be linked to many GPOs [Microsoft Open Specifications: MS-GPOL WMI Filter Evaluation](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/494e3623-391d-40ba-a648-672119a07b5f).

## How it works

1. The client retrieves the filter definition over LDAP using the link from the GPC.
2. It executes the WQL locally through the WMI service.
3. If the query returns at least one CIM instance, the filter is true and the GPO continues in the candidate list. If it returns no instances, the GPO is denied for that processing phase.
4. Filters run for both computer-side and user-side processing.

A documented example is `select * from Win32_OperatingSystem where Version like "6.2%" and ProductType = 1`. `ProductType` is generally more reliable than OS major version for server targeting: `1` is a client, `2` is a domain controller, `3` is a member server [Microsoft Learn: Create WMI Filters for the GPO](https://learn.microsoft.com/en-us/windows/security/operating-system-security/network-security/windows-firewall/create-wmi-filters-for-the-gpo).

## False result versus evaluation failure

| Outcome | Meaning | Protocol behavior |
|---|---|---|
| Query returns no instances | Legitimate filter exclusion | GPO is not applied |
| LDAP retrieval of the filter fails | Filter cannot be retrieved | Evaluation is skipped and the GPO is assumed allowed |
| Local evaluation fails with an error | Processing failure | Policy application must be terminated and an event logged |

This distinction matters operationally. A false result is a filtering decision; a timeout, provider failure or query error is a processing failure and appears as such in logs. Microsoft troubleshooting guidance specifically calls out timeouts as a cause of slow logon or boot, and warns against broad providers such as `Win32_Product`, which can trigger Windows Installer consistency checks [Microsoft Learn Training: Diagnose Scope, Precedence, Filtering, and Targeting](https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope); [Microsoft Support: Group policy with WMI filters can be denied or cause slow logon/boot](https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/group-policy-wmi-filters-denied-slow-logon-boot).

## Common misconceptions

- "A WMI filter replaces security filtering." They are separate stages; both must pass.
- "A failed query behaves like a false result." Per protocol, a retrieval failure skips evaluation and assumes allowed, while a local error terminates application — the two are not equivalent.
- "One GPO can have several filters." At most one filter is linked per GPO, though one filter can serve many GPOs.
- "Any WQL query is safe to use." Query cost affects logon and boot time.

## Defensive and administrative relevance

WMI filters are a common source of "works on some machines" behavior. When auditing scope, record the filter text and the class and property it depends on, then verify that the class is available on affected systems. Because a retrieval failure can default to allowing the GPO, a filter should not be treated as a security control; it is targeting, not authorization.

## Verification and investigation

Inspect `gPCWQLFilter` on the GPC and the filter object's `msWMI-Parm2` value, then run the query against a representative client. The Group Policy operational log and `gpresult /h` distinguish a denied GPO from a processing failure. Where sign-in is slow, measure the query cost before changing processing settings [Microsoft Support: Applying Group Policy troubleshooting guidance](https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/applying-group-policy-troubleshooting-guidance).

## Limitations — what this page does not tell you

This page does not tell you whether a particular WQL query returns true in a given environment, the complete set of WMI classes and providers, or the effective settings on any machine. Protocol failure semantics are specified at the protocol layer and may be reported differently by operational tooling across Windows versions; the event description and details should be read rather than relying on an event number alone. It does not cover MDM targeting.

## Related concepts

- [[gpo-scope]] — where WMI filtering sits in the funnel
- [[security-filtering]] — the other filtering stage
- [[gpc]] — holder of the `gPCWQLFilter` link
- [[gp-processing]] — client-side evaluation
- [[gp-troubleshooting]] — diagnosing filter-related failures
- [[gpos-and-effective-configuration]] — targeting versus result
