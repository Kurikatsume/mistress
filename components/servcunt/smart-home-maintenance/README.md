# ServCunt · Smart Home Maintenance

**Status: 0.1 read-only prototype (31 December 2026).** This module is part of ServCunt, not a second smart-home controller. Home Assistant owns the device inventory and remains independently usable.

## Inventory and repair workflow

1. Read Home Assistant's device, entity and configuration-entry registries.
2. Report integration, device and entity IDs, disabled state, stored IP addresses where directly available, missing registry references and same-name hints.
3. Correlate with a freshly acquired live state snapshot and configuration-entry health. Off is available; disabled, unknown, unavailable and not observed are distinct. An IP address or name alone does not establish identity.
4. Show likely duplicates side by side, with the working entry protected. Show discovery suggestions separately; an ignored discovery is not a deleted device.
5. Check references in scenes, automations, scripts, dashboards, groups and external callers. Unknown coverage blocks destructive changes.
6. Verify a recent recoverable backup, preview an exact target and require per-target approval. Recheck state and references immediately before a supported Home Assistant API action. Verify outcome after removal; never write directly to .storage.
7. Report unresolved and rediscovered entries; retain existing Zigbee networks, manual control, working devices and intentionally disabled diagnostic entities.

Only steps 1–2 and optional offline state correlation are implemented in this prototype. It does not discover devices, check live reachability, modify Home Assistant, remove anything, schedule jobs or change the desktop UI. No automatic deletion is supported.

## Run locally (developer use)

Python 3.10+ standard library, no extra packages. Run on a trusted host with existing read access to a Home Assistant config directory (no extra Docker socket access, root permissions or remote execution service should be granted for this component).

```bash
python3 audit.py --config-dir /path/to/ha/config
python3 audit.py --config-dir /path/to/ha/config --states-file /path/to/local-states.json
python3 -m unittest -v
```

The optional state file is a local JSON array of Home Assistant state objects; its freshness is unverified. A missing state is not evidence that a device is broken. Registry reads are non-atomic and may race Home Assistant updates. Reports are for local review only; they may contain private household names and addresses. Do not upload or commit them. Credentials and raw config entry data are not included in the report.

## Planned ServCunt interface

- One-click read-only audit from the maintenance center, via the existing least-privilege server connection.
- Local inventory with filters: available, unavailable, disabled, not observed, suspect duplicate, missing reference; show integration and suitable network mapping (including unknown IP).
- Explicit refresh and freshness indicators; optional scheduled read-only health checks without repeated alarms.
- Local preview of discovery and cleanup tasks, configurable pause; no automatic removal of unavailable or disabled devices.
- Backup and dependency checks and independently reviewed removal/ignore operations, only after live acceptance and exact user approval.
- Test Windows/Linux client integration and the actual Home Assistant deployment; validate no interference with lighting, Zigbee or native Home Assistant controls. Test restore before enabling deletion.

See [component guide](../../../docs/COMPONENTS.md) and [roadmap](../../../docs/ROADMAP.md).
