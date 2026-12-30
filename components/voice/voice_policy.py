"""Small deterministic voice authorization policy, independent of GUI and LLM."""
import re,unicodedata

ENTITY=re.compile(r"light\.[a-z0-9_]+\Z")

def normalize(text):
    return " ".join(unicodedata.normalize("NFKC",text).casefold().strip().split())

def command_text(text):
    phrase=re.sub(r"^(?:computer|mistress)[ ,:.!?]+","",text.strip(),flags=re.I)
    phrase=re.sub(r"^(?:bitte )?home assistant[ ,:.!?]+","",phrase,flags=re.I).strip()
    if not phrase or len(phrase)>400 or any(ord(c)<32 for c in phrase):
        raise ValueError("Bitte einen einzelnen kurzen Gerätebefehl eingeben.")
    return phrase

def light_target(text, catalog):
    """Match one exact exposed light alias and explicit on/off; no group or fuzzy match."""
    try:
        phrase=normalize(command_text(text)).rstrip(".!?")
    except (ValueError,RuntimeError,AttributeError):
        return None
    match=re.fullmatch(r"(?:bitte )?(?:schalte )?(?:(?:das|die|den) )?(.+?) (an|ein|aus)(?: bitte)?",phrase)
    if not match:
        return None
    alias=match[1]
    if alias in ("licht","lichter","lampe","lampen","alle","alles") or re.search(r"\b(?:alle|alles|nicht|und|oder)\b",alias):
        return None
    matches=[]
    for eid,item in catalog.items():
        labels={normalize(n) for n in item["names"]}
        # Room-qualified aliases are supported only if unambiguous across ALL entities.
        labels.update(normalize(n+" in "+r) for n in item["names"] for r in item["room"])
        if alias in labels or (ENTITY.fullmatch(eid) and any(alias in ("licht "+normalize(r),"licht in "+normalize(r),"licht in der "+normalize(r),"licht im "+normalize(r)) for r in item["room"])):
            matches.append(eid)
    if len(matches)!=1 or not ENTITY.fullmatch(matches[0]):
        return None
    return matches[0], "off" if match[2]=="aus" else "on"

def agreed_light(rough, refined, catalog):
    first=light_target(rough,catalog)
    return first if first is not None and first==light_target(refined,catalog) else None

def apply_light(cfg,target,catalog,request):
    """Refresh permissions before calling this function; no retry or fallback on failure."""
    eid,wanted=target
    if not ENTITY.fullmatch(eid) or eid not in catalog or wanted not in ("on","off"):
        raise ValueError("Lichtfreigabe fehlt oder wurde geändert.")
    before=request(cfg,"/api/states/"+eid)
    if before.get("entity_id")!=eid or before.get("state") not in ("on","off"):
        raise ValueError("Lampe nicht erreichbar. Kein Schaltbefehl.")
    if before["state"]==wanted:
        return "Licht bereits im gewünschten Zustand."
    request(cfg,"/api/services/light/turn_"+wanted,{"entity_id":eid})
    try:
        after=request(cfg,"/api/states/"+eid)
        if after.get("entity_id")==eid and after.get("state")==wanted:
            return "Home Assistant: Sollzustand bestätigt (Gerätezustand laut HA)."
    except Exception:
        pass
    return "Home Assistant: Sollzustand nicht bestätigt. Keine Wiederholung; bitte prüfen."
