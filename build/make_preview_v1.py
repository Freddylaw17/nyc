"""Preview page v1, laid out like churchmaps.org/london: top bar with views (Map, Findings, Compare table, Method), side panel with
Churches / Areas / Layers tabs, Leaflet map with shaded neighbourhoods, legend card, church card, list and search.
One self-contained file: Leaflet 1.9.4 (BSD-2-Clause, same build the London page serves) and all data are inlined.
Inputs: phase3/congregations_v1.csv, phase4/nta_acs_v0.csv, phase4/nta_svi_v0.csv, phase2/nta_v0.csv, raw/nta2020.geojson,
        raw/boro.geojson (NYC Open Data gthc-hcne), build/preview_v1_template.html, preview/vendor/*
Output: preview/index.html"""
import csv,json,math
def dp(pts,tol):
    if len(pts)<5:return pts
    keep=[False]*len(pts);keep[0]=keep[-1]=True;st=[(0,len(pts)-1)]
    while st:
        a,b=st.pop();ax,ay=pts[a];bx,by=pts[b];dx,dy=bx-ax,by-ay;L=dx*dx+dy*dy;m=0;mi=-1
        for i in range(a+1,b):
            px,py=pts[i]
            if L==0:d=(px-ax)**2+(py-ay)**2
            else:
                t=max(0,min(1,((px-ax)*dx+(py-ay)*dy)/L));d=(px-ax-t*dx)**2+(py-ay-t*dy)**2
            if d>m:m=d;mi=i
        if m>tol*tol:keep[mi]=True;st+=[(a,mi),(mi,b)]
    return [p for p,k in zip(pts,keep) if k]
def geom(g,tol,minpts=4):
    polys=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']];out=[]
    for poly in polys:
        rr=[]
        for r in poly:
            q=[[round(x,5),round(y,5)] for x,y in dp([(p[0],p[1]) for p in r],tol)]
            if len(q)>=minpts:rr.append(q)
        if rr:out.append(rr)
    return {'type':'MultiPolygon','coordinates':out}
f=lambda v:float(v) if v not in('',None) else None
acs={r['nta2020']:r for r in csv.DictReader(open('phase4/nta_acs_v0.csv'))};svi={r['nta2020']:r for r in csv.DictReader(open('phase4/nta_svi_v0.csv'))}
n0={r['nta2020']:r for r in csv.DictReader(open('phase2/nta_v0.csv'))}
A=[('fb','foreign_born'),('pov','below_poverty'),('lep','limited_english'),('sp','spanish_home'),('zh','chinese_home'),('ru','russian_polish_slavic_home'),('ko','korean_home'),('ht','french_haitian_home'),('ar','arabic_home')]
feats=[]
for ft in json.load(open('raw/nta2020.geojson'))['features']:
    p=ft['properties'];a=acs[p['nta2020']];s=svi[p['nta2020']];z=n0.get(p['nta2020'],{})
    m={k:[f(a[c+'_pct']),f(a[c+'_pct_moe']),1 if a[c+'_reliability'] in('high','medium') else 0] for k,c in A}
    m['inc']=[f(a['mean_hh_income']),f(a['mean_hh_income_moe']),1 if a['mean_hh_income_reliability'] in('high','medium') else 0]
    m['svi']=[f(s['svi_overall']),None,1 if s['svi_overall']!='' else 0]
    m['lots']=[f(z.get('m1_lots_per_10k')),None,1]
    m['pop']=[f(z.get('pop_2020')),None,1]
    feats.append({'type':'Feature','properties':dict(id=p['nta2020'],n=p['ntaname'],b=p['boroname'],res=int(a['residential']),m=m),'geometry':geom(ft['geometry'],0.00012)})
boro=[{'type':'Feature','properties':{'n':ft['properties'].get('boroname') or ft['properties'].get('boro_name')},'geometry':geom(ft['geometry'],0.0004,minpts=12)} for ft in json.load(open('raw/boro.geojson'))['features']]
C=[]
for r in csv.DictReader(open('phase3/congregations_v1.csv')):
    C.append(dict(id=r['cong_id'],n=r['name'],g=r['denom_group'][0],dn=r['denomination'],a=r['address'],z=r['zip'],b=r['borough'],nt=r['nta_name'],
        la=f(r['lat']),lo=f(r['lon']),p=r['location_precision'],l=r['languages'],w=r['website'],u=r['source_url']))
data=json.dumps(dict(nta={'type':'FeatureCollection','features':feats},boro=boro,cong=C),ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
t=open('build/preview_v1_template.html',encoding='utf-8').read()
js=open('preview/vendor/leaflet-1.9.4.js',encoding='utf-8').read().replace('</script','<\\/script');css=open('preview/vendor/leaflet-1.9.4.css',encoding='utf-8').read()
for k in ('/*LEAFLET_CSS*/','/*LEAFLET_JS*/','/*DATA*/'):assert k in t,k
out=t.replace('/*LEAFLET_CSS*/',css).replace('/*LEAFLET_JS*/',js).replace('/*DATA*/',data)
open('preview/index.html','w',encoding='utf-8').write(out)
print('ntas',len(feats),'boroughs',[b['properties']['n'] for b in boro],'congregations',len(C),'with point',sum(1 for c in C if c['la']),'page bytes',len(out.encode()))
