# Sicherheitsprüfung · Mistress Voice 0.8.1

## Änderungen in diesem Paket

| Priorität | Befund | Maßnahme |
|---|---|---|
| P0 | Wake konnte native HA-Befehle ohne Bestätigung auslösen. | Nur eindeutiges Einzellicht und konsistentes An/Aus in beiden Erkennungen direkt; sonst Bildschirmbestätigung. |
| P0 | Sprachziel kann sich zwischen Synchronisation und Ausführung ändern. | Frische Freigaben, Zielabgleich vor der Aktion, Zustandsprüfung ohne Schreibwiederholung. |
| P1 | Freigegebene PC-Programme wurden bei Wake direkt gestartet. | Erkennungsübereinstimmung plus Bildschirmbestätigung. |
| P1 | Privatsitzung konnte bei Wake die GUI-Sperre umgehen. | Derselbe Schutz gilt für Wake und manuelle Eingabe. |
| P1 | Persönliche Angaben standen in Prompt und Testdaten. | Generische Systemrolle und synthetische Fixtures. |
| P1 | Versionsabweichungen konnten zu unvollständigen Upgrades führen. | Direkter, vollständiger Codeabgleich für 0.7/0.8, Hashmanifest, Sicherung und Rollback. |

## Weiterer Maßnahmenplan

- P0 · Git-Privatsphäre: Alte Commits, zusätzliche Branches, alte Klone und Git-Caches
  können persönliche Informationen enthalten. Alte Git-Self-Backup-Aufgabe und
  Process-Center-Tray vor weiterer Veröffentlichung pausieren. Restic bleibt aktiv.
  Quellcode separat exportieren, private Konfiguration und Screenshots ausschließen.
- P0 · Home Assistant: dediziertes Konto mit minimalen Rechte, HTTPS ohne Ausnahmen
  als Ziel. Bestehende HTTP-Freigabe ist ein Restrisiko. Ein Admin-Token ist kein
  Capability-Token. Kritische Schalter, Schlösser und Skripte aus Assist entfernen,
  wenn ihre Freigabe nicht ausdrücklich gewünscht ist. Kein Sprecheridentitätsnachweis.
- P0 · Wiederherstellung: Offline-Backup mit getrenntem Schlüssel, Restore auf
  isoliertem Gerät, Original unverändert, Netzwerk-/IP-Konflikte verhindern.
  Containerdaten und DB konsistent sichern, keine Wiederherstellung unmittelbar ins Live-Netz.
- P1 · Supply Chain: feste Image-Digests und Paket-/Modell-Hashes, SBOM, verifizierte
  Upstream-Veröffentlichungen, gestufte Updates und Rückrollpfad. Docker bleibt eine
  gemeinsame Abhängigkeit. Offline-Recovery außerhalb des betroffenen Stacks vorhalten.
  Keine vollständige CVE- oder Abhängigkeitsprüfung in diesem Upgrade.
- P1 · Netzwerk: Tailscale-Zugriffe auf einzelne Dienste und Nutzer begrenzen,
  MFA und Schlüsselrotation, keine ungeprüften Portfreigaben, getrennte IoT-Zonen
  unter Berücksichtigung von Matter/mDNS, keine automatische Firewall-Änderung.
- P1 · Lokale Geheimnisse: DPAPI an Windows-Konto gebunden. Verschlüsselte
  Datenträger und separat gelagerter Recovery-Zugang; keine Secrets in Berichten.
  Token für einen anderen Rechner neu anlegen, keine Entschlüsselung erzwingen.
- P1 · KI und Retrieval: Quellen, ZIM-Dateien und lokale Dokumente sind Daten,
  keine Anweisungen. Keine Toolrechte aus LLM-Antworten ableiten. Explizite externe
  Freigabe beibehalten, Datenminimierung, private und öffentliche Bestände trennen.
- P2 · Bedienbarkeit: Wahre Heartbeat-Frische mit Ablaufzeit statt bloß vorhandener
  Schaltflächen, sichtbarer Mikrofonstatus, manuelle Gerätebedienung ohne PC/LLM.
- P2 · Linux: vollständige GUI, TTS, Mikrofon und Runtime-Adapter noch portieren und
  auf einer echten Linux-Installation testen. Keine Plattformabhängigkeit im Kern.

## Abnahme auf dem Zielgerät

1. VERIFY.cmd erfolgreich. Alte Daten, Modellwahl und bestehendes HA-Konto vorhanden.
2. Ollama beenden. Native Assist-Liste lesen. Kein Gerät wird dabei geändert.
3. Harmlose Testlampe mit eindeutiger HA-Bezeichnung an/aus, Zustand und Antwort prüfen.
4. Mehrdeutigen Namen, widersprüchliches An/Aus und nicht erkannte Sprache testen.
   Kein unbeaufsichtigter Schaltbefehl. Buttons/Skripte nur nach Bildschirmbestätigung.
5. Privatmodus, Sprache stoppen, X schließen, Mikrofonstatus, Cloud-Ablehnung prüfen.
6. ROLLBACK.cmd auf Wunsch abnehmen; bei Bedarf erneut installieren.
7. HA bei ausgeschaltetem PC bedienen; separaten Backup-Restore und Linux-HTTPS prüfen.

Diese Prüfung ist ein begrenztes Code- und Architekturreview. Sie bescheinigt
keine vollständige Sicherheit des Systems, keine Gerätefreigaben und keinen Livebetrieb.
