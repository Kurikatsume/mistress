MISTRESS VOICE 0.8.1 · SECURITY & PORTABILITY

WINDOWS: DIREKTES UPGRADE VON 0.7 ODER 0.8
1. Mistress vollständig schließen (auch Mikrofon/Infobereich). ZIP vollständig entpacken.
2. START.cmd doppelklicken. Version, Datenträger, Ausgangshashes und Paket prüfen sich automatisch.
   UPDATE eingeben. Keine Administratorrechte, keine Downloads, keine Datenmigration.
3. VERIFY.cmd prüft die installierten Dateien und Metadaten.
4. Über die bisherige Desktop-Verknüpfung starten. HA-Token, private Daten,
   Modelle, Runtime, Wissen, Sprache, Router und Ollama bleiben erhalten.
5. TESTS.cmd für automatisierte Tests; LIVE-TEST.cmd für die beaufsichtigte
   Abnahme eines selbst gewählten unkritischen Lichts bei ausgeschaltetem Ollama.
6. ROLLBACK.cmd stellt den vorherigen Code und die Installationsmetadaten wieder her.
   Bei einer Fehlermeldung nicht erneut installieren oder alte Dateien überschreiben.
   Erst die Meldung lesen; eine unvollständige Transaktion kann per Rollback zurückgesetzt werden.
   Das Zurücksetzen betrifft ausschließlich die Anwendung, nicht Geräteaktionen im Haus.

SICHERHEIT
Home Assistant bleibt zentrale Geräteverwaltung. Mistress liest Assist-Freigaben
erneut vor jeder Aktion. Nur ein genau passendes Licht mit explizitem An/Aus
und übereinstimmenden Erkennungen darf direkt geschaltet werden. Lichtnamen oder
Räume mit mehreren Treffern, Szenen, Skripte und Buttons brauchen Bestätigung
am Bildschirm. Freigabe und eindeutiges Ziel werden vor Direktaufruf erneut geprüft.
Bei fehlender Bestätigung oder Fehler kein automatischer Wiederholungsversuch.
Auch freigegebene PC-Programmstarts per Wake benötigen eine Bestätigung.
Privatsitzung und privates Wissen sperren Gerätebefehle. Kein LLM für diese Befehle.
Die vorhandene HA-HTTP-Ausnahme bleibt bestehen. Sie ist kein sicherer Transport.
HTTPS mit Zertifikatsprüfung und ein getrenntes Konto sind empfohlen. Assist-
Freigaben begrenzen diesen Client, ein HA-Admin-Token bleibt weitreichend.
Native bestätigte HA-Aktionen können HA-Automationen auslösen; HA selbst kontrolliert
deren tatsächliche Zielmenge. Wake erkennt keine Sprecheridentität.

LINUX / PORTABLER CLIENT
Python 3.11+ (nur Standardbibliothek, kein Ollama, kein Docker nötig):
  ./START-LINUX.sh --url https://<HA-Adresse>
  ./START-LINUX.sh --url https://<HA-Adresse> --light "Leselicht an"
Das Token wird verdeckt im Terminal eingegeben und nicht gespeichert.
Nur HTTPS mit gültigem Zertifikat, lesendes Inventar oder explizit bestätigtes
Einzellicht. Keine automatische Übernahme von Windows-DPAPI-Token oder privaten
Daten. Die vollständige GUI, Whisper-/Vosk-Audio, TTS, PC-Programmlauncher und
Ollama-Lifecycle sind noch nicht auf Linux migriert. Der Windows-Upgrader läuft
ausschließlich auf Windows.

ABNAHME UND SICHERUNG
Details in SECURITY-REVIEW.md und TESTERGEBNIS.txt. Testfixtures sind synthetisch.
Die Testergebnisse stammen aus einer isolierten Linux-Entwicklungsumgebung;
Windows, tatsächliche Audiohardware, HA-Geräte und Linux-Liveverbindung bleiben offen.
Das Paket ändert keine Backup-Jobs, Docker-Container, HA-Freigaben oder Routerdaten.
