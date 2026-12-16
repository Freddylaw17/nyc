"""Phase 2, step 8: congregations from seven more public denominational directories.
Each body's own list is read from raw/directories/<body>/ (fetched by build/fetch_directories.py, build/fetch_lcms.js or a single
request noted in phase2/README.md). Only facts about the congregation are kept: name, address, coordinates, office phone, website,
service languages where the list gives them. Names of clergy and e-mail addresses are never written out.
Output: phase2/directories_v0.csv (one row per listed congregation inside New York City)."""
import re,html,csv,json,glob,collections,importlib.util,io,contextlib,sys,os
sys.path.insert(0,'build');import tradition as T,linkname as N
spec=importlib.util.spec_from_file_location('c','build/make_catholic_v0.py');c=importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()): spec.loader.exec_module(c)
A=collections.defaultdict(list)
for r in c.S:
    if r['address']:A[(c.norm(r['address']),r['zip'])].append(r)
NYCZIP=lambda z:re.match(r'^(10[0-4]\d\d|1100[45]|11[1-4]\d\d|116\d\d)',z or '') is not None
BORO=lambda z:{'100':'Manhattan','101':'Manhattan','102':'Manhattan','103':'Staten Island','104':'Bronx','112':'Brooklyn'}.get(z[:3],'Queens')
NOTCONG=r'\b(SCHOOL|ACADEMY|CAMP|OFFICE|CONFERENCE CENT|COMMUNITY SERVICE|BOOK CENT|SEMINARY|NURSING|DAY ?CARE|HEADQUARTERS)\b'
rows=[];skipped=collections.Counter()
LOOK=json.load(open('raw/pluto_directory_lookup.json')) if os.path.exists('raw/pluto_directory_lookup.json') else {}
EXEMPT={r['bbl'] for r in c.S if r['religious_exempt']=='1'}
def add(body,group,trad,src_name,src_url,name,street,city,zp,lat,lon,phone='',web='',langs='',times='',local=''):
    name=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>','',name or ''))).strip();zp=(zp or '').strip()[:5]
    street=re.sub(r'\s+',' ',street or '').strip()
    try:lat,lon=float(lat),float(lon)
    except (TypeError,ValueError):lat=lon=None
    if lat is not None and not(40.47<lat<40.93 and -74.27<lon<-73.68):
        if not NYCZIP(zp):skipped[body+': outside the city']+=1;return
        lat=lon=None                                            # coordinates disagree with an NYC ZIP: keep the ZIP, drop the point
    pr=c.nta(lon,lat) if lat is not None else None
    if lat is not None and not pr:skipped[body+': outside the city']+=1;return
    if lat is None and not NYCZIP(zp):skipped[body+': outside the city']+=1;return
    if re.search(NOTCONG,name.upper()) or T.scope(name):skipped[body+': not a congregation by name']+=1;return
    lot=None;rule=''
    if lat is not None:
        b=c.near(lat,lon,60)
        if b and b[2]['bldg_class']=='M1':lot=b[2];rule='house-of-worship lot within 60 m of the directory\'s own coordinates'
    if not lot and street:
        cand=sorted(A.get((c.norm(street),zp),[]),key=lambda r:(r['bldg_class']!='M1',r['religious_exempt']!='1'))
        if cand:
            lot=cand[0];rule='same street address and ZIP as a religious or exempt lot'
            if lat is None:lat,lon=float(lot['lat']),float(lot['lon']);pr=c.nta(lon,lat)
    cls=lot['bldg_class'] if lot else '';withheld=''
    if not lot and street:
        k=LOOK.get(c.norm(street.split(',')[0])+'|'+zp) or {}
        if k:
            cls=k['bldgclass'];bbl2=k['bbl']
            if lat is None and k.get('lat'):
                lat,lon=float(k['lat']),float(k['lon']);pr=c.nta(lon,lat);rule='tax lot with the same house number and street (point only)'
            if re.match(r'^(A|B|C[0-3])',cls) and bbl2 not in EXEMPT and k['how'].startswith('same house number'):   # a nearest-lot match can be the house next door: not used for this rule
                withheld='address on a residential lot with no religious exemption (ETHICS rule 2)'
        if re.search(r'(#|\bAPT\b|\bUNIT\b)\s*\d*[A-Z]?\b',street.upper()) and re.match(r'^(A|B|C|D|R|S)',cls or 'x') and not withheld and (k.get('bbl') not in EXEMPT):
            withheld='apartment or unit number in a residential building (ETHICS rule 2)'
    if withheld:
        skipped[body+': address withheld, '+withheld.split(' (')[0]]+=1;street='';lat=lon=None
    web=(web or '').strip()
    if web and not web.startswith('http'):web='http://'+web
    if re.search(r'facebook\.com|instagram\.com',web):web=''
    rows.append(dict(body=body,denom_group=group,tradition=trad,name=name,address=', '.join(x for x in (street,city,'NY '+zp) if x.strip()),zip=zp,
        lat='%.7f'%lat if lat is not None else '',lon='%.7f'%lon if lon is not None else '',
        borough=pr['boroname'] if pr else BORO(zp),nta2020=pr['nta2020'] if pr else '',nta_name=pr['ntaname'] if pr else '',
        phone=(phone or '').strip(),website=web,languages=langs,services=times,source=src_name,source_url=src_url,
        bbl=lot['bbl'] if lot else '',lot_class=cls,match_rule=rule,address_withheld=withheld,name_local=local))
D='raw/directories/'
# ---- Evangelical Lutheran Church in America, Metropolitan New York Synod (www.mnys.org/locations/)
for x in json.load(open(D+'mnys/locations.json'))['data']:
    add('Evangelical Lutheran Church in America – Metropolitan New York Synod','Lutheran','Mainline Protestant','directory:Metropolitan New York Synod (ELCA)','https://www.mnys.org/locations/',
        x['Name'],x['Address1'],x['City'],x['Zip'],x['Latitude'],x['Longitude'],x.get('Phone'),x.get('Summary') if re.match(r'^(https?://|www\.)\S+$',(x.get('Summary') or '').strip()) else '')
# ---- Lutheran Church—Missouri Synod (locator.lcms.org)
seen=set()
for f in sorted(glob.glob(D+'lcms/*.json')):
    try:res=json.load(open(f)).get('results',[])
    except ValueError:continue
    for x in res:
        if x['id'] in seen or x.get('type')!='C':continue
        seen.add(x['id']);a=x.get('preferredAddress') or {}
        if a.get('state')!='NY':continue
        sv=sorted({s['time'] for s in x.get('services',[]) if s.get('day')=='Sunday' and 'WORSHIP' in (s.get('type') or '')})
        add('Lutheran Church—Missouri Synod – '+(x.get('district') or ''),'Lutheran','Evangelical Protestant','directory:Lutheran Church—Missouri Synod locator','https://locator.lcms.org/church',
            x['name'],a.get('address1'),a.get('city'),a.get('zip'),a.get('latitude'),a.get('longitude'),(x.get('preferredPhone') or {}).get('phoneNumber'),x.get('website'),'','; '.join(sv))
# ---- Orthodox Church in America (www.oca.org/parishes/state/NY, then each parish page)
for f in sorted(glob.glob(D+'oca/parish_*.html')):
    h=open(f,encoding='utf-8',errors='ignore').read()
    t=re.sub(r'<script.*?</script>|<style.*?</style>','',h,flags=re.S);t=re.sub(r'<[^>]+>','|',t);t=re.sub(r'\s+',' ',html.unescape(t));t=re.sub(r'(\| ?)+','|',t)
    nm=re.search(r'<h1[^>]*>(.*?)</h1>',h,flags=re.S);m=re.search(r'\|Address\|([^|]+)\|([^|]+?), NY (\d{5})',t)
    if not (nm and m):skipped['Orthodox Church in America: page without a street address']+=1;continue
    dio=re.search(r'\|Diocese:\|([^|]+)\|',t);ph=re.search(r'\|Church: ([-0-9() ]{10,})',t);wb=re.search(r'\|Website: \|([^| ]+)',t)
    add('Orthodox Church in America – '+(dio.group(1).strip() if dio else ''),'Orthodox','Eastern Orthodox','directory:Orthodox Church in America','https://www.oca.org/parishes/'+os.path.basename(f)[7:-5],
        nm.group(1),m.group(1),m.group(2),m.group(3),None,None,ph.group(1) if ph else '',wb.group(1) if wb else '')
# ---- Southern Baptist Convention (churches.sbc.net)
for f in sorted(glob.glob(D+'sbc/church_*.html')):
    h=open(f,encoding='utf-8',errors='ignore').read()
    nm=re.search(r'<h1 class="heading__title[^>]*>(.*?)</h1>',h,flags=re.S);ad=re.search(r'<h3 class="heading__address">(.*?)</h3>',h,flags=re.S)
    if not (nm and ad):continue
    L=[re.sub(r'\s+',' ',html.unescape(x)).strip() for x in re.split(r'<br ?/?>',ad.group(1))];cz=re.match(r'(.*?),\s*NY\s+(\d{5})',L[-1]) if L else None
    if not cz:continue
    la=re.search(r'data-lat="([-0-9.]+)"',h);lo=re.search(r'data-lng="([-0-9.]+)"',h);ph=re.search(r'heading__phone">([-0-9() .]{10,})<',h);wb=re.search(r'heading__website"><a href="([^"]+)"',h)
    add('Southern Baptist Convention','Baptist','Evangelical Protestant','directory:Southern Baptist Convention church search','https://churches.sbc.net/church/'+os.path.basename(f)[7:-5]+'/',
        nm.group(1),L[0] if len(L)>1 else '',cz.group(1),cz.group(2),la.group(1) if la else None,lo.group(1) if lo else None,ph.group(1) if ph else '',wb.group(1) if wb else '')
# ---- Reformed Church in America (www.rca.org/find-an-rca-church/)
for x in json.load(open(D+'rca/store_search_30.json')):
    if x['state']!='NY':continue
    add('Reformed Church in America','Presbyterian & Reformed','Mainline Protestant','directory:Reformed Church in America church finder',x.get('permalink') or 'https://www.rca.org/find-an-rca-church/',
        x['store'],x['address'],x['city'],x['zip'],x['lat'],x['lng'],x.get('phone'),x.get('url'))
# ---- Christian and Missionary Alliance (cmalliance.org/churches/)
for x in json.load(open(D+'cma/churches_nearby_30.json'))['churches']:
    m=re.match(r'(.*),\s*([^,]+),\s*NY\s+(\d{5})',x.get('address') or '')
    if not m:skipped['Christian and Missionary Alliance: outside the city']+=1;continue
    add('Christian and Missionary Alliance','Holiness & Alliance','Evangelical Protestant','directory:Christian and Missionary Alliance church finder','https://cmalliance.org/churches/',
        x['name'],m.group(1),m.group(2),m.group(3),x['lat'],x['lng'],x.get('phone'),x.get('website'))
# ---- Seventh-day Adventist Church, Greater New York Conference (gnyc.org/locator/)
for x in json.load(open(D+'gnyc/churches.json')):
    if x.get('state')!='NY':continue
    if (x.get('category') or 'Church') not in('Church','Company','Group','Mission','French Congregation'):skipped['Seventh-day Adventist: '+str(x.get('category'))]+=1;continue
    nm=re.sub(r'\bSDA\b','Seventh-day Adventist',x['name']);nm=re.sub(r'\bCh\.?$','Church',nm);nm=re.sub(r'\bCo\.?$','Company',nm)
    add('Seventh-day Adventist Church – Greater New York Conference','Adventist','Evangelical Protestant','directory:Greater New York Conference of Seventh-day Adventists','https://gnyc.org/locator/',
        nm,x.get('street'),x.get('city'),x.get('zip'),x.get('lat'),x.get('lng'),x.get('phone'),x.get('website'))
# ---- Church of the Nazarene, Metro New York District (findachurch.nazarene.org, district list)
for x in json.load(open(D+'nazarene/district_metro_new_york.json')):
    L=[l.strip() for l in (x.get('location_address') or '').split('\n') if l.strip()];m=re.match(r'(.*?)\s+NY\s+(\d{5})',L[-1]) if L else None
    if not m or len(L)<2:skipped['Church of the Nazarene: outside the city or no street address']+=1;continue
    nm=x['church'] if re.search(r'(?i)church|iglesia|nazaren|eglise|église',x['church']) else x['church']+' Church of the Nazarene'
    add('Church of the Nazarene – Metro New York District','Holiness & Alliance','Evangelical Protestant','directory:Church of the Nazarene church finder','https://findachurch.nazarene.org/?advanced=1&tab=list&district=metro-new-york&districtid=33',
        nm,L[0],m.group(1),m.group(2),None,None,x.get('phone1'),x.get('website'),'; '.join(l.strip() for l in (x.get('languages') or '').split(',') if l.strip()))
# ---- Presbyterian Church in America (presbyteryportal.pcanet.org/ac/directory, New York list, then each church's page)
for x in json.load(open(D+'pca/nyc_churches.json')):
    add('Presbyterian Church in America – '+x['presbytery']+' Presbytery','Presbyterian & Reformed','Evangelical Protestant','directory:Presbyterian Church in America church directory','https://presbyteryportal.pcanet.org/ac/directory',
        x['name'],x['street'],x['city'],x['zip'],None,None,x.get('phone'),x.get('web'))
# ---- Chinese church directory (church.oursweb.net, Chinese Christian Network Development Association): a community-kept list, not a denomination's own
FAMBYNAME=[(r'BAPTIST|浸信|浸會','Baptist','Evangelical Protestant'),(r'PRESBYTERIAN|REFORMED|長老|改革宗|歸正','Presbyterian & Reformed','Cannot tell from name'),(r'LUTHERAN|信義|路德','Lutheran','Cannot tell from name'),
 (r'METHODIST|衛理|循道','Methodist','Mainline Protestant'),(r'ALLIANCE|宣道','Holiness & Alliance','Evangelical Protestant'),(r'EPISCOPAL|ANGLICAN|聖公','Episcopal & Anglican','Mainline Protestant'),
 (r'CATHOLIC|天主','Catholic','Catholic'),(r'ADVENTIST|安息日','Adventist','Evangelical Protestant'),(r'ASSEMBL(Y|IES) OF GOD|PENTECOSTAL|神召|五旬節|FULL GOSPEL|全備福音|純福音','Pentecostal','Pentecostal & Charismatic'),
 (r'NAZARENE|拿撒勒|FREE METHODIST|循理|WESLEYAN','Holiness & Alliance','Evangelical Protestant'),(r'EVANGELICAL FREE|播道','Independent evangelical','Evangelical Protestant')]
if os.path.exists(D+'oursweb/ny.json'):
    for k,x in json.load(open(D+'oursweb/ny.json',encoding='utf-8')).items():
        if x['category']!='教會':skipped['Chinese church directory: not a church (school, agency, bookshop)']+=1;continue
        if x['status']:skipped['Chinese church directory: record marked as not current']+=1;continue
        m=re.match(r'(.*?),\s*([^,]+),\s*(?:NY|New York)\.?\s+(\d{5})',x['address'] or '')
        if not m:skipped['Chinese church directory: no usable street address']+=1;continue
        en=x['name_en'].strip();zh=x['name_zh'].strip();nm=en or zh
        if re.search(r'真耶穌|TRUE JESUS|召會|LOCAL CHURCH|耶和華見證|摩門|JEHOVAH|LATTER.DAY',(en+' '+zh).upper()):skipped['Chinese church directory: left out under the scope rules']+=1;continue
        g,tr=next(((g,t) for pat,g,t in FAMBYNAME if re.search(pat,(en+' '+zh).upper())),('Family not stated','Cannot tell from name'))
        add('Chinese church directory (community-kept list; denomination not stated by the list)',g,tr,'directory:Chinese church directory (church.oursweb.net)','https://church.oursweb.net/church.php?pkey='+k,
            nm,m.group(1),m.group(2),m.group(3),x['lat'] or None,x['lon'] or None,x['phone'].split(',')[0],'','; '.join(x['languages'].split()),'',zh if en else '')
# ---- Korean church directory (kcmusa.org, Korean Christian Mission USA address book): a community-kept list, names in Korean, not a denomination's own
KFAM=[(r'장로|PRESBYTERIAN','Presbyterian & Reformed','Cannot tell from name'),(r'감리|METHODIST','Methodist','Cannot tell from name'),(r'침례|BAPTIST','Baptist','Evangelical Protestant'),
 (r'순복음|하나님의\s*성회|오순절|FULL GOSPEL|ASSEMBL','Pentecostal','Pentecostal & Charismatic'),(r'성결|나사렛|NAZARENE|HOLINESS','Holiness & Alliance','Evangelical Protestant'),(r'루터|LUTHERAN','Lutheran','Cannot tell from name'),
 (r'성공회|EPISCOPAL|ANGLICAN','Episcopal & Anglican','Mainline Protestant'),(r'성당|천주|CATHOLIC','Catholic','Catholic'),(r'안식|ADVENTIST','Adventist','Evangelical Protestant'),(r'개혁|REFORMED','Presbyterian & Reformed','Cannot tell from name')]
KAB=[(r'\bBl(vd)?\b\.?','Boulevard'),(r'\bSt\b\.?','Street'),(r'\bAve?\b\.?','Avenue'),(r'\bPl\b\.?','Place'),(r'\bRd\b\.?','Road'),(r'\bPkwy\b\.?','Parkway'),(r'\bDr\b\.?','Drive'),(r'\bCir\b\.?','Circle'),
     (r'\bTpke?\b\.?','Turnpike'),(r'\bExpy\b\.?','Expressway'),(r'\bLn\b\.?','Lane'),(r'\bCt\b\.?','Court'),(r'\bE\b\.?','East'),(r'\bW\b\.?','West'),(r'\bN\b\.?','North'),(r'\bS\b\.?','South')]
def kstreet(a):
    """The list writes streets by hand ("35-14 Parsons Bl.", "135-10 35ave 1fl"): floor and room dropped, short forms written out, so the tax-lot lookup can find the address."""
    a=re.sub(r'(?i)[\s,.]*(#|\b(suite|ste|apt|rm|room|unit|bsmt|basement)\b|\b\d+\s*(st|nd|rd|th)?\s*(fl|floor)\b|\b(fl|floor)\b).*$','',a).strip(' .,')
    a=re.sub(r'(?i)(\d)(st|nd|rd|th)\b(?=\s*\.?\s*(st|ave|rd|dr|pl|road|street|avenue|drive|place))',r'\1',a)
    a=re.sub(r'(?i)(\d)(ave|st|rd|dr|pl)\b',r'\1 \2',a)
    for p,w in KAB:a=re.sub('(?i)'+p,w,a)
    return re.sub(r'\s+',' ',re.sub(r'(?i)(\d)(st|nd|rd|th)\b',r'\1',a)).strip(' .,')
if os.path.exists(D+'kcmusa/ny.json'):
    for num,nm,ad in json.load(open(D+'kcmusa/ny.json',encoding='utf-8')):
        nm=nm.strip()
        if not re.search(r'교회|성당|CHURCH|채플|CHAPEL',nm.upper()):skipped['Korean church directory: not a church by name (mission agency, prayer house, school, shelter)']+=1;continue
        if re.search(r'기도원|신학|선교회|협의회|연합회|노회|총회|방송|신문|서점|학교|센터|재단|수양관',nm):skipped['Korean church directory: not a church by name (mission agency, prayer house, school, shelter)']+=1;continue
        if re.search(r'여호와의\s*증인|몰몬|통일교|신천지|안상홍|하나님의\s*교회 세계|구원파|JEHOVAH|LATTER.DAY',nm.upper()):skipped['Korean church directory: left out under the scope rules']+=1;continue
        m=re.match(r'\s*(.*?),\s*([^,]+),\s*(?:NY|New York)\.?,?\s*(\d{5})',ad or '')
        if not m or not re.match(r'\d',m.group(1)) or re.search(r'(?i)p\.?\s*o\.?\s*box',m.group(1)):skipped['Korean church directory: no usable street address']+=1;continue
        g,tr=next(((g,t) for pat,g,t in KFAM if re.search(pat,nm.upper())),('Family not stated','Cannot tell from name'))
        add('Korean church directory (community-kept list; denomination not stated by the list)',g,tr,'directory:Korean church directory (kcmusa.org)','https://kcmusa.org/bbs/board.php?bo_table=mn08_01&wr_id='+str(num),
            nm,kstreet(m.group(1)),m.group(2),m.group(3),None,None,'','','Korean','','')
with open('phase2/directories_v0.csv','w',newline='',encoding='utf-8') as fh:
    w=csv.DictWriter(fh,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
C=collections.Counter
print('rows',len(rows))
for k,v in C(r['body'].split(' – ')[0] for r in rows).most_common():
    R=[r for r in rows if r['body'].split(' – ')[0]==k]
    print(' %4d %-45s point %d  church lot %d  %s'%(v,k,sum(1 for r in R if r['lat']),sum(1 for r in R if r['lot_class']=='M1'),dict(C(r['borough'] for r in R))))
print('left out',dict(skipped))
