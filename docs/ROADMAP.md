<div align="center">
<img src="../design-library/adapters/github/mistress-banner.svg" width="100%" alt="Mistress" />

# Development roadmap

*From local prototype to independent, maintainable homes.*

[Home](../README.md) · [Development checkpoint](DEVELOPMENT-2026-12-28.md) · [Architecture](ARCHITECTURE.md) · [Design library](../design-library/README.md)
</div>

Updated: **28 December 2026**. This is a living roadmap, not a release schedule. Checkboxes represent outstanding acceptance checks.

The [current checkpoint](DEVELOPMENT-2026-12-28.md) records evidence and availability separately. Recovery, reliable backups and stable storage take priority over new integrations.

## 01 · Foundations and safety — current priority

- [x] Local health monitoring, notifications and Home Assistant read-only status export reported running.
- [x] Scheduled system backups configured; SQLite snapshot tested in earlier development.
- [x] Git checkpoint and Windows process center sources stored in the repository.
- [x] Network 0.2 interactive audit completed and 30-minute timer installed.
- [ ] Verify first unattended network run, logout and reboot behavior.
- [ ] Review the router credential storage and minimize account permissions; preserve TLS pinning and fail-closed behavior.
- [ ] Complete IPv4 mapping coverage; keep IPv6, WLAN and remote-access checks explicitly marked unknown until verified.
- [x] Root backup interface hardening and SQLite snapshot checks reported in local development.
- [ ] Review root backup privilege boundaries, locks and symlinks before broader distribution.
- [ ] Perform independent restore tests and verify offline backup.
- [ ] Complete storage consolidation with space checks and content verification; no blind deletion.
- [ ] Export and review Linux module sources, installers and service definitions before committing them. Exclude runtime secrets and inventory.

### Recovery and resilience

- [x] Restore core agent state to system storage; SQLite integrity and service startup checked.
- [ ] Verify recurring timers, power monitoring and recovery after reboot.
- [ ] Validate replacement SSD, USB power and sustained temperature under load. Verify UUID-based mounts, preserve rollback copies and restore cloud/document services without overwriting existing data.
- [ ] Verify backup contents and independent restore; keep historical recovery copies until validated.
- [x] Mobile notification delivery tested individually.
- [ ] Deploy and verify lightweight security monitoring and mobile alerts. Compare resource usage, suppress duplicates and avoid redundant monitoring.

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
- [ ] Integrate the demonstrated local language model with explicit access boundaries and hardware/resource checks.
- [ ] Human approval before configuration changes, deletions, privilege escalation or external data transfers.

### Local AI and desktop autonomy

- [x] Install Ollama and test Qwen 2.5 7B locally on Windows.
- [ ] Verify customized assistant model and persistent local-only configuration.
- [ ] Test Kubuntu LTS live USB; inventory disks, verify backups and preserve Windows before partitioning.
- [ ] Compare identical Windows/Linux inference workloads, context size, GPU offload and memory use.
- [ ] Evaluate shared model storage with safe NTFS mounting, permissions and full Windows shutdown.
- [ ] Prototype a model-independent desktop bridge with read-only allowlisted tools first; require explicit approval for writes, deletions and external transfers.
- [ ] Keep local inference endpoint private; no public port exposure.

### Personal data and portability

- [ ] Restore private cloud and document archive; verify camera ingestion, originals, deduplication and deletion protection.
- [ ] Verify scheduled document import, original retention, OCR and duplicate prevention; test retrieval without the original server.
- [ ] Design encrypted portable emergency archive with documented recovery and offline access.
- [ ] Export reviewed Process Center v0.5 and Linux sources separately; never commit live state or secrets.

## 04 · Independent homes, shared knowledge — vision

- [ ] Reproducible, documented installers with safe defaults and rollback.
- [ ] Modular maintenance and update procedures.
- [ ] Test installation on a second independent system.
- [ ] Document consent-based support between households without central credentials or raw activity feeds.
- [ ] Review artwork and third-party asset redistribution rights before wider distribution.
- [ ] Explore voluntary community messaging with two test nodes and ordinary smartphone access; evaluate privacy, offline delivery and network availability.

## How we decide a module is ready

1. Its source and configuration template are versioned, without household-specific secrets.
2. Installation and rollback are documented.
3. Its privileges, data flows and failure modes are reviewed.
4. It has passed tests on the targeted environment.
5. The interface distinguishes success, partial coverage, failure and stale data.

A green installation log alone does not establish operational reliability. Planned work is not presented as implemented.

Development records: [26 December 2026](DEVELOPMENT-2026-12-26.md) · [28 December 2026](DEVELOPMENT-2026-12-28.md). The earlier checkpoint remains a historical record, translated into English.
