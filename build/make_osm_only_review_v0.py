"""Phase 3, step 5: screen the OpenStreetMap Christian places that sit on no religious tax lot (phase2/osm_pofw_v0.csv,
lot_bbl empty) against the scope rules, and sort the rest. (c) OpenStreetMap contributors, ODbL 1.0.
Output: phase3/osm_only_review_v0.csv. One row per place, with the decision and the reason."""
import csv,re,math,collections,sys
sys.path.insert(0,'build');import tradition as T
R=[r for r in csv.DictReader(open('phase2/osm_pofw_v0.csv')) if not r['lot_bbl']]
S=[s for s in csv.DictReader(open('phase2/sites_v0.csv')) if s['lat']]
for s in S:s['la']=float(s['lat']);s['lo']=float(s['lon'])
STOP=set('ST SS SAINT SAINTS CHURCH OF THE AND OUR LADY ROMAN CATHOLIC PARISH EPISCOPAL PRESBYTERIAN IN AT DE LA NEW YORK INC CHAPEL FIRST HOLY IGLESIA CHUR CHRIST GOD DIOS BAPTIST PENTECOSTAL MINISTRIES CENTER'.split())
tk=lambda n:{w[:5] for w in re.sub(r"[^A-Z ]"," ",n.upper().replace("'S","").replace("’S","")).split() if w not in STOP and len(w)>=4}
GEN=re.compile(r"^(IGLESIA|CHAPEL|CHURCH|PENTECOSTAL CHURCH|IGLESIA PENTECOSTAL|CENTRO CRISTIANO|CHURCH OF GOD|IGLESIA DE DIOS|CHURCH OF CHRIST|IGLESIA DE CRISTO|APOSTOLIC CHURCH|THE HOUSE OF PRAYER|INTERNATIONAL MINISTRY|[0-9 ]+)$")
out=[]
for r in R:
    la,lo=float(r['lat']),float(r['lon']);n=r['name'].strip()
    best=None;sm=None
    for s in S:
        if abs(s['la']-la)>.004 or abs(s['lo']-lo)>.005:continue
        d=math.hypot((s['la']-la)*111320,(s['lo']-lo)*84400)
        if best is None or d<best[0]:best=(d,s)
        if d<=250 and n and tk(n)&tk(s['exempt_name']+' '+s['pluto_owner']) and (sm is None or d<sm[0]):sm=(d,s)
    g,t,b,i=T.classify(n);sc=T.scope(n)
    if not n:dec,why='cannot assess','no name in OpenStreetMap'
    elif sc:dec,why='left out',sc
    elif r['cong_id']:dec,why='already listed','matches directory congregation '+r['cong_id']+' ('+r['cong_match_rule']+')'
    elif sm:dec,why='probably an owned church already in the lot table','religious lot %s, %d m away, shares a distinctive word in the owner name'%(sm[1]['bbl'],sm[0])
    elif g in('Catholic','Episcopal & Anglican') and t in('Catholic','Mainline Protestant'):dec,why='not in its own body\'s directory','name says %s, but the %s directory lists no such congregation here: probably closed, merged, a chapel of ease, or misplaced in OpenStreetMap'%(g,g)
    elif re.search(r'\bCHAPEL\b|\bSHRINE\b',n.upper()) and not re.search(r'CALVARY CHAPEL|GOSPEL CHAPEL|BIBLE CHAPEL',n.upper()):dec,why='candidate, a chapel or shrine','scope rule 4 leaves out chapels inside institutions; needs a check that it has a public Sunday service'
    elif GEN.match(n.upper()):dec,why='candidate, name too generic to match','name is a common phrase; needs address or a visit'
    else:dec,why='candidate congregation with no religious lot of its own','no religious tax lot within reach and no name match within 250 m: likely rents, shares or meets in a storefront; or the place has closed'
    out.append(dict(osm_id=r['osm_id'],name=n,fclass=r['fclass'],lat=r['lat'],lon=r['lon'],borough=r['borough'],nta2020=r['nta2020'],nta_name=r['nta_name'],
        decision=dec,reason=why,denom_group=g if dec.startswith('candidate') else '',tradition=t if dec.startswith('candidate') else '',tradition_basis='name' if dec.startswith('candidate') else '',
        nearest_religious_lot=best[1]['bbl'] if best else '',nearest_religious_lot_m=round(best[0]) if best else '',status='in OpenStreetMap only; not checked on the street; date of the OpenStreetMap entry unknown'))
w=csv.DictWriter(open('phase3/osm_only_review_v0.csv','w',newline='',encoding='utf-8'),fieldnames=list(out[0]));w.writeheader();w.writerows(out)
C=collections.Counter;print(len(out),C(o['decision'] for o in out).most_common())
print('left out reasons',C(o['reason'][:60] for o in out if o['decision']=='left out').most_common())
cd=[o for o in out if o['decision'].startswith('candidate')]
print('candidates by borough',C(o['borough'] for o in cd).most_common());print('by tradition',C(o['tradition'].split(':')[0] for o in cd).most_common())
print('candidate distance to nearest religious lot: <100 m',sum(1 for o in cd if o['nearest_religious_lot_m']!='' and o['nearest_religious_lot_m']<100),'100-250',sum(1 for o in cd if o['nearest_religious_lot_m']!='' and 100<=o['nearest_religious_lot_m']<250),'further or none',sum(1 for o in cd if o['nearest_religious_lot_m']=='' or o['nearest_religious_lot_m']>=250))
