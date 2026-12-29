"""Mistress Router 0.1: deterministic, allowlisted, local-first dispatch.

No prompt is interpreted as code, a command line, a file path or a URL.
Classification is pure; executing a read-only tool is a separate operation.
Cloud transport is deliberately not part of this module.
"""
from dataclasses import dataclass
from datetime import datetime
import re
import shutil
import unicodedata
from pathlib import Path
from core import LOCAL, http_json

VERSION = "0.1"
AUTO = "Automatisch"
LABELS = {
    "local": "Qwen lokal",
    "cloud": "OpenAI API (Freigabe)",
    "clock": "Lokale Uhrzeit / Datum",
    "disk": "Windows-Speicher (nur Lesen)",
    "ollama": "Ollama-Status (nur Lesen)",
    "ha": "Home Assistant",
    "ccc": "CCC (noch nicht verbunden)",
}
MODES = (AUTO, *LABELS.values())

@dataclass(frozen=True)
class Decision:
    target: str
    reason: str
    destination: str

    @property
    def display(self):
        return f"{LABELS[self.target]} — {self.reason} | Ziel: {self.destination}"

def decision(target, reason):
    destinations = {
        "local": "Ollama / 127.0.0.1",
        "cloud": "api.openai.com, erst nach Freigabe",
        "clock": "dieser PC",
        "disk": "dieser PC",
        "ollama": "Ollama / 127.0.0.1",
        "ha": "keine Übertragung",
        "ccc": "keine Übertragung",
    }
    return Decision(target, reason, destinations[target])

def classify(prompt, mode=AUTO):
    """Match conservative German intent patterns. Unknown text stays local."""
    if mode != AUTO:
        for target, label in LABELS.items():
            if mode == label:
                return decision(target, "manuell gewählt")
        return decision("local", "unbekannte Auswahl; sicherer lokaler Standard")
    s = unicodedata.normalize("NFKC", prompt).casefold().strip()
    s = re.sub(r"\s+", " ", s)
    # A cloud mention is not consent; only clearly addressed requests propose it.
    # Negative/ambiguous language stays local. The UI always gates actual sending.
    if re.match(r"^(?:mistress[, ]+)?(?:frag(?:e)? (?:bitte )?(?:chatgpt|openai)|(?:chatgpt|openai)\s*:|(?:an|über) (?:chatgpt|openai)\s*:)", s):
        if not re.search(r"\b(?:nicht|kein\w*|niemals|nur lokal|ohne cloud)\b", s):
            return decision("cloud", "explizit angesprochen; Freigabe nötig")
    if re.fullmatch(r"(?:mistress[, ]+)?(?:bitte )?(?:wie spät ist es|wie viel uhr ist es|welches datum haben wir(?: heute)?|welcher tag ist heute|wie ist die uhrzeit|uhrzeit|datum)(?:[?.!])?", s):
        return decision("clock", "Uhrzeit/Datum direkt ablesen")
    if re.fullmatch(r"(?:bitte )?(?:(?:zeige?|prüfe?|checke?) (?:mir )?(?:den )?)?(?:windows-speicher|speicherplatz(?: auf (?:dem|meinem) pc)?|festplattenstatus|freier speicherplatz)(?:[?.!])?", s) or re.fullmatch(r"wie viel (?:freier )?speicherplatz (?:ist|habe ich) (?:noch )?(?:frei|auf meinem pc)(?:[?.!])?", s):
        return decision("disk", "fest definiertes Lesewerkzeug")
    if re.fullmatch(r"(?:bitte )?(?:(?:zeige?|prüfe?) (?:mir )?(?:den )?)?(?:ollama[- ]status|welche (?:ollama[- ]?)modelle (?:laufen|sind geladen|sind installiert)|welche modelle laufen gerade)(?:[?.!])?", s):
        return decision("ollama", "lokale Ollama-Metadaten")
    if re.match(r"^(?:mistress[, ]+)?(?:home assistant\s*:|(?:schalte|mach(?:e)?|dimme|öffne|schließe|starte|stoppe|stelle)\b.*\b(?:licht|lampe\w*|steckdose\w*|fernseher|heizung|rollladen|szene\w*|home assistant)\b)", s):
        return decision("ha", "Gerätewunsch erkannt; Freigaben erforderlich")
    if re.match(r"^(?:mistress[, ]+)?(?:ccc\s*:|(?:zeige?|suche?|was läuft|welche vorträge)\b.*\b(?:ccc|40c3|chaos congress|chaos kongress|congress)\b)", s):
        return decision("ccc", "CCC-Wunsch erkannt; Adapter gesperrt")
    return decision("local", "lokaler Standard; keine externe Übertragung")

def read_tool(route, root):
    """Run only a fixed read-only tool. No user-derived argument is accepted."""
    if route == "clock":
        now = datetime.now().astimezone()
        return f"Lokale Zeit dieses PCs: {now:%d.%m.%Y, %H:%M:%S} Uhr."
    if route == "disk":
        usage = shutil.disk_usage(Path(root))
        g = 1024**3
        return (f"Speicher des Windows-Laufwerks mit Mistress Voice: "
                f"{usage.free/g:.1f} GiB frei von {usage.total/g:.1f} GiB. "
                "Keine anderen Laufwerke durchsucht.")
    if route == "ollama":
        tags = http_json(LOCAL+"/api/tags", timeout=8, local=True)
        loaded = http_json(LOCAL+"/api/ps", timeout=8, local=True)
        def names(payload):
            return ", ".join(str(m.get("name") or m.get("model") or "?") for m in payload.get("models", [])) or "keine"
        return f"Installierte Modelle: {names(tags)}. Geladene Modelle: {names(loaded)}."
    if route == "ha":
        return "Keine exakt freigegebene Lichtaktion erkannt. Aktionen einrichten oder Alias prüfen. kein Gerät geschaltet."
    if route == "ccc":
        return "Der CCC-Adapter ist noch nicht verbunden. Es wurde keine Anfrage an den CCC gesendet."
    raise ValueError("Kein erlaubtes Lesewerkzeug.")
