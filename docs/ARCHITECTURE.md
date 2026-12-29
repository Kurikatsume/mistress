<div align="center">
<img src="../design-library/adapters/github/mistress-banner.svg" width="100%" alt="Mistress" />

# Architecture & autonomy

[Home](../README.md) · [Roadmap](ROADMAP.md) · [Development checkpoint](DEVELOPMENT-2026-12-29.md)
</div>

Mistress is a collection of local modules. Each has a bounded responsibility. It is not a single privileged process with unrestricted access to the household.

## Layers

| Layer | Responsibility | Status |
| :--- | :--- | :--- |
| Shared knowledge | Version-controlled code, design tokens, documentation | Repository exists; source coverage incomplete |
| Community | Exchange documentation and provide consent-based assistance | Vision |
| Household | Raspberry Pi 4 / Debian, containerized services, local network and backup | Base services reported running. Cloud and archive storage recovery pending. |
| Observation | Health, network inventory, backups and process progress | Separate prototypes |
| Presentation | Home Assistant dashboard, notification center, Windows process center | Partial integration |
| Individual | Device and user preferences, local interfaces, permissions | In development |
| Desktop compute | Local voice, search, optional inference and approved actions | Windows inference demonstrated. The 0.6 upgrade is in Git. Live integration tests remain open. |

## Current and intended data flow

```mermaid
flowchart TD
    G["Shared knowledge / Git repository"] -. "reviewed code and docs only" .-> H["Independent household"]
    H --> S["Local server and services"]
    S --> A["Health and backup status"]
    S --> N["Network audit (read-only)"]
    W["Windows jobs"] --> P["Process Center"]
    A --> D["Home Assistant dashboard / messages"]
    N -. "sanitized summary — planned" .-> D
    D --> U["Individual interface"]
    P --> U
    U --> V["Windows desktop · 0.6 upgrade"]
    V --> R["Local intent router"]
    R --> K["Selected knowledge and optional local model"]
    R --> A1["Allowlisted actions"]
    A1 --> L["Approved lights and programs"]
    V <-->|"Optional status and speech stop"| D
```

Solid lines show reported local relationships or paths implemented in source. Dotted lines indicate planned integrations or sharing boundaries. The desktop paths still need live acceptance.

## Trust boundaries

- Core agent runs as an unprivileged user. Privileged collectors and backup operations remain separate; review their filesystem permissions and input validation before distributing them.
- Network agent 0.2 currently runs under a local Linux user. It reads permitted router actions through HTTPS with a pinned certificate. A first-use pin is not independent proof of router identity.
- Network reports and router credentials stay in a private local state/configuration directory. Credentials require protection beyond file permissions if the threat model includes access as that user or root.
- A network check cannot prove the absence of vulnerabilities or all external exposure. Unknown or partial checks must remain visible.
- Home Assistant should receive only the minimal non-sensitive summary, with an explicit stale/unknown state. Network summary integration is planned, not installed.
- Windows task progress is separate from network management and firewall control; a process counter alone cannot determine remaining work.
- Git is for reviewed source, synthetic configuration templates and documentation. It is neither the credential store nor a full data backup.

## Storage and recovery boundaries

The development installation encountered an external storage interruption. Core state was recovered to SD storage and dependent cloud containers remained stopped. The replacement SSD must be validated before migration. Keep all existing recovery copies until the database and application data are independently restorable.

Optional storage should have explicit mount and identity checks. Treat missing storage as a visible unavailable state. Keep temporary telemetry in RAM where appropriate and retain historical records at bounded intervals. Local monitoring must remain useful when optional services are unavailable, with safe restart behavior and measurable overhead. See the [recovery assessment](DEVELOPMENT-2026-12-28.md#reliability-lessons-from-storage-recovery).

## Windows desktop and optional AI

The Raspberry Pi supplies always-on services. The Windows desktop provides the [0.6 upgrade](DEVELOPMENT-2026-12-29.md#mistress-06--ambient-intelligence) on demand. DNS, manual lights and basic home automation must remain usable with the desktop off.

- **Voice.** The microphone starts off. After opt-in, local Vosk processes a bounded stream in memory. “Computer” activates recognition for anyone within earshot. Personal voice use requires additional session consent.
- **Actions.** The router separates direct commands from model requests. The [action engine](../windows/mistress/App/action_engine.py) checks approved light entities and program hashes. It checks light state after a command and reports unconfirmed results. The model has no authority to run shell commands or control devices.
- **Knowledge.** [Search and memory](KNOWLEDGE-MEMORY.md) use separate private and public stores. Profiles select sources. Explicit reasoning can use local Whisper and on-demand Ollama. External inference requires separate, per-request approval outside the voice listener.
- **Home Assistant.** The optional [bridge](../windows/mistress/App/ha_bridge.py) sends generic status and reads a speech-stop button. It cannot turn on the microphone. The last status can outlive a disconnected desktop. Keep the inference API private.

A Linux live-USB comparison and shared model storage remain proposals. Verify backups, filesystem access and compatible runtimes before selecting a permanent layout.

Active service data should reside on a reliable Linux filesystem with verified mounts and independent backups. Portable encrypted exports are a separate recovery layer, not a substitute for application-consistent database backups. Storage failure must not silently redirect writes to an empty mount point.

## Design as infrastructure

Lavender Art uses the shared [design tokens](../design-library/tokens.json), local fonts and locally stored artwork. Art, Night and Clear are interchangeable presentation choices. Themes never grant permissions or modify device state.

<img src="../design-library/assets/art-wide.webp" width="650" alt="Lavender Art: an industrial interior transformed by a painted landscape." />

**We share knowledge, not control over each other's data.**
