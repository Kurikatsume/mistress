"""Setup only through explicit user interaction."""
import base64
from pathlib import Path
from tkinter import simpledialog,messagebox,filedialog
from action_engine import load,save,alias,origin,ENTITY,SWITCH,SENSOR,dpapi,digest,api,valid_program
from reliable_voice import connection_test
def configure(parent,path):
    try:
        d=load(path)
        for key in ("switches","sensors"):d.setdefault(key,{})
        selection=simpledialog.askstring("Aktionen verwalten","1 = Home Assistant verbinden\n3 = PC-Programm freigeben\n4 = PC-Freigabe entfernen\n5 = Verbindung trennen\n6 = PC-Freigaben anzeigen\nGeräte, Räume und Aliase ausschließlich in Home Assistant verwalten.\nDanach den Assist-Verbindungstest öffnen.",parent=parent)
        if selection=="1":
            url=simpledialog.askstring("Home Assistant","Serveradresse (HTTPS empfohlen):",initialvalue=d["url"],parent=parent)
            if not url:return
            http=url.strip().startswith("http://")
            if http and not messagebox.askyesno("HTTP","Token wird unverschlüsselt im lokalen Netz übertragen. Nur vertrauenswürdiges Netz. Trotzdem erlauben?",default="no",parent=parent):return
            url=origin(url,http)
            token=simpledialog.askstring("Home Assistant","Long-lived Access Token (nicht im Chat):",show="*",parent=parent)
            if not token:return
            if d["url"] and d["url"]!=url:
                if not messagebox.askyesno("Serverwechsel","Gerätefreigaben für einen anderen Server zurücksetzen?",default="no",parent=parent):return
                d.update(lights={},switches={},sensors={})
            d.update(url=url,http=http,token=base64.b64encode(dpapi(token.strip().encode())).decode())
            if api(d,"/api/").get("message")!="API running.":raise ValueError("Keine bestätigte Home-Assistant-API.")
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
            d["apps"].pop(alias(name),None)
        elif selection=="5":d.update(url="",http=False,token="")
        elif selection=="6":
            messagebox.showinfo("PC-Freigaben","Programme: "+", ".join(d["apps"]),parent=parent);return
        else:return
        save(path,d);messagebox.showinfo("Aktionen","Freigaben gespeichert.",parent=parent)
    except Exception as e:messagebox.showerror("Aktionen",str(e),parent=parent)
