<div align="center">
<img src="adapters/github/mistress-banner.svg" width="100%" alt="Mistress" />

# Mistress Design Library · 0.1.0

[Projektstart](../README.md) · [Roadmap](../docs/ROADMAP.md) · [Architektur](../docs/ARCHITECTURE.md)
</div>

<img src="assets/art-wide.webp" width="650" alt="Lavender Art — eine Frau malt eine leuchtende Landschaft in einem dunklen Industrieraum." />


**Local first.** Eine zusammenhängende visuelle Identität für eigenständige Homeserver. Alle Module sind optional und unabhängig. Die Bibliothek ändert weder DNS-Regeln noch Datenzugriffe, Container-Rechte oder Automatik.

## Vorschau

`Vorschau.html` lokal im Browser öffnen. Anwendungen und drei Themes umschalten. Keine Verbindung zum Homeserver, keine Cookies, keine externen Fonts oder Ressourcen. Die Daten sind Beispiele. Das Design orientiert sich an der vorhandenen Lavender-Art-Webseite, ohne deren persönliche Angaben, Porträt oder QR-Code zu übernehmen.

| Theme | Zweck |
| --- | --- |
| Lavender Art | Originalgemälde, Obsidian, Lavender, Inter |
| Lavender Night | Ruhige, dunkle, klare Oberfläche ohne Artwork |
| Lavender Clear | Höherer Kontrast, klarere Kartenumrandungen, ohne Artwork; kein geprüfter Barrierefreiheitsstandard |

### Gestaltungsregeln

- Obsidian #050409, Oberfläche #161020, Lavender #CAA8FF, Porcelain #FDF9FF, Mist #D8D0E5.
- Inter 100–900, lokale WOFF2-Schriftdateien, System-Fallback. Kartenradius 20 px, interaktive Elemente möglichst mindestens 44 px.
- Grün/Mint = OK; Amber = prüfen; Rosa = Fehler; Blau = Information. Immer zusammen mit Text oder Icon. Aktive Leuchten nicht mit Warnungen verwechseln.
- Keine Animation als Voraussetzung für eine Aktion; reduzierte Bewegung berücksichtigen.
- Artwork als ruhige Bühne, nicht als Textuntergrund. Kleine mobile Ansichten nutzen die Hochformatfassung.
- Keine Logs mit privaten Daten im Designpaket, keine externen Requests im Design selbst. Keine laufenden Timer, Datenbanken, API-Aufrufe oder zusätzlichen Container.

## Ordner und Ausbaustufen

**Entwicklungsnotiz · 26.12.2026:** Auf dem Entwicklungssystem sind frühere Lavender-Art-Themes in Home Assistant bereits aktiv. Der Pi-hole-Browseragent hat die drei Designvarianten in einer separaten Vorschau getestet. Das ist keine Freigabe für einen serverseitigen Patch. Der hier versionierte Adapterstand und lokal weiterentwickelte Skripte sind nicht zwingend identisch. Siehe die [Roadmap](../docs/ROADMAP.md).

| Modul | Enthalten | Status |
| --- | --- | --- |
| Home Assistant | 3 YAML-Themes, lokale Fonts und Artwork | Konfiguration vorbereitet, Zielsystemtest offen |
| Pi-hole 6 | `adapters/pi-hole/lavender-night.css` | Experimenteller Browser-Userstyle (Night / Art); noch nicht auf deinem Container erprobt |
| Jellyfin | `adapters/jellyfin/lavender-night.css` | Custom CSS für Jellyfin Web; Test auf deiner Version offen |
| GitHub | Neutrales Mistress-SVG, Markdown-Anleitung | Statischer Banner; vorhandenes Profil unverändert |
| Web / Aktenschrank | `adapters/web/mistress.css` | Wiederverwendbare Komponenten; kein Dokumentenspeicher/Backend |
| Gemeinsame Basis | `tokens.json`, `tokens.css`, `assets` | Eine zentrale Farb- und Typografiedefinition |

## Home Assistant: Installation als zusätzliches Theme

Die vorhandenen Themes Lavender Art, Lavender Night und Aubergine & Brass werden nicht ersetzt. Neue Varianten heißen **MDL · Lavender Art**, **MDL · Lavender Night** und **MDL · Lavender Clear**.

Die ZIP auf den Pi übertragen, in einen neuen Ordner entpacken und in das Verzeichnis Mistress-Design-Library wechseln. Vorab lokales Backup der HA-Konfiguration erstellen.

Auf dem Pi, nachdem du per SSH verbunden bist:

```bash
python3 install-ha.py --config "$HOME/homeserver/homeassistant"
```

Das ist nur eine Vorschau. Wenn die Pfade stimmen:

```bash
sudo python3 install-ha.py --config "$HOME/homeserver/homeassistant" --apply
docker exec homeassistant python -m homeassistant --script check_config --config /config
```

Die Installation setzt voraus, dass `frontend: themes: !include_dir_merge_named themes` (als korrekt eingerückte YAML-Zeilen) bereits eingerichtet ist, wie in deiner bisherigen Installation. Das Skript ergänzt nur neue Dateien, überschreibt keine fremden Dateien und prüft Prüfsummen. Kein Neustart. Falls die Prüfung einen Fehler meldet, nicht aktivieren; die neuen Dateien wieder entfernen.

Für die eigene Schrift und das mobile Artwork unter Einstellungen → Dashboards → Ressourcen einmalig `/local/mistress-design-v01/fonts.css` als Stylesheet anlegen, sofern die installierte HA-Version diese Ressourcenauswahl anbietet. Falls nicht, funktionieren die YAML-Farbwerte mit Systemschrift und dem breiten Artwork. In Entwicklerwerkzeuge → Aktionen `frontend.reload_themes` ausführen (kein Bash-Befehl) und im eigenen Profil ein neues Theme wählen. Nicht global für alle Personen ändern.

**Rückbau:** Erst vorheriges Theme auswählen und den neuen Stylesheet-Ressourceneintrag löschen. Dann `sudo python3 install-ha.py --config "$HOME/homeserver/homeassistant" --remove --apply` ausführen. Das Skript entfernt nur dateiidentische Paketdateien. Themes erneut laden. Alte Themes bleiben erhalten.

Hinweis: Einzelne Lampen können weiterhin ihre tatsächliche Lichtfarbe anzeigen; native HA-Karten unterscheiden sich. Farbvariablen ändern keine physische Lichtfarbe.

## Pi-hole 6: sicherer Test ohne Servereingriff

Pi-hole 6 unterstützt nur fest definierte Themes per Einstellung. Einen offiziellen frei importierbaren CSS-Adapter gibt es in der dokumentierten Schnittstelle nicht. Deshalb liefert das Paket einen **optionalen, lokal begrenzten Userstyle**; noch kein Docker-Mount oder Patch. Bei Pi-hole zunächst Midnight/Deep Midnight auswählen, damit alle nicht überschriebenen Elemente dunkel bleiben. In Firefox Entwicklerwerkzeuge → Stilbearbeitung → neues Stylesheet legen; den Inhalt von `adapters/pi-hole/lavender-night.css` einfügen. Alternativ `adapters/pi-hole/lavender-art.css` mit eingebetteten Hintergrundbildern (keine externen Bildquellen). Der Test gilt nur für die aktuelle Seite und lässt sich mit Neuladen rückgängig machen. Eine dauerhaft installierte, auf die exakte lokale Pi-hole-Admin-URL begrenzte Userstyle-Erweiterung wäre optional, aber hat zusätzliche Browserberechtigungen; nicht für dieses Design erforderlich.

Vor einem serverseitigen Adapter erst die installierte Version, die Webdateien und den aktuellen Compose-Mount lesen. Der spätere Adapter müsste revisionsgebunden, schreibgeschützt, reversibel und getrennt von DNS/FTL installiert werden. Keine Modifikation der Web-App und kein Pi-hole-Neustart in diesem Paket.

## Jellyfin Web: offizielles Custom-CSS-Feld

Unter Dashboard → Branding → Custom CSS den bestehenden Inhalt zuerst als Kopie sichern. Inhalt von `adapters/jellyfin/lavender-night.css` einfügen (falls bereits eigenes CSS vorhanden ist, die Regeln nach Prüfung ergänzen), speichern, Webclient testen. Bei Problemen alten Inhalt zurücksetzen. Das CSS gehört in das Feld und nicht in die Shell. Native Clients, insbesondere TV-Apps, können es ignorieren. Keine externen Poster, Fonts oder Skripte nötig; verwendet Inter, wenn als Systemschrift auf dem Client installiert, ansonsten Systemschrift.

## Web und digitaler Aktenschrank

Für eigene Oberflächen `adapters/web/mistress.css` relativ einbinden und die ganze Ordnerstruktur erhalten. Beispiel-HTML:

```html
<link rel="stylesheet" href="adapters/web/mistress.css">
<main class="mistress-ui" data-mistress-mode="art">
  <section class="mistress-artwork mistress-card"><h1>Mein Zuhause</h1></section>
  <article class="mistress-card"><h2>Dokumente</h2><p>Lokale Anwendung</p></article>
</main>
```

Das ist ausschließlich Darstellung. Sichere Authentifizierung, Zugriffsrechte, Fernzugriff und Backup benötigen eine tatsächliche Anwendung.

## Designänderungen und Versionierung

`tokens.json` bearbeiten, `python3 build.py` ausführen. Generiert CSS, YAML und die eigenständige Vorschau. Die Template-Dateien nicht mit generierten Adaptern verwechseln. Die GitHub-Grafik ist eine separate statische Momentaufnahme der Palette. Dateinamen mit Versionssuffix ermöglichen parallele Installationen; bei einer neuen Version auch den Namespace ändern, bevor sie auf bestehende Systeme verteilt wird.

## Ressourcen & Weitergabe

Font und Bilder werden bei Bedarf durch den Browser geladen; kein laufender Agent und kein Schreibintervall. Die Größe des Pakets ist nicht gleich der dauerhaften RAM-Nutzung. Die Bilddekodierung und Schriftverarbeitung verbrauchen auf dem Endgerät vorübergehend Speicher. Lavender Night und Clear benötigen kein Artwork als Hintergrund.

Inter lokal mit mitgelieferter OFL-Lizenz (`assets/OFL.txt`). Die von Kuri bereitgestellten Bilder sind für diesen persönlichen Entwurf enthalten; überprüfen, ob eine öffentliche Weitergabe erlaubt ist. Keine Lizenz für das Artwork unterstellt. Bei einer öffentlichen oder kommerziellen Distribution Art und Namen nach Bedarf ersetzen. Keine automatische Veröffentlichung.

## Referenzen

- Home Assistant Frontend: https://www.home-assistant.io/integrations/frontend/
- Home Assistant Themes laden: https://www.home-assistant.io/actions/frontend.reload_themes/
- Pi-hole v6 Konfiguration: https://docs.pi-hole.net/ftldns/configfile/
- Pi-hole Midnight-Selektoren: https://github.com/pi-hole/web/blob/master/style/themes/default-dark.css
- Jellyfin CSS: https://jellyfin.org/docs/general/clients/css-customization/
- Jellyfin Theme-Variablen: https://github.com/jellyfin/jellyfin-web/blob/master/src/themes/_base/_theme.scss

Tests in der lokalen Entwicklungsumgebung prüfen die Theme-Syntax, Pfade, reproduzierbaren Build, Kontraste und Vorschau. Die Vorschau-Interaktion wurde in einem simulierten DOM getestet; ein echter Browser-Render-Test war in der Entwicklungsumgebung nicht verfügbar. Die Adapter sind bis zur Überprüfung auf den tatsächlich laufenden Versionen nicht vollständig abgenommen.
