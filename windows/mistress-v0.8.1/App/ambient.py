"""GUI glue for wake mode, optional tray and reverse Home Assistant bridge."""
import sys,time,threading
from pathlib import Path
from tkinter import ttk,messagebox,StringVar
from wake import Listener,route
from action_engine import load as load_actions,execute as execute_action
from router import read_tool
from ux import PURPOSES
from core import wav_buffer
from reliable_voice import decode, clean
from ha_bridge import Bridge
from ha_native import pc_only,is_ha_prompt,vocabulary

class Ambient:
    def ambient_init(self,root,model_root,config):
        self.ambient_root=root;self.ambient_config=config;self.ambient_model=model_root.parent/"Vosk"/"vosk-model-small-de-0.15"
        self.wake=None;self.wake_generation=0;self.wake_personal=False;self.bridge=None;self.tray=None;self.paused_until=0
        self.wake_status=StringVar(value="Sprachaktivierung aus · Mikrofon aus")
        row=ttk.Frame(self.main_tab);row.pack(fill="x",before=self.prompt,pady=4)
        self.wake_btn=ttk.Button(row,text="Computer aktivieren",command=self.toggle_wake);self.wake_btn.pack(side="left")
        ttk.Label(row,textvariable=self.wake_status,wraplength=390).pack(side="left",padx=8)
        ttk.Button(row,text="Infobereich",command=self.hide_tray).pack(side="right")
        settings=self.tabs.nametowidget(self.tabs.tabs()[2])
        self.bridge_btn=ttk.Button(settings,text="Home Assistant: Rückverbindung aktivieren",command=self.toggle_bridge);self.bridge_btn.pack(fill="x",pady=4)
        self.bridge_status=StringVar(value="Rückverbindung aus")
        ttk.Label(settings,textvariable=self.bridge_status).pack(anchor="w")
        sys.path.append(str(root/"Runtime"/"WakeDeps"))
    def toggle_wake(self):
        if self.wake is not None and self.wake.alive():
            if self.wake.stop_event.is_set():return
            self.wake.stop();self.wake_generation+=1;self.wake_status.set("Mikrofon wird geschlossen …");self.wake_btn.configure(text="Computer aktivieren");return
        if self.worker or self.stream is not None:return
        if not self.ambient_model.is_dir():
            messagebox.showinfo("Sprachaktivierung","Bitte WAKE-SETUP.cmd aus dem Upgrade-Paket starten. Modell und Erweiterungen werden separat geladen.");return
        if not messagebox.askyesno("Computer aktivieren","Das Mikrofon bleibt in Bereitschaft aktiv. Audio wird lokal und flüchtig verarbeitet. Explizite, eindeutig erkannte Befehle dürfen bereits freigegebene Geräte und Programme ohne erneute Bildschirmbestätigung steuern. TV oder andere Personen können Befehle auslösen. Aktivieren?",default="no"):return
        self.wake_personal=messagebox.askyesno("Persönliche Fragen","Darf das Stichwort persönlich in dieser Sitzung dein privates Profil lokal verwenden? Keine Übertragung an Home Assistant oder Cloud.",default="no")
        try:device=self.devices[self.device.get()]
        except KeyError:messagebox.showerror("Mikrofon","Bitte zuerst ein Mikrofon auswählen.");return
        self.stop_speech();self.wake_generation+=1;generation=self.wake_generation
        self.wake=Listener(self.sd,device,self.ambient_model,lambda k,v:self.events.put(("ambient",(generation,k,v))))
        self.wake.start();self.wake_status.set("Sprachaktivierung startet …");self.wake_btn.configure(text="Mikrofon aus")
    def wake_sync(self):
        w=self.wake
        if w is not None:
            if not w.alive():
                self.wake=None;self.wake_status.set("Sprachaktivierung aus · Mikrofon aus");self.wake_btn.configure(text="Computer aktivieren")
            else:
                speaking=self.speech is not None and self.speech.poll() is None
                if self.worker or self.win.grab_current() is not None or time.monotonic()<self.paused_until:w.policy="pause"
                elif speaking:w.policy="stop_only"
                else:w.policy="normal"
        if self.bridge is not None:
            self.bridge.state="Denkt / arbeitet" if self.worker else "Bereitschaft" if self.wake is not None and self.wake.alive() else "Online · Mikrofon aus"
    def wake_reply(self,text):
        self.set_text(self.answer,text);self.route_text.set("Direkter Sprachbefehl · ohne LLM")
        if self.speak_auto.get():self.speak(text)
    def wake_event(self,gen,kind,value):
        if gen!=self.wake_generation:return
        if kind=="wake_status":self.wake_status.set(value);return
        if kind=="wake_error":self.win.deiconify();self.wake_status.set("Sprachaktivierung fehlgeschlagen");messagebox.showerror("Sprachaktivierung",value);return
        if kind=="wake_ended":return
        if kind!="wake_command":return
        phrase,conf,pcm,rate=value
        self.wake_status.set("Bereitschaft · Mikrofon an")
        try:cfg=pc_only(load_actions(self.ambient_config))
        except Exception:self.wake_reply("Gerätefreigaben nicht lesbar.");return
        preliminary=route(phrase,cfg)
        if preliminary.kind=="stop" and not pcm:
            if conf>=.75:self.stop_speech();self.paused_until=time.monotonic()+1
            return
        if self.worker or self.win.grab_current() is not None or self.speech is not None:return
        if conf<.80 or not pcm:
            self.wake_reply("Nicht sicher verstanden. Bitte wiederholen.");return
        selected=self.models.get()
        self.busy(True);self.set_status("Sprachbefehl wird mit Whisper erkannt")
        def refine():
            try:
                # The Vosk transcript only gates the wake word. Whisper decodes the command.
                text,quality=decode(self.whisper_for(selected),wav_buffer(pcm,rate),cfg,vocabulary(getattr(self,"ha_catalog",{})))
                self.events.put(("wake_decoded",(gen,phrase,text,quality)))
            except Exception:
                self.events.put(("wake_decoded",(gen,phrase,"",False)))
        self.run_worker(refine)
    def wake_decoded(self,value):
        gen,rough,text,quality=value
        self.busy(False)
        if gen!=self.wake_generation or self.closing:return
        self.set_text(self.prompt,text)
        if not quality or not text:
            self.wake_reply("Whisper konnte den Befehl nicht sicher erkennen. Keine Aktion. Modell und Mikrofon prüfen.");return
        try:cfg=pc_only(load_actions(self.ambient_config))
        except Exception:self.wake_reply("Gerätefreigaben nicht lesbar.");return
        intent=route(clean(text),cfg);rough_intent=route(rough,cfg)
        # Disagreement between two recognized actions is never executed.
        if intent.kind=="action" and (rough_intent.kind in ("think","personal","knowledge","stop","off") or rough_intent.kind=="action" and rough_intent.value!=intent.value):
            self.wake_reply("Spracherkennungen widersprechen sich. Bitte wiederholen; keine Aktion.");return
        if intent.kind=="stop":self.stop_speech();self.paused_until=time.monotonic()+1;return
        if intent.kind=="off":self.toggle_wake();return
        if intent.kind=="clarify" and is_ha_prompt(text,getattr(self,"ha_catalog",{})):
            if rough_intent.kind in ("think","personal","knowledge","stop","off","action","read"):
                self.wake_reply("Spracherkennungen widersprechen sich. Bitte wiederholen.");return
            # Explicit native device intent; uncertainty and contradictory on/off fail closed.
            from action_engine import normalize
            import re
            a=set(re.findall(r"\b(an|ein|aus)\b",normalize(rough)));b=set(re.findall(r"\b(an|ein|aus)\b",normalize(text)))
            if ("aus" in a and b & {"an","ein"}) or ("aus" in b and a & {"an","ein"}):
                self.wake_reply("An/Aus nicht eindeutig. Bitte wiederholen.");return
            self.native_prompt(text,wake=True,rough=rough);return
        if intent.kind=="clarify":self.wake_reply(intent.value);return
        if intent.kind=="action":
            if rough_intent.kind!="action" or rough_intent.value!=intent.value:
                self.wake_reply("PC-Befehl nicht eindeutig erkannt.");return
            from tkinter import messagebox
            if not messagebox.askyesno("PC-Aktion",f"Diesen freigegebenen PC-Befehl ausführen?\n{text}",default="no"):return
            self.route_text.set("PC · fester freigegebener Befehl · ohne LLM")
            self.busy(True);self.set_status("Freigegebener Sprachbefehl")
            self.run_worker(lambda:self.events.put(("tool_answer",execute_action(intent.value,cfg))));return
        if intent.kind=="read":
            if intent.value=="ollama" and (self.ollama.proc is None or self.ollama.proc.poll() is not None):
                self.wake_reply("Mistress-Ollama ist nicht gestartet.");return
            self.busy(True);self.run_worker(lambda:self.events.put(("tool_answer",read_tool(intent.value,self.ambient_root))));return
        if intent.kind=="personal" and not self.wake_personal:
            self.wake_reply("Persönliches Profil ist für diese Sprachsitzung nicht freigegeben.");return
        # Explicit thinking must be recognized as such in both paths; no accidental LLM launch.
        if rough_intent.kind!=intent.kind:
            self.wake_reply("Denkauftrag nicht eindeutig erkannt. Bitte erneut sagen.");return
        self.wake_question((gen,intent.kind,intent.value))
    def wake_question(self,value):
        gen,kind,question=value;self.busy(False)
        if gen!=self.wake_generation:return
        # No voice-triggered cloud or private archive opt-in.
        purpose={"personal":PURPOSES[0],"think":PURPOSES[1],"knowledge":PURPOSES[2]}[kind]
        self.choose_purpose(purpose,restore=True)
        if self.chosen_purpose!=purpose:
            self.wake_reply("Persönliches Profil fehlt.");return
        self.set_text(self.prompt,question)
        self.private_knowledge.set(False);self.route_prompt(automatic=True)
    def toggle_bridge(self):
        if self.bridge is not None:
            self.bridge.stop();self.bridge=None;self.bridge_status.set("Rückverbindung aus");self.bridge_btn.configure(text="Home Assistant: Rückverbindung aktivieren");return
        if not messagebox.askyesno("Home Assistant","Optional: Die beiden Helfer input_text.mistress_status und input_button.mistress_ruhe müssen existieren. Nur Betriebsstatus und Ruhe-Knopf; keine privaten Texte, kein Fernstart des Mikrofons. Verbinden?",default="no"):return
        try:
            cfg=load_actions(self.ambient_config)
            if not cfg["url"] or not cfg["token"]:raise ValueError("Home Assistant zuerst unter Gerätefreigaben verbinden.")
            self.bridge=Bridge(cfg,lambda k,v:self.events.put((k,v)));self.bridge.start()
            self.bridge_status.set("Rückverbindung aktiv (5 s Abfrage)");self.bridge_btn.configure(text="Rückverbindung trennen")
        except Exception as e:messagebox.showerror("Home Assistant",str(e))
    def hide_tray(self):
        try:
            import pystray
            from PIL import Image,ImageDraw
            if self.tray is None:
                im=Image.new("RGB",(64,64),"#211b2c");draw=ImageDraw.Draw(im);draw.ellipse((9,9,55,55),fill="#8250aa");draw.text((26,20),"M",fill="white")
                def emit(kind):return lambda icon,item:self.events.put((kind,None))
                self.tray=pystray.Icon("Mistress",im,"Mistress",pystray.Menu(pystray.MenuItem("Öffnen",emit("tray_show"),default=True),pystray.MenuItem("Mikrofon aus",emit("tray_mute")),pystray.MenuItem("Vorlesen stoppen",emit("tray_quiet")),pystray.MenuItem("Beenden",emit("tray_exit"))))
                self.tray.run_detached()
            self.win.withdraw()
        except Exception as e:messagebox.showerror("Infobereich",str(e))
    def ambient_close(self):
        self.wake_generation+=1
        if self.wake is not None:self.wake.stop()
        if self.bridge is not None:self.bridge.stop()
        if self.tray is not None:
            try:self.tray.stop()
            except Exception:pass
