"""GUI bridge. Catalog lives only in memory; every command refreshes permissions."""
import tkinter as tk
from tkinter import ttk,messagebox
from ha_native import discover,describe,execute
from action_engine import api
from voice_policy import agreed_light,apply_light

class NativeUI:
    def native_init(self,settings,config,load):
        self.native_config=config;self.native_load=load;self.ha_catalog={}
        self.ha_status=tk.StringVar(value="Home Assistant: noch nicht synchronisiert")
        self.ha_test_btn=ttk.Button(settings,text="Home Assistant · Geräte & Verbindung prüfen",command=self.test_ha)
        self.ha_test_btn.pack(fill="x",pady=4)
        ttk.Label(settings,textvariable=self.ha_status,wraplength=550).pack(anchor="w")
        self.control_widgets+=(self.ha_test_btn,)
    def configure_native_actions(self,configure,parent,path):
        configure(parent,path)
        self.ha_catalog={};self.ha_status.set("Home Assistant: Freigaben werden neu gelesen")
        self.native_startup()
    def native_startup(self):
        if self.closing or self.worker:return
        try:
            cfg=self.native_load(self.native_config)
            if cfg.get("url") and cfg.get("token"):self.test_ha(False)
        except Exception:self.ha_status.set("Home Assistant: Konfiguration prüfen")
    def test_ha(self,show=True):
        if self.worker:return
        self.busy(True);self.set_status("Assist-Freigaben werden gelesen")
        def job():
            try:self.events.put(("native_catalog",(discover(self.native_load(self.native_config)),show,None)))
            except Exception as e:self.events.put(("native_catalog",({},show,str(e))))
        self.run_worker(job)
    def catalog_result(self,value):
        catalog,show,error=value;self.ha_catalog=catalog;self.busy(False)
        self.ha_status.set("Home Assistant: "+(error if error else f"{len(catalog)} Assist-Entitäten synchronisiert"))
        self.set_status("Assist-Abfrage beendet")
        if show:
            if error:messagebox.showerror("Home Assistant",error);return
            win=tk.Toplevel(self.win);win.title("Assist-Freigaben · Home Assistant");win.geometry("720x500")
            ttk.Label(win,text="Nur lesend · Änderungen direkt in Home Assistant").pack(anchor="w",padx=8,pady=8)
            frame=ttk.Frame(win);frame.pack(fill="both",expand=True,padx=8,pady=8)
            scroll=ttk.Scrollbar(frame);scroll.pack(side="right",fill="y")
            box=tk.Text(frame,wrap="word",yscrollcommand=scroll.set);box.pack(fill="both",expand=True);scroll.configure(command=box.yview)
            box.insert("1.0",describe(catalog));box.configure(state="disabled")
    def native_prompt(self,text=None,wake=False,rough=None):
        if self.worker:return
        if getattr(self,"personal_active",False) or self.private_knowledge.get():
            messagebox.showinfo("Home Assistant","Privatmodus aktiv. Bitte Smart Home ohne Privatwissen auswählen.");return
        text=self.get_prompt() if text is None else text
        target=agreed_light(rough,text,self.ha_catalog) if wake and rough else None
        if target is None and not messagebox.askyesno("Home Assistant",f"Diesen Befehl an den lokalen Home-Assistant-Agenten senden?\n\n{text}",default="no"):return
        self.route_text.set("Home Assistant · nativer Assist · ohne Ollama")
        self.busy(True);self.set_status("Assist-Freigaben und Befehl werden geprüft")
        def job():
            try:
                cfg=self.native_load(self.native_config);catalog=discover(cfg)
                self.events.put(("native_cache",catalog))
                if target is not None:
                    if agreed_light(rough,text,catalog)!=target:raise ValueError("Sprachziel oder Freigabe geändert. Keine Aktion.")
                    answer=apply_light(cfg,target,catalog,api)
                else:
                    answer=execute(cfg,text,catalog)
            except Exception as e:answer="Home Assistant: "+str(e)+"\nKeine automatische Wiederholung oder LLM-Weitergabe."
            self.events.put(("tool_answer",answer))
        self.run_worker(job)
