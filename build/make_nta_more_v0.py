"""Phase 4, step 3: more neighbourhood measures for the Areas tab.
  age and tenure   ACS 2020-2024 tables B01001 and B25003 (raw/acs2024/, cut by build/fetch_acs_more.py), added up from tracts with the
                   same margin-of-error rules as step 1 (build/make_nta_acs_v0.py)
  new homes        NYC Department of City Planning Housing Database by 2020 NTA (NYC Open Data kyz5-72x5, raw/layers/housing_db_nta.json):
                   net homes completed in 2021-2025 and homes with a permit issued but not complete, each per 100 homes counted in the 2020 census
  church counts    listed churches (phase3/congregations_v2.csv) and one-record places (phase3/unconfirmed_places_v2.csv) per 10,000 residents:
                   a lower and an upper figure. A neighbourhood is 'low on both' when it is in the lowest quarter of residential neighbourhoods
                   on both figures, 'high on both' when in the highest quarter on both. Both figures still miss churches with no public record.
Output: phase4/nta_more_v0.csv; prints checks against the Bureau's county rows."""
import csv,json,math,collections,importlib.util,io,contextlib
sp=importlib.util.spec_from_file_location('acs0','build/make_nta_acs_v0.py')
# reuse the step 1 functions without running its output: read the source up to the table loading line
src=open('build/make_nta_acs_v0.py').read().split("T={t:load")[0];ns={};exec(src,ns)
load,em,add,prop=ns['load'],ns['em'],ns['add'],ns['prop']
T={t:load(t+'.dat') for t in ('b01001','b25003')}
U18=[3,4,5,6,27,28,29,30];O65=list(range(20,26))+list(range(44,50))
MEAS={'under_18':('b01001',U18,1),'aged_65_plus':('b01001',O65,1),'renter_households':('b25003',[3],1)}
eq=json.load(open('raw/tract_nta_equiv.json'))
def build(key):
    G=collections.defaultdict(list)
    for r in eq:G[key(r)].append(r['geoid'])
    out={}
    for g,tr in G.items():
        o={}
        for name,(t,nl,dl) in MEAS.items():
            num=add([add([em(T[t][x],n) for n in nl]) for x in tr if x in T[t]]);den=add([em(T[t][x],dl) for x in tr if x in T[t]])
            o[name]=prop(num,den);o[name+'_n']=num
        out[g]=o
    return out
nta=build(lambda r:r['ntacode']);boro=build(lambda r:r['countyfips'])
def rel(p):
    if not p or p[0]==0:return ''
    cv=p[1]/1.645/p[0]*100
    return 'high' if cv<12 else 'medium' if cv<=30 else 'low'
n0={r['nta2020']:r for r in csv.DictReader(open('phase2/nta_v0.csv'))}
for ft in json.load(open('raw/nta2020.geojson'))['features']:n0[ft['properties']['nta2020']]['borough']=ft['properties']['boroname']   # borough as in the city's NTA file, as on the map
hd={r['nta2010']:r for r in json.load(open('raw/layers/housing_db_nta.json'))}   # the field is named nta2010 but holds 2020 NTA codes
listed=collections.Counter(r['nta2020'] for r in csv.DictReader(open('phase3/congregations_v2.csv',encoding='utf-8')) if r['nta2020'])
single=collections.Counter(r['nta2020'] for r in csv.DictReader(open('phase3/unconfirmed_places_v2.csv',encoding='utf-8')) if r['nta2020'])
rows=[]
for g in sorted(nta):
    z=n0[g];o=nta[g];r=dict(nta2020=g,nta_name=z['nta_name'],borough=z['borough'],residential=int(z['residential']))
    for name in MEAS:
        p=o[name];r[name+'_pct']=round(p[0]*100,1) if p else '';r[name+'_pct_moe']=round(p[1]*100,1) if p else '';r[name+'_reliability']=rel(p)
    h=hd.get(g);u=float(h['cenunits20']) if h else 0
    done=sum(float(h['comp%d'%y]) for y in range(2021,2026)) if h else None
    r['homes_2020']=round(u) if h else '';r['net_homes_2021_2025']=round(done) if h else '';r['homes_permitted_not_complete']=round(float(h['permitted'])) if h else ''
    r['net_homes_2021_2025_per_100']=round(done/u*100,1) if u>=500 else '';r['homes_permitted_per_100']=round(float(h['permitted'])/u*100,1) if u>=500 else ''
    pop=float(z['pop_2020'] or 0);r['listed_churches']=listed[g];r['one_record_places']=single[g]
    ok=r['residential'] and pop>=2000
    r['listed_per_10k']=round(listed[g]/pop*1e4,1) if ok else '';r['listed_plus_one_record_per_10k']=round((listed[g]+single[g])/pop*1e4,1) if ok else ''
    rows.append(r)
def q(vals,p):s=sorted(vals);return s[min(len(s)-1,int(len(s)*p))]
lo=[r['listed_per_10k'] for r in rows if r['listed_per_10k']!=''];hi=[r['listed_plus_one_record_per_10k'] for r in rows if r['listed_per_10k']!='']
l25,l75,h25,h75=q(lo,.25),q(lo,.75),q(hi,.25),q(hi,.75)
for r in rows:
    a,b=r['listed_per_10k'],r['listed_plus_one_record_per_10k']
    r['church_count_class']='' if a=='' else 'low on both' if a<l25 and b<h25 else 'high on both' if a>=l75 and b>=h75 else 'between or depends on the count'
with open('phase4/nta_more_v0.csv','w',newline='') as fh:
    w=csv.DictWriter(fh,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
C={t:load('county_'+t+'.dat') for t in ('b01001','b25003')};bad=0
for cf,nm in (('005','Bronx'),('047','Brooklyn'),('061','Manhattan'),('081','Queens'),('085','Staten Island')):
    for name,(t,nl,dl) in MEAS.items():
        pub=sum(em(C[t]['36'+cf],n)[0] for n in nl);mine=boro[cf][name+'_n'][0];bad+=abs(pub-mine)>0.5
        print('  %-13s %-18s tracts %9d  published %9d'%(nm,name,mine,pub))
print('estimates differing from published:',bad)
res=[r for r in rows if r['residential']]
for name in MEAS:
    c=collections.Counter(r[name+'_reliability'] for r in res);print('  %-20s reliability high %3d medium %3d low %3d none %3d'%(name,c['high'],c['medium'],c['low'],c['']))
print('homes 2020',sum(r['homes_2020'] or 0 for r in rows),'net 2021-2025',sum(r['net_homes_2021_2025'] or 0 for r in rows),'permitted',sum(r['homes_permitted_not_complete'] or 0 for r in rows),'NTAs without housing row',sum(1 for r in rows if r['homes_2020']==''))
print('listed with NTA',sum(listed.values()),'one-record with NTA',sum(single.values()),'quartiles lower',l25,l75,'upper',h25,h75,collections.Counter(r['church_count_class'] for r in rows))
for k in ('low on both','high on both'):print(k,[(r['nta_name'],r['listed_per_10k'],r['listed_plus_one_record_per_10k']) for r in rows if r['church_count_class']==k][:40])
s=sorted([r for r in res if r['net_homes_2021_2025_per_100']!=''],key=lambda r:-r['net_homes_2021_2025_per_100']);print('new homes top',[(r['nta_name'],r['net_homes_2021_2025_per_100']) for r in s[:6]])
