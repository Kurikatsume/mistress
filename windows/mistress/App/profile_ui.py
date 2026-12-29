"""German profile editor; archive IDs are exact server names, not inferred file names."""
import copy, threading
import tkinter as tk
from tkinter import ttk, simpledialog, messagebox
from profiles import valid_book, MAX_BOOKS
from profiles_chat import available_books

def edit_profiles(parent, profiles, changed):
    win=tk.Toplevel(parent); win.title("Wissensprofile und Archivfreigaben"); win.geometry("780x570"); win.transient(parent); win.grab_set()
    data=copy.deepcopy(profiles.load())
    name=tk.StringVar(value=data["active"]); strict=tk.BooleanVar(); public=tk.BooleanVar()
    ttk.Label(win,text="Profil auswählen oder neu anlegen. Nur ausdrücklich aktivierte Quellen werden durchsucht.").pack(padx=10,pady=8,anchor="w")
    top=ttk.Frame(win);top.pack(fill="x",padx=10)
    combo=ttk.Combobox(top,textvariable=name,values=list(data["profiles"]),state="readonly",width=35);combo.pack(side="left")
    def add_profile():
        n=simpledialog.askstring("Profil","Neuer Profilname:",parent=win)
        if not n:return
        n=n.strip()
        if not n or len(n)>80 or n in data["profiles"] or len(data["profiles"])>=50:
            messagebox.showerror("Profil","Name ungültig oder bereits vorhanden.",parent=win);return
        data["profiles"][n]={"books":[],"public":False,"strict":True};combo["values"]=list(data["profiles"]);name.set(n);refresh()
    ttk.Button(top,text="Neu",command=add_profile).pack(side="left",padx=5)
    def flags():
        p=data["profiles"][name.get()];p["strict"]=strict.get();p["public"]=public.get()
    ttk.Checkbutton(win,text="Streng: nur Originalauszüge, kein Qwen/Cloud/Werkzeug-Fallback",variable=strict,command=flags).pack(anchor="w",padx=10,pady=4)
    ttk.Checkbutton(win,text="Öffentliche lokale Notizen zusätzlich durchsuchen",variable=public,command=flags).pack(anchor="w",padx=10)
    ttk.Label(win,text=f"Aktive Kiwix-Archive (max. {MAX_BOOKS})").pack(anchor="w",padx=10,pady=(8,0))
    active=tk.Listbox(win,height=6,selectmode="extended");active.pack(fill="x",padx=10)
    def refresh(*a):
        p=data["profiles"][name.get()];strict.set(p["strict"]);public.set(p["public"])
        active.delete(0,"end")
        for book in p["books"]:active.insert("end",book)
    def activate(book):
        if not valid_book(book):
            messagebox.showerror("Archiv","Exakten ZIM-Namen aus /content/<Name>/ verwenden (keinen Dateipfad).",parent=win);return
        b=data["profiles"][name.get()]["books"]
        if book not in b:
            if len(b)>=MAX_BOOKS:messagebox.showerror("Archiv","Maximal 12 Archive pro Profil.",parent=win);return
            b.append(book)
        refresh()
    bar=ttk.Frame(win);bar.pack(fill="x",padx=10)
    def manual():
        b=simpledialog.askstring("Archiv freigeben","Exakter Name aus der lokalen Kiwix-Adresse /content/<Name>/…:",parent=win)
        if b:activate(b.strip())
    def remove():
        b=data["profiles"][name.get()]["books"]
        for i in reversed(active.curselection()):b.pop(i)
        refresh()
    ttk.Button(bar,text="Archivname hinzufügen",command=manual).pack(side="left")
    ttk.Button(bar,text="Auswahl deaktivieren",command=remove).pack(side="left",padx=5)
    ttk.Label(win,text="Lokaler Kiwix-Katalog (optional; kein Internet)").pack(anchor="w",padx=10,pady=(8,0))
    catalog=tk.Listbox(win,height=7);catalog.pack(fill="both",expand=True,padx=10)
    names=[]; status=tk.StringVar(value="Katalog laden oder Archivname manuell eingeben.")
    def loaded(result,error):
        if not win.winfo_exists():return
        names[:]=list(result);catalog.delete(0,"end")
        for b in names:catalog.insert("end",result[b]+" — "+b)
        status.set(error or (f"{len(names)} Archive gefunden." if names else "Keine exakten IDs im Katalog; manuell hinzufügen."))
        refresh_btn.configure(state="normal")
    def load():
        refresh_btn.configure(state="disabled");status.set("Lese 127.0.0.1:8080 …")
        # Poll a queue on the Tk thread; worker never touches Tk.
        import queue
        q=queue.Queue()
        def job():
            try:q.put((available_books(),""))
            except Exception:q.put(({},"Kiwix nicht erreichbar; manuell hinzufügen."))
        def poll():
            try:r,e=q.get_nowait();loaded(r,e)
            except queue.Empty:win.after(100,poll)
        threading.Thread(target=job,daemon=True).start();win.after(100,poll)
    row=ttk.Frame(win);row.pack(fill="x",padx=10)
    refresh_btn=ttk.Button(row,text="Katalog laden",command=load);refresh_btn.pack(side="left")
    ttk.Button(row,text="Auswahl aktivieren",command=lambda:activate(names[catalog.curselection()[0]]) if catalog.curselection() else None).pack(side="left",padx=5)
    ttk.Label(win,textvariable=status).pack(anchor="w",padx=10)
    def save():
        try:
            flags();data["active"]=name.get();profiles.save(data);changed();win.destroy()
        except Exception as e:messagebox.showerror("Profil",str(e),parent=win)
    ttk.Button(win,text="Speichern & übernehmen",command=save).pack(pady=5)
    combo.bind("<<ComboboxSelected>>",refresh);refresh()
