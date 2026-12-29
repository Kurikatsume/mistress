"""Explicit per-profile source allowlists. No automatic discovery or indexing of private data."""
import json, os, re, tempfile
from pathlib import Path
DEFAULTS = ("Allgemein", "Freier Router", "Systemadministration", "Digitale Autonomie", "Krisenvorsorge", "Naturwissenschaften", "Queeres Wissen", "Persönliche Assistenz", "Sprachen", "Kreativ & Musik")
BOOK = re.compile(r"[A-Za-z0-9._-]{1,180}\Z")
MAX_BOOKS = 12

def valid_book(value):
    return isinstance(value,str) and bool(BOOK.fullmatch(value)) and value not in (".","..")

def default():
    return {"version":1,"active":"Allgemein","profiles":{name:{"books":[],"public":name=="Allgemein","strict":name!="Freier Router"} for name in DEFAULTS}}

def validate(d):
    if not isinstance(d,dict) or d.get("version")!=1 or not isinstance(d.get("profiles"),dict):
        raise ValueError("Ungültige Wissensprofil-Datei")
    profiles=d["profiles"]
    if not 1<=len(profiles)<=50 or d.get("active") not in profiles: raise ValueError("Ungültige Profil-Auswahl")
    for name,p in profiles.items():
        if not isinstance(name,str) or not name.strip() or len(name)>80 or not isinstance(p,dict): raise ValueError("Ungültiges Profil")
        books=p.get("books")
        if type(p.get("strict")) is not bool or type(p.get("public")) is not bool or not isinstance(books,list) or len(books)>MAX_BOOKS or not all(valid_book(b) for b in books) or len(set(books))!=len(books):
            raise ValueError("Ungültige Quellenliste")
    return d

class Profiles:
    def __init__(self,path):
        self.path=Path(path)
        self.data=self.load()
    def load(self):
        if not self.path.exists(): return default()
        return validate(json.loads(self.path.read_text(encoding="utf-8")))
    def save(self,data):
        validate(data)
        self.path.parent.mkdir(parents=True,exist_ok=True)
        fd,tmp=tempfile.mkstemp(prefix=".profiles-",dir=self.path.parent)
        try:
            with os.fdopen(fd,"w",encoding="utf-8") as f:
                json.dump(data,f,ensure_ascii=False,indent=2); f.flush(); os.fsync(f.fileno())
            os.replace(tmp,self.path)
        finally:
            if os.path.exists(tmp): os.unlink(tmp)
        self.data=self.load()
    def select(self,name):
        d=self.load(); d["active"]=name; self.save(d)
    def current(self):
        d=self.load(); return d["active"],d["profiles"][d["active"]]
