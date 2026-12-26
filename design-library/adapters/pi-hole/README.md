# Lavender für Pi-hole

Gesicherter Stand vom 26. Dezember 2026 für den [Mistress Design-Agenten 0.4](../../agent/README.md).

| Profil | Ansicht | CSS |
| --- | --- | --- |
| Lavender Art | Gemälde hinter leicht durchscheinenden Karten | [lavender-art.css](lavender-art.css) |
| Lavender Art · Bildband | Gemälde als schmaler Streifen über deckenden Karten | [lavender-art-bildband.css](lavender-art-bildband.css) |
| Lavender Night | Dunkles Violett und Lavendel ohne Bild | [lavender-night.css](lavender-night.css) |
| Lavender Clear | Schwarzer Hintergrund mit helleren Konturen ohne Bild | [lavender-clear.css](lavender-clear.css) |

## Die eigene Ansicht wiederfinden

Im lokalen Bericht `Ergebnis.html` steht bei erfolgreicher Art-Prüfung entweder **Art / Original** oder **Art / Bildband**. Der Agent speichert beide möglichen Ergebnisse unter dem lokalen Namen `Art.css`. Im Repository haben sie zur Unterscheidung eigene Dateinamen. Beide enthalten das Bild für Quer- und Hochformat. Die vier Dateien laden keine externen Bilder oder Schriften nach.

## Erneut verwenden

Den kompletten Zweig auschecken und der [Anleitung des Agenten](../../agent/README.md) folgen. Er prüft die drei Profile und erprobt bei Bedarf die Bildband-Variante. Für diese Variante erstellt er die CSS-Regeln aus Night, [patch.css](../../agent/patch.css) und den beiden eingebetteten Bildern aus Art. Die hier gespeicherte Bildband-Datei ist eine eigenständige Kopie dieses Ergebnisses. Bei späteren Änderungen der Quellen muss sie neu erzeugt werden.

Die CSS-Dateien enthalten reine Gestaltungsregeln. Der Agent beschränkt die Vorschau auf die angegebene Pi-hole-Adresse unter `/admin/` in einem separaten Firefox-Profil. Bei manueller Verwendung ebenfalls auf diese Adresse begrenzen. Keine der Dateien als globalen Browserstil aktivieren.

## Prüfsummen

SHA-256 der gespeicherten CSS-Dateien mit UTF-8 und LF-Zeilenenden

```text
1775601d110bd1b1d43e67d9cb97c2ea5ca30b07aacb3d60d51bf00877e260e4  lavender-art.css
fc724686a5ccd51755fd3de16a90c86c06d574701832c20a3deabb89e6bc3d1c  lavender-night.css
beae7498092fe9a11b4f95122a584ae51237db1e48db0018ea9efb51ee6ae66a  lavender-clear.css
ec2adda6a5c907f1c112c9e2e4627a85c282da87cc38728b5b32e41642c6a22f  lavender-art-bildband.css
```
