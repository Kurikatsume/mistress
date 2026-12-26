# Mistress · Pi-hole Design Agent 0.4

Der Agent prüft Art, Night und Clear in Firefox unter Windows. Ein Aufruf entspricht einem Durchlauf. Er benötigt PowerShell 7.2 oder neuer und Firefox von Mozilla im Windows-Programmordner. Verwende ein normales Benutzerkonto.

## Start aus dem Repository

Im Stammverzeichnis des ausgecheckten Zweigs starten.

```powershell
pwsh -NoProfile -ExecutionPolicy RemoteSigned -File .\design-library\agent\Mistress-PiHole-Agent.ps1 -Offline
```

Der Schalter `-Offline` lässt den Bericht als letzten Schritt geöffnet. Für eine optionale Vorschau auf einem echten Gerät kann man stattdessen `-Url` mit der vollständigen lokalen Adresse und abschließendem `/admin/` angeben. Zulässig sind HTTP und HTTPS mit privater IPv4-Adresse. Die Vorschau verwendet Art, alternativ `-Theme Night` oder `-Theme Clear`. Akzeptiere die Sicherheitsfrage nur für eine überprüfte Adresse. Bei unverschlüsseltem HTTP können im Netz Anmeldedaten offengelegt werden. Eine bereits eingerichtete, vertrauenswürdige HTTPS-Verbindung ist vorzuziehen.

Die portable Ausgabe enthält die gleichen Eingaben direkt im Skript. Ein Git-Checkout und ein GitHub-Zugang werden dort nicht benötigt. Wer die Repository-Fassung nutzt, benötigt den gesamten Ordner design-library. Änderungen an den drei Quell-CSS-Dateien, der Testseite oder der Korrektur lösen eine Prüfsummenwarnung aus. Nach einer bewussten Änderung die Inhalte prüfen, bevor die Prüfsummen im Quellcode aktualisiert werden.

## Prüfverfahren

Pro Design öffnet Firefox zwei lokale Testseiten mit fiktiven Werten, 1280 × 800 und 390 × 844. Die HTML-Datei misst Palette, Kartenradius und Symbolgröße, Textüberlauf, rechnerischen Kontrast auf den Karten, Symbolabstände und Ausrichtung. Die sechs Farbmarken im Screenshot werden mit PowerShell ausgewertet. Für Art prüft das Programm außerdem den Anteil farbintensiver Pixel im oberen Ausschnitt. Bei einem Fehler in Art probiert es einmal ein eigenes Bildband mit deckenden Karten. Die 13-Prozent-Schwelle ist eine Heuristik und keine Bilderkennung. Nur beidseitig bestandene Varianten werden als eigenständige CSS-Dateien exportiert.

Firefox zeigt den lokalen Bericht an. Erst nach Freigabe öffnet das Programm die gewählte Variante in einem eigenen privaten Firefox-Profil, begrenzt auf die angegebene Adresse. Das Skript liest keine Anmeldedaten, protokolliert keine DNS-Abfragen und fotografiert ausschließlich die Testseiten. Es steuert weder die Anmeldung noch das echte Dashboard. Die Klassen der Testseite bilden exemplarisch Teile von Pi-hole ab. Browser, Zertifikatsprüfung und Windows können eigene Netzwerkdienste nutzen.

## Dateien und Rückbau

Ergebnisse liegen pro Lauf unter `%LOCALAPPDATA%\Mistress-PiHole-Agent` in einem neuen Unterordner. Ergebnis.html zeigt die Bilder, Ergebnis.json enthält die Messwerte und Verlauf.txt die abgeschlossenen Einzeltests. Der Agent entfernt lediglich seine frisch erzeugten temporären Testprofile nach Abschluss der jeweiligen Aufnahme. Die Profile für den Bericht und die Vorschau bleiben im Laufordner. Nach dem Schließen dieser Fenster kann dieser Ordner bei Bedarf vollständig entfernt werden. Andere Firefox-Profile und die Serverkonfiguration bleiben unverändert.

Der Rückgabecode 0 bedeutet, dass alle drei Entwürfe die lokalen Tests bestanden haben. 1 meldet einen Abbruch oder eine unbestätigte Zielvariante. 2 bedeutet, dass die Zielvariante bestanden hat, aber mindestens eine andere Variante offen ist. Das Öffnen der echten Weboberfläche bleibt in allen Fällen freiwillig.
