---
title: "Service ACLs"
section: acls
slug: service-acls
aliases: ["Service Permissions", "SCM Security Descriptor"]
summary: "Service ACLs are security descriptors on the service control manager and individual service objects, stored in the local service database and enforced by the SCM."
related:
  - security-descriptors
  - permission-evaluation
  - user-rights
  - ad-acls
  - where-permissions-exist
refs:
  - title: "Service Security and Access Rights"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/services/service-security-and-access-rights"
    section: "SCM rights; service rights; generic mappings; default descriptors"
    date: "2025-03-11"
  - title: "Privileges"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/privileges"
    section: "Privilege versus access right; local scope"
    date: "2025-04-15"
  - title: "Generic Access Rights"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/generic-access-rights"
    section: "Constants and per-object generic mapping"
    date: "2025-07-10"
  - title: "MS-DTYP 2.5.3.2 Access Check Algorithm Pseudocode"
    author: "Microsoft Open Specifications"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/4f1bbcbb-814a-4c70-a11e-2a5b8779a6f9"
    section: "ACCESS_SYSTEM_SECURITY and SeSecurityPrivilege branch"
    date: "2024-10-30"
  - title: "Security Descriptors"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/secauthz/security-descriptors"
    section: "Components of a security descriptor"
    date: "2025-07-10"
---

## Overview

The Windows security model controls access both to the service control manager (SCM) and to individual service objects [Microsoft Learn: Service Security and Access Rights](https://learn.microsoft.com/en-us/windows/win32/services/service-security-and-access-rights). Both are securable objects with [[security-descriptors|security descriptors]] and DACLs/SACLs, evaluated by the local SCM when a caller requests a handle or operation. These are Windows resource ACLs: the descriptors are held in the machine's service database, not in AD DS objects, and they are distinct from group membership and from the identity under which a service runs.

## Where the descriptors live

The system creates the SCM's security descriptor; when `OpenSCManager` is called, the system checks requested access against that descriptor before returning a handle. Service object descriptors are created when `CreateService` installs the service [Microsoft Learn: Service Security and Access Rights](https://learn.microsoft.com/en-us/windows/win32/services/service-security-and-access-rights). Both are read and written with `QueryServiceObjectSecurity` and `SetServiceObjectSecurity`. On Windows Server 2003 and XP the SCM descriptor could not be modified; that changed with SP1 — a version-dependent detail to verify rather than assume [Microsoft Learn: Service Security and Access Rights](https://learn.microsoft.com/en-us/windows/win32/services/service-security-and-access-rights).

## Rights and generic mapping

SCM-specific rights include `SC_MANAGER_CONNECT`, `SC_MANAGER_CREATE_SERVICE`, `SC_MANAGER_ENUMERATE_SERVICE`, `SC_MANAGER_LOCK`, and `SC_MANAGER_QUERY_LOCK_STATUS`. Service-specific rights include `SERVICE_QUERY_CONFIG`, `SERVICE_CHANGE_CONFIG`, `SERVICE_START`, `SERVICE_STOP`, `SERVICE_PAUSE_CONTINUE`, `SERVICE_QUERY_STATUS`, and `SERVICE_INTERROGATE`, among others [Microsoft Learn: Service Security and Access Rights](https://learn.microsoft.com/en-us/windows/win32/services/service-security-and-access-rights). Generic rights map to these per object type: `GENERIC_WRITE` on a service maps to `STANDARD_RIGHTS_WRITE` plus `SERVICE_CHANGE_CONFIG`, while `GENERIC_READ` maps to query and enumerate rights. Standard rights `DELETE`, `READ_CONTROL`, `WRITE_DAC`, `WRITE_OWNER`, and `ACCESS_SYSTEM_SECURITY` apply as well [Microsoft Learn: Service Security and Access Rights](https://learn.microsoft.com/en-us/windows/win32/services/service-security-and-access-rights); [Microsoft Learn: Generic Access Rights](https://learn.microsoft.com/en-us/windows/win32/secauthz/generic-access-rights).

The mapping matters operationally: `SERVICE_CHANGE_CONFIG` allows changing the executable the service runs, so Microsoft states it should be granted only to administrators [Microsoft Learn: Service Security and Access Rights](https://learn.microsoft.com/en-us/windows/win32/services/service-security-and-access-rights). Reading or writing a SACL requires `ACCESS_SYSTEM_SECURITY`, obtained by enabling `SeSecurityPrivilege` for the handle request [Microsoft Learn: MS-DTYP Access Check Algorithm Pseudocode](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/4f1bbcbb-814a-4c70-a11e-2a5b8779a6f9).

## How evaluation works

When a process calls `OpenService`, the system checks the requested access rights against the service object's descriptor [Microsoft Learn: Service Security and Access Rights](https://learn.microsoft.com/en-us/windows/win32/services/service-security-and-access-rights). The token supplies SIDs and privileges; the descriptor supplies owner and DACL; the requested mask determines which rights must be satisfied. That is the same evaluation model described canonically in [[permission-evaluation]]. Distribution groups contribute no SIDs, domain groups contribute SIDs according to token construction, and SID history can add former SIDs — membership in AD DS is not a service ACL entry. Privileges such as `SeTakeOwnershipPrivilege` are local to the computer and are not the same as DACL rights [Microsoft Learn: Privileges](https://learn.microsoft.com/en-us/windows/win32/secauthz/privileges).

Default grants in the cited documentation distinguish remote authenticated users (SCM connect only in newer versions) from local authenticated users, LocalSystem, and Administrators; a caller generally must be logged on interactively or use a service account to perform operations [Microsoft Learn: Service Security and Access Rights](https://learn.microsoft.com/en-us/windows/win32/services/service-security-and-access-rights). These are documented defaults, but they are environment-specific once descriptors are modified — verify the live descriptor.

## Common misconceptions

- **"Service ACLs live in AD."** They live in the local service database; a domain group SID may appear in a service DACL, but the descriptor is not an AD object attribute [Microsoft Learn: Service Security and Access Rights](https://learn.microsoft.com/en-us/windows/win32/services/service-security-and-access-rights).
- **"The service account determines who can start or stop the service."** The account determines the service's execution identity; caller rights come from the DACL and token [Microsoft Learn: Service Security and Access Rights](https://learn.microsoft.com/en-us/windows/win32/services/service-security-and-access-rights).
- **"A service omitted from an enumeration means it does not exist."** `EnumServicesStatusEx` silently omits services for which the caller lacks `SERVICE_QUERY_STATUS` [Microsoft Learn: Service Security and Access Rights](https://learn.microsoft.com/en-us/windows/win32/services/service-security-and-access-rights).

## Verification and defensive relevance

Read descriptors with `QueryServiceObjectSecurity`, or compare configured DACLs in [[acl-auditing]]; pay particular attention to `SERVICE_CHANGE_CONFIG`, `WRITE_DAC`, and `WRITE_OWNER` grants to non-administrative principals. Use [[effective-permissions]] with a resource-aware context when a particular caller's rights are in question, and treat results as local-machine evidence.

## Limitations — What this page does not tell you

This page does not cover Kerberos delegation, SPNs, gMSAs or other service-account identity mechanics, does not describe scheduled-task security descriptors, does not cover Group Policy service settings, and does not provide administrative recipes for modifying service ACLs. It does not calculate effective access for a named principal or enumerate custom rights defined by individual services.

## Related concepts

Service ACLs are [[security-descriptors]] enforced by the SCM, influenced by [[user-rights]] and privileges, and contrasted with [[ad-acls]] and [[registry-acls]] in [[where-permissions-exist]].
