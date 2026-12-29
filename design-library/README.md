<div align="center">
<img src="adapters/github/mistress-banner.svg" width="100%" alt="Mistress" />

# Mistress Design Library · 0.1.0

[Project home](../README.md) · [Roadmap](../docs/ROADMAP.md) · [Architecture](../docs/ARCHITECTURE.md)
</div>

<img src="assets/art-wide.webp" width="650" alt="Lavender Art — a woman paints a luminous landscape in a dark industrial room." />

**Local first.** A cohesive visual identity for independent homeservers. All modules are optional and independent. The library leaves DNS rules, data access, container privileges and automation unchanged.

## Preview

Open `Vorschau.html` in a local browser. Switch between applications and the three themes. The preview uses example data and requires no connection to the homeserver, cookies, external fonts or external resources. Its design draws on the existing Lavender Art website while omitting personal information, the portrait and QR code.

| Theme | Purpose |
| --- | --- |
| Lavender Art | Original artwork, Obsidian, Lavender and Inter |
| Lavender Night | A calm, clear dark interface without artwork |
| Lavender Clear | Higher contrast and clearer card outlines without artwork. Accessibility certification has not been performed. |

### Design guidelines

- Obsidian #050409, surface #161020, Lavender #CAA8FF, Porcelain #FDF9FF, Mist #D8D0E5.
- Inter 100–900, local WOFF2 fonts and system font fallback. Card radius 20 px, interactive elements at least 44 px where practical.
- Green/mint indicates OK, amber indicates review, pink indicates an error and blue indicates information. Always accompany color with text or an icon. Distinguish active lights from warnings.
- Make actions possible without animation and respect reduced-motion preferences.
- Use artwork as a quiet background element with readable text on separate surfaces. Small mobile layouts use the portrait artwork.
- Keep private logs out of the design package. The design makes no external requests and needs no running timers, databases, API calls or additional containers.

## Modules and development status

**Development note · 29 December 2026.** Earlier Lavender themes were reported active in Home Assistant. The [Pi-hole Design Agent 0.4](agent/README.md) and its banner fallback are now included. Browser previews use synthetic examples. Each live adapter still needs checking against the target application. See the [roadmap](../docs/ROADMAP.md).

| Module | Included | Status |
| --- | --- | --- |
| Home Assistant | 3 YAML themes, local fonts and artwork | Configuration prepared. Verify on the target system. |
| Pi-hole 6 | [Design Agent 0.4](agent/README.md), Night, Clear and two Art layouts | Scoped browser userstyles. Test against the target web interface. |
| Jellyfin | `adapters/jellyfin/lavender-night.css` | Custom CSS for Jellyfin Web. Target version test pending. |
| GitHub | Neutral Mistress SVG and Markdown instructions | Static banner. Existing profile remains independent. |
| Web / document archive | `adapters/web/mistress.css` | Reusable presentation components. No document store or backend. |
| Shared foundation | `tokens.json`, `tokens.css`, `assets` | Central color and typography definitions. |

## Home Assistant — install additional themes

The existing Lavender Art, Lavender Night and Aubergine & Brass themes remain intact. The new variants are **MDL · Lavender Art**, **MDL · Lavender Night** and **MDL · Lavender Clear**.

Transfer the design library package to the Pi, extract it into a new directory and enter the directory containing `install-ha.py`. Back up the local Home Assistant configuration first.

On the Pi, after connecting via SSH:

```bash
python3 install-ha.py --config "$HOME/homeserver/homeassistant"
```

This previews the installation. If the paths and proposed changes are correct:

```bash
sudo python3 install-ha.py --config "$HOME/homeserver/homeassistant" --apply
docker exec homeassistant python -m homeassistant --script check_config --config /config
```

Adjust the example configuration path and container name to the actual installation. The existing configuration must already include `frontend: themes: !include_dir_merge_named themes` as properly indented YAML lines. The script adds new files, preserves unrelated files and verifies checksums. It does not restart Home Assistant. If validation reports an error, avoid activating the themes and remove the new files.

To use the custom font and mobile artwork, add `/local/mistress-design-v01/fonts.css` as a stylesheet under Settings → Dashboards → Resources, where this resource option is supported by the installed version. Otherwise the YAML color values work with the system font and wide artwork. In Developer Tools → Actions, run `frontend.reload_themes` (a Home Assistant action) and select the new theme in your profile. Keep the global theme unchanged for other people.

**Rollback.** Select the previous theme and remove the new stylesheet resource entry. Run `sudo python3 install-ha.py --config "$HOME/homeserver/homeassistant" --remove --apply`. The script removes only matching package files. Reload the themes. Existing themes remain intact.

Individual lights may still display their actual light color. Native Home Assistant cards vary. Theme variables do not change physical lighting.

## Pi-hole 6 — test in the browser

Start with the [offline Firefox check on Windows](agent/README.md#run-locally) to compare the three profiles using example data. The [Art banner](adapters/pi-hole/lavender-art-bildband.css) moves the artwork above opaque cards when a full background obscures the layout.

The documented Pi-hole 6 configuration interface offers predefined themes. The library supplies an **optional browser-local userstyle**, with no Docker mount or server patch. Start by selecting Midnight/Deep Midnight in Pi-hole so that unchanged elements remain dark. In Firefox, open Developer Tools → Style Editor and create a stylesheet. Paste the contents of `adapters/pi-hole/lavender-night.css`. Alternatively, use `adapters/pi-hole/lavender-art.css` with embedded backgrounds and no external image sources. Reload the page to undo this temporary test. An optional persistent userstyle extension scoped to the precise local Pi-hole admin URL requires additional browser permissions.

Before developing a server-side adapter, inspect the installed version, web files and existing Compose mounts. Any future adapter should be version-specific, read-only, reversible and installed separately from DNS/FTL. This package makes no web application modifications and does not restart Pi-hole.

## Jellyfin Web — Custom CSS

In Dashboard → Branding → Custom CSS, save a copy of the existing content first. Paste the contents of `adapters/jellyfin/lavender-night.css` or merge reviewed rules with existing custom CSS. Save and test the web client. Restore the previous content if problems occur. The CSS belongs in the settings field. Native clients, especially television apps, may ignore it. No external posters, fonts or scripts are needed. The theme uses Inter if installed on the client and falls back to the system font.

## Web and digital document archive

Include `adapters/web/mistress.css` using a relative path and preserve the directory structure. Example HTML:

```html
<link rel="stylesheet" href="adapters/web/mistress.css">
<main class="mistress-ui" data-mistress-mode="art">
  <section class="mistress-artwork mistress-card"><h1>My home</h1></section>
  <article class="mistress-card"><h2>Documents</h2><p>Local application</p></article>
</main>
```

The adapter provides the presentation layer. Secure authentication, permissions, remote access and backup require an actual application.

## Design changes and versioning

Edit `tokens.json` and run `python3 build.py`. This generates CSS, YAML and the self-contained preview. Keep templates distinct from generated adapters. The GitHub artwork is a separate static snapshot of the palette. Version suffixes allow parallel installations. Update the namespace for a new version before distributing it to existing systems.

## Resources and redistribution

The browser loads fonts and images as needed. The library has no continuously running agent or write interval. Package size differs from persistent RAM consumption. Image decoding and font processing temporarily use memory on the client. Lavender Night and Clear do not require artwork backgrounds.

Inter is bundled under the accompanying OFL license (`assets/OFL.txt`). The artwork provided by Kuri is included for this design. Verify permission for public redistribution, as no additional artwork license is implied. Replace artwork or names in a public or commercial distribution if needed. This package performs no automatic publication.

## References

- Home Assistant frontend: https://www.home-assistant.io/integrations/frontend/
- Home Assistant theme reload: https://www.home-assistant.io/actions/frontend.reload_themes/
- Pi-hole v6 configuration: https://docs.pi-hole.net/ftldns/configfile/
- Pi-hole Midnight selectors: https://github.com/pi-hole/web/blob/master/style/themes/default-dark.css
- Jellyfin CSS: https://jellyfin.org/docs/general/clients/css-customization/
- Jellyfin theme variables: https://github.com/jellyfin/jellyfin-web/blob/master/src/themes/_base/_theme.scss

Run `python3 test.py` with PyYAML, lxml and Node.js available. The optional browser checks use Playwright and the Chromium executable supplied in `CHROMIUM_BIN`. They exercise 45 preview states and eight Pi-hole sample layouts. See the [test results](TESTS.txt). The Windows Firefox agent and the live services have separate acceptance checks.
