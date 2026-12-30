"""Manual knowledge and vocabulary management; no automatic file indexing."""
import tkinter as tk
from tkinter import ttk, simpledialog, messagebox, filedialog
from pathlib import Path
from large_ui import open_large
def open_manager(parent,store):
    win=tk.Toplevel(parent); win.title("Mistress – Wissen & Gedächtnis"); win.geometry("850x600")
    win.transient(parent); win.grab_set()
    scope=tk.StringVar(value="private")
    ttk.Label(win,text="Privates Wissen bleibt lokal; öffentliche Sammlung separat.").pack(pady=5)
    ttk.Combobox(win,textvariable=scope,values=("private","public"),state="readonly").pack()
    items=tk.Listbox(win,height=10); items.pack(fill="x",padx=10,pady=5)
    text=tk.Text(win,height=8,wrap="word"); text.pack(fill="both",expand=True,padx=10)
    rows=[]
    def refresh(*a):
        rows[:]=store.list(scope.get()); items.delete(0,"end")
        for r in rows: items.insert("end",f"{r[0]} · {r[1]} · {r[2]}")
        text.delete("1.0","end")
    def selected():
        sel=items.curselection()
        return rows[sel[0]] if sel else None
    def show(*a):
        r=selected()
        if r:
            text.delete("1.0","end");text.insert("end",r[3])
    def save(edit=False,import_file=False):
        r=selected() if edit else None
        if edit and not r:return
        try:
            title=simpledialog.askstring("Titel","Titel:",initialvalue=r[2] if r else "",parent=win)
            if not title:return
            source=simpledialog.askstring("Quelle","Quelle / Herkunft (URL oder eigener Vermerk):",initialvalue=r[4] if r else "",parent=win)
            if not source:return
            body=text.get("1.0","end-1c")
            if import_file:
                path=filedialog.askopenfilename(parent=win,filetypes=[("Text / Markdown","*.txt *.md")])
                if not path:return
                p=Path(path)
                if p.suffix.lower() not in (".txt",".md") or p.stat().st_size>120000:raise ValueError("Nur TXT/MD bis 120 KB")
                body=p.read_text(encoding="utf-8-sig")
            kind=r[1] if r else ("memory" if scope.get()=="private" and messagebox.askyesno("Memory","Als persönliche Erinnerung speichern? Nein = Dokument",parent=win,default="no") else "knowledge")
            if not messagebox.askyesno("Speichern",f"In {scope.get()} speichern?",parent=win,default="no"):return
            store.save(scope.get(),kind,title,body,source,r[0] if r else None);refresh()
        except Exception as e:messagebox.showerror("Mistress",str(e),parent=win)
    def delete():
        r=selected()
        if r and messagebox.askyesno("Löschen","Diesen Eintrag löschen? Sicherungen bleiben erhalten.",parent=win,default="no"):
            store.remove(scope.get(),r[0]);refresh()
    def export():
        path=filedialog.asksaveasfilename(parent=win,defaultextension=".json",filetypes=[("JSON","*.json")])
        if path:
            try:store.export(scope.get(),path)
            except Exception as e:messagebox.showerror("Export",str(e),parent=win)
    bar=ttk.Frame(win);bar.pack(pady=8)
    for label,cb in [("Neu (Textfeld)",lambda:save()),("Bearbeiten",lambda:save(True)),("TXT/MD importieren",lambda:save(import_file=True)),("Löschen",delete),("JSON exportieren",export)]:
        ttk.Button(bar,text=label,command=cb).pack(side="left",padx=3)
    def vocab():
        v=tk.Toplevel(win);v.transient(win);v.grab_set();v.protocol("WM_DELETE_WINDOW",lambda:(v.destroy(),win.grab_set()));v.title("Whisper-Vokabular");v.geometry("400x400")
        l=tk.Listbox(v);l.pack(fill="both",expand=True)
        def reload():
            l.delete(0,"end")
            for word in store.vocabulary():l.insert("end",word)
        def add():
            word=simpledialog.askstring("Vokabular","Begriff:",parent=v)
            if word:store.add_vocab(word);reload()
        def rem():
            if l.curselection():store.remove_vocab(l.get(l.curselection()[0]));reload()
        ttk.Button(v,text="Begriff hinzufügen",command=add).pack()
        ttk.Button(v,text="Auswahl entfernen",command=rem).pack()
        reload()
    ttk.Button(win,text="Whisper-Vokabular bearbeiten",command=vocab).pack(pady=5)
    ttk.Button(win,text="Große Dokumente (bis 1 GiB)",command=lambda:open_large(win,store.root,scope.get())).pack(pady=5)
    items.bind("<<ListboxSelect>>",show);scope.trace_add("write",refresh);refresh()
