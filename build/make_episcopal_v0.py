"""Phase 2, step 3: Episcopal places from the Episcopal Asset Map (place pages listed in its sitemap; saved in raw/directories/eam/).
Reads the schema.org block of each page. Output phase2/episcopal_v0.csv for places inside the five boroughs."""
import re,json,csv,glob,html,collections,importlib.util,io,contextlib,os
spec=importlib.util.spec_from_file_location('c','build/make_catholic_v0.py')
c=importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()): spec.loader.exec_module(c)   # reuse nta() and near(); rewrites catholic_v0.csv identically
rows=[];types=collections.Counter();nogeo=0
for f in sorted(glob.glob('raw/directories/eam/*.html')):
    t=open(f,encoding='utf-8',errors='ignore').read()
    m=re.search(r'<script type="application/ld\+json">(.*?)</script>',t,flags=re.S)
    if not m: continue
    g=json.loads(m.group(1))['@graph'][0];geo=g.get('geo') or {};ad=g.get('address') or {}
    dio='Diocese of Long Island' if 'long-island' in os.path.basename(f) else 'Diocese of New York'
    if not geo.get('latitude'): nogeo+=1;continue
    lat,lon=float(geo['latitude']),float(geo['longitude']);pr=c.nta(lon,lat)
    types[(dio,g.get('@type'),bool(pr))]+=1
    if not pr: continue
    web=re.findall(r'Video about this place.*?href="(https?://[^"]+)"',t,flags=re.S)
    b=c.near(lat,lon)
    rows.append(dict(diocese=dio,place_type=g.get('@type'),name=html.unescape(g.get('name','')).strip(),address=ad.get('streetAddress',''),zip=ad.get('postalCode',''),
        lat=lat,lon=lon,borough=pr['boroname'],nta2020=pr['nta2020'],nta_name=pr['ntaname'],phone=g.get('telephone',''),source_url=g.get('url',''),
        bbl=b[2]['bbl'] if b else '',lot_distance_m=round(b[1]) if b else '',lot_class=b[2]['bldg_class'] if b else '',match_rule='nearest religious lot within 120 m' if b else ''))
with open('phase2/episcopal_v0.csv','w',newline='',encoding='utf-8') as fh:
    w=csv.DictWriter(fh,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
print('pages',len(glob.glob('raw/directories/eam/*.html')),'no coordinates',nogeo)
print(sorted(types.items()))
C=collections.Counter
print('in NYC',len(rows),C((r['diocese'],r['place_type']) for r in rows))
ch=[r for r in rows if r['place_type']=='Church']
print('churches by borough',C(r['borough'] for r in ch),'linked',sum(bool(r['bbl']) for r in ch),'lot class',C(r['lot_class'] for r in ch).most_common(5))
print('non-church names',[r['name'] for r in rows if r['place_type']!='Church'][:25])
S=list(csv.DictReader(open('phase2/sites_v0.csv')));claimed={r['bbl'] for r in rows if r['bbl']}
ep=[r for r in S if r['bldg_class']=='M1' and re.search(r'EPISC|\bP\.? ?E\.?\b|RECTOR|VESTRY',(r['exempt_name']+' '+r['pluto_owner']).upper()) and not re.search(r'METH|\bA\.? ?M\.? ?E|\bM\.? ?E\b|C\.? ?M\.? ?E',(r['exempt_name']+' '+r['pluto_owner']).upper())]
print('M1 lots with Episcopal-style owner name',len(ep),'not claimed',sum(r['bbl'] not in claimed for r in ep))
print([(r['exempt_name'] or r['pluto_owner'],r['address'],r['borough']) for r in ep if r['bbl'] not in claimed][:15])
