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
    hang=bool(re.search('[가-힣]',r['name']))
    if hang:   # a name written only in Korean cannot be compared by words: the same building, and the other row is a Korean congregation, is taken as the same church
        for o in out:
            kor=re.search('KOREA|[가-힣]',(o['name']+' '+o.get('name_local','')).upper()) or 'Korean' in o['languages'] or 'Korean' in o['denomination']
            same_place=(r['bbl'] and o['site_bbl']==r['bbl']) or (r['lat'] and o['lat'] and dist(r['lat'],r['lon'],o['lat'],o['lon'])<=30)
            if kor and same_place and (o['name']==r['name'] or (not re.search('[가-힣]',o['name']) and not o.get('_k'))):dup=o;o['_k']=1;break   # one Korean-named row per English-named row: several Korean churches can share a building
    for o in ([] if dup else out):
        if o['denom_group']!=r['denom_group'] and not({o['denom_group'],r['denom_group']}<={'Presbyterian & Reformed','Lutheran','Baptist','Methodist','Episcopal & Anglican'}) and 'community-kept' not in r['body']:continue   # a community list gives no family, so the name and place decide
        if not N.same(k,KEY(o['name'])):continue
        if (r['bbl'] and o['site_bbl']==r['bbl']) or (r['lat'] and o['lat'] and dist(r['lat'],r['lon'],o['lat'],o['lon'])<=100) or (not r['lat'] and o['zip']==r['zip']):dup=o;break
    if dup:
        if r.get('name_local') and not dup.get('name_local') and not hang:dup['name_local']=r['name_local']
        if r['languages']:dup['languages']='; '.join(dict.fromkeys([x for x in (dup['languages']+'; '+r['languages']).split('; ') if x]))
        if r['body'] not in dup['denomination']:dup['also_listed_by']='; '.join(x for x in (dup['also_listed_by'],r['body']) if x)
        merged.append((r['name'],r['body'],dup['name'],dup['denomination']));continue
    n+=1
    out.append(dict(cong_id='C%05d'%n,name=r['name'],denom_group=r['denom_group'],denomination=r['body'],denom_basis='directory',address=r['address'],zip=r['zip'],borough=r['borough'],
        nta2020=r['nta2020'],nta_name=r['nta_name'],lat=r['lat'],lon=r['lon'],location_precision='building' if r['lot_class']=='M1' else 'address' if r['lat'] else 'zip',
        site_bbl=r['bbl'],site_match_rule=r['match_rule'],languages=r['languages'],services=r['services'],phone=r['phone'],website=r['website'],verification='official_list',
        source=r['source'],source_url=r['source_url'],tradition=r['tradition'],tradition_basis='directory' if 'community-kept' not in r['body'] else 'name',tier='official directory',evidence=r['source'],n_sources=1,also_listed_by='',name_source='directory',name_local=r.get('name_local','')))
for o in out:o.pop('_k',None)
print('official directory rows',len(out),'merged as repeats',len(merged))
for m in merged:print('   repeat:',m)
claimed={o['site_bbl'] for o in out if o['site_bbl']};G1=grid(out)
# ---- 2. the four lists
L=[s for s in S if s['bldg_class']=='M1' and s['faith_by_name']=='Christian (by name)'];Lb={s['bbl'] for s in L}
O=rd('phase2/osm_pofw_v0.csv');OR={r['osm_id']:r for r in rd('phase3/osm_only_review_v0.csv')}
DOB=rd('phase2/dob_worship_v0.csv');Dw=[d for d in DOB if d['dob_reading']=='worship use stated in a filing']
removed={d['bbl'] for d in DOB if d['dob_reading'].startswith('church removed')}
# second record of removal: the city planning job file (Housing Database). A new residential building, or a conversion to three or more homes,
# permitted on the lot since 2015 means the church building is going or gone; a congregation that moved back in afterwards would be in a directory.
import json
rebuilt={}
if os.path.exists('raw/housing/housing_db_projects.json'):
    for j in json.load(open('raw/housing/housing_db_projects.json')):
        yr=int(j.get('permityear') or 0);h=float(j.get('classaprop') or 0)
        if yr>=2015 and (j['job_type']=='Demolition' or (j['job_type']=='New Building' and h>=3) or (j['job_type']=='Alteration' and h>=3 and str(j.get('occ_prop','')).startswith('Residential'))):
            rebuilt[str(j['bbl']).split('.')[0]]='%s permitted %d (%d homes)'%(j['job_type'].lower(),yr,h)
print('lots with a new building, demolition or conversion to homes since 2015 (planning job file)',len(rebuilt))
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
CHW=r'CHURCH|\bCH\b|IGLESIA|EGLISE|TEMPLE|TEMPLO|TABERNAC|CHAPEL|MISSION|MINIST|ASSEMBL|ASAMBLEA|CATHEDRAL|GOSPEL|BAPT|METHOD|LUTH|PRESB|PENTE|ADVENT|CHRIST|CRIST|GOD|DIOS|ST\b|SAINT|HOLY|FAITH|ORTHODOX|CONGREG|FELLOWSHIP|WORSHIP|APOSTOL|EVANGEL|BIBLE'
# an owner that is a regional or national body, not a congregation: its name is never used as the church's name
BODY=r'\bCONF(ERENCE)?\b|CONF\.|DIOCES|SYNOD|PRESBYTERY|\bDISTRICT\b|ASSOCIATION|\bASSN\b|CONVENTION|\bCORP\.? OF\b|\bBOARD\b|MISSIONS\b|MISSIONARY SOC|CHURCH EXTENSION|EXTENSION SOC|SALVATION ARMY|\bCOUNCIL\b|CONCILIO|HEADQUARTERS|CITY MISSION|FEDERATION|\bSOCIETY FOR\b|\bGENERAL ASSEMBLY\b|\bUNION\b.*\bCONF'
def ownraw(s):
    """The owner's name on the tax roll. The city's lot file (PLUTO) gives the current owner; its name is cut into a 40-character field plus a
    continuation, which is joined back. The exemption file's name is older and shorter, so it is the fallback."""
    e,p=s['exempt_name'].strip(),s['pluto_owner'].strip()
    if p and len(p)>41 and p[40]==' ' and (len(e)!=40 or p[:40]==e):p=p[:40]+p[41:]
    return [x for x in (p,e) if x]
# words seen in names that people wrote out in full (directories, OpenStreetMap, IRS): an owner name is "readable" only if every word of it is one of these
VOC=set()
for _f,_c in (('phase2/directories_v0.csv','name'),('phase3/congregations_v1.csv','name')):
    for _r in rd(_f):VOC.update(re.findall(r"[A-Z]+",_r[_c].upper().replace("'",'')))
def vocab_add(names):
    for n in names:VOC.update(re.findall(r"[A-Z]+",(n or '').upper().replace("'",'')))
vocab_add(o['name'] for o in O)
SKIP={'INC','THE','OF','AND','IN','CORP','INCORPORATED','TRUSTEES','TRS','NY','NYC','A','AT','FOR','DE','LA','EL','DEL','LOS','LAS','Y','EN'}
NOTCH=r'\bL\.?L\.?C\b|REALTY|HOLDINGS|HOUSING|\bHDFC\b|DEVELOPMENT|\bL\.?P\b|ASSOCIATES'
def ownname(s):
    """(name, kind): kind 'congregation' when the owner's name reads as a full church name, 'body' when it is a regional or national body,
    'unreadable' when it is cut short, run together or abbreviated, '' when the owner is not a church at all."""
    kinds=[]
    for x in ownraw(s):
        u=x.upper()
        if not re.search(CHW,u) or re.search(NOTCH,u):kinds.append('');continue
        if re.search(BODY,u):kinds.append('body');continue
        w=u.split()
        if len(u)>=50 and len(w)>3:                      # cut at the field's end: drop the broken last word and any dangling small words
            w=w[:-1]
            while w and w[-1] in('OF','THE','OUR','IN','AND','DE','LA','&','FOR','AT'):w=w[:-1]
        u2=re.sub(r'[,.]? ?\b(INC|INCORPORATED|CORP|CORPORATION)\b\.?$','',' '.join(w)).strip(' ,')
        toks=[t for t in re.findall(r"[A-Z]+",u2.replace("'",'')) if t not in SKIP]
        if len(toks)<2 or '/' in u2 or any(t not in VOC for t in toks) or re.search(r'\b(OF|THE|IN|AND|DE|FOR)$',u2):kinds.append('unreadable');continue
        return nice(u2),'congregation'
    return None,('body' if 'body' in kinds else 'unreadable' if 'unreadable' in kinds else '')
SPEC=lambda g:g and g not in('Family not stated','Independent evangelical','Independent – affiliation not stated','Other Trinitarian')
def differs(a,b):
    """Two names on one lot that cannot be the same body: no shared distinctive word, and the two name different church families (one of them a specific family)."""
    if N.same(N.key(a),N.key(b)):return False
    ga,gb=T.classify(a.upper())[0],T.classify(b.upper())[0]
    return bool((SPEC(ga) or SPEC(gb)) and ga!=gb)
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
why=C();conflicts=[];unnamed=[];gone=[]
RUL={r['bbl']:r for r in rd('phase3/name_rulings_v2.csv')} if os.path.exists('phase3/name_rulings_v2.csv') else {}
for s in L:
    b=s['bbl']
    if b in claimed:why['lot of a directory congregation']+=1;continue
    if LT[b]['scope_note']:why['left out by scope rule']+=1;continue
    if b in removed:why['Buildings filing shows the church removed']+=1;continue
    if b in rebuilt and RUL.get(b,{}).get('ruling')!='church still there':why['planning job file shows the lot rebuilt or converted to homes']+=1;gone.append(dict(bbl=b,address=s['address'].title(),borough=s['borough'],record=rebuilt[b]));continue
    fam=LT[b]['denom_group']
    if b in UN and not UN[b]['reason'].startswith('Eastern-rite'):why['Catholic or Episcopal lot not in its own complete directory (second, merged or closed church)']+=1;continue
    ev=['tax roll'];on=osm_on.get(b,[]);ir=irs.get(('L',b),[])
    if on:ev.append('OpenStreetMap')
    if ir:ev.append('IRS registration')
    if b in Dlot:ev.append('Buildings filing')
    named=[o['name'] for o in on if o['name']]
    onm,okind=ownname(s)
    nm,src=(named[0],'OpenStreetMap') if named else (nice(ir[0]['name']),'IRS registration') if ir else (None,'')
    if onm and nm and differs(nm,onm):        # the owner is a congregation under another name and family: which name is current cannot be told from records, so each case is checked by hand (phase3/name_rulings_v2.csv)
        rl=RUL.get(b,{})
        conflicts.append(dict(bbl=b,address=s['address'].title(),borough=s['borough'],name_from_record=nm,record=src,owner_name=onm,ruling=rl.get('ruling','not checked')))
        ru=rl.get('ruling','cannot tell')
        if ru=='owner name':nm,src=(rl.get('current_name') or onm),'tax roll owner name'
        elif ru in('both','record name'):nm=rl.get('current_name') or nm
        else:   # neither name found in use, or the question could not be settled: a church is on record here, but under which name is unknown, so no point is shown
            why['two records, names in conflict and not settled by a check: counted, not shown']+=1
            unnamed.append(dict(name=nm+' / '+onm,name_source='names in conflict ('+ru+')',borough=s['borough'],nta2020=s['nta2020'],nta_name=s['nta_name'],lat=s['lat'],lon=s['lon'],evidence='; '.join(ev),denom_group='Family not stated',tradition=''));continue
    elif not nm and onm:nm,src=onm,'tax roll owner name'
    elif not nm and okind=='unreadable':nm,src=nice([x for x in ownraw(s) if re.search(CHW,x.upper()) and not re.search(NOTCH,x.upper()) and not re.search(BODY,x.upper())][0]),'tax roll owner name'   # abbreviated on the roll; shown as written
    if not nm:                                # two records say a church is here, but the owner is a company or a regional body and no other record names it: counted, not shown
        unnamed.append(dict(name='Church at '+re.sub(r'\s+',' ',s['address']).title(),name_source='no name on record ('+({'body':'owner is a regional or national body','':'owner is a company'}[okind])+')',
            borough=s['borough'],nta2020=s['nta2020'],nta_name=s['nta_name'],lat=s['lat'],lon=s['lon'],evidence='; '.join(ev),denom_group=LT[b]['denom_group'] or 'Family not stated',tradition=''));why['two records but no name: counted, not shown']+=1;continue
    if T.scope(nm) or re.search(BODY,nm.upper()) and src=='tax roll owner name':why['left out by scope rule']+=1;continue   # the owner name read from the lot file can be a body the scope rules leave out
    r_=place(nm,src,s['borough'],s['nta2020'],s['nta_name'],s['lat'],s['lon'],s['zip'],s['address'].title(),b,'building',ev,ir);why[r_]+=1
    if r_=='kept' and onm is None and okind=='body' or (r_=='kept' and src!='tax roll owner name'):   # the name names no family: the owner's name may (e.g. "Zion Church" owned by "African Meth Epis Zion")
        p_=(places if len(ev)>=2 else single)[-1]
        if p_['denom_group'] in('Family not stated','Independent evangelical','Independent – affiliation not stated') and ownraw(s):
            g2,t2,_b,_x=T.classify(ownraw(s)[0].upper())
            if g2 and g2 not in('Independent evangelical','Independent – affiliation not stated') and t2!='Catholic':p_['denom_group'],p_['tradition'],p_['denom_basis'],p_['tradition_basis']=g2,t2,'tax roll owner name','tax roll owner name'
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
# ---- fifth record: community board lists (raw/community_boards/pairs_v0.json, build/make_cb_pairs.py). A place seen in one list only, whose
# address and name a board's list also gives, has two records and is shown. The lists never add a church on their own (several are years old).
def adk(a):
    a=re.sub(r"[.,']",'',a.upper());m=re.match(r'^(\d+)(?:-(\d+))?[A-Z]?\s+(.*)$',a)
    if not m:return None
    st=re.sub(r'\b(\d+)(ST|ND|RD|TH)\b',r'\1',m.group(3))
    for p,w in ((r'\bSTREET\b','ST'),(r'\bAVENUE\b','AVE'),(r'\bBOULEVARD\b','BLVD'),(r'\bROAD\b','RD'),(r'\bPLACE\b','PL'),(r'\bPARKWAY\b','PKWY'),(r'\bDRIVE\b','DR'),(r'\bEAST\b','E'),(r'\bWEST\b','W'),(r'\bNORTH\b','N'),(r'\bSOUTH\b','S'),(r'\bSAINT\b','ST')):st=re.sub(p,w,st)
    return m.group(1)+(m.group(2) or ''),re.sub(r'\s+',' ',st).strip()
CB=collections.defaultdict(list)
if os.path.exists('raw/community_boards/pairs_v0.json'):
    for bo,bd,nm,ad in json.load(open('raw/community_boards/pairs_v0.json')):
        k=adk(ad)
        if k:CB[(bo,)+k].append((nm,bd))
ncb=0
for p in list(single):
    k=adk(p['address']) if p['address'] else None
    hit=next(((nm,bd) for nm,bd in CB.get((p['borough'],)+k,[]) if N.same(N.key(nm),N.key(p['name']))),None) if k else None
    if hit:
        single.remove(p);ev=p['evidence']+'; community board list'
        p.update(evidence=ev,source=ev,n_sources=2,verification='two_sources',tier='two independent sources');places.append(p);ncb+=1
print('one-record places confirmed by a community board list',ncb,'of',len(single)+ncb,'| board pairs',sum(len(v) for v in CB.values()))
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
with open('phase3/name_conflicts_v2.csv','w',newline='',encoding='utf-8') as fh:
    w=csv.DictWriter(fh,fieldnames=['bbl','address','borough','name_from_record','record','owner_name','ruling']);w.writeheader();w.writerows(conflicts)
with open('phase3/removed_rebuilt_v2.csv','w',newline='',encoding='utf-8') as fh:
    w=csv.DictWriter(fh,fieldnames=['bbl','address','borough','record']);w.writeheader();w.writerows(gone)
with open('phase3/unnamed_places_v2.csv','w',newline='',encoding='utf-8') as fh:
    w=csv.DictWriter(fh,fieldnames=['name','name_source','borough','nta2020','nta_name','evidence','denom_group','tradition'],extrasaction='ignore');w.writeheader();w.writerows(unnamed)
print('names in conflict',len(conflicts),C(c['ruling'] for c in conflicts),'| no readable name',len(unnamed),C(u['name_source'] for u in unnamed))
with open('phase3/unconfirmed_places_v2.csv','w',newline='',encoding='utf-8') as fh:
    w=csv.DictWriter(fh,fieldnames=['name','name_source','borough','nta2020','nta_name','evidence','denom_group','tradition']);w.writeheader()
    for p in single:w.writerow({k:p[k] for k in w.fieldnames})
    for u in unnamed:w.writerow({k:u[k] for k in w.fieldnames})   # two records but no settled name: counted with the places not shown
# the same places with their points, for checks only (build/check_housing_gaps.py): never drawn on the map
with open('phase3/unconfirmed_points_v2.csv','w',newline='',encoding='utf-8') as fh:
    w=csv.DictWriter(fh,fieldnames=['name','borough','nta2020','lat','lon','evidence','why_not_shown']);w.writeheader()
    for p in single:w.writerow(dict(name=p['name'],borough=p['borough'],nta2020=p['nta2020'],lat=p['lat'],lon=p['lon'],evidence=p['evidence'],why_not_shown='one record only'))
    for u in unnamed:w.writerow(dict(name=u['name'],borough=u['borough'],nta2020=u['nta2020'],lat=u.get('lat',''),lon=u.get('lon',''),evidence=u['evidence'],why_not_shown=u['name_source']))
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
