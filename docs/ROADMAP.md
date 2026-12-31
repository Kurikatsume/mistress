<div align="center">
<img src="../design-library/adapters/github/mistress-banner.svg" width="100%" alt="Mistress" />

# Development roadmap

*From local prototype to independent, maintainable homes.*

[Home](../README.md) · [Development checkpoint](DEVELOPMENT-2026-12-29.md) · [Architecture](ARCHITECTURE.md) · [Design library](../design-library/README.md)
</div>

**29 December 2026** · Checked items describe completed steps at the stated level of evidence. Open items still require work or verification.

The [current checkpoint](DEVELOPMENT-2026-12-29.md) records evidence and availability separately. Recovery, reliable backups and stable storage take priority over new integrations.

## 01 · Foundations and safety — current priority

- [x] Local health monitoring, notifications and Home Assistant read-only status export reported running.
- [x] Scheduled system backups configured; SQLite snapshot tested in earlier development.
- [x] Git checkpoint and Windows process center sources stored in the repository.
- [x] Network 0.2 interactive audit completed and 30-minute timer installed.
- [ ] Confirm a successful unattended run after storage recovery, including logout and reboot. [Evidence and limitations](DEVELOPMENT-2026-12-29.md#homeserver-and-storage).
- [ ] Review the router credential storage and minimize account permissions; preserve TLS pinning and fail-closed behavior.
- [ ] Complete IPv4 mapping coverage; keep IPv6, WLAN and remote-access checks explicitly marked unknown until verified.
- [x] Root backup interface hardening and SQLite snapshot checks reported in local development.
- [ ] Review root backup privilege boundaries, locks and symlinks before broader distribution.
- [x] Pi backup after reconnection reported successful, including archive verification and both SQLite snapshots.
- [ ] Check the next unattended Pi backup, retention, Restic coverage and an independent restore of both databases and sample files.
- [x] [Windows Backup 0.2](BACKUP-02.md) installer prepared separately for daily and monthly Restic repositories.
- [ ] Test VSS, scheduling and a restore from each Windows target before retiring the old task. Verify an offline copy.
- [x] Migration audit completed and a resumable copy tool with SHA-256 checks prepared locally.
- [ ] Complete storage consolidation with space checks and content verification; no blind deletion.
- [ ] Export and review Linux module sources, installers and service definitions before committing them. Exclude runtime secrets and inventory.

### Recovery and resilience

- [x] Restore core agent state to system storage; SQLite integrity and service startup checked.
- [ ] Verify recurring timers, power monitoring and recovery after reboot.
- [ ] Validate replacement SSD, USB power and sustained temperature under load. Verify UUID-based mounts, preserve rollback copies and restore cloud/document services without overwriting existing data.
- [ ] Follow the [recovery sequence](DEVELOPMENT-2026-12-29.md#recovery-sequence). Retain previous copies until recovery is proven.
- [x] Mobile notification delivery tested individually.
- [ ] Deploy and verify lightweight security monitoring and mobile alerts. Compare resource usage, suppress duplicates and avoid redundant monitoring.

## 02 · One coherent control center — in progress

- [x] Local dashboard and mobile Home Assistant access established.
- [x] Local communication center and message export configured.
- [x] Windows process integration and ETA simulation reported successful. Process Center 0.4 is versioned and 0.5 was observed locally.
- [x] Pi-hole scoped browser theme preview tested.
- [ ] Connect sanitized, freshness-checked network summaries to the dashboard.
- [ ] Notify on meaningful changes, with duplicate suppression; no surveillance of household members.
- [ ] Connect file operations and backup progress to the process center; only calculate ETA where measurable work is known.
- [ ] Verify media icon rendering and update compatibility.
- [ ] Test Jellyfin adapter on the actual client version.
- [ ] Add consistent health/error state labels across interfaces; test on desktop and mobile.

### ServCunt · Smart Home Maintenance — planned and prototyped

- [x] Add a read-only [inventory prototype](../components/servcunt/smart-home-maintenance/) with synthetic tests. Distinguish disabled, unavailable, not observed and available (including off).
- [ ] Connect one-click inventory to ServCunt's existing local maintenance workflow; live states, configuration-entry health and validated network/IP mapping.
- [ ] Review duplicate and orphan hints, integration overlaps and rediscovery; offer explicit ignore choices for confirmed redundant discoveries.
- [ ] Test dependency checks across scenes, scripts, automations, dashboards and external clients. Verify backup and restore, preview exact targets, require per-target approval and recheck before supported API removal.
- [ ] Perform live acceptance on the target Home Assistant instance; preserve working lighting, Zigbee and native controls. Add optional read-only scheduled health checks only after validation.

## 03 · Personal digital infrastructure — in progress

- [ ] Local document and media organization with individual permissions.
- [ ] Versioned and independently restorable personal data storage.
- [ ] Accessible interfaces, user-selected themes and reduced-motion options.
- [x] On-demand local inference, explicit permissions and separate personal voice consent implemented in the desktop source.
- [ ] Human approval before configuration changes, deletions, privilege escalation or external data transfers.

### Local AI and desktop autonomy

- [x] Install Ollama and test Qwen 2.5 7B locally on Windows.
- [ ] Verify customized assistant model and persistent local-only configuration.
- [ ] Test Kubuntu LTS live USB; inventory disks, verify backups and preserve Windows before partitioning.
- [ ] Compare identical Windows/Linux inference workloads, context size, GPU offload and memory use.
- [ ] Evaluate shared model storage with safe NTFS mounting, permissions and full Windows shutdown.
- [x] Version the [0.6 upgrade](../windows/mistress/README.txt) with knowledge profiles, personal context, allowlisted actions, opt-in voice and the optional Home Assistant bridge.
- [x] Confirm 115 isolated tests and the eight 0.6 payload hashes.
- [ ] Complete [Windows acceptance](DEVELOPMENT-2026-12-29.md#windows-acceptance) on an existing 0.5.1 installation, including false activations, microphone off, speech stop, permissions, model unloading and rollback.
- [ ] Verify private and public retrieval with real local archives. Confirm private data remains local and external requests require deliberate approval.
- [ ] Keep local inference endpoint private; no public port exposure.

### Mistress Voice · Optional local prompt optimization — planned

A small, switchable preparation step for people who prefer to dictate or write an unstructured request before using a more capable external model. Reuse the existing on-demand local LLM; this is a local preprocessing feature, not a new foundation model or a requirement for ordinary voice commands.

- [ ] Add an opt-in prompt optimizer (default off) for speech transcripts and typed requests, with a direct bypass and a locally editable preview of the original and revised prompt.
- [ ] Preserve the user's intent, language and constraints. Structure the goal, context, requirements and desired output; mark missing information with short placeholders and ask up to three clarification questions only when needed. Never invent facts or silently add personal memory.
- [ ] Offer local use or an explicit, per-request handoff of the reviewed text to a user-selected external model. Start with copy/paste into an existing subscription interface; API integration is optional and must be separately authorized and cost-aware. A consumer subscription does not necessarily include API access.
- [ ] Keep optimization local until the user deliberately approves a transfer; allow redaction, cancellation and editing. Do not send private archives, credentials or background context automatically. The optimizer must not execute commands, call tools or modify Home Assistant.
- [ ] Test intent preservation, ambiguous inputs, privacy, failure/timeout fallback and responsiveness on available hardware. Record local latency and whether the rewritten requests reduce unnecessary follow-up work. Keep ordinary home controls independent of this feature.

### Personal data and portability

- [x] Camera upload tested. Deleting a test photo on the phone left the archived copy intact.
- [ ] Confirm the active camera transfer path and independently restore an original.
- [x] Server-side document importer prepared with original retention.
- [ ] Restore the private cloud and archive on verified storage and check private HTTPS access.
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

[26 December · First inventory](DEVELOPMENT-2026-12-26.md) · [28 December · Recovery](DEVELOPMENT-2026-12-28.md) · [29 December · Current checkpoint](DEVELOPMENT-2026-12-29.md)
