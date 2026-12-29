"""Non-destructive side-by-side installation. Original runtime is never modified."""
import hashlib, json, os, shutil, sqlite3, stat, subprocess, sys, tempfile, contextlib, ctypes, time
from pathlib import Path
from datetime import datetime
PACKAGE=Path(__file__).resolve().parent
OLD=Path(os.environ.get("LOCALAPPDATA","."))/"MistressVoice"
ROOT=Path(r"E:\Mistress\Unified-0.5")
def digest(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def fail(s):raise RuntimeError(s)
def reparse(p):
    st=p.lstat()
    return p.is_symlink() or bool(getattr(st,"st_file_attributes",0)&0x400)
def files(root):
    if reparse(root):fail("Link/Reparsepunkt nicht erlaubt: "+str(root))
    if root.is_file():yield root;return
    if not root.is_dir():fail("Quelle fehlt: "+str(root))
    for p in sorted(root.iterdir()):
        if reparse(p):fail("Link/Reparsepunkt nicht erlaubt: "+str(p))
        if p.is_dir():yield from files(p)
        elif p.is_file():yield p
        else:fail("Spezialdatei: "+str(p))
def copy_verified(src,dst,records):
    if dst.exists():fail("Ziel existiert: "+str(dst))
    dst.parent.mkdir(parents=True,exist_ok=True)
    before=src.stat()
    print("Kopiere:",src,flush=True)
    shutil.copy2(src,dst)
    h=digest(src)
    after=src.stat()
    if (before.st_size,before.st_mtime_ns)!=(after.st_size,after.st_mtime_ns) or digest(dst)!=h:fail("Datei geändert oder Kopie fehlerhaft: "+str(src))
    records.append({"source":str(src),"target":str(dst),"sha256":h,"size":after.st_size,"mtime":after.st_mtime_ns})
def integrity(root):
    for p in files(root):
        if p.suffix.lower() not in (".db",".sqlite",".sqlite3"):continue
        with contextlib.closing(sqlite3.connect(p.resolve().as_uri()+"?mode=ro",uri=True,timeout=10)) as c:
            if c.execute("PRAGMA integrity_check").fetchall()!=[("ok",)]:fail("SQLite-Integrität: "+str(p))
        print("SQLite OK:",p.name)
def save(p,data):
    p.parent.mkdir(parents=True,exist_ok=True)
    tmp=p.with_suffix(".tmp")
    with tmp.open("w",encoding="utf-8") as f:json.dump(data,f,ensure_ascii=False,indent=2);f.flush();os.fsync(f.fileno())
    os.replace(tmp,p)
def check_package():
    m=json.loads((PACKAGE/"SHA256-PACKAGE.json").read_text())
    for name,h in m.items():
        p=PACKAGE/name
        if not p.is_file() or digest(p)!=h:fail("Paketdatei verändert: "+name)
    return m
def ps(script,env=None):
    exe=Path(os.environ["SystemRoot"])/"System32"/"WindowsPowerShell"/"v1.0"/"powershell.exe"
    return subprocess.check_output([str(exe),"-NoProfile","-NonInteractive","-Command","$ErrorActionPreference='Stop'; "+script],env=env,text=True,errors="replace",timeout=60).strip()
def ensure_closed(paths):
    # Tokenize Windows command lines using the OS parser. Match exact app script, never python.exe alone.
    rows=ps("Get-CimInstance Win32_Process | Where-Object { $_.Name -in 'python.exe','pythonw.exe' } | Select-Object ProcessId,CommandLine | ConvertTo-Json -Compress")
    data=json.loads(rows) if rows else []
    if isinstance(data,dict):data=[data]
    targets={os.path.normcase(os.path.abspath(p)) for p in paths}
    parse=ctypes.windll.shell32.CommandLineToArgvW
    parse.argtypes=[ctypes.c_wchar_p,ctypes.POINTER(ctypes.c_int)];parse.restype=ctypes.POINTER(ctypes.c_wchar_p)
    for row in data:
        cmd=row.get("CommandLine")
        if not cmd:continue
        n=ctypes.c_int(); argv=parse(cmd,ctypes.byref(n))
        if not argv:continue
        try:
            if any(os.path.normcase(os.path.abspath(argv[i])) in targets for i in range(1,n.value)):fail("Mistress-Fenster schließen. Keine Prozesse beendet.")
        finally:
            ctypes.windll.kernel32.LocalFree.argtypes=[ctypes.c_void_p];ctypes.windll.kernel32.LocalFree(argv)
def volume():
    k=ctypes.windll.kernel32
    if k.GetDriveTypeW("E:\\")!=3:fail("E: ist kein festes lokales Laufwerk.")
    fs=ctypes.create_unicode_buffer(32); serial=ctypes.c_uint32()
    if not k.GetVolumeInformationW("E:\\",None,0,ctypes.byref(serial),None,None,fs,32) or fs.value!="NTFS":fail("E: muss NTFS sein.")
    return serial.value
def desktop():
    return Path(ps("[Environment]::GetFolderPath('Desktop')"))
def shortcut(target,link):
    env=os.environ.copy();env.update(MISTRESS_LINK=str(link),MISTRESS_TARGET=str(target))
    ps("$w=New-Object -ComObject WScript.Shell; $s=$w.CreateShortcut($env:MISTRESS_LINK); $s.TargetPath=$env:MISTRESS_TARGET; $s.WorkingDirectory=Split-Path $env:MISTRESS_TARGET; $s.Description='Mistress'; $s.Save()",env)
def find_ollama():
    found=shutil.which("ollama.exe")
    p=Path(found) if found else Path(os.environ["LOCALAPPDATA"])/"Programs"/"Ollama"/"ollama.exe"
    if not p.is_file():fail("Ollama.exe nicht gefunden; bestehende Ollama-Installation prüfen.")
    return p.resolve()
def pycheck(py):
    subprocess.run([str(py),"-m","pip","check"],check=True,timeout=90)
    subprocess.run([str(py),"-c","import av, faster_whisper, sounddevice, tkinter, sqlite3; assert av.__version__=='18.1.1'; sqlite3.connect(':memory:').execute('CREATE VIRTUAL TABLE t USING fts5(x)')"],check=True,timeout=90)
def apply():
    manifest=check_package(); serial=volume()
    ensure_closed([OLD/"app.py",ROOT/"App"/"app.py"])
    expected=json.loads((PACKAGE/"BASELINE.json").read_text())
    for name,h in expected.items():
        if not (OLD/name).is_file() or digest(OLD/name)!=h:fail("v0.4-Ausgangsdatei weicht ab: "+name+"; Original unverändert.")
    if ROOT.exists():fail("Ziel existiert bereits. VERIFY oder ROLLBACK oder unterbrochene Installation manuell archivieren. Nichts überschrieben.")
    if ROOT.parent.exists() and reparse(ROOT.parent):fail("Ziel ist ein Reparsepunkt.")
    ola=find_ollama()
    om=Path(os.environ.get("OLLAMA_MODELS",str(Path.home()/".ollama"/"models"))).resolve()
    print("Ollama-Modelle:",om,"\nPython-Basis:",sys.base_prefix)
    print("Ollama-Programm bleibt als Windows-Systemabhängigkeit:",ola)
    print("Auditor und sonstige ~/.mistress-Daten bleiben unverändert.")
    if not (om/"manifests").is_dir():fail("Ollama-Modellordner fehlt. OLLAMA_MODELS prüfen.")
    if not (OLD/"whisper-base"/"model.bin").is_file():fail("Whisper base fehlt.")
    jobs=[]
    def add(src,dest):
        for p in files(src):jobs.append((p,dest/(p.relative_to(src)) if src.is_dir() else dest))
    add(Path(sys.base_prefix),ROOT/"Python")
    add(OLD/"whisper-base",ROOT/"Models"/"Whisper"/"base")
    for n in ("small","medium"):
        if (OLD/("whisper-"+n)).is_dir():add(OLD/("whisper-"+n),ROOT/"Models"/"Whisper"/n)
    add(om,ROOT/"Models"/"Ollama")
    add(OLD/"knowledge-memory",ROOT/"Knowledge"/"knowledge-memory")
    for n in ("metrics.csv",):
        if (OLD/n).exists():add(OLD/n,ROOT/n)
    # Existing public archives inside E:\Mistress\Knowledge\Archives stay in place.
    default=ROOT.parent/"Knowledge"/"Archives"
    print("Bestehendes Archivziel bleibt unverändert:",default)
    extra=input("Weiterer ZIM-Ordner zum Kopieren (Enter = keiner): ").strip().strip('"')
    if extra:
        src=Path(extra).resolve()
        if not src.is_dir() or ROOT in src.parents or src==ROOT or src in ROOT.parents:fail("Ungültiger Archivordner.")
        if src!=default:
            print("Gewählte zusätzliche Archive werden nach",ROOT/"Knowledge"/"Archives","kopiert.")
            for p in files(src):
                if p.suffix.lower()==".zim":jobs.append((p,ROOT/"Knowledge"/"Archives"/p.relative_to(src)))
    print("Alte Installation bleibt vollständig erhalten. Weitere Dateien/Backups dort:")
    print(", ".join(p.name for p in OLD.iterdir()))
    total=sum(p.stat().st_size for p,_ in jobs)
    reserve=sum(p.stat().st_size for p in files(OLD/"venv"))+2*2**30
    print(f"Kopien {total/2**30:.2f} GiB; Reserve Runtime {reserve/2**30:.2f} GiB; frei {shutil.disk_usage(ROOT.anchor).free/2**30:.2f} GiB")
    if shutil.disk_usage(ROOT.anchor).free<total+reserve:fail("Zu wenig Speicher.")
    if input("Mistress geschlossen, Ollama-Downloads beendet? KOPIEREN eingeben: ")!="KOPIEREN":fail("Abgebrochen.")
    ROOT.mkdir(parents=True)
    # Limit new private subtree to current user, SYSTEM, administrators. No changes elsewhere.
    env=os.environ.copy();env["MISTRESS_ROOT"]=str(ROOT)
    ps("$sid=[System.Security.Principal.WindowsIdentity]::GetCurrent().User.Value; & icacls.exe $env:MISTRESS_ROOT /inheritance:r /grant:r ('*'+$sid+':(OI)(CI)F') '*S-1-5-18:(OI)(CI)F' '*S-1-5-32-544:(OI)(CI)F'; if ($LASTEXITCODE -ne 0) {throw 'ACL fehlgeschlagen'}",env)
    state=ROOT/"Config"/"installation.json"
    cfg={"phase":"copying","volume":serial,"ollama_exe":str(ola),"source":str(OLD),"files":manifest}
    save(state,cfg)
    records=[]
    for src,dst in jobs:copy_verified(src,dst,records)
    ensure_closed([OLD/"app.py",ROOT/"App"/"app.py"])
    for r in records:
        st=Path(r["source"]).stat()
        if (st.st_size,st.st_mtime_ns)!=(r["size"],r["mtime"]):fail("Quelle während Kopie verändert.")
    save(ROOT/"Config"/"migration-hashes.json",records)
    integrity(ROOT/"Knowledge")
    for name,h in manifest.items():
        if name.startswith("App/"):
            dst=ROOT/name;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(PACKAGE/name,dst)
            if digest(dst)!=h:fail("Installierter Code abweichend: "+name)
    # A venv cannot safely be moved. Build a new one from the copied base Python.
    base=ROOT/"Python"/"python.exe";venv=ROOT/"Runtime"
    subprocess.run([str(base),"-m","venv",str(venv)],check=True,timeout=180)
    py=venv/"Scripts"/"python.exe"
    freeze=subprocess.check_output([sys.executable,"-m","pip","freeze"],text=True,timeout=60)
    # Only ordinary pinned distributions, never arbitrary URLs/local editable packages.
    import re
    lines=[x for x in freeze.splitlines() if x.strip()]
    if not all(re.fullmatch(r"[A-Za-z0-9_.-]+==[A-Za-z0-9_.+!-]+",x) for x in lines):fail("Unerwartete pip-Abhängigkeit; keine Installation.")
    if "av==18.1.1" not in lines:fail("PyAV-Pin fehlt.")
    req=ROOT/"Config"/"requirements-lock.txt";req.write_text("\n".join(lines)+"\n",encoding="utf-8")
    print("Neue Python-Umgebung benötigt exakt die alten Paketversionen.")
    if input("Einmaligen Paketdownload über PyPI erlauben? DOWNLOAD eingeben: ")!="DOWNLOAD":fail("Runtime nicht fertig. Alte Installation unverändert.")
    subprocess.run([str(py),"-m","pip","--isolated","install","--disable-pip-version-check","--index-url","https://pypi.org/simple","--only-binary=:all:","-r",str(req)],check=True)
    pycheck(py)
    for n in ("Mistress.cmd","WHISPER-MODELL.cmd","download_model.py"):
        shutil.copy2(PACKAGE/n,ROOT/n)
    cfg.update(phase="ready")
    save(state,cfg)
    verify()
    link=desktop()/"Mistress.lnk"
    if link.exists():shutil.copy2(link,ROOT/"Config"/"Mistress.previous.lnk")
    shortcut(ROOT/"Mistress.cmd",link)
    cfg["phase"]="installed";save(state,cfg)
    print("INSTALLATION OK. Alte Installation bleibt erhalten. Desktop: Mistress.")
def verify():
    cfg=json.loads((ROOT/"Config"/"installation.json").read_text())
    if cfg["phase"] not in ("ready","installed","rolled_back") or volume()!=cfg["volume"]:fail("Installation nicht vollständig oder falsches Laufwerk.")
    for name,h in cfg["files"].items():
        if name.startswith("App/") or name in ("Mistress.cmd","WHISPER-MODELL.cmd","download_model.py"):
            actual=digest(ROOT/name);print(name,actual,"OK" if actual==h else "ABWEICHUNG")
            if actual!=h:fail("Code-Hash falsch.")
    integrity(ROOT/"Knowledge")
    pycheck(ROOT/"Runtime"/"Scripts"/"python.exe")
    print("VERIFY OK.")
def backup():
    verify()
    ensure_closed([ROOT/"App"/"app.py"])
    raw=input("Vorhandener Zielordner auf einem anderen Datenträger: ").strip().strip('"')
    if not raw:fail("Abgebrochen.")
    parent=Path(raw).resolve()
    if not parent.is_dir() or parent.drive.casefold()==ROOT.drive.casefold() or reparse(parent):fail("Anderes Laufwerk und vorhandenen Ordner wählen.")
    print("Sicherung enthält private Daten. Ziel muss vertrauenswürdig sein. Anderer Laufwerksbuchstabe garantiert keine andere physische Platte.")
    if input("SICHERN eingeben: ")!="SICHERN":fail("Abgebrochen.")
    target=parent/("Mistress-0.5-"+datetime.now().strftime("%Y%m%d-%H%M%S"))
    target.mkdir()
    records=[]
    for src in (ROOT/"Knowledge"/"knowledge-memory",ROOT/"Config",ROOT/"metrics.csv"):
        if not src.exists():continue
        for p in files(src):
            if p.name=="app.lock":continue
            copy_verified(p,target/p.relative_to(ROOT),records)
    ensure_closed([ROOT/"App"/"app.py"])
    integrity(target/"Knowledge")
    save(target/"SHA256.json",records)
    print("BACKUP OK:",target)
def rollback():
    ensure_closed([OLD/"app.py",ROOT/"App"/"app.py"])
    p=ROOT/"Config"/"installation.json";cfg=json.loads(p.read_text())
    if cfg["phase"] not in ("ready","installed","rolled_back"):fail("Keine abgeschlossene Installation; alte Verknüpfung unverändert.")
    link=desktop()/"Mistress.lnk"
    if link.exists():
        env=os.environ.copy();env["MISTRESS_LINK"]=str(link)
        target=ps("(New-Object -ComObject WScript.Shell).CreateShortcut($env:MISTRESS_LINK).TargetPath",env)
        if os.path.normcase(target)!=os.path.normcase(str(ROOT/"Mistress.cmd")):fail("Verknüpfung nachträglich geändert; nicht überschrieben.")
    previous=ROOT/"Config"/"Mistress.previous.lnk"
    if previous.exists():shutil.copy2(previous,link)
    else:shortcut(OLD/"VOICE.cmd",link)
    cfg["phase"]="rolled_back";save(p,cfg)
    print("ROLLBACK OK. Neue Daten bleiben separat auf E:. Keine Rückkopie über alte Daten.")
if __name__=="__main__":
    try:
        if os.name!="nt":fail("Nur Windows.")
        {"apply":apply,"verify":verify,"rollback":rollback,"backup":backup}[sys.argv[1]]()
    except Exception as e:print("ABBRUCH:",e);sys.exit(1)
