---
title: "Service Security Model"
section: windows
slug: service-security-model
aliases: ["SCM Security", "Service SD", "Service Logon Right"]
summary: "A Windows service is governed by four separate decisions — who may manage the service object, which account it logs on as, what that account's token can reach, and whether its configuration was delivered by policy."
evidence: configured
related:
  - service-acls
  - service-accounts
  - security-tokens
  - user-rights
  - managed-service-accounts
  - security-principals
refs:
  - title: "Service Security and Access Rights"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/services/service-security-and-access-rights"
    section: "Access Rights for the Service Control Manager; Access Rights for a Service; default grants; version notes"
    date: "2018-05-31"
  - title: "Service Configuration"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/services/service-configuration"
    section: "Configuration and security descriptor APIs"
    date: "2018-05-31"
  - title: "Log on as a service"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/log-on-as-a-service"
    section: "Default values; policy management; security considerations"
    date: "2017-04-19"
  - title: "Service Accounts in Windows Server"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-service-accounts"
    section: "Overview; managed service account passwords; virtual accounts; choosing an account"
    date: "2026-09-14"
  - title: "Group Managed Service Accounts overview"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-managed-service-accounts/group-managed-service-accounts/group-managed-service-accounts-overview"
    section: "Feature description; software requirements"
    date: "2025-07-01"
  - title: "Credentials Processes in Windows Authentication"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication"
    section: "Credential input for application and service logon; services and kernel mode"
    date: "2025-06-30"
---

## Overview

The service security model is the set of Windows mechanisms that decide who may administer a service, which security principal a service runs as, and what that principal can subsequently access. It spans two namespaces that are often conflated: the Service Control Manager (SCM) and each service object are *securable objects* with their own access rights and [[security-descriptors]], while the running service operates with a [[security-tokens|security token]] created from its logon account. [[service-acls]] covers the descriptor and its ACEs in detail; this page covers the surrounding model and the boundaries between management, logon and resource access. Canonical account-type definitions live on [[service-accounts]] and [[managed-service-accounts]].

## Why this exists

A service is simultaneously a manageable object and a long-running security context. Control over the object and control over the context answer different questions. A principal may be able to query a service's status without being able to change its configuration; an account may hold the logon right without having access to the files the service reads. Treating "service permissions" as one thing obscures each boundary.

## Technical definition

The SCM and each service object have distinct access-right sets [Microsoft Learn: Service Security and Access Rights — SCM and service access rights](https://learn.microsoft.com/en-us/windows/win32/services/service-security-and-access-rights):

| Object | Representative rights |
|---|---|
| SCM | `SC_MANAGER_CONNECT`, `SC_MANAGER_CREATE_SERVICE`, `SC_MANAGER_ENUMERATE_SERVICE` |
| Service object | `SERVICE_CHANGE_CONFIG`, `SERVICE_START`, `SERVICE_STOP`, `SERVICE_QUERY_CONFIG`, `SERVICE_QUERY_STATUS` |
| Both | Standard rights such as `DELETE`, `READ_CONTROL`, `WRITE_DAC`, `WRITE_OWNER`, `ACCESS_SYSTEM_SECURITY` |

`SERVICE_CHANGE_CONFIG` is documented as the right that allows the executed binary to be changed, so it is an administrative-control boundary rather than a routine delegation [Microsoft Learn: Service Security and Access Rights — remarks](https://learn.microsoft.com/en-us/windows/win32/services/service-security-and-access-rights). By default, local authenticated users receive read/query rights on services and administrators receive full control; `OpenSCManager` and `OpenService` trigger the corresponding access checks against the SCM and service descriptors. Some default grants and the mutability of the SCM descriptor are version-dependent and should be verified on the target build [Microsoft Learn: Service Security and Access Rights — version notes](https://learn.microsoft.com/en-us/windows/win32/services/service-security-and-access-rights).

## Where the data lives

Service configuration — startup type, account, binary path, triggers — is read and written through `QueryServiceConfig`/`ChangeServiceConfig` and `QueryServiceConfig2`/`ChangeServiceConfig2`. The service object's security descriptor is read and written through `QueryServiceObjectSecurity`/`SetServiceObjectSecurity`; the SCM creates a default descriptor when the service is created [Microsoft Learn: Service Configuration](https://learn.microsoft.com/en-us/windows/win32/services/service-configuration). These descriptors live in the SCM database on the local computer, not in AD DS. Group Policy can deliver service startup and security settings through the [[security-settings-engine]], which is a separate *configured* source layered on top of local state [Microsoft Learn: Security policy settings — dependencies](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings).

## Service logon and account types

The SCM logs a service on with its designated account before starting it, presenting credentials to LSA; the service logon type produces a logon session and the corresponding special identity `S-1-5-6` (Service). The account must hold the *Log on as a service* right (`SeServiceLogonRight`), a computer-scoped [[user-rights|user right]] whose documented default holder is Network Service [Microsoft Learn: Log on as a service — defaults and policy management](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/log-on-as-a-service). Rights are captured when the token is created; changing the assignment does not retroactively rewrite an existing service token.

| Account family | Where managed | Architectural consequence |
|---|---|---|
| LocalSystem, Local Service, Network Service | Built-in, local | Distinct local privilege and network-identity profiles; no managed domain password |
| Traditional domain user account | AD DS object | Password and SPN administration is an operator responsibility |
| sMSA / gMSA | AD DS plus Windows | Windows manages the password; gMSA supports multiple hosts via Key Distribution Service keys and ACL-gated retrieval [Microsoft Learn: Group Managed Service Accounts overview](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-managed-service-accounts/group-managed-service-accounts/group-managed-service-accounts-overview) |
| Virtual account | Local, `NT SERVICE\<name>` | Accesses the network as the computer account, with no service password to manage [Microsoft Learn: Service Accounts in Windows Server — virtual accounts](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-service-accounts) |

Managed accounts shift password and SPN management toward Windows; the domain-joined account and its `servicePrincipalName` still determine Kerberos authentication behavior [Microsoft Learn: Credentials Processes — services and kernel mode](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication).

## Four separate questions

| Question | Answered by |
|---|---|
| Who may create or change the service? | SCM and service-object descriptors ([[service-acls]]) |
| Which account does it log on as, and may that account log on as a service? | Service configuration plus LSA account rights ([[user-rights]]) |
| What can the running service reach? | The service logon session's token against resource descriptors ([[security-tokens]], [[permission-evaluation]]) |
| Was the configuration delivered by policy? | GPO security settings merged into local state ([[security-settings-engine]]) |

A change to any one row does not answer the others. This is the configured-versus-effective boundary: the configured service account and descriptor describe intent; the effective result is the token actually running and the decisions actually made against resource ACLs.

## Common misconceptions

- **"Service permissions are the same as file permissions on the binary."** They are different object namespaces with different rights; the descriptor on the service object controls management of the service [Microsoft Learn: Service Security and Access Rights](https://learn.microsoft.com/en-us/windows/win32/services/service-security-and-access-rights).
- **"The service account's group membership alone determines access."** The token is a snapshot; [[group-membership-resolution]] and a new logon govern when changes appear.
- **"Removing a right from policy immediately reduces a running service's capability."** The change applies to tokens created afterward.

## Defensive relevance and verification

Inspect the SCM and service descriptors rather than assuming defaults, confirm the configured logon account, check the *Log on as a service* assignment on the local computer, and — where runtime truth matters — inspect the service process's token. `secedit /export /mergedpolicy /areas USER_RIGHTS` reports stored user rights, which is a different question from what a running token holds [Microsoft Learn: secedit export — /areas](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/secedit-export).

## Limitations — What this page does not tell you

This page does not enumerate every SCM or service right, document `msDS-GroupMSAMembership` and KDS internals in depth, list per-version default descriptors exhaustively, or state any specific computer's effective service state. It provides no abuse, escalation or persistence procedures, and it does not cover Kerberos delegation models, which belong to their own canonical pages.

## Related concepts

Management access is [[service-acls]]; account definitions are [[service-accounts]] and [[managed-service-accounts]], including the virtual-account family; runtime access depends on [[security-tokens]] and [[permission-evaluation]]; logon eligibility depends on [[user-rights]]; policy delivery depends on [[security-settings-engine]]. [[security-principals]] supplies the identity vocabulary.
