# Pi-hole Design Agent 0.4

The [Windows agent](Mistress-PiHole-Agent.ps1) tests three Lavender profiles against a local [sample dashboard](dashboard.html). The source comes from the [design branch](https://github.com/Kurikatsume/mistress/tree/design/pi-hole-agent-v0.4/design-library/agent). It uses disposable Firefox test profiles and leaves Pi-hole, DNS and your usual browser profile unchanged.

## Run locally

Use a normal Windows account, PowerShell 7.2 or newer and a signed Mozilla Firefox installation under Program Files. Keep the whole design library together. From the repository root, run the following command.

```powershell
pwsh -NoProfile -File .\design-library\agent\Mistress-PiHole-Agent.ps1 -Offline
```

The agent checks five source hashes first. For each theme it captures a synthetic dashboard at 1280 × 800 and 390 × 844. Six markers check the palette, card and icon sizes, text overflow, contrast, icon spacing and orientation. For Art, a sample of saturated pixels provides a rough measure of artwork visibility. If either Art view fails, the agent retries with the banner layout. Only variants passing in both sizes are exported.

| Profile | Appearance | Browser CSS |
| --- | --- | --- |
| Art | Artwork behind translucent cards | [Original](../adapters/pi-hole/lavender-art.css) |
| Art · Bildband | Separate artwork strip above opaque cards | [Banner](../adapters/pi-hole/lavender-art-bildband.css) |
| Night | Dark violet with lavender accents | [Night](../adapters/pi-hole/lavender-night.css) |
| Clear | Black background and stronger borders | [Clear](../adapters/pi-hole/lavender-clear.css) |

## Read the result

Firefox opens `Ergebnis.html` in a new run directory under `%LOCALAPPDATA%\Mistress-PiHole-Agent`. The report includes screenshots of sample data. `Ergebnis.json` holds the measurements and `Verlauf.txt` records completed checks. The exported `Art.css` can contain either layout. Check the report for the selected variant.

- Exit 0 means all three profiles passed the local fixture.
- Exit 1 indicates an abort or failure of the requested profile.
- Exit 2 means the requested profile passed but another profile still needs review.

## Optional preview and cleanup

To preview one theme on a real device, replace `-Offline` with `-Url` followed by the full trusted private IPv4 URL ending in `/admin/`. Select `-Theme Art`, `-Theme Night` or `-Theme Clear`. Use trusted HTTPS. Stop on certificate warnings and keep credentials out of HTTP sessions. The agent asks before opening the approved profile, scopes its CSS to the supplied address and leaves sign-in to the operator. Restrict any manual userstyle to the same scope.

Close the report and preview windows before removing their run directory. Keep generated profiles and reports out of Git. The synthetic checks cannot establish compatibility with the actual Pi-hole version.

## Rebuilding the banner

From `design-library`, run `python3 build.py` and `python3 test.py`. The generator combines Night, [the banner rules](patch.css) and the existing wide and portrait WebP assets. Tests compare the result with the agent's fallback and check its five pinned inputs. Review any deliberate change to a pinned input before updating the hash in the PowerShell source.
