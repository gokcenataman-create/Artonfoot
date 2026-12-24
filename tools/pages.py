#!/usr/bin/env python3
"""Rebuilds the plain pages that search engines read, from shows.json.
Run after every change to shows.json:  python3 tools/pages.py
Writes exhibitions/, sitemap.xml, robots.txt and the area links in index.html."""
import json,html,os,re,shutil,datetime
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));os.chdir(R)
B='https://artonfoot.com/';E=lambda s:html.escape(s or '',quote=True)
CHK=json.load(open('checked.json'))['checked'];today=max(CHK,datetime.date.today().isoformat())
AREAS=[('mayfair','mayfair','Mayfair and St James’s'),('fitzrovia','fitzrovia-soho','Fitzrovia and Soho'),('bloomsbury','bloomsbury-holborn','Bloomsbury and Holborn'),('clerkenwell','clerkenwell-old-street','Clerkenwell and Old Street'),('shoreditch','shoreditch-whitechapel','Shoreditch and Whitechapel'),('east','bethnal-green-hackney','Bethnal Green and Hackney'),('marylebone','marylebone-hyde-park','Marylebone and Hyde Park'),('west','trafalgar-square-westminster','Trafalgar Square and Westminster'),('southbank','south-bank-bermondsey','South Bank and Bermondsey'),('south','south-london','Vauxhall, Peckham and South London'),('kensington','kensington','Kensington'),('north','camden-hampstead','Camden and Hampstead'),('southwest','kingston-richmond-ealing','Kingston, Richmond and Ealing')]
S=[s for s in json.load(open('shows.json')) if not s.get('ev') and not s.get('none') and (s.get('e') or '9')>=today]
def D(d):
    x=datetime.date.fromisoformat(d);return f'{x.day} {x:%B %Y}'
N=['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday']
def clock(x):
    h,_,m=x.partition(':');h=int(h);return f'{(h-1)%12+1}{"."+m if m and m!="00" else ""}{"am" if h<12 else "pm"}'
def hours(h):
    out=[]
    for part in filter(None,(h or '').split(';')):
        m=re.fullmatch(r'(\d)(?:-(\d))?:(\d+(?::\d\d)?)-(\d+(?::\d\d)?)',part)
        if not m:return ''
        a,b,x,y=m.groups();out.append(('Every day' if a+(b or '')=='06' else N[int(a)]+((' and ' if int(b)-int(a)==1 else ' to ')+N[int(b)%7] if b else ''))+', '+clock(x)+' to '+clock(y))
    return '; '.join(out)
def when(s):
    a,b=s.get('s'),s.get('e')
    if a and a>today:return 'Opens '+D(a)+(', until '+D(b) if b else '')
    return ('On now, until '+D(b)) if b else 'On now'
def item(s):
    h=hours(s.get('h'));re_=s.get('re')
    return f'<li><h3>{E(s["t"])}</h3><p><b>{E(s["g"])}</b>, {E(", ".join(filter(None,[s.get("ad"),s.get("pc")])))}</p><p>{when(s)}</p>'+(f'<p>Usual hours: {h}</p>' if h else '')+(f'<p>Closed for the holidays until {D(re_)}</p>' if re_ and re_>today else '')+f'<p><a href="{E(s["web"])}">{E(s["g"].split(",")[0])} website</a></p></li>'
def ld(name,url,L):
    ev=[{"@type":"ListItem","position":i+1,"item":{"@type":"ExhibitionEvent","name":s['t'],"startDate":s['s'],"endDate":s['e'],"url":s['web'],"location":{"@type":"Place","name":s['g'],"address":{"@type":"PostalAddress","streetAddress":s.get('ad') or '',"addressLocality":"London","postalCode":s.get('pc') or '',"addressCountry":"GB"}}}} for i,s in enumerate([s for s in L if s.get('s') and s.get('e')])]
    return json.dumps({"@context":"https://schema.org","@type":"CollectionPage","name":name,"url":url,"inLanguage":"en-GB","isPartOf":{"@type":"WebSite","name":"Art on Foot","url":B},"mainEntity":{"@type":"ItemList","itemListElement":ev}},ensure_ascii=False).replace('<','\\u003c')
CSS='body{margin:0;font:17px/1.5 "Hanken Grotesk",system-ui,sans-serif;color:#000;background:#fff}main,header,footer{max-width:720px;margin:auto;padding:18px 18px}header a{color:#000;text-decoration:none;font-size:30px}h1{font-weight:400;font-size:32px;line-height:1.2;margin:14px 0}h2{font-weight:500;font-size:20px;margin:32px 0 0}h3{font-weight:500;font-size:18px;margin:0}ul.shows{list-style:none;padding:0}ul.shows li{border-top:1px solid #ccc;padding:16px 0}ul.shows p{margin:2px 0}a{color:#1a3fe0}.go{display:inline-block;background:#000;color:#fff;padding:12px 18px;border-radius:8px;text-decoration:none}.areas a{display:inline-block;margin:0 14px 8px 0;padding:4px 0}footer{color:#555;font-size:15px}'
def page(path,title,desc,h1,intro,body,L,button):
    url=B+path;up='../'*path.count('/')
    t=f'''<!DOCTYPE html>
<html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{url}"><meta property="og:type" content="website"><meta property="og:site_name" content="Art on Foot"><meta property="og:url" content="{url}"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:image" content="{B}share.png"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{up}icon.svg"><link rel="apple-touch-icon" href="{up}icon-180.png"><link rel="stylesheet" href="{up}lib/font.css"><style>{CSS}</style>
<script type="application/ld+json">{ld(h1,url,L)}</script></head>
<body><header><a href="{up}">Art on Foot</a></header><main><h1>{E(h1)}</h1><p>{intro}</p><p>{button}</p>{body}
<h2>Exhibitions in other areas</h2><nav class="areas">{links(up)}</nav></main>
<footer><p>Listings checked {D(CHK)}. Dates come from the venues’ own websites, but plans change. Check before you travel.</p><p>Made by <a href="https://gokcenataman.net">Gökçen Ataman Tanyer</a>.</p></footer></body></html>
'''
    os.makedirs(path,exist_ok=True);open(path+'index.html','w').write(t)
P=[(k,sl,n,sorted([s for s in S if s['hood']==k],key=lambda s:(bool(s.get('s') and s['s']>today),s['g'],s.get('e') or ''))) for k,sl,n in AREAS]
P=[p for p in P if len(p[3])>=2]
links=lambda up:' '.join(f'<a href="{up}exhibitions/{sl}/">{E(n)}</a>' for k,sl,n,L in P)+f' <a href="{up}exhibitions/">All London</a>'
shutil.rmtree('exhibitions',ignore_errors=True)
join=lambda a:a[0] if len(a)==1 else ', '.join(a[:-1])+' and '+a[-1]
for k,sl,n,L in P:
    G=list(dict.fromkeys(s['g'].split(',')[0] for s in L));few=join(G[:3])
    page(f'exhibitions/{sl}/',f'Exhibitions in {n}, London | Art on Foot',f'What’s on in {n}: {len(L)} current and upcoming exhibitions, including {few}. See dates and opening hours, and plan a free walking route.',f'Exhibitions in {n}',f'{len(L)} current and upcoming exhibitions at {E(join(G))}. Choose the ones you like and get a walking route between them.','<ul class="shows">'+''.join(map(item,L))+'</ul>',L,f'<a class="go" href="../../#area={k}">Plan a walk here</a>')
page('exhibitions/','Exhibitions in London now, by area | Art on Foot',f'{len(S)} current and upcoming exhibitions in London, listed by area, with dates and opening hours. Plan a free walking route between them.','Exhibitions in London, by area',f'{len(S)} current and upcoming exhibitions, checked on the venues’ own websites.',''.join(f'<h2><a href="{sl}/">{E(n)}</a></h2><ul>'+''.join(f'<li>{E(s["t"])}, {E(s["g"])}. {when(s)}</li>' for s in L)+'</ul>' for k,sl,n,L in P),S,'<a class="go" href="../">Plan a walk</a>')
i=open('index.html').read();i,c=re.subn(r'<!--areas-->.*?<!--/areas-->',lambda m:'<!--areas-->Exhibitions in '+links('')+'<!--/areas-->',i,flags=re.S);assert c==1;open('index.html','w').write(i)
U=['','exhibitions/']+[f'exhibitions/{p[1]}/' for p in P]
open('sitemap.xml','w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{B}{u}</loc><lastmod>{CHK}</lastmod></url>\n' for u in U)+'</urlset>\n')
open('robots.txt','w').write(f'User-agent: *\nAllow: /\n\nSitemap: {B}sitemap.xml\n')
print('pages:',len(U),[ (p[1],len(p[3])) for p in P])
