"""Opt-in catalog download GUI; never serves or indexes private files."""
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import queue, threading, shutil, webbrowser
from archives_v02 import CATALOG, download, G

def open_archives(parent):
    win=tk.Toplevel(parent); win.title("Mistress · Offline-Archivmanager"); win.geometry("920x530");win.transient(parent);win.grab_set()
    local=Path(__file__).resolve().parent.parent/"Knowledge"/"Archives"
    existing=Path(__file__).resolve().parent.parent.parent/"Knowledge"/"Archives"
    default=local if local.is_dir() or not existing.is_dir() else existing
    default.mkdir(parents=True,exist_ok=True)
    folder=tk.StringVar(value=str(default))
    status=tk.StringVar(value="Katalogstand 29.12.2026 · keine automatischen Downloads.")
    row=ttk.Frame(win);row.pack(fill="x",padx=10,pady=8)
    ttk.Label(row,text="Zielordner").pack(side="left")
    entry=ttk.Entry(row,textvariable=folder);entry.pack(side="left",fill="x",expand=True,padx=5)
    def choose():
        d=filedialog.askdirectory(parent=win)
        if d:folder.set(d);refresh()
    chooser=ttk.Button(row,text="Durchsuchen",command=choose);chooser.pack(side="left")
    tree=ttk.Treeview(win,columns=("name","size","status"),show="headings",selectmode="browse")
    for col,label,w in (("name","Öffentliches Archiv",430),("size","ca. Größe",100),("status","Zielstatus",230)):
        tree.heading(col,text=label);tree.column(col,width=w)
    tree.pack(fill="both",expand=True,padx=10)
    def refresh():
        tree.delete(*tree.get_children())
        try:
            p=Path(folder.get()); free=f"{shutil.disk_usage(p).free/G:.1f} GiB frei" if p.is_dir() else "Zielordner fehlt"
        except OSError:free="Ziel nicht erreichbar"
        for i,(label,path,sz) in enumerate(CATALOG):
            dest=p/Path(path).name
            try: state="Vorhanden (nicht geprüft)" if dest.is_file() else ("Teiltransfer" if dest.with_suffix(".zim.partial").exists() else "Nicht vorhanden")
            except OSError:state="Nicht erreichbar"
            tree.insert("","end",iid=str(i),values=(label,f"{sz:.2f} GiB" if sz>=1 else f"{sz*1024:.1f} MiB",state))
        status.set(free+" · Nur ausgewählte Downloads.")
    running=False
    def begin():
        nonlocal running
        sel=tree.selection()
        if running or not sel:return
        item=CATALOG[int(sel[0])];p=Path(folder.get())
        if not p.is_absolute() or not p.is_dir():
            messagebox.showerror("Ziel","Vorhandenen absoluten Zielordner wählen (bei Bedarf vorher erstellen).",parent=win);return
        if not messagebox.askyesno("Download",f"{item[0]} jetzt aus dem Internet laden?\nZiel: {p}\nKeine anderen Archive werden geladen.",parent=win,default="no"):return
        running=True;status.set("Download vorbereitet …")
        for b in (start,chooser,update,entry):b.configure(state="disabled")
        q=queue.Queue()
        def job():
            try:download(item,p,lambda s:q.put(("progress",s)))
            except BaseException as e:q.put(("error",str(e)))
            finally:q.put(("end",""))
        def poll():
            nonlocal running
            try:
                while True:
                    kind,msg=q.get_nowait()
                    if kind=="progress":status.set(msg)
                    elif kind=="error":messagebox.showerror("Download",msg,parent=win)
                    elif kind=="end":
                        running=False
                        for b in (start,chooser,update,entry):b.configure(state="normal")
                        refresh();return
            except queue.Empty:win.after(150,poll)
        threading.Thread(target=job,daemon=True).start();win.after(150,poll)
    def close():
        if running:messagebox.showinfo("Download","Bitte Download beenden lassen. Ein harter Abbruch lässt .partial zurück.",parent=win)
        else:win.destroy()
    win.protocol("WM_DELETE_WINDOW",close)
    bar=ttk.Frame(win);bar.pack(fill="x",padx=10,pady=6)
    start=ttk.Button(bar,text="Ausgewähltes Archiv laden",command=begin);start.pack(side="left")
    update=ttk.Button(bar,text="Ordner prüfen",command=refresh);update.pack(side="left",padx=5)
    ttk.Button(bar,text="Offiziellen Katalog öffnen",command=lambda:webbrowser.open("https://library.kiwix.org/")).pack(side="left",padx=5)
    ttk.Label(win,textvariable=status).pack(anchor="w",padx=10)
    ttk.Label(win,text="Archive anschließend in Kiwix Serve bereitstellen und im Wissensprofil aktivieren.").pack(anchor="w",padx=10,pady=(0,6))
    refresh()
if __name__=="__main__":
    root=tk.Tk();root.withdraw();open_archives(root)
    def watch():
        if not root.winfo_children():root.destroy()
        else:root.after(200,watch)
    root.after(200,watch);root.mainloop()
