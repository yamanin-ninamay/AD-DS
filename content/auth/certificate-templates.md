---
title: "Certificate Templates"
section: auth
slug: certificate-templates
aliases: ["Certificate Template", "Enrollment Rights"]
summary: "A certificate template is an AD object in the Configuration Naming Context whose attributes define issued-certificate properties and whose security descriptor controls Read, Enroll and Autoenroll rights."
evidence: configured
related:
  - ad-certificate-services
  - security-descriptors
  - guids-and-extended-rights
  - ad-acls
  - permission-evaluation
  - enterprise-ca-and-ntauth
  - effective-permissions
refs:
  - title: "Certificate template concepts in Windows Server"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-cs/certificate-template-concepts"
    section: "Templates stored in AD DS; template versions; default templates"
    date: "2024-02-18"
  - title: "[MS-CRTD]: Determining Enrollment Permission of an End Entity for a Template"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-crtd/4be42fa6-c421-4763-890b-07a9ab5a319d"
    section: "Processing rules for Template_ntSecurityDescriptor and Requester_SID"
    date: "2025-04-07"
  - title: "[MS-ADSC]: Class pKICertificateTemplate"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adsc/db4b45f7-e57a-4ae1-9b8f-1b107b69d98c"
    section: "Class definition; systemMayContain attribute list; defaultSecurityDescriptor"
    date: "2024-04-23"
  - title: "Decommission a Windows enterprise CA"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/certificates-and-public-key-infrastructure-pki/decommission-enterprise-certification-authority-and-remove-objects"
    section: "Step 6 – Remove CA objects from Active Directory; Certificate Templates folder"
    date: "2026-02-12"
  - title: "SharpHound Data Collection and Permissions"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md"
    section: "Cert Services; AD CS enrollment ACL data"
    date: "n.d."
---

## Overview

A **certificate template** is an AD DS object that sets the rules and defaults a CA applies to incoming certificate requests and gives the client instructions for constructing a valid request. Only an enterprise CA can issue certificates based on templates; the templates are stored in AD DS for use by every CA in the forest [Microsoft Learn: Certificate template concepts](https://learn.microsoft.com/en-us/windows-server/identity/ad-cs/certificate-template-concepts). This page covers the template object, its attributes and its security descriptor; the CA hierarchy and trust decisions live in [[ad-certificate-services]] and [[enterprise-ca-and-ntauth]].

## Where the data lives

Templates are objects of class `pKICertificateTemplate`, held in the Certificate Templates folder under Public Key Services in the Configuration Naming Context — a forest-wide partition, not a per-domain store. The schema definition lists attributes such as `pKIKeyUsage`, `pKIExtendedKeyUsage`, `pKIExpirationPeriod`, `pKIOverlapPeriod`, `pKIMaxIssuingDepth`, `pKIEnrollmentAccess`, `pKIDefaultCSPs`, `pKIDefaultKeySpec`, `pKICriticalExtensions`, `msPKI-RA-Signature`, `msPKI-RA-Policies`, `msPKI-RA-Application-Policies`, `msPKI-Template-Schema-Version`, `msPKI-Template-Minor-Revision`, `msPKI-Supersede-Templates`, `msPKI-Private-Key-Flag`, `msPKI-Minimal-Key-Size`, `msPKI-Enrollment-Flag`, `msPKI-Certificate-Policy`, `msPKI-Certificate-Name-Flag`, `msPKI-Certificate-Application-Policy`, `msPKI-Cert-Template-OID`, `flags` and `displayName`, and assigns a default security descriptor [Microsoft Learn: MS-ADSC pKICertificateTemplate](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adsc/db4b45f7-e57a-4ae1-9b8f-1b107b69d98c) [Microsoft Learn: Decommission a Windows enterprise CA](https://learn.microsoft.com/en-us/troubleshoot/windows-server/certificates-and-public-key-infrastructure-pki/decommission-enterprise-certification-authority-and-remove-objects).

Three attribute groups are useful to distinguish:

| Group | Examples | Role |
|---|---|---|
| Issued-certificate properties | `pKIKeyUsage`, `pKIExtendedKeyUsage`, `msPKI-Certificate-Application-Policy`, `pKIExpirationPeriod` | Describe what the resulting certificate asserts and how long it is valid |
| Request and issuance behavior | `msPKI-Enrollment-Flag`, `msPKI-Certificate-Name-Flag`, `msPKI-RA-Signature`, `msPKI-Supersede-Templates` | Control how the subject is named, whether approval is required and which template replaces which |
| Object metadata | `displayName`, `msPKI-Cert-Template-OID`, `msPKI-Template-Schema-Version`, `nTSecurityDescriptor` | Identify the template and carry its access-control configuration |

Template **versions** determine which features are available: version 1 supports basic needs and is installed by default; version 2 (Windows Server 2003 and later) adds configurable request/issuance behavior and autoenrollment; version 3 adds Suite B algorithm support [Microsoft Learn: Certificate template concepts](https://learn.microsoft.com/en-us/windows-server/identity/ad-cs/certificate-template-concepts). Version support is therefore version-dependent and should be verified against the CA and client operating systems.

## Enrollment rights and the security descriptor

Enrollment is an access decision on a directory object. The template's `nTSecurityDescriptor` supplies the DACL whose entries name requester SIDs and rights. The protocol specification states the rule directly: with `Template_ntSecurityDescriptor` and `Requester_SID` as inputs, enrollment is granted when the DACL contains an object-allowed ACE whose SID matches the requester, whose type is `ACCESS_ALLOWED_OBJECT_ACE_TYPE` and whose `ObjectType` is the Enroll GUID with the required mask bit; a plain allowed ACE with that bit also qualifies, while the corresponding object-denied ACE denies enrollment [Microsoft Learn: MS-CRTD enrollment permission](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-crtd/4be42fa6-c421-4763-890b-07a9ab5a319d). This is why Enroll and Autoenroll are described as **extended rights** — they are identified by GUIDs inside object ACEs rather than by a simple access mask; see [[guids-and-extended-rights]] and [[security-descriptors]].

The descriptor is **configured** data. Whether a given principal can actually enroll depends on token composition, group resolution and ACE evaluation — the domain covered by [[permission-evaluation]] and distinguished from configured ACEs by [[effective-permissions]]. The template ACL also governs reading the template and, separately, editing it; those are distinct rights on the same [[ad-acls|directory object ACL]]. The domain controller and the issuing CA must be able to read the template, so removing broad reader groups requires explicitly granting the CAs that access.

## Publication and collection

A template must be published to an enterprise CA before clients can enroll against it; directory object and link data can be enumerated over LDAP by default, and a graph tool models template enrollment permissions from collected security descriptors [SpecterOps: SharpHound Data Collection and Permissions](https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md). Such a modeled edge represents collected ACL preconditions, not an evaluated enrollment decision or a claim that any particular configuration is usable.

## Misconceptions

- **"Templates live on the CA server."** They are AD objects in the Configuration Naming Context; the CA references them.
- **"An Enroll ACE guarantees effective enrollment."** It is configured access; token and evaluation conditions still apply.
- **"All templates are issued."** Publication to a CA is a separate step from template existence.

## Limitations — What this page does not tell you

This page does not enumerate every template attribute, give exact GUID or bit values, describe chain building or certificate mapping, document CA registry flags, or provide any misuse procedure. It cannot tell you whether a specific principal can enroll on a specific CA without evaluating that principal's token against the template and enrollment-service ACLs, and it does not describe host-local certificate stores.

## Related concepts

- [[ad-certificate-services]] — the PKI hub and role services
- [[security-descriptors]] — owner, DACL and SACL structure
- [[guids-and-extended-rights]] — extended rights in object ACEs
- [[ad-acls]] — directory object ACLs
- [[permission-evaluation]] — configured ACE versus evaluated access
- [[enterprise-ca-and-ntauth]] — where templates are stored and trusted
- [[effective-permissions]] — the evaluated result
