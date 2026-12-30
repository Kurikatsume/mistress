"""Bounded, atomic, scope-separated local Markdown/TXT indexing."""
import codecs, hashlib, os, re, shutil, sqlite3, stat
from pathlib import Path
from contextlib import closing
from datetime import datetime
from knowledge import terms

LIMIT=1024**3
CHUNK=3000
BLOCK=8192
RESERVE=1024**3
SCHEMA="""
CREATE TABLE IF NOT EXISTS documents(id INTEGER PRIMARY KEY, sha TEXT UNIQUE NOT NULL, title TEXT NOT NULL, source TEXT NOT NULL, name TEXT NOT NULL, bytes INTEGER NOT NULL, chunks INTEGER NOT NULL DEFAULT 0, enabled INTEGER NOT NULL DEFAULT 1, created TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS passages(id INTEGER PRIMARY KEY, docid INTEGER NOT NULL REFERENCES documents(id), part INTEGER NOT NULL, chapter TEXT NOT NULL, body TEXT NOT NULL, UNIQUE(docid,part));
CREATE VIRTUAL TABLE IF NOT EXISTS passage_search USING fts5(chapter,body,content='passages',content_rowid='id',tokenize='unicode61 remove_diacritics 2');
CREATE TRIGGER IF NOT EXISTS passages_ai AFTER INSERT ON passages BEGIN INSERT INTO passage_search(rowid,chapter,body) VALUES(new.id,new.chapter,new.body); END;
"""
class Duplicate(ValueError): pass
class Cancelled(ValueError): pass

def database(root,scope):
    if scope not in ("private","public"):raise ValueError("Ungültiger Bereich")
    return Path(root)/("large-"+scope+".sqlite3")

def connect(path,write=False):
    if write:c=sqlite3.connect(path,timeout=10)
    else:c=sqlite3.connect(path.resolve().as_uri()+"?mode=ro",uri=True,timeout=5)
    c.execute("PRAGMA cache_size=-16384")
    c.execute("PRAGMA temp_store=FILE")
    c.execute("PRAGMA foreign_keys=ON")
    if write:c.execute("PRAGMA synchronous=FULL")
    return c

def check_cancel(cancel):
    if cancel():raise Cancelled("Import abgebrochen; keine unvollständigen Abschnitte übernommen.")

def signature(s):
    return s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns

def room(root,required):
    if shutil.disk_usage(root).free<required:raise OSError("Zu wenig Speicherplatz für Index und Transaktion (inkl. Reserve).")

def clean_label(s,n):
    s=" ".join(str(s).split()).strip()
    if not s or len(s)>n:raise ValueError("Titel oder Quelle leer/zu lang")
    return s

def stream_passages(stream,expected,progress,cancel):
    """Yield bounded chunks and keep a running SHA256 over the exact source bytes.
    Long single lines are bounded, UTF-8 boundaries are preserved.
    """
    digest=hashlib.sha256(); decoder=codecs.getincrementaldecoder("utf-8-sig")(errors="strict")
    chapter="Ohne Überschrift"; buffer=""; consumed=0; line_start=True
    while True:
        check_cancel(cancel)
        raw=stream.readline(BLOCK)
        if not raw:break
        consumed+=len(raw);digest.update(raw)
        if consumed>expected or consumed>LIMIT:raise ValueError("Datei während Import gewachsen")
        value=decoder.decode(raw)
        if "\x00" in value:raise ValueError("Keine reine UTF-8-Textdatei (NUL-Zeichen)")
        # Only actual line starts can create headings; long lines are fragments.
        heading=re.match(r"^ {0,3}#{1,6}[ \t]+([^\r\n]+)",value) if line_start else None
        if heading:
            if buffer.strip():yield (chapter,buffer)
            buffer="";chapter=heading.group(1).strip().rstrip("#").strip()[:160] or "Ohne Überschrift"
        line_start=raw.endswith(b"\n")
        buffer+=value
        while len(buffer)>CHUNK:
            # Prefer a natural boundary without discarding any text.
            cut=max(buffer.rfind("\n",CHUNK//2,CHUNK+1),buffer.rfind(" ",CHUNK//2,CHUNK+1))
            cut=cut+1 if cut>=CHUNK//2 else CHUNK
            part,buffer=buffer[:cut],buffer[cut:]
            if part.strip():yield (chapter,part)
        progress(consumed,expected)
    buffer+=decoder.decode(b"",final=True)
    if buffer.strip():yield (chapter,buffer)
    if consumed!=expected:raise ValueError("Dateilänge während Import geändert")
    return digest.hexdigest()

def import_document(root,scope,file,title,source,cancel=lambda:False,progress=lambda phase,done,total:None):
    """Index the whole file in one transaction. Duplicate, cancellation and errors roll back."""
    root=Path(root);p=Path(file);db=database(root,scope)
    if p.suffix.lower() not in (".md",".txt",".markdown"):raise ValueError("Nur Markdown/TXT")
    title=clean_label(title,180);source=clean_label(source,350)
    if p.is_symlink():raise ValueError("Keine symbolischen Links")
    root.mkdir(exist_ok=True,parents=True)
    with p.open("rb") as f:
        initial=os.fstat(f.fileno());size=initial.st_size
        if not stat.S_ISREG(initial.st_mode) or not 0<size<=LIMIT:raise ValueError("Datei muss regulär sein und 1 Byte bis 1 GiB haben")
        room(root,RESERVE+4*size)
        # Preflight SHA256 avoids indexing a previously imported byte-identical file.
        h=hashlib.sha256();done=0
        while True:
            check_cancel(cancel);raw=f.read(1024*1024)
            if not raw:break
            done+=len(raw)
            if done>size:raise ValueError("Datei während Prüfung gewachsen")
            h.update(raw);progress("SHA256",done,size)
        if done!=size or signature(initial)!=signature(os.fstat(f.fileno())):raise ValueError("Datei verändert")
        sha=h.hexdigest()
        f.seek(0)
        with closing(connect(db,True)) as c:
            c.executescript(SCHEMA)
            c.execute("BEGIN IMMEDIATE")
            try:
                if c.execute("SELECT id FROM documents WHERE sha=?",(sha,)).fetchone():raise Duplicate("Byte-identische Datei in diesem Bereich bereits importiert.")
                ident=c.execute("INSERT INTO documents(sha,title,source,name,bytes,created) VALUES(?,?,?,?,?,?)",(sha,title,source,p.name,size,datetime.now().astimezone().isoformat())).lastrowid
                count=0;last=0
                def indexing(done,total):
                    nonlocal last
                    progress("Indexierung",done,total)
                    if done-last>=16*1024**2:room(root,RESERVE);last=done
                gen=stream_passages(f,size,indexing,cancel)
                while True:
                    try:chapter,body=next(gen)
                    except StopIteration as finished:
                        second_sha=finished.value;break
                    count+=1
                    c.execute("INSERT INTO passages(docid,part,chapter,body) VALUES(?,?,?,?)",(ident,count,chapter,body))
                check_cancel(cancel)
                if not count:raise ValueError("Kein Text enthalten")
                if second_sha!=sha or signature(initial)!=signature(os.fstat(f.fileno())) or signature(initial)!=signature(p.stat()):raise ValueError("Datei während Import verändert")
                room(root,RESERVE)
                c.execute("UPDATE documents SET chunks=? WHERE id=?",(count,ident))
                # Cancellation is honored until this final atomic commit begins.
                check_cancel(cancel);progress("Speichern",size,size);c.commit()
            except BaseException:
                c.rollback();raise
        return count,sha

def list_page(root,scope,offset=0):
    p=database(root,scope)
    if not p.exists():return [],0
    with closing(connect(p)) as c:
        total=c.execute("SELECT COUNT(*) FROM documents").fetchone()[0]
        rows=c.execute("SELECT id,title,name,bytes,chunks,enabled,sha FROM documents ORDER BY id DESC LIMIT 50 OFFSET ?",(max(0,offset),)).fetchall()
    return rows,total

def enabled(root,scope,ident,on):
    p=database(root,scope)
    with closing(connect(p,True)) as c, c:
        if c.execute("UPDATE documents SET enabled=? WHERE id=?",(int(bool(on)),ident)).rowcount!=1:raise ValueError("Dokument nicht gefunden")

def search(root,scope,q):
    words=terms(q);p=database(root,scope)
    if not words or not p.exists():return []
    expression=" OR ".join('"'+w+'"' for w in words)
    with closing(connect(p)) as c:
        rows=c.execute("""SELECT d.title,p.chapter,snippet(passage_search,1,'','',' … ',48),d.source,d.name,p.part,d.id
          FROM passage_search JOIN passages p ON p.id=passage_search.rowid JOIN documents d ON d.id=p.docid
          WHERE passage_search MATCH ? AND d.enabled=1 ORDER BY bm25(passage_search) LIMIT 3""",(expression,)).fetchall()
    return [dict(title=t+" – "+ch,text=snippet[:700],source=f"{source} | {name} | Abschnitt {part}",archive=f"{scope} / Dokument {ident}") for t,ch,snippet,source,name,part,ident in rows]
