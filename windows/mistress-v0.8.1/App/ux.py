"""Plain-language local interface. Preferences are local, not conversation data."""
import json,os,tempfile
from pathlib import Path
import tkinter as tk
from tkinter import ttk,messagebox
PURPOSES=("Persönliche Assistenz","Freies Gespräch","Wissensrecherche","Smart Home","PC-Assistent")
ADVANCED="Erweiterte Werkzeuge"
DESCRIPTIONS={
    PURPOSES[0]:"Dein persönliches Profil und Gedächtnis. Nur lokal.",
    PURPOSES[1]:"Freies Gespräch mit Qwen, ohne Privatwissen oder Internet.",
    PURPOSES[2]:"Suche in den ausgewählten Wissensarchiven und Notizen.",
    PURPOSES[3]:"Freigegebene Geräte steuern oder ihren Zustand abfragen.",
    PURPOSES[4]:"Freigegebene Programme öffnen und Systeminformationen ablesen.",
    ADVANCED:"Manuelle Werkzeugauswahl; Cloud nur nach ausdrücklicher Freigabe."
}
def read_prefs(path):
    if not path.exists():return {}
    d=json.loads(path.read_text(encoding="utf-8"))
    return d if isinstance(d,dict) else {}
def write_prefs(path,changes):
    d=read_prefs(path);d.update(changes)
    fd,tmp=tempfile.mkstemp(dir=path.parent,prefix=".ui-")
    try:
        with os.fdopen(fd,"w",encoding="utf-8") as f:json.dump(d,f,ensure_ascii=False,indent=2);f.flush();os.fsync(f.fileno())
        os.replace(tmp,path)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)
def installed_models(root):
    return tuple(n for n in ("base","small","medium") if (root/n/"model.bin").is_file())
def profile_label(p):
    n=len(p["books"]);return ("Nur belegte Quellen" if p["strict"] else "Quellen + lokale KI")+f" · {n} Wissensarchive"+(" · Eigene Notizen" if p["public"] else "")
def layout(a,win,model_root,root,actions_cfg,mode_values,auto_label,open_manager,edit_profiles,open_archives,configure_actions):
    win.title("Mistress 0.8.1");win.geometry("980x870");win.minsize(720,580)
    win.configure(bg="#18141f")
    style=ttk.Style(win);style.theme_use("clam")
    bg="#211b2c";fg="#f0e9f4";muted="#b9a9c5"
    style.configure(".",background=bg,foreground=fg,font=("Segoe UI",10))
    style.configure("TFrame",background=bg);style.configure("TLabel",background=bg,foreground=fg)
    style.configure("TButton",background="#463654",foreground=fg,padding=7,borderwidth=0)
    style.map("TButton",background=[("active","#654578"),("disabled","#30283a")],foreground=[("disabled","#92859e")])
    style.configure("Primary.TButton",background="#8250aa",foreground="white",padding=9)
    style.configure("Stop.TButton",background="#81384f",foreground="white",padding=9)
    style.configure("Title.TLabel",font=("Segoe UI",25,"bold"),foreground="#e9b5ff")
    style.configure("Muted.TLabel",foreground=muted)
    style.configure("TCombobox",fieldbackground="#33283e",foreground=fg,background="#463654",arrowcolor=fg)
    style.map("TCombobox",fieldbackground=[("readonly","#33283e")],foreground=[("readonly",fg)])
    style.configure("TNotebook",background=bg,borderwidth=0);style.configure("TNotebook.Tab",padding=(12,7),background="#352a40")
    style.map("TNotebook.Tab",background=[("selected","#63437b")],foreground=[("selected","white")])
    style.configure("TCheckbutton",background=bg,foreground=fg)
    outer=ttk.Frame(win,padding=14);outer.pack(fill="both",expand=True)
    head=ttk.Frame(outer);head.pack(fill="x")
    ttk.Label(head,text="MISTRESS",style="Title.TLabel").pack(side="left")
    ttk.Label(head,text="0.8.1 · Home Assistant Native",style="Muted.TLabel").pack(side="right")
    a.tabs=ttk.Notebook(outer);a.tabs.pack(fill="both",expand=True,pady=(8,0))
    main,knowledge,settings,diag=[ttk.Frame(a.tabs,padding=14) for _ in range(4)]
    for tab,label in zip((main,knowledge,settings,diag),("Gespräch","Wissen","Einstellungen","Diagnose")):a.tabs.add(tab,text=label)
    a.main_tab=main
    row=ttk.Frame(main);row.pack(fill="x")
    a.record=ttk.Button(row,text="● Aufnahme starten",command=a.start,style="Primary.TButton");a.record.pack(side="left")
    a.stop=ttk.Button(row,text="■ Erkennen",command=a.finish,state="disabled");a.stop.pack(side="left",padx=5)
    a.discard=ttk.Button(row,text="Verwerfen",command=lambda:a.finish(cancel=True),state="disabled");a.discard.pack(side="left")
    a.status=tk.StringVar(value="Bereit · Mikrofon aus")
    a.status_label=tk.Label(main,textvariable=a.status,anchor="w",bg=bg,fg="#9bdcc0",font=("Segoe UI",11,"bold"))
    a.status_label.pack(fill="x",pady=8)
    ttk.Label(main,text="Wie soll Mistress dir helfen?").pack(anchor="w")
    a.purpose=ttk.Combobox(main,values=PURPOSES,state="readonly");a.purpose.pack(fill="x",pady=4)
    a.purpose_info=tk.StringVar();ttk.Label(main,textvariable=a.purpose_info,style="Muted.TLabel",wraplength=650).pack(anchor="w",pady=(0,8))
    a.purpose.bind("<<ComboboxSelected>>",lambda _:a.choose_purpose(a.purpose.get()))
    ttk.Label(main,text="Deine Nachricht").pack(anchor="w")
    def text(parent,height,readonly=False):
        w=tk.Text(parent,height=height,wrap="word",font=("Segoe UI",12),background="#30263a",foreground=fg,insertbackground=fg,selectbackground="#8051a3",relief="flat",padx=9,pady=7,undo=not readonly)
        if readonly:w.configure(state="disabled")
        return w
    a.prompt=text(main,5);a.prompt.pack(fill="x")
    a.prompt.bind("<KeyRelease>",lambda _:a.preview_route())
    row=ttk.Frame(main);row.pack(fill="x",pady=7)
    a.ask=ttk.Button(row,text="Senden",command=a.route_prompt,style="Primary.TButton");a.ask.pack(side="left",fill="x",expand=True)
    a.clear=ttk.Button(row,text="Neues Gespräch",command=a.clear_session);a.clear.pack(side="right",padx=(8,0))
    ttk.Label(main,text="Antwort").pack(anchor="w")
    a.answer=text(main,8,True);a.answer.pack(fill="both",expand=True)
    row=ttk.Frame(main);row.pack(fill="x",pady=(8,0))
    a.speak_auto=tk.BooleanVar(value=False)
    ttk.Checkbutton(row,text="Vorlesen",variable=a.speak_auto,command=a.speech_preference).pack(side="left")
    a.replay=ttk.Button(row,text="Noch einmal",command=a.read_again);a.replay.pack(side="left",padx=6)
    a.sound_stop=ttk.Button(row,text="■ Vorlesen stoppen",command=a.stop_speech,style="Stop.TButton");a.sound_stop.pack(side="right")
    # Settings and knowledge tools are not in the conversation area.
    ttk.Label(knowledge,text="Wissensquellen",style="Title.TLabel").pack(anchor="w")
    a.profile_combo=ttk.Combobox(knowledge,state="readonly");a.profile_combo.pack(fill="x",pady=6)
    a.profile_combo.bind("<<ComboboxSelected>>",lambda _:a.change_profile())
    a.profile_summary=tk.StringVar();ttk.Label(knowledge,textvariable=a.profile_summary,wraplength=650).pack(anchor="w",pady=5)
    a.private_btn=ttk.Checkbutton(knowledge,text="Private Notizen einmalig für die nächste Wissensfrage zulassen",variable=a.private_knowledge);a.private_btn.pack(anchor="w",pady=6)
    a.knowledge_btn=ttk.Button(knowledge,text="Eigene Notizen und Gedächtnis",command=lambda:open_manager(win,a.store));a.knowledge_btn.pack(fill="x",pady=3)
    a.profile_btn=ttk.Button(knowledge,text="Wissensprofile und Archive auswählen",command=lambda:edit_profiles(win,a.profiles,a.refresh_profile));a.profile_btn.pack(fill="x",pady=3)
    a.archive_btn=ttk.Button(knowledge,text="Offline-Wissensarchive verwalten",command=lambda:open_archives(win));a.archive_btn.pack(fill="x",pady=3)
    a.context_btn=ttk.Button(knowledge,text="Persönliches Profil bearbeiten",command=a.configure_context);a.context_btn.pack(fill="x",pady=3)
    a.personal_status=tk.StringVar(value="Persönliches Profil nur im persönlichen Modus.")
    ttk.Label(knowledge,textvariable=a.personal_status,wraplength=650).pack(anchor="w",pady=10)
    ttk.Label(settings,text="Sprache und Geräte",style="Title.TLabel").pack(anchor="w")
    ttk.Label(settings,text="Mikrofon").pack(anchor="w",pady=(12,0))
    a.device=ttk.Combobox(settings,state="readonly");a.device.pack(fill="x",pady=3)
    a.refresh_btn=ttk.Button(settings,text="Mikrofone aktualisieren",command=a.refresh);a.refresh_btn.pack(anchor="w")
    a.auto=tk.BooleanVar(value=True);ttk.Checkbutton(settings,text="Nach der Erkennung automatisch senden",variable=a.auto).pack(anchor="w",pady=10)
    ttk.Label(settings,text="Spracherkennung (Deutsch)").pack(anchor="w")
    a.models=ttk.Combobox(settings,state="readonly",values=installed_models(model_root));a.models.pack(fill="x",pady=4)
    pref=root/"Config"/"whisper.txt";preferred=pref.read_text().strip() if pref.exists() else "base"
    a.models.set(preferred if preferred in a.models["values"] else ("base" if "base" in a.models["values"] else next(iter(a.models["values"]),"")))
    a.models.bind("<<ComboboxSelected>>",lambda _:a.save_model())
    ttk.Label(settings,text="Base: schnell · Small: genauer · Medium: oft noch genauer, langsamer",wraplength=650,style="Muted.TLabel").pack(anchor="w")
    a.download_btn=ttk.Button(settings,text="Small / Medium herunterladen …",command=a.download_model);a.download_btn.pack(anchor="w",pady=6)
    a.model_refresh=ttk.Button(settings,text="Installierte Modelle aktualisieren",command=a.refresh_models);a.model_refresh.pack(anchor="w")
    ttk.Label(settings,text=f"Modellspeicher: {model_root.parent}",wraplength=650,style="Muted.TLabel").pack(anchor="w",pady=8)
    a.action_btn=ttk.Button(settings,text="Home Assistant verbinden / PC-Programme",command=lambda:a.configure_native_actions(configure_actions,win,actions_cfg));a.action_btn.pack(fill="x",pady=4)
    ttk.Label(diag,text="Erweiterte Diagnose",style="Title.TLabel").pack(anchor="w")
    a.mode=ttk.Combobox(diag,values=mode_values,state="readonly");a.mode.set(auto_label);a.mode.pack(fill="x",pady=6)
    a.preview=ttk.Button(diag,text="Erweiterten Router aktivieren",command=a.enable_advanced);a.preview.pack(anchor="w")
    a.route_text=tk.StringVar(value="Noch keine Entscheidung.")
    ttk.Label(diag,textvariable=a.route_text,wraplength=650).pack(anchor="w",pady=8)
    a.stats=tk.StringVar();ttk.Label(diag,textvariable=a.stats,wraplength=650).pack(anchor="w")
    ttk.Label(diag,text="Zeichen = Textlänge. Tokens = Teile von Wörtern im Arbeitsgedächtnis. Das Kontextlimit umfasst Profil, Frage, Verlauf und Antwort.",wraplength=650,style="Muted.TLabel").pack(anchor="w",pady=8)
    a.control_widgets=(a.record,a.ask,a.clear,a.replay,a.refresh_btn,a.knowledge_btn,a.profile_btn,a.archive_btn,a.private_btn,a.context_btn,a.action_btn,a.preview,a.download_btn,a.model_refresh)
