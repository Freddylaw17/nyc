"""Phase 3, first pass: one congregation table from the four official directories, and an account of every
house-of-worship lot with a Catholic- or Episcopal-style owner name that no directory entry claims.
Inputs: phase2/catholic_v0.csv, phase2/presbyterian_v0.csv, phase2/episcopal_v0.csv, phase2/sites_v0.csv.
Outputs: phase3/congregations_v1.csv, phase3/unclaimed_lots_v1.csv."""
import csv,re,math,collections,os
os.makedirs('phase3',exist_ok=True)
R=lambda f:list(csv.DictReader(open(f,encoding='utf-8')))
S=R('phase2/sites_v0.csv');lot={r['bbl']:r for r in S}
STOP=set('ST SS STS SAINT SAINTS CHURCH CH CHUR CHRCH CHRUCH CHURC CHU OF THE AND OUR LADY R C RC ROMAN CATHOLIC CATH PARISH P E PE EPISCOPAL EPISC PROTESTANT IN AT DE LA NY NEW YORK BKLYN BROOKLYN QUEENS BRONX INC CORP RECTOR WARDENS VESTRY VESTRYMEN CHAPEL SHRINE BASILICA CATHEDRAL MOST BLESSED HOLY MISSION ETC ETAL TRUSTEES OLD'.split())
def toks(n):
    n=re.sub(r"[^A-Z ]"," ",n.upper().replace("'S","").replace("’S",""))
    return [w for w in n.split() if w not in STOP and len(w)>=3]
def share(a,b):       # owner names are truncated and abbreviated: count a 4-letter prefix as a match
    A,B=toks(a),toks(b)
    return any(x[:4]==y[:4] for x in A for y in B)
def dist(a,b):
    try:return math.hypot((float(a['lat'])-float(b['lat']))*111320,(float(a['lon'])-float(b['lon']))*84400)
    except ValueError:return None
cath=R('phase2/catholic_v0.csv');epi=[r for r in R('phase2/episcopal_v0.csv') if r['place_type']=='Church']
ownname=lambda r:(r['exempt_name']+' '+r['pluto_owner']).upper()
isC=lambda r:r['bldg_class']=='M1' and re.search(r'\bR\.? ?C\.?\b|CATHOLIC|\bCATH\b',ownname(r))
isE=lambda r:r['bldg_class']=='M1' and re.search(r'EPISC|\bP\.? ?E\.?\b|RECTOR|VESTRY',ownname(r)) and not re.search(r'PENTE|METH|\bA\.? ?M\.? ?E|\bM\.? ?E\b|C\.? ?M\.? ?E|\bR\.? ?C\b',ownname(r))
# ---- 1. give Brooklyn entries without a lot a church lot in the same ZIP whose owner name shares a distinctive word
claimed={r['bbl'] for r in cath+epi if r['bbl']}
fixed=0
for r in cath:
    if r['bbl']:continue
    c=[s for s in S if isC(s) and s['zip']==r['zip'][:5] and s['bbl'] not in claimed and share(r['name'],ownname(s))]
    if len(c)==1:
        s=c[0];r.update(bbl=s['bbl'],lat=s['lat'],lon=s['lon'],nta2020=s['nta2020'],nta_name=s['nta_name'],borough=s['borough'],lot_class='M1',match_rule='church lot in the same ZIP whose owner name shares a distinctive word');claimed.add(s['bbl']);fixed+=1
# ---- 1b. still no lot: (i) the only unclaimed Catholic church lot on the same street in the same ZIP;
#          (ii) Queens corner lots: a Queens address '157-10 83rd Street' stands on 83rd Street at 157th Avenue, so a lot addressed
#               '82-02 157 AVENUE' is the same corner; also the same hyphenated house number on the crossing street (140-10 ... / 140-10 ...)
def street(a):
    a=re.sub(r"[^A-Z0-9 -]"," ",a.upper().split(',')[0]);w=a.split()
    num=w[0] if w and re.match(r'^\d',w[0]) else ''
    st=' '.join(w[1:] if num else w)
    st=re.sub(r'\b(\d+)(ST|ND|RD|TH)\b',r'\1',st)
    st=re.sub(r'\bAVE?\b\.?','AVENUE',st);st=re.sub(r'\bST\b\.?$','STREET',st);st=re.sub(r'\bBLVD\b','BOULEVARD',st);st=re.sub(r'\bPL\b','PLACE',st)
    return num,re.sub(r'\s+',' ',st).strip()
fixed2=0
for r in cath:
    if r['bbl']:continue
    num,st=street(r['address']);pool=[s for s in S if isC(s) and s['zip']==r['zip'][:5] and s['bbl'] not in claimed]
    c=[s for s in pool if street(s['address'])[1]==st];rule='the only unclaimed Catholic church lot on the same street in the same ZIP'
    if len(c)!=1 and '-' in num:
        a,b=num.split('-')[0],re.match(r'\d+',st)
        c=[s for s in pool if '-' in street(s['address'])[0] and (street(s['address'])[0]==num or (b and street(s['address'])[1].split()[0]==a and abs(int(street(s['address'])[0].split('-')[0])-int(b.group()))<=1))]
        rule='Queens corner lot: house number and crossing street agree'
    if len(c)==1:
        s=c[0];r.update(bbl=s['bbl'],lat=s['lat'],lon=s['lon'],nta2020=s['nta2020'],nta_name=s['nta_name'],borough=s['borough'],lot_class='M1',match_rule=rule);claimed.add(s['bbl']);fixed2+=1
print('given a lot by street rules',fixed2)
print('Brooklyn entries given a church lot by name and ZIP',fixed,'still without a lot',sum(1 for r in cath if not r['bbl']))
# ---- 2. congregation table
out=[];n=0
def add(r,group,denom,src):
    global n;n+=1
    out.append(dict(cong_id='C%05d'%n,name=r['name'],denom_group=group,denomination=denom,denom_basis='directory',
        address=r['address'],zip=r['zip'][:5],borough=r['borough'],nta2020=r['nta2020'],nta_name=r['nta_name'],lat=r['lat'],lon=r['lon'],
        location_precision='building' if r['bbl'] and r.get('lot_class')=='M1' else 'address' if r['lat'] else 'zip',
        site_bbl=r['bbl'],site_match_rule=r['match_rule'],languages=r.get('mass_languages',''),services=r.get('sunday_mass_times',''),
        phone=r['phone'],website=r.get('website',''),verification='official_list',source=src,source_url=r['source_url']))
for r in cath:add(r,'Catholic','Roman Catholic – '+r['diocese'],'directory:'+r['diocese'])
for r in epi:add(r,'Episcopal','Episcopal Church – '+r['diocese'],'directory:Episcopal Asset Map')
# one church named on the Diocese of Long Island's own deanery list (raw/directories/edli_parishes.html) but absent from the Asset Map;
# its lot is the one ACRIS shows deeded to 'The Church of St. Luke and St. Matthew' in 2019 (see phase3/lot_review_v1.csv)
_s=lot['3020100010'];claimed.add('3020100010')
add(dict(name='St. Luke & St. Matthew',address='520 Clinton Avenue',zip=_s['zip'],borough=_s['borough'],nta2020=_s['nta2020'],nta_name=_s['nta_name'],lat=_s['lat'],lon=_s['lon'],
    bbl=_s['bbl'],lot_class='M1',match_rule='owner name on the ACRIS deed and the lot address',phone='',source_url='https://www.dioceseli.org/'),
    'Episcopal','Episcopal Church – Diocese of Long Island','directory:Diocese of Long Island deanery list')
for r in R('phase2/presbyterian_v0.csv'):add(r,'Presbyterian & Reformed','Presbyterian Church (U.S.A.) – Presbytery of New York City','directory:Presbytery of New York City')
with open('phase3/congregations_v1.csv','w',newline='',encoding='utf-8') as fh:
    w=csv.DictWriter(fh,fieldnames=list(out[0]));w.writeheader();w.writerows(out)
C=collections.Counter
print('congregations',len(out),C(r['denom_group'] for r in out),C(r['location_precision'] for r in out))
print(C((r['denom_group'],r['borough']) for r in out))
dup=C(r['site_bbl'] for r in out if r['site_bbl']);print('lots claimed by 2+ congregations',[(b,v) for b,v in dup.items() if v>1][:5])
# ---- 3. unclaimed lots
EAST=r'GREEK|UKRAIN|UKRAN|BYZANT|MARONIT|MELKIT|ARMENIAN|RUTHEN|CARPATHO|ORTHODOX|SYRO|RITE|POLISH NATIONAL|OLD CATH|LIBERAL CATH'
un=[]
for s in S:
    kind='Catholic' if isC(s) else 'Episcopal' if isE(s) else None
    if not kind or s['bbl'] in claimed:continue
    pool=[r for r in out if r['denom_group']==kind and r['lat']]
    near=sorted(((dist(s,r),r) for r in pool if dist(s,r) is not None),key=lambda x:x[0])[:1]
    d,r=near[0] if near else (None,None)
    same=[(dist(s,q),q) for q in pool if share(q['name'],ownname(s)) and dist(s,q) is not None and dist(s,q)<=400]
    same.sort(key=lambda x:x[0])
    nm=s['exempt_name'] or s['pluto_owner']
    if kind=='Catholic' and re.search(EAST,ownname(s)): reason='Eastern-rite or non-Roman body: outside the two Latin dioceses'
    elif kind=='Episcopal' and re.search(r'\bR\.? ?C\b|\bRC\b',ownname(s)): reason='name rule error: Catholic owner name ending in PE'
    elif same: reason='second lot of a listed congregation (same name within 400 m)'
    elif d is not None and d<=150: reason='next to a listed congregation with a different name: second building or merged parish church'
    elif [q for q in out if q['denom_group']==kind and share(q['name'],ownname(s)) and ((q['lat'] and (dist(s,q) or 9e9)<=1500) or (not q['lat'] and q['zip']==s['zip']))]:
        q=[q for q in out if q['denom_group']==kind and share(q['name'],ownname(s)) and ((q['lat'] and (dist(s,q) or 9e9)<=1500) or (not q['lat'] and q['zip']==s['zip']))][0]
        reason='name appears in a listed parish within 1.5 km or in the same ZIP: church of a merged or multi-church parish';same=[(dist(s,q) if q['lat'] else 0,q)]
    else: reason='no listed congregation nearby: merged-parish church, closed church, or missing from the directory'
    un.append(dict(kind=kind,bbl=s['bbl'],owner_name=nm,address=s['address'],zip=s['zip'],borough=s['borough'],nta_name=s['nta_name'],religious_exempt=s['religious_exempt'],
        reason=reason,nearest_listed=(same[0][1] if same else r)['name'] if (same or r) else '',nearest_m=(round(same[0][0]) if same[0][1]['lat'] else '') if same else (round(d) if d is not None else '')))
with open('phase3/unclaimed_lots_v1.csv','w',newline='',encoding='utf-8') as fh:
    w=csv.DictWriter(fh,fieldnames=list(un[0]));w.writeheader();w.writerows(un)
print('unclaimed lots',C(u['kind'] for u in un))
for k,v in C((u['kind'],u['reason']) for u in un).most_common():print(' ',v,k)
print(C((u['borough']) for u in un if u['reason'].startswith('no listed')))
for u in [u for u in un if u['reason'].startswith('no listed')][:60]:print('  ',u['kind'][:3],u['owner_name'][:34],'|',u['address'],u['borough'],'| nearest',u['nearest_listed'][:30],u['nearest_m'])
