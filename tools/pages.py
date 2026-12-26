#!/usr/bin/env python3
"""Rebuilds the plain pages that search engines read, from shows.json.
Run after every change to shows.json:  python3 tools/pages.py
Writes exhibitions/, sitemap.xml, robots.txt and the area links in index.html."""
import json,html,os,re,shutil,datetime
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));os.chdir(R)
B='https://artonfoot.com/';E=lambda s:html.escape(s or '',quote=True)
CHK=json.load(open('checked.json'))['checked'];today=max(CHK,datetime.date.today().isoformat())
AREAS=[('mayfair','mayfair','Mayfair and St James’s'),('fitzrovia','fitzrovia-soho','Fitzrovia and Soho'),('bloomsbury','bloomsbury-holborn','Bloomsbury and Holborn'),('clerkenwell','clerkenwell-old-street','Clerkenwell and Old Street'),('shoreditch','shoreditch-whitechapel','Shoreditch and Whitechapel'),('east','bethnal-green-hackney','Bethnal Green and Hackney'),('marylebone','marylebone-hyde-park','Marylebone and Hyde Park'),('west','trafalgar-square-westminster','Trafalgar Square and Westminster'),('southbank','south-bank-bermondsey','South Bank and Bermondsey'),('south','south-london','Vauxhall, Peckham and South London'),('kensington','kensington','Kensington'),('north','camden-hampstead','Camden and Hampstead'),('richmond','richmond-twickenham','Richmond and Twickenham'),('southwest','kingston-hampton-court','Kingston and Hampton Court'),('ealing','ealing-chiswick','Ealing and Chiswick')]
S=[s for s in json.load(open('shows.json')) if not s.get('ev') and not s.get('none') and not s.get('chk') and (s.get('e') or '9')>=today]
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
    if s.get('al') and not (a and a>today):return s['al']+('' if s['al'].startswith('Until') else ', open to visit')
    if a and a>today:return 'Opens '+D(a)+(', until '+D(b) if b else '')
    return ('On now, until '+D(b)) if b else 'On now'
def fee(s):
    n=s.get('note') or ''
    if s.get('chk') or s.get('none'):return ''
    if 'may need a ticket' in n or 'rest are free' in n or s['g']=='Mall Galleries':return 'May need a ticket'
    if re.search(r'needs? a ticket|Included with',n):return 'Ticket needed'
    return 'Free entry' if 'Free entry' in n or s.get('v',20)<=20 else ''
def item(s):
    h=hours(s.get('h'));re_=s.get('re')
    return f'<li><h3>{E(s["t"])}</h3><p><b>{E(s["g"])}</b>, {E(", ".join(filter(None,[s.get("ad"),s.get("pc")])))}</p><p>{when(s)}</p>'+(f'<p>{fee(s)}</p>' if fee(s) else '')+(f'<p>Usual hours: {h}</p>' if h else '')+(f'<p>Closed for the holidays until {D(re_)}</p>' if re_ and re_>today else '')+f'<p><a href="{E(s["web"])}">{E(s["g"].split(",")[0])} website</a></p></li>'
def ld(name,url,L):
    ev=[{"@type":"ListItem","position":i+1,"item":{"@type":"ExhibitionEvent","name":s['t'],"startDate":s['s'],"endDate":s['e'],"url":s['web'],"location":{"@type":"Place","name":s['g'],"address":{"@type":"PostalAddress","streetAddress":s.get('ad') or '',"addressLocality":"London","postalCode":s.get('pc') or '',"addressCountry":"GB"}}}} for i,s in enumerate([s for s in L if s.get('s') and s.get('e') and not s.get('al')])]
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
<footer><p>Listings checked {D(CHK)}. Dates come from the venues’ own websites, but plans change. Check before you travel.</p><p>Made by <a href="https://gokcenataman.net">Gökçen Ataman Tanyer</a>.</p></footer><script src="{up}visits.js" defer></script></body></html>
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
    place=lambda s:s['g']+', '+s['ad']+', London '+s['pc'];A=[s for w in W for s in w['stops']];pts=[[i+1,s['g'],s['ll']] for i,s in enumerate(A)]
    walk=round(sum(km(a['ll'],b['ll']) for a,b in zip(A,A[1:]))/4.8*60/5)*5;hm=lambda m:' '.join(filter(None,[f'{m//60} h' if m>=60 else '',f'{m%60} min' if m%60 else '']))
    go=[]
    for i in range(0,N-1,10):  # Google Maps takes at most 11 stops in one link
        c=A[i:i+11];go.append(f'<a class="btn" href="{E("https://www.google.com/maps/dir/?api=1&travelmode=walking&origin="+quote(place(c[0]))+"&destination="+quote(place(c[-1]))+("&waypoints="+quote("|".join(map(place,c[1:-1]))) if len(c)>2 else ""))}" target="_blank" rel="noopener">Stops {i+1} to {i+len(c)}: {E(c[0]["g"])} to {E(c[-1]["g"])}</a>')
    K=json.load(open('tools/gokcens-lunch.json')) if os.path.exists('tools/gokcens-lunch.json') else None
    lunch=f'<p>{E(K["top"])}</p>' if K else ''
    li=''
    for i,s in enumerate(A):
        on=[x for x in S if (x['g']==s.get('show') if s.get('show') else x.get('pc')==s['pc'] and x['g'].split()[0].strip(',')==s['g'].split()[0]) and not x.get('chk') and not x.get('none') and (not x.get('s') or x['s']<=today) and (not x.get('e') or x['e']>=today)]
        li+=f'<li value="{i+1}"><b>{E(s["g"])}</b><br><a href="https://www.google.com/maps/search/?api=1&query={quote(place(s))}" target="_blank" rel="noopener">{E(s["ad"])}, {E(s["pc"])}</a>'+''.join(f'<br><span class="on">On now: {E(x["t"])}'+(f', until {D(x["e"])}' if x.get('e') else '')+'</span>' for x in on)+'</li>'
        if K and K['after']==i+1:li+=f'<li class="lunch"><b>Lunch: {E(K["g"])}</b><br><a href="https://www.google.com/maps/search/?api=1&query={quote(place(K))}" target="_blank" rel="noopener">{E(K["ad"])}, {E(K["pc"])}</a></li>'
    body=f'<p class="gos"><button class="btn me" id="me" aria-pressed="false">Follow the whole route on this map</button><span id="mes" role="status"></span></p><p class="gos">Or get directions from Google Maps, which takes a few stops at a time. Each part starts where the last one ends, and Google shows letters instead of our numbers:<br>{" ".join(go)}</p><ol>{li}</ol>'
    title='Gökçen’s perfect gallery day in Mayfair, London | Art on Foot';desc=f'Artist Gökçen Ataman Tanyer’s perfect gallery day: {N} galleries in St James’s, Mayfair and Fitzrovia, in one walking route with a map.'
    j=json.dumps({"@context":"https://schema.org","@type":"TouristTrip","name":"Gökçen’s perfect gallery day","description":desc,"url":url,"author":{"@type":"Person","name":"Gökçen Ataman Tanyer","url":"https://gokcenataman.net"},"itinerary":{"@type":"ItemList","numberOfItems":N,"itemListElement":[{"@type":"ListItem","position":q[0],"item":{"@type":"ArtGallery","name":s['g'],"address":f"{s['ad']}, London {s['pc']}"}} for q,s in zip(pts,A)]}},ensure_ascii=False).replace('<','\\u003c')
    css=CSS+'#map{height:min(52vh,460px);background:#f0f0ee;z-index:0}.btn{display:inline-block;font:inherit;font-size:15px;border:1.5px solid #000;border-radius:8px;padding:9px 14px;background:#fff;color:#000;text-decoration:none;cursor:pointer;margin:0 6px 8px 0}.btn[aria-pressed=true]{background:#000;color:#fff}.m{margin:2px 0 10px;color:#555}ol{padding-left:34px}ol li{margin:0 0 12px;padding-left:4px}.on{color:#0a7d3c}.n{background:#1a3fe0;color:#fff;border:2px solid #fff;border-radius:50%;font:600 12px/22px "Hanken Grotesk",sans-serif;text-align:center;box-shadow:0 1px 3px #0006}.here{background:#d0021b;border:3px solid #fff;border-radius:50%;box-shadow:0 0 0 2px #d0021b,0 2px 8px #0008}.btn.me{background:#000;color:#fff;font-size:17px;padding:12px 18px}#mes{display:block;min-height:1.5em;color:#555;font-size:15px}.n.eat{background:#0a7d3c;border-radius:14px;line-height:20px}ol .lunch{list-style:none;border:1.5px solid #0a7d3c;border-radius:10px;padding:10px 14px;margin:16px 0 18px}.n.big{font-size:17px;line-height:34px;cursor:pointer}[hidden]{display:none!important}section{border-top:1px solid #ccc;margin-top:26px}section h2{margin-top:22px}'
    js='''const P=%s,K=%s,map=L.map('map',{zoomSnap:.5,scrollWheelZoom:false}).setView([51.51,-.142],15);map.attributionControl.setPrefix('');
const osm=()=>L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:19,attribution:'© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'}).addTo(map);
(()=>{let l=null,ok=false;const fall=()=>{if(!l)return;const d=l;l=null;map.off(d.getEvents(),d);try{map.removeLayer(d)}catch{}delete map._layers[L.stamp(d)];document.querySelectorAll('.leaflet-gl-layer').forEach(e=>e.remove());osm()};let gl=false;try{gl=!!document.createElement('canvas').getContext('webgl2')}catch{}if(!gl||!L.maplibreGL)return osm();map.attributionControl.addAttribution('<a href="https://openfreemap.org">OpenFreeMap</a> <a href="https://www.openmaptiles.org/">© OpenMapTiles</a> Data from <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>');try{l=L.maplibreGL({style:'https://tiles.openfreemap.org/styles/bright',attributionControl:false});l.addTo(map);const m=l.getMaplibreMap();m.on('style.load',()=>ok=true);m.on('error',()=>{if(!ok)setTimeout(fall)});m.getCanvas().addEventListener('webglcontextlost',()=>setTimeout(fall))}catch{fall()}})();
L.polyline(P.map(p=>p[2]),{color:'#1a3fe0',weight:4,opacity:.6}).addTo(map);const k={};P.forEach(p=>{const t=k[p[2]]=(k[p[2]]||0)+1;L.marker(p[2],{title:p[0]+'. '+p[1],alt:p[0]+'. '+p[1],icon:L.divIcon({className:'n',html:p[0],iconSize:[26,26],iconAnchor:[13-(t-1)*20,13]})}).bindPopup(document.createTextNode(p[0]+'. '+p[1])).addTo(map)});if(K)L.marker(K.ll,{title:'Lunch: '+K.g,alt:'Lunch: '+K.g,zIndexOffset:900,icon:L.divIcon({className:'n eat',html:'Lunch',iconSize:[50,24]})}).bindPopup(document.createTextNode(K.g+', '+K.ad)).addTo(map);map.fitBounds(L.latLngBounds(P.map(p=>p[2])),{padding:[24,24],animate:false});
// position stays on this device: it is only drawn on the map
let watch=null,dot=null,first=true;const me=document.getElementById('me'),say=m=>{document.getElementById('mes').textContent=m},stop=()=>{if(watch!==null)navigator.geolocation.clearWatch(watch);watch=null;if(dot){dot.remove();dot=null}me.textContent='Follow the whole route on this map';me.setAttribute('aria-pressed','false')};
me.onclick=()=>{if(watch!==null){stop();say('');return}if(!navigator.geolocation){say('This browser can’t show your position.');return}first=true;say('Finding you…');me.setAttribute('aria-pressed','true');me.textContent='Stop following';
 watch=navigator.geolocation.watchPosition(p=>{const c=[p.coords.latitude,p.coords.longitude];if(!dot)dot=L.marker(c,{title:'You are here',alt:'You are here',zIndexOffset:2000,icon:L.divIcon({className:'here',iconSize:[22,22]})}).addTo(map);dot.setLatLng(c);if(!first)say('The red dot is you.');if(first){first=false;const near=map.distance(c,[51.511,-.142])<4000;if(near){map.setView(c,17);document.getElementById('map').scrollIntoView({block:'start'})}say(near?'The red dot is you.':'You’re not near the route yet. The red dot shows you when you get there.')}},e=>{if(e.code===1){stop();say('Allow location for this page in your browser to see where you are.')}else say('Looking for your position…')},{enableHighAccuracy:true,maximumAge:5000,timeout:20000})};'''%(json.dumps(pts,ensure_ascii=False).replace('<','\\u003c'),json.dumps(K,ensure_ascii=False).replace('<','\\u003c'))
    os.makedirs('gokcens-perfect-gallery-day',exist_ok=True)
    open('gokcens-perfect-gallery-day/index.html','w').write(f'''<!DOCTYPE html>
<html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(desc)}"><link rel="canonical" href="{url}"><meta property="og:type" content="article"><meta property="og:site_name" content="Art on Foot"><meta property="og:url" content="{url}"><meta property="og:title" content="Gökçen’s perfect gallery day"><meta property="og:description" content="{E(desc)}"><meta property="og:image" content="{B}share.png"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="../icon.svg"><link rel="apple-touch-icon" href="../icon-180.png"><link rel="stylesheet" href="../lib/font.css"><link rel="stylesheet" href="../lib/leaflet.css"><link rel="stylesheet" href="../lib/maplibre-gl.css"><style>{css}</style><script type="application/ld+json">{j}</script></head>
<body><header><a href="../">Art on Foot</a></header><main style="padding-bottom:0"><h1>Gökçen’s perfect gallery day</h1><p>{N} galleries in one day, from Green Park to Fitzrovia. The walking is about {hm(walk)} in total. With 10 minutes in each gallery, the day takes about {round((walk+10*N)/60)} hours{", plus lunch" if K else ""}.</p>{lunch}<p>Some galleries close on Sundays and Mondays, so Tuesday to Saturday is best.</p></main>
<div id="map" role="region" aria-label="Map of the route"></div><main>{body}<p style="margin-top:32px"><a class="go" href="../">Plan your own walk</a></p></main>
<footer><p>Walking times are estimates. Galleries close between shows and hours change, so check before you go.</p><p>Route by <a href="https://gokcenataman.net">Gökçen Ataman Tanyer</a>.</p></footer>
<script src="../lib/leaflet.js"></script><script src="../lib/maplibre-gl.js"></script><script src="../lib/leaflet-maplibre-gl.js"></script><script>{js}</script><script src="../visits.js" defer></script></body></html>
''');return N
RN=route() if os.path.exists('tools/gokcens-route.json') else 0
i=open('index.html').read();i,c=re.subn(r'<!--areas-->.*?<!--/areas-->',lambda m:'<!--areas-->Exhibitions in '+links('')+'<!--/areas-->',i,flags=re.S);assert c==1;open('index.html','w').write(i)
U=['']+(['gokcens-perfect-gallery-day/'] if RN else [])+['exhibitions/']+[f'exhibitions/{p[1]}/' for p in P]
open('sitemap.xml','w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{B}{u}</loc><lastmod>{CHK}</lastmod></url>\n' for u in U)+'</urlset>\n')
open('robots.txt','w').write(f'User-agent: *\nAllow: /\n\nSitemap: {B}sitemap.xml\n')
print('pages:',len(U),[ (p[1],len(p[3])) for p in P])
