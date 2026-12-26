# Dot-source this helper in a task script. Units: bytes of work, including all reads.
function Start-MistressTask([string]$Name,[long]$TotalBytes) {
 $dir=Join-Path $env:LOCALAPPDATA 'Mistress\tasks'; [void](New-Item -ItemType Directory -Force -Path $dir)
 $task=[pscustomobject]@{name=$Name;path=(Join-Path $dir ([guid]::NewGuid().ToString()+'.json'));total=$TotalBytes;start=[datetime]::UtcNow;samples=(New-Object 'System.Collections.Generic.List[object]');last=[datetime]::MinValue}; $task.samples.Add(@{time=$task.start;done=0}); Update-MistressTask $task 0; return $task
}
function Update-MistressTask($Task,[long]$DoneBytes,[int]$Errors=0,[ValidateSet('Running','Completed','Failed','Cancelled')][string]$Status='Running') {
 $now=[datetime]::UtcNow; if($Status -eq 'Running' -and ($now-$Task.last).TotalSeconds -lt 1){return}; $Task.last=$now; $Task.samples.Add(@{time=$now;done=$DoneBytes}); while($Task.samples.Count -gt 2 -and ($now-$Task.samples[1].time).TotalSeconds -ge 60){$Task.samples.RemoveAt(0)}; $seconds=($now-$Task.samples[0].time).TotalSeconds; $rate=0; if($seconds -gt 0){$rate=[math]::Max(0,($DoneBytes-$Task.samples[0].done)/$seconds)}; $data=@{name=$Task.name;total=$Task.total;done=$DoneBytes;rate=$rate;errors=$Errors;status=$Status;updated=$now.ToString('o');pid=$PID}; $tmp=$Task.path+'.tmp'; [IO.File]::WriteAllText($tmp,($data|ConvertTo-Json -Compress)); if([IO.File]::Exists($Task.path)){[IO.File]::Replace($tmp,$Task.path,($Task.path+".bak")); [IO.File]::Delete($Task.path+".bak")}else{[IO.File]::Move($tmp,$Task.path)}
}

