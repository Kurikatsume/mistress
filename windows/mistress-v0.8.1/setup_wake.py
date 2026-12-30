"""Install wake dependencies isolated from the working Voice runtime; explicit HTTPS downloads."""
import os,sys,subprocess,shutil,tempfile,zipfile,urllib.request,hashlib,json
from pathlib import Path,PurePosixPath
ROOT=Path(r"E:\Mistress\Unified-0.5")
MODEL_ROOT=Path(r"E:\Mistress-Modelle")/"Vosk"
MODEL="vosk-model-small-de-0.15"
URL="https://alphacephei.com/vosk/models/"+MODEL+".zip"
sys.path.insert(0,str(ROOT/"App"))
from runtime_lock import app_lock
def extract(archive,dest):
    with zipfile.ZipFile(archive) as z:
        if sum(x.file_size for x in z.infolist())>300*1024**2:raise ValueError("Archiv zu groß.")
        seen=set()
        for i in z.infolist():
            p=PurePosixPath(i.filename)
            if p.is_absolute() or "\\" in i.filename or ":" in i.filename or ".." in p.parts or not p.parts or p.parts[0]!=MODEL or (i.external_attr>>16)&0o170000==0o120000:raise ValueError("Unsicherer Archivpfad.")
            if any(part.endswith((".", " ")) or part.split(".")[0].upper() in {"CON","PRN","AUX","NUL",*(f"COM{x}" for x in range(1,10)),*(f"LPT{x}" for x in range(1,10))} for part in p.parts):raise ValueError("Ungültiger Windows-Dateiname.")
            key=str(p).casefold()
            if key in seen:raise ValueError("Doppelter Archivpfad.")
            seen.add(key)
            target=dest.joinpath(*p.parts)
            if i.is_dir():target.mkdir(parents=True,exist_ok=True)
            else:
                target.parent.mkdir(parents=True,exist_ok=True)
                with z.open(i) as src,target.open("xb") as out:shutil.copyfileobj(src,out)
def main():
    if os.name!="nt" or not (ROOT/"Config"/"installation.json").is_file():raise RuntimeError("Unified-Installation fehlt.")
    if json.loads((ROOT/"Config"/"installation.json").read_text(encoding="utf-8")).get("ui_version")!="0.7":raise RuntimeError("Zuerst START.cmd erfolgreich ausführen.")
    if not (MODEL_ROOT.parent/"Whisper"/"base"/"model.bin").is_file():raise RuntimeError("Externer Modellordner fehlt.")
    deps=ROOT/"Runtime"/"WakeDeps";model=MODEL_ROOT/MODEL
    if input("Öffentliche Vosk-/Tray-Pakete und deutsches Modell laden? DOWNLOAD: ")!="DOWNLOAD":return
    if shutil.disk_usage(ROOT).free<1024**3:raise RuntimeError("Mindestens 1 GiB frei erforderlich.")
    with app_lock(ROOT/"Config"/"app.lock"),app_lock(ROOT/"Config"/"wake-setup.lock"):
        if not deps.exists():
            stage=Path(tempfile.mkdtemp(prefix="WakeDeps-",dir=deps.parent))
            # srt is a pure Python dependency commonly shipped as an sdist.
            # Run its build only after explicit download consent; all other deps are wheels.
            subprocess.run([sys.executable,"-m","pip","--isolated","install","--disable-pip-version-check","--index-url","https://pypi.org/simple","--target",str(stage),"--only-binary=:all:","--no-binary=srt","vosk==0.3.45","pystray==0.19.5","Pillow","srt==3.5.3"],check=True)
            subprocess.run([sys.executable,"-c","import sys; sys.path.append(sys.argv[1]); import vosk,pystray,PIL; print('Wake-Imports OK')",str(stage)],check=True)
            stage.rename(deps)
        if not model.exists():
            MODEL_ROOT.mkdir(parents=True,exist_ok=True)
            stage=Path(tempfile.mkdtemp(prefix="download-",dir=MODEL_ROOT))
            archive=stage/"model.zip"
            req=urllib.request.Request(URL,headers={"User-Agent":"Mistress/0.6"})
            with urllib.request.urlopen(req,timeout=60) as r, archive.open("xb") as out:
                from urllib.parse import urlsplit
                if urlsplit(r.geturl()).scheme!="https" or urlsplit(r.geturl()).hostname!="alphacephei.com":raise RuntimeError("Unerwartetes Downloadziel.")
                total=0
                while True:
                    data=r.read(1024*1024)
                    if not data:break
                    total+=len(data)
                    if total>100*1024**2:raise RuntimeError("Download zu groß.")
                    out.write(data)
            with archive.open("rb") as f:print("Download SHA256 (lokaler Fingerabdruck):",hashlib.file_digest(f,"sha256").hexdigest())
            extract(archive,stage)
            subprocess.run([sys.executable,"-c","import sys; sys.path.append(sys.argv[1]); from vosk import Model,KaldiRecognizer; m=Model(sys.argv[2]); KaldiRecognizer(m,16000); print('Vosk Modell OK')",str(deps),str(stage/MODEL)],check=True)
            (stage/MODEL).rename(model);archive.unlink();stage.rmdir()
        subprocess.run([sys.executable,"-c","import sys; sys.path.append(sys.argv[1]); import vosk,pystray,PIL; vosk.Model(sys.argv[2]); print('Wake-Setup OK')",str(deps),str(model)],check=True)
if __name__=="__main__":
    try:main()
    except Exception as e:print("ABBRUCH:",e);sys.exit(1)
