# Mistress — Development checkpoint, 26 December 2026

Local first · Queer · Autonomous

This is the historical checkpoint of 26 December 2026, translated from the original German on 28 December. For the subsequent assessment, see the [28 December checkpoint](DEVELOPMENT-2026-12-28.md).

## Purpose and status

Local, modular infrastructure for DNS, smart homes, backups and, eventually, local AI. This inventory documents reported development progress. It does not constitute a complete source snapshot or a fresh inspection of the running systems.

| Module | Version | Evidence and limitations |
|---|---|---|
| Core | 1.4.1 | Health, memory and notifications. CLI version display still needs verification. |
| Analytics | 1.4.0 | Descriptive 24-hour statistics. No forecasting. |
| HA Export | 1.3.2 | Read-only JSON with freshness checks. |
| Backup | 1.3.3 | SQLite snapshot tested. Full restoration remains open. |
| Communication Center | 1.4.1 | Home Assistant view and message export configured. |
| Design Library | 0.1 | Present in the repository. Some live adapter checks remain open. |
| Media | 0.4 | Installer reported success. Rendering still needs verification. |
| Windows Process Agent | 0.1 | Running according to the operator. Windows testing was not independently performed. |

## Architecture and operation at this checkpoint

- Raspberry Pi with Debian, Docker Compose, Pi-hole, Unbound, Home Assistant, Matter and Jellyfin. Snowflake runs separately.
- Local recursive DNS with dual-stack support. Firewall rules are held in a separate nftables table. Reloading does not flush the global ruleset.
- The agent uses a dedicated unprivileged account and root-owned program files. A separate privileged collector provides limited Docker status information. The agent has no Docker socket access.
- Health and export data are held in RAM under `/run/mistress-ram` and `/run/mistress-export`. Persistent SQLite data are stored under `/var/lib/mistress-agent`. Home Assistant reads the export through a read-only mount. Systemd timers schedule health checks, watchdog checks and exports.
- The Home Assistant recorder excludes agent sensors. Longer intervals, a RAM journal and bounded logs reduce writes to the SD card.
- Backups are sent to a Windows SMB share using a separate account, encrypted transport and restricted firewall access. The archives themselves contain sensitive data and are not automatically encrypted. Restoration tests and an independent offline backup remain necessary.

## Security priorities as of 26 December

1. The root backup process must avoid opening agent-controlled lock files or following agent-controlled symbolic links with elevated privileges. Create snapshots as the agent account in an isolated directory and archive without dereferencing links. Correct the existing implementation before further distribution.
2. Test restoration, recreation of RAM directories after reboot and external firewall exposure.
3. Require explicit consent for automated repairs, external AI calls and any household-wide monitoring.
4. Keep real configuration, databases, keys, tokens, device identifiers, private files and backup archives out of Git. Publish reviewed source and synthetic templates only.

## Design

Lavender Art, Lavender Night and Lavender Clear share design tokens, local assets and Lucide icons. Home Assistant Media 0.4 is intended to replace the eight root tiles while preserving navigation and subfolders. Visual checks and checks for flicker from the original icons remain open. Test the Pi-hole and Jellyfin adapters before live deployment.

## Windows Process Agent 0.1

Source: [Mistress-Process-Agent.ps1](../windows/process-agent/Mistress-Process-Agent.ps1).

Windows PowerShell 5.1 and WinForms, per-user autostart, system tray, mutex, and CIM polling for Robocopy every five seconds. The interface displays elapsed time and process write I/O and warns when fixed drives have less than 10 GiB available. Write I/O cannot directly establish the amount of user data copied. Reliable remaining-time estimation, suppression of other console output and automated copy control are outside this version's scope. Install with `-Install`, remove autostart with `-Uninstall`, and exit the agent through the tray.

## Data migration — operational plan

- The live data set remains authoritative. Preserve intentional deletions until their disposition has been reviewed.
- OneDrive and KuriDrive: 98,208 files were verified by content using SHA-256, including follow-up checks for long paths. ACLs and alternate data streams were not checked.
- The temporary destination ran out of space. Extra copies may be incomplete. Moving approximately 172 GiB to another drive was planned or underway at this checkpoint, with completion unconfirmed. Verify before deleting anything.
- Before a transfer, check the source scope, destination capacity and free-space reserve. Verify content afterward. Preserve historical versions separately before updating the live backup. External backup still needs checking.
- Any synchronization that propagates deletions requires a reviewed deletion list and independent backup.

## Next steps recorded at this checkpoint

- P0: recover free space, investigate copy errors and correct backup security.
- P1: extend the Process Agent with explicit job manifests (total bytes, processed bytes and errors), smoothed ETA and a compact Robocopy wrapper. Report unknown progress honestly. Connect SHA-256 checks and backup operations through the same progress protocol.
- P1: inspect Media 0.4 visually and version reviewed installer and agent sources.
- P2: check for updates, require consent for repairs and develop reproducible installation and rollback for independent households.
- P3: explore optional local AI with separate permissions and opt-in external APIs.

## Repository coverage

The checkpoint includes documentation and the available Windows agent source. The deployed Linux modules, media installers and service definitions still require export and review. Git is one component of the recovery strategy and does not provide a complete system or personal-data backup.
