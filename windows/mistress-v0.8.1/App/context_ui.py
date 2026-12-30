"""Private context configuration; no network except optional local Ollama embeddings."""
import tkinter as tk
from tkinter import ttk,filedialog,messagebox
import queue,threading
from context_engine import load,save,read_source,build_index,MAX_SUMMARY

def edit_context(parent,root,changed):
    try:data=load(root)
    except Exception as e:messagebox.showerror("Kontext",str(e),parent=parent);return
    win=tk.Toplevel(parent);win.title("Context Engine · privater Grundkontext");win.geometry("860x620");win.transient(parent);win.grab_set()
    ttk.Label(win,text="Grundkontext: wird in jeder persönlichen lokalen Anfrage mitgegeben. Keine Cloud.").pack(anchor="w",padx=12,pady=8)
    box=tk.Text(win,wrap="word",height=12);box.pack(fill="both",expand=True,padx=12);box.insert("1.0",data["summary"])
    count=tk.StringVar()
    def counter(*a):count.set(f"{len(box.get('1.0','end-1c'))}/{MAX_SUMMARY} Zeichen")
    box.bind("<KeyRelease>",counter);counter()
    ttk.Label(win,textvariable=count).pack(anchor="w",padx=12)
    status=tk.StringVar(value="Dossier: "+(data["name"] or "noch nicht ausgewählt"))
    running=False;cancel=threading.Event()
    def load_summary():
        p=filedialog.askopenfilename(parent=win,filetypes=[("Text / Markdown","*.txt *.md")])
        if not p:return
        try:
            _,s=read_source(p)
            if len(s)>MAX_SUMMARY:raise ValueError("Grundkontext zu lang. Bitte kompakte Datei wählen, vollständiges Dossier separat.")
            box.delete("1.0","end");box.insert("1.0",s);counter()
        except Exception as e:messagebox.showerror("Kontext",str(e),parent=win)
    def dossier():
        p=filedialog.askopenfilename(parent=win,filetypes=[("Text / Markdown","*.md *.txt *.markdown")])
        if not p:return
        try:
            n,s=read_source(p);data.update(name=n,source=s);status.set("Dossier: "+n+" · Semantikindex ggf. neu bauen")
        except Exception as e:messagebox.showerror("Kontext",str(e),parent=win)
    def clear_dossier():
        data.update(name="",source="");status.set("Kein Dossier; alter Index wird nicht verwendet.")
    row=ttk.Frame(win);row.pack(fill="x",padx=12,pady=5)
    b1=ttk.Button(row,text="Grundkontext aus TXT/MD laden",command=load_summary);b1.pack(side="left")
    b2=ttk.Button(row,text="Vollständiges Dossier wählen",command=dossier);b2.pack(side="left",padx=5)
    b3=ttk.Button(row,text="Dossier abwählen",command=clear_dossier);b3.pack(side="left")
    ttk.Label(win,textvariable=status,wraplength=820).pack(anchor="w",padx=12)
    ctx=tk.StringVar(value=str(data["ctx"]))
    line=ttk.Frame(win);line.pack(fill="x",padx=12,pady=8)
    ttk.Label(line,text="Ollama-Kontext").pack(side="left")
    cb=ttk.Combobox(line,values=("4096","8192"),textvariable=ctx,state="readonly",width=10);cb.pack(side="left",padx=5)
    ttk.Label(line,text="4096 empfohlen für RTX 2060; 8192 kann mehr CPU/RAM benötigen.").pack(side="left")
    def commit():
        data.update(summary=box.get("1.0","end-1c").strip(),ctx=int(ctx.get()))
        save(root,data)
    def done():
        try:commit();win.destroy();changed()
        except Exception as e:messagebox.showerror("Kontext",str(e),parent=win)
    def index():
        nonlocal running
        try:commit()
        except Exception as e:messagebox.showerror("Kontext",str(e),parent=win);return
        if not data["source"]:messagebox.showinfo("Index","Zuerst Dossier wählen.",parent=win);return
        if not messagebox.askyesno("Lokaler Index","Dossier jetzt mit installiertem bge-m3 über 127.0.0.1:11435 semantisch indexieren? Keine Downloads, keine Cloud. Kann dauern.",parent=win,default="no"):return
        running=True;cancel.clear()
        for b in (b1,b2,b3,saveb,indexb,cb,box):b.configure(state="disabled")
        stop.configure(state="normal");q=queue.Queue();status.set("Index wird lokal erzeugt …")
        def worker():
            try:q.put(("ok",build_index(root,data,lambda a,b:q.put(("progress",(a,b))),cancel.is_set)))
            except Exception as e:q.put(("error",str(e)))
        def poll():
            nonlocal running
            try:
                while True:
                    k,v=q.get_nowait()
                    if k=="progress":status.set(f"Embeddings {v[0]}/{v[1]}")
                    else:
                        running=False
                        for b in (b1,b2,b3,saveb,indexb,box):b.configure(state="normal")
                        cb.configure(state="readonly");stop.configure(state="disabled")
                        status.set(f"Index fertig: {v} Abschnitte" if k=="ok" else v)
                        return
            except queue.Empty:win.after(120,poll)
        threading.Thread(target=worker,daemon=True).start();win.after(120,poll)
    row=ttk.Frame(win);row.pack(fill="x",padx=12,pady=8)
    indexb=ttk.Button(row,text="Semantikindex erstellen",command=index);indexb.pack(side="left")
    stop=ttk.Button(row,text="Abbrechen",command=cancel.set,state="disabled");stop.pack(side="left",padx=5)
    saveb=ttk.Button(row,text="Speichern & schließen",command=done);saveb.pack(side="right")
    ttk.Label(win,text="Grundkontext und Dossier werden lokal als unverschlüsselte private Daten gespeichert.").pack(anchor="w",padx=12,pady=6)
    def close():
        if running:cancel.set();return
        win.destroy();changed()
    win.protocol("WM_DELETE_WINDOW",close)
