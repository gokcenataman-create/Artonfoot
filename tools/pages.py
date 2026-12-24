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
# Gökçen's own route: a list of galleries, kept in tools/gokcens-route.json
import math
from urllib.parse import quote
def route():
    W=json.load(open('tools/gokcens-route.json'));N=sum(len(w['stops']) for w in W);url=B+'gokcens-perfect-gallery-day/'
    km=lambda a,b:math.hypot((a[0]-b[0])*111.2,(a[1]-b[1])*69.3)*1.3
    place=lambda s:s['g']+', '+s['ad']+', London '+s['pc'];n=0;body='';pts=[]
    for k,w in enumerate(W):
        L=w['stops'];d=sum(km(a['ll'],b['ll']) for a,b in zip(L,L[1:]));m=max(5,round(d/4.8*60/5)*5);cut=[L[i:i+10] for i in range(0,len(L),9) if len(L[i:i+10])>1];go=[]
        for j,c in enumerate(cut):
            u='https://www.google.com/maps/dir/?api=1&travelmode=walking&origin='+quote(place(c[0]))+'&destination='+quote(place(c[-1]))+('&waypoints='+quote('|'.join(map(place,c[1:-1]))) if len(c)>2 else '')
            go.append(f'<a class="btn" href="{E(u)}" target="_blank" rel="noopener">Open in Google Maps'+(f', part {j+1}' if len(cut)>1 else '')+'</a>')
        li=''
        for s in L:
            n+=1;pts.append([n,k,s['g'],s['ll']]);on=[x for x in S if x['g']==s.get('show') and (not x.get('s') or x['s']<=today)]
            li+=f'<li value="{n}"><b>{E(s["g"])}</b><br><a href="https://www.google.com/maps/search/?api=1&query={quote(place(s))}" target="_blank" rel="noopener">{E(s["ad"])}, {E(s["pc"])}</a>'+''.join(f'<br><span class="on">On now: {E(x["t"])}'+(f', until {D(x["e"])}' if x.get('e') else '')+'</span>' for x in on)+'</li>'
        body+=f'<section id="walk{k+1}"><h2>{k+1}. {E(w["name"])}</h2><p class="m">{len(L)} galleries, about {m} min of walking</p><p class="gos"><button class="btn see" data-w="{k}">Show on the map</button> {" ".join(go)}</p><ol>{li}</ol></section>'
    title='Gökçen’s perfect gallery day in Mayfair, London | Art on Foot';desc=f'Artist Gökçen Ataman Tanyer’s perfect gallery day: {N} galleries in St James’s, Mayfair and Fitzrovia, in one walking route with a map.'
    j=json.dumps({"@context":"https://schema.org","@type":"TouristTrip","name":"Gökçen’s perfect gallery day","description":desc,"url":url,"author":{"@type":"Person","name":"Gökçen Ataman Tanyer","url":"https://gokcenataman.net"},"itinerary":{"@type":"ItemList","numberOfItems":N,"itemListElement":[{"@type":"ListItem","position":q[0],"item":{"@type":"ArtGallery","name":s['g'],"address":f"{s['ad']}, London {s['pc']}"}} for q,s in zip(pts,[s for w in W for s in w['stops']])]}},ensure_ascii=False).replace('<','\\u003c')
    css=CSS+'#map{height:min(52vh,460px);background:#f0f0ee;z-index:0}.btn{display:inline-block;font:inherit;font-size:15px;border:1.5px solid #000;border-radius:8px;padding:9px 14px;background:#fff;color:#000;text-decoration:none;cursor:pointer;margin:0 6px 8px 0}.btn[aria-pressed=true]{background:#000;color:#fff}.m{margin:2px 0 10px;color:#555}ol{padding-left:34px}ol li{margin:0 0 12px;padding-left:4px}.on{color:#0a7d3c}.n{background:#1a3fe0;color:#fff;border:2px solid #fff;border-radius:50%;font:600 12px/22px "Hanken Grotesk",sans-serif;text-align:center;box-shadow:0 1px 3px #0006}.n.big{font-size:17px;line-height:34px;cursor:pointer}[hidden]{display:none!important}section{border-top:1px solid #ccc;margin-top:26px}section h2{margin-top:22px}'
    js='''const P=%s,N=%s,map=L.map('map',{zoomSnap:.5,scrollWheelZoom:false}).setView([51.51,-.142],15);map.attributionControl.setPrefix('');
const osm=()=>L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:19,attribution:'© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'}).addTo(map);
(()=>{let l=null,ok=false;const fall=()=>{if(!l)return;const d=l;l=null;map.off(d.getEvents(),d);try{map.removeLayer(d)}catch{}delete map._layers[L.stamp(d)];document.querySelectorAll('.leaflet-gl-layer').forEach(e=>e.remove());osm()};let gl=false;try{gl=!!document.createElement('canvas').getContext('webgl2')}catch{}if(!gl||!L.maplibreGL)return osm();map.attributionControl.addAttribution('<a href="https://openfreemap.org">OpenFreeMap</a> <a href="https://www.openmaptiles.org/">© OpenMapTiles</a> Data from <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>');try{l=L.maplibreGL({style:'https://tiles.openfreemap.org/styles/bright',attributionControl:false});l.addTo(map);const m=l.getMaplibreMap();m.on('style.load',()=>ok=true);m.on('error',()=>{if(!ok)setTimeout(fall)});m.getCanvas().addEventListener('webglcontextlost',()=>setTimeout(fall))}catch{fall()}})();
const pins=L.layerGroup().addTo(map);
function show(w){pins.clearLayers();const T=w===null?P:P.filter(p=>p[1]===w),k={};if(w===null)L.polyline(P.map(p=>p[3]),{color:'#1a3fe0',weight:4,opacity:.6}).addTo(pins);if(w===null)[...new Set(P.map(p=>p[1]))].forEach(i=>{const Q=P.filter(p=>p[1]===i).map(p=>p[3]),c=[0,1].map(j=>Q.reduce((a,q)=>a+q[j],0)/Q.length);L.marker(c,{title:'Part '+(i+1)+': '+N[i],alt:'Part '+(i+1)+': '+N[i],icon:L.divIcon({className:'n big',html:i+1,iconSize:[38,38]})}).on('click',()=>show(i)).addTo(pins)});L.polyline(T.map(p=>p[3]),{color:'#1a3fe0',weight:4,opacity:.7}).addTo(pins);T.forEach(p=>{if(w===null)return;const t=k[p[3]]=(k[p[3]]||0)+1;L.marker(p[3],{title:p[0]+'. '+p[2],alt:p[2],icon:L.divIcon({className:'n',html:p[0],iconSize:[26,26],iconAnchor:[13-(t-1)*20,13]})}).bindPopup(document.createTextNode(p[0]+'. '+p[2])).addTo(pins)});map.fitBounds(L.latLngBounds(T.map(p=>p[3])),{padding:[40,40],maxZoom:17.5,animate:false});document.querySelectorAll('.see').forEach(b=>b.setAttribute('aria-pressed',+b.dataset.w===w));document.getElementById('all').hidden=w===null}
document.addEventListener('click',e=>{const b=e.target.closest('.see');if(b){const w=+b.dataset.w;show(w);document.getElementById('map').scrollIntoView({block:'start',behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'})}if(e.target.id==='all')show(null)});show(null);'''%(json.dumps(pts,ensure_ascii=False).replace('<','\\u003c'),json.dumps([w['name'] for w in W],ensure_ascii=False))
    F=[s['ll'] for w in W for s in w['stops']];tm=round(sum(km(a,b) for a,b in zip(F,F[1:]))/4.8*60/5)*5;tot=(f'{tm//60} h '+(f'{tm%60} min' if tm%60 else '')).strip() if tm>=60 else f'{tm} min'
    jump=' '.join(f'<a href="#walk{k+1}">{k+1}. {E(w["name"])}</a>' for k,w in enumerate(W))
    os.makedirs('gokcens-perfect-gallery-day',exist_ok=True)
    open('gokcens-perfect-gallery-day/index.html','w').write(f'''<!DOCTYPE html>
<html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(desc)}"><link rel="canonical" href="{url}"><meta property="og:type" content="article"><meta property="og:site_name" content="Art on Foot"><meta property="og:url" content="{url}"><meta property="og:title" content="Gökçen’s perfect gallery day"><meta property="og:description" content="{E(desc)}"><meta property="og:image" content="{B}share.png"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="../icon.svg"><link rel="apple-touch-icon" href="../icon-180.png"><link rel="stylesheet" href="../lib/font.css"><link rel="stylesheet" href="../lib/leaflet.css"><link rel="stylesheet" href="../lib/maplibre-gl.css"><style>{css}</style><script type="application/ld+json">{j}</script></head>
<body><header><a href="../">Art on Foot</a></header><main style="padding-bottom:0"><h1>Gökçen’s perfect gallery day</h1><p>{N} galleries, from Green Park to Fitzrovia, with about {tot} of walking. Do it all in a day, or choose one or two parts. Tap a number on the map to open a part.</p><p>Some galleries close on Sundays and Mondays, so Tuesday to Saturday is best.</p></main>
<div id="map" role="region" aria-label="Map of the route"></div><main><p><button class="btn" id="all" hidden>Show the whole route</button></p><nav class="areas" aria-label="Parts of the route">{jump}</nav>{body}<p style="margin-top:32px"><a class="go" href="../">Plan your own walk</a></p></main>
<footer><p>Walking times are estimates. Galleries close between shows and hours change, so check before you go.</p><p>Route by <a href="https://gokcenataman.net">Gökçen Ataman Tanyer</a>.</p></footer>
<script src="../lib/leaflet.js"></script><script src="../lib/maplibre-gl.js"></script><script src="../lib/leaflet-maplibre-gl.js"></script><script>{js}</script></body></html>
''');return N
RN=route() if os.path.exists('tools/gokcens-route.json') else 0
i=open('index.html').read();i,c=re.subn(r'<!--areas-->.*?<!--/areas-->',lambda m:'<!--areas-->Exhibitions in '+links('')+'<!--/areas-->',i,flags=re.S);assert c==1;open('index.html','w').write(i)
U=['']+(['gokcens-perfect-gallery-day/'] if RN else [])+['exhibitions/']+[f'exhibitions/{p[1]}/' for p in P]
open('sitemap.xml','w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{B}{u}</loc><lastmod>{CHK}</lastmod></url>\n' for u in U)+'</urlset>\n')
open('robots.txt','w').write(f'User-agent: *\nAllow: /\n\nSitemap: {B}sitemap.xml\n')
print('pages:',len(U),[ (p[1],len(p[3])) for p in P])
