# Mistress Backup 0.2 (Windows)
Design: replace a failing scheduled mirror with encrypted, versioned Restic repositories.
Daily: explicitly selected active work folders on the internal backup volume.
Monthly: user-selected broader data, on an external USB disk; daily retry if due.
Known sources remain user-confirmed. Reusable public ZIMs are excluded.
Both repositories must pass a synthetic backup/restore SHA-256 test, and the real
daily backup plus repository check must succeed before the old task is disabled.
Repositories are pinned to volume GUID, random marker and Restic repository ID.
Source volumes are also pinned. No automatic snapshot expiry, pruning or formatting.
DPAPI protects the locally stored password; the user must retain an offline copy.
Task runs elevated under the same signed-in Windows user, VSS requested.
The separate Pi backup and Git-based self-backup are not modified; neither is verified here.
Rollback disables only recognized new tasks; original task and repositories remain.
Implementation delivered; Windows/Restic live acceptance outstanding.
