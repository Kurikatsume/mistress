# Development checkpoint — 29 December 2026

## Mistress 0.6 — Ambient Intelligence

The Windows source snapshot and its upgrade scripts are available in [windows/mistress](../windows/mistress/README.txt). This is an upgrade for an existing 0.5.1 installation, not a standalone distribution.

- Knowledge and memory, local sources and profiles, archive management, large-document processing and routing.
- Optional local Vosk listener activated with `Computer`; local Whisper refinement for explicit reasoning requests, and on-demand Ollama inference.
- Deterministic, allowlisted clock, light and application commands; no general shell or LLM-triggered device actions.
- Optional Home Assistant status and speech-stop bridge; no remote microphone activation, private text or audio export.
- Transactional installation, code-hash verification and rollback; private files, models and device configuration remain local.

## Verification

The supplied test report records 115 passing automated tests. The same 115 tests were rerun successfully in the development workspace with `PYTHONPATH=App:. python -m unittest discover -s tests -q`; Python compilation and payload hashes also passed. Windows, actual microphone/wake recognition, Vosk installation, GPU, and live Home Assistant operation still require acceptance on the target system. The listener is not speaker authentication. See the [acceptance checklist](../windows/mistress/README.txt).

Previous infrastructure checkpoint: [28 December](DEVELOPMENT-2026-12-28.md).
