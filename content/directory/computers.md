---
title: "Computers"
section: directory
slug: computers
aliases: ["Computer Account", "machine account"]
summary: "A computer is an AD DS object of class computer in the domain naming context that serves as the machine's security principal, carrying a SID, a servicePrincipalName and a protected machine credential."
evidence: configured
related:
  - security-principals
  - users
  - service-principal-names
  - groups
  - security-tokens
  - domain-controllers
  - ad-database-concepts
  - windows-laps
refs:
  - title: "Computer class"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/adschema/c-computer"
    section: "Computer class definition; subclass of User; attributes; possible superiors"
    date: "2018-05-31"
  - title: "Service-Principal-Name attribute"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows/win32/adschema/a-serviceprincipalname"
    section: "Attribute definition; indexed; in Global Catalog; classes used in"
    date: "2018-05-31"
  - title: "Security Identifiers (Windows Server)"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-identifiers"
    section: "What are SIDs; RID allocation; SIDs in tokens"
    date: "2025-06-26"
  - title: "Credentials Processes in Windows Authentication"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication"
    section: "LSA secrets including the computer AD DS account password; cached credentials"
    date: "2025-06-30"
  - title: "How the Data Store Works"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772829(v=ws.10)"
    section: "Data Store Architecture; DSA GUID and Invocation ID (archived)"
    date: "n.d."
---

## Overview

Active Directory Domain Services (AD DS) represents a domain-joined machine with a **computer object**, an LDAP entry of class `computer` [Microsoft Learn: Computer class](https://learn.microsoft.com/en-us/windows/win32/adschema/c-computer). The class is a subclass of `user`, so a computer object inherits the account machinery of [[users]] — it is a [[security-principals|security principal]] with an `objectSid`, a `sAMAccountName`, a [[security-descriptors|security descriptor]], and links to [[groups]] — while adding machine-specific attributes. This page describes the directory object; the protocols by which a machine proves its identity belong to [[authentication-fundamentals]].

## Where the data lives

Computer objects are domain objects and reside in the **domain naming context** replicated to the domain's domain controllers, not in the local SAM database of the member machine. Physically they are records in the `NTDS.dit` store on each DC ([[directory-data-storage]], [[ad-database-concepts]]) and are read and modified through [[ldap]]. A machine also has local state — its local SAM accounts, cached domain logon credentials and LSA secrets — which is **outside** the directory and must not be conflated with the computer object [Microsoft Learn: Credentials Processes in Windows Authentication](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication).

## Key attributes

| Attribute | Role | Evidence type |
|---|---|---|
| `objectGUID`, `objectSid` | Permanent object identity and authorization identity (domain SID plus RID) | source data |
| `cn`, `sAMAccountName` | RDN value and SAM account name inherited from `User` | configured |
| `dNSHostName` | DNS name of the machine, defined on the `computer` class | configured |
| `servicePrincipalName` | Names used for mutual authentication of services on the machine; multivalued, indexed and present in the Global Catalog | configured |
| `operatingSystem`, `operatingSystemVersion` | Machine platform metadata defined on the class | configured |
| `memberOf` | Back link exposing group memberships | derived |
| `nTSecurityDescriptor` | Owner, DACL and SACL governing directory operations on the object | configured |

The schema lists `servicePrincipalName` on `User`, inherited by `computer`, as names used for mutual authentication with a service instance [Microsoft Learn: Computer class](https://learn.microsoft.com/en-us/windows/win32/adschema/c-computer) [Microsoft Learn: Service-Principal-Name attribute](https://learn.microsoft.com/en-us/windows/win32/adschema/a-serviceprincipalname). SPN registration and name forms are covered on [[service-principal-names]]; only the storage fact is established here.

## Machine credentials and domain controllers

The machine's secret for its domain account is directory credential material, while the running system also holds an encrypted copy as an LSA secret for offline or startup use; these are distinct stores [Microsoft Learn: Credentials Processes in Windows Authentication](https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication). For a domain controller the picture has an extra layer: the DC is represented in the directory by a server object and a child `nTDSDSA` (NTDS Settings) object in the configuration partition, whose `invocationId` identifies the database instance and changes after a restore [Microsoft Learn: How the Data Store Works (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772829(v=ws.10)). That representation is the DC's directory-service identity, not the computer account itself; see [[domain-controllers]] and [[replication]]. The local Administrator password of a domain-joined machine can instead be managed by [[windows-laps]], which stores it in AD under the computer object.

## Relationships to principals, groups and ACLs

As a security principal, the computer has a SID with a RID from the domain's RID master; that SID can be a DACL trustee or appear in a [[security-tokens|token]] at machine or service logon [Microsoft Learn: Security Identifiers (Windows Server)](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-identifiers). Its group memberships feed the same [[group-membership-resolution|membership expansion]] as a user account; access outcomes are decided by [[permission-evaluation]] and [[ad-acls]]. The object's `nTSecurityDescriptor` controls who may modify its attributes — a different question from resource ACLs on the machine.

## How to verify

Read the object with [[powershell-ad]] or [[adsi-edit]] and compare `objectGUID`, `objectSid`, `dNSHostName`, `servicePrincipalName` and `nTSecurityDescriptor`. Verify group membership from stored links and from the actual token where access is in question, since a token is a logon-time snapshot.

## Common misconceptions

- **"The machine has no identity until a user logs on."** The computer account is a stored principal with its own SID and credentials.
- **"A computer object is the same thing as the DC's NTDS Settings object."** The former is in the domain partition; the latter is in the configuration partition and identifies the DSA/database instance.

## Limitations — What this page does not tell you

This page does **not** describe Kerberos or NTLM machine authentication, SPN registration rules, the Kerberos PAC, password or machine-credential rotation mechanics, how to join or unjoin a machine, or local SAM contents. Those belong to [[authentication-fundamentals]], [[service-principal-names]], [[kerberos-tickets]] and [[domain-controllers]]. It does not document the physical file layout of the store.

## Related concepts

- [[security-principals]] — the category of identity a computer object represents
- [[users]] — the parent class and shared account attributes
- [[service-principal-names]] — meaning and use of SPNs
- [[groups]] — memberships held by security principals
- [[security-tokens]] — runtime identity consumed by access checks
- [[domain-controllers]] — DCs, NTDS Settings and DSA identity
- [[ad-database-concepts]] — how the object is represented in the store
