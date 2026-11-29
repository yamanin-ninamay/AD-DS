# Fact-check: six new AD KB topics

Scope: independent review only; no content files were edited. Read both research reports, all six new pages in full, and all 18 edited pages' cross-reference sentences. Opened 19 cited URLs with `webfetch` (all resolved; list below).

## Verdict

**One critical factual error** (over-generalization of LAPS attribute confidentiality on the Windows LAPS page) and **six minor issues** (imprecise gating/scope wording and one citation mismatch). All other claims checked match the research reports and the cited Microsoft/IETF sources: SRV names, RFC 2782 type/priority/weight semantics, `msDS-Behavior-Version` integer table, LAPS attribute names/OIDs/`SearchFlags: 904`, CNG DPAPI single-principal decryptor model, UAC two-token/filtered-token behavior, Protected Users client/DC split and DFL 2012 R2 gate, RODC FAS/PRP/`krbtgt` model. All six pages have a "Limitations — What this page does not tell you" section, ≥3 refs, inline claim-level citations, and one `**Figure: ….**` diagram with explanation and `**Sources:**`. Terminology follows STYLE-GUIDE.md; no AD-integrated-DNS/plain-DNS conflation, no filtered-token/MIC conflation, no LAPS/BloodHound conflation, no invented commands or URLs detected.

## Critical errors (page + exact quote + correction)

1. **`content/windows/windows-laps.md`, "Authorization: the ACL and decryptor layers" (line 83).**
   - Exact quote: "`Find-LapsADExtendedRights` enumerates holders of the extended right; since all LAPS attributes are confidential, any holder can read them"
   - Correction: Microsoft says "**all the Windows LAPS password attributes** are marked as confidential" ([Get started with Windows LAPS and AD](https://learn.microsoft.com/en-us/windows-server/identity/laps/laps-scenarios-windows-server-active-directory), "Query extended rights permissions"). The schema reference shows `msLAPS-PasswordExpirationTime` has `SearchFlags: 0` and no `AttributeSecurityGuid`, unlike the password attributes with `SearchFlags: 904` ([LAPS schema and rights extensions](https://learn.microsoft.com/en-us/windows-server/identity/laps/laps-technical-reference)). Rewrite as "since all LAPS **password** attributes are marked confidential, any holder of the extended right on the OU can read them." As written, the sentence asserts a wrong schema property for the expiration-time attribute.

## Minor errors

1. **`content/foundations/ad-dns-and-dc-locator.md`, "Technical definition" (line 87).** Quote: "Windows implements secure updates with GSS-TSIG, and 'secure only' is a zone configuration choice, not an AD schema property [Microsoft Learn: Verify DNS Functionality to Support Directory Replication]". The cited page verifies "Secure only" configuration but does not mention GSS-TSIG; the GSS-TSIG/RFC 3645 statement is in the archived [How DNS Support for Active Directory Works](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc759550(v=ws.10)) (and RFC 2136 in the RFC itself). Claim is true; citation should be changed/added.
2. **`content/foundations/ad-dns-and-dc-locator.md`, "Relationships with other components" (line 113).** Quote: "[[functional-levels]] determines which fallback paths apply." DC-locator fallback specifics in the sources are OS-version/policy driven (Server 2025 `BlockNetBIOSDiscovery`, WINS/mailslot deprecation), not a `msDS-Behavior-Version` gate; functional levels gate RODC/Kerberos features, not locator fallback. Suggest "environment version and [[functional-levels]] gate different subsets of behavior" or remove the fallback claim.
3. **`content/windows/windows-laps.md`, "In Active Directory Domain Services (AD DS)" (line 72) vs. LAPS authorization (line 84), and DSRM paragraph (line 92).** "Below the Server 2016 functional level there is no encryption or DSRM management" should say **domain** functional level (DFL); the source matrix is explicitly DFL + DC OS, and an FFL lower than DFL can coexist with encryption. The page elsewhere uses the correct "DFL/DC OS matrix" wording.
4. **`content/windows/windows-laps.md`, "In Entra ID" (line 74) vs. diagram explanation (line 112).** Line 74 says destinations are "selected by join state"; line 112 says "selected by `BackupDirectory`". Sources say join state *restricts/permits* destinations (hybrid domains require a choice), while `BackupDirectory` (0/1/2) actually selects. Recommend "constrained by join state and selected by `BackupDirectory`".
5. **`content/windows/builtin-privileged-groups.md`, Protected Users paragraph (line 93).** Quote: "Domain-controller protections require **Windows Server 2012 R2 functional level or later**" — the cited source states "The **domain functional level** must be Windows Server 2012 R2 or later." Add "domain" to avoid implying a forest-level gate.
6. **`content/windows/uac-and-token-filtering.md`, Administrator-protection paragraph (line 123).** Quote: "after Windows Hello authorization". The source says the feature is "integrated with Windows Hello for simple and secure authorization" but its monitoring fields list authentication method "(e.g., password, PIN, Windows Hello)". Suggest "after explicit user authorization (Windows Hello integrated)".
   - Related lower-priority wording: `content/foundations/functional-levels.md` line 119 groups "Windows Server 2012 / 2012 R2 — claims and compound authentication, Kerberos armoring; DC-side Protected Users protections, authentication policies and silos"; the second clause is specifically 2012 R2, so a reader could misattribute it to 2012. Split the clause if possible.

## Version-dependency check

| Page | Version-dependent claims found and labelled? |
| --- | --- |
| `ad-dns-and-dc-locator.md` | Yes: 2003–2012 R2 archive provenance called out; Server 2025 `BlockNetBIOSDiscovery` default TRUE and WINS/mailslot deprecation labelled; `ForceRediscoveryInterval` 43,200 s labelled; limitations warn defaults may drift. |
| `rodc.md` | Yes: 2008/2008 R2 archive provenance; min FFL/DFL 2003 vs recommended FFL 2008 for custom FAS; 2008-era RSO timings (30 s / 3 min / 30–210 s) labelled; no in-place 2003 DC conversion. |
| `functional-levels.md` | Yes: 2000→2025 value table (no 8/9; 2025 = 10); `forestFunctionality` table stops at 7; 2019/2022 share level 7; 2025 rollback floor 2016; FSMO attribution inconsistency disclosed. |
| `windows-laps.md` | Yes: legacy MSI/CSE vs built-in hourly task; deprecation at Win11 23H2; OS/update matrix; emulation-mode limits; `msLAPS-CurrentPasswordVersion` only with Server 2025 forest schema; DFL 2016/DC OS 2019 matrix; CSP-vs-policy invalid-principal contradiction; Encryption principal immutability. |
| `uac-and-token-filtering.md` | Yes: Vista-era privilege/group lists flagged as historical ("verify with `whoami /all`"); remote-restriction KB labelled "Applies to Windows Vista"; archived-vs-current defaults resolved in favour of current docs; Administrator protection labelled Windows 11, off by default, no Server support at publication. |
| `builtin-privileged-groups.md` | Yes: protected-group set varies by OS generation and `dSHeuristics`; current-vs-archived guidance on disabling RID 500; Protected Users DFL 2012 R2 gate; TGT 240 min "when no authentication policy overrides them". |

No unlabelled version-specific default or OS claim found.

## Cross-reference check

All 18 edited pages contain a single short cross-reference sentence/link; none duplicates a full explanation. Verified:

- **DNS locator link:** `auth/authentication-fundamentals.md:53` (SRV records registered by Net Logon), `foundations/domain-controllers.md:80`, `foundations/windows-domain-architecture.md:63`, `foundations/sites-and-subnets.md:65`, `foundations/ad-overview.md:92` — all technically correct.
- **RODC link:** `foundations/domain-controllers.md:80`, `foundations/replication.md:86`, `foundations/sites-and-subnets.md:50`, `foundations/ad-overview.md:92`, `foundations/functional-levels.md:122` — all correct ("filtered, read-only replica", no originating writes, FFL 2003 gate).
- **Functional-levels link:** `eval/default-vs-customized.md:75`, `foundations/replication.md:96`, `foundations/windows-domain-architecture.md:48`, `windows/builtin-privileged-groups.md:93/137`, `foundations/ad-dns-and-dc-locator.md:113` (see Minor error 2) — otherwise correct.
- **LAPS link:** `directory/computers.md:69`, `acls/ad-acls.md:82` ("AD ACLs govern who may read"), `eval/configuration-sources.md:47`, `eval/where-windows-configuration-exists.md:63` — correct for AD mode; no claim that ACL read implies decryption.
- **UAC link:** `windows/security-tokens.md:82` (deny-only Administrators SID), `windows/user-rights.md:63`, `windows/windows-security-architecture.md:82`, `windows/logon-sessions.md:62` — all correct; `windows/uac-and-token-filtering.md:123/140` back-links LAPS correctly (Microsoft's "when not to enable" list).
- **Built-in groups link:** `directory/security-principals.md:59`, `directory/groups.md:94`, `acls/ad-delegation.md:48`, `foundations/ad-overview.md:66` — all correct except the "forest-wide" wording on `ad-delegation.md:48` ("Domain Admins is domain-wide; Enterprise Admins is forest-wide"), noted as a minor terminology imprecision.

No broken or misdirected slug usage found; all six slugs resolve to the new pages.

## URLs verified

All 19 opened with `webfetch` in this session; each resolves and the retrieved text matches the claim it backs in the pages:

1. `https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/dc-locator` — RPC→Netlogon→`DnsQuery`→UDP LDAP ping→cache; 2025 `BlockNetBIOSDiscovery` default TRUE; closest-site correction/15-min flush; SCP mappings.
2. `https://www.rfc-editor.org/rfc/rfc2782` — SRV type 33, `_Service._Proto.Name`; lowest priority, weighted-random at equal priority, target must have address records and not be a CNAME.
3. `https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/active-directory-integrated-dns-zones` — AD replication replaces zone transfers; multiple masters; secure dynamic updates; ForestDnsZones/DomainDnsZones.
4. `https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc759550(v=ws.10)` — full Netlogon SRV table (`_ldap._tcp.dc._msdcs`, `gc`, `pdc`, `domains/<GUID>`, Kerberos/kpasswd), GSS-TSIG, `Netlogon.dns`, delegation/forwarders, application partitions.
5. `https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/8f0d9838-d9f2-44b8-b018-b41b62c0580c` — `msDS-Behavior-Version` on `nTDSDSA`, never decreases, values 0–7 and 10 (2019/2022 = 7).
6. `https://learn.microsoft.com/en-us/windows-server/identity/laps/laps-concepts-overview` — hourly non-CSE task; CNG DPAPI/AES-256 single principal, default Domain Admins, fixed decryptor; three ACL rings; tamper error 10031; DSRM/safe-mode; rollback GUID.
7. `https://learn.microsoft.com/en-us/windows-server/identity/laps/laps-technical-reference` — all `msLAPS-*` names/OIDs; `SearchFlags: 904` bits; extended right GUID; `msLAPS-PasswordExpirationTime` `SearchFlags: 0`; 2025 attribute not added by `Update-LapsADSchema`.
8. `https://learn.microsoft.com/en-us/windows/security/application-security/application-control/user-account-control/settings-and-configuration` — `EnableLUA`/`FilterAdministratorToken`/`ConsentPromptBehaviorAdmin=5`/`PromptOnSecureDesktop` defaults; registry root and CSP names.
9. `https://learn.microsoft.com/en-us/windows-server/security/credentials-protection-and-management/protected-users-security-group` — DFL 2012 R2 prerequisite; client caching blocks; DC-side NTLM/DES/RC4/delegation blocks; 240-min TGT; RID 525, global, `CN=Users`, not AdminSDHolder-protected; events 100/104/303.
10. `https://learn.microsoft.com/en-us/windows/security/application-security/application-control/administrator-protection` — Windows 11, off by default, JIT profile-separated hidden-account token, token destroyed at process end; ETW 15031/15032; "when not to enable" includes LAPS-managed devices; no Server support at publication.
11. `https://learn.microsoft.com/en-us/windows-server/identity/laps/laps-scenarios-windows-server-active-directory` — DFL/DC OS capability matrix; DA default read/reset/decrypt permissions; extended-right confidentiality warning; SELF right; `-RecoveryMode` DSRM example.
12. `https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/lower-domain-forest-functional-levels` — rollback floor 2008, or 2016 with any 2025 DC; `Set-ADDomainMode`/`Set-ADForestMode`; DFL ≥ FFL; feature-exclusive blocks.
13. `https://learn.microsoft.com/en-us/troubleshoot/windows-server/windows-security/troubleshoot-domain-controller-location-issues` — `ipconfig /all`, `nslookup guid._msdcs`, `dcdiag /v`, `nltest /dbflag:0x2000ffff`.
14. `https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/troubleshoot/verify-dns-functionality-to-support-directory-replication` — `dcdiag /test:dns /DnsRecordRegistration` checks CNAME/A/LDAP/GC/PDC SRVs; secure-only dynamic updates; manual re-registration commands. (Does **not** mention GSS-TSIG — see Minor error 1.)
15. `https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-r2-and-2008/cc754218(v=ws.10)` — RSO DNS referral via SOA, 30 s/3 min/30–210 s, event 4015, five credential attributes, `KDC_ERR_TGT_REVOKED` flow, PAC recalculation, cross-domain/trust-password limits.
16. `https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-adts/7fcdce70-5205-44d6-9c3a-260e616a2f04` — canonical SRV query names incl. `dc._msdcs`, A/AAAA resolution, LDAP ping in weighted-random order.
17. `https://learn.microsoft.com/en-us/troubleshoot/windows-server/networking/verify-srv-dns-records-have-been-created` — `Netlogon.dns` under `%systemroot%\System32\Config`; `nslookup _ldap._tcp.dc._msdcs`.
18. `https://learn.microsoft.com/en-us/windows/win32/api/dsgetdc/nf-dsgetdc-dsgetdcnamea` — flags (GC/PDC/KDC/WRITABLE/FORCE_REDISCOVERY/TRY_NEXTCLOSEST_SITE), no DC verification, `ForceRediscoveryInterval` default 43200 s.
19. `https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc759550(v=ws.10)` — archived source for GSS-TSIG, the Netlogon SRV table, `_msdcs` pseudonyms and `siteObject`-based closest-site correction. All 19 URLs above were fetched and matched.

## Minor notes

- Figure captions on all six pages follow `**Figure: Name.**` and each has a `**Sources:**` line. The LAPS, UAC and Protected-users diagrams have no `click` directives inside the mermaid block, but adjacent `[[slug]]` related links exist; STYLE-GUIDE §7 permits either.
- `windows-laps.md`, `uac-and-token-filtering.md` and `builtin-privileged-groups.md` cite a few sources inline (e.g. Disable UAC, whoami, Find-LapsADExtendedRights, event logs, LAPS CSP, Monitoring AD) that are not duplicated in frontmatter `refs`; all were opened by the research agents, so this is a bibliography-completeness choice, not an invented citation.
- No attack recipes, credential-theft procedures, exploit steps, or numeric defaults beyond the cited values were found.
- Research-report caveats are preserved appropriately: approximate credential-attribute count on the RODC page, contradictory FSMO attribution on the functional-levels page, and inconsistent invalid-encryption-principal behavior on the LAPS page are all disclosed to the reader rather than silently resolved.
