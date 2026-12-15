"""Phase 4, step 6: new housing, building by building, for the Layers tab and the Findings view.
Source: NYC Department of City Planning Housing Database, project-level file (raw/housing/housing_db_projects.json, see build/fetch_housing_projects.py).
A site is one Buildings job that adds 20 or more homes net: completed in 2021-2025, or with a permit issued in 2021 or later and not complete.
Smaller jobs are counted in the neighbourhood figures (build/make_nta_more_v0.py) but not drawn: most are one- and two-family houses.
For each site: churches shown within 500 m in a straight line. One-record places have no published point, so there is no upper count here:
a site with no church shown nearby may still have one the list has missed.
Outputs: phase4/housing_sites_v0.json (page), phase4/housing_sites_check_v0.json (figures quoted on the page), data/nyc_new_housing_sites.csv (download)."""
import json,csv,math,collections
J=json.load(open('raw/housing/housing_db_projects.json'))
def pts(fn):return [(float(r['lat']),float(r['lon'])) for r in csv.DictReader(open(fn,encoding='utf-8')) if r.get('lat') not in('',None)]
CH=pts('phase3/congregations_v2.csv')
def grid(P):
    g=collections.defaultdict(list)
    for la,lo in P:g[(int(la/0.005),int(lo/0.007))].append((la,lo))
    return g
GC=grid(CH)
def near(g,la,lo,m=500):
    n=0;a,b=int(la/0.005),int(lo/0.007);k=math.cos(math.radians(la))*111320
    for i in(a-1,a,a+1):
        for j in(b-1,b,b+1):
            for y,x in g.get((i,j),()):
                if math.hypot((y-la)*110540,(x-lo)*k)<=m:n+=1
    return n
BORO={'1':'Manhattan','2':'Bronx','3':'Brooklyn','4':'Queens','5':'Staten Island'}
def tidy(s):
    import re
    return re.sub(r'\\b(\\d+)(St|Nd|Rd|Th)\\b',lambda m:m.group(1)+m.group(2).lower(),re.sub(r'\\s+',' ',s).strip().title())
S=[];tot=collections.Counter();alln=collections.Counter()
for j in J:
    n=float(j.get('classanet') or 0);st=j['job_status'][:1]
    if st!='9' and '2021'<=j.get('compltyear','')<='2025':k='completed 2021-2025';yr=j['compltyear']
    elif st=='3' and j.get('permityear','')>='2021':k='permitted, not complete';yr=j['permityear']
    else:
        if st=='3':alln['older open permits']+=n
        continue
    alln[k]+=n
    if n<20 or not j.get('latitude'):continue
    la,lo=float(j['latitude']),float(j['longitude']);c=near(GC,la,lo);tot[k]+=n
    S.append(dict(job_number=j['job_number'],status=k,year=yr,work='new building' if j['job_type']=='New Building' else 'alteration',address=tidy(j.get('addressnum','')+' '+j.get('addressst','')),borough=BORO[j['boro']],nta2020=j.get('nta2020',''),
        net_homes=round(n),floors=(j.get('floorsprop') or '').replace('.0',''),churches_shown_within_500m=c,lat=round(la,5),lon=round(lo,5)))
S.sort(key=lambda r:(r['status'],-r['net_homes'],r['job_number']))
assert len({r['job_number'] for r in S})==len(S)
w=csv.DictWriter(open('data/nyc_new_housing_sites.csv','w',newline='',encoding='utf-8'),list(S[0]));w.writeheader();w.writerows(S)
json.dump([[r['lat'],r['lon'],r['address'],r['net_homes'],0 if r['status'].startswith('c') else 1,int(r['year']),1 if r['work']=='alteration' else 0,r['churches_shown_within_500m']] for r in S],open('phase4/housing_sites_v0.json','w'),separators=(',',':'))
D=[r for r in S if r['status'].startswith('c')];P=[r for r in S if not r['status'].startswith('c')]
big=[r for r in D if r['net_homes']>=100];b0=[r for r in big if r['churches_shown_within_500m']==0]
chk=dict(done_sites=len(D),done_homes=round(tot['completed 2021-2025']),done_all=round(alln['completed 2021-2025']),perm_sites=len(P),perm_homes=round(tot['permitted, not complete']),perm_all=round(alln['permitted, not complete']),perm_older=round(alln['older open permits']),
    big=len(big),big_homes=sum(r['net_homes'] for r in big),big_none=len(b0),big_none_homes=sum(r['net_homes'] for r in b0),
    top_none=[[r['address'],r['borough'],r['net_homes'],r['year']] for r in sorted(b0,key=lambda r:-r['net_homes'])[:10]])
json.dump(chk,open('phase4/housing_sites_check_v0.json','w'),indent=1)
print(json.dumps(chk,indent=1));print('share of net homes 2021-2025 in drawn sites %.0f%%'%(chk['done_homes']/chk['done_all']*100),'median churches within 500 m of a 100+ site',sorted(r['churches_shown_within_500m'] for r in big)[len(big)//2])
