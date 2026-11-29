---
title: "AD-Integrated DNS and DC Location"
section: foundations
slug: ad-dns-and-dc-locator
aliases: ["AD DNS", "SRV records", "DC Locator", "_msdcs", "ForestDNSZones", "DomainDNSZones"]
summary: "AD DS stores DNS zone data as objects in application partitions, and clients use registered SRV records plus site-aware DC Locator logic to select a domain controller."
related:
  - directory-partitions
  - sites-and-subnets
  - domain-controllers
  - replication
  - global-catalog
  - kerberos-architecture
  - rodc
refs:
  - title: "Active Directory-Integrated DNS Zones"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/active-directory-integrated-dns-zones"
    section: "Advantages; ForestDnsZones / DomainDnsZones"
    date: "2025-05-12"
  - title: "How DNS Support for Active Directory Works"
    author: "Microsoft (Archiveddocs)"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc759550(v=ws.10)"
    section: "Architecture; _msdcs; SRV table; application directory partitions; Locator; closest site; delegation"
    date: "2014-11-19"
  - title: "How DNS Works"
    author: "Microsoft (Archiveddocs)"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772774(v=ws.10)"
    section: "DNS Physical Structure: dnsZone / dnsNode / dnsRecord; CN=MicrosoftDNS"
    date: "2009-10-08"
  - title: "[MS-ADTS] DNS-Based Discovery"
    author: "Microsoft Open Specifications (cindyle)"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/7fcdce70-5205-44d6-9c3a-260e616a2f04"
    section: "Canonical query set; LDAP ping; RFC 2782"
    date: "2026-05-21"
  - title: "RFC 2782: A DNS RR for specifying the location of services (DNS SRV)"
    author: "IETF / RFC Editor — Gulbrandsen, Vixie, Esibov"
    url: "https://www.rfc-editor.org/rfc/rfc2782"
    section: "Format; Priority / Weight / Port / Target"
    date: "2000-02"
  - title: "Locating Active Directory Domain Controllers in Windows and Windows Server"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/dc-locator"
    section: "Discovery process; closest site; BlockNetBIOSDiscovery; SCP mappings"
    date: "2025-07-10"
  - title: "DsGetDcNameA function (dsgetdc.h)"
    author: "Microsoft (Win32 SDK)"
    url: "https://learn.microsoft.com/en-us/windows/win32/api/dsgetdc/nf-dsgetdc-dsgetdcnamea"
    section: "Flags; stickiness; ForceRediscoveryInterval"
    date: "2018-12-05"
  - title: "How the Global Catalog Works"
    author: "Microsoft (Archiveddocs)"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc737410(v=ws.10)"
    section: "GC SRV registration; next-closest-site; ports 389 / 3268"
    date: "2014-11-19"
  - title: "Troubleshoot domain controller location issues in Windows"
    author: "Microsoft Support"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/windows-security/troubleshoot-domain-controller-location-issues"
    section: "8-step workflow: ipconfig, nslookup, dcdiag, Netlogon log"
    date: "2026-02-12"
  - title: "Verify that SRV Domain Name System (DNS) records have been created"
    author: "Microsoft Support (KB 816587)"
    url: "https://learn.microsoft.com/en-us/troubleshoot/windows-server/networking/verify-srv-dns-records-have-been-created"
    section: "DNS Manager paths; Netlogon.dns; nslookup _ldap._tcp.dc._msdcs"
    date: "2026-02-12"
  - title: "Verify DNS Functionality to Support Directory Replication"
    author: "Microsoft (robinharwood)"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/troubleshoot/verify-dns-functionality-to-support-directory-replication"
    section: "RR registration; dynamic update; manual registration"
    date: "2025-05-12"
---

## Overview

Active Directory Domain Services (AD DS) depends on DNS to locate domain controllers, but DNS is not a component of AD DS — it is a name-resolution and service-discovery substrate [Microsoft Learn: How DNS Support for Active Directory Works (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc759550(v=ws.10)). This page separates **where zone data and registration metadata reside** from **how a client evaluates DNS answers to select a controller**. A zone on a [[domain-controllers|domain controller]] can be stored in the directory, making its records directory objects replicated with other data [Microsoft Learn: Active Directory-Integrated DNS Zones](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/active-directory-integrated-dns-zones).

## Why this exists

Without directory-integrated zones a zone has a single writable master and reaches other servers through zone transfers. Integration makes every DNS server on a DC a master, replaces zone transfers with AD [[replication]], and permits secure dynamic updates so Net Logon can register its own records under controlled permissions [Microsoft Learn: Active Directory-Integrated DNS Zones](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/active-directory-integrated-dns-zones). A name alone is not enough to find the *right* DC: SRV records plus site-aware Locator logic let a client prefer a nearby controller or one holding a required role, such as a [[global-catalog]].

## Technical definition

**AD-integrated zone.** Each integrated zone is a `dnsZone` container object; each unique name in the zone is a `dnsNode` object, and all resource records for that name are values of the multivalued `dnsRecord` attribute [Microsoft Learn: How DNS Works — DNS Physical Structure (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772774(v=ws.10)). These objects appear under `CN=MicrosoftDNS` in the DNS application partitions.

**Application partitions.** Windows Server 2003 introduced application naming contexts with independent replication scopes; Windows 2000 DNS could replicate zones only in the domain partition. The two defaults are `ForestDnsZones` (replicated to DNS servers on DCs throughout the forest) and `DomainDnsZones` (to DNS servers on DCs of one domain). The `_msdcs.<forest>` zone is stored in the forest-wide partition; the forest root domain's own zone is in the domain-wide partition [Microsoft Learn: How DNS Support for Active Directory Works (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc759550(v=ws.10)). Formally an application NC supports only full replicas, cannot contain security principals, is not in the GC, and has a `domainDNS` root [Microsoft Learn: MS-ADTS Glossary](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/b645c125-a7da-4097-84a1-2fa7cea07714); see [[directory-partitions]].

**SRV and update protocols.** SRV is RFC 2782 type 33 with the form `_Service._Proto.Name TTL IN SRV Priority Weight Port Target`; clients try lowest priority first and use weight for distribution among equal priorities; underscores avoid collisions with host names [RFC Editor: RFC 2782](https://www.rfc-editor.org/rfc/rfc2782). Dynamic update is RFC 2136; Windows implements secure updates with GSS-TSIG [Microsoft Learn: How DNS Support for Active Directory Works (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc759550(v=ws.10)); "secure only" is a zone configuration choice, not an AD schema property [Microsoft Learn: Verify DNS Functionality to Support Directory Replication](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/troubleshoot/verify-dns-functionality-to-support-directory-replication).

## Architecture / where the information resides

| Datum | Storage location | Evidence type |
| --- | --- | --- |
| Zone RRs | `dnsZone` / `dnsNode` / `dnsRecord` objects in `DomainDnsZones` or `ForestDnsZones` within `NTDS.dit` | **source data (configured)** |
| Role SRV records (`dc`, `gc`, `pdc`, `domains/<GUID>`) | Same application partition under `_msdcs` | **source data (configured)** |
| The records a DC *would* register | `Netlogon.dns` under `%systemroot%\System32\Config` | **configured / local** |
| Client-to-site mapping | `siteObject` links on subnet objects in `CN=Subnets,CN=Configuration,<forest>` | **source data** |
| Client's cached site, DC stickiness | Client/DC registry under `Services\Netlogon\Parameters` | **observed / cached** |
| Delegation, forwarders, update policy, `DnsAvoidRegisterRecords` | DNS server and parent-zone configuration, outside the zone data | **configured** |
| Replication partner identity | `<DsaGuid>._msdcs.<forest>` CNAME | **source data**, not used by Locator |

Representative records registered by Net Logon include `_ldap._tcp.<domain>` (an LDAP server, not necessarily a DC), `_ldap._tcp.dc._msdcs.<domain>` (a domain controller — the primary locator record), site-scoped variants under `_sites`, `_ldap._tcp.pdc._msdcs.<domain>`, GC records (`_ldap._tcp.gc._msdcs.<forest>`, port 3268), `_kerberos._tcp`/`_udp` and `_kpasswd` records, and `_ldap._tcp.<DomainGuid>.domains._msdcs.<forest>` [Microsoft Learn: How DNS Support for Active Directory Works (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc759550(v=ws.10)) [Microsoft Learn: MS-ADTS DNS-Based Discovery](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/7fcdce70-5205-44d6-9c3a-260e616a2f04).

## How it works

Net Logon builds its RR set at startup and registers it into the integrated zone through dynamic update; because the zone is an AD replica, changes replicate to every DNS server hosting that partition [Microsoft Learn: Verify DNS Functionality to Support Directory Replication](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/troubleshoot/verify-dns-functionality-to-support-directory-replication). The parent zone must delegate `_msdcs`; otherwise only clients pointed directly at an authoritative server can resolve DC names, breaking join and logon [Microsoft Learn: How DNS Support for Active Directory Works (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc759550(v=ws.10)).

On the client, `DsGetDcName` is an RPC to the local Netlogon service. For a DNS name it prefixes the SRV label, calls `DnsQuery`, resolves the SRV targets through A/AAAA queries, sends a **UDP LDAP ping** in weighted-random order, and returns and caches the first responder [Microsoft Learn: Locating AD DCs](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/dc-locator) [Microsoft Learn: MS-ADTS DNS-Based Discovery](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/7fcdce70-5205-44d6-9c3a-260e616a2f04). Site-specific SRVs are searched first. The client's cached site can be stale; the DC re-derives it from the client IP against Configuration NC subnet objects, and the client re-queries for the closest site; `DS_TRY_NEXTCLOSEST_SITE` consults site-link costs via the ISTG [Microsoft Learn: Locating AD DCs](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/dc-locator).

Selection flags include `DS_GC_SERVER_REQUIRED`, `DS_PDC_REQUIRED`, `DS_KDC_REQUIRED`, `DS_WRITABLE_REQUIRED`, `DS_DIRECTORY_SERVICE_REQUIRED`, `DS_FORCE_REDISCOVERY` and `DS_TRY_NEXTCLOSEST_SITE` [Microsoft Learn: DsGetDcNameA](https://learn.microsoft.com/en-us/windows/win32/api/dsgetdc/nf-dsgetdc-dsgetdcnamea). Stickiness reuses an existing DC; `ForceRediscoveryInterval` defaults to 43,200 s (12 h) — **version-dependent**. `DsGetDcName` explicitly does not verify that the returned name is a real or reachable DC; callers authenticate and retry on failure [Microsoft Learn: DsGetDcNameA](https://learn.microsoft.com/en-us/windows/win32/api/dsgetdc/nf-dsgetdc-dsgetdcnamea). GC discovery is topology-dependent: universal-group SID lookup and UPN resolution need a GC, while a single-domain forest can log on without one [Microsoft Learn: How the Global Catalog Works (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc737410(v=ws.10)).

## Relationships with other components

[[sites-and-subnets]] supplies the subnet-to-site mapping; [[fsmo-roles]] supplies the PDC role advertised by a dedicated SRV record; [[kerberos-architecture]] and [[authentication-fundamentals]] consume KDC records; [[rodc]] adds read-only DNS; environment version and [[functional-levels]] gate different subsets of fallback behavior [[ldap]] carries the liveness ping.

## Concrete example

A client in a branch subnet maps to `Site-B`, which has no local DC. It queries `_ldap._tcp.Site-B._sites.dc._msdcs.example.com`, finds no target, and falls back to the site-independent record. The DC supplies a closest-site correction; the client re-queries, resolves the SRV target's A record, LDAP-pings the first candidate, and caches the result. The observed DC is the *effective* result of SRV data, site topology and liveness, not merely the first name in DNS.

## Diagram

**Figure: DNS storage and the client DC-selection path.**

```mermaid
flowchart TD
  C["Client process"] --> N["Local Netlogon: DsGetDcName"]
  N --> Q["DNS query: SRV then A/AAAA"]
  Q --> Z["dnsZone → dnsNode → dnsRecord"]
  Z --> P["DomainDnsZones / ForestDnsZones"]
  P --> R["AD replication between DNS servers on DCs"]
  SUB["Configuration NC: subnet → siteObject"] --> N
  N --> S["Site-specific SRV under _sites"]
  N --> PING["UDP LDAP ping of candidates"]
  PING --> SEL["First responder selected and cached"]
  SEL --> K["Role-specific records: KDC / GC / PDC"]
  click P "directory-partitions.html" "Directory Partitions"
  click SUB "sites-and-subnets.html" "Sites and Subnets"
  click R "replication.html" "Replication"
  click K "kerberos-architecture.html" "Kerberos Architecture"
```

The arrows join two flows: zone data is written into application partitions and replicated by AD, while a client query is narrowed by site information, verified by an LDAP ping, and cached. The `→` inside the `dnsZone` node denotes directory object containment, not a network hop. **Legend:** `SRV` = service location record; `A/AAAA` = address records resolving SRV targets. **Sources:** [Microsoft Learn: Active Directory-Integrated DNS Zones](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/active-directory-integrated-dns-zones), [Microsoft Learn: How DNS Support for Active Directory Works (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc759550(v=ws.10)), [Microsoft Learn: MS-ADTS DNS-Based Discovery](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/7fcdce70-5205-44d6-9c3a-260e616a2f04), [Microsoft Learn: Locating AD DCs](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/dc-locator).

## Common misconceptions

- "AD-integrated DNS means DNS is part of AD." Zone *data* becomes objects; DNS *server configuration* (forwarders, delegation, update policy) does not.
- "`_ldap._tcp.<domain>` proves a DC." It proves an LDAP server; only the `dc._msdcs` form is a DC advertisement.
- "The DSA GUID CNAME is a locator record." It supports replication; the non-SRV A records are legacy fallbacks. Neither is used by Locator.
- "DNS answers are the DC." They are candidates; availability is decided by the LDAP ping, and `DsGetDcName` does not guarantee reachability.
- "Manual SRV records are equivalent to dynamic registration." Without dynamic update, records must be maintained by hand, and secure update is a separate capability.
- "NetBIOS fallback always applies." Windows Server 2025 adds `BlockNetBIOSDiscovery`, default TRUE, and deprecates WINS/mailslots [Microsoft Learn: Locating AD DCs](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/dc-locator) — **version-dependent**.

## Defensive / administrative relevance

Confirm the parent-zone delegation for `_msdcs`, the partition hosting the zone, and "secure only" dynamic update. `DnsAvoidRegisterRecords` can withhold site-less SRV records and thereby change which DC clients select — configured state with an effective selection consequence. Long TTLs and DC stickiness let stale records persist, so remediate the source record rather than only clearing a client cache.

## Verification and investigation

The documented workflow uses `ipconfig /all`, `nslookup`, `dcdiag /v`, and a Netlogon debug log enabled with `nltest /dbflag:0x2000ffff` [Microsoft Learn: Troubleshoot domain controller location issues](https://learn.microsoft.com/en-us/troubleshoot/windows-server/windows-security/troubleshoot-domain-controller-location-issues). For registration, `dcdiag /test:dns /DnsRecordRegistration` checks the DSA CNAME and A/LDAP/GC/PDC SRVs; `Netlogon.dns` lists attempted registrations [Microsoft Learn: Verify that SRV DNS records have been created](https://learn.microsoft.com/en-us/troubleshoot/windows-server/networking/verify-srv-dns-records-have-been-created).

## Tooling

`dcdiag`, `nslookup`, `repadmin`, `dnscmd` and ADSI Edit expose different layers: registration status, raw answers, replication health, server configuration and directory objects. Some AD tools do not display application partitions, so `dnscmd` or ADSI Edit is needed to inspect the objects [Microsoft Learn: How DNS Works (archived)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc772774(v=ws.10)).

## Limitations — What this page does not tell you

This page gives no attack recipes, Kerberos ticket internals (see [[kerberos-architecture]]), `dnsRecord` schema definitions, or non-Microsoft DNS deployment procedures. Record tables and much of the Locator narrative come from Windows Server 2003–2012 R2 archived material; record names are corroborated by current protocol documentation, but modern registration checks and registry defaults are **version-dependent**. It states mechanisms, not any environment's state, and cannot tell you which DC a client actually used without observed evidence.

## Related concepts

- [[directory-partitions]]
- [[sites-and-subnets]]
- [[domain-controllers]]
- [[replication]]
- [[global-catalog]]
- [[kerberos-architecture]]
- [[rodc]]
