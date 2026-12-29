"""Bounded local audio listener and deterministic voice routing. No network or disk audio."""
import json,queue,re,threading,time
from dataclasses import dataclass
from action_engine import parse,normalize
from router import classify,AUTO

@dataclass(frozen=True)
class Intent:
    kind:str
    value:object=None

def route(text,cfg):
    s=normalize(text).strip(" .!?")
    if s in ("ruhe","stopp","vorlesen stoppen","sei still"):return Intent("stop")
    if s in ("mikrofon aus","bereitschaft aus","hör auf zuzuhören"):return Intent("off")
    if s in ("licht küche","küchenlicht","licht"):
        return Intent("clarify","Bitte an oder aus sagen.")
    for prefix,kind in (("nachdenken persönlich","personal"),("denk nach persönlich","personal"),("persönlich","personal"),("denk nach","think"),("nachdenken","think"),("recherchiere","knowledge"),("wissensrecherche","knowledge")):
        if s==prefix:return Intent("clarify","Was soll ich dazu beantworten?")
        if s.startswith(prefix+" ") or s.startswith(prefix+":"):
            # Preserve spelling/case of question for recognition refinement below.
            return Intent(kind,s[len(prefix):].lstrip(" :"))
    a=parse(s,cfg)
    if a is None:
        m=re.fullmatch(r"licht (.+) (an|ein|aus)",s)
        if m:
            # Alias must be explicitly configured, no fuzzy or room guessing.
            candidates={m[1],m[1]+"licht","licht "+m[1]}
            if m[1]=="küche":candidates.add("küchenlicht")
            aliases=[alias for alias in candidates if alias in cfg["lights"]]
            if len(aliases)>1:return Intent("clarify","Mehrere Lichtfreigaben passen. Bitte exakten Namen sagen.")
            if aliases:a=parse("schalte "+aliases[0]+" "+m[2],cfg)
        else:
            m=re.fullmatch(r"(.+) (an|ein|aus)",s)
            if m and m[1] in cfg["lights"]:a=parse("schalte "+m[1]+" "+m[2],cfg)
            m=re.fullmatch(r"(.+) (\d{1,3}) prozent",s)
            if m and m[1] in cfg["lights"]:a=parse("dimme "+m[1]+" auf "+m[2]+" prozent",cfg)
    if a is not None:return Intent("action",a)
    target=classify(s,AUTO).target
    if target in ("clock","disk","ollama"):return Intent("read",target)
    return Intent("clarify","Kein eindeutiger Sprachbefehl. Sag beispielsweise Computer, denk nach, oder Computer, Licht Küche an.")

def utterance(result,armed=False):
    """Only final hypotheses with a confident leading activation word."""
    text=normalize(result.get("text",""))
    words=result.get("result") or []
    if not text or not words:return None
    if len(words)!=len(text.split()):return None
    try:
        values=[float(w["conf"]) for w in words]
        if not all(0<=v<=1 for v in values):return None
        conf=min(values)
    except (ValueError,TypeError,KeyError):return None
    if not armed:
        if text.split()[0]!="computer" or float(words[0]["conf"])<0.80:return None
        text=text[len("computer"):].strip()
    return text,conf

class Listener:
    def __init__(self,sd,device,model,emit):
        self.sd=sd;self.device=device;self.model=model;self.emit=emit
        self.stop_event=threading.Event();self.policy="normal";self.thread=None
        self.audio=queue.Queue(maxsize=24);self.overflow=threading.Event()
    def start(self):
        self.thread=threading.Thread(target=self.run,daemon=True);self.thread.start()
    def stop(self):self.stop_event.set()
    def alive(self):return self.thread is not None and self.thread.is_alive()
    def callback(self,indata,frames,timing,status):
        if self.stop_event.is_set():return
        if status:self.overflow.set()
        try:self.audio.put_nowait(bytes(indata))
        except queue.Full:self.overflow.set()
    def run(self):
        try:
            from vosk import Model,KaldiRecognizer,SetLogLevel
            SetLogLevel(-1);model=Model(str(self.model))
            rate=int(self.sd.query_devices(self.device)["default_samplerate"])
            rec=KaldiRecognizer(model,rate);rec.SetWords(True)
            armed_until=0.;last_policy=None;data=bytearray();cutoff=0.
            with self.sd.RawInputStream(device=self.device,channels=1,dtype="int16",samplerate=rate,blocksize=max(800,rate//10),callback=self.callback):
                self.emit("wake_status","Bereitschaft · Mikrofon an")
                while not self.stop_event.is_set():
                    try:chunk=self.audio.get(timeout=.2)
                    except queue.Empty:continue
                    now=time.monotonic();policy=self.policy
                    if self.overflow.is_set() or policy!=last_policy:
                        self.overflow.clear();rec.Reset();data.clear();armed_until=0;last_policy=policy;cutoff=now+.8
                        while not self.audio.empty():
                            try:self.audio.get_nowait()
                            except queue.Empty:break
                        continue
                    if policy=="pause" or now<cutoff:continue
                    if armed_until and now>armed_until:
                        armed_until=0;rec.Reset();data.clear()
                        self.emit("wake_status","Bereitschaft · Mikrofon an")
                    data.extend(chunk)
                    if len(data)>rate*2*20:
                        rec.Reset();data.clear();armed_until=0;continue
                    if rec.AcceptWaveform(chunk):
                        result=json.loads(rec.Result());parsed=utterance(result,now<armed_until)
                        pcm=bytes(data);data.clear();rec.Reset()
                        if parsed is None:continue
                        phrase,conf=parsed
                        if policy=="stop_only":
                            if phrase in ("ruhe","stopp","vorlesen stoppen"):self.emit("wake_command",(phrase,conf,b"",rate))
                            armed_until=0;continue
                        if not phrase:
                            armed_until=now+8;self.emit("wake_status","Computer erkannt · ich höre zu");continue
                        armed_until=0
                        self.emit("wake_command",(phrase,conf,pcm,rate))
                        # No second command until the UI has handled this one.
                        self.policy="pause";cutoff=now+1
        except Exception as e:self.emit("wake_error",str(e))
        finally:self.emit("wake_ended",None)
