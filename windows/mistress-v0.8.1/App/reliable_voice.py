"""Deterministic, allowlisted command grammar and offline speech quality gate."""
import math,re
from action_engine import Action,normalize,parse,api
SMART={"light","dim","state","switch","switch_state","sensor"}
UNITS={"null":0,"eins":1,"ein":1,"zwei":2,"drei":3,"vier":4,"fünf":5,"sechs":6,"sieben":7,"acht":8,"neun":9}
TENS={"zehn":10,"zwanzig":20,"dreissig":30,"vierzig":40,"fünfzig":50,"sechzig":60,"siebzig":70,"achtzig":80,"neunzig":90,"hundert":100,"einhundert":100,"elf":11,"zwölf":12,"dreizehn":13,"vierzehn":14,"fünfzehn":15,"sechzehn":16,"siebzehn":17,"achtzehn":18,"neunzehn":19}
def number(value):
    value=normalize(value).replace(" ","")
    if value.isascii() and value.isdigit() and len(value)<=3:return int(value)
    if value in UNITS:return UNITS[value]
    if value in TENS:return TENS[value]
    a,sep,b=value.partition("und")
    if sep and a in UNITS and 20<=TENS.get(b,0)<=90:return UNITS[a]+TENS[b]
    return None

def clean(text):
    s=normalize(text).strip(" .!?")
    return re.sub(r"^(?:computer|mistress)(?:[ ,:.!?]+|$)","",s,count=1)

def specs(cfg):
    """Match only approved aliases; a duplicate alias in another domain is ambiguous."""
    for key,kind in (("lights","light"),("switches","switch"),("sensors","sensor")):
        for name in cfg.get(key,{}):
            yield name,kind

def names_for(name,kind):
    names={name}
    if kind=="light":
        names.update(("licht "+name,name+" licht","lampe "+name,"licht in "+name,"licht in der "+name,"licht im "+name))
        if name.endswith("licht") and len(name)>5:
            stem=name[:-5];names.update((stem,"licht "+stem,stem+" licht"))
            if stem=="küchen":names.update(("küche","licht küche","licht in der küche"))
    if kind=="switch":names.add("steckdose "+name)
    return names

def command(text,cfg):
    s=clean(text)
    s=re.sub(r"^bitte ","",s)
    s=re.sub(r" bitte$","",s)
    # No negation, chaining, query interpreted as write, or approximate matches.
    if re.search(r"\b(?:nicht|kein\w*|niemals|und dann|oder|sondern)\b",s):return None
    matches=[]
    for name,kind in specs(cfg):
        for target in names_for(name,kind):
            t=re.escape(target)
            switch=re.fullmatch(r"(?:(?:schalte|mach|mache) (?:das |die |den )?)?"+t+r" (an|ein|aus)",s)
            if switch and kind in ("light","switch"):matches.append(Action(kind,name,switch[1]!="aus"))
            state=re.fullmatch(r"(?:status von |ist |wie ist (?:der status von )?)"+t+r"(?: an| aus)?",s)
            if state or (kind=="sensor" and s in ("wie warm ist es "+target,"wie warm ist es in "+target,"wie warm ist es in der "+target,"wie warm ist es im "+target,"wie hoch ist "+target)):
                matches.append(Action({"light":"state","switch":"switch_state","sensor":"sensor"}[kind],name))
            dim=re.fullmatch(r"(?:(?:dimme|stelle) (?:das |die )?)?"+t+r" (?:auf )?([\w ]+?)\s*(?:%|prozent)",s)
            if dim and kind=="light":
                n=number(dim[1])
                if n is not None and 1<=n<=100:matches.append(Action("dim",name,n))
    unique=set(matches)
    return next(iter(unique)) if len(unique)==1 else None

def device_like(text,cfg):
    s=clean(text)
    if re.match(r"^(?:bitte )?(?:schalte|dimme|licht|lampe|steckdose|home assistant|status von)\b",s):return True
    if re.match(r"^(?:bitte )?(?:mach(?:e)?|stelle|schalte|dimme)\b",s) and re.search(r"\b(?:licht|lampe[n]?|steckdose[n]?)\b",s):return True
    if re.match(r"^computer\b",normalize(text)):return True
    return any(s.startswith(n+" ") or s==n for n,_ in specs(cfg))

def vocabulary(cfg,extra=""):
    # Bias with names only, never full executable commands.
    words=[]
    for name,kind in sorted(specs(cfg)):
        words.append(name)
        if kind=="light" and name=="küchenlicht":words.append("Küche")
    return ", ".join(words)[:500]+(" · "+extra[:1100] if extra else "")

def decode(model,audio,cfg,extra=""):
    hint=vocabulary(cfg,extra)
    segments,_=model.transcribe(audio,language="de",beam_size=5,temperature=0.0,vad_filter=True,condition_on_previous_text=False,initial_prompt=hint or None)
    segments=list(segments)
    text=" ".join(x.text.strip() for x in segments).strip()
    # Scores are heuristics, not calibrated probabilities.
    quality=bool(segments) and all(math.isfinite(x.avg_logprob) and x.avg_logprob>=-1.0 and math.isfinite(x.no_speech_prob) and x.no_speech_prob<=.6 for x in segments)
    return text,quality

def connection_test(cfg,request=api):
    if not cfg.get("url") or not cfg.get("token"):return "Nicht verbunden. Bitte Serveradresse und Token einrichten."
    result=request(cfg,"/api/")
    if not isinstance(result,dict) or result.get("message")!="API running.":raise RuntimeError("Keine bestätigte Home-Assistant-API.")
    lines=["Home Assistant: verbunden · Token akzeptiert (nur Lesezugriffe)"]
    for key in ("lights","switches","sensors"):
        for name,entity in cfg.get(key,{}).items():
            try:
                state=request(cfg,"/api/states/"+entity)
                valid=state.get("entity_id")==entity and state.get("state") not in (None,"unknown","unavailable")
                lines.append(f"{name}: "+(str(state["state"]) if valid else "nicht verfügbar"))
            except Exception:lines.append(f"{name}: Abfrage fehlgeschlagen")
    if len(lines)==1:lines.append("Noch keine Geräte freigegeben.")
    return "\n".join(lines)
