"""Portable HA client using the same read-only catalog and exact light policy.

No settings, tokens, logs or credentials are written. No LLM is required.
"""
import argparse,getpass,functools,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent/"App"))
from ha_native import WS,discover,describe
from action_engine import api,origin
from voice_policy import light_target,apply_light

def main():
    parser=argparse.ArgumentParser(description="Mistress Voice 0.8.1 · portabler Home-Assistant-Zugang")
    parser.add_argument("--url",required=True,help="Vertrauenswürdige HTTPS-Serveradresse")
    parser.add_argument("--light",help="Optional: eindeutiger Lichtname mit an/aus. Bestätigung erforderlich.")
    args=parser.parse_args()
    cfg={"url":origin(args.url,False),"http":False}
    # Require a terminal to avoid getpass fallback to echoed input.
    if not sys.stdin.isatty():raise RuntimeError("Interaktives Terminal erforderlich.")
    token=getpass.getpass("HA-Token (nur im RAM): ").strip()
    if not token:raise RuntimeError("Kein Token.")
    provider=lambda:token
    connect=lambda cfg:WS(cfg,token_provider=provider)
    request=lambda cfg,path,payload=None:api(cfg,path,payload,token_provider=provider)
    catalog=discover(cfg,connect,external_token=True)
    if args.light is None:
        print(describe(catalog));return
    target=light_target(args.light,catalog)
    if target is None:raise RuntimeError("Kein eindeutiges freigegebenes Licht mit an/aus.")
    if input(f"{target[0]} → {target[1]}? JA: ")!="JA":return
    catalog=discover(cfg,connect,external_token=True)
    if light_target(args.light,catalog)!=target:raise RuntimeError("Freigabe geändert. Keine Aktion.")
    print(apply_light(cfg,target,catalog,request))
if __name__=="__main__":
    try:main()
    except Exception as e:
        print("ABBRUCH:",type(e).__name__, "- Verbindung, Freigabe und Eingaben prüfen.",file=sys.stderr)
        sys.exit(1)
