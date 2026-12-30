"""Owned local inference service. Nothing kills unrelated processes."""
import os, subprocess, threading, time, socket
from pathlib import Path
from windows_job import Job
import urllib.request
PORT=11435
BASE=f"http://127.0.0.1:{PORT}"
class Ollama:
    def __init__(self,root,exe,model_root=None):
        self.root=Path(root);self.model_root=Path(model_root) if model_root is not None else self.root/"Models"; self.exe=Path(exe);self.proc=None
        self.lock=threading.Lock();self.closed=False;self.job=None
    def ready(self):
        try:
            with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(BASE+"/api/version",timeout=1) as r:
                return r.status==200
        except OSError:return False
    def ensure(self):
        with self.lock:
            if self.closed:raise RuntimeError("Mistress wird geschlossen.")
            if self.proc is not None and self.proc.poll() is None and self.ready():return
            if self.proc is not None:self.stop_process()
            with socket.socket() as s:
                try:s.bind(("127.0.0.1",PORT))
                except OSError:raise RuntimeError("Mistress-Ollama-Port 11435 belegt. Keine fremden Prozesse beendet.")
            if not self.exe.is_file():raise RuntimeError("Ollama-Programm fehlt.")
            env=os.environ.copy()
            env.update(OLLAMA_HOST=f"127.0.0.1:{PORT}",OLLAMA_MODELS=str(self.model_root/"Ollama"),OLLAMA_NO_CLOUD="1",OLLAMA_KEEP_ALIVE="2m",OLLAMA_CONTEXT_LENGTH="4096",OLLAMA_FLASH_ATTENTION="1",OLLAMA_KV_CACHE_TYPE="q8_0",OLLAMA_NUM_PARALLEL="1",OLLAMA_MAX_LOADED_MODELS="1")
            # No shell, no internet model pulls, no prompt logging.
            self.proc=subprocess.Popen([str(self.exe),"serve"],env=env,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
            try:self.job=Job(self.proc)
            except OSError:
                self.stop_process();raise
            for _ in range(100):
                if self.closed or self.proc.poll() is not None:break
                if self.ready():return
                time.sleep(.2)
            self.stop_process()
            raise RuntimeError("Mistress-Ollama konnte nicht starten.")
    def stop_process(self):
        if self.job is not None:self.job.close();self.job=None
        p=self.proc
        if p is not None and p.poll() is None:
            try:p.terminate()
            except OSError:pass
    def close(self):
        self.closed=True
        self.stop_process()
