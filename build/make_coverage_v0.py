"""Phase 5: how the lists overlap. Lists: L tax-roll church lots (Christian-named, class M1); O OpenStreetMap Christian places
in scope; D Buildings filings that state worship use; I IRS church registrations (candidate Christian congregations);
plus the three directories. Linkage: L-O and L-D by tax lot; O-D by distance (60 m); everything with I by name within
the same ZIP code (build/linkname.py).
Outputs: phase5/coverage_v0.csv (per borough), phase5/irs_linkage_v0.csv (one row per IRS candidate), and
phase5/linkage_handcheck_sample.csv (seed 20261214; two earlier samples, seeds 20261212 and 20261213, were used to tighten the rule)."""
import csv,collections,math,random,sys
sys.path.insert(0,'build');import linkname as N,tradition as T
B=['Manhattan','Bronx','Brooklyn','Queens','Staten Island'];C=collections.Counter
rd=lambda f:list(csv.DictReader(open(f,encoding='utf-8')))
S=rd('phase2/sites_v0.csv');L=[s for s in S if s['bldg_class']=='M1' and s['faith_by_name']=='Christian (by name)'];Lb={s['bbl'] for s in L}
O=rd('phase2/osm_pofw_v0.csv');OR={r['osm_id']:r for r in rd('phase3/osm_only_review_v0.csv')}
D=[r for r in rd('phase2/dob_worship_v0.csv') if r['dob_reading']=='worship use stated in a filing']
I=[r for r in rd('phase2/irs_bmf_v0.csv') if r['candidate_congregation']=='yes']
G=rd('phase3/congregations_v1.csv')
# ---- OpenStreetMap places in scope, and their ZIP (from the nearest religious lot within 500 m)
SL=[(float(s['lat']),float(s['lon']),s['zip']) for s in S if s['lat'] and s['zip']]
def zipof(la,lo):
    b=None
    for a,o,z in SL:
        if abs(a-la)>.005 or abs(o-lo)>.006:continue
        d=math.hypot((a-la)*111320,(o-lo)*84400)
        if b is None or d<b[0]:b=(d,z)
    return b[1] if b else ''
Oin=[]
for r in O:
    if T.scope(r['name']):continue
    if not r['lot_bbl']:
        v=OR[r['osm_id']]['decision']
        if not v.startswith('candidate'):continue          # left out, already listed, probably an owned church, no name
        r['only']=1
    else:r['only']=0
    r['zip']=zipof(float(r['lat']),float(r['lon']));Oin.append(r)
Oonly=[r for r in Oin if r['only']];Olots={r['lot_bbl'] for r in Oin if r['lot_bbl']}
# ---- D: new lots (not in the lot table) near an OSM-only place
Dnew=[r for r in D if r['lot_table']=='not in the lot table'];Dl={r['bbl'] for r in D}
for r in Oonly:
    r['dob']=''
    for d in Dnew:
        if not d['lat']:continue
        if math.hypot((float(d['lat'])-float(r['lat']))*111320,(float(d['lon'])-float(r['lon']))*84400)<=60:r['dob']=d['bbl'];break
Dnew_osm={r['dob'] for r in Oonly if r['dob']}
# ---- name index by ZIP for linkage with the IRS file
idx=collections.defaultdict(list)
for s in L:idx[s['zip']].append(('L',s['bbl'],N.key(s['exempt_name']+' '+s['pluto_owner']),s['exempt_name'] or s['pluto_owner']))
for r in Oin:
    if r['name']:idx[r['zip']].append(('O',r['osm_id'],N.key(r['name']),r['name']))
for g in G:idx[g['zip']].append(('G',g['cong_id'],N.key(g['name']),g['name']))
zl={s['bbl']:s['zip'] for s in S}
for d in D:
    if d['church_owner_name'] and d['lat']:idx[zl.get(d['bbl']) or zipof(float(d['lat']),float(d['lon']))].append(('D',d['bbl'],N.key(d['church_owner_name']),d['church_owner_name']))
out=[];hitL=set();hitO=set();hitD=set();hitG=set()
for r in I:
    k=N.key(r['name']);m=[(t,i,nm) for t,i,kk,nm in idx.get(r['zip'],[]) if N.same(k,kk)]
    ts={t for t,_,_ in m}
    for t,i,_ in m:{'L':hitL,'O':hitO,'D':hitD,'G':hitG}[t].add(i)
    out.append(dict(ein=r['ein'],name=r['name'],zip=r['zip'],borough=r['borough'],ruling_year=r['ruling_year'],tradition=r['tradition'],
        on_tax_roll='yes' if 'L' in ts else '',in_openstreetmap='yes' if 'O' in ts else '',in_buildings_filings='yes' if 'D' in ts else '',in_directory='yes' if 'G' in ts else '',
        matched_names='; '.join(sorted({nm for _,_,nm in m}))[:200],lists_matched=len(ts)))
w=csv.DictWriter(open('phase5/irs_linkage_v0.csv','w',newline='',encoding='utf-8'),fieldnames=list(out[0]));w.writeheader();w.writerows(out)
print('IRS candidates',len(out),'linked to any other list',sum(1 for o in out if o['lists_matched']),C(o['lists_matched'] for o in out))
print('  by ruling decade: share linked',[(d,'%d/%d'%(sum(1 for o in out if o['ruling_year'][:3]==d and o['lists_matched']),sum(1 for o in out if o['ruling_year'][:3]==d))) for d in ('194','195','196','197','198','199','200','201','202')])
# ---- per borough table
RC={'Bronx':492,'Brooklyn':957,'Manhattan':596,'Queens':927,'Staten Island':172}
def chap(n1,n2,m):
    n=(n1+1)*(n2+1)/(m+1)-1;v=(n1+1)*(n2+1)*(n1-m)*(n2-m)/((m+1)**2*(m+2));se=math.sqrt(v);return round(n),round(n-1.96*se),round(n+1.96*se)
rows=[]
for b in B+['New York City']:
    f=(lambda x:True) if b=='New York City' else (lambda x,b=b:x['borough']==b)
    l=[s for s in L if f(s)];o=[r for r in Oin if f(r)];oo=[r for r in o if r['only']];dn=[d for d in Dnew if f(d)];i=[x for x in out if f(x)]
    dn_rec=[d for d in dn if d['last_year'] and int(d['last_year'])>=2015]
    lo=sum(1 for s in l if s['bbl'] in Olots);ld=sum(1 for s in l if s['bbl'] in Dl);li=sum(1 for s in l if s['bbl'] in hitL)
    oi=sum(1 for r in o if r['osm_id'] in hitO or (r['lot_bbl'] in hitL));od=sum(1 for r in oo if r['dob'])
    places=len(l)+len(oo)+sum(1 for d in dn_rec if d['bbl'] not in Dnew_osm)
    # Chapman, OpenStreetMap places x IRS registrations (both can hold renting congregations)
    oplaces=len({r['lot_bbl'] or r['osm_id'] for r in o});m=len({r['lot_bbl'] or r['osm_id'] for r in o if r['osm_id'] in hitO or r['lot_bbl'] in hitL})
    ch=chap(oplaces,len(i),m) if m else ('','','')
    rows.append(dict(area=b,religion_census_2020=RC.get(b,sum(RC.values())),tax_roll_church_lots=len(l),lots_also_in_osm=lo,lots_with_buildings_filing=ld,lots_matched_to_irs=li,
        osm_places_in_scope=len(o),osm_only_candidates=len(oo),osm_only_near_new_buildings_lot=od,buildings_new_lots_worship_use=len(dn),buildings_new_lots_since_2015=len(dn_rec),
        irs_candidates=len(i),irs_linked_to_any_list=sum(1 for x in i if x['lists_matched']),irs_only=sum(1 for x in i if not x['lists_matched']),
        located_places_union=places,union_pct_of_census=round(100*places/RC.get(b,sum(RC.values())))
        ));print(b,'Chapman OSM x IRS (not published; see README)',ch)
w=csv.DictWriter(open('phase5/coverage_v0.csv','w',newline='',encoding='utf-8'),fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
for r in rows:print(r)
random.seed(20261214)
lk=random.sample([o for o in out if o['lists_matched']],40);ul=random.sample([o for o in out if not o['lists_matched']],40)
w=csv.writer(open('phase5/linkage_handcheck_sample.csv','w',newline='',encoding='utf-8'));w.writerow(['kind','irs_name','zip','matched_names_or_same_zip_names'])
for o in lk:w.writerow(['linked',o['name'],o['zip'],o['matched_names']])
for o in ul:w.writerow(['not linked',o['name'],o['zip'],' | '.join(nm for _,_,_,nm in idx.get(o['zip'],[]) if N.key(o['name'])&N.key(nm)-N.WK)[:300]])
