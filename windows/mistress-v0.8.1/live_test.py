"""Read-only assisted real-device acceptance. No process kill, no device writes."""
import os,sys,socket,time
from pathlib import Path
import legacy_helpers as h
ROOT=h.ROOT
# Use the actual installed runtime, not the package copy.
sys.path.insert(0,str(ROOT/"App"))
from action_engine import load,api,ENTITY
from ha_native import discover,describe
def off():
    names=h.ps("Get-Process | Where-Object { $_.ProcessName -like 'ollama*' -or $_.ProcessName -like 'llama-server*' } | Select-Object -ExpandProperty ProcessName")
    if names:raise RuntimeError("Ollama/LLama-Prozess aktiv. Bitte selbst beenden (auch Infobereich). Keine Prozesse wurden beendet.")
    for port in (11434,11435):
        with socket.socket() as sock:
            sock.settimeout(.5)
            if sock.connect_ex(("127.0.0.1",port))==0:raise RuntimeError(f"Ollama-Port {port} belegt. Abnahme nicht bestanden.")
def state(cfg,entity):
    s=api(cfg,"/api/states/"+entity)
    if s.get("entity_id")!=entity or s.get("state") not in ("on","off"):raise RuntimeError("Lichtzustand nicht verfügbar.")
    return s["state"]
def main():
    if os.name!="nt":raise RuntimeError("Windows erforderlich.")
    off()
    cfg=load(ROOT/"Config"/"actions.json")
    catalog=discover(cfg)
    print("Ollama aus; eingebauter Agent: "+catalog.agent_id)
    print(describe(catalog))
    if input("Nur Inventarprüfung beenden? ENTER; Lichttest explizit mit TEST starten: ").strip()!="TEST":
        print("LESEABNAHME OK; kein Gerät geschaltet.");return
    entity=input("Exakte Entitäts-ID eines unkritischen Lichts aus der Liste: ").strip()
    if not ENTITY.fullmatch(entity) or entity not in catalog:raise RuntimeError("Kein freigegebenes Licht.")
    options=catalog[entity]["names"]
    if not options:raise RuntimeError("Kein Sprachname vorhanden.")
    alias=input("Eindeutiger Sprachname ("+" / ".join(options)+"): ").strip()
    if alias not in options:raise RuntimeError("Name nicht im Assist-Katalog.")
    initial=state(cfg,entity)
    expected="off" if initial=="on" else "on"
    phrase=lambda s:"Computer, "+alias+" "+("an" if s=="on" else "aus")
    print("Ausgangszustand:",initial)
    print("In Mistress Computer aktivieren, dann sagen:",phrase(expected).replace("Computer, ","Computer, schalte "))
    input("Wenn die Antwort angezeigt wurde, hier Enter drücken: ")
    off()
    if state(cfg,entity)!=expected:raise RuntimeError("Zielzustand nicht bestätigt. Bitte Lampe manuell prüfen.")
    print("Erster Schaltvorgang bestätigt. Jetzt sagen:",phrase(initial))
    input("Wenn die Antwort angezeigt wurde, hier Enter drücken: ")
    off()
    if state(cfg,entity)!=initial:raise RuntimeError("Ausgangszustand nicht wiederhergestellt. Bitte manuell prüfen.")
    if input("Hast du beide tatsächlichen Lampenzustände und die korrekte Mistress-Antwort gesehen (JA)? ").strip()!="JA":raise RuntimeError("Sichtprüfung nicht bestätigt.")
    print("LIVE-ABNAHME OK: HA-Zustände bestätigt, Ollama an allen drei Kontrollzeitpunkten aus.")
    print("Hinweis: Kein kontinuierliches Prozessmonitoring. Keine Befehle durch das Testskript.")
if __name__=="__main__":
    try:main()
    except Exception as e:print("ABNAHME NICHT BESTANDEN:",e);sys.exit(1)
