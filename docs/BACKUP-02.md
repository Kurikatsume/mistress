# Mistress Backup 0.2 for Windows

**29 December 2026** · The installer was prepared separately. This repository contains the design. Installation, scheduling, VSS and live Restic restoration on Windows still require acceptance.

| Backup | Scope | Target and cadence |
| --- | --- | --- |
| Daily | Explicitly selected active work folders | Internal backup volume, every day |
| Monthly | Broader, user-selected data | External USB disk, with daily retry while due |

Both destinations use encrypted, versioned Restic repositories. Reusable public ZIM archives are excluded. The [Pi backup](DEVELOPMENT-2026-12-29.md#homeserver-and-storage) and [Git self-backup](https://github.com/Kurikatsume/mistress/tree/windows-self-backup) run separately. A success in one job says nothing about either of the others.

## Acceptance before switching tasks

1. Confirm the selected source folders and source volume identities. Check available space for retained versions. Verify each destination by volume GUID, random marker and Restic repository ID.
2. Keep the repository password offline as well as in local DPAPI-protected storage. Confirm that recovery is possible independently of the signed-in user.
3. Back up synthetic files to **each** target, restore them into separate empty directories and compare SHA-256 hashes.
4. Run the first real daily job and repository check successfully before disabling the previous mirror task. Check the scheduled job under the same signed-in Windows account with elevated privileges and verify whether VSS actually ran.
5. Run the first external backup, restore representative files from both destinations and open them. Verify the monthly retry after a missed run. Disconnect the external copy when finished.

Rollback disables only recognized new tasks. Preserve the previous task, source files, snapshots and both repositories. The design includes no formatting, automatic snapshot expiry or pruning.
