param([switch]$Install,[switch]$Uninstall)
$ErrorActionPreference='Stop'
$dir=Join-Path $env:LOCALAPPDATA 'Mistress\ProcessAgent'
$target=Join-Path $dir 'Mistress-Process-Agent.ps1'
$link=Join-Path ([Environment]::GetFolderPath('Startup')) 'Mistress Process Agent.lnk'
if($Uninstall){ Remove-Item -LiteralPath $link -ErrorAction SilentlyContinue; Write-Host 'Autostart entfernt. Fenster des Agenten bitte schliessen.'; return }
if($Install){ New-Item -ItemType Directory -Path $dir -Force | Out-Null; if($PSCommandPath -ne $target){Copy-Item -LiteralPath $PSCommandPath -Destination $target -Force}; $exe=Join-Path $env:SystemRoot 'System32\WindowsPowerShell\v1.0\powershell.exe'; $w=New-Object -ComObject WScript.Shell; $s=$w.CreateShortcut($link); $s.TargetPath=$exe; $s.Arguments='-NoProfile -STA -WindowStyle Hidden -ExecutionPolicy RemoteSigned -File "'+$target+'"'; $s.Save(); Unblock-File -LiteralPath $target; Start-Process $exe -ArgumentList $s.Arguments; return }
$mutex=New-Object Threading.Mutex($false,'Local\MistressProcessAgent01'); if(-not $mutex.WaitOne(0)){return}
Add-Type -AssemblyName System.Windows.Forms,System.Drawing
[Windows.Forms.Application]::EnableVisualStyles()
$f=New-Object Windows.Forms.Form; $f.Text='Mistress Process Agent'; $f.Size=New-Object Drawing.Size(490,350); $f.BackColor=[Drawing.ColorTranslator]::FromHtml('#161020'); $f.ForeColor=[Drawing.ColorTranslator]::FromHtml('#e0caff'); $f.TopMost=$true; $f.StartPosition='CenterScreen'
function Label($text,$y,$size,$height){$l=New-Object Windows.Forms.Label; $l.Text=$text; $l.Location=New-Object Drawing.Point(18,$y); $l.Size=New-Object Drawing.Size(440,$height); $l.Font=New-Object Drawing.Font('Segoe UI',$size); $f.Controls.Add($l); return $l}
$null=Label 'M I S T R E S S  /  PROCESS AGENT' 12 13 30
$headline=Label 'Warte auf Robocopy' 48 22 48
$detail=Label '' 105 11 175
$tray=New-Object Windows.Forms.NotifyIcon; $tray.Icon=[Drawing.SystemIcons]::Information; $tray.Text='Mistress Process Agent'; $tray.Visible=$true
$menu=New-Object Windows.Forms.ContextMenuStrip; $show=$menu.Items.Add('Anzeigen'); $quit=$menu.Items.Add('Beenden'); $tray.ContextMenuStrip=$menu; $show.Add_Click({$f.Show();$f.Activate()}); $tray.Add_DoubleClick({$f.Show();$f.Activate()}); $quit.Add_Click({$timer.Stop();$tray.Visible=$false;$f.Dispose();[Windows.Forms.Application]::ExitThread()}); $f.Add_FormClosing({param($sender,$e) if($e.CloseReason -eq 'UserClosing'){$e.Cancel=$true;$f.Hide()}})
$state=@{}; $active=$false
$timer=New-Object Windows.Forms.Timer; $timer.Interval=5000
$timer.Add_Tick({
 try {
 $procs=@(Get-CimInstance Win32_Process -Filter "Name='robocopy.exe'" -ErrorAction Stop); $lines=@(); $now=Get-Date; $next=@{}; $warnings=@()
 foreach($p in $procs){$key=[string]$p.ProcessId; $bytes=[double]$p.WriteTransferCount; $speed=0; if($state.ContainsKey($key)){$old=$state[$key]; $dt=($now-$old.Time).TotalSeconds; if($dt -gt 0){$speed=[math]::Max(0,($bytes-$old.Bytes)/$dt/1MB)}}; $next[$key]=@{Time=$now;Bytes=$bytes}; $age=$now-$p.CreationDate; $lines+=('PID {0} | Laufzeit {1} | Schreib-I/O {2:N1} MiB/s' -f $key,$age.ToString('hh\:mm\:ss'),$speed) }
 foreach($d in [IO.DriveInfo]::GetDrives()){if($d.IsReady -and $d.DriveType -eq 'Fixed' -and $d.AvailableFreeSpace -lt 10GB){$warnings+=('{0} nur {1:N1} GiB frei' -f $d.Name,($d.AvailableFreeSpace/1GB))}}
 $script:state=$next; if($procs.Count -gt 0){$headline.Text='Restzeit unbekannt'; $detail.Text=($lines -join "`r`n")+"`r`nGesamtumfang nicht vom Prozess gemeldet."; if(-not $script:active){$f.Show();$f.Activate()}}else{$headline.Text='Kein Robocopy aktiv';$detail.Text='Warte auf den naechsten Kopiervorgang.'}; $script:active=($procs.Count -gt 0); if($warnings.Count){$detail.Text+="`r`n`r`nWARNUNG: "+($warnings -join '; ')}
 }catch{$headline.Text='Messung nicht verfuegbar';$detail.Text=$_.Exception.Message}
})
$timer.Start(); [Windows.Forms.Application]::Run(); $tray.Dispose(); $timer.Dispose(); $mutex.ReleaseMutex(); $mutex.Dispose()
