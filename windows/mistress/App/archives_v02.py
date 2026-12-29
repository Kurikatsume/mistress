"""Explicit, individual downloads from the checked Kiwix release catalog."""
from pathlib import Path
import shutil, os, urllib.request, urllib.parse
CATALOG=[
("Wikipedia DE Text", "wikipedia/wikipedia_de_all_nopic_2026-12.zim",19),
("Wikipedia EN Text", "wikipedia/wikipedia_en_all_nopic_2026-06.zim",49),
("Wiktionary DE", "wiktionary/wiktionary_de_all_nopic_2026-10a.zim",1.5),
("Wiktionary EN", "wiktionary/wiktionary_en_all_nopic_2026-11.zim",14),
("Wikipedia DE Mini", "wikipedia/wikipedia_de_all_mini_2026-12.zim",5.4),
("Wikipedia EN Mini", "wikipedia/wikipedia_en_all_mini_2026-09.zim",13),
("Wikipedia DE Maxi", "wikipedia/wikipedia_de_all_maxi_2026-12.zim",47),
("Wikipedia EN Maxi", "wikipedia/wikipedia_en_all_maxi_2026-12.zim",121),
("Unix & Linux Stack Exchange", "stack_exchange/unix.stackexchange.com_en_all_2026-10.zim",1.2),
("Ask Ubuntu", "stack_exchange/askubuntu.com_en_all_2026-10.zim",2.6),
("Super User", "stack_exchange/superuser.com_en_all_2026-10.zim",3.7),
("Stack Overflow EN", "stack_exchange/stackoverflow.com_en_all_2026-07.zim",107),
("DevDocs Python", "devdocs/devdocs_en_python_2026-10.zim",4.6/1024),
("DevDocs Ansible", "devdocs/devdocs_en_ansible_2026-10.zim",27/1024),
("DevDocs Apache", "devdocs/devdocs_en_apache-http-server_2026-10.zim",1.3/1024),
("iFixit DE", "ifixit/ifixit_de_all_2026-03.zim",3.3),
("iFixit EN", "ifixit/ifixit_en_all_2026-12.zim",4.0),
("Wikibooks DE Text", "wikibooks/wikibooks_de_all_nopic_2026-10.zim",2.6),
("Wikibooks EN Text", "wikibooks/wikibooks_en_all_nopic_2026-10.zim",3.3),
("Wikipedia DE Chemie Mini", "wikipedia/wikipedia_de_chemistry_mini_2026-10.zim",15/1024),
("Biologie Stack Exchange", "stack_exchange/biology.stackexchange.com_en_all_2026-10.zim",405/1024),
("Chemie Stack Exchange", "stack_exchange/chemistry.stackexchange.com_en_all_2026-10.zim",401/1024),
("Sound Design Stack Exchange", "stack_exchange/sound.stackexchange.com_en_all_2026-10.zim",73/1024),
("Tor Stack Exchange", "stack_exchange/tor.stackexchange.com_en_all_2026-10.zim",30/1024),
("Nachhaltigkeit Stack Exchange", "stack_exchange/sustainability.stackexchange.com_en_all_2026-10.zim",26/1024)]
G=1024**3
class HTTPSOnly(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        if urllib.parse.urlsplit(newurl).scheme!="https":raise ValueError("Unsicherer Redirect")
        return super().redirect_request(req,fp,code,msg,headers,newurl)
def download(entry,folder,progress=print):
    label,path,estimate=entry
    if entry not in CATALOG:raise ValueError("Unbekanntes Archiv")
    folder=Path(folder)
    if not folder.is_dir():raise ValueError("Zielordner muss bereits existieren")
    dest=folder/Path(path).name; partial=dest.with_suffix(".zim.partial")
    if dest.exists() or partial.exists():raise ValueError("Zieldatei/Teiltransfer existiert; nichts überschrieben")
    if shutil.disk_usage(folder).free < (estimate*1.1+10)*G:raise ValueError("Nicht genug freier Platz inklusive 10 GiB Reserve")
    url="https://download.kiwix.org/zim/"+path
    opener=urllib.request.build_opener(HTTPSOnly())
    with opener.open(url,timeout=60) as response:
        if urllib.parse.urlsplit(response.geturl()).scheme!="https":raise ValueError("Kein HTTPS")
        total=int(response.headers.get("Content-Length","0"))
        if total<=0 or shutil.disk_usage(folder).free < total+10*G:raise ValueError("Größe unbekannt oder Platz unzureichend")
        with partial.open("xb") as f:
            first=response.read(4)
            if first!=b"ZIM\x04":raise ValueError("ZIM-Magic fehlt")
            f.write(first); done=len(first); last=0
            while True:
                block=response.read(1024*1024)
                if not block:break
                if done+len(block)>total or shutil.disk_usage(folder).free < 10*G+len(block):raise ValueError("Größe überschritten oder Reserve unterschritten")
                f.write(block);done+=len(block)
                if done-last>8*1024**2:progress(f"{done/G:.2f} / {total/G:.2f} GiB");last=done
            f.flush();os.fsync(f.fileno())
        if done!=total:raise ValueError("Download unvollständig; .partial bleibt erhalten")
        # Hard-link promotion refuses to replace an existing destination.
        os.link(partial,dest);partial.unlink()
    progress("Transfer vollständig: "+str(dest)+"; ZIM-Inhaltsintegrität noch mit Kiwix prüfen.")
def main():
    for i,(label,path,sz) in enumerate(CATALOG,1): print(i,label,f"ca. {sz} GiB")
    choice=int(input("Ein Archiv auswählen (Nummer): "))
    if not 1<=choice<=len(CATALOG):raise ValueError("Ungültige Nummer")
    entry=CATALOG[choice-1]
    folder=Path(input("Vorhandener Zielordner auf geeignetem Laufwerk: ").strip().strip('"'))
    if input(f"{entry[0]} jetzt aus dem Internet laden? JA: ").strip()!="JA":return
    download(entry,folder)
if __name__=="__main__":
    try:main()
    except Exception as e: print("ABBRUCH:",e);raise SystemExit(1)
