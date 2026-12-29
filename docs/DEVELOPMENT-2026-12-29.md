# Development checkpoint — 29 December 2026

[Project home](../README.md) · [Roadmap](ROADMAP.md) · [Architecture](ARCHITECTURE.md)

## Latest operational checkpoint — 29 December, evening

This supersedes earlier pending-status descriptions on this page. The following distinguishes local development artifacts, reported target-system results and outstanding acceptance tests. It is not a live health dashboard.

| Area | Evidence and current status |
| --- | --- |
| Raspberry Pi backup | A manual run successfully transferred a roughly 110 MiB archive over encrypted SMB to Windows following reconnection and repair of the snapshot path for system storage. A deep read on Windows consumed the complete archive, checked six SQLite images, and matched the sidecar SHA-256. Daily schedule configured for 18:00 local time. No isolated application restore or subsequent unattended run confirmed. |
| Windows Backup Manager 0.3 | Local package with encrypted, versioned Restic repositories, daily selected-work backup and broader weekly offline backup (Sunday 18:00). The operator reported Restic 0.20.0 installed, both synthetic SHA-256 restore probes passed and the scheduler created. First daily backup was in preflight; first complete real-data snapshot and weekly job remain unconfirmed. |
| Offline backup | External drive remains BitLocker-protected, manual unlock required. Repository identity checks and periodic retry are designed to handle an absent/locked drive. No BitLocker password stored; previous backup retained. First weekly snapshot may exceed available space; do not delete the previous copy to force it. |
| Migration | Audit finished; local resolver plan covers remaining files, content verification and cases needing a second physical copy. No full rescue/independent restore confirmed. |
| Reliable Voice 0.7 | Local upgrade: German Whisper model selection, device vocabulary, authenticated HA connection and LLM-independent permitted commands. 129 automated tests recorded. Latest Windows installation manifest reported UI 0.7, not 0.8. |
| Home Assistant Native 0.8 | Local upgrade prepared, 143 automated tests recorded. Design uses HA as the source of truth for Assist-exposed devices, areas, aliases and supported actions; local Conversation agent, no Ollama fallback for device commands. No real device action or installed 0.8 manifest verified. |
| System Auditor 0.1 | Read-only cross-platform diagnostics, human-readable traffic-light report plus JSON, 33 automated fixture/unit tests recorded. Windows operator ran basic, authenticated HA read and deep archive checks. HA API and built-in conversation agent were reachable; Whisper base/medium model files present. Linux live audit, GPU/resource gaps, and full restore verification remain open. |
| Smart home reliability | Two previously controllable lamps are currently unavailable; re-pairing attempts were unsuccessful. Diagnose original integration and device protocol before further resets. No claim that all lights work. |
| PC connection lamp | Proposed freshness-based heartbeat for Home Assistant; existing status/stop helpers do not establish that the PC is online. Heartbeat helper not confirmed. Distinguish application offline, idle, active and stale; no green status from the mere presence of controls. |

### Acceptance gates

1. Confirm a completed daily Restic snapshot, real-file restore with independent credentials, and safe weekly capacity. Verify the retry when the encrypted USB disk is connected and manually unlocked. Keep historical backups; no automatic deletion/pruning.
2. Recover the two unavailable lights using their original integration; then verify the actual installed desktop version and hashes before testing native Assist with Ollama stopped. Test one harmless explicitly exposed light, confirm its resulting state and manual fallback. Prefer verified HTTPS for HA; the audit observed an explicit private HTTP exception, not encrypted token transport.
3. Deploy and test a heartbeat with age/timeout and a separate application status. Verify idle, PC shutdown, connection loss, restart and stale readings; a heartbeat is not evidence that a command succeeded.
4. Restore the Pi backup on a second device using an isolated network and distinct address/identity. Keep production DNS/DHCP, smart-home automations and backup jobs disabled on the test clone until individually validated. Check database integrity and sample documents before a cutover. No automatic production replacement.
5. Verify the next unattended Pi backup, then restore storage-dependent cloud and document services only after validating their mounts and independent backups.

The local v0.7/v0.8, auditor, migration resolver and backup manager packages are development artifacts, not published releases in this checkpoint. The latest versioned desktop implementation in this repository remains v0.6 unless a separately reviewed source export is committed. Backup Manager 0.3 had several target-machine setup corrections; the local installed script may differ from the original package. Its reported restore probes are not a full data restore. Automated counts above come from the corresponding local package reports; neither a new Windows run nor a new Pi run was performed for this documentation update.

## Three development checkpoints

| Date | What changed | What the evidence covers |
| --- | --- | --- |
| [26 December](DEVELOPMENT-2026-12-26.md) | First inventory of core services, analytics, notifications, backups, media and Windows Process Agent 0.1. | The operator reported 98,208 file contents matched by SHA-256. The comparison excluded permissions and alternate streams. Space ran out on a temporary destination. |
| [28 December](DEVELOPMENT-2026-12-28.md) | Core returned to system storage. DNS and home automation remained available. Windows inference reached 32.48 generated tokens/s in one test. | SQLite and service startup passed. The private cloud and archive lost access to external storage. The Windows benchmark covers one configuration. |
| 29 December | The Pi backup succeeded after reconnection, the migration audit finished and the Windows 0.6 upgrade entered Git. | Archive and snapshot checks were reported locally. The desktop suite ran in isolation. Independent restore and live device tests remain open. |

Version numbers for the Linux modules come from the first inventory. Later reports describe recovery and operation without establishing new installed versions. Private logs, machine identifiers, archive contents and real configuration stay outside Git.

## Homeserver and storage

**Backup.** The operator reported a successful SMB archive check and two valid Mistress SQLite snapshots after connectivity returned. The daily timer is configured. The next unattended run, actual Restic snapshots, retention and recovery from an independent copy still need evidence. [Windows Backup 0.2](BACKUP-02.md) and Git self-backup have separate schedules and recovery criteria.

**Migration.** The audit finished. A local tool was prepared to copy remaining files, resume interrupted work and compare SHA-256 hashes without deleting originals. The audit alone cannot establish that all remaining files reached independent physical media. Neither the auditor nor the copy tool has a reviewed source export here.

**Network.** The interactive 0.2 audit covered only part of the network. A development checklist marks the unattended check complete, while the repository previously recorded it as pending. The 30-minute timer was installed. Confirm a fresh successful run after logout and after a reboot before relying on it. Keep unknown coverage visible.

**Process monitoring.** Local reports show Process Center 0.5 opening, displaying task history and tracking an inventory. The [versioned center](../windows/process-agent/Mistress-Process-Center-v0.4.ps1) is 0.4. The ETA simulation and a real long-running transfer are separate checks. The [self-backup branch](https://github.com/Kurikatsume/mistress/tree/windows-self-backup) holds selected scripts through 0.4.

### Recovery sequence

1. Check the next scheduled job against a newly written archive and both snapshots. Compare timestamps and exit status. Check retention and the separate Restic repository independently.
2. Restore to an empty, isolated destination. Open a sample document, compare it with a known good copy, and run `PRAGMA integrity_check;` on each restored SQLite database. Expect `ok` and check representative records. Keep originals and rollback copies.
3. Identify the replacement SSD by UUID and filesystem. Check free space, power and temperature under load. Pause all writers, including ServCunt OPS, before moving data. Confirm a missing mount prevents dependent services from writing to the system disk.
4. Restore the databases and data for Nextcloud and Paperless-ngx before starting dependent containers. Open an existing document over private HTTPS, ingest one test file twice, check OCR and duplicate handling, and retrieve the original.
5. Verify the camera import destination and restore an independent copy of a sample photo. An earlier phone deletion left the archive copy intact. This is only one part of the recovery test.

## Mistress 0.6 — Ambient Intelligence (versioned baseline)

The [Windows package](../windows/mistress/README.txt) upgrades an existing Unified 0.5.1 installation. It includes a hash-checked installer, verification and rollback. Models, private databases and device settings stay local.

| Stage | Available in the source snapshot |
| --- | --- |
| Voice and routing | [Local intent routing](../windows/mistress/App/router.py) and a separate, manually approved external request path. |
| Knowledge & Memory 0.1 | [Explicit memories and vocabulary](KNOWLEDGE-MEMORY.md), separate public and private SQLite search, sources and optional local Kiwix. |
| Profiles, archives and large documents | [Per-profile sources](../windows/mistress/App/profiles.py), [archive management](../windows/mistress/App/archives_v02.py) and [large-document processing](../windows/mistress/App/large_docs.py). |
| Context Engine 0.4 | [Selected personal context](../windows/mistress/App/context_engine.py) with lexical retrieval and optional local embeddings. |
| Action Engine 0.5 | [Deterministic actions](../windows/mistress/App/action_engine.py) for approved lights, programs and read-only PC information. Model output cannot issue shell commands. |
| Usability 0.5.1 | [Simplified controls](../windows/mistress/App/ux.py), speech stop, Whisper Small or Medium and separate model storage. |
| Ambient Intelligence 0.6 | [Opt-in Vosk listener](../windows/mistress/App/wake.py), [local routing](../windows/mistress/App/ambient.py), on-demand Ollama and [optional HA bridge](../windows/mistress/App/ha_bridge.py). |

## Verification

The [Knowledge & Memory checkpoint](KNOWLEDGE-MEMORY.md#validation) recorded 48 tests. The 0.5.1 development report recorded 105. The [0.6 report](../windows/mistress/TESTERGEBNIS.txt) records **115 passing tests**. Each count covers its own version. The 0.6 suite, Python compilation and the eight payload hashes were also checked in the development workspace.

To repeat the isolated suite from a Linux checkout with Python and Tk available, run the following from the repository root.

```sh
cd windows/mistress
PYTHONPATH=App:. python3 -m unittest discover -s tests -q
```

## Windows acceptance (0.6 baseline; repeat on the current installation)

- [ ] Close Mistress, confirm the 0.5.1 baseline, follow [the upgrade instructions](../windows/mistress/README.txt) and run `VERIFY.cmd`. Approve the optional Vosk download separately.
- [ ] Check that the microphone starts off. Enable it explicitly, ask “Computer, wie spät ist es?” without starting Qwen, then test mute, tray controls, unplugging and restart. Record false triggers. The wake word cannot authenticate a speaker.
- [ ] Allow one test light. Check on, off, brightness and the resulting state. An ambiguous request must leave the device unchanged. Confirm manual control with the desktop off.
- [ ] Test one approved program and one unapproved request. Test an explicit reasoning request with Whisper and Qwen. Personal voice queries require separate session approval.
- [ ] Measure cold start, response time, idle CPU and RAM, and model unloading after about two minutes. Verify real Kiwix retrieval if enabled.
- [ ] Try the optional [Home Assistant card](../windows/mistress/HA-DASHBOARD.yaml). Only generic status and speech stop are exchanged. Stop interrupts speech while computation continues. The last status can be stale if the PC disconnects.
- [ ] Rehearse rollback on a test installation. Verify the prior code and continued availability of private data and models.
