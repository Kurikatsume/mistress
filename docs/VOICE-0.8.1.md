# Mistress Voice 0.8.1 — security and portability checkpoint

Mistress is the modular server ecosystem. ServCunt is optional maintenance and backup tooling. Mistress Voice is an optional language interface. Native Home Assistant, Paperless and Nextcloud remain independently usable.

## Voice authorization

The reviewed policy module in [components/voice/voice_policy.py](../components/voice/voice_policy.py) is independent of audio, AI and GUI code. Direct voice actions require two matching recognitions, one exact exposed light, and explicit on/off. A fresh catalog and state read precede a write; verify state afterwards without retrying. Other native actions require confirmation in the desktop client. No automatic external AI call or shell dispatch.

## Portability and tests

The local development package supports a hash-checked code upgrade from 0.7 or 0.8, with rollback. It retains existing data and credentials. A terminal-based HTTPS client demonstrates portability of the native adapter. The complete desktop GUI and audio lifecycle are still Windows-specific. 160 automated tests passed in an isolated Python environment and again from an extracted package. Real devices, audio hardware, Windows authentication, and a live Linux connection remain acceptance tasks. The complete reviewed upgrade source, installers, rollback, portable Linux client and automated tests are preserved in [windows/mistress-v0.8.1](../windows/mistress-v0.8.1/). The earlier desktop baseline remains available separately. The original ZIP SHA-256 is `a5d3a1ee256979818a3c0a98dec43c5d6ac141cf573e04fb2b987b9e1a7139d3`.

## Windows installation checkpoint — 30 December 2026

The upgrade was installed successfully on a Windows desktop after resolving a checkout line-ending mismatch affecting 28 package files. The installer reported `VERIFY OK` and `UPDATE OK` with exit status 0; a repeat run correctly detected the installed version and stopped. This confirms installation and package verification, not end-to-end live functionality.

Remaining acceptance and maintenance work:

- Test voice commands without starting Ollama, actual Home Assistant light control, and security behavior on the installed desktop.
- Establish a durable Git checkout/package-integrity fix so the release hashes remain valid without manual line-ending repair. Do not bypass verification.
- Verify an independent Restic repository backup and integrate the updater into ServCunt.

## Security standards

- Use local services with least privilege and independent manual controls.
- Treat speech, retrieved documents, and model answers as untrusted data.
- Prefer verified TLS. A Home Assistant token's actual server permissions matter independently of client restrictions.
- Keep secrets, live deployment settings, internal inventory, and personal data local.
- Require explicit approvals for publication and security-sensitive changes. Publish generic examples only.
- Pin and review dependencies and images; preserve offline recovery procedures and test restores independently.
- Verify artifact provenance. A checksum alone is not a signature.
- Treat historical Git references as a separate privacy remediation task; do not assume rewriting a branch erases external copies.

See [the project philosophy](PHILOSOPHY.md).
