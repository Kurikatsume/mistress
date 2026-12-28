<div align="center">
<img src="../design-library/adapters/github/mistress-banner.svg" width="100%" alt="Mistress" />

# Architecture & autonomy

[Home](../README.md) · [Roadmap](ROADMAP.md) · [Development checkpoint](DEVELOPMENT-2026-12-28.md)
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
| Desktop compute | Local GPU inference and future approved tools | Inference demonstrated on Windows. Tool bridge planned. |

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
```

Solid lines describe existing arrangements or conceptual local relationships. Dotted connections describe intended boundaries or planned integration; they are not claims of a deployed synchronization system.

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

## Proposed desktop AI layer

The always-on household server and the GPU-equipped desktop have distinct roles. Local inference on the desktop has been demonstrated; the desktop tool bridge is not yet implemented. Windows and Linux may be used in dual boot, with separate runtime installations and an optional shared model store. Shared state requires explicit compatibility and backup checks.

The proposed bridge exposes narrowly scoped, validated read-only operations first. A model's system prompt is not a security boundary: enforce permissions outside the model, require approval for mutations and external transfers, and keep audit records local. External models are optional and receive only explicitly approved data. Do not expose the inference API publicly.

Active service data should reside on a reliable Linux filesystem with verified mounts and independent backups. Portable encrypted exports are a separate recovery layer, not a substitute for application-consistent database backups. Storage failure must not silently redirect writes to an empty mount point.

## Design as infrastructure

Lavender Art uses the shared [design tokens](../design-library/tokens.json), local fonts and locally stored artwork. Art, Night and Clear are interchangeable presentation choices. Themes never grant permissions or modify device state.

<img src="../design-library/assets/art-wide.webp" width="650" alt="Lavender Art: an industrial interior transformed by a painted landscape." />

**We share knowledge, not control over each other's data.**
