<div align="center">

<img src="design-library/adapters/github/mistress-banner.svg" width="100%" alt="Mistress — Homeservers for independent homes" />

**QUEER · LOCAL · AUTONOMOUS**

*Technology as a practice of care.*

[Development checkpoint](docs/DEVELOPMENT-2026-12-29.md) · [Development roadmap](docs/ROADMAP.md) · [Architecture](docs/ARCHITECTURE.md) · [Philosophy](docs/PHILOSOPHY.md) · [Design library](design-library/README.md) · [License](LICENSE)

</div>

---

## Our infrastructure. Our data. Our rules.

Mistress is a modular, local-first homeserver project. It brings system health, backups, networking, smart homes, media and accessible interfaces together — without requiring a cloud platform to keep a home running.

It is being developed in a real household, one practical problem at a time. The goal is not another universal cloud platform, but technology which people can understand, own, maintain and adapt.

<div align="center">
<img src="mistress-dashboard.webp" width="100%" alt="A woman paints a bright landscape inside a dark industrial room — the Lavender Art artwork." />

*Lavender Art — making digital infrastructure feel like home.*
</div>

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

The [Mistress Philosophy and Design Standards](docs/PHILOSOPHY.md) define eleven standards (M-01–M-11) and acceptance criteria for manual control, privacy, local-first processing, resilience, portability, transparent automation, sustainable computing and voluntary participation. These are design requirements, not a claim of full present-day compliance.

## Development and availability

**Development snapshot · 29 December 2026**

| Module | Development status | Source / detail |
| :--- | :--- | :--- |
| Mistress Core & Health | 🟢 Recovered local prototype | SQLite integrity and service startup reported successful on original system storage. Verify recurring runs and reboot. Linux sources still to be exported. |
| Communication Center | 🟢 Local prototype running | Local notifications and Home Assistant message export |
| Backup | 🟡 Implemented; verification needed | Scheduled SMB backup and SQLite snapshots. Restic extension prepared. Verify recent backups and independent restoration. |
| Network 0.2 | 🟡 Local prototype; timer installed | Read-only router inventory, DNS/DHCP checks, changes and TLS pinning; first unattended run not yet verified |
| Windows Process Center 0.4 | 🟡 Published prototype; local v0.5 not yet exported | [Process Center](windows/process-agent/Mistress-Process-Center-v0.4.ps1) · progress protocol, ETA where work size is known |
| Home Assistant | 🟢 Local integration running | Local dashboard, themes, sensors and mobile access |
| ServCunt OPS | 🟢 Local telemetry reported running | Collector and dashboard. Account for file writes during storage migration. |
| Nextcloud & Paperless-ngx | 🟡 Installed; recovery pending | Previously accessible over private HTTPS. Containers stopped after external storage removal. |
| Local AI / Mistress 0.6 | 🟡 Source available; live acceptance pending | [Ambient Intelligence](windows/mistress/README.txt) · local voice, knowledge and memory, explicit permissions, on-demand Ollama, optional Home Assistant bridge. 115 automated tests passed; live Windows acceptance pending. |
| Media | 🟡 Experimental customization | Local icon layer; visual and update compatibility review pending |
| Design Library 0.1 | 🟢 Source available | [Design system](design-library/README.md) · tokens, fonts, assets and adapters |
| Pi-hole | 🟡 Browser-only theme tested | Art / Night / Clear; experimental scoped userstyle, not a server patch |
| Jellyfin | 🟡 Adapter prepared | Custom CSS; live testing remains open |

🟢 Working or present as indicated · 🟡 Prototype, partial coverage or verification pending · ⚪ Planned

**Important:** a module running on the development homeserver does not mean its complete installer or source is available here yet. This repository is a development checkpoint, not a turnkey distribution or a complete system backup.

## Current development priorities

See the [28 December development checkpoint](docs/DEVELOPMENT-2026-12-28.md) for the detailed evidence, benchmark baseline, recovery lessons and acceptance priorities.

The homeserver core was recovered to its original system storage after external storage became unavailable. Personal cloud and document services previously ran but require storage recovery and restore verification. A replacement SSD migration is planned; The replacement-drive migration and application restore remain open.

Local AI inference has been demonstrated on a Windows desktop with Ollama and Qwen 2.5 7B (32.48 generated tokens/s in one local test). A Linux dual-boot experiment is planned to compare performance and preserve access to Windows-only creative software. A shared model store remains a proposal. Mistress 0.6 now includes permission-controlled local actions and an opt-in local voice listener, with real-device acceptance still pending.

Security monitoring should remain lightweight and actionable. Mobile notification delivery has been tested; end-to-end security monitor deployment remains unverified.

## Lavender Art · a shared visual language

| Art | Night | Clear |
| :--- | :--- | :--- |
| Obsidian, lavender and original artwork | Quiet dark surfaces | Higher contrast, no artwork |
| Expressive | Focused | Readable |

The [Mistress Design Library](design-library/README.md) supplies a common palette, local Inter fonts and independent adapters. The offline preview demonstrates the interface without connecting to a homeserver. Clear is a contrast-oriented theme, not a certified accessibility standard.

## What comes next

- **Safety and reliability:** restore tests, unattended network checks, least-privilege review and reproducible installation.
- **A connected control center:** connect network summaries, notifications and process progress to one dashboard.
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

**A project by [Kuri](https://github.com/Kurikatsume).** · Est. 2026

</div>
