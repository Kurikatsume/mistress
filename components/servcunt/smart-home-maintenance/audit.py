"""Read-only Home Assistant inventory; never edits registry or calls services."""
import argparse
import collections
import ipaddress
import json
from pathlib import Path
from datetime import datetime, timezone

def read_entries(root, filename, key):
    value = json.loads((root / filename).read_text(encoding="utf-8"))["data"][key]
    if not isinstance(value, list) or not all(isinstance(x, dict) for x in value):
        raise ValueError(f"Unexpected registry schema: {filename}")
    return value

def stored_ips(entry):
    ips = set()
    for section in ("data", "options"):
        values = entry.get(section) or {}
        for key in ("host", "ip", "ip_address", "address"):
            value = values.get(key)
            if isinstance(value, str):
                try:
                    ips.add(str(ipaddress.ip_address(value)))
                except ValueError:
                    pass
    return sorted(ips)

def entry_refs(device):
    refs = set(device.get("config_entries") or [])
    if device.get("config_entry_id"):
        refs.add(device["config_entry_id"])
    return refs

def build_report(devices, entities, entries, states=None):
    """States are optional; missing snapshots never imply unavailability."""
    state_map = {} if states is None else {s["entity_id"]: s["state"] for s in states}
    configs = {e["entry_id"]: e for e in entries}
    device_ids = {d["id"] for d in devices}
    device_entities = collections.defaultdict(list)
    warnings = []
    for e in entities:
        eid = e["entity_id"]
        cid = e.get("config_entry_id")
        did = e.get("device_id")
        live_state = state_map.get(eid)
        active = live_state is not None and live_state not in ("unknown", "unavailable")
        if active:
            status = "available"
        elif e.get("disabled_by"):
            status = "disabled"
        elif live_state in ("unknown", "unavailable"):
            status = live_state
        else:
            status = "not_observed"
        reasons = []
        if cid and cid not in configs:
            reasons.append("missing_config_entry")
        if did and did not in device_ids:
            reasons.append("missing_device")
        row = dict(entity_id=eid, integration=e.get("platform"),
                   config_entry_id=cid, status=status,
                   disabled_by=e.get("disabled_by"), issues=reasons)
        device_entities[did].append(row)
        if reasons:
            warnings.append(row)
    result = []
    names = collections.defaultdict(list)
    for d in devices:
        refs = entry_refs(d)
        linked = [configs[cid] for cid in sorted(refs) if cid in configs]
        children = device_entities[d["id"]]
        name = d.get("name_by_user") or d.get("name") or ""
        domains = sorted({c["domain"] for c in linked})
        result.append(dict(device_id=d["id"], name=name, integrations=domains,
                           config_entry_ids=sorted(refs),
                           stored_ips=sorted({ip for c in linked for ip in stored_ips(c)}),
                           disabled_by=d.get("disabled_by"),
                           has_available_entity=any(e["status"] == "available" for e in children),
                           missing_config_entries=sorted(refs - configs.keys()),
                           entities=children))
        if name.strip():
            names[name.strip().casefold()].append(d["id"])
    return dict(schema_version=1, mode="read_only",
                generated_at=datetime.now(timezone.utc).isoformat(),
                state_snapshot_provided=states is not None,
                state_freshness="not_verified",
                devices=result, unassigned_entities=device_entities[None],
                inconsistent_entities=warnings,
                duplicate_name_hints=[{"name": name, "device_ids": ids}
                                      for name, ids in sorted(names.items()) if len(ids) > 1],
                automatic_deletion_allowed=False)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config-dir", type=Path, default=Path("/config"))
    parser.add_argument("--states-file", type=Path, help="Optional local HA states JSON export; freshness unverified")
    args = parser.parse_args()
    root = args.config_dir / ".storage"
    try:
        states = None if args.states_file is None else json.loads(args.states_file.read_text(encoding="utf-8"))
        if states is not None and not isinstance(states, list):
            raise ValueError("Invalid state snapshot")
        report = build_report(
            read_entries(root, "core.device_registry", "devices"),
            read_entries(root, "core.entity_registry", "entities"),
            read_entries(root, "core.config_entries", "entries"),
            states,
        )
    except (OSError, ValueError, KeyError, TypeError):
        parser.exit(2, "Inventory failed: files missing, unreadable or schema unsupported. Nothing changed.\n")
    print(json.dumps(report, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
