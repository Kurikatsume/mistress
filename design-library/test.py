#!/usr/bin/env python3
"""Offline verification; uses installed PyYAML and Playwright for optional UI tests."""
from pathlib import Path
import tempfile, hashlib, subprocess, json, re, sys, shutil, os
import yaml

ROOT=Path(__file__).resolve().parent
def check(cmd,**kwargs):return subprocess.run(cmd,check=True,**kwargs)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
t=json.loads((ROOT/'tokens.json').read_text())
p=t['palette']
def luminance(h):
    x=[int(h[i:i+2],16)/255 for i in [1,3,5]]
    y=[v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in x]
    return sum(a*b for a,b in zip(y,[.2126,.7152,.0722]))
def ratio(a,b):
    hi,lo=sorted([luminance(a),luminance(b)],reverse=True)
    return (hi+.05)/(lo+.05)
for fg in ['porcelain','mist','lavender','success','warning','danger','info']:
    for bg in ['obsidian','surface','surfaceRaised']:
        assert ratio(p[fg],p[bg])>=4.5,(fg,bg)
print('Contrast: 21 combinations >= 4.5:1')
y=yaml.safe_load((ROOT/'adapters/home-assistant/mistress-design-v01.yaml').read_text())
assert len(y)==3 and all(k.startswith('MDL') for k in y)
assert all(d['modes']['dark']['state-light-active-color']==p['lavender'] for d in y.values())
print('HA: 3 distinct YAML themes valid')
files=[ROOT/'tokens.css',ROOT/'Vorschau.html',*ROOT.glob('adapters/*/*.css'),*ROOT.glob('adapters/*/*.yaml')]
before={x:digest(x) for x in files}
check([sys.executable,str(ROOT/'build.py')])
assert all(digest(x)==sha for x,sha in before.items())
print('Build deterministic')
for name in ['pi-hole','jellyfin']:
    css=(ROOT/f'adapters/{name}/lavender-night.css').read_text()
    assert not re.search(r'@import|url\s*\(',css,re.I)
art=(ROOT/'adapters/pi-hole/lavender-art.css').read_text()
assert all(u.startswith('data:image/webp;base64,') for u in re.findall(r'url\("([^"]+)"\)',art))
assert not re.search(r'@import|https?://',art)
print('Service CSS: no external asset references; optional Pi-hole artwork embedded')
for url in re.findall(r'url\("([^"]+)"\)',(ROOT/'adapters/web/mistress.css').read_text()):
    assert (ROOT/'adapters/web'/url).is_file(),url
print('Web CSS: all relative asset paths resolve')
with tempfile.TemporaryDirectory() as d:
    cfg=Path(d)/'config';cfg.mkdir()
    original=cfg/'configuration.yaml';original.write_text('frontend:\n  themes: !include_dir_merge_named themes\n')
    installed=cfg/'themes/mistress-design-v01.yaml'
    base=[sys.executable,str(ROOT/'install-ha.py'),'--config',str(cfg)]
    check(base,stdout=subprocess.DEVNULL);assert not installed.exists()
    check(base+['--apply'],stdout=subprocess.DEVNULL);assert installed.is_file()
    check(base+['--apply'],stdout=subprocess.DEVNULL)
    original_hash=digest(original)
    installed.write_text('external change')
    assert subprocess.run(base+['--apply'],capture_output=True).returncode!=0
    assert installed.read_text()=='external change'
    assert subprocess.run(base+['--remove','--apply'],capture_output=True).returncode!=0
    shutil.copyfile(ROOT/'adapters/home-assistant/mistress-design-v01.yaml',installed)
    check(base+['--remove','--apply'],stdout=subprocess.DEVNULL)
    assert not installed.exists() and digest(original)==original_hash
print('Installer: dry-run, install, idempotency, conflict protection and removal tested')
# The optional real-browser checks require a functional Chromium binary.
# Node can still test the actual preview script against a tiny DOM double.
from lxml import html
page_source=(ROOT/'Vorschau.html').read_text()
doc=html.fromstring(page_source)
assert len(doc.xpath('//script'))==1
script=doc.xpath('//script')[0].text
assert not doc.xpath('//script[@src]|//link[@href]|//img[starts-with(@src,"http")]')
assert "default-src 'none'" in page_source
mock=r"""
const assert=require('node:assert/strict');
class Element {
  constructor(){this.children=[];this.attrs={};this.events={};this.textContent='';this.innerHTML='';}
  append(el){this.children.push(el)}
  setAttribute(a,v){this.attrs[a]=v}
  addEventListener(a,fn){this.events[a]=fn}
}
const nodes=Object.fromEntries(['nav','theme','appName','subtitle','stage','metrics','split'].map(k=>['#'+k,new Element()]));
const document={documentElement:{dataset:{}},createElement:()=>new Element(),
 querySelector:s=>nodes[s],querySelectorAll:s=>nodes['#nav'].children};
"""
verify=r"""
assert.equal(nodes['#nav'].children.length, 5);
for(let i=0;i<5;i++){
 nodes['#nav'].children[i].events.click();
 assert.equal(nodes['#nav'].children[i].attrs['aria-pressed'],'true');
 assert(nodes['#metrics'].innerHTML.includes('article'));
 assert(nodes['#split'].innerHTML.includes('article'));
 assert(nodes['#appName'].textContent.length>0);
}
for(const theme of ['night','clear','art']){
 nodes['#theme'].events.change({target:{value:theme}});
 assert.equal(document.documentElement.dataset.mistressMode,theme);
}
console.log('Preview: 5 application switches and 3 theme switches tested in DOM double.');
"""
check(['node','-'],input=mock+'\n'+script+'\n'+verify,text=True)
if not os.environ.get('CHROMIUM_BIN'):
    print('Browser rendering test not run: set CHROMIUM_BIN to a working Chromium executable.')
    raise SystemExit(0)
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.environ['CHROMIUM_BIN'],args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':1366,'height':1000})
    requests=[];errors=[]
    page.on('request',lambda r:requests.append(r.url) if r.url.startswith(('http:','https:')) else None)
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto((ROOT/'Vorschau.html').as_uri())
    page.evaluate('document.fonts.ready')
    page.screenshot(path='/tmp/mdl-desktop.png',full_page=True)
    for width in [1366,800,390]:
        page.set_viewport_size({'width':width,'height':900})
        for theme in ['art','night','clear']:
            page.select_option('#theme',theme)
            assert page.locator('html').get_attribute('data-mistress-mode')==theme
            for i,app in enumerate(['Home Assistant','Pi-hole','Jellyfin','Aktenschrank','GitHub / Web']):
                page.locator('.tab').nth(i).click()
                assert page.locator('#appName').inner_text()==app
                assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth+1'),(width,theme,app)
    page.select_option('#theme','art');page.locator('.tab').nth(1).click()
    page.screenshot(path='/tmp/mdl-mobile.png',full_page=True)
    assert not requests,requests
    assert not errors,errors
    browser.close()
print('Preview: 45 app/theme/viewport states, no horizontal overflow, no HTTP(S) requests, no JS errors.')
