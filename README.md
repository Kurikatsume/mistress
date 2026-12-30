<div align="center">

<img src="design-library/adapters/github/mistress-banner.svg" width="100%" alt="Mistress — Homeservers for independent homes" />

**QUEER · LOCAL · AUTONOMOUS**

*Technology as a practice of care.*

[Latest Voice checkpoint](docs/VOICE-0.8.1.md) · [Development checkpoint](docs/DEVELOPMENT-2026-12-29.md) · [Development roadmap](docs/ROADMAP.md) · [Architecture](docs/ARCHITECTURE.md) · [Philosophy](docs/PHILOSOPHY.md) · [Design library](design-library/README.md) · [License](LICENSE)

</div>

---

## Our infrastructure. Our data. Our rules.

Mistress is a modular, local-first homeserver project. It brings system health, backups, networking, smart homes, media and accessible interfaces together — without requiring a cloud platform to keep a home running.

It is being developed in a real household, one practical problem at a time. The goal is not another universal cloud platform, but technology which people can understand, own, maintain and adapt.

</div>

### What runs where

**Mistress** is the whole home system. Each household chooses where to run its services. Use the existing interfaces for Home Assistant, Nextcloud and Paperless-ngx.

**ServCunt** links a desktop to a home server for maintenance, network checks, backups and recovery. **Mistress Voice** adds optional speech, on-demand local models and individually approved external requests. The two modules have separate permissions. Home Assistant must remain usable with both turned off.

[How the components fit together](docs/COMPONENTS.md) · [Hacker ethics in practice](docs/PHILOSOPHY.md#hacker-ethics-in-practice) · [Open acceptance tests](docs/COMPONENTS.md#acceptance-tests)

## From global knowledge to individual autonomy

| Scale | What Mistress stands for |
| :--- | :--- |
| **Global** | Share knowledge, reusable source code and lessons; reduce dependence on central platforms. |
| **Community** | Independent households can support one another through shared skills, not shared control over private data. |
| **Household** | A local server coordinates services, backups and infrastructure chosen by the people who live there. |
| **Devices** | Small independent modules observe systems and networks with explicit permissions and readable status. |
| **Individual** | Each person chooses their own interface, accessibility preferences, alerts and level of automation. |

These are design principles and a direction for development, not a claim that a federation or multi-household management system already exists.

## AI, autonomy and the right to opt out

Intelligence should expand human agency, not become a prerequisite for it. Dependence on AI is a societal question as well as an individual one: automated decision-making and concentration of compute, data and power can affect even those who choose not to use AI.

Mistress therefore treats AI as an optional layer over reliable, understandable infrastructure. Essential home functions retain non-AI and, wherever feasible, physical fallback paths. Local processing is preferred; external models require deliberate consent, and autonomous actions have clearly bounded permissions.

> Every intelligent function must have a manual fallback. The human must remain in control.

The [Mistress Philosophy and Design Standards](docs/PHILOSOPHY.md) define nineteen standards (M-01–M-19) and acceptance criteria for manual control, privacy, local-first processing, resilience, portability, transparent automation, sustainable computing and voluntary participation. These are design requirements, not a claim of full present-day compliance.

## Development and availability

**30 December 2026** · [26 Dec · First inventory](docs/DEVELOPMENT-2026-12-26.md) → [28 Dec · Storage recovery](docs/DEVELOPMENT-2026-12-28.md) → [29 Dec · Backup and desktop progress](docs/DEVELOPMENT-2026-12-29.md)

**Mistress Voice 0.8.1:** Reviewed source and upgrade package are available; Windows installation and package verification succeeded on 30 December. Live voice, Home Assistant and security acceptance tests remain open. See the [0.8.1 checkpoint](docs/VOICE-0.8.1.md) for details.

The dated checkpoints above describe past development. For current design decisions, use the [component guide](docs/COMPONENTS.md) and [charter](docs/PHILOSOPHY.md). The repository contains selected source and prototypes. Check each module’s own instructions before use.

### Project guide

| Area | Where to start |
| --- | --- |
| Home services | [Architecture](docs/ARCHITECTURE.md) and the original applications’ documentation |
| ServCunt | [Process Agent and Process Center](windows/process-agent/) · [Earlier backup design](docs/BACKUP-02.md) · [Script backup branch](https://github.com/Kurikatsume/mistress/tree/windows-self-backup) |
| Mistress Voice | [0.8.1 upgrade guide](windows/mistress-v0.8.1/README.txt) · [Security and verification checkpoint](docs/VOICE-0.8.1.md) · [Earlier 0.6 baseline](windows/mistress/) |
| Local knowledge | [Knowledge and Memory](docs/KNOWLEDGE-MEMORY.md) · [Context Engine](windows/mistress/App/context_engine.py) |
| Contributions | [Roadmap](docs/ROADMAP.md) · [Review criteria](docs/COMPONENTS.md#acceptance-tests) |

### Design and media

| Module | Development status | Source / detail |
| :--- | :--- | :--- |
| Design Library 0.1 | 🟢 Source available | [Design system](design-library/README.md) · local fonts, artwork, tokens and independent adapters. |
| Home Assistant Media 0.4 | 🟡 Experimental | Eight root icons. Check rendering, navigation and compatibility after updates. |
| Pi-hole themes | 🟡 Browser preview tested | [Art, Night and Clear](design-library/README.md#pi-hole-6--test-in-the-browser) run in a scoped browser profile. The [Design Agent 0.4 source](https://github.com/Kurikatsume/mistress/tree/design/pi-hole-agent-v0.4/design-library/agent) includes a banner layout. Server configuration stays unchanged. |
| Jellyfin | 🟡 Adapter prepared | Service reported running. [Custom CSS](design-library/adapters/jellyfin/lavender-night.css) still needs a live web client test. |

## Current development priorities

Protect guest privacy, verify recovery independently and test routine controls without AI. Each change should make everyday use easier. Tell us what someone can do with the feature and how to switch it off.

## Lavender Art · a shared visual language

| Art | Night | Clear |
| :--- | :--- | :--- |
| Obsidian, lavender and original artwork | Quiet dark surfaces | Higher contrast, no artwork |
| Expressive | Focused | Readable |

The [Mistress Design Library](design-library/README.md) supplies a common palette, local Inter fonts and independent adapters. The offline preview demonstrates the interface without connecting to a homeserver. Clear is a contrast-oriented theme, not a certified accessibility standard.

## What comes next

- **Safety and reliability:** restore tests, unattended network checks, least-privilege review and reproducible installation.
- **ServCunt maintenance.** Show only necessary status summaries and link to each service’s own interface.
- **A personal digital home:** local document and media management, accessible controls, independent backups.
- **Optional local AI:** private, resource-aware assistance with explicit permissions and no default external inference.
- **Community-ready modules:** share tested installations and documentation without centrally managing other households.

[Read the detailed roadmap →](docs/ROADMAP.md)

## Principles

- Local first — external services are deliberate choices, not runtime requirements.
- Read before write — observe, explain and ask before security-sensitive actions.
- Privacy by design — keep credentials, raw network reports, personal files and backups outside version control.
- Public project documentation and commit messages use English; private operational planning is maintained separately.
- Care and accessibility — calm interfaces, clear status, reversible changes and room for individual needs.
- Solidarity — share what we learn, not control of each other's systems.

---

<div align="center">

**LOCAL FIRST.**

*Built for autonomy.*

**[Project maintainer](https://github.com/Kurikatsume)** · Est. 2026

</div>
