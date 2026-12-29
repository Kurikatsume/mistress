"""Setup only through explicit user interaction."""
import base64
from pathlib import Path
from tkinter import simpledialog,messagebox,filedialog
from action_engine import load,save,alias,origin,ENTITY,dpapi,digest,api,valid_program
def configure(parent,path):
    try:
        d=load(path)
        selection=simpledialog.askstring("Aktionen verwalten","1 = Home Assistant verbinden\n2 = Licht freigeben\n3 = Programm freigeben\n4 = Freigabe entfernen\n5 = Verbindung löschen\n6 = Freigaben anzeigen",parent=parent)
        if selection=="1":
            url=simpledialog.askstring("Home Assistant","Serveradresse (HTTPS empfohlen):",initialvalue=d["url"],parent=parent)
            if not url:return
            http=url.strip().startswith("http://")
            if http and not messagebox.askyesno("HTTP","Token wird unverschlüsselt im lokalen Netz übertragen. Nur vertrauenswürdiges Netz. Trotzdem erlauben?",default="no",parent=parent):return
            url=origin(url,http)
            token=simpledialog.askstring("Home Assistant","Long-lived Access Token (nicht im Chat):",show="*",parent=parent)
            if not token:return
            d.update(url=url,http=http,token=base64.b64encode(dpapi(token.strip().encode())).decode(),lights={})
            api(d,"/api/")
        elif selection=="2":
            name=simpledialog.askstring("Licht","Eindeutiger Alias, z. B. Fernsehlicht:",parent=parent)
            if not name:return
            entity=simpledialog.askstring("Licht","Exakte Entitäts-ID light.…:",parent=parent)
            if not entity or not ENTITY.fullmatch(entity):raise ValueError("Nur light.*")
            state=api(d,"/api/states/"+entity)
            if state.get("entity_id")!=entity:raise ValueError("Entität nicht bestätigt.")
            d["lights"][alias(name)]=entity
        elif selection=="3":
            name=simpledialog.askstring("Programm","Eindeutiger Alias:",parent=parent)
            if not name:return
            p=filedialog.askopenfilename(parent=parent,filetypes=[("Windows-Programm","*.exe")])
            if not p:return
            if not valid_program(Path(p)):raise ValueError("Nur freigegebene normale EXE-Dateien, keine Shells.")
            if not messagebox.askyesno("Freigabe",f"Programm ohne Argumente starten dürfen?\n{p}",default="no",parent=parent):return
            d["apps"][alias(name)]={"path":str(Path(p).resolve()),"sha256":digest(p)}
        elif selection=="4":
            name=simpledialog.askstring("Freigabe entfernen","Alias:",parent=parent)
            if not name:return
            d["lights"].pop(alias(name),None);d["apps"].pop(alias(name),None)
        elif selection=="5":d.update(url="",http=False,token="",lights={})
        elif selection=="6":
            messagebox.showinfo("Freigaben","Lichter: "+", ".join(d["lights"])+"\nProgramme: "+", ".join(d["apps"]),parent=parent);return
        else:return
        save(path,d);messagebox.showinfo("Aktionen","Freigaben gespeichert.",parent=parent)
    except Exception as e:messagebox.showerror("Aktionen",str(e),parent=parent)
