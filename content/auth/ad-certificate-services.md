---
title: "AD Certificate Services (AD CS)"
section: auth
slug: ad-certificate-services
aliases: ["AD CS", "PKI", "Active Directory Certificate Services"]
summary: "AD CS is the Windows Server public-key-infrastructure role whose components span AD directory objects, host-local CA configuration and client trust stores; its effective behavior is not fully described by any single store."
evidence: configured
related:
  - certificate-templates
  - enterprise-ca-and-ntauth
  - directory-partitions
  - authentication-fundamentals
  - acl-collection
  - data-limitations
  - service-principal-names
refs:
  - title: "What is Active Directory Certificate Services in Windows Server?"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-cs/active-directory-certificate-services-overview"
    section: "Key features; Benefits"
    date: "2026-05-12"
  - title: "What is the Certification Authority Role Service in Windows Server?"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-cs/certification-authority-role"
    section: "Enterprise and Standalone certification authorities; Root and subordinate certification authorities"
    date: "2023-06-20"
  - title: "Certificate template concepts in Windows Server"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-cs/certificate-template-concepts"
    section: "Certificate templates stored in AD DS; template versions"
    date: "2024-02-18"
  - title: "SharpHound Data Collection and Permissions"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md"
    section: "Cert Services; CA/DC Registry"
    date: "n.d."
  - title: "Documentation index / edge and node inventory"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/_llms/blood-hound.txt"
    section: "AD CS edges: Enroll, ManageCA, NTAuthStoreFor, ADCSESC*"
    date: "n.d."
  - title: "Introduction to BloodHound"
    author: "SpecterOps"
    url: "https://bloodhound.specterops.io/get-started/introduction.md"
    section: "Attack Path; Enterprise vs Community Edition; OpenGraph"
    date: "n.d."
---

## Overview

Active Directory Certificate Services (AD CS) is the Windows Server role that issues and manages public-key-infrastructure certificates for encryption, digital signing and authentication of users, computers and services [Microsoft Learn: AD CS overview](https://learn.microsoft.com/en-us/windows-server/identity/ad-cs/active-directory-certificate-services-overview). This page is the PKI hub: it places the certification authority (CA) roles, certificate templates, enrollment and the NT Auth store in one architecture, and makes explicit the distinction between configuration stored in AD DS and configuration stored on the CA host in the registry. Detailed template attributes and enrollment rights live in [[certificate-templates]]; configuration-naming-context placement and CA trust live in [[enterprise-ca-and-ntauth]].

## Why this exists

A certificate binds an identity to a public key and is useful only if the issuer is trusted and the subject verified. An enterprise PKI must answer three separable questions: who may request which certificate, which CA may issue it, and which CAs clients trust for a given purpose. AD CS places those answers in different layers — forest-replicated directory objects, a CA host service with local configuration, and client certificate stores. Treating one layer as the whole answer produces incorrect conclusions about effective behavior.

## Technical definition and role services

AD CS is a set of role services. The Certification Authority service issues, revokes, renews and publishes certificates and revocation information; Web Enrollment supports browser requests; the Online Responder answers Online Certificate Status Protocol queries; the Network Device Enrollment Service serves devices without domain accounts; and the Enrollment Policy and Enrollment Web Services support policy-based enrollment for non-domain-joined or disconnected clients [Microsoft Learn: AD CS overview](https://learn.microsoft.com/en-us/windows-server/identity/ad-cs/active-directory-certificate-services-overview).

Two independent axes classify a CA. **Enterprise versus standalone** describes AD DS integration: enterprise CAs publish certificates and CRLs to AD DS, use certificate templates, and use directory data such as user accounts and security groups to approve or deny requests; standalone CAs do not require AD DS and do not use templates. **Root versus subordinate** describes hierarchy position: a self-signed root terminates the chain, while subordinate CAs may be intermediate (policy) or issuing CAs [Microsoft Learn: Certification Authority Role Service](https://learn.microsoft.com/en-us/windows-server/identity/ad-cs/certification-authority-role). Only enterprise CAs support automated approval and autoenrollment, which is why the common design is an offline standalone root with online enterprise issuing CAs.

## Architecture — where the information resides

**Directory data.** An enterprise CA registers itself in the Configuration Naming Context under `CN=Public Key Services,CN=Services,CN=Configuration`: enrollment services, CA certificates under Certification Authorities and AIA, CRL distribution points under CDP, templates, and trusted CA certificates in NTAuthCertificates. These LDAP objects replicate through [[directory-partitions]] and are readable by default by broad principal sets [Microsoft Learn: Decommission a Windows enterprise CA](https://learn.microsoft.com/en-us/troubleshoot/windows-server/certificates-and-public-key-infrastructure-pki/decommission-enterprise-certification-authority-and-remove-objects).

**Host-local configuration.** The CA service also keeps configuration on the CA host under `SYSTEM\CurrentControlSet\Services\CertSvc\Configuration\<CA Name>`, including the CA security descriptor, enrollment-agent rights, policy-module flags and role-separation state. This is Windows configuration data, not directory data. Crucially, the CA registry security descriptor holds the *effective* permissions: changes to it are replicated to the AD copy, but changes to the AD copy are not replicated back to the registry [SpecterOps: SharpHound Data Collection and Permissions](https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md). An analyst reading only the LDAP object may therefore see a different authorization picture from the CA's own effective one — the configured-versus-effective distinction expressed through [[source-vs-result]].

**Client state.** Clients hold trust decisions in local certificate stores and in a registry cache of the NT Auth list; those are observed host state, not the authoritative directory copy. [[enterprise-ca-and-ntauth]] covers that split in detail.

## How enrollment works

A template is published to an enterprise CA; a requester with the required rights on the template and the enrollment-service object submits a request; the CA applies the template's rules and issues or denies it; autoenrollment is driven by Group Policy configuration. Only enterprise CAs can issue certificates based on templates, and templates are stored in AD DS for use by every CA in the forest [Microsoft Learn: Certificate template concepts](https://learn.microsoft.com/en-us/windows-server/identity/ad-cs/certificate-template-concepts). For authentication use, the issuing CA must also be trusted in the NT Auth store — a separate decision from root-chain trust.

## Relationships and a modeled view

AD CS intersects identity in several ways: domain controllers need certificates for Kerberos authentication and smart-card logon; service accounts can hold certificates; and template or CA ACLs grant enrollment rights to principals, which links PKI configuration to [[ad-acls]] and [[permission-evaluation]]. A graph tool models a subset of this: it collects certificate-service objects via LDAP plus CA and domain-controller registry values, then creates edges such as `Enroll`, `ManageCA`, `NTAuthStoreFor`, `IssuedSignedBy` and composite `ADCSESC*` relationships [SpecterOps: edge and node inventory](https://bloodhound.specterops.io/_llms/blood-hound.txt) [SpecterOps: Introduction to BloodHound](https://bloodhound.specterops.io/get-started/introduction.md).

Those edges encode **preconditions modeled by the tool** — collected template ACLs, CA configuration and registry flags — not a claim that a path is exploitable. Several edges require registry data; where enrollment-agent restrictions were not collected, the model assumes no restrictions, an explicit default assumption rather than an observation [SpecterOps: SharpHound Data Collection and Permissions](https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md). A graph is a point-in-time model, not a live configuration evaluator or authoritative source of effective permissions; see [[data-limitations]], [[what-bh-does-not-represent]] and [[acl-collection]]. No abuse conditions or procedures are enumerated here.

## Concrete example

An enterprise issuing CA has published a template to domain controllers. A domain controller requests a certificate; the CA applies the template's rules, and clients that trust the root and find the issuing CA in NT Auth can validate it. If the CA registry security descriptor changed but the AD copy did not, the CA's effective enrollment permissions differ from the LDAP view — the reason both stores must be examined.

**Figure: AD CS configuration across directory, CA host and clients.**

```mermaid
flowchart TD
    CONFIG["Configuration NC: Public Key Services"] --> TPL["Certificate templates"]
    CONFIG --> ENROLL["Enrollment Services: pKIEnrollmentService"]
    CONFIG --> NTAUTH["NTAuthCertificates"]
    CONFIG --> AIA["AIA and CDP objects"]
    CA["CA host: CertSvc service"] --> REG["Registry: effective CA security descriptor"]
    CA --> ENROLL
    CA --> TPL
    CLIENT["Client / autoenrollment via GPO"] --> ENROLL
    CLIENT --> NTAUTH
    REG -.->|"replicates to AD copy, not back"| CONFIG
    BH["Graph AD CS edges: modeled view"] -.-> CONFIG
    BH -.-> REG
```

Solid arrows are object or configuration relationships; dashed arrows show a one-way replication direction or a tool's modeled view rather than a direct LDAP link. Related pages: [[certificate-templates]], [[enterprise-ca-and-ntauth]], [[graph-modeling]].

**Sources:** [Microsoft Learn: AD CS overview](https://learn.microsoft.com/en-us/windows-server/identity/ad-cs/active-directory-certificate-services-overview); [Microsoft Learn: Certification Authority Role Service](https://learn.microsoft.com/en-us/windows-server/identity/ad-cs/certification-authority-role); [SpecterOps: SharpHound Data Collection and Permissions](https://bloodhound.specterops.io/collect-data/sharphound-data-permissions.md).

## Common misconceptions

- **"Enterprise/standalone means root/subordinate."** These are separate axes: AD DS integration and hierarchy position.
- **"The AD copy of a CA security descriptor is authoritative."** The registry copy is effective; replication flows registry to AD, not the reverse.
- **"A modeled AD CS edge proves a usable path."** It represents collected preconditions and may depend on registry data or default assumptions.

## Defensive / administrative relevance

Separate the roles of CA administrator, certificate manager, enrollment agent and auditor; role separation supplements rather than replaces CA access controls or private-key protection. Review both directory objects and CA-host registry configuration when assessing enrollment permissions and which principals may manage the CA. Template subject control, enrollment-agent scope and template ownership are configuration conditions to review, not procedures [Microsoft Learn: Certification Authority Role Service](https://learn.microsoft.com/en-us/windows-server/identity/ad-cs/certification-authority-role).

## Verification and investigation

Enumerate `pKIEnrollmentService`, template and NT Auth objects with [[powershell-ad]] or [[adsi-edit]]; inspect the CA host registry for the effective descriptor and flags; compare the copies. Distinguish configured intent from observed client trust with [[configuration-verification]] and [[evidence-and-verification]]. For the tool-derived view, see [[acl-collection]] and [[data-limitations]].

## Tooling

[[aduc]] and [[adsi-edit]] show directory objects, [[powershell-ad]] supports bulk queries, and [[bloodhound-tool]] displays the modeled subset with the limits above.

## Limitations — What this page does not tell you

This page does not give template attribute syntax ([[certificate-templates]]), the exact Configuration Naming Context object layout and NT Auth mechanics ([[enterprise-ca-and-ntauth]]), PKI chain-building algorithms, CRL/OCSP processing internals, or cryptographic details. It does not enumerate ESC conditions or describe any abuse procedure; the modeled edges are described only as a tool-view with preconditions. It cannot tell you the effective permissions of a specific CA without reading that host's registry configuration, nor whether a modeled edge is exploitable in a particular environment.

## Related concepts

- [[certificate-templates]] — template objects, rights and security descriptors
- [[enterprise-ca-and-ntauth]] — configuration NC placement and CA trust
- [[directory-partitions]] — where PKI objects are replicated
- [[authentication-fundamentals]] — how certificates participate in proving identity
- [[acl-collection]] — how AD CS ACLs are collected
- [[data-limitations]] — what a collected graph cannot establish
- [[what-bh-does-not-represent]] — blind spots in the modeled view
