<div align="center">
<img src="../design-library/adapters/github/mistress-banner.svg" width="100%" alt="Mistress" />

# Development roadmap

*From local prototype to independent, maintainable homes.*

[Home](../README.md) · [Architecture](ARCHITECTURE.md) · [Design library](../design-library/README.md)
</div>

Updated: **26 December 2026**. This is a living roadmap, not a release schedule. Checkboxes represent outstanding acceptance checks.

## 01 · Foundations and safety — current priority

- [x] Local health monitoring, notifications and Home Assistant read-only status export reported running.
- [x] Scheduled system backups configured; SQLite snapshot tested in earlier development.
- [x] Git checkpoint and Windows process center sources stored in the repository.
- [x] Network 0.2 interactive audit completed and 30-minute timer installed.
- [ ] Verify first unattended network run, logout and reboot behavior.
- [ ] Review the router credential storage and minimize account permissions; preserve TLS pinning and fail-closed behavior.
- [ ] Complete IPv4 mapping coverage; keep IPv6, WLAN and remote-access checks explicitly marked unknown until verified.
- [ ] Review root backup privilege boundaries, locks and symlinks before broader distribution.
- [ ] Perform independent restore tests and verify offline backup.
- [ ] Complete storage consolidation with space checks and content verification; no blind deletion.
- [ ] Export and review Linux module sources, installers and service definitions before committing them. Exclude runtime secrets and inventory.

## 02 · One coherent control center — in progress

- [x] Local dashboard and mobile Home Assistant access established.
- [x] Local communication center and message export configured.
- [x] Windows process integration test reported successful; progress protocol exists.
- [x] Pi-hole scoped browser theme preview tested.
- [ ] Connect sanitized, freshness-checked network summaries to the dashboard.
- [ ] Notify on meaningful changes, with duplicate suppression; no surveillance of household members.
- [ ] Connect file operations and backup progress to the process center; only calculate ETA where measurable work is known.
- [ ] Verify media icon rendering and update compatibility.
- [ ] Test Jellyfin adapter on the actual client version.
- [ ] Add consistent health/error state labels across interfaces; test on desktop and mobile.

## 03 · Personal digital infrastructure — planned

- [ ] Local document and media organization with individual permissions.
- [ ] Versioned and independently restorable personal data storage.
- [ ] Accessible interfaces, user-selected themes and reduced-motion options.
- [ ] Optional local language model with explicit access boundaries and hardware/resource checks.
- [ ] Human approval before configuration changes, deletions, privilege escalation or external data transfers.

## 04 · Independent homes, shared knowledge — vision

- [ ] Reproducible, documented installers with safe defaults and rollback.
- [ ] Modular maintenance and update procedures.
- [ ] Test installation on a second independent system.
- [ ] Document consent-based support between households without central credentials or raw activity feeds.
- [ ] Review artwork and third-party asset redistribution rights before any public release.

## How we decide a module is ready

1. Its source and configuration template are versioned, without household-specific secrets.
2. Installation and rollback are documented.
3. Its privileges, data flows and failure modes are reviewed.
4. It has passed tests on the targeted environment.
5. The interface distinguishes success, partial coverage, failure and stale data.

A green installation log alone does not establish operational reliability. Planned work is not presented as implemented.

For the earlier checkpoint, see [Entwicklungsstand 26.12.2026](Entwicklungsstand-2026-12-26.md). That dated document remains a historical record.
