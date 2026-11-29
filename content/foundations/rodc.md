---
title: "Read-Only Domain Controllers"
section: foundations
slug: rodc
aliases: ["RODC", "Filtered Replication", "Credential Caching", "PRP"]
summary: "A read-only domain controller holds a filtered inbound-only directory replica and a per-server credential cache governed by the Password Replication Policy."
related:
  - domain-controllers
  - replication
  - sites-and-subnets
  - directory-partitions
  - ad-dns-and-dc-locator
  - functional-levels
  - ad-schema
  - kerberos-architecture
refs:
  - title: "RODC Features"
    author: "Microsoft (Archiveddocs)"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-r2-and-2008/cc753223(v=ws.10)"
    section: "Read-only DB; unidirectional replication; krbtgt; ARS; read-only DNS; default FAS list"
    date: "2012-07-02"
  - title: "RODC Filtered Attribute Set, Credential Caching, and the Authentication Process with an RODC"
    author: "Microsoft (Archiveddocs)"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-r2-and-2008/cc753459(v=ws.10)"
    section: "FAS; PRP attributes; default allow/deny; Revealed / Authenticated lists"
    date: "2012-05-28"
  - title: "Password Replication Policy"
    author: "Microsoft (Archiveddocs)"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-r2-and-2008/cc730883(v=ws.10)"
    section: "PRP as ACL; default groups; Denied precedence; clearing cached passwords"
    date: "2012-07-02"
  - title: "Administrator Role Separation"
    author: "Microsoft (Archiveddocs)"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-r2-and-2008/cc753170(v=ws.10)"
    section: "Two-stage promotion; delegated maintenance; scope limits"
    date: "2012-05-28"
  - title: "Read-Only DCs and the Active Directory Schema"
    author: "Microsoft (Win32 docs)"
    url: "https://learn.microsoft.com/en-us/windows/win32/ad/rodc-and-active-directory-schema"
    section: "RO-PAS / FAS via searchFlags; confidential marking; system-critical attributes"
    date: "2024-09-05"
  - title: "Prerequisites for Deploying a Read-Only Domain Controller"
    author: "Microsoft (Archiveddocs)"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-r2-and-2008/cc731243(v=ws.10)"
    section: "FFL / DFL 2003; adprep forestprep / domainprep / rodcprep; writable DC + NS record"
    date: "2012-05-28"
  - title: "Appendix A: RODC Technical Reference Topics"
    author: "Microsoft (Archiveddocs)"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-r2-and-2008/cc754218(v=ws.10)"
    section: "DNS updates / RSO; credential attributes; full auth flow; cross-domain"
    date: "2012-05-28"
  - title: "[MS-ADTS] Glossary"
    author: "Microsoft Open Specifications"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/b645c125-a7da-4097-84a1-2fa7cea07714"
    section: "RODC; filtered attribute set; filtered partial NC replica; default NC"
    date: "2026-10-26"
  - title: "[MS-ADTS] msDS-RevealedList"
    author: "Microsoft Open Specifications (v-meghnajain)"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/4ffbc8e2-4701-492b-a63b-29f76ec62b15"
    section: "Construction from msDS-RevealedUsers; AD DS only"
    date: "2026-08-24"
  - title: "Steps for Deploying an RODC"
    author: "Microsoft (Archiveddocs)"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-r2-and-2008/cc754629(v=ws.10)?WT.mc_id=ravikirans"
    section: "rodcprep updates DNS application partition permissions; writable 2008 DC"
    date: "2012-07-02"
  - title: "RODC Installation"
    author: "Microsoft (Archiveddocs)"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-r2-and-2008/cc731970(v=ws.10)"
    section: "No in-place conversion of a Windows Server 2003 DC"
    date: "n.d."
---

## Overview

A read-only domain controller (RODC) is a [[domain-controllers|domain controller]] holding a **filtered, read-only replica** of the partitions an equivalent writable DC holds, plus a restricted credential cache. Its mechanisms are a read-only database, the filtered attribute set, inbound-only replication, the Password Replication Policy, administrator role separation and read-only DNS [Microsoft Learn: RODC Features (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-r2-and-2008/cc753223(v=ws.10)). Formally it accepts no originating updates, performs no outbound replication and cannot be a PDC; its default NC is a **filtered partial NC replica** [Microsoft Learn: MS-ADTS Glossary](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/b645c125-a7da-4097-84a1-2fa7cea07714).

## Why this exists

Branch offices need local authentication and file/print service but often lack physical security, WAN guarantees and local expertise. The schema documentation frames the goal as branch users logging on with no WAN connectivity to hub sites [Microsoft Learn: Read-Only DCs and the Active Directory Schema](https://learn.microsoft.com/en-us/windows/win32/ad/rodc-and-active-directory-schema). Unidirectional replication means local tampering cannot flow back to writable DCs [Microsoft Learn: RODC Features (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-r2-and-2008/cc753223(v=ws.10)).

## Technical definition

Object coverage is nearly complete but selectively filtered. An RODC holds schema, configuration, the domain NC and (if DNS is installed) DNS application partitions, **except** FAS attributes and credentials other than its own computer account and a per-RODC `krbtgt` [Microsoft Learn: RODC FAS and Credential Caching (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-r2-and-2008/cc753459(v=ws.10)). Two gates differ: **FAS** is a forest-wide, schema-driven attribute set withheld from every RODC; **PRP** decides which accounts' credentials may reach one specific RODC [Microsoft Learn: RODC FAS and Credential Caching (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-r2-and-2008/cc753459(v=ws.10)).

## Architecture / where the information resides

| Datum | Storage location | Evidence type |
| --- | --- | --- |
| FAS membership | `searchFlags` on attribute schema objects in the Schema NC | **configured (forest-wide)** |
| Default FAS attributes | `ms-PKI-DPAPIMasterKeys`, `ms-PKI-AccountCredentials`, `ms-PKI-RoamingTimeStamp`, `ms-FVE-KeyPackage`, `ms-FVE-RecoveryPassword`, `ms-TPM-OwnerInformation` | **source data** |
| Cached credentials | Attributes *inside the AD database*, not a separate store: `ATT_UNICODE_PWD`, `ATT_DBCS_PWD` (LM, deprecated), `ATT_NT_PWD_HISTORY`, `ATT_LM_PWD_HISTORY`, `ATT_SUPPLEMENTAL_CREDENTIALS` | **source data** (approximately five of roughly twelve documented attributes) |
| PRP decision | `msDS-RevealOnDemandGroup` (Allowed) and `msDS-NeverRevealGroup` (Denied) on the RODC computer object in the domain NC | **configured** |
| Current cache contents | `msDS-RevealedList`, a constructed attribute derived from `msDS-RevealedUsers` | **derived (effective now)** |
| Authentication exposure | `msDS-AuthenticatedToAccountList`, the backlink of `msDS-AuthenticatedAtDC` on user/computer objects | **observed** |
| Per-RODC KDC key | A distinct `krbtgt` account and password | **configured** |
| DNS zone data | DNS application partitions, held read-only when DNS is installed | **source data** |

FAS is dynamic and forest-wide; system-critical attributes (`schemaFlagsEx & 0x1`) cannot be added, and custom FAS attributes should be marked confidential so a compromised RODC cannot read them from a writable DC [Microsoft Learn: Read-Only DCs and the Active Directory Schema](https://learn.microsoft.com/en-us/windows/win32/ad/rodc-and-active-directory-schema). `msDS-RevealedList` is system-only, multivalued, computed from `msDS-RevealedUsers` metadata, and present on RODC computer objects in AD DS only [Microsoft Learn: MS-ADTS msDS-RevealedList](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/4ffbc8e2-4701-492b-a63b-29f76ec62b15).

## Relevant components

The hub needs a writable Windows Server 2008+ DC hosting DNS with an NS record for the zone [Microsoft Learn: Prerequisites for Deploying an RODC (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-r2-and-2008/cc731243(v=ws.10)). [[sites-and-subnets]] drives client preference; [[replication]] carries the inbound replica and RSO transfers; [[ad-dns-and-dc-locator]] supplies read-only DNS; [[functional-levels]] sets minimum versions; [[ad-schema]] defines FAS.

## How it works

**Replication.** Writable partners do not pull from the RODC, and the RODC performs no outbound replication. LDAP writes are referred to a writable DC in the hub; SYSVOL also replicates read-only via DFSR [Microsoft Learn: RODC Features (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-r2-and-2008/cc753223(v=ws.10)).

**PRP evaluation.** The PRP is an ACL enforced on the *writable* DC when a request to replicate credentials arrives. Denied entries win over Allowed entries, including via nested group membership. The default Denied list includes Account Operators, Server Operators, Backup Operators, Administrators and the Denied RODC Password Replication Group (which contains Enterprise Domain Controllers, Enterprise Read-Only Domain Controllers, Group Policy Creator Owners, Domain Admins, Cert Publishers, Enterprise Admins, Schema Admins and the domain-wide `krbtgt`); Allowed defaults to the empty Allowed RODC Password Replication Group [Microsoft Learn: Password Replication Policy (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-r2-and-2008/cc730883(v=ws.10)). Being Allowed means *cacheable*, not cached: passwords may be prepopulated with `repadmin /rodcpwdrepl` or ADUC, otherwise they are pulled after a successful authentication [Microsoft Learn: RODC FAS and Credential Caching (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-r2-and-2008/cc753459(v=ws.10)).

**Authentication and `krbtgt` isolation.** An AS request reaching an RODC with no cached credentials is forwarded to a writable DC, which authenticates the principal and applies the PRP before credentials are replicated to the RODC via RSO. A TGT signed with the domain `krbtgt` cannot be decrypted by the RODC, so a TGS request fails with `KDC_ERR_TGT_REVOKED`; the client reissues an AS request and receives a TGT signed with the RODC's own `krbtgt`. For resources in other sites, a writable DC decrypts that TGT and **recalculates the PAC** [Microsoft Learn: Appendix A (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-r2-and-2008/cc754218(v=ws.10)). Local logon therefore requires *both* user and computer credentials cached; cross-domain authentication fails without the WAN because an RODC lacks the trust password [Microsoft Learn: Appendix A (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-r2-and-2008/cc754218(v=ws.10)). See [[kerberos-architecture]] and [[authentication-fundamentals]].

**DNS and administration.** An RODC running DNS returns a referral via the SOA answer; the client updates a writable DNS server, and the RODC later retrieves the single object via RSO. Documented Windows Server 2008-era defaults are `DsRemoteReplicationDelay` 30 s and `DSPollingInterval` 3 min (30–210 s total) — **version-dependent**, with registry overrides under `HKLM\SYSTEM\CurrentControlSet\Services\DNS\Parameters` [Microsoft Learn: Appendix A (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-r2-and-2008/cc754218(v=ws.10)). Administrator role separation is two-stage: a domain administrator precreates the computer account, sets the PRP and names a delegated principal; the delegated administrator then attaches the server on site and performs local maintenance only [Microsoft Learn: Administrator Role Separation (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-r2-and-2008/cc753170(v=ws.10)).

## Concrete example

A branch RODC serves a user on the Allowed List and a privileged group on the Denied List. With no cached credential on first logon it forwards the AS request to the hub and caches the user's secret after the writable DC applies the PRP; the principal then appears in `msDS-RevealedList` and `msDS-AuthenticatedToAccountList`. During a WAN outage local logon still works, but cross-domain resource access fails, and the denied account's credentials are never replicated.

## Diagram

**Figure: RODC replication boundary and credential flow.**

```mermaid
flowchart LR
  W["Writable DC in hub"] -->|"inbound AD replication"| R["RODC in branch"]
  W -->|"read-only DFSR SYSVOL"| R
  F["Filtered Attribute Set — schema searchFlags"] -.->|"withheld"| R
  W -->|"RSO: approved credentials"| R
  C["Branch client: AS request"] --> R
  R -->|"not cached → forward AS"| W
  P["PRP attributes on RODC computer object"] --> R
  K["Per-RODC krbtgt"] --> R
  R --> L["Revealed List / Authenticated-to List"]
  click W "domain-controllers.html" "Domain Controllers"
  click F "ad-schema.html" "AD Schema"
  click K "kerberos-architecture.html" "Kerberos Architecture"
  click P "directory-partitions.html" "Directory Partitions"
```

**Legend:** solid arrows are data/authentication flows; the dotted arrow marks withheld attributes. `RSO` = replicate-single-object. **Sources:** [Microsoft Learn: RODC Features (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-r2-and-2008/cc753223(v=ws.10)), [Microsoft Learn: RODC FAS and Credential Caching (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-r2-and-2008/cc753459(v=ws.10)), [Microsoft Learn: Password Replication Policy (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-r2-and-2008/cc730883(v=ws.10)), [Microsoft Learn: MS-ADTS Glossary](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/b645c125-a7da-4097-84a1-2fa7cea07714).

## Common misconceptions

- "An RODC is a DC with a read-only flag." It is a filtered partial replica with no originating updates, no outbound replication and no PDC role.
- "It holds the complete database." Object coverage is broad, but FAS attributes and most credentials are excluded.
- "FAS and PRP are the same filter." FAS is forest-wide and schema-based; PRP is per-RODC and account-based.
- "Allowed means cached." Only `msDS-RevealedList` reflects *current* cached credentials; `msDS-RevealedUsers` records every secret ever revealed, one entry per secret.
- "Authenticated-to List is a logon audit." It includes principals granted a service ticket; prepopulated accounts appear in Revealed List only.
- "The RODC uses the domain `krbtgt`." It has its own, so TGTs are cryptographically isolated and require PAC recalculation across sites.
- "The cache can be purged locally." There is no mechanism to erase a cached password; if an RODC is stolen, reset the affected accounts at the hub.
- "Minimum FFL and recommended FFL are the same." Deployment requires forest and domain functional level 2003, while the archived hardening guidance recommends forest level 2008 before extending FAS [Microsoft Learn: Prerequisites (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-r2-and-2008/cc731243(v=ws.10)).

## Defensive / administrative relevance

Review Allowed and Denied lists on every RODC computer object, keep privileged principals denied, and mark custom FAS attributes confidential. The hub DNS server needs the NS record for RSO; its absence produces DNS event 4015 [Microsoft Learn: Appendix A (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-r2-and-2008/cc754218(v=ws.10)). An RODC at forest level 2003 alongside Windows Server 2003 DCs cannot safely enforce a custom FAS.

## Verification and investigation

Read the four PRP attributes with [[ldap]] or ADSI Edit to separate **configured** policy from **derived** revealed state and **observed** exposure. `repadmin /rodcpwdrepl` prepopulates secrets; `adprep /rodcprep` updates DNS partition permissions for a 2003 domain [Microsoft Learn: Steps for Deploying an RODC (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-r2-and-2008/cc754629(v=ws.10)?WT.mc_id=ravikirans); a 2003 DC cannot be converted in place [Microsoft Learn: RODC Installation (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-r2-and-2008/cc731970(v=ws.10)).

## Tooling

Administrative consoles expose PRP groups; ADSI Edit and LDAP expose `msDS-*` attributes; `repadmin` covers prepopulation and replication; DNS events reveal RSO failures. [[security-principals]] covers PRP principals.

## Limitations — What this page does not tell you

No attack recipes here. Most detail comes from Windows Server 2008/2008 R2 archived guidance; registry defaults, event IDs and timings are **version-dependent**. The credential count is approximate, `msDS-AuthenticatedAtDC` link terminology differs across sources, and `msDS-Behavior-Version` changes are not covered (see [[functional-levels]]). It cannot tell you whether a RODC *currently* caches a specific secret without the revealed list.

## Related concepts

- [[domain-controllers]]
- [[replication]]
- [[sites-and-subnets]]
- [[directory-partitions]]
- [[ad-dns-and-dc-locator]]
- [[functional-levels]]
- [[ad-schema]]
- [[kerberos-architecture]]
