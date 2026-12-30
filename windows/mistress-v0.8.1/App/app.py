import json, os, sys, time, threading, queue, subprocess, shutil, webbrowser
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import core
from core import *
from engine import Ollama
from action_engine import load as load_actions, parse as parse_action, execute as execute_action
from action_ui import configure as configure_actions
from router import AUTO, MODES, LABELS, classify, read_tool
from knowledge import Store
from profiles_chat import answer_profile
from profiles import Profiles
from profile_ui import edit_profiles
from archive_manager import open_archives
from km_ui import open_manager
from context_engine import load as load_context, answer as personal_answer
from context_ui import edit_context
from ux import PURPOSES, ADVANCED, DESCRIPTIONS, layout, read_prefs, write_prefs, installed_models, profile_label
from windows_job import Job
from ambient import Ambient
from reliable_voice import command as smart_command, device_like, decode, SMART, connection_test

ROOT=Path(__file__).resolve().parent.parent
DATA=ROOT/"Knowledge"
ACTION_CONFIG=ROOT/"Config"/"actions.json"
METRICS=ROOT/"metrics.csv"
MODEL_ROOT=Path(r"E:\Mistress-Modelle")/"Whisper"
PREFS=ROOT/"Config"/"ui-preferences.json"
# Speech decoding must never download a model in the running app.
os.environ["HF_HUB_OFFLINE"]="1"
os.environ["HF_HUB_DISABLE_TELEMETRY"]="1"

from native_ui import NativeUI
from ha_native import is_ha_prompt, pc_only, vocabulary as ha_vocabulary

class App(Ambient,NativeUI):
    def __init__(self, win):
        import sounddevice as sd
        self.sd=sd; self.win=win; self.history=[]; self.stream=None; self.frames=[]
        self.started=0; self.session=0; self.rate=16000; self.audio_seconds=0; self.worker=False
        self.whisper=None; self.events=queue.Queue(); self.key=None; self.cloud_model=None
        self.devices={}; self.rec_error=False
        self.speech=None; self.speech_job=None; self.speech_seq=0; self.closing=False
        cfg=json.loads((ROOT/"Config"/"installation.json").read_text(encoding="utf-8"))
        self.ollama=Ollama(ROOT,cfg["ollama_exe"],MODEL_ROOT.parent); core.ensure_local=self.ollama.ensure
        self.store=Store(DATA/'knowledge-memory')
        self.private_knowledge=tk.BooleanVar(value=False)
        self.personal_active=False;self.personal_history=[];self.personal_data=None
        self.profiles=Profiles(DATA/'knowledge-memory'/'profiles-v02.json')
        layout(self,win,MODEL_ROOT,ROOT,ACTION_CONFIG,MODES,AUTO,open_manager,edit_profiles,open_archives,configure_actions)
        self.ambient_init(ROOT,MODEL_ROOT,ACTION_CONFIG)
        settings=self.tabs.nametowidget(self.tabs.tabs()[2])
        self.native_init(settings,ACTION_CONFIG,load_actions)
        self.refresh_profile()
        prefs=read_prefs(PREFS)
        self.speak_auto.set(prefs.get("speak_auto",False) is True)
        chosen=prefs.get("purpose",PURPOSES[1])
        self.choose_purpose(chosen if chosen in PURPOSES else PURPOSES[1],restore=True)
        self.update_stats(); self.refresh(); self.win.after(70,self.poll)
        win.protocol("WM_DELETE_WINDOW",self.close)
        self.win.after(250,self.native_startup)

    def save_model(self):
        if self.models.get() in installed_models(MODEL_ROOT):
            (ROOT/"Config"/"whisper.txt").write_text(self.models.get(),encoding="ascii")
    def refresh_models(self):
        choices=installed_models(MODEL_ROOT);self.models["values"]=choices
        pref=ROOT/"Config"/"whisper.txt"
        preferred=pref.read_text().strip() if pref.exists() else "base"
        if preferred in choices:self.models.set(preferred)
        elif self.models.get() not in choices:self.models.set(next(iter(choices),""))
    def download_model(self):
        if self.worker:return
        if not messagebox.askyesno("Sprachmodell","Ein Modell in einem separaten Fenster herunterladen? Nur nach deiner Bestätigung werden öffentliche Modelldateien geladen. Keine Aufnahmen werden übertragen.",default="no"):return
        try:subprocess.Popen([sys.executable,str(ROOT/"download_model.py")],creationflags=getattr(subprocess,"CREATE_NEW_CONSOLE",0))
        except OSError as e:messagebox.showerror("Download",str(e))
    def speech_preference(self):
        if not self.speak_auto.get():self.stop_speech()
        write_prefs(PREFS,{"speak_auto":bool(self.speak_auto.get())})
    def choose_purpose(self,name,restore=False):
        if self.worker:return
        if name not in (*PURPOSES,ADVANCED):name=PURPOSES[1]
        previous=getattr(self,"chosen_purpose",None)
        if previous==name:return
        if name==PURPOSES[0]:
            try:
                data=load_context(self.store.root)
                if not data["summary"].strip():raise ValueError("Bitte unter Wissen dein persönliches Profil einrichten.")
            except Exception as e:
                messagebox.showinfo("Persönliches Profil",str(e));name=PURPOSES[1]
            else:
                if not restore and not messagebox.askyesno("Persönliche Assistenz","Dein gespeichertes Profil und privates Gedächtnis dauerhaft für diesen lokalen Modus verwenden? Keine Cloud, keine Archive, keine Geräteaktionen. Moduswechsel beendet die persönliche Sitzung.",default="no"):
                    self.purpose.set(previous or PURPOSES[1]);return
                self.personal_active=True;self.personal_data=data
                self.personal_history=[];self.personal_status.set("Persönliche Assistenz aktiv · Daten bleiben lokal.")
        if name!=PURPOSES[0]:self.stop_personal(clear=True)
        self.stop_speech();self.history=[];self.private_knowledge.set(False)
        if previous is not None:
            self.set_text(self.prompt,"");self.set_text(self.answer,"")
        self.chosen_purpose=name;self.purpose.set(name);self.purpose_info.set(DESCRIPTIONS[name])
        if name!=ADVANCED:write_prefs(PREFS,{"purpose":name})
        self.preview_route()
    def enable_advanced(self):
        if self.worker:return
        self.choose_purpose(ADVANCED);self.tabs.select(self.main_tab)

    def refresh_profile(self):
        name,p=self.profiles.current()
        self.profile_combo["values"]=list(self.profiles.data["profiles"])
        self.profile_combo.set(name)
        self.profile_summary.set(profile_label(p))
        self.history=[]
        self.private_knowledge.set(False)
        self.preview_route()

    def change_profile(self):
        self.private_knowledge.set(False)
        try:
            self.profiles.select(self.profile_combo.get());self.refresh_profile()
        except Exception as e:messagebox.showerror("Wissensprofil",str(e))

    def stop_personal(self,clear=False):
        was=getattr(self,"personal_active",False)
        self.personal_active=False;self.personal_history=[];self.personal_data=None
        if hasattr(self,"personal_btn"):self.personal_btn.configure(text="Persönliche Sitzung AUS")
        if hasattr(self,"personal_status"):self.personal_status.set("Privatkontext aus · keine automatische Freigabe")
        if was and clear:
            self.set_text(self.prompt,"");self.set_text(self.answer,"")
    
    def configure_context(self):
        if self.worker:return
        was=getattr(self,"chosen_purpose",None)==PURPOSES[0]
        self.stop_personal(clear=True)
        def updated():
            if was:
                self.chosen_purpose=None;self.choose_purpose(PURPOSES[0],restore=True)
            self.preview_route()
        edit_context(self.win,self.store.root,updated)
        if was and not self.personal_active:
            self.chosen_purpose=None;self.choose_purpose(PURPOSES[0],restore=True)

    def ask_personal(self):
        if self.worker or not self.personal_active:return
        prompt=self.get_prompt()
        try:
            validate_prompt(prompt);data=self.personal_data
            if data is None:raise ValueError("Persönliche Sitzung nicht eingerichtet.")
        except Exception as e:messagebox.showinfo("Kontext",str(e));return
        history=list(self.personal_history);audio=self.audio_seconds;self.audio_seconds=0
        self.busy(True);self.set_status("Persönlicher Kontext · nur lokal · MIKROFON AUS")
        def job():
            a,m=personal_answer(self.store.root,self.store,data,prompt,history)
            self.events.put(("answer",(prompt,a,m,audio)))
        self.run_worker(job)

    def set_status(self, s, recording=False):
        if getattr(self,"wake",None) is not None and self.wake.alive():
            s=s.replace("MIKROFON AUS","Sprachbereitschaft aktiv").replace("Mikrofon aus","Sprachbereitschaft aktiv")
        self.status.set(s); self.status_label.configure(fg="#ff8c9c" if recording else "#9bdcc0")

    def refresh(self):
        try:
            devs=self.sd.query_devices(); hosts=self.sd.query_hostapis()
            self.devices={f"{i} · {d['name']} ({hosts[d['hostapi']]['name']})":i for i,d in enumerate(devs) if d["max_input_channels"]>0}
            self.device["values"]=list(self.devices)
            if self.devices:
                default=self.sd.default.device[0]
                self.device.set(next((k for k,v in self.devices.items() if v==default),next(iter(self.devices))))
            else: self.device.set("")
        except Exception as e: self.set_status("Mikrofonliste nicht verfügbar: "+str(e))

    def busy(self,flag):
        self.worker=flag
        for b in self.control_widgets:b.configure(state="disabled" if flag else "normal")
        for b in (self.models,self.profile_combo,self.device,self.mode,self.purpose):b.configure(state="disabled" if flag else "readonly")
        self.prompt.configure(state="disabled" if flag else "normal")
        self.stop.configure(state="disabled"); self.discard.configure(state="disabled")

    def start(self):
        if getattr(self,"wake",None) is not None and self.wake.alive():
            self.set_status("Für manuelle Aufnahme zuerst Sprachbereitschaft ausschalten.");return
        if self.worker or self.stream is not None: return
        self.stop_speech()
        try:
            index=self.devices[self.device.get()]
            self.rate=int(self.sd.query_devices(index)["default_samplerate"])
            self.frames=[]; self.rec_error=False; self.started=time.monotonic()
            def callback(indata,frames,timing,status):
                if status: self.rec_error=True
                self.frames.append(bytes(indata))
            self.stream=self.sd.RawInputStream(device=index,channels=1,dtype="int16",samplerate=self.rate,callback=callback)
            self.stream.start()
        except Exception as e:
            if self.stream is not None:
                try: self.stream.close()
                except Exception: pass
            self.stream=None; self.frames=[]
            messagebox.showerror("Mikrofon",str(e)); return
        self.busy(True); self.stop.configure(state="normal"); self.discard.configure(state="normal")
        self.set_status("● AUFNAHME · MIKROFON AN",True)
        self.session+=1; tag=self.session
        self.win.after(90000,lambda:self.finish() if self.stream is not None and tag==self.session else None)

    def whisper_for(self,selected):
        from faster_whisper import WhisperModel
        model_dir=MODEL_ROOT/selected
        if self.whisper is None or getattr(self,"loaded_whisper",None)!=selected:
            if selected not in ("base","small","medium") or not (model_dir/"model.bin").is_file():raise VoiceError("Whisper-Modell fehlt.")
            self.whisper=None
            self.whisper=WhisperModel(str(model_dir),device="cpu",compute_type="int8",cpu_threads=4,local_files_only=True)
            self.loaded_whisper=selected
        return self.whisper

    def finish(self,cancel=False):
        if self.stream is None: return
        stream,self.stream=self.stream,None
        failed=False
        try: stream.stop()
        except Exception: failed=True
        finally:
            try: stream.close()
            except Exception: failed=True
        pcm=b"".join(self.frames); self.frames=[]
        self.audio_seconds=len(pcm)/(2*self.rate)
        if cancel or failed or self.rec_error or self.audio_seconds<0.25:
            self.audio_seconds=0; self.busy(False); self.set_status("Aufnahme verworfen · MIKROFON AUS")
            return
        self.stop.configure(state="disabled"); self.discard.configure(state="disabled")
        self.set_status("Erkenne Sprache lokal · MIKROFON AUS")
        auto=self.auto.get(); rate=self.rate; hint=self.store.hint(); selected=self.models.get(); model_dir=MODEL_ROOT/selected
        def job():
            cfg=pc_only(load_actions(ACTION_CONFIG))
            result,quality=decode(self.whisper_for(selected),wav_buffer(pcm,rate),cfg,ha_vocabulary(self.ha_catalog)+" · "+hint)
            self.events.put(("transcript",(result,auto and quality)))
        self.run_worker(job)

    def get_prompt(self): return self.prompt.get("1.0","end-1c").strip()
    def set_text(self, widget, text):
        locked=str(widget.cget("state"))=="disabled"
        if locked: widget.configure(state="normal")
        widget.delete("1.0","end"); widget.insert("1.0",text)
        if locked: widget.configure(state="disabled")
    def run_worker(self,fn):
        def run():
            try: fn()
            except Exception as e: self.events.put(("error",str(e)))
        threading.Thread(target=run,daemon=True).start()

    def preview_route(self):
        if self.worker: return None
        prompt=self.get_prompt()
        if getattr(self,"personal_active",False):
            self.route_text.set("Persönliche Sitzung · Qwen lokal · Cloud, Kiwix und Werkzeuge gesperrt");return None
        if not prompt:
            self.route_text.set("Noch keine Entscheidung.")
            return None
        purpose=getattr(self,"chosen_purpose",ADVANCED)
        if not self.private_knowledge.get() and (purpose==PURPOSES[3] or purpose==PURPOSES[1] and is_ha_prompt(prompt,getattr(self,"ha_catalog",{}))):
            self.route_text.set("Home Assistant · nativer Assist · ohne LLM");return None
        if purpose!=ADVANCED:
            self.route_text.set(DESCRIPTIONS[purpose]);return None
        _,profile=self.profiles.current()
        d=classify(prompt,self.mode.get())
        if not profile["strict"] and not self.private_knowledge.get() and self.mode.get() in (AUTO,LABELS["ha"]):
            if self.mode.get()==LABELS["ha"] or is_ha_prompt(prompt,getattr(self,"ha_catalog",{})):
                self.route_text.set("Home Assistant · nativer Assist · ohne LLM");return d
        self.route_text.set("Strenges Wissensprofil: ausschließlich freigegebene Quellen (Router/Cloud pausiert)." if profile["strict"] else d.display)
        return d

    def action_prompt(self, automatic=False, allowed=None):
        if self.worker or getattr(self,"personal_active",False) or self.private_knowledge.get():return False
        try:
            cfg=pc_only(load_actions(ACTION_CONFIG)); a=parse_action(self.get_prompt(),cfg)
            if a is not None and a.kind not in ("app","system"):a=None
            if a is None or (allowed is not None and a.kind not in allowed):
                if not automatic:messagebox.showinfo("Aktionen","Kein exakt freigegebener Befehl. Beispiel: Schalte Fernsehlicht an.")
                return False
            self.route_text.set(f"Feste Aktion: {a.kind} · {a.name} · {a.value}")
            if a.kind in ("light","dim","switch","app"):
                if not messagebox.askyesno("Aktion freigeben",f"{a.kind}: {a.name} · {a.value} jetzt ausführen?",default="no"):return True
            self.busy(True);self.set_status("Freigegebene Aktion · MIKROFON AUS")
            self.run_worker(lambda:self.events.put(("tool_answer",execute_action(a,cfg))))
            return True
        except Exception as e:
            messagebox.showerror("Aktionen",str(e));return True

    def route_prompt(self, automatic=False):
        if self.worker: return
        if getattr(self,"personal_active",False):self.ask_personal();return
        try: prompt=validate_prompt(self.get_prompt())
        except VoiceError as e: messagebox.showinfo("Hinweis",str(e)); return
        purpose=getattr(self,"chosen_purpose",ADVANCED)
        if purpose==PURPOSES[0]:
            self.set_status("Persönliches Profil nicht verfügbar. Unter Wissen einrichten.");return
        if purpose==PURPOSES[1]:
            if not self.private_knowledge.get() and is_ha_prompt(prompt,getattr(self,"ha_catalog",{})):
                self.native_prompt();return
            self.ask_local(profile_override={"strict":False,"public":False,"books":[]},allow_private=False);return
        if purpose==PURPOSES[2]:self.ask_local();return
        if purpose==PURPOSES[3]:
            self.native_prompt();return
        if purpose==PURPOSES[4]:
            if self.action_prompt(automatic=True,allowed={"app","system"}):return
            d=classify(prompt,AUTO)
            if d.target not in ("clock","disk","ollama"):
                messagebox.showinfo("PC-Assistent","Nur freigegebene Programme, Systemstatus, Uhrzeit, Speicherplatz und Ollama-Status.");return
            self.busy(True);self.run_worker(lambda:self.events.put(("tool_answer",read_tool(d.target,ROOT))));return
        d=self.preview_route()
        _,profile=self.profiles.current()
        if profile["strict"]:
            self.ask_local();return
        if self.mode.get() in (AUTO,LABELS["ha"]) and not self.private_knowledge.get():
            if self.mode.get()==LABELS["ha"] or is_ha_prompt(prompt,getattr(self,"ha_catalog",{})):
                self.native_prompt();return
            if self.action_prompt(automatic=True,allowed={"app","system"}):return
        if d.target=="cloud":
            if automatic:
                self.set_status("Cloud vorgeschlagen · Router ausführen und Freigabe bestätigen")
                return
            self.ask_cloud()
        elif d.target=="local":
            self.ask_local()
        else:
            self.busy(True)
            self.set_status("Lokales Werkzeug · MIKROFON AUS")
            def job():
                self.events.put(("tool_answer",read_tool(d.target,ROOT)))
            self.run_worker(job)

    def ask_local(self,profile_override=None,allow_private=True):
        if self.worker: return
        prompt=self.get_prompt()
        try: validate_prompt(prompt)
        except VoiceError as e: messagebox.showinfo("Hinweis",str(e)); return
        audio=self.audio_seconds; self.audio_seconds=0
        private=allow_private and self.private_knowledge.get(); self.private_knowledge.set(False)
        _,profile=self.profiles.current()
        if profile_override is not None:profile=profile_override
        history=list(self.history)
        self.grounded_private=private
        self.busy(True); self.set_status("Quellen werden lokal gesucht · MIKROFON AUS")
        def job():
            answer,m=answer_profile(prompt,self.store,profile,private,history); self.events.put(("answer",(prompt,answer,m,audio)))
        self.run_worker(job)

    def ask_cloud(self):
        if self.worker: return
        if getattr(self,"personal_active",False):self.set_status("Persönliche Sitzung · Cloud gesperrt");return
        if self.profiles.current()[1]["strict"]:
            self.set_status("Cloud im strengen Profil gesperrt");return
        if self.private_knowledge.get():
            self.set_status("Privatwissen aktiviert · Cloud gesperrt");return
        prompt=self.get_prompt()
        try: validate_prompt(prompt)
        except VoiceError as e: messagebox.showinfo("Hinweis",str(e)); return
        if not messagebox.askyesno("Explizite Cloud-Freigabe", "Ziel: api.openai.com. Nur der aktuell sichtbare Text wird gesendet. Keine Audiodatei, keine lokale Historie. API kostet separat. Diese eine Anfrage jetzt senden?",default="no"):
            self.set_status("Cloud-Freigabe verweigert · nichts übertragen")
            return
        if not self.cloud_model:
            self.cloud_model=simpledialog.askstring("API-Modell","Exakten API-Modellnamen eingeben (aus deinem API-Konto):")
        if not self.cloud_model: return
        if not self.key: self.key=simpledialog.askstring("API-Schlüssel","Nur für diese Sitzung (nicht gespeichert):",show="*")
        if not self.key: return
        key=self.key; model=self.cloud_model; audio=self.audio_seconds; self.audio_seconds=0
        self.busy(True); self.set_status("OpenAI API · MIKROFON AUS")
        def job():
            answer,m=cloud_chat(prompt,key,model); self.events.put(("answer",(prompt,answer,m,audio)))
        self.run_worker(job)

    def stop_speech(self):
        self.speech_seq+=1
        p,self.speech=self.speech,None
        job=getattr(self,"speech_job",None);self.speech_job=None
        if job is not None:job.close()
        if p is not None and p.poll() is None:
            try:p.terminate()
            except OSError:pass

    def speak(self,text):
        self.stop_speech()
        if not text.strip() or self.closing:return
        tag=self.speech_seq
        ps=r"""[Console]::InputEncoding = New-Object System.Text.UTF8Encoding($false)
Add-Type -AssemblyName System.Speech
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
try {
 $v = $s.GetInstalledVoices() | Where-Object { $_.Enabled -and $_.VoiceInfo.Culture.Name -like 'de-*' } | Select-Object -First 1
 if ($v) { $s.SelectVoice($v.VoiceInfo.Name) }
 $s.Speak([Console]::In.ReadToEnd())
} finally { $s.Dispose() }"""
        exe=Path(os.environ.get("SystemRoot",r"C:\Windows"))/"System32"/"WindowsPowerShell"/"v1.0"/"powershell.exe"
        try:
            p=subprocess.Popen([str(exe),"-NoProfile","-NonInteractive","-Command",ps],stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
        except OSError:
            self.set_status("Sprachausgabe nicht verfügbar");return
        try:self.speech_job=Job(p)
        except OSError:
            try:p.terminate()
            except OSError:pass
            self.set_status("Sprachausgabe nicht sicher startbar");return
        self.speech=p
        def job():
            try:p.communicate(text.encode("utf-8"),timeout=180)
            except (OSError,subprocess.TimeoutExpired):
                try:p.kill();p.wait(timeout=2)
                except (OSError,subprocess.TimeoutExpired):pass
            self.events.put(("speech_done",tag))
        threading.Thread(target=job,daemon=True).start()
    def read_again(self):
        if not self.worker: self.speak(self.answer.get("1.0","end-1c"))
    def copy_prompt(self):
        if getattr(self,"personal_active",False):self.set_status("Persönliche Sitzung · Kopieren für Cloud gesperrt");return
        text=self.get_prompt()
        if text: self.win.clipboard_clear(); self.win.clipboard_append(text); self.set_status("Text in Zwischenablage · MIKROFON AUS")
    def clear_session(self):
        self.stop_speech()
        self.personal_history=[];self.history=[];self.audio_seconds=0
        self.private_knowledge.set(False)
        self.set_text(self.prompt,"");self.set_text(self.answer,"")
        self.key=None;self.cloud_model=None
        self.preview_route();self.set_status("Neues Gespräch · Mikrofon aus")
    def update_stats(self):
        try:
            d=today_metrics(METRICS); a=d.get("local",[0,0,0]); b=d.get("cloud",[0,0,0])
            self.stats.set(f"Heute lokal: {a[0]} Anfragen · {a[1]} Ein- / {a[2]} Ausgabetoken   |   API: {b[0]} · {b[1]} Ein- / {b[2]} Ausgabetoken")
        except Exception: self.stats.set("Tokenjournal nicht lesbar.")
    def poll(self):
        try:
            while True:
                kind,value=self.events.get_nowait()
                if kind=="ambient":self.wake_event(*value)
                elif kind=="native_catalog":self.catalog_result(value)
                elif kind=="native_cache":
                    self.ha_catalog=value;self.ha_status.set(f"Home Assistant: {len(value)} Assist-Entitäten synchronisiert")
                elif kind=="wake_decoded":self.wake_decoded(value)
                elif kind=="wake_question":self.wake_question(value)
                elif kind=="ha_stop" or kind=="tray_quiet":self.stop_speech()
                elif kind=="ha_bridge_error":
                    self.bridge_status.set("Rückverbindung fehlgeschlagen · Helfer/Verbindung prüfen")
                    self.bridge=None;self.bridge_btn.configure(text="Rückverbindung aktivieren")
                elif kind=="tray_show":self.win.deiconify();self.win.lift()
                elif kind=="tray_mute":
                    if self.wake is not None and self.wake.alive():self.toggle_wake()
                elif kind=="tray_exit":self.close();return
                elif kind=="transcript":
                    result,auto=value; self.busy(False)
                    if result:
                        self.set_text(self.prompt,result); self.set_status("Text erkannt · MIKROFON AUS")
                        self.preview_route()
                        if auto: self.route_prompt(automatic=True)
                        else: self.set_status("Text erkannt · bitte prüfen und manuell senden")
                    else: self.set_status("Keine Sprache erkannt · MIKROFON AUS")
                elif kind=="tool_answer":
                    self.audio_seconds=0
                    self.set_text(self.answer,value)
                    self.busy(False); self.set_status("Werkzeugantwort bereit · MIKROFON AUS")
                    if self.speak_auto.get(): self.speak(value)
                elif kind=="answer":
                    prompt,answer,m,audio=value; self.set_text(self.answer,answer)
                    if m.get("personal") and getattr(self,"personal_active",False):
                        self.personal_history.append((prompt,m.get("history_answer",answer)))
                        self.personal_history=self.personal_history[-3:]
                    # Only ungrounded, non-private local chat continues a session.
                    if m.get("ungrounded") and m["route"]=="local":
                        self.history.append((prompt,answer));self.history=self.history[-3:]
                    try: append_metric(METRICS,{**m,"audio_seconds":round(audio,2)}); self.update_stats()
                    except Exception: messagebox.showwarning("Tokenjournal","Antwort vorhanden, Messwerte konnten nicht gespeichert werden.")
                    self.busy(False); self.set_status("Antwort bereit · MIKROFON AUS")
                    if self.speak_auto.get(): self.speak(answer)
                elif kind=="error":
                    self.busy(False); self.set_status("Fehler · MIKROFON AUS"); messagebox.showerror("Mistress Voice",value)
                elif kind=="speech_done":
                    if value==self.speech_seq:self.stop_speech()
                elif kind=="done":
                    self.busy(False); self.set_status("BEREIT · MIKROFON AUS")
        except queue.Empty: pass
        self.wake_sync()
        self.win.after(70,self.poll)
    def close(self):
        self.stop_speech()
        if self.stream is not None: self.finish(cancel=True)
        # Modal editors own cancellation/transaction handling.
        grabbed=self.win.grab_current()
        if grabbed is not None and grabbed!=self.win:
            self.set_status("Zuerst geöffneten Dialog schließen.");return
        self.closing=True
        if hasattr(self,"wake"):self.ambient_close()
        self.ollama.close()
        self.win.destroy()

if __name__=="__main__":
    root=tk.Tk()
    try:
        from importlib.metadata import version
        if version("av") != "18.1.1":
            raise VoiceError("PyAV muss auf 18.1.1 stehen. Siehe Router-README.")
        from runtime_lock import app_lock
        with app_lock(ROOT/"Config"/"app.lock"):
            instance=App(root)
            try:root.mainloop()
            finally:instance.stop_speech();instance.ambient_close();instance.ollama.close()
    except Exception as e: messagebox.showerror("Mistress Voice",str(e)); raise
