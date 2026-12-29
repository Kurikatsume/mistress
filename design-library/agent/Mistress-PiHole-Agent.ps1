#requires -Version 7.2
# Mistress Pi-hole Design Agent 0.4.0 | Windows | runs once, no administrator
[CmdletBinding()]
param(
    [ValidateSet('Art','Night','Clear')][string]$Theme='Art',
    [string]$Url='',
    [switch]$Offline
)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
if (!$IsWindows) { throw 'Bitte PowerShell 7 unter Windows verwenden.' }
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
$utf=[Text.UTF8Encoding]::new($false,$true)
$run=$null
$rows=[Collections.Generic.List[object]]::new()
$embedded=@{} # BUNDLE
$hashes=@{
  Art='1775601d110bd1b1d43e67d9cb97c2ea5ca30b07aacb3d60d51bf00877e260e4'
  Night='fc724686a5ccd51755fd3de16a90c86c06d574701832c20a3deabb89e6bc3d1c'
  Clear='beae7498092fe9a11b4f95122a584ae51237db1e48db0018ea9efb51ee6ae66a'
  Test='dd5c832e60a4aea86d97bcad8a0531741d5b3bdaef9d89adc9292dc2a341a664'
  Patch='2efefbe731e505db14c6a78b5a360d482fd227a00a4f2fe6e9341f9a35234bd2'
}
function Get-MistressSource([string]$Key,[string]$Relative) {
    if ($embedded.Count) { $s=$utf.GetString([Convert]::FromBase64String($embedded[$Key])) }
    else { $s=[IO.File]::ReadAllText((Join-Path $PSScriptRoot $Relative),$utf) }
    $s=$s.Replace("`r`n","`n")
    $actual=[Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($utf.GetBytes($s)))
    if ($actual -ne $hashes[$Key]) { throw "Sicherheitsstopp. Prüfsumme für $Key stimmt nicht." }
    return $s
}
function New-MistressProfile([string]$Folder,[string]$Scope,[string]$Css) {
    if (Test-Path -LiteralPath $Folder) { throw 'Profilordner schon vorhanden. Abbruch.' }
    $chrome=Join-Path $Folder 'chrome'
    [void][IO.Directory]::CreateDirectory($chrome)
    $prefs=@(
      'user_pref("toolkit.legacyUserProfileCustomizations.stylesheets", true);'
      'user_pref("browser.shell.checkDefaultBrowser", false);'
      'user_pref("browser.startup.homepage_override.mstone", "ignore");'
      'user_pref("browser.aboutwelcome.enabled", false);'
      'user_pref("signon.rememberSignons", false);'
      'user_pref("browser.privatebrowsing.autostart", true);'
      'user_pref("layout.css.devPixelsPerPx", "1.0");'
    )
    if ($Scope -ne 'file:') { $prefs=$prefs | Where-Object { $_ -notmatch 'devPixelsPerPx' } }
    [IO.File]::WriteAllLines((Join-Path $Folder 'user.js'),[string[]]$prefs,$utf)
    $scoped='@-moz-document url-prefix("'+$Scope+'") {'+"`n"+$Css+"`n}"
    [IO.File]::WriteAllText((Join-Path $chrome 'userContent.css'),$scoped,$utf)
}
function Start-MistressBrowser([string]$Folder,[string[]]$Options) {
    $spec=[Diagnostics.ProcessStartInfo]::new()
    $spec.FileName=$firefox
    $spec.WorkingDirectory=$run
    $spec.UseShellExecute=$false
    foreach($part in (@('-no-remote','-profile',$Folder)+$Options)) { $spec.ArgumentList.Add($part) }
    return [Diagnostics.Process]::Start($spec)
}
function Test-MistressLayout([string]$Mode,[string]$Version,[string]$Css,[string]$Format) {
    $wide=$Format -eq 'breit'
    $size=if($wide){'1280,800'}else{'390,844'}
    $key="$Mode-$Version-$Format"
    $folder=Join-Path $run ("Test-"+$key)
    $page=Join-Path $run "$key.html"
    $png=Join-Path $run "$key.png"
    Write-Host "Prüfe $Mode · $Format · $Version" -ForegroundColor Cyan
    New-MistressProfile $folder 'file:' $Css
    [IO.File]::WriteAllText($page,$fixture.Replace('__THEME__',$Mode).Replace('__SIZE__',$Format),$utf)
    $browser=Start-MistressBrowser $folder @('--headless','--window-size',$size,'--screenshot',$png,([uri]::new($page).AbsoluteUri))
    try {
        if (!$browser.WaitForExit(60000)) { throw "Firefox hat nach 60 Sekunden nicht geantwortet. Test $key abgebrochen." }
        if ($browser.ExitCode -ne 0 -or ![IO.File]::Exists($png)) { throw "Kein Firefox-Testbild für $key. Code $($browser.ExitCode)." }
    } finally { $browser.Dispose() }
    # Only the disposable, uniquely named profile of this completed local test.
    if ([IO.Path]::GetDirectoryName($folder) -eq $run -and
        [IO.Path]::GetFileName($folder) -match '^Test-(Art|Night|Clear)-(Original|Bildband)-(breit|hoch)$') {
        try {
            if (!((Get-Item -LiteralPath $folder -Force).Attributes -band [IO.FileAttributes]::ReparsePoint)) {
                Remove-Item -LiteralPath $folder -Recurse -Force -ErrorAction Stop
            }
        } catch { Write-Warning 'Temporäres Testprofil bleibt im Ergebnisordner.' }
    }
    $bitmap=[Drawing.Bitmap]::new($png)
    $failed=[Collections.Generic.List[string]]::new()
    try {
        $names=@('Palette','Kachelstil','Textbreite','Kontrast','Symbolabstand','Ausrichtung')
        for($i=0;$i -lt $names.Count;$i++){
            $c=$bitmap.GetPixel((5+10*$i),3)
            if ($c.G -lt 160 -or $c.R -gt 100 -or $c.B -gt 150) { $failed.Add($names[$i]) }
        }
        $count=0
        $vivid=0
        for($y=100;$y -lt 166;$y+=4) {
            for($x=[int]($bitmap.Width*.24);$x -lt ($bitmap.Width*.94);$x+=5) {
                $c=$bitmap.GetPixel($x,$y)
                $hi=[math]::Max([int]$c.R,[math]::Max([int]$c.G,[int]$c.B))
                $lo=[math]::Min([int]$c.R,[math]::Min([int]$c.G,[int]$c.B))
                if (($hi-$lo) -gt 75 -and $hi -gt 120) { $vivid++ }
                $count++
            }
        }
        $ratio=[math]::Round(100*$vivid/$count,1)
        if ($Mode -eq 'Art' -and $ratio -lt 13) { $failed.Add('Bild kaum sichtbar') }
    } finally { $bitmap.Dispose() }
    $row=[pscustomobject]@{Mode=$Mode;Version=$Version;Format=$Format;PNG="$key.png";OK=($failed.Count -eq 0);Issues=($failed -join ', ');ColorPercent=$ratio}
    $rows.Add($row)
    [IO.File]::AppendAllText((Join-Path $run 'Verlauf.txt'),"$key · OK=$($row.OK) · $($row.Issues) · Farbe $ratio %`r`n",$utf)
    if (!$row.OK) { Write-Host "Hinweis · $($row.Issues)" -ForegroundColor Yellow }
    return $row
}
function Write-MistressReport {
    $cards=foreach($r in $rows) {
        $label=if($r.OK){'Bestanden'}else{'Prüfen · '+$r.Issues}
        $hint=if($r.Mode -eq 'Art'){" · kräftige Bildfarben im Messbereich $($r.ColorPercent) %"}else{''}
        "<article><h2>$($r.Mode) · $($r.Format) · $($r.Version)</h2><p>$label$hint</p><a href='$($r.PNG)'><img alt='Vorschau $($r.Mode)' src='$($r.PNG)'></a></article>"
    }
    $html=@"
<!doctype html><html lang="de"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src 'self' file:; style-src 'unsafe-inline'; base-uri 'none'">
<title>Mistress · Designprüfung</title>
<style>body{font:16px system-ui;color:#eee6fa;background:#0d0915;margin:4vw auto;max-width:1320px;padding:0 18px}h1{font-size:clamp(28px,4vw,48px);margin:8px 0}b,h2{color:#d7baff}h2{font-size:18px}p{line-height:1.55}main{display:grid;grid-template-columns:2fr 1fr;gap:14px}article{padding:16px;background:#1a1424;border-radius:20px;min-width:0}img{width:100%;height:auto;max-height:490px;object-fit:contain;object-position:top} @media(max-width:800px){main{grid-template-columns:1fr}}</style>
<b>MISTRESS &nbsp; / &nbsp; LAVENDER</b><h1>$summary</h1>
<p>Lokale Firefox-Tests mit Beispieldaten. Klick auf ein Bild für die volle Größe. Die sechs Punkte oben links zeigen Palette, Kachelstil, Textbreite, Kontrast, Symbolabstand und Ausrichtung. Grün bedeutet bestanden. Bei Art prüft eine Farbstichprobe zusätzlich die Bildwirkung. Unter 13 % probiert der Agent ein eigenes Bildband. Die echte Pi-hole-Oberfläche kann abweichen.</p>
<main>$($cards -join "`n")</main></html>
"@
    [IO.File]::WriteAllText((Join-Path $run 'Ergebnis.html'),$html,$utf)
    [IO.File]::WriteAllText((Join-Path $run 'Ergebnis.json'),(ConvertTo-Json -InputObject ($rows.ToArray()) -Depth 4),$utf)
}
try {
    if ([Security.Principal.WindowsPrincipal]::new([Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) { throw 'Bitte ein normales PowerShell-Fenster ohne Administratorrechte verwenden.' }
    if ($Url) {
        if ($Url -cnotmatch '\Ahttps?://(?:192\.168\.\d{1,3}\.\d{1,3}|10\.\d{1,3}\.\d{1,3}\.\d{1,3}|172\.(?:1[6-9]|2[0-9]|3[01])\.\d{1,3}\.\d{1,3})(?::[1-9][0-9]{0,4})?/admin/\z') {throw 'Sicherheitsstopp. Nur eine private IPv4-Adresse mit /admin/ ist erlaubt.'}
        $uri=[uri]::new($Url)
        if ($uri.HostNameType -ne 'IPv4' -or $uri.AbsoluteUri -cne $Url) {throw 'Sicherheitsstopp. Adresse nicht eindeutig.'}
    }
    $firefox=@("$env:ProgramFiles\Mozilla Firefox\firefox.exe","${env:ProgramFiles(x86)}\Mozilla Firefox\firefox.exe") | Where-Object { [IO.File]::Exists($_) } | Select-Object -First 1
    if (!$firefox) {throw 'Firefox im Windows-Programmordner fehlt. Keine Installation ausgeführt.'}
    $signature=Get-AuthenticodeSignature -LiteralPath $firefox
    if ($signature.Status -ne 'Valid' -or $signature.SignerCertificate.Subject -notmatch 'Mozilla Corporation') {throw 'Sicherheitsstopp. Windows konnte die Mozilla-Signatur von Firefox nicht bestätigen.'}
    $fixture=Get-MistressSource Test 'dashboard.html'
    $patch=Get-MistressSource Patch 'patch.css'
    $styles=@{}
    foreach($mode in @('Art','Night','Clear')){
        $styles[$mode]=Get-MistressSource $mode ("../adapters/pi-hole/lavender-"+$mode.ToLowerInvariant()+".css")
    }
    $images=[regex]::Matches($styles.Art,'url\("data:image/webp;base64,[A-Za-z0-9+/=]+"\)')
    if($images.Count -ne 2){ throw 'Art benötigt zwei geprüfte Bilder.' }
    $root=Join-Path ([Environment]::GetFolderPath('LocalApplicationData')) 'Mistress-PiHole-Agent'
    if ((Test-Path -LiteralPath $root) -and ((Get-Item -LiteralPath $root -Force).Attributes -band [IO.FileAttributes]::ReparsePoint)) {throw 'Sicherheitsstopp. Ergebnisordner ist ein Verweis.'}
    $run=Join-Path $root ((Get-Date -Format 'yyyyMMdd-HHmmss')+'-'+[guid]::NewGuid().ToString('N').Substring(0,10))
    if (Test-Path -LiteralPath $run) { throw 'Ziel existiert bereits.' }
    [void][IO.Directory]::CreateDirectory($run)
    Write-Host "Mistress · Lokale Prüfung läuft. Ergebnisse in $run"
    $approved=@{}
    foreach($mode in @('Art','Night','Clear')){
        $v='Original'
        $pair=@(foreach($format in @('breit','hoch')){Test-MistressLayout $mode $v $styles[$mode] $format})
        if ($mode -eq 'Art' -and ($pair.OK -contains $false)) {
            Write-Host 'Teste Art erneut mit freiem Bildband und deckenden Karten.'
            $v='Bildband'
            $styles.Art=$styles.Night+"`n"+$patch.Replace('__WIDE__',$images[0].Value).Replace('__HIGH__',$images[1].Value)
            $pair=@(foreach($format in @('breit','hoch')){Test-MistressLayout $mode $v $styles[$mode] $format})
        }
        if ($pair.Count -eq 2 -and ($pair.OK -notcontains $false)){
            $approved[$mode]=$v
            [IO.File]::WriteAllText((Join-Path $run "$mode.css"),$styles[$mode],$utf)
        }
    }
    $summary="$($approved.Count) von 3 Designs bestanden"
    if ($approved.ContainsKey($Theme)) { $summary+=" · $Theme / $($approved[$Theme])" }
    Write-MistressReport
    Write-Host $summary
    $review=Join-Path $run 'Bericht'
    New-MistressProfile $review 'file:' '/* Bericht ohne Theme */'
    $reportPath=Join-Path $run 'Ergebnis.html'
    $view=Start-MistressBrowser $review @(([uri]::new($reportPath).AbsoluteUri))
    $view.Dispose()
    if (!$approved.ContainsKey($Theme)) {throw "$Theme hat die Tests nicht bestanden. Kein Zugriff auf Pi-hole. Siehe Ergebnis.html."}
    if (!$Offline -and $Url) {
        $warning=if($uri.Scheme -eq 'http'){'HTTP ist unverschlüsselt. Anmeldedaten und Sitzungsdaten könnten im Netzwerk mitgelesen oder verändert werden. Bei Zweifel Nein wählen und kein Passwort eingeben.'}else{'Bei einer Zertifikatswarnung abbrechen.'}
        $question="$summary`n`n$Url`n$warning`n`nDiese Adresse jetzt in einem eigenen privaten Firefox-Profil öffnen? Die Anmeldung bleibt bei dir. Nein lässt nur den lokalen Bericht geöffnet."
        $choice=[Windows.Forms.MessageBox]::Show($question,'Mistress · Sicherheitsfrage','YesNo','Warning','Button2')
        if ($choice -eq 'Yes') {
            $live=Join-Path $run "Vorschau-$Theme"
            New-MistressProfile $live $Url $styles[$Theme]
            $preview=Start-MistressBrowser $live @($Url)
            $preview.Dispose()
            Write-Host 'Vorschau gestartet. Zum Beenden das Vorschaufenster schließen.'
        } else {Write-Host 'Nur lokale Tests. Pi-hole wurde nicht geöffnet.'}
    }
    if($approved.Count -lt 3){Write-Warning 'Einzelne Designs haben nicht bestanden. Details stehen im Bericht.';exit 2}
} catch {
    $msg=$_.Exception.Message
    if ($run) { $msg+="`nArbeitsordner $run" }
    Write-Warning $msg
    [void][Windows.Forms.MessageBox]::Show($msg,'Mistress · Angehalten','OK','Warning')
    exit 1
}
