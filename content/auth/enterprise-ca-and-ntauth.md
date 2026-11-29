---
title: "Enterprise CA and NT Auth Store"
section: auth
slug: enterprise-ca-and-ntauth
aliases: ["NTAuth", "Enterprise CA", "Certificate Authority"]
summary: "An enterprise CA registers PKI objects in the Configuration Naming Context, including the NT Auth store whose CA certificates authorize certificate-based authentication; clients keep a separate local registry cache."
evidence: configured
related:
  - ad-certificate-services
  - certificate-templates
  - directory-partitions
  - authentication-fundamentals
  - kerberos-tickets
  - adsi-edit
  - data-limitations
refs:
  - title: "Decommission a Windows enterprise CA"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/certificates-and-public-key-infrastructure-pki/decommission-enterprise-certification-authority-and-remove-objects"
    section: "Step 6 – Remove CA objects from Active Directory; Step 7 – Delete certificates published to NtAuthCertificates"
    date: "2026-02-12"
  - title: "Import third-party certification authorities (CAs) into Enterprise NTAuth store"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/certificates-and-public-key-infrastructure-pki/import-third-party-ca-to-enterprise-ntauth-store"
    section: "More information; registry cache of NTAuth contents"
    date: "2026-02-12"
  - title: "What is the Certification Authority Role Service in Windows Server?"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-cs/certification-authority-role"
    section: "Enterprise and Standalone certification authorities; Root and subordinate certification authorities"
    date: "2023-06-20"
  - title: "Documentation index / edge and node inventory"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/_llms/blood-hound.txt"
    section: "AD CS edges: EnterpriseCAFor, RootCAFor, NTAuthStoreFor, TrustedForNTAuth"
    date: "n.d."
  - title: "SharpHound Data Collection and Permissions"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md"
    section: "Cert Services; AD CS objects collected from the Configuration Naming Context"
    date: "n.d."
---

## Overview

An **enterprise CA** is a certification authority integrated with Active Directory Domain Services (AD DS): it uses AD DS as a configuration and registration database, publishes certificates and CRLs to it, and uses templates to issue certificates [Microsoft Learn: Certification Authority Role Service](https://learn.microsoft.com/en-us/windows-server/identity/ad-cs/certification-authority-role). The **Enterprise NTAuth store** is the AD object that lists CAs trusted to issue certificates used for authentication. These are directory objects in the forest-wide Configuration Naming Context, distinct from the host-local registry cache a client consults. [[ad-certificate-services]] is the PKI hub; this page covers placement and trust only.

## Configuration NC placement

Installing Certificate Services on a domain member creates several objects under `CN=Public Key Services,CN=Services,CN=Configuration,<forest root>` [Microsoft Learn: Decommission a Windows enterprise CA](https://learn.microsoft.com/en-us/troubleshoot/windows-server/certificates-and-public-key-infrastructure-pki/decommission-enterprise-certification-authority-and-remove-objects):

| Container | Object class | Purpose |
|---|---|---|
| Certification Authorities | `certificationAuthority` | Holds the CA certificate |
| AIA | `certificateAuthority` | Published Authority Information Access location |
| CDP | `crlDistributionPoint` | Published CRL distribution point, under a server-named container |
| Enrollment Services | `pKIEnrollmentService` | Created by the enterprise CA; describes certificate types it issues, with permissions controlling who may enroll |
| Certificate Templates | `pKICertificateTemplate` | Forest-wide templates described in [[certificate-templates]] |
| NTAuthCertificates | object with multivalued `cACertificate` | CA certificates trusted for authentication |

These objects reside in one [[directory-partitions|Configuration partition]] replicated forest-wide, so enrollment services and trust lists are visible to all domains in the forest. Uninstalling a CA removes only its `pKIEnrollmentService` object by default; the other objects are retained because certificates the CA issued may still be outstanding [Microsoft Learn: Decommission a Windows enterprise CA](https://learn.microsoft.com/en-us/troubleshoot/windows-server/certificates-and-public-key-infrastructure-pki/decommission-enterprise-certification-authority-and-remove-objects).

## NT Auth trust and the local cache

The NTAuth store is located at `CN=NTAuthCertificates,CN=Public Key Services,CN=Services,CN=Configuration,DC=MyDomain,DC=com`, and published CA certificates are written to its multivalued `cACertificate` attribute. Windows Enterprise domain-joined CAs publish their own CA certificates automatically; publishing a third-party CA certificate is how an administrator indicates that the CA is trusted to issue smart-card logon or domain-controller certificates and that certificates it issues may be used for authentication [Microsoft Learn: Import third-party CAs into Enterprise NTAuth store](https://learn.microsoft.com/en-us/troubleshoot/windows-server/certificates-and-public-key-infrastructure-pki/import-third-party-ca-to-enterprise-ntauth-store).

The store's contents are cached locally at `HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\EnterpriseCertificates\NTAuth\Certificates`. That registry key is normally updated when Group Policy settings refresh and when the computer autoenrollment client-side extension runs; replication latency or the "Do not enroll certificates automatically" policy can leave it out of date [Microsoft Learn: Import third-party CAs into Enterprise NTAuth store](https://learn.microsoft.com/en-us/troubleshoot/windows-server/certificates-and-public-key-infrastructure-pki/import-third-party-ca-to-enterprise-ntauth-store). The AD object is the authoritative configured list; the registry value is observed host state that a given client actually uses.

This is a second trust decision alongside root trust: a root CA in the Trusted Root Certification Authorities store terminates a chain, while NTAuth membership indicates which CAs may issue certificates for AD authentication [Microsoft Learn: Certification Authority Role Service](https://learn.microsoft.com/en-us/windows-server/identity/ad-cs/certification-authority-role) [Microsoft Learn: Import third-party CAs into Enterprise NTAuth store](https://learn.microsoft.com/en-us/troubleshoot/windows-server/certificates-and-public-key-infrastructure-pki/import-third-party-ca-to-enterprise-ntauth-store). Smart-card logon and domain controller certificates depend on that distinction, which connects PKI configuration to [[authentication-fundamentals]] and [[kerberos-tickets]].

## Modeled view and limitations

A graph tool collects the Configuration NC PKI objects over LDAP and can model relationships such as `EnterpriseCAFor`, `RootCAFor`, `NTAuthStoreFor` and `TrustedForNTAuth` [SpecterOps: edge and node inventory](https://bloodhound.specterops.io/_llms/blood-hound.txt) [SpecterOps: SharpHound Data Collection and Permissions](https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md). These are modeled relationships derived from collected objects, not a chain-building engine or a live client trust check; see [[data-limitations]].

## Misconceptions

- **"Trusting the root is the same as NTAuth membership."** Root trust and authorization to issue authentication certificates are separate decisions stored in different places.
- **"NT Auth is per domain."** The store is in the forest Configuration partition; only the registry cache is host-local.
- **"The registry cache is authoritative."** It is a client-side copy that can lag the directory value.

## Limitations — What this page does not tell you

This page does not describe certificate chain construction, CRL or OCSP checking, certificate-to-account mapping algorithms, smart-card provisioning, or any misuse procedure. It cannot tell you the effective NTAuth list on a particular client without inspecting that host's registry cache, and it does not cover CA-host registry configuration beyond the distinction noted in [[ad-certificate-services]].

## Related concepts

- [[ad-certificate-services]] — PKI roles and the directory/host configuration split
- [[certificate-templates]] — objects in the same Configuration NC subtree
- [[directory-partitions]] — Configuration partition replication
- [[authentication-fundamentals]] — where certificate-based proof of identity fits
- [[kerberos-tickets]] — domain controller certificate usage
- [[adsi-edit]] — inspecting the directory objects
- [[data-limitations]] — limits of the modeled trust view
