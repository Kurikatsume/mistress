# Architecture

Mistress experiments with a user-facing layer for existing local applications. It does not replace the applications or require an AI model for their ordinary functions.

The public repository currently contains a small, read-only inventory prototype and a reusable visual design library. They are separate components:

- **Inventory:** inspect synthetic or explicitly supplied Home Assistant registry data, report findings, and do not modify the source.
- **Presentation:** apply optional design tokens and static CSS/YAML adapters. Styling does not grant data access, additional device permissions or command execution.

The intended architecture separates observation, human-understandable presentation, explicit authorization and any later execution. Each component should retain a manual fallback and a reversible update path.

This is not a complete home-server installation, validated recovery solution or general automation system. See [component status](COMPONENTS.md) and [design principles](PHILOSOPHY.md).
