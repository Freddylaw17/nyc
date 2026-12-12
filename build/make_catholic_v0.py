"""Phase 2, step 2: Catholic worship sites from the two diocesan directories (pages saved in raw/directories/).
Archdiocese of New York: www.archny.org/map/parishes (has coordinates, Mass languages, schedule).
Diocese of Brooklyn: www.dioceseofbrooklyn.org/directories/parishes/ (name, address, phone, website).
Output phase2/catholic_v0.csv, each row linked to a tax lot in sites_v0.csv where one is found."""
import re,html,json,csv,math,collections
U=lambda s:html.unescape(s or '').strip()
# ---- NTA point-in-polygon
G=json.load(open('raw/nta2020.geojson'))['features']
def inring(x,y,r):
    c=False;j=len(r)-1
    for i in range(len(r)):
        xi,yi=r[i][:2];xj,yj=r[j][:2]
        if (yi>y)!=(yj>y) and x<(xj-xi)*(y-yi)/(yj-yi)+xi:c=not c
        j=i
    return c
P=[]
for f in G:
    g=f['geometry'];polys=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
    for p in polys:
        xs=[q[0] for q in p[0]];ys=[q[1] for q in p[0]]
        P.append((min(xs),max(xs),min(ys),max(ys),p,f['properties']))
def nta(lon,lat):
    for x0,x1,y0,y1,p,pr in P:
        if x0<=lon<=x1 and y0<=lat<=y1 and inring(lon,lat,p[0]) and not any(inring(lon,lat,h) for h in p[1:]):return pr
    return None
# ---- tax lots
S=list(csv.DictReader(open('phase2/sites_v0.csv')))
L=[(float(r['lat']),float(r['lon']),r) for r in S if r['lat'] and r['bldg_class'][:1]=='M']
def near(lat,lon,maxm=120):
    b=None
    for la,lo,r in L:
        if abs(la-lat)>.002 or abs(lo-lon)>.002:continue
        d=math.hypot((la-lat)*111320,(lo-lon)*84400)
        pen=0 if r['bldg_class']=='M1' else 40          # prefer the church lot over the rectory next door
        if d<=maxm and (b is None or d+pen<b[0]):b=(d+pen,d,r)
    return b
def norm(a):
    a=a.upper().replace('.',' ').replace(',',' ')
    for k,v in [('STREET','ST'),('AVENUE','AVE'),('BOULEVARD','BLVD'),('PLACE','PL'),('ROAD','RD'),('PARKWAY','PKWY'),('DRIVE','DR'),('NORTH','N'),('SOUTH','S'),('EAST','E'),('WEST','W'),('FIRST','1'),('SECOND','2'),('THIRD','3'),('FOURTH','4'),('FIFTH','5'),('SIXTH','6'),('SEVENTH','7'),('EIGHTH','8'),('NINTH','9'),('TENTH','10')]:
        a=re.sub(r'\b%s\b'%k,v,a)
    a=re.sub(r'(\d)(ST|ND|RD|TH)\b',r'\1',a)
    return re.sub(r'\s+',' ',a).strip()
ADDR=collections.defaultdict(list)
for r in S:
    if r['address'] and r['bldg_class'][:1]=='M':ADDR[(norm(r['address']),r['zip'])].append(r)
rows=[]
# ---- Archdiocese of New York
t=open('raw/directories/archny_map.html',encoding='utf-8',errors='ignore').read()
LANG={'english-mass':'English','español-spanish-mass':'Spanish','bilingual-mass':'Bilingual'}
n_all=0
for m in re.finditer(r'<div class="pf-item"(.*?)>\s*<div class="pf-item-row">',t,flags=re.S):
    a=dict(re.findall(r'data-([a-z]+)="([^"]*)"',m.group(1)));n_all+=1
    if not a.get('lat'):continue
    lat,lon=float(a['lat']),float(a['lng']);pr=nta(lon,lat)
    if not pr:continue
    tags=U(a.get('tags','')).split(',')
    langs=[re.sub(r'-mass$','',x) for x in tags if x.endswith('-mass') and x!='mass']
    sched=json.loads(U(a.get('schedule') or '[]') or '[]')
    sun=[x for d in sched if d.get('day')=='Sunday' for x in d.get('times',[])]
    b=near(lat,lon)
    rows.append(dict(diocese='Archdiocese of New York',name=U(a['title']),address=U(a.get('address','')).split(', New York County')[0].split(', Bronx County')[0].split(', Richmond County')[0],zip=(re.findall(r'\b(1\d{4})\b',U(a.get('address','')))or[''])[-1],
        lat=lat,lon=lon,borough=pr['boroname'],nta2020=pr['nta2020'],nta_name=pr['ntaname'],phone=a.get('phone',''),website=U(a.get('website','')),
        mass_languages='; '.join(langs),sunday_mass_times='; '.join(sun),has_mass=int('mass' in tags),source_url=U(a.get('url','')),
        bbl=b[2]['bbl'] if b else '',lot_distance_m=round(b[1]) if b else '',lot_class=b[2]['bldg_class'] if b else '',match_rule='nearest religious lot within 120 m' if b else ''))
print('archny entries on page',n_all,'inside NYC',len(rows))
# ---- Diocese of Brooklyn
t=open('raw/directories/bk_parishes.html',encoding='utf-8',errors='ignore').read()
seg=t[t.find('All Parishes</h2>'):]
nb=0
# a paragraph can hold two parishes separated by a blank line (two <br> in a row): split those before reading
for p in [q for para in re.findall(r'<p>(.*?)</p>',seg,flags=re.S) for q in re.split(r'(?:<br ?/?>\s*){2,}',para)]:
    lines=[re.sub(r'\s+',' ',U(re.sub(r'<[^>]+>','',x))).strip() for x in re.split(r'<br ?/?>',p)]
    lines=[x for x in lines if x]
    z=[i for i,x in enumerate(lines) if re.search(r'\bNY,? 1\d{4}\b',x)]
    if not z or z[0]<2:continue
    i=z[0];name=' '.join(lines[:i-1]);street=lines[i-1];zp=re.search(r'1\d{4}',lines[i]).group()
    web=(re.findall(r'href="([^"]+)"',p) or [''])[0]
    cand=ADDR.get((norm(street),zp),[])
    cand=sorted(cand,key=lambda r:r['bldg_class']!='M1')
    r=cand[0] if cand else None;pr=None
    if r:pr={'boroname':r['borough'],'nta2020':r['nta2020'],'ntaname':r['nta_name']}
    rows.append(dict(diocese='Diocese of Brooklyn',name=name,address=street+', '+lines[i],zip=zp,lat=r['lat'] if r else '',lon=r['lon'] if r else '',
        borough=pr['boroname'] if pr else ('Brooklyn' if zp[:3]=='112' else 'Queens'),nta2020=pr['nta2020'] if pr else '',nta_name=pr['ntaname'] if pr else '',
        phone=' '.join(lines[i+1:i+2]),website=web,mass_languages='',sunday_mass_times='',has_mass='',source_url='https://www.dioceseofbrooklyn.org/directories/parishes/',
        bbl=r['bbl'] if r else '',lot_distance_m='',lot_class=r['bldg_class'] if r else '',match_rule='same street address and ZIP as a religious lot' if r else ''));nb+=1
print('brooklyn entries',nb)
with open('phase2/catholic_v0.csv','w',newline='',encoding='utf-8') as fh:
    w=csv.DictWriter(fh,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
c=collections.Counter
print(c((r['diocese'],r['borough']) for r in rows))
print('linked to a lot',c((r['diocese'],bool(r['bbl'])) for r in rows))
a=[r for r in rows if r['diocese'].startswith('Arch')]
print('archny has_mass',c(r['has_mass'] for r in a),'lot class',c(r['lot_class'] for r in a).most_common(6))
print('languages',c(l for r in a for l in r['mass_languages'].split('; ') if l).most_common(25))
dup=c(r['bbl'] for r in rows if r['bbl']);print('lots claimed twice',sum(1 for v in dup.values() if v>1))
# reverse check: M1 lots named Catholic not claimed
cath=[r for r in S if r['bldg_class']=='M1' and re.search(r'\bR\.? ?C\.?\b|CATHOLIC|\bCATH\b|\bRC\b',(r['exempt_name']+' '+r['pluto_owner']).upper())]
un=[r for r in cath if r['bbl'] not in dup]
print('M1 lots with Catholic in name',len(cath),'not claimed by a directory entry',len(un),c(r['borough'] for r in un))
print([ (r['exempt_name'] or r['pluto_owner'],r['address'],r['borough']) for r in un[:12]])
print('unlinked brooklyn sample',[(r['name'],r['address']) for r in rows if r['diocese'].endswith('Brooklyn') and not r['bbl']][:10])
