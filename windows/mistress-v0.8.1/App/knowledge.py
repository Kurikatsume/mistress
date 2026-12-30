"""Local knowledge, explicit memory and vocabulary. No external network."""
import sqlite3, re, json, pathlib, contextlib, datetime
from html.parser import HTMLParser
from urllib.parse import urlencode,urljoin,urlsplit
from urllib.request import build_opener, ProxyHandler, HTTPRedirectHandler
import xml.etree.ElementTree as ET

SEED = ("Tschunk","Entropia","CCC","Chaos Communication Congress","Mistress","Ollama","Pi-hole","Paperless-ngx","Nextcloud","Home Assistant","Tailscale","ServCunt","FLINTA")
STOP=set("der die das den dem des ein eine einer und oder von für mit ist sind war wie was wo wer wann warum welche welcher welchen ich du mir mein meine bitte rezept zutaten brauche benötige hat haben noch jetzt zwingend erforderlich".split())
def terms(q):
    return list(dict.fromkeys(w for w in re.findall(r"[^\W_]+",q.casefold()) if len(w)>2 and w not in STOP))[:12]
def clean(s, n): return str(s).strip()[:n]
def stamp(): return datetime.datetime.now().astimezone().isoformat()
class Store:
    def __init__(self, root):
        self.root=pathlib.Path(root)
        self.root.mkdir(parents=True,exist_ok=True)
        for scope in ("public","private"):
            with self.db(scope) as c:
                c.execute("CREATE TABLE IF NOT EXISTS notes(id INTEGER PRIMARY KEY, kind TEXT, title TEXT NOT NULL, body TEXT NOT NULL, source TEXT NOT NULL, created TEXT NOT NULL)")
                c.execute("CREATE VIRTUAL TABLE IF NOT EXISTS search USING fts5(title,body,content='notes',content_rowid='id',tokenize='unicode61 remove_diacritics 2')")
                c.executescript("""
CREATE TRIGGER IF NOT EXISTS notes_ai AFTER INSERT ON notes BEGIN INSERT INTO search(rowid,title,body) VALUES(new.id,new.title,new.body); END;
CREATE TRIGGER IF NOT EXISTS notes_ad AFTER DELETE ON notes BEGIN INSERT INTO search(search,rowid,title,body) VALUES('delete',old.id,old.title,old.body); END;
CREATE TRIGGER IF NOT EXISTS notes_au AFTER UPDATE ON notes BEGIN INSERT INTO search(search,rowid,title,body) VALUES('delete',old.id,old.title,old.body); INSERT INTO search(rowid,title,body) VALUES(new.id,new.title,new.body); END;
""")
                if scope=="private":
                    c.execute("CREATE TABLE IF NOT EXISTS vocab(term TEXT PRIMARY KEY COLLATE NOCASE)")
                    c.execute("CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY,value TEXT NOT NULL)")
                    if not c.execute("SELECT 1 FROM settings WHERE key='seeded'").fetchone():
                        c.executemany("INSERT OR IGNORE INTO vocab VALUES(?)",[(v,) for v in SEED])
                        c.execute("INSERT INTO settings VALUES('seeded','1')")
    @contextlib.contextmanager
    def db(self, scope):
        if scope not in ("public","private"): raise ValueError("Bereich ungültig")
        c=sqlite3.connect(self.root/(scope+".sqlite3"),timeout=10)
        try:
            with c: yield c
        finally: c.close()
    def vocabulary(self):
        with self.db("private") as c: return [r[0] for r in c.execute("SELECT term FROM vocab ORDER BY term")]
    def hint(self): return ", ".join(self.vocabulary())[:500]
    def add_vocab(self, term):
        term=clean(term,80)
        if not term: raise ValueError("Leerer Begriff")
        with self.db("private") as c: c.execute("INSERT OR IGNORE INTO vocab VALUES(?)",(term,))
    def remove_vocab(self, term):
        with self.db("private") as c: c.execute("DELETE FROM vocab WHERE term=?",(term,))
    def save(self,scope,kind,title,body,source,ident=None):
        if kind not in ("knowledge","memory") or (kind=="memory" and scope!="private"): raise ValueError("Memory bleibt privat")
        title,body,source=clean(title,180),clean(body,120000),clean(source,400)
        if not title or not body or not source: raise ValueError("Titel, Inhalt und Quelle erforderlich")
        with self.db(scope) as c:
            if ident is None:
                return c.execute("INSERT INTO notes(kind,title,body,source,created) VALUES(?,?,?,?,?)",(kind,title,body,source,stamp())).lastrowid
            c.execute("UPDATE notes SET kind=?,title=?,body=?,source=? WHERE id=?",(kind,title,body,source,ident))
            return ident
    def list(self,scope):
        with self.db(scope) as c:
            return c.execute("SELECT id,kind,title,body,source FROM notes ORDER BY id DESC").fetchall()
    def remove(self,scope,ident):
        with self.db(scope) as c: c.execute("DELETE FROM notes WHERE id=?",(ident,))
    def search(self,q,private=False):
        words=terms(q)
        if not words: return []
        expression=" OR ".join('"'+w+'"' for w in words)
        out=[]
        for scope in (("public","private") if private else ("public",)):
            with self.db(scope) as c:
                rows=c.execute("""SELECT notes.title, snippet(search,1,'','',' … ',32),notes.source,notes.kind
                     FROM search JOIN notes ON notes.id=search.rowid WHERE search MATCH ? ORDER BY bm25(search,4,1) LIMIT 3""",(expression,)).fetchall()
                out.extend(dict(title=t,text=b[:700],source=s,scope=scope,kind=k) for t,b,s,k in rows)
        return out[:5]
    def export(self,scope,path):
        data={"scope":scope,"notes":self.list(scope)}
        if scope=="private": data["vocabulary"]=self.vocabulary()
        with open(path,"x",encoding="utf-8") as f: json.dump(data,f,ensure_ascii=False,indent=2)

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*a,**kw): raise ValueError("Weiterleitung gesperrt")
class Text(HTMLParser):
    def __init__(self): super().__init__(convert_charrefs=True); self.parts=[]; self.skip=0
    def handle_starttag(self,tag,attrs):
        if tag in ("script","style"): self.skip+=1
    def handle_endtag(self,tag):
        if tag in ("script","style"): self.skip=max(0,self.skip-1)
    def handle_data(self,d):
        if not self.skip: self.parts.append(d)
def plain(s):
    p=Text(); p.feed(s or ""); return " ".join(" ".join(p.parts).split())
BASE="http://127.0.0.1:8080"
def kiwix_search(q, book):
    """Fixed loopback public Kiwix API; only selected archive, no redirects."""
    if not re.fullmatch(r"[a-zA-Z0-9._-]{1,180}",book): raise ValueError("Ungültiger ZIM-Name")
    url=BASE+"/search?"+urlencode({"pattern":q[:200],"books.name":book,"format":"xml","pageLength":3})
    with build_opener(ProxyHandler({}),NoRedirect()).open(url,timeout=8) as r:
        raw=r.read(1024*1024+1)
    if len(raw)>1024*1024 or b"<!DOCTYPE" in raw.upper() or b"<!ENTITY" in raw.upper(): raise ValueError("Ungültiges XML")
    root=ET.fromstring(raw); out=[]
    for item in root.findall(".//item")[:3]:
        title=plain(item.findtext("title")); excerpt=plain(item.findtext("description"))
        link=urljoin(BASE+"/",item.findtext("link") or "")
        p=urlsplit(link)
        if p.scheme!="http" or p.netloc!="127.0.0.1:8080" or not p.path.startswith("/content/"): continue
        if title and excerpt:
            out.append(dict(title=title[:180],text=excerpt[:700],source=link[:400],scope="public",kind="kiwix"))
    return out

def context_for(rows):
    """Bound untrusted source data, with exact source identifiers."""
    entries=[]
    for r in rows[:5]:
        entries.append(dict(id=len(entries)+1,title=r["title"][:160],excerpt=r["text"][:500],source=r["source"]))
    return entries
