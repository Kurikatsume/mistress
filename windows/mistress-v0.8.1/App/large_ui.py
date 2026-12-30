"""German UI for explicit local large document imports; no Tk calls from workers."""
import queue, threading, time
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, simpledialog, messagebox
from large_docs import import_document, list_page, enabled, LIMIT, Cancelled, Duplicate

def open_large(parent, root, initial="private"):
    win=tk.Toplevel(parent);win.title("Mistress · Große Dokumente (bis 1 GiB)");win.geometry("900x550");win.transient(parent);win.grab_set()
    scope=tk.StringVar(value=initial);status=tk.StringVar(value="Private und öffentliche Bestände bleiben getrennt.")
    top=ttk.Frame(win);top.pack(fill="x",padx=12,pady=8)
    ttk.Label(top,text="Lokaler Wissensbereich").pack(side="left")
    combo=ttk.Combobox(top,textvariable=scope,values=("private","public"),state="readonly",width=14);combo.pack(side="left",padx=6)
    table=ttk.Treeview(win,columns=("title","size","parts","state"),show="headings",selectmode="browse")
    for col,name,w in (("title","Dokument",440),("size","MiB",90),("parts","Abschnitte",100),("state","Suche",110)):
        table.heading(col,text=name);table.column(col,width=w)
    table.pack(fill="both",expand=True,padx=12)
    page=0;total=0;running=False;rows={}
    cancel=threading.Event();events=queue.Queue()
    def refresh():
        nonlocal total
        table.delete(*table.get_children());rows.clear()
        try:
            docs,total=list_page(root,scope.get(),page*50)
            for ident,title,name,size,count,on,sha in docs:
                rows[str(ident)]=(title,on,sha,name)
                table.insert("","end",iid=str(ident),values=(title,f"{size/2**20:.2f}",count,"Aktiv" if on else "Deaktiviert"))
            pages.set(f"Seite {page+1} · {total} Dokumente")
        except Exception as e:messagebox.showerror("Dokumente",str(e),parent=win)
    def switch(*a):
        nonlocal page
        page=0;refresh()
    def nav(delta):
        nonlocal page
        if not running and 0<=page+delta<=max(0,(total-1)//50):page+=delta;refresh()
    def toggle():
        if running or not table.selection():return
        ident=table.selection()[0];title,on,sha,name=rows[ident]
        try:enabled(root,scope.get(),int(ident),not on);refresh()
        except Exception as e:messagebox.showerror("Dokumente",str(e),parent=win)
    def details():
        if not table.selection():return
        title,on,sha,name=rows[table.selection()[0]]
        messagebox.showinfo("Dokument",f"{title}\nDatei: {name}\nSHA256: {sha}\nSuche: {'Aktiv' if on else 'Deaktiviert'}",parent=win)
    def controls(on):
        for b in (start,change,prev,nxt):b.configure(state="normal" if on else "disabled")
        combo.configure(state="readonly" if on else "disabled")
        stop.configure(state="disabled" if on else "normal")
    def begin():
        nonlocal running
        if running:return
        p=filedialog.askopenfilename(parent=win,filetypes=[("Markdown / Text","*.md *.markdown *.txt")])
        if not p:return
        try:
            size=Path(p).stat().st_size
            if not 0<size<=LIMIT:raise ValueError("Datei muss 1 Byte bis 1 GiB groß sein.")
        except Exception as e:messagebox.showerror("Import",str(e),parent=win);return
        title=simpledialog.askstring("Titel","Dokumenttitel:",initialvalue=Path(p).stem[:180],parent=win)
        if not title:return
        source=simpledialog.askstring("Quelle","Herkunft / Quellenvermerk:",initialvalue="Eigene Datei",parent=win)
        if not source:return
        target=scope.get()
        if not messagebox.askyesno("Import bestätigen",f"{Path(p).name}\n{size/2**20:.2f} MiB in {target} importieren?\nNur lokal. Original bleibt unverändert. Index benötigt zusätzlichen Speicher auf dem Mistress-Datenlaufwerk.",parent=win,default="no"):return
        running=True;cancel.clear();controls(False);status.set("Datei wird geprüft …");bar["value"]=0
        def worker():
            last=0.;lastphase=""
            def progress(phase,done,total):
                nonlocal last,lastphase
                now=time.monotonic()
                if phase!=lastphase or done==total or now-last>=.2:
                    events.put(("progress",(phase,done,total)));last=now;lastphase=phase
            try:events.put(("ok",import_document(root,target,p,title,source,cancel.is_set,progress)))
            except (Cancelled,Duplicate) as e:events.put(("notice",str(e)))
            except Exception as e:events.put(("error",str(e)))
        def poll():
            nonlocal running
            try:
                while True:
                    kind,msg=events.get_nowait()
                    if kind=="progress":
                        phase,done,whole=msg
                        pct=100*done/max(whole,1);bar["value"]=pct/2+(0 if phase=="SHA256" else 50)
                        status.set(f"{phase}: {pct:.1f} % · {done/2**20:.1f}/{whole/2**20:.1f} MiB")
                        if phase=="Speichern":stop.configure(state="disabled")
                    else:
                        running=False;controls(True);refresh()
                        if kind=="ok":bar["value"]=100;status.set(f"Import abgeschlossen: {msg[0]:,} Abschnitte · SHA256 geprüft.")
                        else:
                            bar["value"]=0;status.set(msg)
                            if kind=="error":messagebox.showerror("Import",msg,parent=win)
                        return
            except queue.Empty:win.after(120,poll)
        threading.Thread(target=worker,daemon=True).start();win.after(120,poll)
    def close():
        if running:
            if messagebox.askyesno("Import","Import abbrechen? Bereits bestehende Dokumente bleiben erhalten. Bitte Rückabwicklung abwarten.",parent=win):cancel.set();status.set("Abbruch angefordert …")
            return
        win.destroy()
        if parent.winfo_exists():parent.grab_set()
    win.protocol("WM_DELETE_WINDOW",close)
    navrow=ttk.Frame(win);navrow.pack(fill="x",padx=12,pady=5)
    prev=ttk.Button(navrow,text="←",command=lambda:nav(-1));prev.pack(side="left")
    nxt=ttk.Button(navrow,text="→",command=lambda:nav(1));nxt.pack(side="left",padx=4)
    pages=tk.StringVar();ttk.Label(navrow,textvariable=pages).pack(side="left",padx=6)
    change=ttk.Button(navrow,text="Aktivieren / deaktivieren",command=toggle);change.pack(side="right")
    ttk.Button(navrow,text="Datei / SHA256",command=details).pack(side="right",padx=5)
    action=ttk.Frame(win);action.pack(fill="x",padx=12,pady=4)
    start=ttk.Button(action,text="TXT/MD bis 1 GiB importieren",command=begin);start.pack(side="left")
    stop=ttk.Button(action,text="Import abbrechen",command=lambda:cancel.set(),state="disabled");stop.pack(side="left",padx=6)
    ttk.Label(action,text="Aktive Dokumente sind im gewählten Suchbereich verfügbar.").pack(side="left")
    bar=ttk.Progressbar(win,maximum=100);bar.pack(fill="x",padx=12,pady=4)
    ttk.Label(win,textvariable=status,wraplength=850).pack(anchor="w",padx=12,pady=(0,8))
    combo.bind("<<ComboboxSelected>>",switch);refresh()
