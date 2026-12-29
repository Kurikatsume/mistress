# Development checkpoint — 29 December 2026

[Project home](../README.md) · [Roadmap](ROADMAP.md) · [Architecture](ARCHITECTURE.md)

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

## Mistress 0.6 — Ambient Intelligence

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

## Windows acceptance

- [ ] Close Mistress, confirm the 0.5.1 baseline, follow [the upgrade instructions](../windows/mistress/README.txt) and run `VERIFY.cmd`. Approve the optional Vosk download separately.
- [ ] Check that the microphone starts off. Enable it explicitly, ask “Computer, wie spät ist es?” without starting Qwen, then test mute, tray controls, unplugging and restart. Record false triggers. The wake word cannot authenticate a speaker.
- [ ] Allow one test light. Check on, off, brightness and the resulting state. An ambiguous request must leave the device unchanged. Confirm manual control with the desktop off.
- [ ] Test one approved program and one unapproved request. Test an explicit reasoning request with Whisper and Qwen. Personal voice queries require separate session approval.
- [ ] Measure cold start, response time, idle CPU and RAM, and model unloading after about two minutes. Verify real Kiwix retrieval if enabled.
- [ ] Try the optional [Home Assistant card](../windows/mistress/HA-DASHBOARD.yaml). Only generic status and speech stop are exchanged. Stop interrupts speech while computation continues. The last status can be stale if the PC disconnects.
- [ ] Rehearse rollback on a test installation. Verify the prior code and continued availability of private data and models.
