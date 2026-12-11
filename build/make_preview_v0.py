"""Preview page: one self-contained HTML file (no map tiles, no outside scripts) showing the 553 directory congregations
over the neighbourhood measures. Not for publication as a church map: it covers three denominations only and says so.
Inputs: phase3/congregations_v1.csv, phase4/nta_acs_v0.csv, phase4/nta_svi_v0.csv, raw/nta2020.geojson, build/preview_template.html
Output: preview/index.html"""
import csv,json,math
X0,Y1=-74.26,40.92;KX=84400/55.0;KY=111320/55.0     # 55 m per unit
px=lambda lon,lat:(round((lon-X0)*KX,1),round((Y1-lat)*KY,1))
gj=json.load(open('raw/nta2020.geojson'))
acs={r['nta2020']:r for r in csv.DictReader(open('phase4/nta_acs_v0.csv'))};svi={r['nta2020']:r for r in csv.DictReader(open('phase4/nta_svi_v0.csv'))}
def ring(r):
    out=[];last=None
    for lon,lat in r:
        p=px(lon,lat)
        if last is None or abs(p[0]-last[0])+abs(p[1]-last[1])>=0.8:out.append(p);last=p
    return out
f=lambda v:float(v) if v not in('',None) else None
ntas=[]
for ft in gj['features']:
    p=ft['properties'];g=ft['geometry'];polys=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
    d=''
    for poly in polys:
        for r in poly:
            q=ring(r)
            if len(q)>=4:d+='M'+' '.join('%g,%g'%t for t in q)+'Z'
    a=acs[p['nta2020']];s=svi[p['nta2020']]
    ok=lambda k:a[k+'_reliability'] in('high','medium')
    ntas.append(dict(id=p['nta2020'],n=p['ntaname'],b=p['boroname'],res=int(a['residential']),d=d,pop=f(a['pop_acs']),
        m={'fb':[f(a['foreign_born_pct']),f(a['foreign_born_pct_moe']),ok('foreign_born')],'pov':[f(a['below_poverty_pct']),f(a['below_poverty_pct_moe']),ok('below_poverty')],
           'lep':[f(a['limited_english_pct']),f(a['limited_english_pct_moe']),ok('limited_english')],'svi':[f(s['svi_overall']),None,s['svi_overall']!='']}))
C=[]
nocoord=0
for r in csv.DictReader(open('phase3/congregations_v1.csv')):
    if not r['lat']:nocoord+=1;continue
    x,y=px(float(r['lon']),float(r['lat']))
    C.append(dict(x=x,y=y,n=r['name'],g=r['denom_group'][0],dn=r['denomination'],a=r['address'],b=r['borough'],nt=r['nta_name'],p=r['location_precision'],l=r['languages'],u=r['source_url'],w=r['website']))
data=json.dumps(dict(ntas=ntas,cong=C,nocoord=nocoord,total=len(C)+nocoord),ensure_ascii=False,separators=(',',':'))
t=open('build/preview_template.html',encoding='utf-8').read()
assert '/*DATA*/' in t
open('preview/index.html','w',encoding='utf-8').write(t.replace('/*DATA*/',data.replace('</','<\\/')))
print('ntas',len(ntas),'congregations drawn',len(C),'without a point',nocoord,'page bytes',len(t)+len(data))
