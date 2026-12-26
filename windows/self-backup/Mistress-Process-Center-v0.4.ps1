# Mistress Process Center v0.4 | Designed & built by Kuri
# Windows PowerShell 5.1 / PowerShell 7. No administrator rights needed.
[CmdletBinding()]
param(
    [ValidateSet('Install','Monitor','Backup','Verify','Test')][string]$Mode='Monitor',
    [string]$Source='',
    [string]$Target='',
    [string]$Folders='Meins,Musik,Private Dokumente,Unterricht,HUGP 2016-11'
)
$ErrorActionPreference='Stop'
$root=Join-Path $env:LOCALAPPDATA 'Mistress'
$taskDir=Join-Path $root 'tasks'
$installed=Join-Path $root 'Mistress-Process-Center-v0.4.ps1'
$backupStatus=Join-Path $root 'self-backup-status.json'
$exe=Join-Path $env:SystemRoot 'System32\WindowsPowerShell\v1.0\powershell.exe'
[void](New-Item -ItemType Directory -Force -Path $root,$taskDir)

function Write-AtomicJson($Path,$Data) {
    $tmp=$Path+'.'+[guid]::NewGuid().ToString('N')+'.tmp'
    $bak=$tmp+'.bak'
    try {
        [IO.File]::WriteAllText($tmp,($Data|ConvertTo-Json -Depth 6 -Compress), (New-Object Text.UTF8Encoding($false)))
        for($i=0;$i -lt 5;$i++){
            try {
                if([IO.File]::Exists($Path)){[IO.File]::Replace($tmp,$Path,$bak)}
                else{[IO.File]::Move($tmp,$Path)}
                return
            } catch { if($i -eq 4){throw}; Start-Sleep -Milliseconds 80 }
        }
    } finally { foreach($p in @($tmp,$bak)){if([IO.File]::Exists($p)){[IO.File]::Delete($p)}} }
}
function Start-Task([string]$Name,[long]$Total=0) {
    $creator=(Get-Process -Id $PID).StartTime.ToUniversalTime().ToString('o')
    $t=[pscustomobject]@{name=$Name;path=(Join-Path $taskDir ([guid]::NewGuid().ToString()+'.json'));total=$Total;start=[datetime]::UtcNow;last=[datetime]::MinValue;samples=(New-Object 'System.Collections.Generic.List[object]');creator=$creator}
    $t.samples.Add(@{time=$t.start;done=[long]0})
    Update-Task $t 0 0 'Preparing' 0 0
    return $t
}
function Update-Task($Task,[long]$Done,[int]$Errors=0,[string]$Status='Running',[int]$FilesDone=0,[int]$FilesTotal=0) {
    $now=[datetime]::UtcNow
    if($Status -in @('Running','Preparing') -and ($now-$Task.last).TotalSeconds -lt 1){return}
    $Task.last=$now
    $Task.samples.Add(@{time=$now;done=$Done})
    while($Task.samples.Count -gt 2 -and ($now-$Task.samples[1].time).TotalSeconds -ge 60){$Task.samples.RemoveAt(0)}
    $s=($now-$Task.samples[0].time).TotalSeconds
    $rate=0
    if($s -gt 0){$rate=[math]::Max(0,($Done-$Task.samples[0].done)/$s)}
    Write-AtomicJson $Task.path @{name=$Task.name;total=$Task.total;done=$Done;rate=$rate;errors=$Errors;status=$Status;updated=$now.ToString('o');pid=$PID;producerStartUtc=$Task.creator;filesDone=$FilesDone;filesTotal=$FilesTotal}
}
function Get-SelfFiles {
    # Only these explicit source files. Never settings, logs, history, databases or credentials.
    $names=@('Mistress-Process-Center-v0.4.ps1','Mistress-Process-Center-v0.3.ps1','Mistress-Process-Agent-v0.2.ps1','Mistress-TaskStatus.ps1','ProcessAgent\Mistress-Process-Agent.ps1','Mistress-Process-Agent.ps1')
    foreach($n in $names){
        $path=Join-Path $root $n
        if(Test-Path -LiteralPath $path -PathType Leaf){
            $item=Get-Item -LiteralPath $path
            if(($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -or $item.Length -gt 1MB){throw "Unexpected source file: $n"}
            $parent=$item.Directory
            while($parent -and $parent.FullName -ne $root){
                if($parent.Attributes -band [IO.FileAttributes]::ReparsePoint){throw "Linked source directory: $n"}
                $parent=$parent.Parent
            }
            if(-not $parent){throw "Source outside program directory: $n"}
            if($parent.Attributes -band [IO.FileAttributes]::ReparsePoint){throw 'Linked Mistress directory.'}
            [pscustomobject]@{Name=$n.Replace('\','/');Path=$path}
        }
    }
}
function Find-Git {
    $cmd=Get-Command git.exe -CommandType Application -ErrorAction SilentlyContinue
    if($cmd){return $cmd.Source}
    foreach($p in @("$env:ProgramFiles\Git\cmd\git.exe","$env:LOCALAPPDATA\Programs\Git\cmd\git.exe")){
        if(Test-Path -LiteralPath $p -PathType Leaf){return $p}
    }
    throw 'Git for Windows not found.'
}
function Invoke-Git([string[]]$Arguments,[int[]]$Allowed=@(0)) {
    $ErrorActionPreference='Continue'
    $result=@(& $script:gitExe @Arguments 2>&1)
    $code=$LASTEXITCODE
    if($code -notin $Allowed){throw "Git operation failed (exit $code). Check GitHub access/network."}
    return [pscustomobject]@{Code=$code;Text=(($result|ForEach-Object {$_.ToString()}) -join "`n").Trim()}
}
function Test-SourceForSecrets([byte[]]$Bytes,[string]$Name) {
    $code=[Text.Encoding]::UTF8.GetString($Bytes)
    if($code.Contains([char]0)){throw "Binary or UTF-16 source refused: $Name"}
    # Construct markers in parts so the scanner does not match its own source.
    $markers=@(
        ('-----BEGIN '+ '(?:RSA |EC |OPENSSH |DSA |ENCRYPTED )?'+'PRIVATE KEY-----'),
        ('gh[pousr]'+'_[A-Za-z0-9]{20,}'),
        ('github_'+'pat_[A-Za-z0-9_]{20,}'),
        ('AK'+'IA[A-Z0-9]{16}'),
        ('sk'+'-[A-Za-z0-9_-]{20,}'),
        ('https?://[^/\s:@]+:[^/\s@]+@'),
        ('(?im)^\s*\$?(?:[\w-]*(?:password|passwd|secret|apikey|access_token|private_key)[\w-]*)\s*[:=]\s*['+ [char]34 + [char]39 +'][^' + [char]34 + [char]39 + '\r\n]{8,}['+[char]34+[char]39+']')
    )
    foreach($pattern in $markers){if($code -match $pattern){throw "Potential secret in $Name. Backup stopped; review source locally."}}
}
function Invoke-Backup {
    $lock=$null; $work=$null; $task=$null; $done=[long]0
    $repo='https://github.com/Kurikatsume/mistress.git'
    $branch='refs/heads/windows-self-backup'
    $oldPrompt=$env:GIT_TERMINAL_PROMPT; $oldInteractive=$env:GCM_INTERACTIVE
    try {
        try {$lock=[IO.File]::Open((Join-Path $root 'self-backup.lock'),'OpenOrCreate','ReadWrite','None')} catch [IO.IOException]{return}
        $script:gitExe=Find-Git
        $env:GIT_TERMINAL_PROMPT='0'; $env:GCM_INTERACTIVE='Never'
        $files=@(Get-SelfFiles)
        if(-not ($files.Name -contains 'Mistress-Process-Center-v0.4.ps1')){throw 'Installed program missing.'}
        $task=Start-Task 'Mistress GitHub backup' 0
        # A fresh isolated repository; no existing working copy, hooks, checkout or force-push.
        $work=Join-Path $root ('git-backup-work-'+[guid]::NewGuid().ToString('N'))
        [void](New-Item -ItemType Directory -Path $work)
        $hooks=Join-Path $work 'empty-hooks'; [void](New-Item -ItemType Directory -Path $hooks)
        $gitDir=Join-Path $work 'repo.git'
        $snapshot=Join-Path $work 'source'; [void](New-Item -ItemType Directory -Path $snapshot)
        foreach($file in $files){
            $bytes=[IO.File]::ReadAllBytes($file.Path)
            if($bytes.Length -gt 1MB){throw "Source grew unexpectedly: $($file.Name)"}
            Test-SourceForSecrets $bytes $file.Name
            $dest=Join-Path $snapshot $file.Name
            [void](New-Item -ItemType Directory -Force -Path (Split-Path -Parent $dest))
            [IO.File]::WriteAllBytes($dest,$bytes)
        }
        [void](Invoke-Git @('clone','--bare','--depth=1','--single-branch','--no-tags','--branch','main',$repo,$gitDir))
        $g=@('--git-dir',$gitDir,'-c',"core.hooksPath=$hooks",'-c','user.name=Kuri','-c','user.email=53090535+Kurikatsume@users.noreply.github.com','-c','commit.gpgsign=false','-c','push.gpgsign=false')
        $remote=Invoke-Git ($g+@('ls-remote','--exit-code',$repo,$branch)) @(0,2)
        $parent=$null; $parentTree=$null
        if($remote.Code -eq 0){
            [void](Invoke-Git ($g+@('fetch','--no-tags','--depth=1',$repo,$branch)))
            $parent=(Invoke-Git ($g+@('rev-parse','FETCH_HEAD'))).Text
            $parentTree=(Invoke-Git ($g+@('rev-parse',"$parent^{tree}"))).Text
            [void](Invoke-Git ($g+@('read-tree',$parent)))
        }
        foreach($file in $files){
            $hash=(Invoke-Git ($g+@('hash-object','-w','--no-filters',(Join-Path $snapshot $file.Name)))).Text
            if($hash -notmatch '^[0-9a-f]{40,64}$'){throw 'Invalid Git object hash.'}
            [void](Invoke-Git ($g+@('update-index','--add','--cacheinfo',("100644,$hash,windows/self-backup/"+$file.Name))))
        }
        $tree=(Invoke-Git ($g+@('write-tree'))).Text
        if($tree -eq $parentTree){
            $commit=$parent
            $summary='Unchanged; remote backup already current.'
        } else {
            $argsCommit=$g+@('commit-tree',$tree,'-m',('Mistress Windows checkpoint '+(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')))
            if($parent){$argsCommit+=@('-p',$parent)}
            $commit=(Invoke-Git $argsCommit).Text
            if($commit -notmatch '^[0-9a-f]{40,64}$'){throw 'Invalid commit hash.'}
            [void](Invoke-Git ($g+@('push','--no-verify',$repo,("${commit}:$branch"))))
            $summary='New checkpoint pushed and verified.'
        }
        $verified=Invoke-Git ($g+@('ls-remote','--exit-code',$repo,$branch))
        if(($verified.Text -split '\s+')[0] -ne $commit){throw 'Remote verification failed or branch changed concurrently. Retry later.'}
        Write-AtomicJson $backupStatus @{status='OK';date=(Get-Date -Format yyyy-MM-dd);path='https://github.com/Kurikatsume/mistress/tree/windows-self-backup';commit=$commit;message=$summary;checked=(Get-Date).ToString('o')}
        Update-Task $task 0 0 'Completed'
        Write-Host "GitHub backup OK: $commit" -ForegroundColor Green
    } catch {
        if($task){Update-Task $task $done 1 'Failed'}
        Write-AtomicJson $backupStatus @{status='Failed';date=(Get-Date -Format yyyy-MM-dd);message=$_.Exception.Message;checked=(Get-Date).ToString('o')}
        throw
    } finally {
        $env:GIT_TERMINAL_PROMPT=$oldPrompt; $env:GCM_INTERACTIVE=$oldInteractive
        if($work -and (Test-Path -LiteralPath $work)){Remove-Item -LiteralPath $work -Recurse -Force}
        if($lock){$lock.Dispose()}
    }
}
function Invoke-Verify {
    if(-not $Source -or -not $Target){throw 'Specify -Source and -Target explicitly.'}
    $s=[IO.Path]::GetFullPath($Source).TrimEnd('\')+'\'
    $d=[IO.Path]::GetFullPath($Target).TrimEnd('\')+'\'
    if($s.StartsWith($d,[StringComparison]::OrdinalIgnoreCase) -or $d.StartsWith($s,[StringComparison]::OrdinalIgnoreCase)){throw 'Source and target must not overlap.'}
    $log=Join-Path $root ('SHA256-'+(Get-Date -Format yyyyMMdd-HHmmss)+'-'+[guid]::NewGuid().ToString('N').Substring(0,6)+'.txt')
    $writer=New-Object IO.StreamWriter ($log,$false,(New-Object Text.UTF8Encoding($true)))
    $t=Start-Task 'SHA256 file comparison'
    $errors=0; $done=[long]0; $count=0; $ok=0; $list=New-Object 'System.Collections.Generic.List[object]'
    try {
        foreach($folder in ($Folders -split ',')){
            $folder=$folder.Trim()
            if(-not $folder -or $folder -match '[\\/:]' -or $folder -in @('.','..')){throw 'Invalid folder name.'}
            $stack=New-Object 'System.Collections.Generic.Stack[string]'
            $stack.Push((Join-Path $s $folder))
            while($stack.Count){
                $path=$stack.Pop()
                try {
                    $dir=Get-Item -LiteralPath $path -Force
                    if(-not $dir.PSIsContainer -or ($dir.Attributes -band [IO.FileAttributes]::ReparsePoint)){throw 'Not a regular directory.'}
                    foreach($item in Get-ChildItem -LiteralPath $path -Force){
                        if($item.Attributes -band [IO.FileAttributes]::ReparsePoint){$errors++;$writer.WriteLine("SKIPPED reparse point: "+$item.FullName);continue}
                        if($item.PSIsContainer){$stack.Push($item.FullName)}
                        else{$list.Add($item);$t.total+=[long](2*$item.Length)}
                    }
                } catch {$errors++;$writer.WriteLine("LIST ERROR: $path | $_")}
                Update-Task $t 0 $errors 'Preparing' 0 $list.Count
            }
        }
        Update-Task $t 0 $errors 'Running' 0 $list.Count
        foreach($file in $list){
            $relative=$file.FullName.Substring($s.Length)
            $other=Join-Path $d $relative
            try {
                $a=Get-Item -LiteralPath $file.FullName -Force
                $b=Get-Item -LiteralPath $other -Force
                if($a.PSIsContainer -or $b.PSIsContainer -or ($a.Attributes -band [IO.FileAttributes]::ReparsePoint) -or ($b.Attributes -band [IO.FileAttributes]::ReparsePoint)){throw 'Not a regular file.'}
                if($a.Length -ne $b.Length -or $a.Length -ne $file.Length){throw 'Size differs or source changed.'}
                $h1=(Get-FileHash -LiteralPath $a.FullName -Algorithm SHA256).Hash
                $h2=(Get-FileHash -LiteralPath $b.FullName -Algorithm SHA256).Hash
                $afterA=Get-Item -LiteralPath $a.FullName; $afterB=Get-Item -LiteralPath $b.FullName
                if($afterA.Length -ne $a.Length -or $afterB.Length -ne $b.Length -or $afterA.LastWriteTimeUtc -ne $a.LastWriteTimeUtc -or $afterB.LastWriteTimeUtc -ne $b.LastWriteTimeUtc){throw 'File changed during verification.'}
                if($h1 -ne $h2){throw 'SHA256 mismatch.'}
                $ok++
            } catch {$errors++;$writer.WriteLine("ERROR: $relative | $_");$writer.Flush()}
            $count++; $done+=[long](2*$file.Length)
            Update-Task $t $done $errors 'Running' $count $list.Count
        }
        $status='Completed'; if($errors -gt 0){$status='Failed'}
        Update-Task $t $done $errors $status $count $list.Count
        $msg="Identical: $ok | Errors: $errors | Files checked: $count"
        $writer.WriteLine($msg); Write-Host $msg; Write-Host "Log: $log"
    } catch {Update-Task $t $done ($errors+1) 'Failed' $count $list.Count;throw}
    finally{$writer.Dispose()}
}
function Start-Child([string]$ChildMode) {
    Start-Process -FilePath $exe -ArgumentList "-NoProfile -STA -ExecutionPolicy Bypass -File `"$installed`" -Mode $ChildMode" -WindowStyle Hidden
}
function Invoke-Install {
    $previous=Join-Path $root ('upgrade-safety-'+(Get-Date -Format yyyyMMdd-HHmmss)+'-'+[guid]::NewGuid().ToString('N').Substring(0,6))
    [void](New-Item -ItemType Directory -Path $previous)
    foreach($file in @(Get-SelfFiles)){
        $dest=Join-Path $previous $file.Name
        [void](New-Item -ItemType Directory -Force -Path (Split-Path -Parent $dest))
        Copy-Item -LiteralPath $file.Path -Destination $dest
    }
    if([IO.Path]::GetFullPath($PSCommandPath) -ne [IO.Path]::GetFullPath($installed)){Copy-Item -LiteralPath $PSCommandPath -Destination $installed -Force}
    Write-AtomicJson $backupStatus @{status='Pending';date='';message='GitHub backup not yet verified.'}
    $startup=[Environment]::GetFolderPath('Startup')
    $shell=New-Object -ComObject WScript.Shell
    $shortcut=Join-Path $startup 'Mistress Process Agent.lnk'
    if(Test-Path -LiteralPath $shortcut){Copy-Item -LiteralPath $shortcut -Destination $previous}
    $link=$shell.CreateShortcut($shortcut)
    $link.TargetPath=$exe
    $link.Arguments="-NoProfile -STA -ExecutionPolicy Bypass -WindowStyle Hidden -File `"$installed`" -Mode Monitor"
    $link.WorkingDirectory=$root; $link.Save()
    try {
        Import-Module ScheduledTasks -ErrorAction Stop
        $user=[Security.Principal.WindowsIdentity]::GetCurrent().Name
        $action=New-ScheduledTaskAction -Execute $exe -Argument "-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File `"$installed`" -Mode Backup"
        $trigger=New-ScheduledTaskTrigger -Daily -At ([datetime]::Today.AddHours(12))
        $principal=New-ScheduledTaskPrincipal -UserId $user -LogonType Interactive -RunLevel Limited
        $opts=New-ScheduledTaskSettingsSet -StartWhenAvailable -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Minutes 10)
        Register-ScheduledTask -TaskName 'Mistress Windows Self Backup' -Action $action -Trigger $trigger -Principal $principal -Settings $opts -Force | Out-Null
        Write-Host 'Daily GitHub backup task registered (12:00, logged in).'
    } catch {try{Disable-ScheduledTask -TaskName 'Mistress Windows Self Backup' -ErrorAction Stop | Out-Null}catch{};Write-Warning 'Scheduler unavailable. Monitor will attempt GitHub backup at login and hourly if needed.'}
    try{Invoke-Backup}catch{Write-Warning ("Self-backup not yet successful: "+$_.Exception.Message)}
    Start-Child Monitor
    Write-Host "Installed: $installed" -ForegroundColor Green
    Write-Host "Previous versions saved: $previous"
}
function Invoke-Monitor {
    $mutex=New-Object Threading.Mutex($false,'Local\Mistress.ProcessCenter.v03')
    $owned=$false
    try {
        try{$owned=$mutex.WaitOne(0)}catch [Threading.AbandonedMutexException]{$owned=$true}
        if(-not $owned){return}
        Add-Type -AssemblyName System.Windows.Forms
        Add-Type -AssemblyName System.Drawing
        [Windows.Forms.Application]::EnableVisualStyles()
        $bg=[Drawing.Color]::FromArgb(24,18,33); $card=[Drawing.Color]::FromArgb(43,32,55); $lav=[Drawing.Color]::FromArgb(203,171,255); $white=[Drawing.Color]::WhiteSmoke
        $f=New-Object Windows.Forms.Form
        $f.Text='MISTRESS | Process Center v0.4';$f.Size=New-Object Drawing.Size(1100,690);$f.MinimumSize=New-Object Drawing.Size(820,520);$f.BackColor=$bg;$f.ForeColor=$white;$f.Font=New-Object Drawing.Font('Segoe UI',10)
        $head=New-Object Windows.Forms.Label; $head.Dock='Top';$head.Height=42;$head.Text='  MISTRESS   /   PROCESS CENTER';$head.ForeColor=$lav;$head.Font=New-Object Drawing.Font('Segoe UI',17,[Drawing.FontStyle]::Bold);$f.Controls.Add($head)
        $tabs=New-Object Windows.Forms.TabControl;$tabs.Dock='Fill';$f.Controls.Add($tabs);$tabs.BringToFront()
        function New-Grid($name,$columns){
            $page=New-Object Windows.Forms.TabPage;$page.Text=$name;$page.BackColor=$bg;$tabs.TabPages.Add($page)
            $g=New-Object Windows.Forms.DataGridView;$g.Dock='Fill';$g.ReadOnly=$true;$g.AllowUserToAddRows=$false;$g.AllowUserToDeleteRows=$false;$g.RowHeadersVisible=$false;$g.AutoSizeColumnsMode='Fill';$g.BackgroundColor=$bg;$g.BorderStyle='None';$g.DefaultCellStyle.BackColor=$card;$g.DefaultCellStyle.ForeColor=$white;$g.DefaultCellStyle.SelectionBackColor=[Drawing.Color]::FromArgb(87,61,123);$g.EnableHeadersVisualStyles=$false;$g.ColumnHeadersDefaultCellStyle.BackColor=$bg;$g.ColumnHeadersDefaultCellStyle.ForeColor=$lav;$g.RowTemplate.Height=32
            foreach($c in $columns){[void]$g.Columns.Add($c,$c)};$page.Controls.Add($g);return ,$g
        }
        $tasks=New-Grid 'Tasks' @('Task','Status','Progress','Rate','ETA','Finish','Errors')
        $hero=New-Object Windows.Forms.Panel;$hero.Dock='Top';$hero.Height=118;$hero.BackColor=$card;$tasks.Parent.Controls.Add($hero);$hero.BringToFront()
        $big=New-Object Windows.Forms.Label;$big.Dock='Top';$big.Height=50;$big.Font=New-Object Drawing.Font('Segoe UI',24,[Drawing.FontStyle]::Bold);$big.ForeColor=$lav;$hero.Controls.Add($big)
        $detail=New-Object Windows.Forms.Label;$detail.Dock='Top';$detail.Height=35;$detail.ForeColor=$white;$hero.Controls.Add($detail);$detail.BringToFront()
        $bar=New-Object Windows.Forms.ProgressBar;$bar.Dock='Bottom';$bar.Height=12;$hero.Controls.Add($bar)
        $procs=New-Grid 'Processes' @('Process','PID','CPU %','RAM MiB','Elapsed','ETA')
        $disks=New-Grid 'Storage' @('Drive','Free GiB','Total GiB','Status')
        $backupPage=New-Object Windows.Forms.TabPage;$backupPage.Text='Self-backup';$backupPage.BackColor=$bg;$tabs.TabPages.Add($backupPage)
        $backupLabel=New-Object Windows.Forms.Label;$backupLabel.Dock='Fill';$backupLabel.Padding=New-Object Windows.Forms.Padding(24);$backupLabel.ForeColor=$white;$backupLabel.Font=New-Object Drawing.Font('Segoe UI',12);$backupPage.Controls.Add($backupLabel)
        $backupButton=New-Object Windows.Forms.Button;$backupButton.Text='Sync to GitHub now';$backupButton.Dock='Bottom';$backupButton.Height=46;$backupButton.Add_Click({try{Start-Child Backup}catch{[void][Windows.Forms.MessageBox]::Show($_.Exception.Message)}});$backupPage.Controls.Add($backupButton);$backupButton.BringToFront()
        $testButton=New-Object Windows.Forms.Button;$testButton.Text='30-second ETA test';$testButton.Dock='Bottom';$testButton.Height=34;$testButton.Add_Click({try{Start-Child Test}catch{[void][Windows.Forms.MessageBox]::Show($_.Exception.Message)}});$tasks.Parent.Controls.Add($testButton);$testButton.BringToFront()
        $script:prev=@{};$script:last=[datetime]::UtcNow;$script:nextBackup=[datetime]::MinValue
        function Refresh-View {
            $now=[datetime]::UtcNow
            $rows=@(foreach($file in (Get-ChildItem -LiteralPath $taskDir -File -Filter '*.json' | Sort-Object LastWriteTimeUtc -Descending | Select-Object -First 100)){
                try {
                    $t=Get-Content -LiteralPath $file.FullName -Raw|ConvertFrom-Json
                    $state=[string]$t.status;$age=($now-[datetimeoffset]::Parse($t.updated).UtcDateTime).TotalSeconds
                    if($state -in @('Running','Preparing')){
                        $p=Get-Process -Id ([int]$t.pid) -ErrorAction SilentlyContinue
                        if(-not $p){$state='Interrupted'}
                        elseif($t.producerStartUtc -and ([math]::Abs(($p.StartTime.ToUniversalTime()-[datetimeoffset]::Parse($t.producerStartUtc).UtcDateTime).TotalSeconds) -gt 2)){$state='Interrupted'}
                        elseif($age -gt 30){$state='Waiting for update'}
                    }
                    $percent=0;$pct='--';$eta='--';$finish='--';$speed='--'
                    if($state -eq 'Completed' -and $t.total -eq 0){$percent=100;$pct='100 %'}; if($t.total -gt 0){$percent=[math]::Min(100,[math]::Max(0,100*$t.done/$t.total));$pct='{0:N1} %' -f $percent}
                    if($t.name -ne 'Mistress GitHub backup' -and $t.rate -gt 0){$speed='{0:N1} MiB/s' -f ($t.rate/1MB)}
                    if($state -eq 'Running' -and $age -le 30 -and $t.rate -gt 0 -and $t.total -gt $t.done){
                        $sec=($t.total-$t.done)/$t.rate
                        if($sec -lt 31536000){$eta=[timespan]::FromSeconds($sec).ToString('d\.hh\:mm\:ss');$finish=(Get-Date).AddSeconds($sec).ToString('dd.MM HH:mm:ss')}
                    }
                    [pscustomobject]@{Name=$t.name;State=$state;Percent=$percent;Pct=$pct;Speed=$speed;ETA=$eta;Finish=$finish;Errors=$t.errors;FilesDone=$t.filesDone;FilesTotal=$t.filesTotal}
                }catch{}
            })
            $tasks.Rows.Clear()
            foreach($r in $rows){[void]$tasks.Rows.Add([object[]]@($r.Name,$r.State,$r.Pct,$r.Speed,$r.ETA,$r.Finish,$r.Errors))}
            $active=@($rows|Where-Object {$_.State -in @('Running','Preparing','Waiting for update')}|Select-Object -First 1)
            if($active.Count){$r=$active[0];$big.Text="  ETA  $($r.ETA)";$detail.Text="   $($r.Name)  |  $($r.State)  |  $($r.Pct)  |  $($r.Speed)  |  Errors: $($r.Errors)";$bar.Value=[int]$r.Percent}
            else{$big.Text='  No active tracked tasks';$detail.Text='   Ordinary processes are listed separately. Start a tracked task for ETA.';$bar.Value=0}
            if($tabs.SelectedIndex -eq 1){
                $dt=($now-$script:last).TotalSeconds;$next=@{}
                $pr=@(foreach($p in Get-Process -ErrorAction SilentlyContinue){try{$start=$p.StartTime.ToUniversalTime();$key="$($p.Id):$($start.Ticks)";$cpu=[double]$p.CPU;$rate=0;if($script:prev.ContainsKey($key) -and $dt -gt 0){$rate=[math]::Max(0,100*($cpu-$script:prev[$key])/$dt/[Environment]::ProcessorCount)};$next[$key]=$cpu;[pscustomobject]@{Name=$p.ProcessName;PID=$p.Id;CPU=$rate;RAM=$p.WorkingSet64/1MB;Elapsed=($now-$start).ToString('d\.hh\:mm\:ss')}}catch{}})
                $script:prev=$next;$script:last=$now;$procs.Rows.Clear()
                foreach($r in ($pr|Sort-Object CPU -Descending)){[void]$procs.Rows.Add([object[]]@($r.Name,$r.PID,('{0:N1}' -f $r.CPU),('{0:N0}' -f $r.RAM),$r.Elapsed,'Unknown'))}
            }
            if($tabs.SelectedIndex -eq 2){
                $disks.Rows.Clear()
                foreach($disk in [IO.DriveInfo]::GetDrives()){try{if($disk.IsReady -and $disk.DriveType -eq 'Fixed'){$state='OK';if($disk.AvailableFreeSpace -lt 10GB){$state='LOW SPACE'};[void]$disks.Rows.Add([object[]]@($disk.Name,('{0:N2}' -f ($disk.AvailableFreeSpace/1GB)),('{0:N2}' -f ($disk.TotalSize/1GB)),$state))}}catch{}}
            }
            $b=$null;if(Test-Path -LiteralPath $backupStatus){try{$b=Get-Content -LiteralPath $backupStatus -Raw|ConvertFrom-Json}catch{}}
            $day=Get-Date -Format yyyy-MM-dd
            $backupLabel.Text="SELF-BACKUP`r`n`r`nDestination: github.com/Kurikatsume/mistress`r`nStatus: $($b.status)`r`nDate: $($b.date)`r`nBranch: windows-self-backup`r`nCommit: $($b.commit)`r`n$($b.message)`r`n`r`nDaily GitHub checkpoint of allowlisted program files only. No private settings, personal files or logs. No force-push."
            if($now -ge $script:nextBackup -and (-not $b -or $b.status -ne 'OK' -or $b.date -ne $day)){$script:nextBackup=$now.AddHours(1);Start-Child Backup}
        }
        $headerText=$head.Text
        $timer=New-Object Windows.Forms.Timer;$timer.Interval=3000
        $timer.Add_Tick({try{Refresh-View;$head.Text=$headerText}catch{$head.Text='Monitor: '+$_.Exception.Message}})
        $f.Add_Shown({try{Refresh-View}catch{$head.Text='Monitor: '+$_.Exception.Message};$timer.Start()})
        $f.Add_FormClosed({$timer.Stop();$timer.Dispose()})
        [void]$f.ShowDialog()
    } finally {if($owned){$mutex.ReleaseMutex()};$mutex.Dispose()}
}
switch($Mode){
    'Install' {Invoke-Install}
    'Monitor' {Invoke-Monitor}
    'Backup' {Invoke-Backup}
    'Verify' {Invoke-Verify}
    'Test' {$t=Start-Task 'ETA demonstration (simulated)' 300MB;for($i=1;$i -le 30;$i++){Start-Sleep -Seconds 1;Update-Task $t ($i*10MB)};Update-Task $t 300MB 0 'Completed'}
}

