#!/usr/bin/env python3
"""Stage optional Home Assistant assets. Dry-run by default, never edits HA configuration."""
import argparse, hashlib, os, shutil, tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--config',type=Path,required=True,help='Existing Home Assistant /config directory on host')
parser.add_argument('--apply',action='store_true',help='Install only missing files; do not overwrite existing files')
parser.add_argument('--remove',action='store_true',help='Remove only matching files installed by this version (dry-run unless --apply)')
args=parser.parse_args()
cfg=args.config.expanduser().resolve(strict=True)
if not (cfg/'configuration.yaml').is_file(): parser.error('No configuration.yaml found.')
web=cfg/'www'/'mistress-design-v01'
mapping={
 ROOT/'adapters/home-assistant/mistress-design-v01.yaml':cfg/'themes/mistress-design-v01.yaml',
 ROOT/'adapters/home-assistant/fonts.css':web/'fonts.css',
 **{ROOT/'assets'/n:web/n for n in ('art-wide.webp','art-portrait.webp','Inter.woff2','Inter-Italic.woff2','OFL.txt')}
}
def digest(p):return hashlib.sha256(p.read_bytes()).digest()
def assert_safe(target):
    for part in (target,*target.parents):
        if part==cfg:break
        if part.is_symlink():raise RuntimeError('Symlink rejected: '+str(part))
for src,dst in mapping.items():
    assert_safe(dst)
    if dst.exists() and (not dst.is_file() or digest(dst)!=digest(src)):
        raise SystemExit('ABBRUCH: Datei existiert und stimmt nicht überein: '+str(dst))
    print(('ENTFERNEN' if args.remove else 'ERGÄNZEN') if not dst.exists() or args.remove else 'BEREITS IDENTISCH',dst)
if not args.apply:
    print('Nur Vorschau. Keine Änderungen. Mit --apply ausführen.')
    raise SystemExit(0)
if args.remove:
    for src,dst in mapping.items():
        if dst.is_file():dst.unlink()
    if web.is_dir() and not any(web.iterdir()):web.rmdir()
    print('Dateien entfernt. Zuvor Theme abwählen und Ressourcen-Eintrag entfernen!')
    raise SystemExit(0)
created=[]
try:
    for src,dst in mapping.items():
        if dst.exists():continue
        dst.parent.mkdir(parents=True,exist_ok=True)
        # Exclusive new file, avoiding an overwrite of an existing installation.
        with dst.open('xb') as f:
            created.append(dst)
            f.write(src.read_bytes())
        dst.chmod(0o644)
        if digest(dst)!=digest(src):raise RuntimeError('Prüfsumme stimmt nicht: '+str(dst))
except BaseException:
    for dst in reversed(created):dst.unlink(missing_ok=True)
    raise
print('OK: Dateien geprüft. Keine Konfiguration verändert, kein Dienst neu gestartet.')
print('Ressource bei Bedarf als Stylesheet registrieren: /local/mistress-design-v01/fonts.css')
print('Dann frontend.reload_themes und im Profil MDL · Lavender Art/Night/Clear wählen.')
