"""Phase 4, step 5: Christian schools and seminaries for the Layers tab.
  schools     New York State Education Department, Non-Public School Enrollment by Grade, 2025-26 (count day 1 October 2025):
              every non-public school that reported, with the affiliation the state records. Kept: the five boroughs, Christian affiliations.
  location    The state file has no address. Each school is matched by name and borough to the city's Facilities Database
              (non-public schools, themselves taken from the state's list of active institutions), which gives address and point.
              Two schools with the same name are told apart by school district (digits 3-4 of the state's BEDS code).
  cross-check NCES Private School Universe Survey 2023-24 (public-use file, schools that answered): the school's own answer on religious
              orientation. Used to measure agreement, to place a school the city file lacks, and to add schools the state lists as
              "Independent" that told the federal survey they are Christian (marked as such).
  seminaries  Association of Theological Schools member list (accredited schools with a campus in the five boroughs).
Inputs in raw/schools/. Outputs: phase4/schools_v0.json (for the page), data/nyc_christian_schools.csv (download). Prints counts and checks."""
import openpyxl,json,re,csv,collections,difflib
R='raw/schools/'
FAM={'ROMAN CATHOLIC - ARCHDIOCESE OF NY':('Catholic','Roman Catholic, Archdiocese of New York'),'ROMAN CATHOLIC - BROOKLYN DIOCESE':('Catholic','Roman Catholic, Diocese of Brooklyn'),
 'GREEK ORTHODOX':('Orthodox','Greek Orthodox'),'EPISCOPAL':('Protestant and other','Episcopal'),'LUTHERAN':('Protestant and other','Lutheran'),
 'SEVENTH-DAY ADVENTIST':('Protestant and other','Seventh-day Adventist'),'QUAKERS':('Protestant and other','Quaker (Friends)'),'BAPTIST':('Protestant and other','Baptist'),
 'PRESBYTERIAN':('Protestant and other','Presbyterian'),'MENNONITES':('Protestant and other','Mennonite'),
 'CHRISTIAN FUNDAMENTALIST':('Protestant and other','Christian, no denomination named (state category "Christian Fundamentalist")')}
PSS={'1':'Roman Catholic','2':'African Methodist Episcopal','4':'Assembly of God','5':'Baptist','8':'Christian, no denomination named','9':'Church of Christ','10':'Church of God',
 '11':'Church of God in Christ','12':'Church of the Nazarene','14':'Episcopal','15':'Quaker (Friends)','16':'Greek Orthodox','20':'Lutheran','21':'Lutheran','22':'Lutheran','23':'Lutheran',
 '24':'Mennonite','25':'Methodist','26':'Pentecostal','27':'Presbyterian','28':'Seventh-day Adventist'}   # 17 Islamic, 18 Jewish, 29 Other, 30 Nonsectarian are not Christian for this layer
CB={'BRONX':'Bronx','KINGS':'Brooklyn','NEW YORK':'Manhattan','QUEENS':'Queens','RICHMOND':'Staten Island'}
def norm(s):
    s=re.sub(r"[^A-Z0-9 ]"," ",s.upper().replace('&',' AND '))
    return ' '.join(re.sub(r"\b(THE|OF|SCHOOL|SCH|ACADEMY|ACAD|SAINT|ST|STS|CATHOLIC|CATH|INC)\b"," ",s).split())
def nice(s):
    s=re.sub(r'\s+',' ',s).strip();m=re.match(r'^(.*) \((The)\)$',s)
    if m:s='The '+m.group(1)
    if s.isupper():s=s.title()
    for a,b in((r"\bSt\b\.?",'St.'),(r"\bSts\b\.?",'Sts.'),(r"\bAcad\b",'Academy'),(r"\bSch\b",'School'),(r"\bElem\b",'Elementary'),(r"\bHs\b",'High School'),(r"'S\b","'s"),(r"\bOf\b",'of'),(r"\bThe\b(?!^)",'the'),(r"\bAnd\b",'and'),(r"\bIn\b",'in'),(r"\bSda\b",'SDA'),(r"\bNy\b",'NY'),(r"\bNyc\b",'NYC')):s=re.sub(a,b,s)
    return s[0].upper()+s[1:]
GR=['PREK','HALFK','FULLK','G01','G02','G03','G04','G05','G06','G07','G08','G09','G10','G11','G12'];GL=['Pre-K','K','K']+[str(i) for i in range(1,13)]
wb=openpyxl.load_workbook(R+'nysed_nonpublic_enrollment_by_grade_2025-26.xlsx',read_only=True);rows=list(wb['NonPubEnroll_byGrade'].iter_rows(values_only=True));h=rows[0]
N=[dict(zip(h,r)) for r in rows[1:] if r[1] in CB]
for n in N:
    n['pupils']=sum(int(n[c] or 0) for c in h[6:]);on=[GL[i] for i,c in enumerate(GR) if (n[c] or 0)>0]
    n['grades']=(on[0] if on[0]==on[-1] else on[0]+' to '+on[-1]) if on else ''
    n['boro']=CB[n['COUNTY']];n['k']=norm(n['SCHOOL_NAME']);n['dist']=str(int(str(n['BEDS_CODE'])[2:4]))
F=json.load(open(R+'facdb_nonpublic_schools.json'));fb=collections.defaultdict(list)
for r in F:fb[r['boro'].title()].append((norm(r['facname']),r))
P=list(csv.DictReader(open(R+'pss_2023-24_nyc.csv')));pb=collections.defaultdict(list)
for r in P:pb[CB[r['PCNTNM'].upper()]].append((norm(r['PINST']),r))
def best(k,c,th):
    sc=max(((difflib.SequenceMatcher(None,k,a).ratio(),i) for i,(a,r) in enumerate(c)),default=(0,-1))
    return c[sc[1]][1] if sc[0]>=th else None
out=[];how=collections.Counter();agree=collections.Counter();unplaced=[];dis=[]
for n in N:
    p=best(n['k'],pb[n['boro']],0.9);chn=n['AFFILIATION'] in FAM;chp=bool(p) and p['ORIENT'] in PSS
    if p:agree[('state Christian' if chn else 'state not')+' / '+('survey Christian' if chp else 'survey not')]+=1
    if not(chn or chp):continue
    if p and chn!=chp:dis.append((n['SCHOOL_NAME'],n['AFFILIATION'],p['PINST'],p['ORIENT'],p['PADDRS']))
    if chn:fam,aff=FAM[n['AFFILIATION']];src='State Education Department affiliation'
    else:
        if n['AFFILIATION']!='INDEPENDENT':continue           # the state names another faith: its record stands
        aff=PSS[p['ORIENT']];fam='Catholic' if p['ORIENT']=='1' else 'Orthodox' if p['ORIENT']=='16' else 'Protestant and other';src='State lists it as Independent; Christian by the school\'s own answer to the federal survey'
    ex=[r for a,r in fb[n['boro']] if a==n['k']]
    if len(ex)>1:
        lv='ELEMENTARY' if n['grades'].startswith(('Pre-K','K','1 ')) else ''   # two sites of one school: the lower school is the one the city files as elementary
        t=[r for r in ex if ('ELEMENTARY' in r['factype'])==bool(lv)] if len({r['factype'] for r in ex})>1 else [];d=[r for r in ex if r['schooldist']==n['dist']]
        ex,w=(t,'school level') if len(t)==1 else (d,'school district') if len(d)==1 else (ex[:1],'');how['same name, told apart by '+w if w else 'same name, first taken']+=1
    elif ex:how['exact name in city file']+=1
    f=ex[0] if ex else best(n['k'],fb[n['boro']],0.85)
    if f and not ex:how['close name in city file']+=1
    if f and f.get('latitude'):lat,lon,addr,zp,nta,nm=float(f['latitude']),float(f['longitude']),(f['address'] or '').title(),f['zipcode'],f['nta2020'],nice(f['opname'] or f['facname'])
    elif p:lat,lon,addr,zp,nta,nm=float(p['LATITUDE24']),float(p['LONGITUDE24']),p['PADDRS'].title(),p['PZIP'],'',nice(p['PINST']);how['placed from federal survey']+=1
    else:unplaced.append(n['SCHOOL_NAME']);continue
    out.append(dict(id='S'+str(n['INSTITUTION_ID']).strip()[-6:],name=nm,kind='School',group=fam,affiliation=aff,address=re.sub(r'(\d)(St|Nd|Rd|Th)\b',lambda m:m.group(1)+m.group(2).lower(),addr),borough=n['boro'],zip=zp,nta2020=nta,
        grades=n['grades'],pupils_oct_2025=n['pupils'],source=src,lat=round(lat,5),lon=round(lon,5)))
SEM=[]
for a in json.load(open(R+'ats_member_schools_ny.json')):
    if a['City']=='New York' and 'Accredited' in a['WebStatus'] and a['Denomination']!='Jewish':
        SEM.append(dict(id='T'+re.sub(r'[^A-Z]','',a['OrgName'])[:4],name=a['OrgName'],kind='Seminary',group='Seminary',affiliation=a['Denomination'],address=a['AddressLine1'],borough='Manhattan',zip=(a['PostalCode'] or '')[:5],nta2020='',
            grades='Graduate',pupils_oct_2025='',source='Association of Theological Schools, accredited member',lat=round(float(a['lat']),5),lon=round(float(a['lng']),5)))
out.sort(key=lambda r:(r['borough'],r['name']));ALL=out+SEM
assert len({r['id'] for r in ALL})==len(ALL)
assert all(40.47<r['lat']<40.93 and -74.27<r['lon']<-73.68 for r in ALL)
cols=['id','name','kind','group','affiliation','address','borough','zip','nta2020','grades','pupils_oct_2025','source','lat','lon']
w=csv.DictWriter(open('data/nyc_christian_schools.csv','w',newline='',encoding='utf-8'),cols);w.writeheader();w.writerows(ALL)
G=['Catholic','Orthodox','Protestant and other','Seminary']
json.dump([[r['lat'],r['lon'],r['name'],G.index(r['group']),r['affiliation'],r['grades'],r['pupils_oct_2025'],r['address'],0 if r['source'].startswith(('State Ed','Assoc')) else 1] for r in ALL],open('phase4/schools_v0.json','w'),ensure_ascii=False,separators=(',',':'))
st=sum(1 for n in N if n['AFFILIATION'] in FAM)
json.dump(dict(agree=agree['state Christian / survey Christian']+agree['state not / survey not'],both=sum(agree.values()),added=sum(not r['source'].startswith('State Ed') for r in out),missing=len(unplaced)),open('phase4/schools_check_v0.json','w'))
print('state file: NYC schools',len(N),'Christian affiliation',st,'| placed',sum(r['source'].startswith('State Ed') for r in out),'not placed',unplaced)
print('added from federal survey',sum(not r['source'].startswith('State Ed') for r in out),[r['name'] for r in out if not r['source'].startswith('State Ed')])
print('how placed',dict(how));print('agreement where a school is in both files',dict(agree))
print('by group',dict(collections.Counter(r['group'] for r in ALL)),'by borough',dict(collections.Counter(r['borough'] for r in ALL)),'pupils',sum(r['pupils_oct_2025'] or 0 for r in out))
print('by affiliation',dict(collections.Counter(r['affiliation'].split(',')[0] for r in ALL)));print('seminaries',[r['name'] for r in SEM])
for d in dis:print('  differs:',d)
