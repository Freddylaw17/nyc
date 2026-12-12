"""Preview page v2 (sourced directory), laid out like churchmaps.org/london: top bar with views (Map, Findings, Compare table, Method), side panel with
Churches / Areas / Layers tabs, Leaflet map with shaded neighbourhoods, legend card, church card, list and search.
One self-contained file: Leaflet 1.9.4 (BSD-2-Clause, same build the London page serves) and all data are inlined.
Inputs: phase3/congregations_v2.csv, phase3/unconfirmed_places_v2.csv, phase5/coverage_v2.csv, phase5/two_source_rule_*.csv, phase4/nta_acs_v0.csv, phase4/nta_svi_v0.csv, phase2/nta_v0.csv, raw/nta2020.geojson,
        raw/boro.geojson (NYC Open Data gthc-hcne), build/preview_v2_template.html (made by build/patch_preview_v2.py), preview/vendor/*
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
import collections,re
FAM=[('C','Catholic','#b23a3a'),('O','Orthodox','#8a6d1f'),('E','Episcopal & Anglican','#7d3c98'),('L','Lutheran','#2f6fb0'),('P','Presbyterian & Reformed','#0f7c86'),('M','Methodist','#2e8b57'),
     ('B','Baptist','#d2691e'),('T','Pentecostal','#c2185b'),('A','Adventist','#5d7a1f'),('H','Holiness & Alliance','#8d6e63'),('I','Independent evangelical','#455a64'),('X','Other or not stated','#8a8fa3')]
code={f[1]:f[0] for f in FAM}
rows=list(csv.DictReader(open('phase3/congregations_v2.csv',encoding='utf-8')))
single=list(csv.DictReader(open('phase3/unconfirmed_places_v2.csv',encoding='utf-8')))
# ---- rules enforced at build time (ETHICS.md): stop the build rather than publish a row that breaks one
import sys;sys.path.insert(0,'build');import tradition as T
for r in rows:
    assert r['tier']=='official directory' or int(r['n_sources'])>=2,('row without a directory or two records',r['cong_id'])
    assert not T.scope(r['name']),('row that the scope rules leave out',r['cong_id'],r['name'])
    assert '@' not in ' '.join(r.values()),('e-mail address in a row',r['cong_id'])
    assert not re.search(r'\b(REV|PASTOR|FR|BISHOP|C/O)\b\.? [A-Z][a-z]+ [A-Z][a-z]+',r['name']+' '+r['address']),('possible personal name',r['cong_id'],r['name'])
    assert r['lat']=='' or (40.47<float(r['lat'])<40.93 and -74.27<float(r['lon'])<-73.68),('point outside the city',r['cong_id'])
assert len({r['cong_id'] for r in rows})==len(rows)
un=collections.Counter(r['nta2020'] for r in single)
for ft in feats:ft['properties']['u']=un.get(ft['properties']['id'],0)
C=[]
for r in rows:
    C.append(dict(id=r['cong_id'],n=r['name'],g=code.get(r['denom_group'],'X'),fm=r['denom_group'],dn=r['denomination'],a=r['address'],z=r['zip'],b=r['borough'],nt=r['nta_name'],
        la=f(r['lat']),lo=f(r['lon']),p=r['location_precision'],l=r['languages'],w=r['website'],u=r['source_url'],t=r['tradition'],tb=r['tradition_basis'],
        ti='d' if r['tier']=='official directory' else 's',ev=r['evidence'] if r['tier']!='official directory' else '',ns=r['name_source'],al=r['also_listed_by'],nl=r.get('name_local',''),lt=[x for x in r.get('language_community','').split('; ') if x],lb=r.get('language_basis','')))
cov=[[r['area'],int(r['religion_census_2020']),int(r['official_directory']),int(r['two_independent_sources'])] for r in csv.DictReader(open('phase5/coverage_v2.csv'))]
recall=[[r['body'],int(r['listed_congregations']),int(r['rule_would_find_pct'])] for r in csv.DictReader(open('phase5/two_source_rule_check_v2.csv'))]
stale=[int(x) for x in list(csv.reader(open('phase5/two_source_rule_stale_v2.csv')))[1]]
nb=collections.Counter(r['denomination'].split(' – ')[0] for r in rows if r['tier']=='official directory')
DIRS=[('Roman Catholic (Archdiocese of New York, Diocese of Brooklyn)','complete',nb['Roman Catholic'],'Both dioceses\' parish lists read in full. Eastern-rite eparchies not collected.'),
 ('Episcopal Church','complete',nb['Episcopal Church'],'Episcopal Asset Map, checked against the Diocese of Long Island list.'),
 ('Presbyterian Church (U.S.A.)','complete',nb['Presbyterian Church (U.S.A.)'],'Presbytery of New York City list.'),
 ('Evangelical Lutheran Church in America','complete',nb['Evangelical Lutheran Church in America'],'Metropolitan New York Synod list.'),
 ('Lutheran Church—Missouri Synod','complete',nb['Lutheran Church—Missouri Synod'],'Synod locator, searched by each postal place name in the city.'),
 ('Reformed Church in America','complete',nb['Reformed Church in America'],'Church finder.'),
 ('Christian and Missionary Alliance','complete',nb['Christian and Missionary Alliance'],'Church finder.'),
 ('Orthodox Church in America','complete',nb['Orthodox Church in America'],'Parish list for New York State.'),
 ('Seventh-day Adventist Church','partial',nb['Seventh-day Adventist Church'],'Greater New York Conference only. The Northeastern Conference, which holds most historically Black Adventist churches in the city, is not read.'),
 ('Southern Baptist Convention','partial',nb['Southern Baptist Convention'],'Lists only churches that reported or gave in the last three years; many entries give no street address.'),
 ('United Methodist Church','not collected',0,'Its sites refuse automated reading. Churches appear only through the two-record rule.'),
 ('Assemblies of God','not collected',0,'Its site refuses automated reading.'),
 ('Greek Orthodox Archdiocese','not collected',0,'Its site refuses automated reading.'),
 ('Church of God in Christ; National Baptist conventions; AME, AME Zion, CME','not collected',0,'No public list of local churches found.'),
 ('Church of the Nazarene','complete',nb['Church of the Nazarene'],'Metro New York District list from the denomination\'s church finder. The list gives no coordinates: a point is shown only where the address matches a tax lot.'),
 ('Presbyterian Church in America','complete',nb['Presbyterian Church in America'],'New York State list in the denomination\'s directory, then each church\'s page for its meeting address.'),
 ('United Church of Christ; Seventh-day Adventist Northeastern Conference','not collected',0,'Their finders run on services whose rules for automated readers exclude this project\'s tools. Not read.'),
 ('American Baptist; Salvation Army; Metropolitan New York Baptist Association','not collected',0,'No readable public list: the American Baptist region publishes none, and the other two finders load from hosts this project cannot reach.'),
 ('Chinese church directory (church.oursweb.net)','partial',sum(1 for r in rows if 'community-kept' in r['denomination']),'A community-kept list of Chinese churches, corrected by the churches themselves; not a denomination\'s own list and not checked here. It supplies Chinese names and languages. Entries already shown from another list are merged, not counted here.'),
 ('Hispanic Pentecostal councils; independent and immigrant churches','not collected',0,'No directory exists. These are the churches the page shows least well.')]
data=json.dumps(dict(nta={'type':'FeatureCollection','features':feats},boro=boro,cong=C,fam=FAM,cov=cov,recall=recall,stale=stale,dirs=DIRS,single=len(single)),ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
t=open('build/preview_v2_template.html',encoding='utf-8').read()
js=open('preview/vendor/leaflet-1.9.4.js',encoding='utf-8').read().replace('</script','<\\/script');css=open('preview/vendor/leaflet-1.9.4.css',encoding='utf-8').read()
for k in ('/*LEAFLET_CSS*/','/*LEAFLET_JS*/','/*DATA*/'):assert k in t,k
out=t.replace('/*LEAFLET_CSS*/',css).replace('/*LEAFLET_JS*/',js).replace('/*DATA*/',data)
open('preview/index.html','w',encoding='utf-8').write(out)
open('index.html','w',encoding='utf-8').write(out)          # the published copy: GitHub Pages serves the repository root at churchmaps.org/nyc/
print('ntas',len(feats),'boroughs',[b['properties']['n'] for b in boro],'congregations',len(C),'with point',sum(1 for c in C if c['la']),'page bytes',len(out.encode()))
print('tiers',collections.Counter(c['ti'] for c in C),'families',collections.Counter(c['g'] for c in C).most_common())
