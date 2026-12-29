"""Mistress Voice: transport, bounded session and metrics; no audio or GUI dependency."""
import json, csv, io, wave, datetime, urllib.request, urllib.error
from pathlib import Path
from collections import defaultdict

MODEL = "qwen2.5:7b"
LOCAL = "http://127.0.0.1:11435"
ensure_local = lambda: None
SYSTEM = "Du bist Mistress, Kuris lokale Sprachassistenz. Antworte auf Deutsch, klar und kurz, fuer Sprachausgabe geeignet. Sage, wenn du etwas nicht weisst. Du hast keinen Zugriff auf Dateien, Geraete oder Internet und fuehrst keine Befehle aus."
MAX_CHARS = 5000

class VoiceError(Exception): pass

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        raise VoiceError("HTTP-Weiterleitung blockiert.")

def http_json(url, payload=None, key=None, timeout=180, local=False):
    if local and url.startswith(LOCAL+"/"): ensure_local()
    headers = {"Accept":"application/json"}
    data = None
    if payload is not None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        headers["Content-Type"] = "application/json"
    if key: headers["Authorization"] = "Bearer " + key
    request = urllib.request.Request(url, data=data, headers=headers)
    # Disable system proxies for localhost and block redirects everywhere.
    handlers = [NoRedirect()]
    if local: handlers.append(urllib.request.ProxyHandler({}))
    try:
        with urllib.request.build_opener(*handlers).open(request, timeout=timeout) as response:
            return json.load(response)
    except urllib.error.HTTPError as e:
        raise VoiceError(f"HTTP {e.code}: " + ("Ollama antwortet nicht korrekt." if local else "API-Anfrage abgelehnt; Modell, Schluessel und Kontingent pruefen.")) from None
    except (urllib.error.URLError, TimeoutError, OSError, ValueError):
        raise VoiceError("Ollama nicht erreichbar oder Zeitlimit." if local else "Cloud-API nicht erreichbar oder Zeitlimit.") from None

def validate_prompt(prompt):
    prompt=prompt.strip()
    if not prompt: raise VoiceError("Kein Text vorhanden.")
    if len(prompt)>MAX_CHARS: raise VoiceError("Bitte auf maximal 5000 Zeichen kuerzen oder aufteilen.")
    return prompt

def messages_for(prompt, history):
    prompt=validate_prompt(prompt)
    result=[{"role":"system","content":SYSTEM}]
    kept=[]; remaining=max(0, 5000-len(prompt))
    for user, assistant in reversed(history[-3:]):
        if len(user)+len(assistant)>remaining: break
        kept.insert(0,(user,assistant)); remaining-=len(user)+len(assistant)
    for user,assistant in kept:
        result.extend([{"role":"user","content":user},{"role":"assistant","content":assistant}])
    result.append({"role":"user","content":prompt})
    return result

def local_chat(prompt, history, model=MODEL):
    tags=http_json(LOCAL+"/api/tags",timeout=8,local=True)
    names={m.get("name") or m.get("model") for m in tags.get("models",[])}
    if model not in names: raise VoiceError("Modell fehlt: bitte ollama pull "+model+" ausfuehren.")
    r=http_json(LOCAL+"/api/chat", {"model":model,"messages":messages_for(prompt,history),
        "stream":False,"options":{"num_ctx":4096,"num_predict":384,"temperature":0.4},"keep_alive":"2m"},local=True)
    answer=r.get("message",{}).get("content","").strip()
    if not answer: raise VoiceError("Ollama lieferte keine Textantwort.")
    return answer, {"model":model,"route":"local","input":r.get("prompt_eval_count"),"output":r.get("eval_count"),
        "eval_ns":r.get("eval_duration"),"total_ns":r.get("total_duration"),"cached_input":r.get("prompt_eval_cached_count")}

def cloud_chat(prompt, key, model):
    # Only the explicitly approved current prompt; no local history or files.
    prompt=validate_prompt(prompt)
    if not key.strip() or not model.strip(): raise VoiceError("API-Schluessel und API-Modell erforderlich.")
    r=http_json("https://api.openai.com/v1/responses",{"model":model.strip(),"input":prompt,
        "max_output_tokens":768,"store":False},key=key.strip())
    pieces=[]
    for item in r.get("output",[]):
        if item.get("type")=="message":
            for part in item.get("content",[]):
                if part.get("type")=="output_text": pieces.append(part.get("text",""))
    usage=r.get("usage") or {}
    return "\n".join(pieces).strip() or "(Keine sichtbare Textantwort; API-Status: "+str(r.get("status","unbekannt"))+")", {
        "model":model.strip(),"route":"cloud","input":usage.get("input_tokens"),"output":usage.get("output_tokens"),
        "eval_ns":None,"total_ns":None,"cached_input":(usage.get("input_tokens_details") or {}).get("cached_tokens")}

FIELDS=["timestamp","route","model","input","output","cached_input","eval_ns","total_ns","audio_seconds"]
def append_metric(path, data):
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    new=not path.exists() or path.stat().st_size==0
    with path.open("a",encoding="utf-8",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=FIELDS,extrasaction="ignore")
        if new: writer.writeheader()
        writer.writerow({"timestamp":datetime.datetime.now().astimezone().isoformat(),**data})

def today_metrics(path):
    counts=defaultdict(lambda:[0,0,0])
    path=Path(path)
    if path.exists():
        with path.open(encoding="utf-8",newline="") as f:
            for r in csv.DictReader(f):
                if r.get("timestamp","")[:10]==datetime.date.today().isoformat():
                    route=r.get("route","unknown"); counts[route][0]+=1
                    for i,k in ((1,"input"),(2,"output")):
                        try: counts[route][i]+=int(r[k])
                        except (ValueError,TypeError,KeyError): pass
    return dict(counts)

def wav_buffer(pcm,rate):
    b=io.BytesIO()
    with wave.open(b,"wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(pcm)
    b.seek(0)
    return b
