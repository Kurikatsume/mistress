# Windows process monitoring

| Component | Available here | Scope |
| --- | --- | --- |
| [Process Agent 0.1](Mistress-Process-Agent.ps1) | Original tray prototype | Observes process I/O. Write counters alone cannot predict remaining work. |
| [Process Center 0.4](Mistress-Process-Center-v0.4.ps1) | Windows script | Reads task files, displays progress and ETA, and includes separate verification and Git self-backup modes. |
| [Task status helper](Mistress-TaskStatus.ps1) | Adapted from the [self-backup branch](https://github.com/Kurikatsume/mistress/tree/windows-self-backup) | Reports progress from another PowerShell script without launching the monitor or registering a scheduled task. |
| Process Center 0.5 | Local development only | A task history and inventory run were reported. The reviewed source export is pending. |

## Report progress from a script

From this directory, the following example simulates two units of work. It writes one local status file and leaves the existing monitor, startup settings and scheduled tasks alone.

```powershell
. .\Mistress-TaskStatus.ps1
$job = Start-MistressTask -Name 'Sample comparison' -TotalBytes 2048
Update-MistressTask $job 1024 -FilesDone 1 -FilesTotal 2
Update-MistressTask $job 2048 -FilesDone 2 -Status Completed
```

- Report cumulative **bytes of work**. A full two-sided comparison reads twice the file size. Pass zero or omit the total for unknown work. The monitor only calculates an ETA for a fresh running task with known remaining bytes and a positive rate.
- Each task has one producer. Publish progress at least every 30 seconds during active work. The helper limits routine disk writes to once per second and publishes final states immediately.
- Use `Failed` with an error count or `Cancelled` when work stops early. A terminal state closes the task. Completion requires all known work to be finished with no outstanding errors.
- Use a generic label. The local JSON under `%LOCALAPPDATA%\Mistress\tasks` contains the label, counters, timestamps and process identity. Keep file names, user data and credentials out of it.

## Test without touching the actual queue

Run `pwsh -NoProfile -File ./Test-TaskStatus.ps1` from this directory. The test uses a temporary queue and synthetic counters. It covers progress, validation, unknown size, completion, cancellation and failure. The Windows tray, scheduled backup and actual transfers require separate tests on the target machine.
