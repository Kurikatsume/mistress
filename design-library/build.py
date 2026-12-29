#!/usr/bin/env python3
"""Build a versioned, offline design library. Standard library only."""
import base64, json, re, html
from pathlib import Path
ROOT=Path(__file__).resolve().parent
t=json.loads((ROOT/'tokens.json').read_text())
p=t['palette']; modes=t['modes']; sh=t['shape']
def kebab(s): return re.sub(r'[A-Z]',lambda m:'-'+m.group().lower(),s)
def q(s): return json.dumps(str(s),ensure_ascii=False)
def write(path,s): (ROOT/path).write_text(s,encoding='utf-8')
header=f"/* Mistress Design Library {t['version']} | Generated from tokens.json */\n"
decl={**{kebab(k):v for k,v in p.items()},'font':'"Mistress Inter", '+t['typography']['fallback'],'card-radius':sh['cardRadius'],'control-radius':sh['controlRadius'],'target':sh['target']}
base=header+':root {\n'+''.join(f'  --m-{k}: {v};\n' for k,v in decl.items())+'}\n'
for key,m in modes.items():
    sel=':root, [data-mistress-mode="art"]' if key=='art' else f'[data-mistress-mode="{key}"]'
    base+=sel+' {\n'+''.join(f'  --m-mode-{k}: {m[v]};\n' for k,v in [('bg','background'),('surface','surface'),('border','border')])+'}\n'
write('tokens.css',base)
for app in ['pi-hole','jellyfin']:
    write(f'adapters/{app}/lavender-night.css',base+(ROOT/f'templates/{app}.css').read_text())
web=(ROOT/'templates/web.css').read_text()
# CSS is stored two levels below root; local assets stay in shared assets/.
write('adapters/web/mistress.css',base+web.replace('../assets/','../../assets/'))
# Use the original local art and typeface, under a new unique namespace.
resource='mistress-design-v01'
fontstack='"Mistress Inter", Inter, system-ui, sans-serif'
yaml=['# Mistress Design Library '+t['version']+'; independent optional themes.']
for key,m in modes.items():
    d={
      'primary-color':p['lavender'],'accent-color':p['lavender'],
      'light-primary-color':p['lavenderSoft'],'dark-primary-color':p['border'],
      'primary-background-color':m['background'],'secondary-background-color':p['surfaceRaised'],
      'primary-text-color':p['porcelain'],'secondary-text-color':p['mist'],'text-primary-color':p['ink'],
      'disabled-text-color':p['muted'],'divider-color':m['border'],
      'card-background-color':m['surface'],'ha-card-background':m['surface'],
      'ha-card-border-radius':sh['cardRadius'],'ha-card-border-width':'2px' if key=='clear' else '1px',
      'ha-card-border-color':m['border'],'ha-card-box-shadow':'none',
      'ha-font-family-body':fontstack,'ha-font-family-heading':fontstack,'ha-font-family-longform':fontstack,
      'ha-card-header-font-family':fontstack,'ha-font-weight-body':'400','ha-font-weight-heading':'600',
      'app-header-background-color':p['header'],'app-header-text-color':p['porcelain'],
      'sidebar-background-color':p['header'],'sidebar-text-color':p['mist'],'sidebar-icon-color':p['mist'],
      'sidebar-selected-text-color':p['lavender'],'sidebar-selected-icon-color':p['lavender'],'sidebar-selected-background-color':p['surfaceRaised'],
      'state-icon-color':p['muted'],'state-inactive-color':p['muted'],'state-active-color':p['lavender'],
      'state-light-active-color':p['lavender'],'state-light-on-color':p['lavender'],'state-switch-active-color':p['lavender'],
      'success-color':p['success'],'warning-color':p['warning'],'error-color':p['danger'],'info-color':p['info'],
      'lovelace-background':f"linear-gradient(90deg, rgba(5,4,9,.78), rgba(5,4,9,.25)), var(--mistress-design-art, url('/local/{resource}/art-wide.webp')) center / cover no-repeat {m['background']}" if m['art'] else m['background']
    }
    # Distinct names preserve the installed Lavender Art / Night theme.
    yaml.extend([q('MDL · '+m['label'])+':','  modes:','    dark:']+[f'      {k}: {q(v)}' for k,v in d.items()])
write('adapters/home-assistant/mistress-design-v01.yaml','\n'.join(yaml)+'\n')
fontcss=header+'''@font-face { font-family: "Mistress Inter"; src: url("./Inter.woff2") format("woff2"); font-weight: 100 900; font-style: normal; font-display: swap; }
@font-face { font-family: "Mistress Inter"; src: url("./Inter-Italic.woff2") format("woff2"); font-weight: 100 900; font-style: italic; font-display: swap; }
:root { --mistress-design-art: url("./art-wide.webp"); }
@media (orientation: portrait) { :root { --mistress-design-art: url("./art-portrait.webp"); } }
'''
write('adapters/home-assistant/fonts.css',fontcss)
def b64(name):return base64.b64encode((ROOT/'assets'/name).read_bytes()).decode('ascii')
# Optional fully local Pi-hole art style. No URL to an external server.
pi_art=(ROOT/'adapters/pi-hole/lavender-night.css').read_text()+f'''
/* Optional artwork; translucent cards. */
html body .content-wrapper {{
  background: linear-gradient(90deg, rgba(5,4,9,.60), rgba(5,4,9,.28)), url("data:image/webp;base64,{b64('art-wide.webp')}") center top / cover no-repeat fixed var(--m-obsidian) !important;
}}
@media (orientation: portrait) {{
 html body .content-wrapper {{
  background-image: linear-gradient(90deg, rgba(5,4,9,.60), rgba(5,4,9,.28)), url("data:image/webp;base64,{b64('art-portrait.webp')}") !important;
 }}
}}
'''
pi_art += '\n.content-wrapper .box, .content-wrapper .small-box { background-color: rgba(22,16,32,.88) !important; }\n'
pi_art += '\nhtml body .content-wrapper { background-color: transparent !important; }\n'
write('adapters/pi-hole/lavender-art.css',pi_art)
# Match the Design Agent's fallback with opaque cards and a separate art banner.
banner=(ROOT/'agent/patch.css').read_text(encoding='utf-8')
for slot,asset in [('__WIDE__','art-wide.webp'),('__HIGH__','art-portrait.webp')]:
    banner=banner.replace(slot, f'url("data:image/webp;base64,{b64(asset)}")')
write('adapters/pi-hole/lavender-art-bildband.css',
      (ROOT/'adapters/pi-hole/lavender-night.css').read_text()+'\n'+banner)
write('adapters/pi-hole/lavender-clear.css', (ROOT/'adapters/pi-hole/lavender-night.css').read_text() + '\n:root { --m-obsidian: #000000 !important; --m-surface: #111111 !important; --m-header: #111111 !important; --m-border: #b5abc6 !important; --m-muted: #d8d0e5 !important; }\n')
preview=(ROOT/'templates/preview.html').read_text()
for old,new in {'/*__TOKENS__*/':base,'__FONT__':b64('Inter.woff2'),'__ART__':b64('art-wide.webp'),'__PORTRAIT__':b64('art-portrait.webp'),'__FONT_LICENSE__':html.escape((ROOT/'assets/OFL.txt').read_text())}.items():preview=preview.replace(old,new)
write('Vorschau.html',preview)
print('Build OK:', t['version'])
