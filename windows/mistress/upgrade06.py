"""Hash-checked reversible v0.5.1 -> 0.6 code transaction."""
import os,sys,json,shutil,tempfile,contextlib,socket
from pathlib import Path
import legacy_helpers as h
sys.path.insert(0,str(Path(__file__).parent/"App"))
from runtime_lock import app_lock
PKG=Path(__file__).resolve().parent
ROOT=h.ROOT
def read(p):return json.loads(p.read_text(encoding="utf-8"))
def hash_or_none(p):
    if p.exists():
        if h.reparse(p) or not p.is_file():raise RuntimeError("Ungültige Datei: "+str(p))
        return h.digest(p)
    return None
def put(p,data):
    fd,tmp=tempfile.mkstemp(dir=p.parent,prefix=".update-")
    try:
        with os.fdopen(fd,"wb") as f:f.write(data);f.flush();os.fsync(f.fileno())
        os.replace(tmp,p)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)
def cfgpath():return ROOT/"Config"/"installation.json"
def txpath():return ROOT/"Config"/"upgrade-06"
def installed():
    if not cfgpath().is_file():raise RuntimeError("Unified fehlt. Zuerst 0.5 und 0.5.1 installieren.")
    for p in (ROOT.parent,ROOT,ROOT/"Config",ROOT/"App"):
        if h.reparse(p):raise RuntimeError("Reparsepunkt nicht erlaubt.")
    cfg=read(cfgpath())
    if cfg["phase"]!="installed" or cfg["volume"]!=h.volume():raise RuntimeError("Falscher Datenträger oder Installation unvollständig.")
    return cfg
def check_code(cfg):
    for n,v in cfg["files"].items():
        if n.startswith("App/") or n in ("Mistress.cmd","WHISPER-MODELL.cmd","download_model.py"):
            if hash_or_none(ROOT/n)!=v:raise RuntimeError("Installierter Hash abweichend: "+n)
def payload():
    m=read(PKG/"PAYLOAD06.json")
    for n,v in m.items():
        if hash_or_none(PKG/n)!=v:raise RuntimeError("Paket-Hash abweichend: "+n)
    return m
def verify():
    cfg=installed()
    if cfg.get("ui_version")!="0.6":raise RuntimeError("Nicht Version 0.6.")
    check_code(cfg)
    for n,v in payload().items():
        actual=hash_or_none(ROOT/n);print(n,actual)
        if actual!=v:raise RuntimeError("Hash abweichend: "+n)
    print("VERIFY OK")
def apply():
    cfg=installed()
    if cfg.get("ui_version")!="0.5.1":raise RuntimeError("Erwartet v0.5.1. Keine Änderungen.")
    check_code(cfg);m=payload();baseline=read(PKG/"BASELINE06.json")
    if txpath().exists():raise RuntimeError("Vorheriger Lauf vorhanden. VERIFY oder ROLLBACK.")
    for n,v in baseline.items():
        if hash_or_none(ROOT/n)!=v:raise RuntimeError("Unerwartete Ausgangsdatei: "+n)
    if input("Upgrade 0.6 (nur Code, Daten unverändert)? UPDATE: ")!="UPDATE":raise RuntimeError("Abgebrochen.")
    tx=txpath();tx.mkdir();st={"phase":"preparing","files":{}}
    for n,v in m.items():
        before=hash_or_none(ROOT/n);st["files"][n]={"before":before,"after":v}
        if before is not None:
            p=tx/"before"/n;p.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/n,p)
            if hash_or_none(p)!=before:raise RuntimeError("Sicherungs-Hash falsch.")
    shutil.copy2(cfgpath(),tx/"cfg.before.json");st["cfg_before"]=h.digest(tx/"cfg.before.json")
    cfg["files"].update({n:v for n,v in m.items() if n.startswith("App/")})
    cfg["ui_version"]="0.6";cfgbytes=json.dumps(cfg,ensure_ascii=False,indent=2).encode()
    put(tx/"cfg.after.json",cfgbytes);st["cfg_after"]=h.digest(tx/"cfg.after.json")
    h.save(tx/"transaction.json",st)
    for n in m:put(ROOT/n,(PKG/n).read_bytes())
    put(cfgpath(),cfgbytes)
    verify();st["phase"]="installed";h.save(tx/"transaction.json",st)
    print("UPDATE OK. Danach WAKE-SETUP.cmd (einmalig) ausführen.")
def rollback():
    tx=txpath();st=read(tx/"transaction.json")
    if st["phase"]=="rolled_back":raise RuntimeError("Bereits zurückgesetzt.")
    for n,r in st["files"].items():
        if hash_or_none(ROOT/n) not in (r["before"],r["after"]):raise RuntimeError("Nachträglich geändert: "+n)
        if r["before"] and hash_or_none(tx/"before"/n)!=r["before"]:raise RuntimeError("Sicherung beschädigt.")
    if hash_or_none(cfgpath()) not in (st["cfg_before"],st["cfg_after"]) or hash_or_none(tx/"cfg.before.json")!=st["cfg_before"]:raise RuntimeError("Konfigurationshash falsch.")
    if input("Code zurücksetzen, Daten/Modelle behalten? ROLLBACK: ")!="ROLLBACK":return
    for n,r in st["files"].items():
        if r["before"]:put(ROOT/n,(tx/"before"/n).read_bytes())
        elif hash_or_none(ROOT/n)==r["after"]:(ROOT/n).unlink()
    put(cfgpath(),(tx/"cfg.before.json").read_bytes());st["phase"]="rolled_back";h.save(tx/"transaction.json",st)
    print("ROLLBACK OK. Wake-Modelle und private Daten bleiben unverändert.")
if __name__=="__main__":
    try:
        if os.name!="nt":raise RuntimeError("Nur Windows.")
        installed()
        with contextlib.ExitStack() as stack:
            for n in ("app.lock","model-download.lock","wake-setup.lock"):stack.enter_context(app_lock(ROOT/"Config"/n))
            h.ensure_closed([h.OLD/"app.py",ROOT/"App"/"app.py",ROOT/"download_model.py"])
            {"apply":apply,"verify":verify,"rollback":rollback}[sys.argv[1]]()
    except Exception as e:print("ABBRUCH:",e);sys.exit(1)
