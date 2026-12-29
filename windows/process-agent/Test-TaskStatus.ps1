# Synthetic test. Keep test messages outside the user's real task directory.
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'Mistress-TaskStatus.ps1')
function Read-TaskStatus($Task) {
    Get-Content -LiteralPath $Task.path -Raw | ConvertFrom-Json
}
function Assert-Rejected([scriptblock]$Operation) {
    try { & $Operation } catch { return }
    throw "Invalid operation accepted: $Operation"
}

$previous = $env:LOCALAPPDATA
$root = Join-Path ([IO.Path]::GetTempPath()) ('mistress-test-' + [guid]::NewGuid())
[void][IO.Directory]::CreateDirectory($root)
try {
    $env:LOCALAPPDATA = $root
    $job = Start-MistressTask 'Sample comparison' 100
    $first = Read-TaskStatus $job
    if ($first.status -ne 'Running' -or $first.total -ne 100 -or $first.done -ne 0 -or
        $first.pid -ne $PID -or -not $first.producerStartUtc -or -not $first.updated) { throw 'Invalid initial status' }
    Assert-Rejected { Update-MistressTask $job 101 }
    Assert-Rejected { Update-MistressTask $job 10 0 Completed }
    Assert-Rejected { Update-MistressTask $job 100 1 Completed }
    Assert-Rejected { Update-MistressTask $job 100 0 Completed 1 2 }

    # Simulate one reporting interval without sleeping.
    $job.last = $job.last.AddSeconds(-2)
    $job.samples[0].time = $job.samples[0].time.AddSeconds(-2)
    Update-MistressTask $job 30 0 Running 1 2
    $partial = Read-TaskStatus $job
    if ($partial.done -ne 30 -or $partial.rate -le 0 -or $partial.filesDone -ne 1 -or
        $partial.filesTotal -ne 2) { throw 'Invalid measurable progress' }
    Assert-Rejected { Update-MistressTask $job 29 }
    Update-MistressTask $job 100 0 Completed 2 2
    if ((Read-TaskStatus $job).status -ne 'Completed') { throw 'Missing completion' }
    Assert-Rejected { Update-MistressTask $job 100 }

    $unknown = Start-MistressTask 'Unknown size'
    Update-MistressTask $unknown 8 0 Cancelled
    $stopped = Read-TaskStatus $unknown
    if ($stopped.total -ne 0 -or $stopped.status -ne 'Cancelled') { throw 'Invalid cancellation' }
    $failed = Start-MistressTask 'Failure sample' 10
    Update-MistressTask $failed 4 1
    Assert-Rejected { Update-MistressTask $failed 10 -Status Completed }
    Update-MistressTask $failed 4 -Status Failed
    $result = Read-TaskStatus $failed
    if ($result.errors -ne 1 -or $result.status -ne 'Failed') { throw 'Missing failure' }
    $files = @(Get-ChildItem -LiteralPath (Split-Path $job.path) -File)
    if ($files.Count -ne 3 -or ($files | Where-Object Extension -ne '.json')) { throw 'Unexpected output files' }
    Write-Output 'Task status tests passed.'
} finally {
    $env:LOCALAPPDATA = $previous
    [IO.Directory]::Delete($root, $true)
}
