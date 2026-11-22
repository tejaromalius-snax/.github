#!/usr/bin/env python3
"""Regenerate an organization profile registry using GitHub's About descriptions ONLY.

Usage:
    python scripts/sync_profile.py
    python scripts/sync_profile.py --snapshot scripts/public-repos-snapshot.json

The offline snapshot is a date-stamped starting point. GitHub Actions fetches live metadata.
No third-party dependencies or network access for snapshot mode.
"""
from __future__ import annotations
import argparse, html, json, os, re, textwrap
from pathlib import Path
from urllib.request import Request, urlopen

ROOT=Path(__file__).resolve().parents[1]
THEME=json.loads((ROOT/'theme.json').read_text(encoding='utf-8'))
OWNER=THEME['organization']
CAP=THEME['max_cards']
PINS=THEME['featured_names']
COLORS=THEME['colors']
PROFILE=ROOT/'profile'/'README.md'
CARDS=ROOT/'profile'/'assets'/'projects'
BEGIN='<!-- REPOSITORY_REGISTRY:START -->'
END='<!-- REPOSITORY_REGISTRY:END -->'
VALID_NAME=re.compile(r'^[A-Za-z0-9_.-]+$')

def get_repos():
    token=os.environ.get('GITHUB_TOKEN','').strip()
    hdr={'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','User-Agent':'Tejaromalius-Org-Profile-Sync'}
    if token: hdr['Authorization']='Bearer '+token
    all_repos=[]
    for page in range(1,11):
        url=f'https://api.github.com/orgs/{OWNER}/repos?type=public&per_page=100&page={page}'
        with urlopen(Request(url,headers=hdr),timeout=25) as res:
            data=json.load(res)
        if not isinstance(data,list): raise ValueError('Unexpected GitHub API payload; README unchanged')
        all_repos.extend(data)
        if len(data)<100: break
    else:
        raise ValueError('Exceeded enumeration limit; refusing partial API results')
    return all_repos

def clean(repo):
    if repo.get('owner',{}).get('login','').casefold()!=OWNER.casefold(): return None
    name=repo.get('name','')
    desc=repo.get('description')
    if not isinstance(name,str) or not VALID_NAME.fullmatch(name) or name in ('.github','.github-private'): return None
    if not isinstance(desc,str) or not desc.strip(): return None
    if repo.get('private') or repo.get('archived') or repo.get('disabled'): return None
    # The only descriptive repo text allowed on cards comes from 'description'.
    return {'name':name,'description':desc,'url':f'https://github.com/{OWNER}/{name}',
            'updated_at':str(repo.get('updated_at') or ''),'pushed_at':str(repo.get('pushed_at') or '')}

def pick(data):
    cleaned=[c for v in data if (c:=clean(v)) is not None]
    dedup={r['name'].casefold():r for r in cleaned}
    first=[dedup[n.casefold()] for n in PINS if n.casefold() in dedup]
    pinned={n.casefold() for n in PINS}
    rest=sorted((r for r in cleaned if r['name'].casefold() not in pinned),
                key=lambda r:(r['pushed_at'] or r['updated_at'],r['name'].casefold()),reverse=True)
    return (first+rest)[:CAP]

def rows(value,width,hyphens=False):
    # Wrap at SVG line boundaries only; preserve every original character as text.
    return textwrap.wrap(value.replace('\r',' ').replace('\n',' '), width=width,
                         break_long_words=True,break_on_hyphens=hyphens) or ['']

def text(x,y,value,size,color,weight=400,space=0,family='Arial,Helvetica,sans-serif'):
    return f'<text x="{x}" y="{y}" fill="{color}" font-family="{family}" font-weight="{weight}" font-size="{size}" letter-spacing="{space}">{html.escape(str(value),quote=True)}</text>'

def card(repo,i):
    name=repo['name']
    desc=repo['description']
    title_lines=rows(name,31,True)
    copy_lines=rows(desc,53)
    title_y=84
    copy_y=title_y+31*(len(title_lines)-1)+50
    end_y=copy_y+25*(len(copy_lines)-1)+33
    height=max(241,end_y+28)
    fg=COLORS['bone']; mute=COLORS['parchment']; ac=COLORS['accent']; brass=COLORS['brass'];bg=COLORS['bg']
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" width="560" height="{height}" viewBox="0 0 560 {height}" role="img" aria-label="{html.escape(name+": "+desc,quote=True)}">',
         f'<defs><linearGradient id="card" x2="1" y2="1"><stop stop-color="{bg}"/><stop offset="1" stop-color="{COLORS["surface"]}"/></linearGradient><pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse"><path d="M24 0H0V24" fill="none" stroke="{brass}" stroke-opacity=".075" stroke-width=".6"/></pattern></defs>',
         f'<rect width="560" height="{height}" rx="14" fill="url(#card)"/>',
         f'<rect width="560" height="{height}" rx="14" fill="url(#grid)"/>',
         f'<rect x="1" y="1" width="558" height="{height-2}" rx="13" fill="none" stroke="{ac}" stroke-opacity=".58"/>',
         f'<path d="M16 17V{height-17} M27 41H533" fill="none" stroke="{brass}" stroke-opacity=".6"/>',
         f'<path d="M23 42L29 35L23 28L17 35Z" fill="{COLORS["oxblood"]}" stroke="{brass}"/>',
         text(42,33,'PUBLIC / GITHUB ABOUT',11,ac,700,1.3),
         text(512,33,f'{i:02}',12,COLORS['ash'],700,1.5),]
    for k,s in enumerate(title_lines): out.append(text(39,title_y+31*k,s,25,fg,700,-.3))
    out.append(f'<path d="M39 {copy_y-28}H517" stroke="{brass}" stroke-opacity=".33"/>')
    for k,s in enumerate(copy_lines):out.append(text(39,copy_y+25*k,s,17,mute,400,.1))
    out.extend([f'<path d="M39 {end_y-12}H517" stroke="{ac}" stroke-opacity=".26"/>',
        text(39,end_y+9,'SOURCE // REPOSITORY DESCRIPTION',11,ac,600,1.1),
        f'<path d="M510 {end_y+7}h12v-12m0 12l-12 0" stroke="{brass}" stroke-width="2" fill="none"/>','</svg>'])
    filename=f'{OWNER}--{name}.svg'
    output=CARDS/filename
    output.write_text(''.join(out),encoding='utf-8')
    return output

def registry(repo_list):
    if not repo_list:
        return '<p><sub>No public repositories with nonempty GitHub descriptions are currently available.</sub></p>\n',set()
    lines=[f'<p align="right"><sub>GITHUB ABOUT → DESCRIPTION · PUBLIC METADATA · AUTO-SYNCED</sub></p>',
           '\n<table><tbody>']
    used=set()
    for i in range(0,len(repo_list),2):
        lines.append('<tr>')
        for j,repo in enumerate(repo_list[i:i+2],i+1):
            filepath=card(repo,j);used.add(filepath)
            ref='./assets/projects/'+filepath.name
            lines.append(f'<td width="50%" valign="top"><a href="{repo["url"]}"><img src="{ref}" alt="{html.escape(repo["name"]+": "+repo["description"],quote=True)}" width="100%" /></a></td>')
        if len(repo_list[i:i+2])==1:
            lines.append('<td width="50%" valign="top"><img src="./assets/registry-crest.svg" width="100%" alt="Decorative organization crest, not a repository" /></td>')
        lines.append('</tr>')
    lines.extend(['</tbody></table>',''])
    return '\n'.join(lines),used

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--snapshot',type=Path)
    args=p.parse_args()
    data=json.loads(args.snapshot.read_text(encoding='utf-8')) if args.snapshot else get_repos()
    if not isinstance(data,list): raise ValueError('Unexpected metadata shape, no files changed')
    selected=pick(data)
    CARDS.mkdir(parents=True,exist_ok=True)
    body,paths=registry(selected)
    old=PROFILE.read_text(encoding='utf-8')
    if old.count(BEGIN)!=1 or old.count(END)!=1: raise ValueError('Missing profile registry markers')
    start=old.index(BEGIN)+len(BEGIN)
    end=old.index(END)
    if start>=end: raise ValueError('Malformed registry markers')
    new=old[:start]+'\n'+body+old[end:]
    PROFILE.write_text(new,encoding='utf-8')
    for stale in CARDS.glob(f'{OWNER}--*.svg'):
        if stale not in paths: stale.unlink()
    print(f'Updated {OWNER}: {len(selected)} public repositories with GitHub descriptions')

if __name__=='__main__':main()
