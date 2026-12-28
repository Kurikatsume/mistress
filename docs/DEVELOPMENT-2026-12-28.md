# Mistress — Development checkpoint, 28 December 2026

[Project home](../README.md) · [Roadmap](ROADMAP.md) · [Architecture](ARCHITECTURE.md) · [Previous checkpoint](DEVELOPMENT-2026-12-26.md)

*Technology as a practice of care.*

## Assessment

Mistress has progressed from a collection of local monitoring tools toward a broader local-first environment for household infrastructure, independent data storage and desktop assistance. The immediate priority is reliable recovery and a stable storage foundation. The next development experiment is optional local AI on existing desktop hardware.

This checkpoint distinguishes the last reported running system, earlier successful tests, prepared components and proposed work. It is based on the development conversation and terminal outputs through 28 December. The Raspberry Pi and desktop have not been independently inspected during this documentation update. There is no new software release associated with this checkpoint.

## What has been achieved

| Area | Evidence | Current assessment |
|---|---|---|
| Core and monitoring | Health, memory, scheduled collectors and Home Assistant exports ran locally. SQLite integrity checks passed during recovery. The recovery script reported zero service errors. | Core recovered to SD storage. Verify recurring runs and reboot behavior. |
| Household services | Home Assistant, Pi-hole, Unbound, Matter, Jellyfin and Snowflake were observed running after the storage interruption. | Base services were available at the last reported check. |
| ServCunt OPS | Local telemetry collector and dashboard installed. The operator reported that it was working after recovery. | Preserve its existing configuration and include its file writes in future mount and rollback planning. |
| Private cloud and archive | Nextcloud and Paperless-ngx with PostgreSQL and Redis were installed on external ext4 storage. Both applications were accessed over private Tailscale HTTPS. | External HDD was removed. The seven private-cloud containers were subsequently reported stopped. Restore data and dependencies before restarting them. |
| Document ingestion | Server-side Nextcloud-to-Paperless importer prepared with original-file retention and scheduled operation. | Verify an actual upload, successful OCR, duplicate prevention and original retention after storage recovery. |
| Photo transfer | The operator confirmed a test upload and that deleting a photo on the phone did not delete the archive copy. | Verify the final active transfer path and independent archive backup. |
| Backups | Daily Windows SMB backup, encrypted SMB transport, archive checks and a hardened SQLite snapshot interface were reported. A Restic extension was prepared and referenced in later checks. | Verify the actual latest snapshots, retention, access permissions and a complete restore. The presence of a timer is insufficient evidence of a successful backup. |
| Security | Network inventory, DNS analysis and mobile notification delivery were tested in development. | A lightweight security monitor is prepared. Full deployment, alert deduplication and unattended operation still need verification. |
| Windows process monitoring | Process Center v0.5 was reported running locally, with progress and ETA work. | Repository contains the Process Agent and Process Center v0.4. Review and export later source separately. |
| Local AI | Ollama ran Qwen 2.5 7B on the Windows desktop. | Local inference demonstrated. The desktop tool bridge and Linux experiment remain planned. |
| Design | Design Library 0.1, dashboard artwork and reusable adapters are present in Git. | Retain the distinct themes and test each adapter against the actual target application before wider distribution. |

## Reliability lessons from storage recovery

An external HDD was disconnected and became unavailable to the Raspberry Pi. Earlier migration work included SQLite integrity checks, bind mounts and service prerequisites. The attempted Home Assistant/Pi-hole migration was rolled back to system storage. Mistress state was subsequently recovered from a retained SD copy after missing mounts prevented scheduled services from running. Historical recovery copies remain valuable.

The storage failure showed why operation must be verified beyond installer exit status:

- Independent core services should retain a usable failure mode when optional storage is missing.
- Storage-dependent applications must validate the expected device and filesystem before starting. Never silently create empty replacement databases on the system disk.
- Pause every writer to a data directory before moving it, including auxiliary telemetry and export processes. Check integrity and restore service state in a controlled order.
- Maintain a recoverable transaction state, including safe handling of interrupted preparation and rollback.
- Preserve the original storage and separate backups until recovery has been proved by reading restored data.

A replacement 1 TB SSD is planned for the Raspberry Pi 4. Its arrival and migration are pending. The development system reported `throttled=0x0` during recent checks. That indicates no flags at those measurement points. Sustained power and thermal stability with the replacement drive still needs testing. Minimize repetitive disk writes, duplicated measurements and high-volume logging.

## Local AI baseline and next experiment

The first Windows inference baseline used existing hardware.

| Parameter | Reported measurement |
|---|---|
| Processor | AMD Ryzen 7 3800X |
| System memory | 16 GB |
| GPU | NVIDIA GeForce RTX 2060, 6 GB VRAM |
| Runtime | Ollama |
| Model | Qwen 2.5 7B |
| Context | 4,096 tokens |
| Ollama placement | 19% CPU / 81% GPU |
| Generated output | 300 tokens |
| Total time | 9.41 seconds |
| Generation throughput | 32.48 tokens/s |

This is a single reported test. It provides a baseline for comparison, with no claim about standardized benchmark results or model quality.

The planned Kubuntu LTS experiment will begin with a live USB. Windows remains available for gaming and specialist creative software. Before installation, inventory disks, verify independent backups and account for UEFI, device encryption and Windows fast startup. Run the same prompt, model digest, quantization, context, generation settings and number of trials on both operating systems. Record cold and warm latency, generation rate, GPU placement, VRAM and RAM consumption. If useful, evaluate a shared model directory on a safely mounted data volume. Keep runtime installations separate.

A future desktop agent should offer narrowly scoped local tools with permissions enforced outside the model. Begin with read-only operations and deliberate human approval for changes or transfers. Keep credentials, private prompts and raw records local. No public inference port is required.

## Priority order

| Priority | Work | Acceptance check |
|---|---|---|
| P0 | Stable Raspberry Pi and replacement SSD, cloud/archival recovery | Expected storage verified, original data and application-consistent backups restored, no writes to an unintended SD mount point. |
| P0 | Backup and recovery | Confirm recent independent backups and test actual restoration of documents, databases and selected historical data. |
| P1 | Resource-aware monitoring | Test timers, power and thermal checks, storage health and actionable mobile alerts. Quantify overhead and suppress repetitive warnings. |
| P1 | Desktop AI and dual boot | Complete safe live-USB checks, retain Windows and compare repeatable inference results before deciding on a permanent layout. |
| P2 | Digital autonomy | Complete document import, mobile photo workflow, offline encrypted archive and recovery instructions. |
| P2 | Reusable source | Export and review Linux modules, later Windows code and installer templates. Verify tests on target hardware. |
| P3 | Community sharing | Explore voluntary local communication and support between independent households without centralized surveillance. |

## Publication boundary

GitHub is the English-language space for reusable documentation, reviewed source and synthetic configuration. Private operational planning and household-specific settings are maintained separately. Never publish credentials, keys, personal files, actual network inventories, raw runtime logs, live databases or backup archives.

The repository already includes design resources and Windows prototype source. The deployed Linux installation and newer desktop components are not fully represented in it. This is a documentation checkpoint, with no new program code or model weights included.

See the [development roadmap](ROADMAP.md) for the ongoing acceptance checks.
