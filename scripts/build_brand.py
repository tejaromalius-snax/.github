#!/usr/bin/env python3
"""Rebuild all editable command-deck brand SVGs using theme.json tokens.
No third-party dependencies. Repo metadata remains under sync_profile.py only.
"""
from pathlib import Path
import json,html,math
ROOT=Path(__file__).resolve().parents[1]
META=json.loads((ROOT/'theme.json').read_text(encoding='utf-8'))
T=META['colors']
def x(s): return html.escape(str(s),quote=True)

def svg_start(w,h,title):
 return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{x(title)}">'

def tx(xpos,ypos,value,size=15,col=None,weight=400,family='ui-monospace,Consolas,monospace',spacing=0,anchor='start'):
 return f'<text x="{xpos}" y="{ypos}" font-family="{x(family)}" font-size="{size}" font-weight="{weight}" letter-spacing="{spacing}" fill="{col or T["bone"]}" text-anchor="{anchor}">{x(value)}</text>'

def defs(accent):
 return f'''<defs>
 <linearGradient id="shade" x2="1" y2="1"><stop stop-color="{T['bg']}"/><stop offset=".55" stop-color="{T['bg2']}"/><stop offset="1" stop-color="{T['surface']}"/></linearGradient>
 <linearGradient id="metal" x2="1" y2="1"><stop stop-color="{T['bronze']}"/><stop offset=".38" stop-color="{T['brass']}"/><stop offset=".63" stop-color="{T['copper']}"/><stop offset="1" stop-color="{T['bronze']}"/></linearGradient>
 <linearGradient id="glint" x2="0" y2="1"><stop stop-color="{T['bone']}" stop-opacity=".18"/><stop offset="1" stop-color="{accent}" stop-opacity=".03"/></linearGradient>
 <radialGradient id="aura"><stop stop-color="{accent}" stop-opacity=".22"/><stop offset=".5" stop-color="{T['oxblood']}" stop-opacity=".11"/><stop offset="1" stop-color="{T['bg']}" stop-opacity="0"/></radialGradient>
 <pattern id="lattice" width="30" height="30" patternUnits="userSpaceOnUse"><path d="M30 0H0V30" stroke="{T['brass']}" stroke-opacity=".074" stroke-width=".8" fill="none"/></pattern>
 <pattern id="engrave" width="18" height="18" patternUnits="userSpaceOnUse"><path d="M0 18L18 0" stroke="{T['copper']}" stroke-opacity=".08" stroke-width=".65"/></pattern>
 </defs>'''

def arc(cx,cy,r,st,sw=1,op=.5,dash=''):
 return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{st}" stroke-width="{sw}" stroke-opacity="{op}" {("stroke-dasharray="+chr(34)+dash+chr(34)) if dash else ""}/>'

def medallion(kind,cx,cy,a):
 """Compact distinct heraldic instrument, no arbitrary repository claims."""
 b=[]
 b+=[f'<circle cx="{cx}" cy="{cy}" r="168" fill="url(#aura)"/>',
     arc(cx,cy,146,T['brass'],2,.86),arc(cx,cy,140,a,.8,.55,'4 8'),
     arc(cx,cy,126,T['bronze'],9,.17),arc(cx,cy,118,T['brass'],1,.50),
     arc(cx,cy,101,a,1.3,.62,'14 5 1 5'),arc(cx,cy,88,T['brass'],1,.48)]
 import math
 for n in range(24):
  q=2*math.pi*n/24
  u,v=math.cos(q),math.sin(q)
  R0=148 if n%3 else 151
  R1=155 if n%3 else 164
  b.append(f'<path d="M{cx+u*R0:.1f} {cy+v*R0:.1f}L{cx+u*R1:.1f} {cy+v*R1:.1f}" stroke="{T["brass"]}" stroke-opacity=".6" stroke-width="1.3"/>')
 # 8-pointed compass rose
 b.append(f'<path d="M{cx} {cy-88}L{cx+14} {cy-16}L{cx+72} {cy}L{cx+14} {cy+16}L{cx} {cy+88}L{cx-14} {cy+16}L{cx-72} {cy}L{cx-14} {cy-16}Z" fill="none" stroke="{T["bronze"]}" stroke-width="1.8" opacity=".66"/>')
 b.append(f'<path d="M{cx} {cy-91}L{cx+8} {cy-7}L{cx+91} {cy}L{cx+8} {cy+7}L{cx} {cy+91}L{cx-8} {cy+7}L{cx-91} {cy}L{cx-8} {cy-7}Z" fill="none" stroke="{a}" stroke-opacity=".35"/>')
 if kind=='tejaromalius-snax':
  # tiny forged spark / tool. Stylized exclamation-shaped spark cluster.
  b += [f'<path d="M{cx-14} {cy-59}L{cx+11} {cy-15}L{cx+50} {cy-17}L{cx+15} {cy+16}L{cx+21} {cy+57}L{cx-18} {cy+17}L{cx-52} {cy+24}L{cx-18} {cy-8}Z" fill="{T["oxblood"]}" stroke="{T["brass"]}" stroke-width="3.6" stroke-linejoin="round"/>',
        f'<path d="M{cx-7} {cy-42}L{cx+3} {cy-4}L{cx+25} {cy-6}L{cx+1} {cy+12}L{cx+8} {cy+37}" fill="none" stroke="{a}" stroke-width="2.4"/>',
        f'<circle cx="{cx}" cy="{cy}" r="4" fill="{T["bone"]}"/>']
 elif kind=='tejaromalius-labs':
  # Astrolabe/calipers: circles, diamonds, microscope-like marks
  b += [arc(cx,cy,49,T['brass'],2.4,.9),arc(cx,cy,33,a,1.5,.7,'2 4'),
        f'<path d="M{cx-49} {cy}L{cx+49} {cy}M{cx} {cy-49}L{cx} {cy+49}" stroke="{T["brass"]}" stroke-width="1.3" opacity=".7"/>',
        f'<path d="M{cx} {cy-32}L{cx+32} {cy}L{cx} {cy+32}L{cx-32} {cy}Z" fill="{T["oxblood"]}" stroke="{T["brass"]}" stroke-width="2.6"/>',
        f'<circle cx="{cx}" cy="{cy}" r="10" fill="{T["brass"]}"/><circle cx="{cx}" cy="{cy}" r="5" fill="{T["bg"]}"/>']
 else:
  # Balance and interlocking rings: alliance + justice
  b += [arc(cx-21,cy+8,40,T['brass'],4,.85),arc(cx+21,cy+8,40,a,4,.9),
        f'<path d="M{cx} {cy-65}V{cy+62}M{cx-55} {cy-27}H{cx+55}" stroke="{T["brass"]}" stroke-width="3.2" stroke-linecap="round"/>',
        f'<path d="M{cx-42} {cy-27}L{cx-56} {cy+19}L{cx-27} {cy+19}Z M{cx+42} {cy-27}L{cx+27} {cy+19}L{cx+56} {cy+19}Z" stroke="{a}" stroke-width="2" fill="none"/>',
        f'<path d="M{cx-62} {cy+19}Q{cx-42} {cy+39} {cx-20} {cy+19}M{cx+20} {cy+19}Q{cx+42} {cy+39} {cx+62} {cy+19}" fill="none" stroke="{T["brass"]}" stroke-width="2"/>',
        f'<path d="M{cx-28} {cy+64}H{cx+28}" stroke="{T["brass"]}" stroke-width="4" stroke-linecap="round"/>']
 b += [f'<path d="M{cx} {cy-113}l8 12-8 12-8-12Z" fill="{T["oxblood"]}" stroke="{T["brass"]}" stroke-width="1.8"/>',
       f'<path d="M{cx} {cy+113}l8-12-8-12-8 12Z" fill="{T["oxblood"]}" stroke="{T["brass"]}" stroke-width="1.8"/>']
 return ''.join(b)

def header_svg(org,c):
 a=c['accent']; name=c['name']; w,h=1200,432
 out=[svg_start(w,h,f'Tejaromalius {name} command deck: {c["tagline"]}'),defs(a)]
 out+=[f'<rect width="1200" height="432" rx="13" fill="url(#shade)"/>',
       f'<rect width="1200" height="432" rx="13" fill="url(#lattice)"/>',
       f'<rect x="1.5" y="1.5" width="1197" height="429" rx="12" stroke="{T["bronze"]}" stroke-opacity=".54" fill="none"/>',
       f'<rect x="12" y="12" width="1176" height="408" rx="8" stroke="{T["brass"]}" stroke-opacity=".25" fill="none"/>',
       f'<path d="M25 70V25H70 M1130 25H1175V70 M25 362V406H70 M1130 406H1175V362" stroke="{a}" fill="none" stroke-width="2.4" opacity=".78"/>',
       f'<path d="M44 88H695 M44 330H694 M44 368H695" stroke="{T["brass"]}" stroke-opacity=".27"/>',
       f'<rect x="45" y="39" width="11" height="11" fill="{T["oxblood"]}" stroke="{T["brass"]}" transform="rotate(45 50 44)"/>',
       tx(72,49,c['kicker'],14,a,700,spacing=1.5),
       tx(679,49,'GITHUB / PUBLIC PROFILE',12,T['ash'],500,spacing=1,anchor='end'),
       tx(46,133,f'[ {c["deck"]} / {c["domain"]} ]',14,T['brass'],600,spacing=1.5),
       tx(43,225,name,84 if len(name)<9 else 68,T['bone'],800,'Georgia,Times New Roman,serif',-2.2),
       tx(47,266,c['tagline'],17,a,700,spacing=2),
       tx(47,304,c['voice'],12,T['parchment'],500,spacing=1.2),
       tx(47,352,'SOURCE / GITHUB DESCRIPTION FIELD',12,T['ash'],500,spacing=1.2),
       tx(47,397,'EST. IN CURIOSITY',11,T['ash'],500,spacing=1.4),
       tx(663,397,'NO FICTIONAL REPO CLAIMS',11,T['ash'],500,spacing=1.2,anchor='end'),
       f'<path d="M720 17V414" stroke="{T["bronze"]}" stroke-opacity=".28"/>',
       medallion(org,950,211,a),
       tx(950,407,'T / '+c['deck']+'   •   '+c['name'],11,T['parchment'],600,spacing=1.5,anchor='middle')]
 out.append('</svg>')
 return ''.join(out)

def divider_svg(c):
 a=c['accent']
 b=[svg_start(1200,55,f'{c["name"]} signal divider'),defs(a),
    f'<rect width="1200" height="55" rx="9" fill="{T["bg2"]}"/>',
    f'<path d="M15 28H504L531 7H669L696 28H1185" stroke="{T["brass"]}" stroke-opacity=".48" fill="none"/>',
    f'<path d="M15 32H478M722 32H1185" stroke="{a}" stroke-opacity=".37" fill="none"/>',
    f'<path d="M600 4L626 28L600 51L574 28Z" fill="{T["oxblood"]}" stroke="{T["brass"]}" stroke-width="1.7"/>',
    f'<path d="M600 12L616 28L600 44L584 28Z" fill="none" stroke="{a}"/>',
    tx(29,19,'CHANNEL / '+c['deck'],11,T['ash'],700,spacing=1.3),
    tx(1169,19,'TEJAROMALIUS / '+c['name'],11,T['ash'],700,spacing=1.2,anchor='end'),'</svg>']
 return ''.join(b)

def trinity_svg(c):
 a=c['accent']; w,h=1200,175
 b=[svg_start(w,h,f'{c["name"]} three principle diagram'),defs(a),
    f'<rect width="1200" height="175" rx="12" fill="url(#shade)"/>',
    f'<rect width="1200" height="175" rx="12" fill="url(#engrave)"/>',
    f'<rect x="1" y="1" width="1198" height="173" rx="12" stroke="{T["bronze"]}" stroke-opacity=".55" fill="none"/>',
    tx(28,29,'// DIVISION SIGNAL / '+c['name'],12,a,700,spacing=1.4),
    tx(1171,29,'BRAND AXES / NOT REPOSITORY METADATA',10,T['ash'],500,spacing=1.0,anchor='end'),
    f'<path d="M35 111H1165" stroke="{T["brass"]}" stroke-opacity=".2"/>']
 for i,s in enumerate(c['trinity']):
  left=32+390*i; cx=left+30
  b+=[f'<path d="M{cx} 76l12 14-12 14-12-14Z" stroke="{T["brass"]}" fill="{T["oxblood"]}" stroke-width="1.7"/>',
      f'<circle cx="{cx}" cy="90" r="24" fill="none" stroke="{a}" stroke-opacity=".35"/>',
      tx(left+80,99,s,25,T['bone'],700,'Georgia,Times New Roman,serif',.6),
      tx(left+80,127,'0'+str(i+1)+'  /  SIGNAL',11,T['ash'],500,spacing=1)]
 if c['name']=='LABS':
  b.append(f'<path d="M383 89H414M773 89H804" stroke="{T["brass"]}" stroke-opacity=".5" stroke-dasharray="3 6"/>')
 elif c['name']=='SNAX':
  b.append(f'<path d="M383 89L405 78L423 91M774 89L791 102L810 89" stroke="{a}" stroke-opacity=".55" fill="none"/>')
 else:
  b.append(f'<path d="M383 89C398 72 411 105 423 89M774 89C787 72 801 105 810 89" stroke="{a}" stroke-opacity=".7" fill="none"/>')
 b.append('</svg>')
 return ''.join(b)

def footer_svg(c):
 a=c['accent']
 b=[svg_start(1200,100,f'{c["name"]} end transmission'),defs(a),
    f'<rect width="1200" height="100" rx="10" fill="{T["bg2"]}"/>',
    f'<rect x="1" y="1" width="1198" height="98" rx="10" stroke="{T["bronze"]}" stroke-opacity=".6" fill="none"/>',
    f'<path d="M18 36H422L460 16H738L776 36H1182" stroke="{T["brass"]}" stroke-opacity=".45" fill="none"/>',
    tx(35,76,'TRANSMISSION / COMPLETE',13,a,700,spacing=1.3),
    tx(1170,76,'TEJAROMALIUS  /  '+c['name']+'  /  END OF FILE',13,T['parchment'],500,spacing=1,anchor='end'),'</svg>']
 return ''.join(b)

def crest_svg(org,c):
    a=c['accent'];w,h=560,270
    out=[svg_start(w,h,f'{c["name"]} decorative alliance crest, not a repository'),defs(a),
        f'<rect width="560" height="270" rx="14" fill="url(#shade)"/>',
        f'<rect x="1" y="1" width="558" height="268" rx="13" fill="none" stroke="{a}" stroke-opacity=".38"/>',
        f'<path d="M24 50H536M24 228H536" stroke="{T["brass"]}" stroke-opacity=".27"/>',
        tx(26,33,'// '+c['name']+' / CREST',11,a,700,spacing=1.3),
        tx(530,33,'EDITORIAL / NON-REPOSITORY',10,T['ash'],500,spacing=.8,anchor='end'),
        f'<g transform="translate(280 133) scale(.45) translate(-950 -211)">',medallion(org,950,211,a),'</g>',
        tx(280,252,c['domain'],11,T['parchment'],600,spacing=1.2,anchor='middle'),'</svg>']
    return ''.join(out)

if __name__=='__main__':
    org=META['organization']; c=META['brand']
    output=ROOT/'profile'/'assets'
    for name,body in [('command-header.svg',header_svg(org,c)),
                       ('signal-divider.svg',divider_svg(c)),
                       ('signal-axes.svg',trinity_svg(c)),
                       ('command-footer.svg',footer_svg(c)),
                       ('registry-crest.svg',crest_svg(org,c))]:
        (output/name).write_text(body,encoding='utf-8')
    print('Rebuilt themed brand SVGs for',org)
