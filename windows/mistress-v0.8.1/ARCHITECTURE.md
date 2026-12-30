# Mistress Voice 0.8.1

Mistress is the modular server ecosystem. Existing native applications remain
independent. ServCunt is the maintenance and backup connection between clients
and the server. Voice is an optional client. It cannot be a dependency of core
home automation, storage, backup or document access.

## Boundaries

Speech recognition yields text, never arbitrary shell execution. Exact agreement
between the two recognizers and an unambiguous exposed light alias permit an
on/off request to that entity only. Other native actions are screen-confirmed.
A fresh Assist catalog is fetched before execution; the direct light target must
still match. Verify the reported state without retrying writes. Confirmation is
not speaker authentication, and Home Assistant automation side effects remain
outside the client's assurance boundary.

The native HA adapter and deterministic policy are reusable independently of
Tkinter, Ollama or audio. A terminal client demonstrates Linux portability with
validated HTTPS and an ephemeral token provider. Windows continues to use DPAPI.
The full desktop application and local audio lifecycle are Windows-specific.

## Upgrade transaction

Known v0.7 and v0.8 source hashes are explicit inputs. Verify the whole reviewed
App payload before changing code. Journal and retain original code and installation
metadata. Verify installed hashes and roll back on failure. Preserve user data,
models, credentials, runtime, and previous transaction directories.

## Threat boundaries

No new public network listener, automated downloads, shell action, external
model use, or device exposure is installed. Manual HA controls work independently.
Review tokens and native integration privileges, dependencies, backups, logs,
prompt trust, public source exports and recovery regularly. A hash manifest checks
consistency; it does not authenticate the publisher. Signed releases remain planned.
