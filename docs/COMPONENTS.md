# Component guide

[Home](../README.md) · [Design charter](PHILOSOPHY.md) · [Roadmap](ROADMAP.md)

**30 December 2026 · Design decisions.** This guide defines how new work fits together. Dated development notes describe earlier milestones. A design requirement alone does not establish that a feature works.

## What belongs where

| Name | Scope | Example |
| --- | --- | --- |
| **Mistress** | The whole home system, including the server, services, interfaces, documentation and recovery tools | A household can choose modules independently and keep its existing controls. |
| **ServCunt** | Maintenance across desktop and server, including network diagnostics, monitoring, backups and recovery | Review a proposed change, approve a single action and inspect the result. ServCunt OPS is one component. |
| **Mistress Voice** | Optional local text and speech, routing, knowledge, on-demand local inference and explicit external requests | A simple light command takes the direct Home Assistant path. A question can use an optional model. |

Home Assistant owns the device inventory for automation, aliases, rooms and Assist permissions. The network inventory answers a different question about connectivity. A matching address alone cannot authorize control. Keep the existing interfaces for Home Assistant, Paperless-ngx and Nextcloud. Link to them when an application already handles the task.

Each module has its own settings, credentials and update path. Aim for low cost and reuse available hardware. Test desktop portability on Windows and Linux first. A local web interface is an option. Prefer existing voice hardware over a dedicated device project. Mobile access uses supported applications with explicit permissions. General remote administration and public model endpoints are outside this design.

### Smart Home Maintenance (ServCunt)

[Read-only prototype and planned workflow](../components/servcunt/smart-home-maintenance/). Inventory and repair recommendations belong in ServCunt. Home Assistant remains the authority for device control and device removal. The prototype reports registry state and optional offline state evidence; live audit, dependency checks, discovery handling, approved cleanup and UI integration are not implemented yet.

## Acceptance tests

Use synthetic examples for public reports. For each test, specify the platform, expected behavior, observed result and remaining uncertainty. Distinguish a simulation from a test on real hardware.

| Scenario | What a reviewer should observe |
| --- | --- |
| Desktop or model is off | Essential controls remain available through their normal interfaces. Test physical fallback separately. |
| Voice is active | The microphone state is visible. Stop speech immediately and complete the same task by text. External requests show the exact payload and destination before approval. |
| A model asks for a privileged action | An independent permission check denies unauthorized requests. A wake word grants no authority. |
| A visitor joins or a preview is cancelled | No persistent guest identifier or activity history remains. History for owned devices requires a deliberate choice, a purpose, an expiry and a deletion path. Only selected rate sensors are queried. |
| A network change is proposed | Preview the exact target and effect, confirm ownership, check again, verify the result and offer a way back. Report uncertainty explicitly. |
| A dependency fails | Test loss of internet, remote access, an image registry and the container runtime separately. Keep recovery instructions and data exports accessible independently. A suspected host compromise calls for a separate trusted recovery environment. |
| Maintenance runs in the background | No focus change, lost recording or forced audio. Count interruptions and repair time for a week. |
| Someone leaves the project | They can export their data and keep using their local tools without sharing access. |

## Sharing and contributions

Publish code, design assets with appropriate rights, reproducible methods and synthetic fixtures. Keep operational reports, personal memories, device identifiers, credentials and private screenshots out of public commits. Use a short-lived branch for a change, for example `feature/servcunt-network`, `feature/voice-accessibility`, `security/recovery` or `docs/architecture`. Review unique commits before retiring any existing branch.
