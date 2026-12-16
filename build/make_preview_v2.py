"""Preview page v2 (sourced directory), laid out like churchmaps.org/london: top bar with views (Map, Findings, Compare table, Method), side panel with
Churches / Areas / Layers tabs, Leaflet map with shaded neighbourhoods, legend card, church card, list and search.
One self-contained file: Leaflet 1.9.4 (BSD-2-Clause, same build the London page serves) and all data are inlined.
Inputs: phase3/congregations_v2.csv, phase3/unconfirmed_places_v2.csv, phase5/coverage_v2.csv, phase5/two_source_rule_*.csv, phase4/nta_acs_v0.csv, phase4/nta_svi_v0.csv, phase2/nta_v0.csv, raw/nta2020.geojson,
        raw/boro.geojson (NYC Open Data gthc-hcne), build/preview_v2_template.html (made by build/patch_preview_v2.py), preview/vendor/*
Output: preview/index.html"""
import csv,json,math,os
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
more={r['nta2020']:r for r in csv.DictReader(open('phase4/nta_more_v0.csv'))}   # age, renting, new homes, the two church counts (build/make_nta_more_v0.py)
A=[('fb','foreign_born'),('pov','below_poverty'),('lep','limited_english'),('sp','spanish_home'),('zh','chinese_home'),('ru','russian_polish_slavic_home'),('ko','korean_home'),('ht','french_haitian_home'),('ar','arabic_home')]
feats=[]
for ft in json.load(open('raw/nta2020.geojson'))['features']:
    p=ft['properties'];a=acs[p['nta2020']];s=svi[p['nta2020']];z=n0.get(p['nta2020'],{})
    m={k:[f(a[c+'_pct']),f(a[c+'_pct_moe']),1 if a[c+'_reliability'] in('high','medium') else 0] for k,c in A}
    m['inc']=[f(a['mean_hh_income']),f(a['mean_hh_income_moe']),1 if a['mean_hh_income_reliability'] in('high','medium') else 0]
    m['svi']=[f(s['svi_overall']),None,1 if s['svi_overall']!='' else 0]
    m['lots']=[f(z.get('m1_lots_per_10k')),None,1]
    m['pop']=[f(z.get('pop_2020')),None,1]
    x=more[p['nta2020']]
    for k,c in (('hisp','hispanic_pct'),('blk','black_nh_pct'),('asn','asian_nh_pct'),('wht','white_nh_pct')):m[k]=[f(z.get(c)),None,1]
    for k,c in (('u18','under_18'),('o65','aged_65_plus'),('rent','renter_households')):m[k]=[f(x[c+'_pct']),f(x[c+'_pct_moe']),1 if x[c+'_reliability'] in('high','medium') else 0]
    for k,c in (('nh','net_homes_2021_2025_per_100'),('pipe','homes_permitted_per_100'),('big','pct_new_building_homes_in_50_plus_buildings'),('ch','listed_per_10k'),('chu','listed_plus_one_record_per_10k')):m[k]=[f(x[c]),None,1]
    cc={'low on both':'l','high on both':'h'}.get(x['church_count_class'],'')
    feats.append({'type':'Feature','properties':dict(id=p['nta2020'],n=p['ntaname'],b=p['boroname'],res=int(a['residential']),m=m,cc=cc),'geometry':geom(ft['geometry'],0.00012)})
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
 ('Korean church directory (kcmusa.org)','partial',sum(1 for r in rows if 'Korean church directory' in r['denomination']),'A community-kept address book of Korean churches in the United States; not a denomination\'s own list and not checked here. Names are in Korean; the family is read from the name where it states one. Entries at the address of a Korean church already shown from another list are merged, not counted here; a church listed by its denomination under an English name at another address can appear twice.'),
 ('Hispanic Pentecostal councils; independent and immigrant churches','not collected',0,'Searched for again in December 2026: no council or association of Hispanic Pentecostal churches publishes a list that can be read. Spanish-language churches on the page come from other bodies\' directories, from names on public records and from nine community boards\' lists of houses of worship. These are the churches the page shows least well.')]
data=json.dumps(dict(nta={'type':'FeatureCollection','features':feats},boro=boro,cong=C,fam=FAM,cov=cov,recall=recall,stale=stale,dirs=DIRS,single=len(single),lay=dict(json.load(open('phase4/layers_v0.json')),sch=json.load(open('phase4/schools_v0.json')),hs=json.load(open('phase4/housing_sites_v0.json')))),ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
t=open('build/preview_v2_template.html',encoding='utf-8').read()
js=open('preview/vendor/leaflet-1.9.4.js',encoding='utf-8').read().replace('</script','<\\/script');css=open('preview/vendor/leaflet-1.9.4.css',encoding='utf-8').read()
for k in ('/*LEAFLET_CSS*/','/*LEAFLET_JS*/','/*DATA*/'):assert k in t,k
nd_=sum(1 for c in C if c['ti']=='d')
sck=json.load(open('phase4/schools_check_v0.json'))
hck=json.load(open('phase4/housing_sites_check_v0.json'));_hp=round(sum(float(h['permitted']) for h in json.load(open('raw/layers/housing_db_nta.json'))));_c=lambda v:format(v,',')
import html as _h
for k,v in (('{{HDALL}}',_c(hck['done_all'])),('{{HDHOMES}}',_c(hck['done_homes'])),('{{HDSITES}}',_c(hck['done_sites'])),('{{HBIG}}',_c(hck['big'])),('{{HBIGH}}',_c(hck['big_homes'])),('{{HNONE}}',_c(hck['big_none'])),('{{HNONEH}}',_c(hck['big_none_homes'])),
    ('{{HPH}}',_c(hck['perm_homes'])),('{{HPS}}',_c(hck['perm_sites'])),('{{HCITYP}}',_c(_hp)),('{{HSTALE}}',_c(hck['perm_older'])),('{{HPALL}}',_c(hck['perm_all'])),
    ('{{HTOP}}',''.join('<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>'%(_h.escape(a).replace("'",'’'),b,_c(n),y) for a,b,n,y in hck['top_none']))):assert k in t,k;t=t.replace(k,v)
_un=list(csv.DictReader(open('phase3/unnamed_places_v2.csv',encoding='utf-8')));_ru=list(csv.DictReader(open('phase3/name_conflicts_v2.csv',encoding='utf-8')));_rb=sum(1 for _ in open('phase3/removed_rebuilt_v2.csv'))-1
_rc='phase5/website_check_v3_summary.json'
_rk=json.load(open(_rc))['page_text'] if os.path.exists(_rc) else 'Not done yet: a fresh sample of 100 record-based rows was drawn on 16 December 2026 from the rows as they now stand (phase3/website_check_sample_v3.csv in the source files), to test whether the place-or-name error has fallen below 5 in 100. The check is in progress and its result, pass or fail, will replace this line. Until then the figure above, 9 in 100, is the only measured one.'
_ld={"@context":"https://schema.org","@graph":[
 {"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"Church Maps","url":"https://churchmaps.org/"},
 {"@type":"WebPage","@id":"https://churchmaps.org/nyc/","url":"https://churchmaps.org/nyc/","name":"Map of %s New York City churches, by borough and neighbourhood"%format(len(C),','),"inLanguage":"en","dateModified":"2026-12-16","isPartOf":{"@id":"https://churchmaps.org/#site"},"about":{"@id":"https://churchmaps.org/nyc/#dataset"},
  "breadcrumb":{"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Church Maps","item":"https://churchmaps.org/"},{"@type":"ListItem","position":2,"name":"New York","item":"https://churchmaps.org/nyc/"}]}},
 {"@type":"Dataset","@id":"https://churchmaps.org/nyc/#dataset","name":"New York Churches and New York Data","alternateName":"New York City church map (churchmaps.org/nyc)","url":"https://churchmaps.org/nyc/",
  "description":"%s Christian churches in New York City with a public source: %s from denominational directories and two community directories (Chinese and Korean), and %s confirmed by two independent public records (tax roll, Buildings Department filings, IRS registrations, OpenStreetMap, community board lists). A sourced directory with stated gaps, not a census: about %d%% of the congregations counted by the 2020 U.S. Religion Census. With figures for 197 residential neighbourhoods from the 2020 census and the American Community Survey 2020-2024, Christian schools, and new housing building by building."%(format(len(C),','),format(nd_,','),format(len(C)-nd_,','),round(100*len(C)/3144)),
  "version":"1.4","dateModified":"2026-12-16","datePublished":"2026-12-12","inLanguage":"en","isAccessibleForFree":True,"license":"https://opendatacommons.org/licenses/odbl/1-0/",
  "creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},"publisher":{"@id":"https://churchmaps.org/#site"},
  "keywords":["New York City churches","church directory","church map","neighbourhoods","denominations","languages of worship","Korean churches","Chinese churches","Spanish-language churches","new housing","Christian schools","open data"],
  "spatialCoverage":{"@type":"Place","name":"New York City, New York, United States","geo":{"@type":"GeoShape","box":"40.477 -74.259 40.917 -73.700"}},"temporalCoverage":"2020/2026",
  "variableMeasured":["church name","church family","address","neighbourhood","language or community named","evidence (directory or two records)","churches shown per 10,000 residents","residents 2020","born outside the United States","net new homes 2021-2025"],
  "measurementTechnique":"Denominational and community directories merged with church lots from the tax roll, Buildings Department filings, IRS registrations and OpenStreetMap; a place with no directory entry is shown only when two independent records agree.",
  "isBasedOn":["https://github.com/Freddylaw17/nyc","https://www.usreligioncensus.org/","https://www.nyc.gov/content/planning/pages/resources/datasets/housing-database","https://www.openstreetmap.org/copyright"],
  "distribution":[{"@type":"DataDownload","name":"Churches (CSV)","encodingFormat":"text/csv","contentUrl":"https://churchmaps.org/nyc/data/nyc_churches.csv"},{"@type":"DataDownload","name":"Churches (GeoJSON)","encodingFormat":"application/geo+json","contentUrl":"https://churchmaps.org/nyc/data/nyc_churches.geojson"},
   {"@type":"DataDownload","name":"Neighbourhoods (CSV)","encodingFormat":"text/csv","contentUrl":"https://churchmaps.org/nyc/data/nyc_neighbourhoods.csv"},{"@type":"DataDownload","name":"Christian schools and seminaries (CSV)","encodingFormat":"text/csv","contentUrl":"https://churchmaps.org/nyc/data/nyc_christian_schools.csv"},
   {"@type":"DataDownload","name":"New housing sites (CSV)","encodingFormat":"text/csv","contentUrl":"https://churchmaps.org/nyc/data/nyc_new_housing_sites.csv"}]}]}
_g=[r for r in csv.DictReader(open('phase4/housing_gaps_v0.csv',encoding='utf-8')) if r['status'].startswith('c')];_gn=collections.Counter(r['nta_name'] for r in _g if r['records_reading'].startswith('no'))
assert len(_g)==hck['big_none'],(len(_g),hck['big_none'])
for k,v in (('{{GREC}}',str(sum(1 for r in _g if r['records_reading'].startswith('record')))),('{{GNONE}}',str(sum(_gn.values()))),('{{GNTA}}',', '.join('%s (%d)'%kv for kv in _gn.most_common()).replace("'",'’')),('{{G600}}',str(sum(1 for r in _g if int(r['nearest_church_shown_m'])<600)))):assert k in t,k;t=t.replace(k,v)
_gw=collections.Counter(r['web_check'] for r in _g)
_gwt=('A web search was then run for each of the %d sites (16 December 2026): for %d a named congregation was found within about 500 m that this page does not show, for %d the search found none and for %d the results were unclear. A search reads listing sites and news, so “none found” is still not proof.'%(len(_g),_gw['church found nearby'],_gw['none found'],_gw['cannot tell'])) if _gw['not checked']==0 else 'A web search for each site was begun and is not complete.'
assert '{{GWEB}}' in t;t=t.replace('{{GWEB}}',_gwt)
for k,v in (('{{JSONLD}}',json.dumps(_ld,ensure_ascii=False).replace('</','<\\/')),('{{UNN}}',str(sum(1 for u in _un if u['name_source'].startswith('no name')))),('{{RULN}}',str(len(_ru))),('{{RULOWN}}',str(sum(1 for r in _ru if r['ruling']=='owner name'))),
    ('{{RULREC}}',str(sum(1 for r in _ru if r['ruling'] in('both','record name')))),('{{RULOUT}}',str(sum(1 for r in _ru if r['ruling'] in('cannot tell','neither','not checked')))),('{{REBUILT}}',str(_rb)),('{{RECHECK}}',_rk.replace("'",'’'))):assert k in t,k;t=t.replace(k,v)
for k,v in (('{{NT}}',format(len(C),',')),('{{ND}}',format(nd_,',')),('{{NS}}',format(len(C)-nd_,',')),('{{SCAG}}',str(sck['agree'])),('{{SCBOTH}}',str(sck['both'])),('{{SCADD}}',str(sck['added'])),('{{SCMISS}}',str(sck['missing']))):assert k in t,k;t=t.replace(k,v)
out=t.replace('/*LEAFLET_CSS*/',css).replace('/*LEAFLET_JS*/',js).replace('/*DATA*/',data)
# ---- downloads (the same rows and rules as the page): data/nyc_churches.csv, data/nyc_churches.geojson, data/nyc_neighbourhoods.csv
import os;os.makedirs('data',exist_ok=True)
H=[('id','id'),('name','n'),('name_local','nl'),('family','fm'),('body','dn'),('tradition','t'),('tradition_basis','tb'),('address','a'),('zip','z'),('borough','b'),('neighbourhood','nt'),('lat','la'),('lon','lo'),('placed','p'),('language_or_community','lt'),('language_basis','lb'),('evidence','ev'),('website','w'),('source','u')]
def cell(c,k):
    v=c[k]
    if k=='lt':return '; '.join(v)
    if k=='ev':return 'official directory' if c['ti']=='d' else v
    return '' if v is None else v
with open('data/nyc_churches.csv','w',newline='',encoding='utf-8') as fh:
    w=csv.writer(fh);w.writerow([h for h,_ in H]);w.writerows([[cell(c,k) for _,k in H] for c in C])
json.dump({'type':'FeatureCollection','features':[{'type':'Feature','properties':{h:cell(c,k) for h,k in H if h not in('lat','lon')},'geometry':{'type':'Point','coordinates':[c['lo'],c['la']]}} for c in C if c['la'] is not None]},open('data/nyc_churches.geojson','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
NM=[('fb','born_outside_us_pct'),('hisp','hispanic_pct'),('blk','black_not_hispanic_pct'),('asn','asian_not_hispanic_pct'),('wht','white_not_hispanic_pct'),('u18','under_18_pct'),('o65','aged_65_plus_pct'),('pov','below_poverty_pct'),('svi','social_vulnerability_index'),('inc','mean_household_income'),('lep','limited_english_pct'),
    ('sp','spanish_home_pct'),('zh','chinese_home_pct'),('ru','russian_polish_slavic_home_pct'),('ko','korean_home_pct'),('ht','french_haitian_home_pct'),('ar','arabic_home_pct'),('rent','renter_households_pct'),('nh','net_new_homes_2021_2025_per_100_homes'),('big','new_building_homes_in_50_plus_buildings_pct'),('pipe','homes_permitted_not_complete_per_100_homes'),
    ('ch','churches_shown_per_10k'),('chu','churches_and_one_record_places_per_10k'),('lots','church_buildings_per_10k')]
with open('data/nyc_neighbourhoods.csv','w',newline='',encoding='utf-8') as fh:
    w=csv.writer(fh);w.writerow(['nta2020','neighbourhood','borough','residential','residents_2020']+[x for _,n in NM for x in (n,n+'_moe90',n+'_too_uncertain')]+['one_record_places','church_count_reading'])
    for ft in feats:
        q=ft['properties'];m=q['m'];w.writerow([q['id'],q['n'],q['b'],q['res'],m['pop'][0]]+[x for k,_ in NM for x in (m[k][0],m[k][1],'' if m[k][2] else 1)]+[q['u'],{'l':'lowest quarter on both counts','h':'highest quarter on both counts'}.get(q['cc'],'')])
open('preview/index.html','w',encoding='utf-8').write(out)
open('index.html','w',encoding='utf-8').write(out)          # the published copy: GitHub Pages serves the repository root at churchmaps.org/nyc/
print('ntas',len(feats),'boroughs',[b['properties']['n'] for b in boro],'congregations',len(C),'with point',sum(1 for c in C if c['la']),'page bytes',len(out.encode()))
print('tiers',collections.Counter(c['ti'] for c in C),'families',collections.Counter(c['g'] for c in C).most_common())
