"""Phase 2, step 5: OpenStreetMap places of worship (Geofabrik New York State extract, layers gis_osm_pofw_free_1 points and
gis_osm_pofw_a_free_1 areas; (c) OpenStreetMap contributors, ODbL 1.0). Reads the shapefiles directly (no library needed),
keeps Christian features inside New York City, and links each to the nearest religious tax lot and to a directory congregation.
Output: phase2/osm_pofw_v0.csv. Prints the overlap between OpenStreetMap, the tax roll and the directories."""
import struct,csv,re,math,collections,importlib.util,io,contextlib
spec=importlib.util.spec_from_file_location('c','build/make_catholic_v0.py');c=importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()): spec.loader.exec_module(c)
def dbf(f):
    d=open(f,'rb').read();n,hl,rl=struct.unpack('<IHH',d[4:12]);fl=[];o=32
    while d[o]!=0x0D:fl.append((d[o:o+11].split(b'\0')[0].decode(),d[o+16]));o+=32
    out=[]
    for i in range(n):
        r=d[hl+i*rl:hl+(i+1)*rl];p=1;row={}
        for nm,ln in fl:row[nm]=r[p:p+ln].decode('utf-8','replace').strip();p+=ln
        out.append(row)
    return out
def shp(f):   # one (lon,lat) per record: the point itself, or the centre of an area's bounding box
    b=open(f,'rb').read();o=100;out=[]
    while o<len(b):
        ln=struct.unpack('>i',b[o+4:o+8])[0]*2;t=struct.unpack('<i',b[o+8:o+12])[0]
        if t==1:out.append(struct.unpack('<2d',b[o+12:o+28]))
        elif t==5:x0,y0,x1,y1=struct.unpack('<4d',b[o+12:o+44]);out.append(((x0+x1)/2,(y0+y1)/2))
        else:out.append(None)
        o+=8+ln
    return out
feats=[]
for stem,geom in (('gis_osm_pofw_free_1','point'),('gis_osm_pofw_a_free_1','area')):
    A=dbf('raw/osm/%s.dbf'%stem);G=shp('raw/osm/%s.shp'%stem);assert len(A)==len(G),(len(A),len(G))
    for a,g in zip(A,G):
        if g:feats.append(dict(a,geom=geom,lon=g[0],lat=g[1]))
print('features in the state extract',len(feats),collections.Counter(f['fclass'].split('_')[0] for f in feats).most_common(8))
nyc=[]
for f in feats:
    if not(40.47<f['lat']<40.93 and -74.27<f['lon']<-73.68):continue
    pr=c.nta(f['lon'],f['lat'])
    if pr:f.update(nta2020=pr['nta2020'],nta_name=pr['ntaname'],borough=pr['boroname']);nyc.append(f)
print('inside NYC, all faiths',len(nyc),collections.Counter(f['fclass'].split('_')[0] for f in nyc).most_common(8))
X=[f for f in nyc if f['fclass'].startswith('christian')]
print('Christian features in NYC',len(X),collections.Counter(f['geom'] for f in X),collections.Counter(f['borough'] for f in X))
print('  sub-class',collections.Counter(f['fclass'] for f in X).most_common(12),'unnamed',sum(1 for f in X if not f['name']))
# ---- link to lots and congregations
CG=[r for r in csv.DictReader(open('phase3/congregations_v1.csv')) if r['lat']]
STOP=set('ST SS SAINT SAINTS CHURCH OF THE AND OUR LADY ROMAN CATHOLIC PARISH EPISCOPAL PRESBYTERIAN IN AT DE LA NEW YORK INC CHAPEL FIRST HOLY IGLESIA'.split())
tk=lambda n:{w[:5] for w in re.sub(r"[^A-Z ]"," ",n.upper().replace("'S","").replace("’S","")).split() if w not in STOP and len(w)>=3}
rows=[]
for f in X:
    b=c.near(f['lat'],f['lon'],80 if f['geom']=='area' else 60)
    lot=b[2] if b else None
    best=None
    for g in CG:
        dla=float(g['lat'])-f['lat'];dlo=float(g['lon'])-f['lon']
        if abs(dla)>.003 or abs(dlo)>.003:continue
        d=math.hypot(dla*111320,dlo*84400)
        same_lot=lot is not None and g['site_bbl']==lot['bbl']
        if same_lot or (d<=150 and tk(f['name'])&tk(g['name'])):
            if best is None or d<best[0]:best=(d,g,'same tax lot' if same_lot else 'within 150 m and a shared distinctive word')
    rows.append(dict(osm_id=f['osm_id'],osm_geom=f['geom'],fclass=f['fclass'],name=f['name'],lat=round(f['lat'],7),lon=round(f['lon'],7),borough=f['borough'],nta2020=f['nta2020'],nta_name=f['nta_name'],
        lot_bbl=lot['bbl'] if lot else '',lot_class=lot['bldg_class'] if lot else '',lot_faith_by_name=lot['faith_by_name'] if lot else '',lot_distance_m=round(b[1]) if b else '',
        cong_id=best[1]['cong_id'] if best else '',cong_match_rule=best[2] if best else ''))
with open('phase2/osm_pofw_v0.csv','w',newline='',encoding='utf-8') as fh:
    w=csv.DictWriter(fh,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
C=collections.Counter
print('linked to a religious lot',sum(1 for r in rows if r['lot_bbl']),'of',len(rows),C(r['lot_class'] for r in rows).most_common(6))
print('  faith of the linked lot by owner name',C(r['lot_faith_by_name'] for r in rows if r['lot_bbl']).most_common(8))
print('no religious lot within reach',C((r['borough']) for r in rows if not r['lot_bbl']),'unnamed among them',sum(1 for r in rows if not r['lot_bbl'] and not r['name']))
print('matched to a directory congregation',sum(1 for r in rows if r['cong_id']))
# ---- reverse: lots and congregations seen by OpenStreetMap
S=c.S;osm_lots={r['lot_bbl'] for r in rows if r['lot_bbl']}
m1=[s for s in S if s['bldg_class']=='M1' and s['faith_by_name']=='Christian (by name)']
hit=[s for s in m1 if s['bbl'] in osm_lots]
print('Christian-named church lots',len(m1),'with an OpenStreetMap Christian feature',len(hit),'= %.0f%%'%(100*len(hit)/len(m1)))
for b in ('Manhattan','Bronx','Brooklyn','Queens','Staten Island'):
    a=[s for s in m1 if s['borough']==b];print('   %-14s %4d lots, %4d seen by OSM = %.0f%%'%(b,len(a),sum(1 for s in a if s['bbl'] in osm_lots),100*sum(1 for s in a if s['bbl'] in osm_lots)/len(a)))
oc={r['cong_id'] for r in rows if r['cong_id']};allc=list(csv.DictReader(open('phase3/congregations_v1.csv')))
for g in ('Catholic','Episcopal','Presbyterian & Reformed'):
    a=[x for x in allc if x['denom_group']==g];print('   directory %-24s %3d, matched by an OSM feature %3d = %.0f%%'%(g,len(a),sum(1 for x in a if x['cong_id'] in oc),100*sum(1 for x in a if x['cong_id'] in oc)/len(a)))
print('sample with no religious lot:',[r['name'] for r in rows if not r['lot_bbl'] and r['name']][:25])
