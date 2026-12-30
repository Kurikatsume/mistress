"""Read-only Assist discovery and native conversation, with no arbitrary tool dispatch."""
import base64, hashlib, json, os, re, socket, ssl, struct, time
from urllib.parse import urlsplit
from action_engine import origin, dpapi, api, normalize
from reliable_voice import clean

MAX=16*1024*1024
ID=re.compile(r"[a-z0-9_]+\.[a-z0-9_]+\Z")
class NativeError(RuntimeError):pass

class WS:
    """Small bounded RFC6455 JSON client; direct TLS, no proxy, redirects or extensions."""
    def __init__(self,cfg,*,token_provider=None):
        self.token_provider=token_provider;self.cfg=cfg;self.sock=None;self.reader=None;self.seq=0
    def __enter__(self):
        try:
            p=urlsplit(origin(self.cfg["url"],self.cfg["http"]))
            token=self.token_provider() if self.token_provider is not None else dpapi(base64.b64decode(self.cfg["token"],validate=True),True).decode()
            self.sock=socket.create_connection((p.hostname,p.port or (443 if p.scheme=="https" else 80)),timeout=8)
            if p.scheme=="https":self.sock=ssl.create_default_context().wrap_socket(self.sock,server_hostname=p.hostname)
            self.reader=self.sock.makefile("rb")
            key=base64.b64encode(os.urandom(16)).decode()
            self.sock.sendall((f"GET /api/websocket HTTP/1.1\r\nHost: {p.netloc}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n").encode("ascii"))
            status=self.reader.readline(4096)
            if not re.match(rb"HTTP/1\.[01] 101(?: |\r)",status):raise NativeError("WebSocket-Upgrade fehlgeschlagen.")
            headers={}
            for _ in range(64):
                line=self.reader.readline(4096)
                if line==b"\r\n":break
                if not line.endswith(b"\r\n") or b":" not in line:raise NativeError("Ungültige WebSocket-Header.")
                k,v=line.decode("ascii").split(":",1);k=k.lower()
                if k in headers:raise NativeError("Doppelter WebSocket-Header.")
                headers[k]=v.strip()
            else:raise NativeError("Zu viele WebSocket-Header.")
            want=base64.b64encode(hashlib.sha1((key+"258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode()).digest()).decode()
            if headers.get("sec-websocket-accept")!=want or headers.get("upgrade","").lower()!="websocket" or "upgrade" not in [x.strip().lower() for x in headers.get("connection","").split(",")] or "sec-websocket-extensions" in headers:raise NativeError("Ungültiger WebSocket-Handshake.")
            if self.receive().get("type")!="auth_required":raise NativeError("HA-Authentifizierung fehlt.")
            self.send({"type":"auth","access_token":token})
            if self.receive().get("type")!="auth_ok":raise NativeError("HA-Token abgelehnt.")
            return self
        except Exception as e:
            self.__exit__()
            if isinstance(e,NativeError):raise
            raise NativeError("WebSocket-Verbindung oder Authentifizierung fehlgeschlagen.") from None
    def __exit__(self,*args):
        if self.reader:self.reader.close()
        if self.sock:self.sock.close()
    def exact(self,n):
        data=self.reader.read(n)
        if len(data)!=n:raise NativeError("WebSocket-Verbindung beendet.")
        return data
    def frame(self,op,data):
        n=len(data);mask=os.urandom(4)
        head=bytes([0x80|op,0x80|(n if n<126 else 126 if n<65536 else 127)])
        if n>=126:head+=struct.pack("!H" if n<65536 else "!Q",n)
        self.sock.sendall(head+mask+bytes(v^mask[i%4] for i,v in enumerate(data)))
    def send(self,obj):self.frame(1,json.dumps(obj,ensure_ascii=False).encode())
    def receive(self):
        chunks=bytearray();started=False;deadline=time.monotonic()+15
        for _ in range(256):
            if time.monotonic()>deadline:raise NativeError("WebSocket-Zeitlimit.")
            a,b=self.exact(2);fin=bool(a&128);op=a&15;n=b&127
            if a&112 or b&128:raise NativeError("Ungültiger WebSocket-Frame.")
            if n==126:n=struct.unpack("!H",self.exact(2))[0]
            elif n==127:n=struct.unpack("!Q",self.exact(8))[0]
            if n>MAX or len(chunks)+n>MAX or (op>=8 and (not fin or n>125)):raise NativeError("WebSocket-Antwort zu groß oder ungültig.")
            data=self.exact(n)
            if op==8:raise NativeError("WebSocket geschlossen.")
            if op==9:self.frame(10,data);continue
            if op==10:continue
            if op==1 and not started:started=True
            elif op!=0 or not started:raise NativeError("Ungültige WebSocket-Nachricht.")
            chunks.extend(data)
            if fin:
                obj=json.loads(chunks)
                if not isinstance(obj,dict):raise NativeError("Ungültige HA-Nachricht.")
                return obj
        raise NativeError("Zu viele WebSocket-Frames.")
    def call(self,kind):
        self.seq+=1;self.send({"id":self.seq,"type":kind})
        for _ in range(32):
            result=self.receive()
            if result.get("id")!=self.seq:continue
            if result.get("type")!="result" or result.get("success") is not True:raise NativeError("HA-Schnittstelle nicht verfügbar oder Berechtigung fehlt: "+kind)
            return result.get("result")
        raise NativeError("Keine passende HA-Antwort.")

def names(*values):
    return tuple(dict.fromkeys(v.strip()[:120] for v in values if isinstance(v,str) and v.strip() and not any(ord(c)<32 for c in v)))
def aliases(row):
    x=row.get("aliases",[])
    return x if isinstance(x,list) else []
def build_catalog(exposure,entities,areas,devices,states):
    if not isinstance(exposure,dict) or not isinstance(exposure.get("exposed_entities"),dict):raise NativeError("Unbekanntes Assist-Freigabeformat.")
    if not all(isinstance(v,list) and all(isinstance(x,dict) for x in v) for v in (entities,areas,devices,states)):raise NativeError("Unbekanntes Registry-Format.")
    reg={x.get("entity_id"):x for x in entities};area={x.get("area_id"):x for x in areas};dev={x.get("id"):x for x in devices};state={x.get("entity_id"):x for x in states}
    out={}
    for eid,flags in exposure["exposed_entities"].items():
        if not isinstance(eid,str) or not ID.fullmatch(eid) or not isinstance(flags,dict) or flags.get("conversation") is not True:continue
        row=reg.get(eid,{})
        if row.get("disabled_by") or eid not in state:continue
        s=state[eid];attrs=s.get("attributes") or {};room=area.get(row.get("area_id") or dev.get(row.get("device_id"),{}).get("area_id"),{})
        out[eid]={"domain":eid.split(".")[0],"names":names(row.get("name"),attrs.get("friendly_name"),row.get("original_name"),*aliases(row)),"room":names(room.get("name"),*aliases(room))}
    return out

class Catalog(dict):
    agent_id="conversation.home_assistant"

def discover(cfg,connect=WS,*,external_token=False):
    if not cfg.get("url") or not (cfg.get("token") or external_token):raise NativeError("Home Assistant zuerst verbinden.")
    with connect(cfg) as ws:
        raw=ws.call("conversation/agent/list")
        agents=raw.get("agents",[]) if isinstance(raw,dict) else raw
        if not isinstance(agents,list):raise NativeError("Unbekanntes Conversation-Agentenformat.")
        ids={x.get("id") for x in agents if isinstance(x,dict) and isinstance(x.get("id"),str)}
        agent=next((x for x in ("conversation.home_assistant","homeassistant") if x in ids),None)
        if not agent:raise NativeError("Eingebauter Home-Assistant-Agent nicht gefunden. Kein Cloud-Ersatz.")
        catalog=Catalog(build_catalog(ws.call("homeassistant/expose_entity/list"),ws.call("config/entity_registry/list"),ws.call("config/area_registry/list"),ws.call("config/device_registry/list"),ws.call("get_states")))
        catalog.agent_id=agent
        return catalog

def vocabulary(catalog):
    return ", ".join(dict.fromkeys(n for v in catalog.values() for n in (*v["names"],*v["room"])))[:900]
def describe(catalog):
    lines=[f"{len(catalog)} explizit für Assist freigegebene, vorhandene Entitäten (nur gelesen)."]
    for eid,x in sorted(catalog.items(),key=lambda z:(z[1]["room"],z[0])):
        lines.append(f"{' / '.join(x['room']) or 'Ohne Raum'} · {' / '.join(x['names']) or eid} · {eid}")
    return "\n".join(lines)
def pc_only(cfg):return {**cfg,"lights":{},"switches":{},"sensors":{}}
def is_ha_prompt(text,catalog):
    s=clean(text)
    if re.match(r"^(?:bitte )?home assistant\b",s):return True
    if re.match(r"^(?:bitte )?(?:schalte|dimme|licht|lampe|steckdose|aktiviere szene|drücke|betätige|status von)\b",s):return True
    if re.search(r"\b(?:an|aus|ein|prozent|status|temperatur|starte|aktiviere|drücke|betätige|ist|wie)\b",s):
        return any(re.search(r"(?<!\w)"+re.escape(normalize(n))+r"(?!\w)",s) for v in catalog.values() for n in (*v["names"],*v["room"]) if n)
    return False
def command_text(text):
    s=re.sub(r"^(?:computer|mistress)[ ,:.!?]+","",text.strip(),flags=re.I)
    s=re.sub(r"^(?:bitte )?home assistant[ ,:.!?]+","",s,flags=re.I).strip()
    if not s or len(s)>400 or any(ord(c)<32 for c in s):raise NativeError("Bitte einen einzelnen kurzen Gerätebefehl eingeben.")
    return s
def execute(cfg,text,catalog,request=api):
    if not catalog:raise NativeError("Keine bestätigten Assist-Freigaben. In Home Assistant prüfen.")
    s=command_text(text)
    if re.fullmatch(r"(?:licht|lampe)(?: [\wäöüß-]+){0,3}",normalize(s)) and not re.search(r"\b(an|ein|aus)\b",normalize(s)):raise NativeError("Bitte an, aus oder eine Helligkeit angeben.")
    # Exact explicit button alias only; HA conversation is otherwise sole executor.
    match=re.fullmatch(r"(?:bitte )?(?:drücke|betätige) (?:den |die |das )?(.+?)(?: bitte)?[.!]?",normalize(s))
    if match:
        target=match[1]
        candidates=[eid for eid,v in catalog.items() if any(normalize(n)==target for n in v["names"])]
        buttons=[eid for eid in candidates if catalog[eid]["domain"] in ("button","input_button")]
        if buttons:
            if len(candidates)!=1:raise NativeError("Buttonname ist mehrdeutig. In Home Assistant eindeutigen Alias vergeben.")
            eid=buttons[0];before=request(cfg,"/api/states/"+eid)
            if before.get("entity_id")!=eid or before.get("state") in (None,"unavailable"):raise NativeError("Button nicht verfügbar.")
            request(cfg,"/api/services/"+catalog[eid]["domain"]+"/press",{"entity_id":eid})
            try:
                after=request(cfg,"/api/states/"+eid)
                if after.get("entity_id")==eid and after.get("state") not in (None,"unknown","unavailable") and after["state"]!=before.get("state"):
                    return "Home Assistant: Button ausgelöst, Zustandszeitpunkt geändert. Folgewirkung nicht geprüft."
            except Exception:pass
            return "Home Assistant: Buttonaufruf akzeptiert; Auslösung nicht unabhängig bestätigt. Keine Wiederholung."
    if getattr(catalog,"agent_id","conversation.home_assistant") not in ("conversation.home_assistant","homeassistant"):raise NativeError("Nichtlokaler Agent gesperrt.")
    result=request(cfg,"/api/conversation/process",{"text":s,"language":"de","agent_id":getattr(catalog,"agent_id","conversation.home_assistant")})
    if not isinstance(result,dict) or not isinstance(result.get("response"),dict):raise NativeError("Unbekannte Conversation-Antwort. Keine Wiederholung.")
    response=result["response"];kind=response.get("response_type");data=response.get("data") or {}
    speech=response.get("speech",{}).get("plain",{}).get("speech","")
    speech=speech if isinstance(speech,str) else ""
    if kind=="error":return "Home Assistant konnte den Befehl nicht ausführen: "+(speech or "Unbekannter Fehler.")+"\nKeine Wiederholung."
    if kind not in ("action_done","query_answer"):raise NativeError("Unbekannter Antworttyp. Keine Wiederholung.")
    lines=[("Home Assistant meldet: " if kind=="action_done" else "Home Assistant antwortet: ")+(speech or kind)]
    if not isinstance(data,dict):return lines[0]+"\nKeine strukturierte Ergebnisprüfung möglich."
    for f in data.get("failed",[]) or []:
        if isinstance(f,dict):lines.append("Fehlgeschlagen: "+str(f.get("name") or f.get("id") or "unbekannt"))
    seen=set()
    expected=None
    norm=normalize(s).rstrip(".!?")
    if not re.match(r"^(?:ist|sind|wie|was|status)\b",norm):
        if re.search(r"\b(?:an|ein)\s*(?:bitte)?$",norm):expected="on"
        elif re.search(r"\baus\s*(?:bitte)?$",norm):expected="off"
    for entry in data.get("success",[]) or []:
        if not isinstance(entry,dict):continue
        eid=entry.get("id")
        if not isinstance(eid,str) or eid not in catalog or eid in seen:continue
        seen.add(eid)
        try:
            state=request(cfg,"/api/states/"+eid)
            if state.get("entity_id")!=eid or state.get("state") in (None,"unknown","unavailable"):raise ValueError()
            value=str(state["state"])
            brightness=(state.get("attributes") or {}).get("brightness")
            if isinstance(brightness,(int,float)):value+=f" ({round(brightness/255*100)} %)"
            lines.append(f"{eid}: nachgelesen = {value}")
            if expected and catalog[eid]["domain"] in ("light","switch","fan","input_boolean"):
                lines.append("Sollzustand bestätigt." if state["state"]==expected else "Sollzustand NICHT bestätigt; keine Wiederholung.")
        except Exception:lines.append(eid+": Zustand nicht bestätigt")
    if kind=="action_done":lines.append("HA-Ausführungsmeldung; nachgelesene Zustände sind Momentaufnahmen, keine Garantie für physische oder Skript-Folgewirkung." if seen else "Keine einzeln prüfbaren Entitäten gemeldet; Folgewirkung nicht bestätigt.")
    return "\n".join(lines)
