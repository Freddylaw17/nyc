"""Phase 3, second table: a sourced directory, not a census.
Tier 1 "official directory": the 553 rows of congregations_v1.csv plus phase2/directories_v0.csv (seven more bodies), duplicates merged.
Tier 2 "two independent sources": a place of worship that no directory lists but that at least two of these four lists show:
    tax roll (Christian-named house-of-worship lot, class M1), OpenStreetMap (Christian place of worship in scope),
    IRS church registration (name match within the ZIP, build/linkname.py), Buildings filings that state worship use.
Everything seen in one list only is written to unconfirmed_places_v2.csv and is never shown as a point.
Outputs: phase3/congregations_v2.csv, phase3/unconfirmed_places_v2.csv, phase5/coverage_v2.csv."""
import os,csv,collections,math,re,sys
sys.path.insert(0,'build');import linkname as N,tradition as T
C=collections.Counter;rd=lambda f:list(csv.DictReader(open(f,encoding='utf-8')))
dist=lambda a,b,c,d:math.hypot((float(a)-float(c))*111320,(float(b)-float(d))*84400)
S=rd('phase2/sites_v0.csv');lot={s['bbl']:s for s in S}
LT={r['bbl']:r for r in rd('phase3/lots_tradition_v0.csv')}
V1=rd('phase3/congregations_v1.csv');DIR=rd('phase2/directories_v0.csv')
TR1={'Catholic':'Catholic','Episcopal':'Mainline Protestant','Presbyterian & Reformed':'Mainline Protestant'}
out=[]
for r in V1:
    r['denom_group']={'Episcopal':'Episcopal & Anglican'}.get(r['denom_group'],r['denom_group'])
    out.append(dict(r,tradition={'Episcopal & Anglican':'Mainline Protestant'}.get(r['denom_group']) or TR1[r['denom_group']],tradition_basis='directory',tier='official directory',evidence=r['source'],n_sources=1,also_listed_by='',name_source='directory'))
# ---- 1. add the new directories; merge a row that repeats a congregation already in the table
def grid(rows):
    g=collections.defaultdict(list)
    for r in rows:
        if r['lat']:g[(round(float(r['lat'])/.002),round(float(r['lon'])/.002))].append(r)
    return g
def nearby(g,la,lo,m):
    if not la:return
    k=(round(float(la)/.002),round(float(lo)/.002))
    for i in (-1,0,1):
        for j in (-1,0,1):
            for r in g.get((k[0]+i,k[1]+j),[]):
                if dist(la,lo,r['lat'],r['lon'])<=m:yield r
KEY=lambda nm:N.key(re.sub(r'C ?& ?MA|\\bACYM\\b|\\bSDA\\b','',nm,flags=re.I))   # body initials in a name are not a distinctive word
merged=[];n=len(out)
for r in DIR:
    k=KEY(r['name']);dup=None
    for o in out:
        if o['denom_group']!=r['denom_group'] and not({o['denom_group'],r['denom_group']}<={'Presbyterian & Reformed','Lutheran','Baptist','Methodist','Episcopal & Anglican'}) and 'community-kept' not in r['body']:continue   # a community list gives no family, so the name and place decide
        if not N.same(k,KEY(o['name'])):continue
        if (r['bbl'] and o['site_bbl']==r['bbl']) or (r['lat'] and o['lat'] and dist(r['lat'],r['lon'],o['lat'],o['lon'])<=100) or (not r['lat'] and o['zip']==r['zip']):dup=o;break
    if dup:
        if r.get('name_local') and not dup.get('name_local'):dup['name_local']=r['name_local']
        if r['languages']:dup['languages']='; '.join(dict.fromkeys([x for x in (dup['languages']+'; '+r['languages']).split('; ') if x]))
        if r['body'] not in dup['denomination']:dup['also_listed_by']='; '.join(x for x in (dup['also_listed_by'],r['body']) if x)
        merged.append((r['name'],r['body'],dup['name'],dup['denomination']));continue
    n+=1
    out.append(dict(cong_id='C%05d'%n,name=r['name'],denom_group=r['denom_group'],denomination=r['body'],denom_basis='directory',address=r['address'],zip=r['zip'],borough=r['borough'],
        nta2020=r['nta2020'],nta_name=r['nta_name'],lat=r['lat'],lon=r['lon'],location_precision='building' if r['lot_class']=='M1' else 'address' if r['lat'] else 'zip',
        site_bbl=r['bbl'],site_match_rule=r['match_rule'],languages=r['languages'],services=r['services'],phone=r['phone'],website=r['website'],verification='official_list',
        source=r['source'],source_url=r['source_url'],tradition=r['tradition'],tradition_basis='directory' if 'community-kept' not in r['body'] else 'name',tier='official directory',evidence=r['source'],n_sources=1,also_listed_by='',name_source='directory',name_local=r.get('name_local','')))
print('official directory rows',len(out),'merged as repeats',len(merged))
for m in merged:print('   repeat:',m)
claimed={o['site_bbl'] for o in out if o['site_bbl']};G1=grid(out)
# ---- 2. the four lists
L=[s for s in S if s['bldg_class']=='M1' and s['faith_by_name']=='Christian (by name)'];Lb={s['bbl'] for s in L}
O=rd('phase2/osm_pofw_v0.csv');OR={r['osm_id']:r for r in rd('phase3/osm_only_review_v0.csv')}
DOB=rd('phase2/dob_worship_v0.csv');Dw=[d for d in DOB if d['dob_reading']=='worship use stated in a filing']
removed={d['bbl'] for d in DOB if d['dob_reading'].startswith('church removed')}
I=[r for r in rd('phase2/irs_bmf_v0.csv') if r['candidate_congregation']=='yes']
UN={r['bbl']:r for r in rd('phase3/unclaimed_lots_v1.csv')}
SL=[(float(s['lat']),float(s['lon']),s['zip']) for s in S if s['lat'] and s['zip']]
def zipof(la,lo):
    b=None
    for a,o,z in SL:
        if abs(a-la)>.005 or abs(o-lo)>.006:continue
        d=math.hypot((a-la)*111320,(o-lo)*84400)
        if b is None or d<b[0]:b=(d,z)
    return b[1] if b else ''
osm_on=collections.defaultdict(list);Oonly=[]
for r in O:
    if T.scope(r['name']):continue
    if r['lot_bbl']:osm_on[r['lot_bbl']].append(r)
    elif OR[r['osm_id']]['decision'].startswith('candidate'):r['zip']=zipof(float(r['lat']),float(r['lon']));Oonly.append(r)
Dlot={d['bbl'] for d in Dw}
Dnew=[d for d in Dw if d['lot_table']=='not in the lot table' and d['lat'] and d['last_year'] and int(d['last_year'])>=2015 and d['bbl'] not in removed]
for d in Dnew:d['zip']=zipof(float(d['lat']),float(d['lon']))
# IRS names by ZIP
idx=collections.defaultdict(list)
for s in L:idx[s['zip']].append(('L',s['bbl'],N.key(s['exempt_name']+' '+s['pluto_owner'])))
for r in Oonly:
    if r['name']:idx[r['zip']].append(('O',r['osm_id'],N.key(r['name'])))
for d in Dnew:
    if d['church_owner_name']:idx[d['zip']].append(('D',d['bbl'],N.key(d['church_owner_name'])))
irs=collections.defaultdict(list)
for r in I:
    k=N.key(r['name'])
    for t,i,kk in idx.get(r['zip'],[]):
        if N.same(k,kk):irs[(t,i)].append(r)
def nice(nm):
    nm=re.sub(r'\s+',' ',nm).strip().title()
    for a,b in ((" Of "," of "),(" The "," the "),(" And "," and "),("'S","'s"),(" De "," de "),(" In "," in "),(" R C "," R.C. "),(" Rc "," R.C. "),(" Ch "," Church ")):nm=nm.replace(a,b)
    nm=re.sub(r' (Ch|Chur|Chrch)$',' Church',nm)
    nm=re.sub(r'(\d)(St|Nd|Rd|Th)\b',lambda m:m.group(1)+m.group(2).lower(),nm);nm=re.sub(r'\b(Llc|Inc|Ny|Nyc|Ame|Sda|Umc|Rc|Pe)\b',lambda m:m.group(1).upper(),nm)
    return nm
def trad(name,irsrows):
    """Family and tradition. The name decides when it names a family; an IRS group ruling is used only when the name does not
    (a hand reading of 100 rows found group rulings of a different, similarly named body overriding a plain 'Baptist' name)."""
    n=name.upper()
    if re.search(r'BAPTIST|BAUTISTA',n) and not re.search(r'PENTE|HOLINESS|SANTIDAD|FULL GOSPEL',n):n=re.sub(r'TABERNAC\w*|DELIVERANCE|MIRACLE|REVIVAL|TEMPLE','',n)
    g,t,b,_=T.classify(n)
    if g in('','Independent evangelical','Independent – affiliation not stated'):
        for x in irsrows:
            if x['tradition_basis']=='IRS group ruling' and x['tradition']:return x['denom_group'],x['tradition'],'IRS group ruling'
    return g,t,'name'
CHW=r'CHURCH|\\bCH\\b|IGLESIA|EGLISE|TEMPLE|TABERNAC|CHAPEL|MISSION|MINISTR|ASSEMBL|CATHEDRAL|GOSPEL|BAPT|METHOD|LUTH|PRESB|PENTE|ADVENT|CHRIST|GOD|ST\\b|SAINT|HOLY|FAITH|ORTHODOX|CONGREG'
def own(s):
    c=[x for x in (s['exempt_name'],s['pluto_owner']) if x.strip()]
    good=[x for x in c if re.search(CHW,x.upper()) and not re.search(r'\\bL\\.?L\\.?C\\b|REALTY|HOLDINGS',x.upper())]
    return nice(good[0]) if good else 'Church at '+re.sub(r'\\s+',' ',s['address']).title()+' (owner on the tax roll is a company)'
places=[];single=[]
def place(name,name_source,borough,nta2020,nta_name,lat,lon,zp,address,bbl,prec,ev,irsrows):
    for o in nearby(G1,lat,lon,80):          # a directory row stands here under the same name: already listed
        if N.same(N.key(name),N.key(o['name'])):return 'listed'
    g,t,basis=trad(name,irsrows)
    if t=='Catholic' or (g=='Episcopal & Anglican' and re.search(r'EPISCOPAL',name.upper()) and not re.search(r'METHODIST|REFORMED|AFRICAN|ANGLICAN',name.upper())):
        return 'Catholic or Episcopal by name and not in its own complete directory (second, merged or closed church)'
    for o in nearby(G1,lat,lon,100):         # a directory congregation of the same family, without a lot of its own, stands within 100 m: its building
        if o['denom_group']==g and not o['site_bbl'] and g:return 'listed'
    g=g or 'Family not stated'
    row=dict(name=name,denom_group=g,denomination='',denom_basis=basis,address=address,zip=zp,borough=borough,nta2020=nta2020,nta_name=nta_name,lat=lat,lon=lon,location_precision=prec,
        site_bbl=bbl,site_match_rule='',languages='',services='',phone='',website='',verification='two_sources' if len(ev)>=2 else 'single_source',source='; '.join(ev),source_url='',
        tradition=t,tradition_basis=basis,tier='two independent sources' if len(ev)>=2 else 'one source only',evidence='; '.join(ev),n_sources=len(ev),also_listed_by='',name_source=name_source)
    (places if len(ev)>=2 else single).append(row);return 'kept'
why=C()
for s in L:
    b=s['bbl']
    if b in claimed:why['lot of a directory congregation']+=1;continue
    if LT[b]['scope_note']:why['left out by scope rule']+=1;continue
    if b in removed:why['Buildings filing shows the church removed']+=1;continue
    fam=LT[b]['denom_group']
    if b in UN and not UN[b]['reason'].startswith('Eastern-rite'):why['Catholic or Episcopal lot not in its own complete directory (second, merged or closed church)']+=1;continue
    ev=['tax roll'];on=osm_on.get(b,[]);ir=irs.get(('L',b),[])
    if on:ev.append('OpenStreetMap')
    if ir:ev.append('IRS registration')
    if b in Dlot:ev.append('Buildings filing')
    named=[o['name'] for o in on if o['name']]
    nm,src=(named[0],'OpenStreetMap') if named else (nice(ir[0]['name']),'IRS registration') if ir else (own(s),'tax roll owner name')
    why[place(nm,src,s['borough'],s['nta2020'],s['nta_name'],s['lat'],s['lon'],s['zip'],s['address'].title(),b,'building',ev,ir)]+=1
print('tax-roll church lots',len(L),dict(why))
# ---- held-out checks of the two-source rule against the official directories
def nsrc(b):return 1+bool(osm_on.get(b))+bool(irs.get(('L',b)))+(b in Dlot)
chk=[]
for fam in sorted({o['denomination'].split(' – ')[0] for o in out}):
    R=[o for o in out if o['denomination'].split(' – ')[0]==fam];found=sum(1 for o in R if o['site_bbl'] in Lb and nsrc(o['site_bbl'])>=2);one=sum(1 for o in R if o['site_bbl'] in Lb and nsrc(o['site_bbl'])==1)
    chk.append(dict(body=fam,listed_congregations=len(R),rule_would_find=found,rule_would_find_pct=round(100*found/len(R)),on_church_lot_one_source_only=one,not_on_a_church_lot=len(R)-found-one))
w=csv.DictWriter(open('phase5/two_source_rule_check_v2.csv','w',newline='',encoding='utf-8'),fieldnames=list(chk[0]));w.writeheader();w.writerows(chk)
for x in chk:print('  recall',x)
unl=[b for b in UN if b in Lb and not UN[b]['reason'].startswith('Eastern-rite')]
t2=sum(1 for b in unl if nsrc(b)>=2);cl=sum(1 for o in out if o['denom_group'] in('Catholic','Episcopal & Anglican') and o['site_bbl'] in Lb and nsrc(o['site_bbl'])>=2)
w=csv.writer(open('phase5/two_source_rule_stale_v2.csv','w',newline='',encoding='utf-8'));w.writerow(['catholic_episcopal_church_lots_with_two_sources_in_directory','not_in_directory']);w.writerow([cl,t2])
print('  staleness: Catholic and Episcopal church lots with two or more sources: in the directory',cl,'not in the directory',t2,'share not listed %.0f%%'%(100*t2/(cl+t2)))
usedD=set();why=C()
for r in Oonly:
    ev=['OpenStreetMap'];ir=irs.get(('O',r['osm_id']),[])
    if ir:ev.append('IRS registration')
    for d in Dnew:
        if dist(d['lat'],d['lon'],r['lat'],r['lon'])<=60:ev.append('Buildings filing');usedD.add(d['bbl']);break
    why[place(r['name'],'OpenStreetMap',r['borough'],r['nta2020'],r['nta_name'],r['lat'],r['lon'],r['zip'],'','', 'address',ev,ir)]+=1
print('OpenStreetMap-only candidates',len(Oonly),dict(why));why=C()
ntaof={s['bbl'][:6]:(s['nta2020'],s['nta_name']) for s in S}
import importlib.util,io,contextlib
spec=importlib.util.spec_from_file_location('c','build/make_catholic_v0.py');c=importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()): spec.loader.exec_module(c)
for d in Dnew:
    if d['bbl'] in usedD or not d['church_owner_name'] or d['scope_note']:why['merged with an OpenStreetMap place, unnamed, or out of scope']+=1;continue
    if re.match(r'^(A|B|C[0-3])',d['building_class_at_filing'] or ''):why['residential building class: treated as a home, not shown (ETHICS rule 2)']+=1;continue
    ev=['Buildings filing'];ir=irs.get(('D',d['bbl']),[])
    if ir:ev.append('IRS registration')
    pr=c.nta(float(d['lon']),float(d['lat']))
    if not pr:continue
    why[place(nice(d['church_owner_name']),'Buildings filing owner name',d['borough'],pr['nta2020'],pr['ntaname'],d['lat'],d['lon'],d['zip'],re.sub(r'\s+',' ',d['address']).title(),d['bbl'],'address',ev,ir)]+=1
print('Buildings new lots since 2015',len(Dnew),dict(why))
import hashlib                                                # place ids are stable across rebuilds: they do not depend on how many rows come before
seen_id=set()
for p in places:
    h=hashlib.sha1(('%s|%s|%s'%(p['site_bbl'],p['zip'],N.key(p['name']))).encode()).hexdigest()
    i=6
    while 'P'+h[:i].upper() in seen_id:i+=1
    p['cong_id']='P'+h[:i].upper();seen_id.add(p['cong_id'])
# ---- private suppression list (ETHICS.md section 3). The file lives outside the repository; its path is given in NYC_SUPPRESSION_FILE.
# Columns: cong_id (or name + zip), action = remove | neighbourhood. "neighbourhood" keeps the row but drops address, point, phone and website.
SUP=os.environ.get('NYC_SUPPRESSION_FILE');nsup=collections.Counter()
sup=rd('phase3/corrections_v2.csv')+(rd(SUP) if SUP and os.path.exists(SUP) else [])   # public corrections (checked errors) and the private list work the same way
if sup:
    byid={x['cong_id']:x['action'] for x in sup if x.get('cong_id')};bynz={(x['name'].strip().lower(),x['zip']):x for x in sup if x.get('name')}
    def act(r):
        x=bynz.get((r['name'].strip().lower(),r['zip']))     # exact name and ZIP; a row may limit itself to one tier
        return byid.get(r['cong_id']) or (x['action'] if x and x.get('tier','') in ('',r['tier']) else None)
    for L in (out,places):
        for r in list(L):
            a=act(r)
            if a=='remove':L.remove(r);nsup['removed']+=1
            elif a=='neighbourhood':
                r.update(address='',lat='',lon='',phone='',website='',site_bbl='',location_precision='neighbourhood');nsup['moved to neighbourhood level']+=1
print('corrections and suppression list:',dict(nsup),'private list given' if SUP else 'no private list given')
import language as LG
for r in out+places:
    r.setdefault('name_local','');t,b=LG.tags(r['name']+' '+r['name_local'],r['languages']);r['language_community']='; '.join(t);r['language_basis']=b
cols=list(dict.fromkeys(k for r in out+places for k in r))
with open('phase3/congregations_v2.csv','w',newline='',encoding='utf-8') as fh:
    w=csv.DictWriter(fh,fieldnames=cols);w.writeheader();w.writerows(out+places)
with open('phase3/unconfirmed_places_v2.csv','w',newline='',encoding='utf-8') as fh:
    w=csv.DictWriter(fh,fieldnames=['name','name_source','borough','nta2020','nta_name','evidence','denom_group','tradition']);w.writeheader()
    for p in single:w.writerow({k:p[k] for k in w.fieldnames})
# ---- 3. coverage against the 2020 Religion Census (derived borough totals only)
RC={'Bronx':492,'Brooklyn':957,'Manhattan':596,'Queens':927,'Staten Island':172};rows=[]
for b in list(RC)+['New York City']:
    f=(lambda x:True) if b=='New York City' else (lambda x,b=b:x['borough']==b)
    a=sum(1 for o in out if f(o));p=sum(1 for o in places if f(o));u=sum(1 for o in single if f(o));rc=RC.get(b,sum(RC.values()))
    rows.append(dict(area=b,religion_census_2020=rc,official_directory=a,two_independent_sources=p,shown=a+p,shown_pct_of_census=round(100*(a+p)/rc),one_source_only_not_shown=u))
w=csv.DictWriter(open('phase5/coverage_v2.csv','w',newline='',encoding='utf-8'),fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
for r in rows:print(r)
A=out+places
print('shown',len(A),'with a point',sum(1 for o in A if o['lat']))
print('tier 2 evidence',C(p['evidence'] for p in places).most_common())
print('tier 2 name source',C(p['name_source'] for p in places))
print('family',C(o['denom_group'] for o in A).most_common())
print('tradition',C(o['tradition'].split(':')[0] for o in A).most_common())
print('one source only',len(single),C(p['evidence'] for p in single))
