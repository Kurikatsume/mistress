# Mistress — Entwicklungsstand 26.12.2026

Local first · Queer · Autonomous

## Zweck und Status
Lokale, modulare Infrastruktur für DNS, Smart Home, Datensicherung und später lokale KI. Diese Bestandsaufnahme dokumentiert den berichteten Entwicklungsstand; sie ist kein vollständiger Quellcode-Snapshot und keine erneute Prüfung der laufenden Systeme.

| Modul | Stand | Nachweis / Grenze |
|---|---|---|
| Core | 1.4.1 | Health, Memory, Notifications; CLI-Versionsanzeige noch prüfen |
| Analytics | 1.4.0 | Deskriptive 24h-Statistik; keine Prognose |
| HA Export | 1.3.2 | Read-only JSON, Frischeprüfung |
| Backup | 1.3.3 | SQLite-Snapshot getestet; vollständiger Restore offen |
| Communication Center | 1.4.1 | HA-Ansicht und Nachrichtenexport eingerichtet |
| Design Library | 0.1 | Bereits im Repository; Live-Adapter teilweise offen |
| Media | 0.4 | Installer meldet installiert; Darstellung noch prüfen |
| Windows Process Agent | 0.1 | Laufend laut Nutzerbericht; Windows-Test nicht unabhängig erfolgt |

## Architektur und Betrieb
- Raspberry Pi mit Debian, Docker Compose, Pi-hole, Unbound, Home Assistant, Matter, Jellyfin; Snowflake separat.
- DNS lokal rekursiv, Dual Stack; Firewall als eigene nftables-Tabelle. Keine globale Regelwerkslöschung beim Reload.
- Agent als eigener unprivilegierter Benutzer; Programmcode root-owned. Root-Collector liefert begrenzte Docker-Statusinformationen; Agent hat keinen Docker-Socket.
- Health/Export in RAM unter `/run/mistress-ram` und `/run/mistress-export`; persistente SQLite-Daten unter `/var/lib/mistress-agent`. HA liest Export über read-only Mount. Health/Watchdog/Export über systemd-Timer.
- HA Recorder schließt Agent-Sensoren aus; SD-Schreiblast durch längere Intervalle, RAM-Journal und begrenzte Logs reduziert.
- Backup auf Windows-SMB mit separatem Konto, verschlüsseltem Transport und eingeschränkter Firewall. Archive selbst enthalten sensible Daten und sind nicht automatisch verschlüsselt. Wiederherstellung und unabhängige Offline-Sicherung bleiben Pflicht.

## Sicherheitsprioritäten
1. Root-Backup darf keine vom Agenten manipulierbaren Lockdateien oder Symlinks privilegiert öffnen. Snapshot als Agent-Benutzer in isolierter Ablage erstellen; Archivierung ohne Dereferenzierung. Bestehende Implementierung vor weiterer Verteilung korrigieren.
2. Restore-Test, Neustarttest der RAM-Verzeichnisse und externe Firewall-Prüfung durchführen.
3. Keine automatische Reparatur, keine externen KI-Aufrufe und keine zentrale Bewohnerüberwachung ohne ausdrückliche Zustimmung.
4. Keine echten Konfigurationen, Datenbanken, Schlüssel, Tokens, Geräte-IDs, privaten Dateien oder Backup-Archive in Git. Nur geprüfte Quellen und synthetische Vorlagen.

## Design
Lavender Art, Lavender Night und Lavender Clear; zentrale Tokens, lokale Assets, Lucide-Icons. Home Assistant Media 0.4 soll die acht Root-Kacheln ersetzen, ohne Navigation oder Unterordner zu verändern. Visuelle Prüfung und Prüfung auf Originalsymbol-Flackern offen. Pi-hole- und Jellyfin-Adapter vor Live-Einsatz testen.

## Windows Process Agent 0.1
Quellcode: `windows/process-agent/Mistress-Process-Agent.ps1`.
Windows PowerShell 5.1 / WinForms, Benutzer-Autostart, Tray, Mutex, 5-Sekunden-Abfrage von Robocopy via CIM. Anzeige von Laufzeit und Prozess-Schreib-I/O; Warnung bei festen Laufwerken unter 10 GiB. Keine belastbare Restzeit, keine Unterdrückung fremder Konsolenausgaben, keine automatische Kopiersteuerung. Schreib-I/O ist nicht identisch mit tatsächlich kopierten Nutzdaten. Installation mit `-Install`, Autostart entfernen mit `-Uninstall` und Agent über Tray beenden.

## Datenmigration — Betriebsplan, keine Softwarefreigabe
- LIVE bleibt maßgeblich; absichtlich gelöschte Dateien nicht blind wiederherstellen.
- OneDrive und KuriDrive: 98.208 Dateien inhaltlich verifiziert (SHA256 einschließlich Nachprüfung langer Pfade); keine ACL-/ADS-Prüfung.
- Temporäres Ziel H: vollgelaufen; zusätzliche Kopien können unvollständig sein. Keine Löschungen bis zur Verifikation. Auslagerung von rund 172 GiB nach C: geplant/gestartet, Abschluss nicht bestätigt.
- Vor jeder Übertragung Quellumfang, Zielkapazität und Reserve prüfen; danach Inhaltsprüfung. Historische Versionen separat sichern, erst dann LIVE-Backup aktualisieren. Externe Sicherung noch prüfen.
- Keine Spiegelung mit Löschoption ohne geprüfte Löschliste und unabhängige Sicherung.

## Nächste Schritte
- P0: Speicherplatz wiederherstellen, Kopierfehler prüfen, Backup-Sicherheit korrigieren.
- P1: Process Agent mit explizitem Jobmanifest (Gesamtbytes, erledigte Bytes, Fehler), geglätteter ETA und kompaktem Robocopy-Wrapper; keine erfundenen Prozentwerte. SHA256/Backup über dasselbe Fortschrittsprotokoll anbinden.
- P1: Media 0.4 visuell prüfen; Installer und Agent-Module als geprüfte Quellen versionieren.
- P2: Update-Prüfung und zustimmungspflichtige Reparatur; reproduzierbare Installation und Rollback für getrennte Haushalte.
- P3: Lokale KI optional, getrennte Berechtigungen, externe API nur opt-in.

## Repository-Sicherung
Dieser Checkpoint enthält Dokumentation und den verfügbaren Windows-Agent-Quellcode. Die tatsächlich installierten Linux-Module, Media-Installer und Dienstdefinitionen müssen separat aus geprüften Quellen exportiert werden. Bereits vorhandene Repository-Dateien bleiben unverändert. Kein vollständiger Backup-Ersatz.
