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

**29 December 2026** · [26 Dec · First inventory](docs/DEVELOPMENT-2026-12-26.md) → [28 Dec · Storage recovery](docs/DEVELOPMENT-2026-12-28.md) → [29 Dec · Backup and desktop progress](docs/DEVELOPMENT-2026-12-29.md)

🟢 Last reported working or source present as described · 🟡 Partial or awaiting verification · 🟠 Recovery required · ⚪ Planned

This snapshot combines development reports and source checks. Linux versions refer to the first inventory. A local installation can be ahead of Git. The repository does not contain a full homeserver installer or a backup of household data.

### Homeserver and monitoring

| Module | Development status | Source / detail |
| :--- | :--- | :--- |
| Mistress Core & Health 1.4.1 | 🟢 Recovered on system storage | SQLite integrity and service startup passed locally. Check recurring runs after reboot. Linux source export pending. |
| Analytics 1.4.0 | 🟢 Local history | Descriptive 24-hour statistics. Recheck history after recovery. |
| Communication Center 1.4.1 | 🟢 Local prototype | Notifications and message export to Home Assistant. |
| Home Assistant & Matter | 🟢 Local integration | Dashboard, themes, sensors and mobile access. HA Export 1.3.2 supplies read-only JSON with freshness checks. |
| Pi-hole & Unbound | 🟢 DNS services | Both reported running after recovery. Snowflake also ran separately. Browser themes are independent of DNS. |
| ServCunt OPS 1.0 | 🟢 Local telemetry | Collector and dashboard. Pause this writer before moving Home Assistant data. |
| Network 0.2 | 🟡 Partial coverage | Read-only inventory, DNS/DHCP, changes and TLS pinning. [Confirm the 30-minute timer after recovery](docs/DEVELOPMENT-2026-12-29.md#homeserver-and-storage). |
| Security Lite | 🟡 Prepared | Mobile push worked in isolation. Alert deduplication and end-to-end operation remain open. |

### Backup and personal data

| Module | Development status | Source / detail |
| :--- | :--- | :--- |
| Raspberry Pi Backup 1.3.3 | 🟡 Successful run reported | SMB archive check and both SQLite snapshots passed after reconnection. Verify the next scheduled run, Restic coverage and an independent restore. |
| Windows Backup 0.2 | 🟡 Installer prepared separately | [Versioned Restic design](docs/BACKUP-02.md) · selected daily and broader monthly backups. Windows, VSS and both restore targets await testing. |
| Migration Auditor | 🟡 Audit complete | Resumable copy tool with SHA-256 verification prepared locally. Remaining files and independent copies still need verification. |
| Nextcloud & Paperless-ngx | 🟠 Recovery required | Previously available over private HTTPS. Seven containers stopped after disk removal. Restore storage and databases before starting them. |
| Document import | 🟡 Importer prepared | Check scheduled ingestion, OCR, duplicate prevention and original retention after recovery. |
| Camera archive | 🟡 Transfer tested | A test photo survived deletion on the phone. Confirm the active transfer path and restore an independent copy. |

### Windows and local AI

| Module | Development status | Source / detail |
| :--- | :--- | :--- |
| Windows Process Center | 🟡 0.4 in Git, 0.5 local | [Process Agent 0.1 and Process Center 0.4](windows/process-agent/) · task progress, SHA-256 comparison and ETA for measurable work. The 0.5 source export is pending. |
| Git self-backup | 🟡 Source checkpoint present | [Separate branch](https://github.com/Kurikatsume/mistress/tree/windows-self-backup) for selected scripts. Verify the scheduled trigger and recovery separately. |
| Local inference | 🟢 Windows baseline | [Ollama and Qwen 2.5 7B](docs/DEVELOPMENT-2026-12-28.md#local-ai-baseline-and-next-experiment) · 32.48 generated tokens/s in one run with a 4,096-token context. |
| Knowledge & Memory | 🟡 Source available | [Local search](docs/KNOWLEDGE-MEMORY.md), separate public and private stores, optional Kiwix archives, profiles and [Context Engine 0.4](windows/mistress/App/context_engine.py). |
| Actions 0.5 & Usability 0.5.1 | 🟡 Source available | [Allowlisted actions](windows/mistress/App/action_engine.py), light state checks, approved programs, speech stop and selectable Whisper models. |
| Mistress 0.6 · Ambient Intelligence | 🟡 Upgrade available | [Upgrade from 0.5.1](windows/mistress/README.txt) · opt-in “Computer”, on-demand Ollama and optional Home Assistant bridge. 115 automated tests passed. Live acceptance pending. |

### Design and media

| Module | Development status | Source / detail |
| :--- | :--- | :--- |
| Design Library 0.1 | 🟢 Source available | [Design system](design-library/README.md) · local fonts, artwork, tokens and independent adapters. |
| Home Assistant Media 0.4 | 🟡 Experimental | Eight root icons. Check rendering, navigation and compatibility after updates. |
| Pi-hole themes | 🟡 Browser preview tested | [Art, Night and Clear](design-library/README.md#pi-hole-6--test-in-the-browser) run in a scoped browser profile. The [Design Agent 0.4 source](https://github.com/Kurikatsume/mistress/tree/design/pi-hole-agent-v0.4/design-library/agent) includes a banner layout. Server configuration stays unchanged. |
| Jellyfin | 🟡 Adapter prepared | Service reported running. [Custom CSS](design-library/adapters/jellyfin/lavender-night.css) still needs a live web client test. |

## Current development priorities

1. **Prove recovery.** Check the next unattended backup and restore selected files and both databases to a separate location. Keep existing copies until the restored data can be read.
2. **Bring storage-dependent services back.** Verify the replacement SSD, mounts, power and temperature under load. Recover Nextcloud and Paperless-ngx and test one complete import.
3. **Test Mistress 0.6 on Windows.** Follow the [acceptance sequence](docs/DEVELOPMENT-2026-12-29.md#windows-acceptance) for microphone control, deterministic actions, local inference and rollback.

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
