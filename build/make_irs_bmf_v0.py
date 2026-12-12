"""Phase 2, step 7: IRS Exempt Organizations Business Master File, New York State extract
(https://www.irs.gov/pub/irs-soi/eo_ny.csv, public domain). Keeps organisations with a New York City mailing ZIP that the
IRS classes as a church (foundation code 10) or religious (NTEE X, activity 001), sorts them by faith and tradition from
the name, and writes phase2/irs_bmf_v0.csv.
Privacy: the "in care of" column (an individual's name) and the street address (often a home) are not written out;
raw/irs/eo_ny_religious_nyc.csv keeps the kept rows without the "in care of", street and sort-name columns, and
with any "C/O person" tail cut from the name. The full IRS file (raw/irs/eo_ny.csv) is not committed.
Limits: churches need not register with the IRS; a mailing address is not a place of worship; an organisation on the
file may no longer meet; churches under a group ruling may be absent."""
import csv,re,collections,sys,io
sys.path.insert(0,'build');import tradition as T
src=open('build/make_sites_v0.py').read();ns={'re':re}
exec(src[src.index('J=r"'):src.index('rows=[]')],ns);faith=ns['faith']
def boro(z):
    z=z[:5]
    if z[:3] in('100','101','102'):return 'Manhattan'
    if z[:3]=='103':return 'Staten Island'
    if z[:3]=='104':return 'Bronx'
    if z[:3]=='112':return 'Brooklyn'
    if z[:3] in('111','113','114','116') or z in('11004','11005'):return 'Queens'
GEN={'0928':('Catholic','Catholic','U.S. Conference of Catholic Bishops group ruling'),'1678':('Pentecostal','Pentecostal & Charismatic','Assemblies of God group ruling'),
     '9386':('Lutheran','Mainline Protestant','Evangelical Lutheran Church in America group ruling'),'1709':('Lutheran','Evangelical Protestant','Lutheran Church–Missouri Synod group ruling'),
     '2304':('Episcopal & Anglican','Mainline Protestant','Episcopal Church group ruling'),'9130':('Presbyterian & Reformed','Mainline Protestant','Reformed Church in America group ruling'),
     '2284':('Holiness & Alliance','Evangelical Protestant','Christian and Missionary Alliance group ruling'),'2449':('Orthodox','Eastern Orthodox','Greek Orthodox Archdiocese group ruling'),
     '2573':('Methodist','Mainline Protestant','United Methodist Church group ruling'),'1071':('Adventist','Evangelical Protestant','Seventh-day Adventist group ruling'),
     '1588':('Holiness & Alliance','Evangelical Protestant','Church of the Nazarene group ruling'),'1617':('Presbyterian & Reformed','Mainline Protestant','Presbyterian Church (U.S.A.) group ruling'),
     '2079':('Holiness & Alliance','Evangelical Protestant','Wesleyan Church group ruling'),'2017':('Pentecostal','Pentecostal & Charismatic','Church of God of Prophecy group ruling'),
     '2365':('Orthodox','Eastern Orthodox','Orthodox Church in America group ruling')}
NOTCH=re.compile(r"\bSCHOOL\b|ACADEMY|SEMINARY|COLLEGE(?! POINT)|UNIVERSITY|FOUNDATION|\bFUND\b|\bTRUST\b|SOCIETY OF JESUS|PROVINCE|\bORDER OF\b|SISTERS|BROTHERS OF|FATHERS|CONVENT|MONASTERY|CEMETERY|HOSPITAL|\bHOME\b|HOUSING|DEVELOPMENT|CHARITIES|PUBLISH|\bPRESS\b|RADIO|TELEVISION|BROADCAST|ASSOCIATION|COUNCIL OF|CONFERENCE|PRESBYTERY|DIOCESE|SYNOD|DISTRICT|FEDERATION|\bLEAGUE\b|YOUTH|CAMP\b|SCHOLARSHIP|RELIEF|BIBLE SOCIETY|INSTITUTE|FRIENDS OF|AUXILIARY|\bCLUB\b|DAY ?CARE|NURSERY|SOUP KITCHEN|FOOD PANTRY|CHAPLAIN")
kept=[];raw=[]
rd=csv.DictReader(open('raw/irs/eo_ny.csv',encoding='latin-1'))
for r in rd:
    b=boro(r['ZIP'])
    if not b or not(r['FOUNDATION']=='10' or r['NTEE_CD'][:1]=='X' or r['ACTIVITY'][:3]=='001'):continue
    r.pop('ICO',None);r['NAME']=re.sub(r'\s+(C ?/ ?O|C O|%|ATTN)\s+.*$','',r['NAME']).strip();r.pop('SORT_NAME',None);r.pop('STREET',None);raw.append(r)   # no care-of names, no street address
    f=faith(r['NAME']);g=t=body=basis='';sc=''
    if f in('Christian (by name)','check: name pattern some Oneness churches use','left out: non-Trinitarian or not a church') or r['GROUP'] in GEN:
        sc=T.scope(r['NAME'])
        if r['GROUP'] in GEN:g,t,body=GEN[r['GROUP']];basis='IRS group ruling'
        else:g,t,body,_=T.classify(r['NAME']);basis='name'
    kind='church (IRS foundation code 10)' if r['FOUNDATION']=='10' else 'religious organisation, not classed as a church by the IRS'
    cong='yes' if (r['FOUNDATION']=='10' and f=='Christian (by name)' and not sc and not NOTCH.search(r['NAME'])) or (r['FOUNDATION']=='10' and r['GROUP'] in GEN and not sc and not NOTCH.search(r['NAME'])) else 'no'
    kept.append(dict(ein=r['EIN'],name=r['NAME'],zip=r['ZIP'][:5],borough=b,irs_kind=kind,ruling_year=r['RULING'][:4] if r['RULING'][:4]!='0000' else '',group_ruling=r['GROUP'] if r['GROUP']!='0000' else '',
        ntee=r['NTEE_CD'],faith_by_name=f,denom_group=g,tradition=t,body=body,tradition_basis=basis,scope_note=sc,candidate_congregation=cong))
w=csv.DictWriter(open('raw/irs/eo_ny_religious_nyc.csv','w',newline='',encoding='utf-8'),fieldnames=list(raw[0]));w.writeheader();w.writerows(raw)
w=csv.DictWriter(open('phase2/irs_bmf_v0.csv','w',newline='',encoding='utf-8'),fieldnames=list(kept[0]));w.writeheader();w.writerows(kept)
C=collections.Counter
print('religious organisations with a NYC ZIP',len(kept),C(k['irs_kind'][:6] for k in kept));print('faith by name',C(k['faith_by_name'] for k in kept).most_common())
cc=[k for k in kept if k['candidate_congregation']=='yes']
print('candidate Christian congregations',len(cc),C(k['borough'] for k in cc).most_common());print(' tradition',C(k['tradition'].split(':')[0] for k in cc).most_common());print(' basis',C(k['tradition_basis'] for k in cc))
print(' ruling decade',sorted(C(k['ruling_year'][:3]+'0s' for k in cc if k['ruling_year']).items()))
print(' scope notes',C(k['scope_note'][:40] for k in kept if k['scope_note']).most_common())
import random;random.seed(20261212);print([k['name'] for k in random.sample(cc,40)])
print([k['name'] for k in random.sample([k for k in kept if k['candidate_congregation']=='no' and k['faith_by_name']=='Christian (by name)' and k['irs_kind'].startswith('church')],30)])
