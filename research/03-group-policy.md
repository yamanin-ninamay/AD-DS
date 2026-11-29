# Research Report: Group Policy Architecture and Processing

## Scope

This report covers the *internals* of Windows Group Policy (GP) as it exists in an Active Directory Domain Services (AD DS) domain: what a Group Policy Object (GPO) actually is, where its data resides, how scope is determined, how the client builds and filters its GPO list, how client-side extensions (CSEs) apply settings to the operating system, how refresh works, how Resultant Set of Policy (RSoP) observes or simulates the result, and why GPO "configured state" can diverge from the *effective* state of a machine. It is written for a source-cited AD knowledge base, so each claim carries an inline citation.

Target: modern Windows Server / Windows Client (Windows 10/11, Windows Server 2016–2025) with legacy behavior called out explicitly where documentation is version-dependent. Terminology used consistently:

- **GPO** — virtual, GUID-named collection of settings; "virtual" because it is realized as two separate stores.
- **GPC (Group Policy Container)** — the LDAP object in the domain partition (`groupPolicyContainer`, under `CN=Policies,CN=System,<domain DN>`).
- **GPT (Group Policy Template)** — the file-system folder in `SYSVOL\Policies\{GUID}`.
- **SOM (Scope of Management)** — a site, domain, or OU to which a GPO can be linked.
- **CSE (Client-Side Extension)** — the client component that interprets and applies one family of settings.
- **RSoP** — the query/result data describing policy that applies (or would apply), surfaced through GPMC's Group Policy Results / Group Policy Modeling, `gpresult.exe`, or `rsop.msc`.
- **Policy** (managed) vs. **Preference** (unmanaged) — distinct write paths and persistence semantics.

Out of scope: MDM/Intune policy except where it helps explain ADMX-backed registry mapping, attack/abuse recipes, and deep protocol wire formats beyond what is needed to explain behavior.

Research method: all cited Learn pages were opened with `webfetch` (not snippet-only), with a strict preference for Microsoft Learn, Microsoft Open Specifications, Microsoft troubleshooting docs, and Microsoft Learn training modules. Citations follow `[Source: Title — section, URL]`.

---

## Key Concepts and Relationships

### 1. The GPO is a two-part virtual object (logical + physical)

**Definition.** A GPO is a virtual object identified by a GUID and stored at the domain level. It is *not* a single object; it is a logical object in AD plus a corresponding file-system subtree on SYSVOL. Microsoft's own phrasing: "A GPO is a virtual collection of policy settings, security permissions, and scope of management (SOM) that you can apply to users and computers in AD. A GPO consists of two main components: the Group Policy container and the Group Policy template." [Source: Group Policy overview for Windows Server — What is a Group Policy, https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-overview]

**Where data resides.** The **GPC** is in the domain partition of AD; the **GPT** is a folder in the SYSVOL share of each domain controller. [Source: Group Policy Storage — body, https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/group-policy-storage]

**Mechanism (protocol view).** MS-GPOD models GP structure after AD structure with a logical and a physical representation. The logical component is a `groupPolicyContainer` object named with the GPO GUID, stored under `CN=Policies,CN=System` in the domain; the physical component is a set of files under a UNC "GPO path" containing Administrative-template and extension settings, with `Machine` and `User` subdirectories and a `gpt.ini` version file. [Source: [MS-GPOD] Group Policy Structure — body, https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/260b58dc-da14-400b-8b82-6abbfd529fbf]

**Relationships.** GPOs are stored *per domain*, but can be linked anywhere in the forest; a link is not the same thing as the GPO itself. Deleting a link does not delete the GPO, and deleting a GPO in one domain does not remove links held in other domains. [Source: Group Policy Management Console in Windows — Link a GPO / Unlink a GPO, https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-management-console]

**Caveats.** Storing policy data outside the GPC/GPT is explicitly not recommended because it bypasses Windows' backup, restore, delete, and replication mechanisms. [Source: Group Policy Storage — body, https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/group-policy-storage]

---

### 2. Group Policy Container (GPC): what the LDAP half holds

**Definition.** An AD container object (`groupPolicyContainer`) whose attributes describe the GPO and tell the client which extensions to invoke and where the content lives. [Source: [MS-GPOD] Group Policy Structure — Logical component, https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/260b58dc-da14-400b-8b82-6abbfd529fbf]

**Where data resides.** `CN=Policies,CN=System,<domain DN>`; the object's `CN` is the GUID string. [Source: [MS-GPOD] Group Policy Structure — Logical component, https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/260b58dc-da14-400b-8b82-6abbfd529fbf]

**Mechanism — principal attributes:**

| Attribute / property | Purpose |
|---|---|
| `displayName` | Human-readable GPO name. |
| `gPCFileSysPath` | UNC path to the GPT: `\\<domain>\SYSVOL\<domain>\Policies\{GUID}`. |
| `gPCMachineExtensionNames` / `gPCUserExtensionNames` | Lists of **CSE GUID / tool-extension GUID pairs** for computer and user policy respectively; tells the core engine which CSEs apply. |
| `gPCWQLFilter` | Link to a WMI filter (filter ID + domain). |
| Version / status / ACL | Version information used to detect changes and synchronization with the GPT; enabled/disabled status; the DACL used for security filtering. |

[Source: [MS-GPOD] Group Policy Structure — Logical component, https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/260b58dc-da14-400b-8b82-6abbfd529fbf] · [Source: [MS-GPOD] Group Policy Extensions — Extension list / gPCMachineExtensionNames, https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/896f59a5-5b72-4fb5-b1d4-8d007fdd6cb3] · [Source: [MS-GPOL] WMI Filter Evaluation — step 1 (gPCWQLFilter), https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/494e3623-391d-40ba-a648-672119a07b5f] · [Source: Group Policy Storage — GPC properties (version info, status, component list, file-system path), https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/group-policy-storage]

**Relationships.** The GPC is discovered by LDAP; it is the "directory" half that the core Group Policy engine queries during SOM and GPO search (it retrieves the security descriptor, file-system path, version, and extension GUIDs from it). [Source: [MS-GPOD] Group Policy Application — GPO search, https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/93034e3d-b13f-440c-8fb6-8c2195c7cb53]

**Caveats.** The GPC DACL and the GPT (file-system) ACL are distinct; a principal can have `Apply Group Policy` on the GPC but be unable to read the GPT files, or vice versa. This is a documented cause of "GPO denied" symptoms. [Source: Diagnose Scope, Precedence, Filtering, and Targeting — Diagnose security filtering, https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope]

---

### 3. Group Policy Template (GPT): what the SYSVOL half holds

**Definition.** The GPT is the file-system folder that contains the *content* of the GPO: Administrative-template registry policy (`registry.pol`), security settings (`.inf`), scripts, software-installation metadata, and preference XML. [Source: Group Policy overview for Windows Server — What is a Group Policy, https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-overview] · [Source: Group Policy Storage — GPT, https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/group-policy-storage]

**Where data resides.** `\\<domain>\SYSVOL\<domain>\Policies\{GUID}\`, with `Machine\` and `User\` subdirectories and `gpt.ini` at the root. [Source: [MS-GPOD] Group Policy Structure — Physical component, https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/260b58dc-da14-400b-8b82-6abbfd529fbf]

**Mechanism — concrete files:**

- `Machine\registry.pol` and `User\registry.pol` — registry-based (Administrative Template) settings. MS-GPREG specifies the binary format: a signature/version header followed by `[key;value;type;size;data]` instructions; `HKLM`/`HKCU` are *not* stored in the key (the file's location — `Machine` vs `User` — determines the root). Machine-scoped files map to HKLM, user-scoped files to HKCU. [Source: [MS-GPREG] Registry Policy Message Syntax — body, https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpreg/5c092c22-bf6b-4e7f-b180-b20743d368f5] · [Source: Registry Policy File Format — body, https://learn.microsoft.com/en-us/previous-versions/windows/desktop/Policy/registry-policy-file-format]
- Security settings stored as text-based `.inf` security templates on SYSVOL, downloaded and merged into the local `Secedit.sdb` database. [Source: Security policy settings - Windows 10 — Security Settings extension architecture / .Inf Templates, https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings]
- ADMX/ADML files now live in a domain **Central Store** at `\\<domain>\SYSVOL\<domain>\Policies\PolicyDefinitions\` (language-specific `.adml` in subfolders such as `en-US`), not inside each GPO's GPT — a change from the pre-Windows-Vista ADM model. [Source: Create and Manage Central Store — The Central Store, https://learn.microsoft.com/en-us/troubleshoot/windows-client/group-policy/create-and-manage-central-store]

**Relationships.** `gPCFileSysPath` in the GPC points at this GPT path; the client uses it to retrieve extension policy files over SMB. [Source: [MS-GPOD] Group Policy Extensions — CSE protocols, https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/896f59a5-5b72-4fb5-b1d4-8d007fdd6cb3]

**Caveats.** The ADMX/ADML files in the Central Store define *what settings can be edited and how they map to registry values*; they are authoring metadata, not the applied configuration. A GPMC can be forced to use local `C:\Windows\PolicyDefinitions` instead of the Central Store via `EnableLocalStoreOverride`, which changes what administrators see but not what clients enforce. [Source: Group Policy settings show as Extra Registry Settings — ADMX/ADML file versions / Use local ADMX/ADML files, https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/group-policy-settings-show-as-extra-registry-settings]

---

### 4. GUID relationship and version synchronization

**Definition.** The GPC's `CN`, the GPT folder name, and the `{GUID}` in `gPCFileSysPath` are the same GPO GUID. [Source: [MS-GPOD] Group Policy Structure — Logical and Physical components, https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/260b58dc-da14-400b-8b82-6abbfd529fbf] · [Source: Group Policy Storage — GPC/GPT relationship, https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/group-policy-storage]

**Mechanism.** The GPC carries version information "used to ensure that the information is synchronized with the Group Policy template information"; the GPT carries `gpt.ini`, described in MS-GPOD as the "GPO version file." The client reads both halves and uses version data to decide whether a GPO's settings have changed since last processing (change detection controls CSE reapplication). [Source: Group Policy Storage — GPC version information, https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/group-policy-storage] · [Source: [MS-GPOD] Group Policy Structure — Physical component, https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/260b58dc-da14-400b-8b82-6abbfd529fbf] · [Source: Group Policy processing for Windows — "During a policy refresh, by default, a client-side extension reapplies policy settings only if it detects a change to one of its GPOs or to its list of GPOs," https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing]

**Caveats.** "Policy settings from a GPO are applied only when the GPC and GPT are synchronized" — a version mismatch or a SYSVOL replica that has not yet received the GPT means the client may see the GPC but fail to read the GPT (typical Event 1058). [Source: Group Policy Storage — body, https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/group-policy-storage] · [Source: Applying Group Policy troubleshooting guidance — Event ID 1058, https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/applying-group-policy-troubleshooting-guidance]

---

### 5. Replication of the two halves (GPC vs GPT)

**Definition.** GPO replication is two independent mechanisms, not one.

| Half | Replication mechanism | Typical intra-site timing |
|---|---|---|
| GPC (AD) | AD replication (built-in directory replication) | "typically less than a minute" between DCs in the same site |
| GPT (SYSVOL) | FRS (legacy) or DFSR (modern) | every 15 minutes within sites; inter-site on site-link schedule, minimum 15 minutes |

[Source: Group Policy processing for Windows — Group Policy refresh, https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing] · [Source: Group Policy overview for Windows Server — What is a Group Policy, https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-overview] · [Source: Group Policy Storage — "GPC is replicated using Active Directory replication, and the GPT is replicated by the File Replication Service," https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/group-policy-storage]

**Mechanism/relationships.** Because replication is asynchronous and independent, a change can be visible in LDAP before the corresponding SYSVOL file arrives at the DC the client is using — or vice versa. This is why "changes to Group Policy settings might not be immediately available on users' desktops because changes to the GPO must first replicate to the appropriate domain controller." [Source: Group Policy processing for Windows — Group Policy refresh, https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing]

**Caveats.** The legacy "Group Policy Storage" page names FRS only; current docs name FRS *or* DFSR. SYSVOL replication failure is a documented root cause of GP processing failure (Event 1058 lists "File Replication Service Latency" as a cause). [Source: Group Policy Storage — body, https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/group-policy-storage] · [Source: Applying Group Policy troubleshooting guidance — Event ID 1058, https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/applying-group-policy-troubleshooting-guidance]

---

### 6. Scope of Management (SOM), linking, and `gPLink` / `gpOptions`

**Definition.** Scope is the set of users and computers to which a GPO can apply, established by linking the GPO to a site, domain, or OU. A GPO cannot be linked directly to a user or computer object. [Source: Group Policy scope in Windows — What is a scope? / Linking, https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-scope] · [Source: Group Policy overview for Windows Server — What is an OU, https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-overview]

**Where data resides.** Link metadata is stored on the *SOM object* (site, domain, OU) in the `gPLink` and `gpOptions` attributes, not on the GPO. [Source: [MS-GPOL] Domain SOM Search — gpLink / gpOptions format, https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/08090b22-bc16-49f4-8e10-f27a8fb16d18]

**Mechanism.** MS-GPOL defines the precise format:

```
[<GPO DN_1>;<GPLinkOptions_1>][<GPO DN_2>;<GPLinkOptions_2>]...[<GPO DN_n>;<GPLinkOptions_n>]
```

`GPLinkOptions` is a bit field (per link, independently configurable on each of a GPO's multiple links):

| Value | Meaning |
|---|---|
| `0x00000000` | Enabled, not enforced (default) |
| `0x00000001` | Link ignored (disabled) |
| `0x00000002` | Link enforced |
| `0x00000003` | Link ignored; the disabled bit wins over enforced |

`gpOptions = 1` on a SOM means non-enforced links from SOMs *higher* in the AD hierarchy MUST be ignored (this is Block Inheritance); links to the SOM itself are unaffected; default is `0`. The **order in which GPO DNs appear in `gPLink` defines link order**. [Source: [MS-GPOL] Domain SOM Search — gpLink and gpOptions, https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/08090b22-bc16-49f4-8e10-f27a8fb16d18]

**Relationships.** The client performs a whole-subtree LDAP search over the target's OU path up to the domain root, requesting `gpLink` and `gpOptions` from each SOM; site links are discovered via a separate site SOM search (site membership depends on the computer's IP address matching an AD subnet). [Source: [MS-GPOL] Domain SOM Search — LDAP parameters, https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/08090b22-bc16-49f4-8e10-f27a8fb16d18] · [Source: [MS-GPOD] Group Policy Application — Domain SOM search / Site SOM search, https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/93034e3d-b13f-440c-8fb6-8c2195c7cb53] · [Source: Diagnose Scope, Precedence, Filtering, and Targeting — Verify site placement, https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope]

**Caveats.** GPMC link order `1` is highest precedence; the client processes lower-precedence links first and the order-1 link last. [Source: Diagnose Scope, Precedence, Filtering, and Targeting — Build the candidate list, https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope] · [Source: Group Policy Management Console in Windows — Change GPO link order, https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-management-console] (A prose passage on the "Group Policy scope in Windows" page describing reverse reading of `gPLink` is internally inconsistent; the protocol spec and GPMC pages are authoritative — see *Gaps* below.)

---

### 7. Processing order LSDOU, nested OUs, link order, and last-writer-wins

**Definition.** Non-enforced GPOs are processed in a fixed order known as **LSDOU**: Local → Site → Domain → Organizational Unit. [Source: [MS-GPOL] GPO Processing Order — body, https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/41d4bdd2-352b-46bc-a8a8-5eba011bab52] · [Source: Diagnose Scope, Precedence, Filtering, and Targeting — Build the candidate list, https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope]

**Mechanism.**

1. Local GPO (processed for both computer and user policy).
2. Site-linked GPOs.
3. Domain-linked GPOs.
4. OU-linked GPOs, **highest-level parent OU first, child OU containing the object last**.
5. Within any one SOM, multiple GPOs are applied synchronously in the administrator-specified link order; link order 1 is processed last and therefore wins.

[Source: Group Policy processing for Windows — How Group Policy processing works, https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing] · [Source: Security policy settings - Windows 10 — Group Policy processing order, https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings] · [Source: [MS-GPOL] GPO Processing Order — body, https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/41d4bdd2-352b-46bc-a8a8-5eba011bab52]

For a DN such as `CN=Kim Askers,OU=Managers,OU=Research,OU=RandD,DC=corp,DC=contoso,DC=com`, the effective SOM chain is `OU=Managers`, `OU=Research`, `OU=RandD`, `DC=corp` (plus the site). [Source: Group Policy scope in Windows — Linking, https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-scope]

**Relationships/conflict resolution.** "Last writer wins": for a single-valued setting, the most recently applied GPO prevails because the closest/most-specific container overrides higher-level containers, and lower link-order numbers override higher ones within a container. [Source: Group Policy scope in Windows — GPO conflict resolution, https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-scope]

**Caveats — critical nuance.** "Winning GPO" is only meaningful for single-valued managed registry settings. For additive/ordered extensions (startup scripts, multiple firewall rules, multiple preference items, security policy with extension-specific merge rules) the effective result can have *several contributing sources*. The correct diagnostic questions are: (1) which GPO has precedence for this setting, and (2) does this extension use single-winner, merge, append, replace, or ordered processing? [Source: Diagnose Scope, Precedence, Filtering, and Targeting — Identify winning plus contributing sources, https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope]

Also note: "Computer-related policy settings override user-related policy settings" is a general statement in the processing article; in practice computer and user policy write to different registry hives and are processed in different phases, so this is about conflict behavior, not a single combined list. [Source: Group Policy processing for Windows — introductory paragraph, https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing] · [Source: Security policy settings - Windows 10 — Group Policy processing, https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings]

---

### 8. Inheritance controls: Block Inheritance vs Enforced

**Definition.** Two distinct controls that modify the LSDOU result.

| Control | Kind | Effect |
|---|---|---|
| **Block Inheritance** | *Container* property (`gpOptions = 1`) | Stops non-enforced links from higher sites/domains/parent OUs from being inherited; does **not** block GPOs linked directly to the container and does **not** block enforced parent links |
| **Enforced** | *Link* property (`GPLinkOptions 0x2`) | Link survives Block Inheritance and its settings cannot be overridden by GPOs in lower containers; if multiple enforced links exist at the same SOM, the highest-precedence enforced link wins |

[Source: Group Policy processing for Windows — Enforced GPOs / Block Inheritance, https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing] · [Source: [MS-GPOL] Domain SOM Search — gpOptions, https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/08090b22-bc16-49f4-8e10-f27a8fb16d18] · [Source: Diagnose Scope, Precedence, Filtering, and Targeting — Evaluate inheritance controls, https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope]

**Mechanism/relationships.** Enforced is historically called **No Override**; the enforced bit is stored per link, so the *same GPO* can be enforced at one link and not at another — this is why the container-vs-link distinction matters. [Source: Set-GPInheritance (GroupPolicy) — Description / Notes ("GPOs that are enforced cannot be blocked"), https://learn.microsoft.com/en-us/powershell/module/grouppolicy/set-gpinheritance?view=windowsserver2025-ps] · [Source: Diagnose Scope, Precedence, Filtering, and Targeting — "An enforced link is a link property. Block Inheritance is a container property. This distinction matters when the same GPO has multiple links," https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope]

**Caveats.** GPMC's *Group Policy Inheritance* tab shows the net precedence including link state, link order, blocking, and enforcement, **but does not account for site-linked policies, security filtering, or WMI filtering** — it is a planning aid, not the effective result. [Source: Implement Group Policy Object scope and inheritance — Evaluating precedence, https://learn.microsoft.com/en-us/training/modules/create-configure-group-policy-objects-active-directory/3-implement-object-scope-inheritance]

---

### 9. Security filtering (Read + Apply Group Policy)

**Definition.** GPO applicability is decided by the GPC's DACL: a target must have both **Read** and **Apply Group Policy** allowed. [Source: Group Policy scope in Windows — GPO filtering, https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-scope] · [Source: [MS-GPOD] Group Policy Application — GPO filter evaluation (functionality version, enabled/disabled, empty status, security rights), https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/93034e3d-b13f-440c-8fb6-8c2195c7cb53]

**Mechanism.** By default, `Authenticated Users` (which includes both users and computers) has Read + Apply allowed on every GPO. Administrators and LocalSystem have full control without the Apply ACE, but are still Authenticated Users. Common practices: clear both ACEs for an excluded group; remove Apply from Authenticated Users and grant it explicitly to target groups; or set an explicit Deny on Apply. **A Deny ACE overrides any Allow from another group.** [Source: Filtering the Scope of a GPO — body, https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/filtering-the-scope-of-a-gpo]

**Relationships.** Security filtering applies to the *whole GPO*, not to individual settings inside it. [Source: Group Policy processing for Windows — Group Policy Filtering, https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing]

**Caveats / failure modes (authoritative troubleshooting list):**

- Target not a member of the filtered group.
- Group membership changed after the current security token was built (user changes generally need sign-out + sign-in; computer changes generally need a restart — a policy refresh does not rebuild tokens).
- Explicit deny overrides allow.
- `Apply` granted without `Read`.
- GPC permissions differ from GPT permissions.
- A *user* GPO becomes unreadable to the *computer* that must retrieve user policy — when removing Authenticated Users from a user GPO, keep Read (without Apply) for Authenticated Users or Domain Computers.
- Filtering is **not a security boundary** — a principal who can read a GPO can read preference configuration; never put secrets in preference XML.

[Source: Diagnose Scope, Precedence, Filtering, and Targeting — Diagnose security filtering / Preserve computer read access for user policy / Trace nested, cross-domain, and token evidence / Note on filtering, https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope]

Special case: for loopback, "You cannot filter the user settings that are applied by denying or removing the AGP and Read rights from the computer object specified for the loopback policy" — the user's credentials are validated against the GPO's filter even though the GPO list comes from the computer. [Source: Loopback processing of Group Policy — More information, https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/loopback-processing-of-group-policy] · [Source: Fixing Core Group Policy problems: Group Policy — Loopback Processing, https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc779631%28v=ws.10%29]

---

### 10. WMI filtering

**Definition.** A WMI filter is a WQL query attached to a GPO; the GPO applies only if the query evaluates true on the destination computer. [Source: Group Policy processing for Windows — Group Policy Filtering, https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing]

**Where data resides.** The filter object is in AD (`msWMI-Parm2` holds the WQL query); the link is recorded in the GPC's `gPCWQLFilter` attribute. [Source: [MS-GPOL] WMI Filter Evaluation — steps 1–3, https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/494e3623-391d-40ba-a648-672119a07b5f]

**Mechanism.** One WMI filter per GPO; the same filter can be linked to many GPOs. The client retrieves the filter by LDAP and executes the WQL locally via `IWbemServices::ExecQuery`; if the query returns at least one CIM object, the GPO is allowed; if it returns no results, the GPO is denied. [Source: Group Policy processing for Windows — Group Policy Filtering, https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing] · [Source: [MS-GPOL] WMI Filter Evaluation — steps 3–4, https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/494e3623-391d-40ba-a648-672119a07b5f]

**Relationships/usage.** A typical filter is `select * from Win32_OperatingSystem where Version like "6.2%" and ProductType = 1`; `ProductType` is more reliable than OS major version for server targeting: `1` = client, `2` = domain controller, `3` = member server. Filters run for both computer-side and user-side processing. [Source: Create WMI Filters for the GPO — procedure, https://learn.microsoft.com/en-us/windows/security/operating-system-security/network-security/windows-firewall/create-wmi-filters-for-the-gpo] · [Source: Diagnose Scope, Precedence, Filtering, and Targeting — Diagnose WMI filtering, https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope]

**Caveats.**

- A *false* result is a filtering decision; a *query error, provider failure, or timeout* is a processing failure — the operational log distinguishes them. Avoid broad providers such as `Win32_Product`, which can trigger Windows Installer consistency checks and materially delay processing. [Source: Diagnose Scope, Precedence, Filtering, and Targeting — Diagnose WMI filtering, https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope]
- Protocol-level failure behavior: if the LDAP retrieval of the WMI filter fails, evaluation is skipped and the GPO is **assumed allowed**; if local evaluation fails with a local error, policy application MUST be terminated and an event logged. [Source: [MS-GPOL] WMI Filter Evaluation — steps 2–3, https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/494e3623-391d-40ba-a648-672119a07b5f]
- A slow/failing WMI filter is a documented cause of slow logon/boot and intermittent non-application. [Source: Group policy with WMI filters can be denied or cause slow logon/boot — body, https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/group-policy-wmi-filters-denied-slow-logon-boot]

---

### 11. Loopback processing (Merge / Replace)

**Definition.** Loopback is a **computer configuration** setting that changes which GPO list supplies *user* settings: user configuration is applied based on the computer's location rather than (or in addition to) the user's location. It is configured at `Computer Configuration > Policies > Administrative Templates > System > Group Policy > Configure user Group Policy loopback processing mode`. [Source: Group Policy processing for Windows — Loopback processing mode, https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing] · [Source: Loopback processing of Group Policy — More information, https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/loopback-processing-of-group-policy]

**Mechanism.**

| Mode | GPO list used for user settings | Precedence effect |
|---|---|---|
| **Merge** | User's normal GPO list is gathered, then the computer's GPO list is gathered and appended to the end of the user's list | Computer-scope user settings are processed last and therefore win on conflict |
| **Replace** | User's GPO list is not gathered; only the computer's GPO list is used | Any user-setting GPO linked only to the user's OU does not apply |

[Source: Group Policy processing for Windows — Loopback processing mode (Merge/Replace), https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing] · [Source: Loopback processing of Group Policy — Merge Mode / Replace Mode (GetGPOList called twice), https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/loopback-processing-of-group-policy] · [Source: Diagnose Scope, Precedence, Filtering, and Targeting — Diagnose loopback processing, https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope]

**Relationships.** Without loopback, GPOs applied to a computer object process only Computer Configuration and GPOs applied to a user process only User Configuration; loopback bridges that split. It is intended for kiosks, classrooms, labs, reception areas, and RDS servers. [Source: Group Policy processing for Windows — Loopback processing mode, https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing] · [Source: Apply Group Policy objects to Remote Desktop Services — User policy settings, https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/apply-group-policy-objects-rds]

**Caveats.**

- AD-only: both the computer account and user account must be in AD; loopback does not work for workgroup computers. [Source: Loopback processing of Group Policy — More information note, https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/loopback-processing-of-group-policy] · [Source: Loopback processing with merge or replace — body, https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc782810(v=ws.10)?redirectedfrom=MSDN]
- The GPO enabling loopback must have **both** Computer Configuration and User Configuration enabled. [Source: Group Policy processing for Windows — Loopback processing mode, https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing]
- In loopback, the user's credentials (not the computer's) are still evaluated against security filters. [Source: Fixing Core Group Policy problems: Group Policy — Loopback Processing, https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc779631%28v=ws.10%29]
- Folder Redirection is a known edge case: with Replace mode and no folder-redirection settings configured in the loopback GPO, "No Administrative policy specified" does not remove redirection applied by another GPO. [Source: Folder redirection settings are still applied from Group Policy — Cause/Resolution, https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/settings-applied-group-policy]

---

### 12. Computer vs User configuration: separate scopes and phases

**Definition.** Every GPO splits into `Computer Configuration` (applies to the computer regardless of who signs in) and `User Configuration` (applies to a user regardless of which computer). Settings appear in one or both nodes. [Source: Define GPOs — Computer Configuration and User Configuration, https://learn.microsoft.com/en-us/training/modules/implement-group-policy-objects/2-define-gpos]

**Where data resides.** Physically separated in the GPT: `Machine\` and `User\` subfolders, with `Machine\registry.pol` → HKLM and `User\registry.pol` → HKCU per MS-GPREG. [Source: [MS-GPOD] Group Policy Structure — Physical component, https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/260b58dc-da14-400b-8b82-6abbfd529fbf] · [Source: [MS-GPREG] Registry Policy Message Syntax — Key field, https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpreg/5c092c22-bf6b-4e7f-b180-b20743d368f5]

**Mechanism (lifecycle at startup/logon).** Per the Security policy settings reference:

1. Network starts (RPCSS, MUP).
2. Ordered GPO list for the **computer** is obtained from AD.
3. **Computer policy** applied (synchronous by default): local → site → domain → OU → child OU.
4. Startup scripts run (hidden, synchronous, 600-second default timeout).
5. User presses CTRL+ALT+DEL; profile loads under the policy already in effect.
6. Ordered GPO list for the **user** is obtained (loopback state considered).
7. **User policy** applied (synchronous by default), same hierarchy order.
8. Logon scripts run (hidden, asynchronous by default; user object script last).

[Source: Security policy settings - Windows 10 — Group Policy processing, https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings]

**Relationships.** MS-GPOD calls these **computer policy mode** (target is the domain computer account) and **user policy mode** (target is the domain user account); they are two application modes of the same pull-based engine. [Source: [MS-GPOD] Group Policy Application — two modes, https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/93034e3d-b13f-440c-8fb6-8c2195c7cb53]

**Caveats.** A GPO side can be disabled entirely (`All policy settings disabled`, `Computer configuration settings disabled`, `User configuration settings disabled`), which removes that half from processing and is a supported startup/logon optimization. [Source: Group Policy Management Console in Windows — Disable User Configuration or Computer Configuration settings in a GPO, https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-management-console] · [Source: Group Policy processing for Windows — Optimize GPO processing, https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing]

---

### 13. Core engine and Client-Side Extensions (CSEs)

**Definition.** The Group Policy service (core GP engine) determines *which* GPOs apply; CSEs are isolated components that understand each setting family's data format and actually apply settings. The infrastructure deliberately does not interpret CSE data. [Source: Group Policy overview for Windows Server — Client-side extensions, https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-overview]

**Where data resides.** CSE registration/order is in the client registry under `HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Winlogon\GPExtensions`; the GPO's `gPCMachineExtensionNames` / `gPCUserExtensionNames` identify which CSEs that GPO invokes. [Source: Applying Group Policy troubleshooting guidance — Gather key information (GPExtensions export), https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/applying-group-policy-troubleshooting-guidance] · [Source: [MS-GPOD] Group Policy Extensions — Extension lists, https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/896f59a5-5b72-4fb5-b1d4-8d007fdd6cb3]

**Mechanism.** Client-side processing sequence (developer view):

1. The client retrieves an ordered GPO list, typically via `GetGPOList`.
2. The system checks each CSE for stored policy data in any of the GPOs.
3. If a CSE has data, the system calls it with the GPO list in processing order; if not, the CSE is not called.

[Source: Client-side Processing of Group Policy — body, https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/client-side-processing-of-group-policy]

Most extensions are a *pair*: a CSE that applies settings and an administrative-side extension that authors them; the GPO stores GUID pairs (CSE GUID first, tool extension GUID second). A few extensions have only an administrative side and rely on another CSE. [Source: [MS-GPOD] Group Policy Extensions — body, https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/896f59a5-5b72-4fb5-b1d4-8d007fdd6cb3]

**Relationships.** The core engine also performs DC discovery, DN discovery, domain/site/OU SOM searches, GPO search, GPO filter evaluation, WMI filter evaluation, link-speed discovery, and raises a `PolicyChange` event at the end. [Source: [MS-GPOD] Group Policy Application — conceptual summary, https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/93034e3d-b13f-440c-8fb6-8c2195c7cb53]

**Caveats.** During refresh, CSEs by default reapply only when they detect a change to one of their GPOs or to the GPO list (performance optimization). The Group Policy operational log records CSE begin (Event 4016) and success (Event 5016); an `E_PENDING` return for the Audit CSE is expected by design. [Source: Group Policy processing for Windows — How Group Policy processing works, https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing] · [Source: Applying Group Policy troubleshooting guidance — Event ID 4016 and 5016, https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/applying-group-policy-troubleshooting-guidance]

---

### 14. Registry-based policy: ADMX/ADML → `registry.pol` → HKLM/HKCU Policies keys

**Definition.** Administrative Templates ("registry policy") are Administrative Template metadata (ADMX/ADML, previously ADM) that map a setting in the editor to a specific registry value that Windows or an application honors. [Source: Define Group Policy objects — The Policies node, https://learn.microsoft.com/en-us/training/modules/create-configure-group-policy-objects-active-directory/2-define-group-policy-objects] · [Source: [MS-GPREG] Registry Extension Encoding Overview — body, https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpreg/793775cd-8dc5-4ae7-8d69-343de988fca6]

**Mechanism.** An administrative tool uses the ADMX metadata to write a `registry.pol` into the GPO; the client's Registry CSE reads applicable `registry.pol` files (Machine → HKLM, User → HKCU) and applies instructions **sequentially in file order** — order is semantically significant. `registry.pol` supports special instructions such as `**DeleteValues`, `**Del.<valuename>`, `**DelVals`, `**DeleteKeys`, and `**SecureKey`. [Source: [MS-GPREG] Registry Extension Encoding Overview — body, https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpreg/793775cd-8dc5-4ae7-8d69-343de988fca6] · [Source: [MS-GPREG] New or Changed GPO List Processing — sequence and ordering rules, https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpreg/57226664-ce00-4487-994e-a6b3820f3e49] · [Source: Registry Policy File Format — body format table, https://learn.microsoft.com/en-us/previous-versions/windows/desktop/Policy/registry-policy-file-format]

**Relationships.** Managed policy settings write to the reserved "Policies" registry branches under `HKLM` and `HKCU`; a compliant application reads those keys and disables the corresponding UI so the user cannot override them. Settings are rewritten every refresh and removed when the GPO falls out of scope. [Source: Define GPOs — Policies and preferences, https://learn.microsoft.com/en-us/training/modules/implement-group-policy-objects/2-define-gpos]

**Caveats.** ADMX metadata supports only a subset of `registry.pol` syntax, so not every registry-based setting can be expressed via Administrative Templates; custom UI can author settings that templates cannot. Additionally, a setting's "Supported on" information identifies OS versions/apps that honor it — a target that does not meet the requirement ignores the setting. [Source: [MS-GPREG] Registry Extension Encoding Overview — "Only a limited subset...", https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpreg/793775cd-8dc5-4ae7-8d69-343de988fca6] · [Source: Define GPOs — The structure of an individual policy setting, https://learn.microsoft.com/en-us/training/modules/implement-group-policy-objects/2-define-gpos]

---

### 15. Security Settings CSE: user rights, restricted groups, services, registry, filesystem

**Definition.** The Security Settings extension of Local Group Policy Editor is part of the Security Configuration Manager tool set; it configures security as part of a GPO and covers Account Policies, Local Policies (Audit, User Rights Assignment, Security Options), Windows Firewall, Public Key Policies, Software Restriction Policies, Application Control, IPsec, and Advanced Audit Policy. [Source: Security policy settings - Windows 10 — Security policy settings / Security Settings extension architecture, https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings]

**Where data resides / components:**

| Component | Role |
|---|---|
| `Scesrv.dll` | Core security engine, hosted in `services.exe` under LocalSystem; import/configure/analyze/policy propagation; calls LSA, SAM, and registry APIs |
| `Scecli.dll` | Client-side interface to the engine; **implements the Group Policy CSE**; downloads applicable GP files from SYSVOL and logs application to WMI (RSoP) |
| `Wsecedit.dll` | Security Settings extension of Group Policy Object Editor (authoring) |
| `.inf` templates on SYSVOL | Declarative security settings; downloaded and merged into `Secedit.sdb` during propagation |
| `Secedit.sdb` | Permanent system database with a table of persistent settings for rollback |

[Source: Security policy settings - Windows 10 — Security Settings extension architecture / Security settings policy processing, https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings]

**Mechanism (how GPO security settings become OS state).** The engine determines which security policies apply → invokes the Security Settings CSE → the CSE downloads `.inf` policy from SYSVOL → merges policies by LSDOU precedence (non-conflicting settings are cumulative) → resultant policies are stored in `Secedit.sdb` → settings are applied to the device via the relevant subsystem: **LSA** (user rights, logon rights), **SAM** (restricted groups/local group membership), **Service Control Manager** (service startup mode and permissions), **registry** (registry value and ACL configuration), and the **file system** (file/folder ACLs). [Source: Security policy settings - Windows 10 — Security settings policy processing / Dependencies on other operating system technologies, https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings]

**Restricted Groups specifics.** The `Members` list defines who should and should not belong to the restricted group: current members not on the list are removed (except Administrator in the Administrators group) and listed users not currently members are added; `Member Of` specifies other groups the restricted group should belong to. Microsoft explicitly does **not** support using Restricted Groups to manage domain groups — it is a *client/local group* mechanism; domain objects must be managed with AD tools. [Source: Description of group policy restricted groups — Use the Members restricted group portion of policy, https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/description-of-group-policy-restricted-groups]

**Merging on domain controllers.** Password policies, Kerberos, and some security options are merged **only from GPOs linked at the domain root**, to keep settings synchronized across DCs. Explicitly merged options include: Network Security: Force sign out when sign-in hours expire; Accounts: Administrator/Guest account status; Accounts: Rename administrator/guest account. Changes made via `net accounts` and LSA APIs are filtered into Default Domain Policy / Default Domain Controllers Policy. [Source: Security policy settings - Windows 10 — Merging of security policies on domain controllers / Special considerations for domain controllers, https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings]

**Caveats — tattooing.** Security settings can **persist even when no longer defined in the policy**: all applied settings are stored in a local database with a history; if a policy first defines a value and later stops defining it, the setting takes its previous value from the database, and if no previous value exists it remains as-is. Registry and file security objects "maintain the values applied through Group Policy until that setting is set to other values." This is a major reason configured state and effective state diverge. [Source: Security policy settings - Windows 10 — Persistence of security settings policy, https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings]

Also: default security settings refresh on restart, every 90 minutes (workstation/server) or 5 minutes (DC), **and every 16 hours (960 minutes) even if no GPO changed**. [Source: Security policy settings - Windows 10 — When security settings are applied, https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings] · [Source: Security Policy Settings Technical Overview — When security settings are applied, https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/jj966251(v=ws.11)]

---

### 16. Foreground vs background refresh; intervals; triggers

**Definition.** Initial ("foreground") processing happens at computer startup and user logon; periodic ("background") refresh happens asynchronously afterwards. [Source: Group Policy processing for Windows — How Group Policy processing works / Group Policy refresh, https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing]

**Mechanism / exact numbers:**

| Item | Value |
|---|---|
| Default background refresh (clients/member servers) | Every **90 minutes**, plus a random offset of **0–30 minutes** |
| Setting refresh value to 0 minutes | Refresh rate becomes **7 seconds** |
| Domain controllers | Check for computer policy changes every **5 minutes** |
| Security settings | Additionally re-applied every **16 hours** even with no GPO change |
| Processing time limit | **60 minutes** per processing instance, **not configurable** |
| AD replication | Typically < 1 minute intra-site |
| SYSVOL (DFSR) replication | 15 minutes intra-site; inter-site per schedule, minimum 15 minutes |

[Source: Group Policy processing for Windows — How Group Policy processing works / Group Policy refresh, https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing] · [Source: [MS-GPOL] Computer Policy Refresh Interval — default values, https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/11b6dc18-8d8a-48d3-b15d-bbc056e01235] · [Source: Group Policy refresh interval for computers — 0–64,800 minutes, 7 seconds at 0, random offset, https://learn.microsoft.com/en-us/previous-versions/ms813077(v=msdn.10)?redirectedfrom=MSDN] · [Source: Diagnose Discovery, Connectivity, Timing, and Performance — processing modes / 60-minute limit, https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/8-diagnose-discovery-timing-performance] · [Source: Security policy settings - Windows 10 — When security settings are applied, https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings]

**Which extensions run when:**

- **Folder Redirection**: user logon only.
- **Software Installation**: computer startup and user logon only (periodic processing could try to uninstall/upgrade a running application).
- **Scripts**: the Scripts extension is *processed* on background refresh, but individual scripts run only at startup, shutdown, logon, logoff.
- Registry and security settings are applied periodically.

[Source: Background Refresh of Group Policy — body and Caution, https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/background-refresh-of-group-policy] · [Source: Group Policy processing for Windows — How Group Policy processing works, https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing] · [Source: Applying Group Policy — body, https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/applying-group-policy]

**On-demand refresh.** `gpupdate.exe`, `Invoke-GPUpdate`, or GPMC "Group Policy Update" on an OU. Applications can call `RefreshPolicy`; servers cannot request on-demand application by a client. [Source: Group Policy processing for Windows — Trigger Group Policy update, https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing] · [Source: Background Refresh of Group Policy — body, https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/background-refresh-of-group-policy]

**Caveats.** Foreground processing can be synchronous or asynchronous (Fast Logon Optimization); "Always wait for the network at computer startup and logon" forces synchronous behavior, but enabling it globally is discouraged as a troubleshooting shortcut. Disconnected/offline sign-in with cached credentials can succeed while domain policy retrieval fails and waits for a later background refresh. [Source: Diagnose Discovery, Connectivity, Timing, and Performance — Distinguish processing modes / Account for disconnected processing, https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/8-diagnose-discovery-timing-performance]

---

### 17. DC discovery and site placement (why the right DC matters)

**Definition.** Group Policy is a **pull** protocol: the client discovers and connects to a DC, then queries AD and SYSVOL. [Source: [MS-GPOD] Group Policy Application — pull model / DC discovery, https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/93034e3d-b13f-440c-8fb6-8c2195c7cb53]

**Mechanism.** The client must: identify its AD site → query DNS SRV records → select a DC → authenticate → reach LDAP and SYSVOL. DNS-based DC Locator registers SRV records (including site-specific ones); the client performs a UDP LDAP ping and Netlogon caches the discovered DC to encourage a consistent directory view. [Source: Diagnose Discovery, Connectivity, Timing, and Performance — Validate domain controller discovery, https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/8-diagnose-discovery-timing-performance] · [Source: Locating Active Directory Domain Controllers in Windows and Windows Server — Discovery process, https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/dc-locator?tabs=dns-based-discovery]

Deep detail from the Microsoft AskDS blog: the GP service makes **three attempts** to contact a DC — first using cached DC information, then two forced rediscoveries; site discovery is an RPC call via Netlogon with a **5-minute TTL** on the cached site name; bandwidth estimation performs an authenticated LDAP bind under the processing security context (computer for computer policy, user for user policy — *computer context for loopback-replace*). [Source: Group Policy Slow Link Detection using Windows Vista and later — Locate a domain controller / During bandwidth estimation / Site query, https://learn.microsoft.com/en-us/archive/blogs/askds/group-policy-slow-link-detection-using-windows-vista-and-later]

**Relationships.** Site-linked GPOs depend on the computer's AD site, which depends on its IP address matching an AD subnet object; "Try Next Closest Site" changes DC Locator to prefer the lowest site-link-cost site with a DC when no DC exists in the client's own site. [Source: Diagnose Scope, Precedence, Filtering, and Targeting — Verify site placement, https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope] · [Source: Enabling Clients to Locate the Next Closest Domain Controller — body, https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/enabling-clients-to-locate-the-next-closest-domain-controller]

**Caveats.** A client can use a DC in another site, which changes which SYSVOL replica it reads and therefore whether a recent GPT change is visible. Ports commonly needed: LDAP 389, SMB 445 (SYSVOL), RPC 135 + dynamic ports for management. [Source: Diagnose Discovery, Connectivity, Timing, and Performance — Test only the required path, https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/8-diagnose-discovery-timing-performance]

---

### 18. Processing failures and how to verify them

**Definition.** Failures occur at distinct phases (discovery/connectivity, authentication, GPO retrieval, GPT retrieval, CSE processing) and each has characteristic evidence.

**Mechanism — key events** (from Microsoft's troubleshooting guidance):

| Event | Meaning |
|---|---|
| 1129 | Failure due to lack of network connectivity to a DC (e.g., LDAP 389 blocked) |
| 1006 | Could not authenticate to AD on a DC (LDAP bind failed) |
| 1030 | Failed to retrieve new Group Policy settings; auto-retry at next refresh |
| 1058 | Failed to read a file (gpt.ini / GPT) from a DC — name resolution, FRS/DFSR latency, or DFS client disabled |
| 1053 | Could not resolve the user name; DC replication latency or OU read permissions |
| 1097 | Could not determine computer account; often >5-minute time skew |
| 4016 / 5016 | CSE processing begin / successful completion |

[Source: Applying Group Policy troubleshooting guidance — Common issues and solutions, https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/applying-group-policy-troubleshooting-guidance]

**Verification method.** The Group Policy **operational log** is divided into pre-processing, processing, and post-processing phases, correlated by a unique **ActivityID** per processing instance; `gpresult /h` produces the HTML RSoP report for observed data; `gpsvc.log` (GPSvc debug logging via `GPSvcDebugLevel`) provides verbose detail. [Source: Applying Group Policy troubleshooting guidance — Troubleshooting checklist / Determine the instance / Enable GPSvc logging / Gather key information, https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/applying-group-policy-troubleshooting-guidance]

**Caveats.** A "denied GPO" in the operational log or `gpresult` reports *why* the GPO was excluded — this is the difference between assumed and effective configuration. The event's `User` field distinguishes computer processing (`SYSTEM`) from user processing. [Source: Applying Group Policy troubleshooting guidance — Event ID 1058 / checklist, https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/applying-group-policy-troubleshooting-guidance]

---

### 19. RSoP: Group Policy Results vs Group Policy Modeling

**Definition.** RSoP is a WMI/CIM-based query engine that reports policy settings and their precedence. It has two operational modes with fundamentally different data sources. [Source: Use Resultant Set of Policy to Manage Group Policy — Introduction, https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/dn789183(v=ws.11)] · [Source: Deploying Group Policy Using Windows Vista — body (CIMOM, GPDAS), https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-vista/cc766208(v=ws.10)?redirectedfrom=MSDN]

| | **Group Policy Results** (formerly RSoP *logging* mode) | **Group Policy Modeling** (formerly RSoP *planning* mode) |
|---|---|---|
| Data source | **Observed**: RSoP data gathered from the destination computer | **Simulated**: a service on a DC calculates the net effect using virtual CSEs |
| What it answers | What settings are *actually in effect* for a user/computer | What *would* apply under specified/hypothetical conditions |
| Where processed | On the target computer; stored in its CIMOM/WMI repository, queried by GPMC | On a DC (GPDAS / planning-mode service); results stored in a local CIMOM on the DC |
| Prerequisites | `Remotely access Group Policy Results data` permission on the domain/OU, **or** local Administrators membership on the target plus network connectivity | `Perform Group Policy Modeling analyses` permission on the domain/OU |
| Simulation inputs | N/A (reads real data) | User/computer container, slow link, loopback mode, site, simulated user/computer group membership, WMI filters |
| Local GPOs | Included (real client data) | **Not evaluated** — a documented source of simulation vs. actual differences |
| Output | HTML report in GPMC; "Winning GPO" per setting; `gpresult.exe` gives the same data from the command line | HTML report saved as a query; "Winning GPO"; Advanced View shows Precedence tabs including GPOs that tried but failed to set a value |

[Source: Group Policy Modeling and Results in Windows — Group Policy Modeling / Group Policy Results / Evaluate policy settings from the command line, https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results] · [Source: Using Group Policy Modeling and Group Policy Results to Evaluate Group Policy Settings — body, https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc780305(v=ws.10)] · [Source: Use Resultant Set of Policy to Manage Group Policy — Introduction / Additional considerations, https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/dn789183(v=ws.11)] · [Source: Resultant Set of Policy Tools and Settings — RSoP Extension / Version compatibility, https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc779663(v=ws.10)?redirectedfrom=MSDN]

**Mechanism (RSoP internals).** RSoP gathers its information from the CIMOM database (CIM-compliant object repository) via WMI; CSEs log their applied settings into WMI during processing, which is what makes Group Policy Results a record of *what happened*, not a recomputation. [Source: Use Resultant Set of Policy to Manage Group Policy — Introduction, https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/dn789183(v=ws.11)] · [Source: Security policy settings - Windows 10 — Scecli.dll "logs application of security policy into WMI (RSoP)", https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings]

**Relationships.** Modeling is for planning "what if" (moving objects, changing group membership, WMI filter effects, slow link, loopback); Results is for verifying the effective configuration of a real machine. Both show "Winning GPO", but Modeling's precedence data is simulated and omits local GPOs. [Source: Group Policy Modeling and Results in Windows — Group Policy Modeling, https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results]

**Caveats.** Legacy requirements vary by OS (planning mode historically required a Windows Server 2003 DC; logging mode required only the WS2003 *schema* for remote delegation; modern GPMC performs simulation via a DC service). If the reporting computer doesn't support Group Policy Preferences while the target does, Preferences settings will not appear in the report. `gpresult /h` is the command-line equivalent of Group Policy Results. [Source: Resultant Set of Policy Tools and Settings — Version compatibility, https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc779663(v=ws.10)?redirectedfrom=MSDN] · [Source: Use Resultant Set of Policy to Manage Group Policy — Additional considerations, https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/dn789183(v=ws.11)] · [Source: Group Policy Modeling and Results in Windows — Evaluate policy settings from the command line, https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results]

---

### 20. Policy vs Preference — enforcement, persistence, and targeting

**Definition.** `Policies` are *managed* settings that are enforced and self-reverting; `Preferences` are *unmanaged* settings that establish a starting configuration users may change. [Source: Define GPOs — Policies and preferences, https://learn.microsoft.com/en-us/training/modules/implement-group-policy-objects/2-define-gpos]

**Mechanism / differences:**

| Property | Policy | Preference |
|---|---|---|
| Registry target | Reserved, restricted `Policies` branches under HKLM/HKCU | Same locations a user/admin would set manually |
| User UI | Compliant app reads policy key and disables the UI | UI remains fully available |
| Enforcement | Enforced; reapplied every refresh; removed/reverted when GPO out of scope | Not enforced; reapplied each refresh by default; **tattoos** by default (persists when GPO out of scope) |
| Conditional application | GPO-level security/WMI filtering only | Adds **item-level targeting** (group, OS, IP range, registry, file, environment variable, LDAP query, etc.) |
| Actions | Enabled / Disabled / Not Configured | Create, Replace, Update, Delete; `Apply once and do not reapply`; `Remove this item when it is no longer applied` (forces Replace; not available for Delete) |
| Coverage | Settings that exist as policy | Also things with no policy setting (mapped drives, shortcuts, scheduled tasks, local group membership) |

[Source: Define GPOs — Policies and preferences / The Policies node / The Preferences node, https://learn.microsoft.com/en-us/training/modules/implement-group-policy-objects/2-define-gpos] · [Source: Group Policy preferences in Windows — Client-side extensions / Common configurations / Item-level targeting, https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-preferences] · [Source: Configure Common Options — body, https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-R2-and-2008/cc772371(v=ws.11)]

**Mechanism (preference processing).** There are 20 preference CSEs. During processing, the infrastructure hands each preference extension the list of changed and out-of-scope GPOs plus context such as slow-link state; the extension processes items sequentially top-to-bottom, applying each item's action; item-level targeting can block an item; processing stops at the end or on "Stop processing items in this extension if an error occurs" / "Apply once and do not reapply". [Source: Group Policy preferences in Windows — Client-side extensions / Common configurations, https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-preferences] · [Source: Group Policy processing for Windows — Group Policy Preference client-side extensions, https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing]

**Relationships (precedence when both exist).** Classic registry-policy guidance: if both a policy and a preference target the same behavior, **the policy wins** and the preference is ignored, because they use *different registry keys*; disabling/removing the policy makes the preference take effect again. [Source: Implementing Registry-Based Group Policy for Applications — Policy versus Preference / Table 2, https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-2000-server/bb742499(v=technet.10)]

**Caveats.** "Filtering isn't a security boundary" — a user who can read the GPO can read preference configuration; never place secrets in preference XML. [Source: Diagnose Scope, Precedence, Filtering, and Targeting — Note on filtering, https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope] Preferences are technically still "policy" in the sense that they deploy via GPO and are managed the same way, but their *write path* is unmanaged — this is a frequent source of terminology confusion. [Source: [MS-GPPREF] Overview — body, https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gppref/b8aff061-5014-484a-84c3-0165be5fb4b1]

---

### 21. GPO "configured state" vs the effective state of a machine

This is the synthesis concept for the knowledge base: the configuration an administrator sees in GPMC is only an *intention* stored in the GPC/GPT. The *effective* state is what a particular machine/user actually has after discovery, filtering, precedence, CSE application, and any subsequent local modification. The two diverge for well-documented reasons:

| Divergence cause | Mechanism / evidence |
|---|---|
| Replication latency | GPC (AD) and GPT (SYSVOL) replicate independently; client may read a DC whose SYSVOL copy is stale (FRS/DFSR latency explicitly cited in Event 1058) |
| Refresh timing | 90 ± 0–30 minutes for clients, 5 minutes for DCs, plus 16-hour security reapply; changes are not immediate |
| Scope/link state | GPO unlinked, link disabled, GPO side disabled, or "empty" side → denied/not processed |
| Filtering | Security filtering (Read + Apply), WMI filter false/error, stale security token requiring sign-out/restart |
| Inheritance/loopback | Block Inheritance, Enforced, loopback Merge/Replace change which GPO list supplies user settings |
| Precedence/extension semantics | Last-writer-wins for single-valued registry settings; additive/ordered CSEs have multiple contributors |
| Processing failure | Connectivity/auth/DC discovery faults (Events 1129, 1006, 1030, 1058, 1053, 1097), WMI timeouts, 60-minute time budget |
| Foreground-only extensions | Software Installation and Folder Redirection do not run on background refresh; scripts only run at their triggers |
| Tattooing | Security settings and preferences can persist after the GPO no longer applies |
| Direct registry changes | Policy rewrites/removes managed values each refresh; preference writes are user-modifiable and persist |
| Authoring metadata mismatch | GPMC shows settings from the Central Store/local ADMX; a machine lacking a supporting OS/app ignores "Supported on" settings |

[Source: Group Policy processing for Windows — Group Policy refresh / Group Policy Filtering / Enforced / Block Inheritance / Loopback, https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing] · [Source: Applying Group Policy troubleshooting guidance — Common issues and solutions, https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/applying-group-policy-troubleshooting-guidance] · [Source: Diagnose Scope, Precedence, Filtering, and Targeting — body, https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope] · [Source: Diagnose Discovery, Connectivity, Timing, and Performance — body, https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/8-diagnose-discovery-timing-performance] · [Source: Security policy settings - Windows 10 — Persistence of security settings policy, https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings] · [Source: Define GPOs — Policies and preferences, https://learn.microsoft.com/en-us/training/modules/implement-group-policy-objects/2-define-gpos] · [Source: Group Policy Modeling and Results in Windows — "Modeling doesn't include evaluating any local GPOs", https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results]

**Verification rule for the knowledge base:** to establish *effective* configuration, query the machine (Group Policy Results / `gpresult /h`, plus the actual registry/SAM/LSA/SCM state) rather than inferring from GPMC. Use Modeling only for "what-if", never as proof of what is applied. [Source: Group Policy Modeling and Results in Windows — Group Policy Results / Group Policy Modeling, https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results]

---

### 22. Direct configuration vs GPO vs registry configuration — precedence summary

**Definition.** Three configuration channels exist: (a) GPO **Policy** — managed, reserved registry keys, enforced and self-reverting; (b) GPO **Preference** — unmanaged, normal registry/file locations, tattooed; (c) **direct configuration** by an administrator/user or an application writing the same "preference" location.

**Mechanism.** For managed settings, the client removes and rewrites the reserved Policies values on each refresh, so a manual edit to a *policy* key is overwritten at next refresh. For unmanaged/preference values, the client writes to the same location a human would use, so a manual edit persists until the next refresh rewrites it (unless `Apply once and do not reapply` or `Remove this item when it is no longer applied` is configured). [Source: Define GPOs — Policies and preferences, https://learn.microsoft.com/en-us/training/modules/implement-group-policy-objects/2-define-gpos] · [Source: Group Policy preferences in Windows — Common configurations, https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-preferences]

Where a policy and a preference coexist for the same behavior, they occupy different registry keys and the policy determines behavior; when the policy is removed/disabled the preference resurfaces. [Source: Implementing Registry-Based Group Policy for Applications — Table 2 Results of Group Policy Settings and Preferences, https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-2000-server/bb742499(v=technet.10)]

**Caveats.** Security settings are a special case: because of `Secedit.sdb` history and tattooing, "removing the GPO" does not necessarily restore a prior default. [Source: Security policy settings - Windows 10 — Persistence of security settings policy, https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings]

---

## Important Distinctions and Common Misconceptions

| # | Misconception | Correct, sourced statement |
|---|---|---|
| 1 | "A GPO is one object stored in AD" | It is a GUID-named **virtual** object with a logical half (GPC in AD) and a physical half (GPT in SYSVOL); both must be present and synchronized for settings to apply. [Source: Group Policy overview for Windows Server — What is a Group Policy; Group Policy Storage — body] |
| 2 | "GPC and GPT replicate together" | Two independent mechanisms: AD replication for GPC, FRS/DFSR for SYSVOL; intra-site AD is usually <1 min but SYSVOL is ~15 min, so replication lag is a real cause of divergence. [Source: Group Policy processing for Windows — Group Policy refresh] |
| 3 | "Close/OU GPO always wins" | True for **single-valued** managed settings via LSDOU + link order + last-writer-wins. Additive/ordered extensions (scripts, firewall rules, preferences, security merge) can have multiple contributing sources; "winning GPO" is incomplete. [Source: Diagnose Scope... — Identify winning plus contributing sources] |
| 4 | "Link order 1 means applied first" | Link order 1 has the *highest precedence* and is processed **last** within a SOM. [Source: Diagnose Scope... — Build the candidate list; Group Policy Management Console — Change GPO link order] |
| 5 | "Block Inheritance blocks everything from parents" | It blocks only non-enforced inherited links; it does not block GPOs linked directly to the container and does not block enforced parent links. Enforced is a *link* property; Block Inheritance is a *container* property. [Source: Group Policy processing for Windows — Block Inheritance; MS-GPOL Domain SOM Search — gpOptions] |
| 6 | "Security filtering is applied per setting" | It applies to the entire GPO; both **Read** and **Apply Group Policy** are required, Deny overrides Allow, and group membership is frozen in the security token until logon/restart. [Source: Group Policy processing for Windows — Group Policy Filtering; Filtering the Scope of a GPO — body; Diagnose Scope... — token evidence] |
| 7 | "WMI filter failure = GPO just skipped" | A false query result is a filtering decision; a timeout/provider failure is a **processing failure**. Per protocol, LDAP retrieval failure skips evaluation and assumes allowed; local evaluation error terminates policy application and logs an event. [Source: Diagnose Scope... — Diagnose WMI filtering; MS-GPOL WMI Filter Evaluation — steps 2–3] |
| 8 | "Loopback changes computer settings" | Loopback is a *computer configuration* setting that changes which GPO list supplies **user** settings; Merge appends the computer's list (higher precedence), Replace uses only the computer's list. [Source: Group Policy processing for Windows — Loopback processing mode; Loopback processing KB 231287] |
| 9 | "Background refresh re-applies everything" | CSEs reapply by default only when a GPO or the GPO list changed; Folder Redirection and Software Installation are foreground-only; scripts run only at their trigger events. [Source: Background Refresh of Group Policy — body; Group Policy processing for Windows — How Group Policy processing works] |
| 10 | "Refresh is exactly every 90 minutes" | Default is 90 minutes **plus a random 0–30 minute offset**; DCs poll at 5 minutes; security settings also every 16 hours regardless of change; zero-minute setting yields 7 seconds. [Source: Group Policy processing for Windows — Group Policy refresh; MS-GPOL Computer Policy Refresh Interval] |
| 11 | "Modeling tells me what is applied" | Modeling is a DC-side **simulation** that does not evaluate local GPOs; only Group Policy Results (or `gpresult`) reports actually observed effective settings. [Source: Group Policy Modeling and Results in Windows — Modeling / Results] |
| 12 | "GPMC Inheritance tab is the effective result" | It omits site links, security filtering, and WMI filtering. [Source: Implement Group Policy Object scope and inheritance — Evaluating precedence] |
| 13 | "Preferences are just another way to set policy" | Policies are managed (reserved registry, enforced, self-reverting); preferences are unmanaged (normal locations, tattoo by default, item-level targeting). Policy wins over preference when both target the same behavior, via different keys. [Source: Define GPOs — Policies and preferences; Implementing Registry-Based Group Policy for Applications — Table 2] |
| 14 | "Deleting/unlinking a GPO always removes its settings" | Managed policy values revert when out of scope, but **security settings and preferences can tattoo** and persist. [Source: Security policy settings - Windows 10 — Persistence of security settings policy; Group Policy preferences in Windows — Common configurations] |
| 15 | "Restricted Groups can manage domain groups" | Microsoft explicitly does not support it; Restricted Groups is a local/client group mechanism. [Source: Description of group policy restricted groups — body] |
| 16 | "ADMX files in the Central Store are the applied settings" | They are authoring metadata (setting definitions and registry mappings). Applied values live in `registry.pol` / `.inf` inside each GPO's GPT. [Source: Create and Manage Central Store — The Central Store; MS-GPREG Registry Extension Encoding Overview] |
| 17 | "Filtering is a security boundary" | It is not: a principal who can read a GPO can read preference configuration; never store secrets in preference XML. [Source: Diagnose Scope... — Note on filtering] |
| 18 | "GPO order is read directly left-to-right from `gPLink`" | The `gPLink` order defines link order, but GPMC's order-1 link has highest precedence and is processed last; one Learn page's reverse-reading prose is internally inconsistent — use MS-GPOL and GPMC pages. [Source: MS-GPOL Domain SOM Search — note on order; Group Policy Management Console — Change GPO link order] |

---

## Recommended Diagrams

Each diagram should be built with the cited source open alongside it. All are conceptual/technical, not attack-oriented.

1. **"Anatomy of a GPO — logical vs physical"**
   - Show: ADMIN authoring (GPMC) → GPC in AD `CN=Policies,CN=System,<domain>` with attributes (`gPCFileSysPath`, `gPCMachineExtensionNames`, `gPCUserExtensionNames`, `gPCWQLFilter`, version, DACL) and GPT in `\\domain\SYSVOL\domain\Policies\{GUID}\{Machine,User}` with `gpt.ini`, `registry.pol`, `.inf`, scripts, preference XML; arrow labelled "same GUID"; replication arrows: GPC → AD replication, GPT → DFSR/FRS.
   - Backing: [Source: [MS-GPOD] Group Policy Structure — Logical/Physical components, https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/260b58dc-da14-400b-8b82-6abbfd529fbf] · [Source: Group Policy processing for Windows — Group Policy refresh, https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing]

2. **"Client application pipeline"**
   - Show: trigger (startup/logon/refresh) → DC discovery (DNS DC Locator, site) → DN discovery → Domain SOM / Site SOM searches (`gpLink`, `gpOptions`) → GPO search (GPC attributes) → GPO filter evaluation → WMI filter evaluation → link-speed detection → CSE invocation → PolicyChange event; annotate HKLM/HKCU/SAM/LSA/SCM outputs.
   - Backing: [Source: [MS-GPOD] Group Policy Application — conceptual summary, https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/93034e3d-b13f-440c-8fb6-8c2195c7cb53] · [Source: Client-side Processing of Group Policy — body, https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/client-side-processing-of-group-policy]

3. **"LSDOU + nested OU + link order + last-writer-wins"**
   - Show a vertical stack: Local, Site, Domain, Parent OU, Child OU; within each box GPO links 1..n with link 1 highlighted; arrows top→bottom labelled "processed in order, later wins"; side notes: Block Inheritance (container, gpOptions=1) crossing out non-enforced inherited links, Enforced (link bit 0x2) punching through; callout "single-valued only; additive CSEs have multiple contributors".
   - Backing: [Source: [MS-GPOL] GPO Processing Order — body, https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/41d4bdd2-352b-46bc-a8a8-5eba011bab52] · [Source: Diagnose Scope... — LSDOU / inheritance / contributing sources, https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope]

4. **"Scope → filter → precedence funnel"**
   - Candidate list (SOM links) → security filter (Read + Apply; stale token) → WMI filter (true/false vs error) → precedence/extension semantics → effective setting.
   - Backing: [Source: Diagnose Scope... — "Scope determines candidate GPO list; Filtering determines which candidate GPOs apply; Precedence determines source of single-valued settings; Extension semantics determine how additive or ordered settings combine," https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope]

5. **"Loopback Merge vs Replace"**
   - Two parallel columns: user's OU GPO list, computer's OU GPO list. Merge: concatenate user + computer, computer wins on conflict. Replace: user list crossed out, only computer list supplies user settings. Annotate "computer configuration setting; AD only; security filter evaluated against user".
   - Backing: [Source: Group Policy processing for Windows — Loopback processing mode, https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing] · [Source: Loopback processing of Group Policy KB 231287 — Merge/Replace, https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/loopback-processing-of-group-policy]

6. **"Foreground vs background timing"**
   - Timeline: startup (computer foreground, sync/async) → user sign-in (user foreground) → desktop → background refresh (90 + 0–30 min; DC 5 min; security 16 h). Mark: Software Installation/Folder Redirection foreground-only; scripts at triggers; 60-minute per-instance cap; synchronous vs asynchronous.
   - Backing: [Source: Group Policy processing for Windows — How Group Policy processing works / Group Policy refresh, https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing] · [Source: Diagnose Discovery, Connectivity, Timing, and Performance — processing timeline / modes, https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/8-diagnose-discovery-timing-performance]

7. **"RSoP: observed vs simulated"**
   - Two branches: Group Policy Results → target machine CIMOM/WMI → HTML report (actual); Group Policy Modeling → DC GPDAS/virtual CSEs → simulated HTML report (no LGPO). Show prerequisite badges and "Winning GPO / Precedence tab".
   - Backing: [Source: Group Policy Modeling and Results in Windows — body, https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results] · [Source: Deploying Group Policy Using Windows Vista — CIMOM/GPDAS, https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-vista/cc766208(v=ws.10)?redirectedfrom=MSDN]

8. **"Security Settings CSE data flow"**
   - GPO `.inf` on SYSVOL → Scecli.dll (CSE) → merge by LSDOU → Secedit.sdb → LSA (user rights) / SAM (restricted groups) / SCM (services) / registry / file system; annotate "tattooing" return arrow from database history and 16-hour reapply.
   - Backing: [Source: Security policy settings - Windows 10 — Security Settings extension architecture / Security settings policy processing / Persistence, https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings]

9. **"Policy vs Preference write paths"**
   - Two lanes: Policy → `registry.pol` → reserved `Policies` key under HKLM/HKCU → UI disabled → reverted when out of scope; Preference → preference XML/cse → normal registry/file location → UI available → tattooed (with option toggles). Include "policy wins when both present" bracket.
   - Backing: [Source: Define GPOs — Policies and preferences, https://learn.microsoft.com/en-us/training/modules/implement-group-policy-objects/2-define-gpos] · [Source: Implementing Registry-Based Group Policy for Applications — Table 2, https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-2000-server/bb742499(v=technet.10)]

---

## Source Inventory

| # | Title | Author/Org | URL | Relevant section/page | Date/version |
|---|---|---|---|---|---|
| 1 | Group Policy overview for Windows Server | Microsoft (Orin-Thomas) | https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-overview | What is a Group Policy; Client-side extensions; What is an OU | 2025-06-10; updated 2026-04-16 |
| 2 | Group Policy processing for Windows | Microsoft (Orin-Thomas) | https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing | How processing works; Enforced; Block Inheritance; Filtering; Loopback; Refresh | 2025-06-16 |
| 3 | Group Policy scope in Windows | Microsoft (robinharwood) | https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-scope | Linking; GPLink attribute; GPO filtering; GPO conflict resolution | 2025-06-13; updated 2025-09-15 |
| 4 | Group Policy Management Console in Windows | Microsoft (Orin-Thomas) | https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-management-console | Prerequisites; Link/Unlink; Change link order; Disable sides | 2025-05-14; updated 2026-02-16 |
| 5 | Group Policy Modeling and Results in Windows | Microsoft (Orin-Thomas) | https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-modeling-results | Prerequisites; Group Policy Modeling; Group Policy Results; Command line | 2024-04-16; updated 2024-04-22 |
| 6 | Group Policy preferences in Windows | Microsoft (robinharwood) | https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-preferences | Client-side extensions; Common configurations; Item-level targeting | 2025-06-16; updated 2025-09-15 |
| 7 | [MS-GPOD] Group Policy Structure | Microsoft Open Specifications (cindyle) | https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/260b58dc-da14-400b-8b82-6abbfd529fbf | Logical component; Physical component; GPO path | 2024-10-30 |
| 8 | [MS-GPOD] Group Policy Application | Microsoft Open Specifications (cindyle) | https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/93034e3d-b13f-440c-8fb6-8c2195c7cb53 | Pull model; two modes; DC/DN/SOM/GPO search; filtering; PolicyChange | 2024-10-30 |
| 9 | [MS-GPOD] Group Policy Extensions | Microsoft Open Specifications (cindyle) | https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/896f59a5-5b72-4fb5-b1d4-8d007fdd6cb3 | CSE/tool GUID pairs; gPCMachineExtensionNames; gPCUserExtensionNames | 2024-10-30 |
| 10 | [MS-GPOL] GPO Processing Order | Microsoft Open Specifications (cindyle) | https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/41d4bdd2-352b-46bc-a8a8-5eba011bab52 | Full body (LSDOU for non-enforced GPOs) | 2024-04-23 |
| 11 | [MS-GPOL] Domain SOM Search | Microsoft Open Specifications (cindyle) | https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/08090b22-bc16-49f4-8e10-f27a8fb16d18 | gpLink format; GPLinkOptions bitmask; gpOptions; link order note | 2024-10-30 |
| 12 | [MS-GPOL] WMI Filter Evaluation | Microsoft Open Specifications (cindyle) | https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/494e3623-391d-40ba-a648-672119a07b5f | Steps 1–4 (gPCWQLFilter, msWMI-Parm2, failure handling) | (Open Specs, current) |
| 13 | [MS-GPOL] Computer Policy Refresh Interval | Microsoft Open Specifications | https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpol/11b6dc18-8d8a-48d3-b15d-bbc056e01235 | Default 5 min (DC) vs 90 + 0–30 min (others) | (Open Specs, current) |
| 14 | [MS-GPREG] Registry Policy Message Syntax | Microsoft Open Specifications | https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpreg/5c092c22-bf6b-4e7f-b180-b20743d368f5 | registry.pol ABNF; key/value/type/size/data; Machine vs User root | 2024-10-30 |
| 15 | [MS-GPREG] New or Changed GPO List Processing | Microsoft Open Specifications | https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpreg/57226664-ce00-4487-994e-a6b3820f3e49 | Sequential instruction processing; error handling | 2024-10-30 |
| 16 | [MS-GPREG] Registry Extension Encoding Overview | Microsoft Open Specifications | https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpreg/793775cd-8dc5-4ae7-8d69-343de988fca6 | ADMX → registry.pol; limited ADMX subset | 2024-04-23 |
| 17 | [MS-GPPREF] Overview | Microsoft Open Specifications | https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gppref/b8aff061-5014-484a-84c3-0165be5fb4b1 | Preferences applied as non-policy; CSE GUID pairs | (Open Specs, current) |
| 18 | Security policy settings - Windows 10 (Applies to Windows 10/11) | Microsoft (archived) | https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings | Architecture; GPO storage; processing order; security CSE; merging on DCs; persistence | 2017-04-19; updated 2026-04-27 |
| 19 | Security Policy Settings Technical Overview | Microsoft (archived) | https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/jj966251(v=ws.11) | When security settings are applied (16 hours) | 2016-08-31 |
| 20 | Diagnose Scope, Precedence, Filtering, and Targeting | Microsoft Learn Training (Orin-Thomas) | https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/4-diagnose-policy-scope | LSDOU; inheritance; winning/contributing sources; security/WMI filtering; loopback; site | 2026-08-01; updated 2026-08-03 |
| 21 | Diagnose Discovery, Connectivity, Timing, and Performance | Microsoft Learn Training (Orin-Thomas) | https://learn.microsoft.com/en-us/training/modules/advanced-group-policy-troubleshooting/8-diagnose-discovery-timing-performance | DC discovery; processing modes; 60-minute limit; slow link | 2026-08-01; updated 2026-08-03 |
| 22 | Applying Group Policy troubleshooting guidance | Microsoft Support | https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/applying-group-policy-troubleshooting-guidance | Checklist; ActivityID; Events 1129/1006/1030/1058/1053/1097/4016/5016; GPSvc logging | 2026-02-12; updated 2026-02-18 |
| 23 | Loopback processing of Group Policy (KB 231287) | Microsoft Support | https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/loopback-processing-of-group-policy | Summary; Merge/Replace; GetGPOList; filtering caveat | 2026-02-12; updated 2026-02-18 |
| 24 | Background Refresh of Group Policy | Microsoft (archived SDK docs) | https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/background-refresh-of-group-policy | 90 + 30 min; foreground-only extensions; change detection; gpupdate | 2018-05-31 |
| 25 | Client-side Processing of Group Policy | Microsoft (archived SDK docs) | https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/client-side-processing-of-group-policy | GetGPOList; CSE invocation by GPO list order | 2018-05-31 |
| 26 | Group Policy Storage | Microsoft (archived SDK docs) | https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/group-policy-storage | GPC/GPT definitions; FRS replication; synchronization requirement | 2018-05-31 |
| 27 | Filtering the Scope of a GPO | Microsoft (archived SDK docs) | https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/filtering-the-scope-of-a-gpo | Read + Apply Group Policy; Deny precedence; security groups | 2018-05-31 |
| 28 | Define GPOs | Microsoft Learn Training (Orin-Thomas) | https://learn.microsoft.com/en-us/training/modules/implement-group-policy-objects/2-define-gpos | Policies vs Preferences; registry keys; Not Configured/Enabled/Disabled; Nodes | 2026-06-05; updated 2026-06-11 |
| 29 | Implement Group Policy Object scope and inheritance | Microsoft Learn Training | https://learn.microsoft.com/en-us/training/modules/create-configure-group-policy-objects-active-directory/3-implement-object-scope-inheritance | Scoping; blocking; enforcing; Group Policy Inheritance tab limits | (Learn module, current) |
| 30 | Define Group Policy Objects | Microsoft Learn Training | https://learn.microsoft.com/en-us/training/modules/create-configure-group-policy-objects-active-directory/2-define-group-policy-objects | Policies node; Preferences node; policy/preference behavior | (Learn module, current) |
| 31 | Using Group Policy Modeling and Group Policy Results to Evaluate Group Policy Settings | Microsoft (archived, WS2003) | https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc780305(v=ws.10) | Planning vs logging mode; Winning GPO; no LGPO in modeling; gpresult syntax | 2009-10-08 |
| 32 | Use Resultant Set of Policy to Manage Group Policy | Microsoft (archived, WS2012 R2) | https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/dn789183(v=ws.11) | RSoP/CIMOM/WMI; Results vs Modeling; permissions | 2016-08-31 |
| 33 | Deploying Group Policy Using Windows Vista | Microsoft (archived) | https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-vista/cc766208(v=ws.10)?redirectedfrom=MSDN | CIMOM; GPDAS planning mode with virtual CSEs | (archived, Vista era) |
| 34 | Resultant Set of Policy Tools and Settings | Microsoft (archived, WS2003) | https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc779663(v=ws.10)?redirectedfrom=MSDN | RSoP extension; planning/logging services; version compatibility | (archived, WS2003) |
| 35 | Create and Manage Central Store | Microsoft Support | https://learn.microsoft.com/en-us/troubleshoot/windows-client/group-policy/create-and-manage-central-store | Central Store in SYSVOL PolicyDefinitions; ADMX/ADML; no ADM folder in GPT | 2026-02-12 |
| 36 | Group Policy settings show as Extra Registry Settings | Microsoft Support | https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/group-policy-settings-show-as-extra-registry-settings | Central Store vs local ADMX; EnableLocalStoreOverride | 2026-02-12 |
| 37 | Implementing Registry-Based Group Policy for Applications | Microsoft (archived, Windows 2000 Server) | https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-2000-server/bb742499(v=technet.10) | Policy vs Preference; Table 2 (policy wins, different keys) | 2009-12-09 |
| 38 | Description of group policy restricted groups | Microsoft Support | https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/description-of-group-policy-restricted-groups | Members / Member Of; local groups only; no domain groups | 2026-02-12 |
| 39 | Group policy with WMI filters can be denied or cause slow logon/boot | Microsoft Support | https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/group-policy-wmi-filters-denied-slow-logon-boot | WMI timeout / WBEM_E_TIMED_OUT; query scoping | 2026-02-12 |
| 40 | Group Policy refresh interval for computers | Microsoft (archived) | https://learn.microsoft.com/en-us/previous-versions/ms813077(v=msdn.10)?redirectedfrom=MSDN | 90 min default; 0–64,800 range; 0 = 7 seconds; random offset | 2017-05-04 |
| 41 | Locating Active Directory Domain Controllers in Windows and Windows Server | Microsoft | https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/dc-locator?tabs=dns-based-discovery | DNS-based discovery; SRV records; LDAP ping; caching | 2025-07-10 |
| 42 | Enabling Clients to Locate the Next Closest Domain Controller | Microsoft | https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/enabling-clients-to-locate-the-next-closest-domain-controller | DC Locator algorithms with/without Try Next Closest Site | 2025-05-12 |
| 43 | Group Policy Slow Link Detection using Windows Vista and later | Microsoft (AskDS blog, archived) | https://learn.microsoft.com/en-us/archive/blogs/askds/group-policy-slow-link-detection-using-windows-vista-and-later | Three DC attempts; cached site TTL; authenticated LDAP bind; loopback-replace context | (blog, Vista-era) |
| 44 | Loopback processing with merge or replace | Microsoft (archived, WS2003) | https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc782810(v=ws.10)?redirectedfrom=MSDN | Replace vs Merge GPO list construction | 2009-10-08 |
| 45 | Fixing Core Group Policy problems: Group Policy | Microsoft (archived, WS2003) | https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc779631(v=ws.10) | Loopback security filtering uses user credentials | (archived, WS2003) |
| 46 | Apply Group Policy objects to Remote Desktop Services | Microsoft Support | https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/apply-group-policy-objects-rds | Loopback on RDS; computer account needs GPO security permission | 2026-02-12 |
| 47 | Folder redirection settings are still applied from Group Policy (KB 328008) | Microsoft Support | https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/settings-applied-group-policy | Loopback Replace + folder redirection edge case | 2025-01-15 |
| 48 | Applying Group Policy (SDK overview) | Microsoft (archived SDK docs) | https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/applying-group-policy | ACL check; last container processed wins; application deployment only at startup/logon | 2018-05-31 |
| 49 | Registry Policy File Format | Microsoft (archived SDK docs) | https://learn.microsoft.com/en-us/previous-versions/windows/desktop/Policy/registry-policy-file-format | REGFILE_SIGNATURE; record format; special value names | 2018-05-31 |
| 50 | Set-GPInheritance (GroupPolicy) | Microsoft (PowerShell docs) | https://learn.microsoft.com/en-us/powershell/module/grouppolicy/set-gpinheritance?view=windowsserver2025-ps | Block inheritance; enforced links cannot be blocked | (current, WS2025) |
| 51 | Administrative Template File (ADMX) Format | Microsoft (archived SDK docs) | https://learn.microsoft.com/en-us/previous-versions/windows/desktop/policy/admx-schema | ADMX/ADML split; PolicyDefinitions schema; Vista+ | 2018-05-31 |
| 52 | Create WMI Filters for the GPO | Microsoft | https://learn.microsoft.com/en-us/windows/security/operating-system-security/network-security/windows-firewall/create-wmi-filters-for-the-gpo | WQL examples; ProductType 1/2/3; one filter to many GPOs | 2016-09-06 |
| 53 | Group Policy Objects storage (Security policy settings section) | Microsoft (archived) | https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings | GPC/GPT; GROUP_POLICY_OBJECT structure | 2017-04-19 |

Source count: **53** (all Microsoft-owned: Learn, Open Specifications, Support, Learn Training, archived Microsoft docs, and one archived Microsoft blog). Primary reliance is on items 1–22.

---

## Gaps, Uncertainties and Version-Dependent Behavior

1. **Contradictory prose on `gPLink` processing order.** The "Group Policy scope in Windows" article states GPOs are "read from left to right" but "applied in reverse order", then paradoxically says "the last GPO in the sequence has the highest precedence". MS-GPOL's *Domain SOM Search* states only that appearance order defines link order, and GPMC/advanced-troubleshooting pages state link order 1 is highest precedence and processed last. The knowledge base should follow the protocol spec and GPMC pages and flag the Learn prose as unreliable. [Sources #3, #4, #11, #20]

2. **FRS vs DFSR.** Legacy docs say SYSVOL replicates by FRS; current docs say FRS *or* DFSR. Any statement about "15-minute SYSVOL replication" should be qualified as the DFSR default/scheduled behavior, not a universal constant. Migration state of a given domain cannot be inferred from documentation. [Sources #2, #26, #22]

3. **ADM vs ADMX/ADML.** Pre-Vista, ADM files were copied into each GPO's GPT; Vista+ introduced ADMX/ADML and the Central Store, and "the ADM folder is no longer created in a GPO". Assertions about where templates reside are version-dependent. [Sources #35, #51]

4. **"Exactly one local GPO".** Older references state "Each device ... has exactly one Group Policy Object that is stored locally"; modern Windows supports multiple local GPOs (LGPO tool, role-based LGPOs). Sources gathered here do not authoritatively document the modern multi-LGPO model, so the report does not assert it — flag as a research gap if the site needs LGPO detail. [Source #18]

5. **RSoP prerequisites are version-dependent.** Planning mode historically required a Windows Server 2003 DC and WS2003 schema for remote logging delegation; modern GPMC performs modeling through a DC service. "Any available domain controller running Windows 2003 or later" is literal legacy text in the current article. Treat version notes as historical, not current requirements. [Sources #5, #31, #32, #34]

6. **`gpresult.exe` output formats changed** across versions (`/z` verbose text in WS2003 era vs `/h` HTML in modern docs). Avoid presenting legacy syntax as current. [Sources #31, #5, #22]

7. **WMI filter failure semantics differ by layer.** The protocol spec says LDAP retrieval failure → skip evaluation and assume GPO allowed; local evaluation error → terminate policy application and log an event. Troubleshooting guidance emphasizes timeouts as processing failures. A knowledge-base statement should distinguish "filter returned false" from "filter could not be evaluated". [Sources #12, #20, #39]

8. **Refresh interval policy range and precedence.** "Group Policy refresh interval for computers" allows 0–64,800 minutes; if "Disable background refresh of Group Policy" is enabled the interval setting is ignored. The 90 ± 0–30 default and DC 5-minute default are protocol defaults that can be overridden. [Sources #40, #13, #2]

9. **Security setting tattooing is subsystem-specific.** Account/password/Kerberos settings are merged only from domain-root GPOs on DCs, while registry and file-system security objects maintain applied values until explicitly changed. Do not generalize "all settings revert". [Source #18]

10. **Managed policy vs preference registry keys.** The "four reserved, restricted registry keys" phrasing comes from a Learn training module; the exact set of policy key paths (e.g., `Software\Policies` and `Software\Microsoft\Windows\CurrentVersion\Policies` under HKLM/HKCU) is not fully enumerated in the gathered sources. If the site needs exact paths, consult the ADMX schema or MS-GPREG product behavior notes. [Sources #28, #14]

11. **Security filtering and token freshness is timing-sensitive.** Group membership changes generally require sign-out/sign-in (user) or restart (computer); Universal group membership resolution can involve Global Catalog or UMCG and is not guaranteed on every path. This needs careful wording to avoid overclaiming. [Source #20]

12. **Local GPO in Modeling.** Modeling omits local GPOs; this is a *documented design difference*, not a bug — but it means Modeling can never fully reproduce a machine's effective state. [Sources #5, #31]

13. **Cross-domain/site GPOs.** A site can span domains; a cross-domain GPO forces the client to fetch content from a DC in another domain, which is slow and generally not recommended. This was noted in an archived Microsoft blog but not re-verified against current official docs — treat as lower-confidence guidance. (Archived Microsoft blog: "Group Policy Basics Part 1", https://learn.microsoft.com/en-us/archive/blogs/musings_of_a_technical_tam/group-policy-basics-part-1-understanding-the-structure-of-a-group-policy-object)

14. **Event IDs and log names** are drawn from a current Microsoft Support article; individual IDs can differ in meaning across Windows versions. Always pair an event ID with its full description and Details-tab error code rather than relying on the number alone. [Source #22]

15. **Not covered here:** mutable/edge areas not authoritatively sourced in this pass — multiple-local-GPO details, exact GPO version-integer semantics in `gpt.ini` vs `versionNumber`, slow-link threshold defaults per CSE, and security-descriptor propagation for `registry.pol` `**SecureKey`. If the site needs those, dedicated follow-up research is required.
