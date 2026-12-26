# Mistress Process Agent v0.2 - Windows PowerShell / PowerShell 7, STA
$ErrorActionPreference = 'Stop'
if ([Threading.Thread]::CurrentThread.ApartmentState -ne 'STA') { throw 'Start with powershell.exe -STA -File <script>' }
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
$root = Join-Path $env:LOCALAPPDATA 'Mistress\tasks'
[void](New-Item -ItemType Directory -Force -Path $root)
$f = New-Object Windows.Forms.Form
$f.Text = 'M I S T R E S S | Process Center v0.2'; $f.Width=1100; $f.Height=650; $f.BackColor=[Drawing.Color]::FromArgb(22,16,32); $f.ForeColor=[Drawing.Color]::White
$f.Font=New-Object Drawing.Font('Segoe UI',10)
$header=New-Object Windows.Forms.Label; $header.Dock='Top'; $header.Height=48; $header.Text='  M I S T R E S S   /   QUEER - LOCAL - AUTONOMOUS'; $header.ForeColor=[Drawing.Color]::FromArgb(202,168,255); $f.Controls.Add($header)
$tabs=New-Object Windows.Forms.TabControl; $tabs.Dock='Fill'; $f.Controls.Add($tabs); $tabs.BringToFront()
function New-Grid($name,$columns) {
 $page=New-Object Windows.Forms.TabPage; $page.Text=$name; $tabs.TabPages.Add($page)
 $g=New-Object Windows.Forms.DataGridView; $g.Dock='Fill'; $g.ReadOnly=$true; $g.AllowUserToAddRows=$false; $g.AllowUserToDeleteRows=$false; $g.RowHeadersVisible=$false; $g.AutoSizeColumnsMode='Fill'; $g.BackgroundColor=[Drawing.Color]::FromArgb(22,16,32); $g.DefaultCellStyle.BackColor=[Drawing.Color]::FromArgb(36,27,50); $g.DefaultCellStyle.ForeColor=[Drawing.Color]::White; $g.DefaultCellStyle.SelectionBackColor=[Drawing.Color]::FromArgb(91,65,125); $g.EnableHeadersVisualStyles=$false; $g.ColumnHeadersDefaultCellStyle.BackColor=[Drawing.Color]::FromArgb(36,27,50); $g.ColumnHeadersDefaultCellStyle.ForeColor=[Drawing.Color]::White
 foreach($c in $columns){[void]$g.Columns.Add($c,$c)}; $page.Controls.Add($g); return ,$g
}
$tasks=New-Grid 'Mistress tasks' @('Task','Status','Progress','Rate','ETA','Finish','Errors')
$procs=New-Grid 'All processes' @('Process','PID','CPU %','RAM MiB','Elapsed','ETA')
$disks=New-Grid 'Storage' @('Drive','Free GiB','Total GiB','Status')
$previous=@{}; $last=[datetime]::UtcNow
function Refresh-Monitor {
 $now=[datetime]::UtcNow; $dt=($now-$script:last).TotalSeconds; $next=@{}; $rows=@()
 foreach($p in Get-Process -ErrorAction SilentlyContinue){try{$start=$p.StartTime.ToUniversalTime(); $key="$($p.Id):$($start.Ticks)"; $cpu=[double]$p.CPU; $rate=0; if($script:previous.ContainsKey($key) -and $dt -gt 0){$rate=[math]::Max(0,100*($cpu-$script:previous[$key])/$dt/[Environment]::ProcessorCount)}; $next[$key]=$cpu; $rows+= [pscustomobject]@{Name=$p.ProcessName;PID=$p.Id;CPU=$rate;RAM=$p.WorkingSet64/1MB;Elapsed=($now-$start).ToString('d\.hh\:mm\:ss')}}catch{}}
 $script:previous=$next; $script:last=$now; $procs.Rows.Clear(); foreach($r in ($rows|Sort-Object CPU -Descending)){[void]$procs.Rows.Add([object[]]@($r.Name,$r.PID,('{0:N1}' -f $r.CPU),('{0:N0}' -f $r.RAM),$r.Elapsed,'Unknown'))}
 $tasks.Rows.Clear(); foreach($file in Get-ChildItem -LiteralPath $root -Filter '*.json' -File -ErrorAction SilentlyContinue){try{$t=Get-Content -LiteralPath $file.FullName -Raw|ConvertFrom-Json; $status=[string]$t.status; $age=($now-[datetimeoffset]::Parse($t.updated).UtcDateTime).TotalSeconds; if($status -eq 'Running' -and $age -gt 30){$status='No recent update'}; $pct='Unknown'; $eta='Unknown'; $finish='-'; if($t.total -gt 0){$pct='{0:N1} %' -f (100*$t.done/$t.total)}; if($status -eq 'Running' -and $t.rate -gt 0 -and $t.total -gt 0){$sec=($t.total-$t.done)/$t.rate; if($sec -ge 0 -and $sec -lt 31536000){$eta=[timespan]::FromSeconds($sec).ToString('d\.hh\:mm\:ss'); $finish=(Get-Date).AddSeconds($sec).ToString('dd.MM HH:mm')}}; [void]$tasks.Rows.Add([object[]]@($t.name,$status,$pct,('{0:N1} MiB/s' -f ($t.rate/1MB)),$eta,$finish,$t.errors))}catch{}}
 $disks.Rows.Clear(); foreach($d in [IO.DriveInfo]::GetDrives()){try{if($d.IsReady -and $d.DriveType -eq 'Fixed'){$s='OK'; if($d.AvailableFreeSpace -lt 10GB){$s='LOW SPACE'}; [void]$disks.Rows.Add([object[]]@($d.Name,('{0:N2}' -f ($d.AvailableFreeSpace/1GB)),('{0:N2}' -f ($d.TotalSize/1GB)),$s))}}catch{}}
}
$timer=New-Object Windows.Forms.Timer; $timer.Interval=5000; $timer.Add_Tick({try{Refresh-Monitor}catch{$header.Text='Monitor error: '+$_.Exception.Message}}); $f.Add_Shown({Refresh-Monitor; $timer.Start()}); $f.Add_FormClosed({$timer.Stop();$timer.Dispose()}); [void]$f.ShowDialog()
