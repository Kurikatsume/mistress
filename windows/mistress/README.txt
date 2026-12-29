MISTRESS 0.6 – COMPUTER / AMBIENT INTELLIGENCE
Windows, bestehende Unified-Installation 0.5.1 erforderlich.

START
1. Mistress vollständig schließen (auch im Infobereich).
2. ZIP vollständig entpacken. START.cmd doppelklicken, UPDATE eingeben.
3. Der Installer prüft Code-Hashes und Datenträger, sichert Code und
   Konfiguration, installiert und prüft die tatsächlichen Dateihashes.
4. Danach DOWNLOAD eingeben, wenn du Vosk, Infobereich-Unterstützung
   und das deutsche Modell einmalig laden möchtest. Die Pakete werden
   separat unter Runtime\WakeDeps abgelegt, ohne vorhandene Pakete
   des Voice-Runtime zu aktualisieren. srt benötigt ggf. einen Paketbuild.
   Vosk-Modell: E:\Mistress-Modelle\Vosk (außerhalb der App-Sicherung).
   Falls der Download scheitert, bleibt v0.6 installiert; WAKE-SETUP.cmd
   nach Schließen von Mistress erneut ausführen.
5. Über die bisherige Desktop-Verknüpfung starten. Fenstertitel 0.6.
6. Einstellungen: Mikrofon RODE auswählen. Im Gespräch auf
   "Computer aktivieren" klicken. Freigabedialog bewusst bestätigen.
   Persönliche Nutzung separat für diese Sitzung freigeben, falls gewünscht.
7. Sprich "Computer, wie spät ist es?" oder zuerst "Computer", dann
   innerhalb von acht Sekunden den Befehl. Die Erkennung benutzt Vosk lokal.
   "Infobereich" minimiert Mistress; Menü dort: Öffnen, Mikrofon aus,
   Vorlesen stoppen, Beenden. X beendet weiterhin die Anwendung.
   Nach Neustart ist das Mikrofon aus; kein automatischer Windows-Start.

HOME ASSISTANT (vorhandene Schnittstelle)
Unter Einstellungen > Home Assistant und Programme freigeben:
1 = Adresse und langlebigen Zugriffstoken hinterlegen (nicht in Chat).
Nur die tatsächliche, vertrauenswürdige HA-Adresse verwenden. HTTPS bevorzugt.
2 = je freigegebene Lampe exakte light.*-Entität und Alias hinterlegen.
Empfohlen: Alias "küche" oder "küchenlicht" und "fernsehlicht".
Bestehende Freigaben bleiben erhalten; bereits konfigurierte Verbindung
nicht erneut einrichten, da das Neuanlegen der Verbindung die Lichtliste leert.
Test: "Computer, Licht Küche an", danach "Computer, Licht Küche aus".
Nur eindeutig erkannte und bereits freigegebene Befehle werden ohne
weitere Bildschirmbestätigung ausgeführt. Kein Toggle bei "Licht Küche".
Keine Steckdosen, Schlösser, Shell-Befehle oder beliebige LLM-Aktionen.
Achtung: Andere Personen und Medien können Sprachbefehle auslösen.
Keine Sprecheridentifikation. Mikrofon aus oder physisch abziehen, wenn
du diese Funktion nicht verwenden willst.

OPTIONALE RÜCKVERBINDUNG / DASHBOARD
In HA: Einstellungen > Geräte & Dienste > Helfer > Helfer erstellen.
Erstelle Text-Helfer "Mistress Status" (input_text.mistress_status)
und Schaltflächen-Helfer "Mistress Ruhe" (input_button.mistress_ruhe).
Prüfe die exakten Entitäts-IDs. Kein YAML der Serverkonfiguration ändern.
Im Mistress-Einstellungsbereich "Home Assistant: Rückverbindung aktivieren".
Die Datei HA-DASHBOARD.yaml kann als manuelle Dashboard-Karte verwendet
werden. Nur generischer Betriebsstatus und Ruhe-Knopf; kein Fernstart,
keine privaten Texte, keine Audiodaten. Abfrage etwa alle 5 Sekunden.
Status ist keine garantierte Live-Anzeige: bei PC-Absturz oder Verbindungs-
verlust kann der letzte Status stehen bleiben. Helfer und Karte optional.
Keine HA-Installation und keine bestehenden Automationen werden verändert.

ABNAHME
- Computer, wie spät ist es? Kein Start von Qwen erforderlich.
- Computer, Licht Küche an/aus: tatsächlichen Lampenzustand prüfen.
- Computer, Licht Küche: Nachfrage, keine Aktion.
- Computer, öffne Firefox: nur wenn als Programm freigegeben.
- Computer, denk nach, warum ist Schlaf wichtig?
  Für explizite Denkfragen wird bei Bedarf Whisper zur Verfeinerung
  eingesetzt; Qwen wird erst dann gestartet. Wissensrecherche nutzt
  das ausgewählte Profil (strenges Profil kann ohne LLM arbeiten).
- Computer, persönlich, ...: nur mit einmaliger Sitzungsfreigabe und
  eingerichtetem persönlichem Profil.
- Computer, Ruhe während des Vorlesens testen; auch Stopp-Taste verwenden.
  Während einer laufenden Anfrage sind neue Sprachaktionen gesperrt.
  Der Ruhe-Knopf stoppt die Sprachausgabe, nicht die laufende KI-Rechnung.
- Mikrofon aus, USB abziehen, Fenster schließen, erneut starten.
- Infobereich testen. Bei Windows-Schlaf oder beendetem Programm kein Dienst.
- Ollama: nach letzter Antwort ca. zwei Minuten bis zur Entladung des Modells
  beachten; Prozess kann noch laufen. Externe Ollama-Instanzen bleiben unberührt.
- Optional HA-Dashboard: Status beobachten, Ruhe drücken.
- VERIFY.cmd bei geschlossenem Mistress ausführen.
- Bei Fehler: ROLLBACK.cmd, ROLLBACK eingeben. Code wird auf 0.5.1
  zurückgesetzt; Modelle, Daten, Gerätekonfiguration und zusätzliche
  Wake-Pakete bleiben erhalten. Keine Löschung privater Daten.

Datenschutz: keine Audioaufzeichnung auf Datenträger, kein Cloud-Routing
über die Wake-Funktion. Die bestehende manuell freizugebende Cloud-Funktion
bleibt wie zuvor verfügbar. Kein GitHub-Push. Keine Änderungen am Auditor.
Vosk verarbeitet im Bereitschaftsmodus laufend Audio im RAM; Erkennung ist
kein garantierter Wake-Word-Detektor. Tatsächliche Fehltrigger, Mikrofon,
Akustik, Windows-Paketdownload, GPU und HA-Verbindung sind vor Ort zu testen.
