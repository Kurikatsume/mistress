# Dot-source this helper in a task script. Compatible with Windows PowerShell 5.1.
# Adapted from windows-self-backup (1290b65) for Process Center 0.4.
function Start-MistressTask {
    param(
        [Parameter(Mandatory)][ValidateNotNullOrEmpty()][string]$Name,
        [long]$TotalBytes = 0
    )
    $ErrorActionPreference = 'Stop'
    if ($TotalBytes -lt 0) { throw 'Work size cannot be negative.' }
    if (-not $env:LOCALAPPDATA) { throw 'LOCALAPPDATA is missing.' }

    $dir = Join-Path (Join-Path $env:LOCALAPPDATA 'Mistress') 'tasks'
    [void][IO.Directory]::CreateDirectory($dir)
    $start = [datetime]::UtcNow
    $task = [pscustomobject]@{
        name = $Name
        path = Join-Path $dir ([guid]::NewGuid().ToString() + '.json')
        total = $TotalBytes
        start = $start
        creator = (Get-Process -Id $PID -ErrorAction Stop).StartTime.ToUniversalTime().ToString('o')
        samples = New-Object 'System.Collections.Generic.List[object]'
        last = [datetime]::MinValue
        done = [long]0
        errors = 0
        filesDone = 0
        filesTotal = 0
        finished = $false
    }
    $task.samples.Add(@{time=$start; done=0})
    Update-MistressTask $task 0
    return $task
}

function Update-MistressTask {
    param(
        [Parameter(Mandatory)]$Task,
        [Parameter(Mandatory)][long]$DoneBytes,
        [int]$Errors = $Task.errors,
        [ValidateSet('Running','Completed','Failed','Cancelled')][string]$Status = 'Running',
        [int]$FilesDone = $Task.filesDone,
        [int]$FilesTotal = $Task.filesTotal
    )
    $ErrorActionPreference = 'Stop'
    if ($Task.finished) { throw 'This task has already ended.' }
    if ($DoneBytes -lt $Task.done -or ($Task.total -gt 0 -and $DoneBytes -gt $Task.total)) {
        throw 'Report cumulative bytes within the specified work size.'
    }
    if ($Errors -lt 0 -or $FilesDone -lt 0 -or $FilesTotal -lt 0 -or
        ($FilesTotal -gt 0 -and $FilesDone -gt $FilesTotal)) { throw 'Invalid task counters.' }
    if ($Status -eq 'Completed' -and ($Errors -gt 0 -or $DoneBytes -lt $Task.total -or $FilesDone -lt $FilesTotal)) {
        throw 'Cannot complete unfinished work or a task with errors.'
    }

    $now = [datetime]::UtcNow
    $Task.done = $DoneBytes
    $Task.errors = $Errors
    $Task.filesDone = $FilesDone
    $Task.filesTotal = $FilesTotal
    # Limit routine writes to one per second. Always publish terminal states.
    if ($Status -eq 'Running' -and ($now - $Task.last).TotalSeconds -lt 1) { return }
    while ($Task.samples.Count -gt 1 -and ($now - $Task.samples[1].time).TotalSeconds -ge 60) {
        $Task.samples.RemoveAt(0)
    }
    $seconds = ($now - $Task.samples[0].time).TotalSeconds
    $rate = 0
    if ($seconds -gt 0) { $rate = ($DoneBytes - $Task.samples[0].done) / $seconds }
    $data = @{
        name=$Task.name; total=$Task.total; done=$DoneBytes; rate=$rate
        errors=$Errors; status=$Status; updated=$now.ToString('o')
        pid=$PID; producerStartUtc=$Task.creator; filesDone=$FilesDone; filesTotal=$FilesTotal
    }

    # The monitor polls *.json. Publish complete files only, including on the first write.
    $tmp = $Task.path + '.' + [guid]::NewGuid().ToString('N') + '.tmp'
    $backup = $tmp + '.bak'
    try {
        $json = ConvertTo-Json -InputObject $data -Compress -ErrorAction Stop
        [IO.File]::WriteAllText($tmp, $json, [Text.UTF8Encoding]::new($true))
        if ([IO.File]::Exists($Task.path)) {
            for ($attempt=1; ; $attempt++) {
                try { [IO.File]::Replace($tmp, $Task.path, $backup); break }
                catch [IO.IOException] {
                    if ($attempt -ge 5) { throw }
                    Start-Sleep -Milliseconds 80
                }
            }
        } else {
            [IO.File]::Move($tmp, $Task.path)
        }
        $Task.last = $now
        $Task.finished = $Status -ne 'Running'
        $Task.samples.Add(@{time=$now; done=$DoneBytes})
    } finally {
        foreach ($file in @($tmp, $backup)) {
            if ([IO.File]::Exists($file)) { [IO.File]::Delete($file) }
        }
    }
}
