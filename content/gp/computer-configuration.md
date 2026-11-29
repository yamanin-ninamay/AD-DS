---
title: "Computer Configuration"
section: gp
slug: computer-configuration
aliases: ["Computer Policy"]
summary: "Computer Configuration is the half of a Group Policy Object whose settings apply to the machine regardless of who signs in, stored under the GPT's Machine folder and written to HKLM and machine-level subsystems."
related:
  - user-configuration
  - gpt
  - client-side-extensions
  - registry-policy-and-admx
  - loopback-processing
  - gp-processing
refs:
  - title: "Define GPOs"
    author: "Microsoft Learn Training"
    url: "https://learn.microsoft.com/en-us/training/modules/implement-group-policy-objects/2-define-gpos"
    section: "Computer Configuration and User Configuration; Policies and preferences"
    date: "2026-06-05"
  - title: "[MS-GPOD] Group Policy Structure"
    author: "Microsoft Open Specifications"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/260b58dc-da14-400b-8b82-6abbfd529fbf"
    section: "Physical component; Machine and User subdirectories"
    date: "2024-10-30"
  - title: "[MS-GPREG] Registry Policy Message Syntax"
    author: "Microsoft Open Specifications"
    url: "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpreg/5c092c22-bf6b-4e7f-b180-b20743d368f5"
    section: "Key field; Machine versus User root"
    date: "2024-10-30"
  - title: "Security policy settings"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings"
    section: "Group Policy processing; Security Settings extension architecture"
    date: "2017-04-19"
  - title: "Group Policy processing for Windows"
    author: "Microsoft"
    url: "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing"
    section: "How Group Policy processing works; Optimize GPO processing"
    date: "2025-06-16"
---

## Overview

Every Group Policy Object (GPO) in an Active Directory Domain Services (AD DS) domain splits into **Computer Configuration** and [[user-configuration|User Configuration]]. Computer Configuration settings apply to the computer regardless of which security principal signs in; they are processed in computer policy mode against the computer account [Microsoft Learn: Define GPOs — Computer Configuration and User Configuration](https://learn.microsoft.com/en-us/training/modules/implement-group-policy-objects/2-define-gpos). This page covers that half's storage, processing phase and notable extensions; it is not a catalog of individual settings.

## Where the data lives

Physically, the computer half of the GPO is the `Machine` subdirectory of the [[gpt|GPT]] in SYSVOL: `Machine\registry.pol` for Administrative Template registry policy, `Machine` security-setting `.inf` templates, startup/shutdown scripts and software-installation metadata. The GPC's `gPCMachineExtensionNames` attribute tells the client which client-side extensions (CSEs) that GPO invokes for this half [Microsoft Learn: [MS-GPOD] Group Policy Structure — physical and logical components](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpod/260b58dc-da14-400b-8b82-6abbfd529fbf). Per MS-GPREG, the `Machine\registry.pol` file does **not** encode a hive in its keys: its location in the GPT determines that values are applied under `HKLM` [Microsoft Learn: [MS-GPREG] Registry Policy Message Syntax — Key field](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpreg/5c092c22-bf6b-4e7f-b180-b20743d368f5).

## How it works

The documented startup sequence is: networking starts, the client obtains an ordered GPO list for the computer, computer policy is applied (synchronous by default) in [[lsdou|local -> site -> domain -> OU -> child OU]] order, then startup scripts run [Microsoft Learn: Security policy settings — Group Policy processing](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/security-policy-settings). Computer policy is also evaluated on background refresh, where most CSEs reapply only after detecting a change. [[client-side-extensions|CSEs]] translate the files into OS state: the [[registry-policy-and-admx|Registry CSE]] writes policy values, the Security Settings CSE merges `.inf` settings into the security database and forwards them to LSA, SAM, the Service Control Manager and the file system, and the Scripts and Software Installation extensions have their own triggers.

## Scope and relationships

Computer Configuration is selected by links to the computer object's site, domain and OU chain; a GPO linked to a user's OU does not contribute computer settings. [[loopback-processing|Loopback processing]] is a computer-side setting, but it changes the GPO list used for **user** settings — an inversion worth remembering when analyzing an unexpected user setting on a shared host. A GPO's computer side can be disabled entirely ("Computer configuration settings disabled"), which removes that half from processing and is a documented processing optimization; a completely empty side is also skipped [Microsoft Learn: Group Policy processing for Windows — optimize GPO processing](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing).

## Misconceptions and version-dependent behavior

- **"Computer settings always override user settings."** They are processed in separate phases and write to different hives; the statement is a conflict-resolution generalization, not one combined list.
- **"Machine registry.pol contains HKLM paths."** The hive is implied by the `Machine` folder location, not stored in each instruction.
- **"Startup scripts run at every refresh."** The Scripts extension is processed on refresh, but individual scripts run at their startup/shutdown or logon/logoff triggers.
- Exact script timeouts, synchronous versus asynchronous defaults and "Always wait for the network" behavior are version- and policy-dependent; verify against the current documentation for the OS in question.

## Limitations — What this page does not tell you

This page does not enumerate individual computer settings, document the full GPT file layout, describe every computer CSE's merge rules, or provide a configuration walkthrough. It does not tell you what a particular host's effective computer policy is, whether a specific startup script ran, or how a given service's security descriptor was changed; use [[gp-results]], the operational log and the authoritative local subsystem for those questions.

## Related concepts

[[user-configuration]], [[gpt]], [[client-side-extensions]], [[registry-policy-and-admx]], [[loopback-processing]], [[gp-processing]], [[security-settings-engine]]
