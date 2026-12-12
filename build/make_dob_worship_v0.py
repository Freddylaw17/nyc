"""Phase 2, step 6: places with evidence of worship use in Department of Buildings job filings
(raw/dob/jobs_worship_bis.json 1989-2020s, raw/dob/jobs_worship_now.json 2018 onwards; fetched by build/fetch_dob_worship.py).
The City's open certificate-of-occupancy files carry no use field, so job filings are used instead: the filing's own
description of the work, and the owner's organisation name.
Output: phase2/dob_worship_v0.csv, one row per tax lot. No individuals' names: an owner name is kept only when it reads as a church.
Limits: a filing shows that a church was there in that year, not that it is there now; a church that never filed is absent."""
import json,csv,re,collections,sys,os
sys.path.insert(0,'build');import tradition as T
src=open('build/make_sites_v0.py').read();ns={'re':re}
exec(src[src.index('J=r"'):src.index('rows=[]')],ns);faith=ns['faith']
BC={'MANHATTAN':'1','BRONX':'2','BROOKLYN':'3','QUEENS':'4','STATEN ISLAND':'5'};BN={'1':'Manhattan','2':'Bronx','3':'Brooklyn','4':'Queens','5':'Staten Island'}
USE=re.compile(r"\b(CHURCH|CHURCHES|HOUSE OF WORSHIP|PLACE OF WORSHIP|HOUSE OF PRAYER|IGLESIA|WORSHIP (SPACE|HALL|AREA|ROOM|CENTER)|SANCTUARY|PARISH (HALL|HOUSE|CHURCH)|CATHEDRAL)\b")
NOTUSE=re.compile(r"CHURCH (AVE|AVENUE|ST\b|STREET|LANE|ROAD)|CATHEDRAL (CEILING|PARKWAY|PKWY|GLASS)|CHURCH ?YARD|FUNERAL|SYNAGOGUE|MOSQUE|TEMPLE|MASJID|JEWISH|ISLAMIC|BIRD SANCTUARY")
TO=re.compile(r"(CONVER[TS]\w*|CHANGE\w*( OF| IN)? (USE|OCCUPANCY)|CHANGE)\b.{0,80}?\b(TO|INTO)\b.{0,25}?\b(A )?(NEW )?(CHURCH|HOUSE OF WORSHIP|PLACE OF WORSHIP)|NEW (CHURCH|HOUSE OF WORSHIP)|ESTABLISH\w* (A )?(CHURCH|HOUSE OF WORSHIP)|LEGALIZ\w+ .{0,40}(CHURCH|HOUSE OF WORSHIP)|INSTALL CHURCH")
FROM=re.compile(r"(CONVER[TS]\w*|CHANGE\w*)( OF)?( THE)?( EXIST\w+)?( USE GROUP \w+)? (CHURCH|HOUSE OF WORSHIP|PLACE OF WORSHIP)( SPACE| BUILDING)? (TO|INTO)|DEMOLITION OF .{0,40}(CHURCH|HOUSE OF WORSHIP|PLACE OF WORSHIP)|FROM (A |AN )?(EXIST\w+ )?(CHURCH|HOUSE OF WORSHIP).{0,40}\bTO\b|FORMER(LY)? (A )?CHURCH|CHURCH (TO|INTO) (A )?(RESIDEN|DWELLING|APARTMENT|OFFICE|STORE|SCHOOL|CONDO|COMMERCIAL|COMMUNITY FACILITY|MEDICAL|DAY ?CARE|[0-9]+ FAMILY)|CONVER\w+ (OF )?(THE )?(EXIST\w+ )?CHURCH")
NOTORG=re.compile(r"\bSCHOOL\b|ACADEMY|HOSPITAL|MEDICAL|NURSING|\bHOME\b|HOUSING|\bHDFC\b|UNIVERSITY|COLLEGE|CEMETERY|FUNERAL|REALTY|\bLLC\b|ASSOCIATES|MANAGEMENT|SENIOR|CHARITIES|DAY ?CARE|CHURCH (AVE|ST)\b|PRESBYTERIAN HOSP|METHODIST HOSP|LUTHERAN MED|EPISCOPAL HEALTH|DEVELOPMENT|HOLDING|PROPERT")
ACC=re.compile(r"ACCESSORY (TO|PARKING|USE)|PARKING|CURB CUT|PARISH HOUSE|RECTORY|PARSONAGE")
def yr(s):
    m=re.search(r'(19|20)\d\d',s or '');return int(m.group()) if m else None
jobs=[]
for j in json.load(open('raw/dob/jobs_worship_bis.json')):
    b=BC.get((j.get('borough') or '').upper())
    if not b or not (j.get('block') or '').strip().isdigit() or not (j.get('lot') or '').strip().isdigit():continue
    jobs.append(dict(bbl=b+j['block'].strip().zfill(5)[-5:]+j['lot'].strip().zfill(4)[-4:],addr=((j.get('house__') or '').strip()+' '+(j.get('street_name') or '').strip()).strip(),
        year=yr(j.get('latest_action_date')) or yr(j.get('pre__filing_date')),type=j.get('job_type') or '',owner=(j.get('owner_s_business_name') or '').strip(),desc=re.sub(r'\s+',' ',j.get('job_description') or ''),
        occ=(j.get('existing_occupancy') or '')+'>'+(j.get('proposed_occupancy') or ''),lat=j.get('gis_latitude'),lon=j.get('gis_longitude'),cls=j.get('building_class') or '',sys='BIS'))
if os.path.exists('raw/dob/jobs_worship_now.json'):
    for j in json.load(open('raw/dob/jobs_worship_now.json')):
        b=BC.get((j.get('borough') or '').upper())
        if not b or not str(j.get('block') or '').strip().isdigit() or not str(j.get('lot') or '').strip().isdigit():continue
        jobs.append(dict(bbl=b+str(j['block']).strip().zfill(5)[-5:]+str(j['lot']).strip().zfill(4)[-4:],addr=((j.get('house_no') or '').strip()+' '+(j.get('street_name') or '').strip()).strip(),
            year=yr(j.get('filing_date')),type=j.get('job_type') or '',owner=(j.get('owner_s_business_name') or '').strip(),desc=re.sub(r'\s+',' ',j.get('job_description') or ''),occ='',lat=j.get('latitude'),lon=j.get('longitude'),cls='',sys='NOW'))
print('filings read',len(jobs),collections.Counter(j['sys'] for j in jobs))
S={s['bbl']:s for s in csv.DictReader(open('phase2/sites_v0.csv'))}
cg=collections.defaultdict(list)
for c in csv.DictReader(open('phase3/congregations_v1.csv')):
    if c['site_bbl']:cg[c['site_bbl']].append(c['cong_id'])
osm=collections.Counter(r['lot_bbl'] for r in csv.DictReader(open('phase2/osm_pofw_v0.csv')) if r['lot_bbl'])
L=collections.defaultdict(list)
for j in jobs:L[j['bbl']].append(j)
rows=[]
for b,js in L.items():
    use=[j for j in js if USE.search(j['desc'].upper()) and not NOTUSE.search(j['desc'].upper())]
    own=[j for j in js if j['owner'] and faith(j['owner'])=='Christian (by name)' and not NOTORG.search(j['owner'].upper())]
    if not use and not own:continue
    to=[j for j in use if TO.search(j['desc'].upper()) and not FROM.search(j['desc'].upper())];fr=[j for j in use if FROM.search(j['desc'].upper())]
    dm=[j for j in js if j['type']=='DM' and (j in use or j in own)]
    acc=[j for j in use if ACC.search(j['desc'].upper())]
    ys=[j['year'] for j in use+own if j['year']];names=collections.Counter(j['owner'].upper() for j in own)
    nm=names.most_common(1)[0][0] if names else ''
    s=S.get(b);ev=[j for j in (use+own) if j['year']];last=max(ev,key=lambda j:j['year']) if ev else (use+own)[0]
    if s and s['bldg_class']=='M1':st='known church building (class M1 in the lot table)'
    elif s:st='known religious lot, not a church building class'
    else:st='not in the lot table'
    g,t,body,rid=T.classify(nm) if nm else ('','','','')
    rows.append(dict(bbl=b,borough=BN[b[0]],address=last['addr'],lat=last['lat'] or (s['lat'] if s else ''),lon=last['lon'] or (s['lon'] if s else ''),
        evidence='both' if use and own else ('work described as on a church' if use else 'owner is a church'),filings=len(set(id(j) for j in use+own)),first_year=min(ys) if ys else '',last_year=max(ys) if ys else '',
        church_owner_name=nm,scope_note=T.scope(nm) if nm else '',denom_group=g,tradition=t,tradition_basis='name' if nm else '',
        became_church_year=max([j['year'] for j in to if j['year']],default=''),church_converted_away_year=max([j['year'] for j in fr if j['year']],default=''),demolition_filed_year=max([j['year'] for j in dm if j['year']],default=''),only_accessory_work='yes' if use and len(acc)==len(use) else '',
        lot_table=st,lot_faith_by_name=s['faith_by_name'] if s else '',directory_congregations='; '.join(cg.get(b,[])),osm_features_on_lot=osm.get(b,0),building_class_at_filing=last['cls']))
rows.sort(key=lambda r:r['bbl'])
w=csv.DictWriter(open('phase2/dob_worship_v0.csv','w',newline='',encoding='utf-8'),fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
C=collections.Counter
print('lots with worship evidence',len(rows),C(r['evidence'] for r in rows));print(' lot table',C(r['lot_table'] for r in rows))
m1={b for b,s in S.items() if s['bldg_class']=='M1' and s['faith_by_name']=='Christian (by name)'};have={r['bbl'] for r in rows}
print(' Christian-named church lots with DOB worship evidence',len(m1&have),'of',len(m1))
new=[r for r in rows if r['lot_table']=='not in the lot table']
def kind(r):
    if r['evidence']=='owner is a church':return 'church-owned property, use not stated'
    if r['only_accessory_work']:return 'accessory to a church (parking, parish house)'
    gone=max([y for y in (r['church_converted_away_year'],r['demolition_filed_year']) if y!=''],default=None)
    if gone and (r['became_church_year']=='' or r['became_church_year']<=gone) and (r['last_year']=='' or r['last_year']<=gone+1):return 'church removed (converted or demolished) in %d'%gone
    return 'worship use stated in a filing'
for r in rows:r['dob_reading']=kind(r)
w=csv.DictWriter(open('phase2/dob_worship_v0.csv','w',newline='',encoding='utf-8'),fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
print(' reading, NEW lots',C(r['dob_reading'][:30] for r in new).most_common());print(' reading, known church lots',C(r['dob_reading'][:30] for r in rows if r['lot_table'].startswith('known church')).most_common())
wu=[r for r in new if r['dob_reading'].startswith('worship')]
print(' NEW with worship use stated',len(wu),C(r['borough'] for r in wu).most_common(),'last filing >=2015',sum(1 for r in wu if r['last_year']!='' and r['last_year']>=2015),'2005-14',sum(1 for r in wu if r['last_year']!='' and 2005<=r['last_year']<2015),'older',sum(1 for r in wu if r['last_year']=='' or r['last_year']<2005))
print('  with OSM feature?',sum(1 for r in wu if r['osm_features_on_lot']),'class',C(r['building_class_at_filing'][:1] for r in wu).most_common(8))
print(' NEW lots',len(new),C(r['borough'] for r in new).most_common(),C(r['evidence'] for r in new))
for lab,f in (('last filing 2015 or later',lambda r:r['last_year']!='' and r['last_year']>=2015),('2005-2014',lambda r:r['last_year']!='' and 2005<=r['last_year']<2015),('before 2005 or undated',lambda r:r['last_year']=='' or r['last_year']<2005)):
    print('   ',lab,sum(1 for r in new if f(r)))
print(' NEW with a church owner name',sum(1 for r in new if r['church_owner_name']),'tradition',C(r['tradition'].split(':')[0] for r in new if r['church_owner_name']).most_common(6))
print(' events: became church',sum(1 for r in rows if r['became_church_year']!=''),'converted away',sum(1 for r in rows if r['church_converted_away_year']!=''),'demolition',sum(1 for r in rows if r['demolition_filed_year']!=''))
print(' converted away or demolished among known church lots',sum(1 for r in rows if r['lot_table'].startswith('known church') and (r['church_converted_away_year']!='' or r['demolition_filed_year']!='')))
print(' class at filing of NEW lots',C(r['building_class_at_filing'][:1] for r in new).most_common(12))
