"""Exact user commands, explicit local allowlists, no LLM tool execution."""
import base64, ctypes, hashlib, json, os, re, subprocess, time, unicodedata, urllib.request, urllib.error, ipaddress
from ctypes import wintypes
from pathlib import Path
from urllib.parse import urlsplit
from dataclasses import dataclass
from core import NoRedirect
def normalize(s):
    return " ".join(unicodedata.normalize("NFKC",s).casefold().strip().split())
def alias(s):
    s=normalize(s)
    if not re.fullmatch(r"[\wäöüß -]{1,60}",s) or s in ("alle","alles","licht","lichter"):raise ValueError("Eindeutigen Alias wählen.")
    return s
ENTITY=re.compile(r"light\.[a-z0-9_]+\Z")
SWITCH=re.compile(r"switch\.[a-z0-9_]+\Z")
SENSOR=re.compile(r"(?:sensor|binary_sensor)\.[a-z0-9_]+\Z")
def origin(s,allow_http=False):
    p=urlsplit(s.strip())
    if not p.hostname or p.username or p.password or p.query or p.fragment or p.path not in ("","/") or p.scheme not in ("https","http"):raise ValueError("Nur Serveradresse mit optionalem Port, ohne Pfad.")
    _=p.port
    if p.scheme=="http":
        try: ip=ipaddress.ip_address(p.hostname)
        except ValueError:raise ValueError("HTTP nur mit expliziter privater IP.")
        if not allow_http or not any(ip in ipaddress.ip_network(n) for n in ("192.168.0.0/16","10.0.0.0/8","172.16.0.0/12","100.64.0.0/10")):raise ValueError("HTTPS erforderlich (oder ausdrücklich freigegebene private IP).")
    return p.scheme+"://"+p.netloc
class Blob(ctypes.Structure):
    _fields_=[("cbData",wintypes.DWORD),("pbData",ctypes.POINTER(ctypes.c_ubyte))]
def dpapi(data,decrypt=False):
    if os.name!="nt":raise RuntimeError("DPAPI benötigt Windows.")
    buf=(ctypes.c_ubyte*len(data)).from_buffer_copy(data); src=Blob(len(data),buf); out=Blob()
    crypt=ctypes.windll.crypt32; fn=crypt.CryptUnprotectData if decrypt else crypt.CryptProtectData
    fn.argtypes=[ctypes.POINTER(Blob),ctypes.c_void_p,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_void_p,wintypes.DWORD,ctypes.POINTER(Blob)]
    fn.restype=wintypes.BOOL
    if not fn(ctypes.byref(src),None,None,None,None,1,ctypes.byref(out)):raise RuntimeError("Windows-Datenschutz fehlgeschlagen.")
    try:return ctypes.string_at(out.pbData,out.cbData)
    finally:
        ctypes.windll.kernel32.LocalFree.argtypes=[ctypes.c_void_p]
        ctypes.windll.kernel32.LocalFree(out.pbData)
DENIED_PROGRAMS={"cmd.exe","powershell.exe","pwsh.exe","wscript.exe","cscript.exe","mshta.exe","rundll32.exe","regsvr32.exe","python.exe","pythonw.exe","bash.exe","wsl.exe","diskpart.exe","format.com"}
def valid_program(p):
    return p.is_absolute() and p.suffix.lower()==".exe" and p.name.lower() not in DENIED_PROGRAMS and p.is_file()
def digest(p):
    with open(p,"rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def load(path):
    if not path.exists():return {"url":"","http":False,"token":"","lights":{},"apps":{}}
    d=json.loads(path.read_text(encoding="utf-8"))
    for key,pattern in (("switches",SWITCH),("sensors",SENSOR)):
        d.setdefault(key,{})
        if d.get("extended_origin")!=d.get("url"):d[key]={}
        if any(alias(k)!=k or not pattern.fullmatch(v) for k,v in d[key].items()):raise ValueError("Ungültige Gerätefreigaben.")
    if d["url"]:origin(d["url"],d["http"])
    if any(alias(k)!=k or not ENTITY.fullmatch(v) for k,v in d["lights"].items()):raise ValueError("Ungültige Lichtfreigaben.")
    if any(alias(k)!=k or not isinstance(v,dict) for k,v in d["apps"].items()):raise ValueError("Ungültige Programmfreigaben.")
    return d
def save(path,d):
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix(".tmp")
    with tmp.open("w",encoding="utf-8") as f:json.dump(d,f,ensure_ascii=False,indent=2);f.flush();os.fsync(f.fileno())
    os.replace(tmp,path)
@dataclass(frozen=True)
class Action:
    kind:str
    name:str=""
    value:object=None
def parse(prompt,config):
    s=normalize(prompt).rstrip(".!?")
    s=re.sub(r"^(?:mistress[, ]+)?(?:bitte )?","",s)
    if s in ("systemstatus","pc-status","systeminformationen"):return Action("system")
    m=re.fullmatch(r"(?:schalte|mach(?:e)?) (?:das |die |den )?(.+) (an|ein|aus)",s)
    if m and m[1] in config["lights"]:return Action("light",m[1],m[2]!="aus")
    m=re.fullmatch(r"dimme (?:das |die )?(.+) auf (\d{1,3})\s*(?:%|prozent)",s)
    if m and m[1] in config["lights"] and 1<=int(m[2])<=100:return Action("dim",m[1],int(m[2]))
    m=re.fullmatch(r"(?:status von|ist) (.+?)(?: an)?",s)
    if m and m[1] in config["lights"]:return Action("state",m[1])
    m=re.fullmatch(r"(?:öffne|starte) (.+)",s)
    if m and m[1] in config["apps"]:return Action("app",m[1])
    return None
def api(cfg,path,payload=None,*,token_provider=None):
    url=origin(cfg["url"],cfg["http"])
    if not cfg.get("token") and token_provider is None:raise RuntimeError("Home Assistant ist noch nicht verbunden.")
    try:token=token_provider() if token_provider is not None else dpapi(base64.b64decode(cfg["token"],validate=True),True).decode()
    except Exception:raise RuntimeError("Token kann nicht mit diesem Windows-Konto entschlüsselt werden.") from None
    data=None if payload is None else json.dumps(payload).encode()
    req=urllib.request.Request(url+path,data=data,headers={"Authorization":"Bearer "+token,"Content-Type":"application/json"})
    try:
        with urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect()).open(req,timeout=8) as r:
            limit=8*1024*1024 if path=="/api/states" else 1024*1024
            raw=r.read(limit+1)
            if len(raw)>limit:raise ValueError("Antwort zu groß")
            return json.loads(raw)
    except urllib.error.HTTPError as e:
        if e.code in (401,403):raise RuntimeError("Home Assistant: Token ungültig oder Zugriff verweigert.") from None
        if e.code==404:raise RuntimeError("Home Assistant: API oder Entität nicht gefunden.") from None
        raise RuntimeError(f"Home Assistant: HTTP {e.code}. Keine automatische Wiederholung.") from None
    except Exception:raise RuntimeError("Home Assistant: Verbindung, TLS oder Antwort fehlgeschlagen. Keine automatische Wiederholung.") from None
def execute(a,cfg,request=api):
    if a.kind=="system":
        import platform,shutil
        free=shutil.disk_usage(Path(__file__).anchor).free
        return f"{platform.system()} {platform.release()}, {os.cpu_count()} logische CPUs, {free/2**30:.1f} GiB frei auf Mistress-Laufwerk."
    if a.kind=="app":
        info=cfg["apps"][a.name]; p=Path(info["path"])
        if not valid_program(p) or digest(p)!=info["sha256"]:raise ValueError("Programm fehlt oder wurde verändert. Erneut freigeben.")
        subprocess.Popen([str(p)],cwd=str(p.parent),shell=False)
        return "Programm gestartet: "+a.name
    if a.kind in ("switch","sensor","switch_state"):
        kind="sensors" if a.kind=="sensor" else "switches"
        entity=cfg.get(kind,{})[a.name]
        if not (SENSOR if kind=="sensors" else SWITCH).fullmatch(entity):raise ValueError("Unzulässige Entität.")
        before=request(cfg,"/api/states/"+entity)
        if before.get("entity_id")!=entity or before.get("state") in (None,"unknown","unavailable"):raise ValueError("Gerätezustand nicht verfügbar; keine Aktion.")
        if a.kind=="sensor":return f"{a.name}: {before['state']} {before.get('attributes',{}).get('unit_of_measurement','')}".strip()
        if before["state"] not in ("on","off"):raise ValueError("Schaltzustand unklar.")
        if a.kind=="switch_state":return f"{a.name}: "+("an" if before["state"]=="on" else "aus")
        if type(a.value) is not bool:raise ValueError("Schaltwert ungültig.")
        expected="on" if a.value else "off"
        if before["state"]!=expected:request(cfg,"/api/services/switch/turn_"+expected,{"entity_id":entity})
        for _ in range(5):
            state=request(cfg,"/api/states/"+entity)
            if state.get("entity_id")==entity and state.get("state")==expected:return f"{a.name}: "+("an bestätigt" if a.value else "aus bestätigt")
            time.sleep(.4)
        return "Befehl gesendet, Zustand NICHT bestätigt. Bitte prüfen; keine Wiederholung."
    if a.kind not in ("light","dim","state"):raise ValueError("Aktion nicht erlaubt.")
    entity=cfg["lights"][a.name]
    if not ENTITY.fullmatch(entity):raise ValueError("Nur Licht-Entitäten zulässig.")
    before=request(cfg,"/api/states/"+entity)
    if before.get("entity_id")!=entity or before.get("state") not in ("on","off"):raise ValueError("Lichtzustand nicht verfügbar; keine Aktion.")
    if a.kind=="state":return f"{a.name}: "+("an" if before["state"]=="on" else "aus")
    if a.kind=="dim" and (type(a.value) is not int or not 1<=a.value<=100):raise ValueError("Helligkeit ungültig.")
    if a.kind=="light" and type(a.value) is not bool:raise ValueError("Schaltwert ungültig.")
    on=a.kind=="dim" or a.value is True
    payload={"entity_id":entity}
    if a.kind=="dim":payload["brightness_pct"]=a.value
    request(cfg,"/api/services/light/turn_"+("on" if on else "off"),payload)
    for _ in range(5):
        state=request(cfg,"/api/states/"+entity)
        brightness=state.get("attributes",{}).get("brightness")
        if state.get("entity_id")==entity and state.get("state")==("on" if on else "off") and (a.kind!="dim" or isinstance(brightness,(int,float)) and abs(brightness/255*100-a.value)<=3):
            return f"{a.name}: "+(f"{a.value} % bestätigt" if a.kind=="dim" else ("an bestätigt" if on else "aus bestätigt"))
        time.sleep(.4)
    return "Befehl gesendet, Zustand NICHT bestätigt. Bitte prüfen; keine Wiederholung."
