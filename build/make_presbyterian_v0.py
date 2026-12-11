"""Phase 2, step 4: Presbyterian Church (U.S.A.) congregations from the Presbytery of New York City's own list
(www.nycpresbytery.org/congregations, saved in raw/directories/). Output phase2/presbyterian_v0.csv."""
import re,html,csv,collections,importlib.util,io,contextlib
spec=importlib.util.spec_from_file_location('c','build/make_catholic_v0.py');c=importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()): spec.loader.exec_module(c)
S=c.S;A=collections.defaultdict(list)
for r in S:
    if r['address']:A[(c.norm(r['address']),r['zip'])].append(r)
t=open('raw/directories/nycpresbytery_congregations.html',encoding='utf-8',errors='ignore').read()
rows=[]
for p in re.findall(r'<p[^>]*>(.*?)</p>',t,flags=re.S):
    if '<strong>' not in p:continue
    # two entries run name, street and city together on one line: break after the bold name and at long runs of spaces
    p2=re.sub(r'</strong>','</strong><br>',p);p2=re.sub(r'(&nbsp;| ){6,}','<br>',p2)
    L=[re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>','',x))).strip() for x in re.split(r'<br ?/?>',p2)];L=[x for x in L if x]
    # one entry puts street and city on one line
    L=[y for x in L for y in (re.split(r'\s{2,}',x) if False else [x])]
    z=[i for i,x in enumerate(L) if re.search(r'N\.?Y\.?,? +1[01]\d{3}',x)]
    if not z or z[0]<1:continue
    i=z[0];m=re.match(r'(.*?\d.*?(?:Avenue|Street|Ave\.?|St\.?|Blvd\.?|Road|Place|Drive|Parkway))\s+(.*N\.?Y\.?,? +1[01]\d{3}.*)$',L[i])
    if i==1 and m: name,street,city=L[0],m.group(1),m.group(2)
    elif i>=2: name,street,city=' '.join(L[:i-1]),L[i-1],L[i]
    else: continue
    mm=re.match(r'^(\([^)]*\))\s*(.+)$',street)
    if mm: name,street=name+' '+mm.group(1),mm.group(2)
    zp=re.search(r'1[01]\d{3}',city).group();web=(re.findall(r'href="([^"]+)"',p) or [''])[0]
    cand=sorted(A.get((c.norm(street),zp),[]),key=lambda r:(r['bldg_class']!='M1',r['religious_exempt']!='1'));r=cand[0] if cand else None
    rule='same street address and ZIP as a religious or exempt lot'
    if not r:
        tk=lambda n:[w for w in re.sub(r'[^A-Z ]',' ',n.upper()).split() if len(w)>=4 and w not in('PRESBYTERIAN','CHURCH','FIRST','UNITED','THE','PRESB','MEMORIAL','INC','CORP')]
        pz=[q for q in S if q['zip']==zp and q['bldg_class']=='M1' and re.search(r'PRESB|PRSB|PRES\b',(q['exempt_name']+' '+q['pluto_owner']).upper())]
        hit=[q for q in pz if any(a[:4]==b[:4] for a in tk(name) for b in tk(q['exempt_name']+' '+q['pluto_owner']))]
        if len(hit)==1 or (not hit and len(pz)==1):
            r=(hit or pz)[0];rule='Presbyterian-named church lot in the same ZIP'+(' sharing a distinctive word' if hit else ' (the only one)')
    boro={'100':'Manhattan','101':'Manhattan','102':'Manhattan','103':'Staten Island','104':'Bronx','112':'Brooklyn'}.get(zp[:3],'Queens')
    rows.append(dict(diocese='Presbytery of New York City',name=name,address=street+', '+city,zip=zp,lat=r['lat'] if r else '',lon=r['lon'] if r else '',
        borough=r['borough'] if r else boro,nta2020=r['nta2020'] if r else '',nta_name=r['nta_name'] if r else '',phone='',website=web if 'facebook' not in web else '',
        mass_languages='',sunday_mass_times='',has_mass='',source_url='https://www.nycpresbytery.org/congregations',
        bbl=r['bbl'] if r else '',lot_distance_m='',lot_class=r['bldg_class'] if r else '',match_rule=rule if r else ''))
with open('phase2/presbyterian_v0.csv','w',newline='',encoding='utf-8') as fh:
    w=csv.DictWriter(fh,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
C=collections.Counter
print('entries',len(rows),C(r['borough'] for r in rows),'linked',sum(bool(r['bbl']) for r in rows),C(r['lot_class'] for r in rows).most_common(6))
adr=C(r['address'] for r in rows);print('addresses shared by 2+ congregations',[(a,n) for a,n in adr.items() if n>1])
print('unlinked',[(r['name'],r['address']) for r in rows if not r['bbl']][:12])
print('page text ZIP lines',len(re.findall(r'N\.?Y\.?,? +1[01]\d{3}',html.unescape(re.sub(r'<[^>]+>',' ',t)))))
