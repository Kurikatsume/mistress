# Mistress Knowledge & Memory 0.1

A local-first Windows extension to Voice 0.1.1 and Router 0.1. It preserves
the existing voice, local routing, local model, Whisper cache, metrics and
explicit one-request Cloud approval. The transactional installer checks the
known Router release hashes, preserves the environment with PyAV 18.1.1,
and backs up the app before replacing it. Rollback retains knowledge data.

## Data flow

- Vocabulary: manually managed terms in private SQLite, bounded Whisper
  initial prompt; no fine-tuning, no external vocabulary requests.
- Memory: explicit create, edit, delete, export. No automatic chat retention.
- Knowledge: two physically separate SQLite/FTS5 databases (public/private).
  User-selected UTF-8 TXT/MD import only. Default search is public; private
  lookup is opt-in per local request. Private-enabled requests do not query Kiwix
  and their responses do not enter the conversational history.
- Local retrieval: bounded FTS5 lexical search plus optional local Kiwix XML
  search, source snippets and provenance, grounded Qwen prompt, actual retrieved
  source list. Search data is treated as untrusted text; an LLM can still make
  mistakes or follow malicious text. No executable tool authority is added.
- Kiwix: explicit selection of public ZIMs; local loopback only, no automatic
  web access. Downloads are user initiated and independent of the application.
  No bulk archive ingestion into SQLite.
- Cloud: existing explicit approval path; only visible current prompt, never
  automatic retrieval payloads. Private database is not encrypted by default.

## Archive strategy (checked 2026-12-28)

Official Kiwix catalog: https://download.kiwix.org/zim/
German Wikipedia text ~19 GiB, English text ~49 GiB, German Wiktionary ~1.5 GiB,
English Wiktionary ~14 GiB, Unix & Linux Stack Exchange ~1.2 GiB.
Wikipedia mini editions ~5.4/13 GiB, maxi ~47/121 GiB (DE/EN).
Sizes are rounded; check actual transfer size/free space. No verified ready-made
CCC or Entropia archive was found; explicitly imported source text is supported.
API reference: https://kiwix.org/ and https://github.com/kiwix/kiwix-tools.
Kiwix installation is separate, not included in the archive ZIP.

## Later Raspberry Pi migration

The retrieval modules use Python's standard library. The Windows GUI, audio
runtime and install wrapper remain Windows-specific. Stop writers, copy the
two SQLite databases (and any sidecars) into separate protected locations on
the mounted ext4 SSD, validate SQLite integrity and row counts, then enable
services with mount dependencies and UUID checks. Keep a separate encrypted
backup; do not put live SQLite files on SMB. Kiwix can later run on ARM64,
behind authenticated/private networking; change the adapter only after an
explicit design review. The current adapter has a fixed local loopback address.
No Pi services or files are changed by this release.

## Validation

48 automated tests passed in the isolated development environment, covering
original router/core regressions, file transaction/rollback, search and
privacy boundaries, source formatting, and download preconditions. Kiwix
responses were mocked. Windows, actual microphone, Ollama model generation,
real Kiwix and archive transfers require the supplied live acceptance checks.
