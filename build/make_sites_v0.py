"""Phase 2, step 1: candidate worship sites from two City sources.
Inputs (raw/): pluto_M_all.json (PLUTO 26v3, building class M*), dof_religious_exempt_2027.json
(DOF Property Exemption Detail, tax year 2027, codes 1021/1522 religious, 1101/1102 clergy residence),
pluto_exempt_lots.json (PLUTO rows for those lots), tract_nta_equiv.json.
Output: phase2/sites_v0.csv, one row per tax lot. This is a list of BUILDINGS, not of congregations."""
import json,csv,re,collections
L=lambda f:json.load(open('raw/'+f))
bbl=lambda s:s.split('.')[0]
pl={bbl(r['bbl']):r for r in L('pluto_exempt_lots.json')}
for r in L('pluto_M_all.json'): pl.setdefault(bbl(r['bbl']),r)
ex=collections.defaultdict(list)
for r in L('dof_religious_exempt_2027.json'): ex[r['parid']].append(r)
nta={r['boroct2020']:r for r in L('tract_nta_equiv.json')}

J=r"CHEVRA|KOLEL|MOSDOS|MOSAD\b|\bKEREN\b|MERKOS|MIDRASH|MIKDASH|MACHON|TIFERE|YAD YOSEF|YOSEF, YAD|TOLDOS|KAHAL|SHAREY|KETER SION|\bISR\b|ISREAL|\bISRL\b|HATZOLAH|BOKHARIAN|\bBEIT\b|ATERES|NESHAMA|GVUL|DERECH|AHABA|MEVAKSHAI|ZICHRON|MAGID|MISHN|NOAM ELI|LEV TOV|CONCREG|CONGRG|\bJEW\b|\bAISH\b|\bACHIM\b|BINYAMIN|SYNOG|CONGR\b|JUDAISM|YEHUD|SYNAG|CONG\b|CONG\.|CONGREGATION|YESHIV|JEWISH|\bTEMPLE\b|\bBETH\b|\bBAIS\b|\bBEIS\b|CHABAD|LUBAVITCH|TORAH|HEBREW|ANSHE|BNAI|B'NAI|BNEI|K'?HAL\b|KEHIL|SHUL\b|TALMUD|MIKV|ISRAEL|CHASID|YOUNG ISRAEL|RABBI|SEPHARD|BOBOV|SATMAR|KOLLEL|MESIVTA|\bOHR\b|\bOHEL\b|AGUDA|TIFERETH|SHAAR|EMANU"
M=r"MOSJID|MASJEED|MUNA CENTER|QURAN|AHMADIYYA|\bSHIA\b|ANJUMAN|DAR, UL|ZIA-UL|BAITUL|NUR ASHKI|ALMARWA|NOUR FOUND|MASJID|ISLAM|MUSLIM|MOSQUE|\bMUSJID|JAME\b|JAMIA"
O=r"ARYA|\bSHIV\b|\bSHRI\b|SWAMINARAYAN|\bBAPS\b|SANATAN|\bGURU\b|SEVASHRAM|JYOTI|JIYOTTI|GUANYIN|PALYUL|SAKYA|SHERPA|SHIN YAT|TENSEI|FA-YI|BUDD|BDHT|SUBUD|HINDU|SIKH|GURDWARA|BUDDH|MANDIR|TEMPLE SOC|ISKCON|KRISHNA|\bJAIN\b|ZEN\b|DHARMA|TAOIS|VEDANT|SATSANG|BAHA"
X=r"JEHOV|JHVAH|THEOSOPH|UNITY CTR|HAGARS SPIR|TRUTH CENTER|UNIT CONG|UNITARIAN|SAINTS OF CHRIST|KINGDOM HALL|JEHOVAH|WATCH ?TOWER|LATTER.?DAY|PRESIDING BISHOP|CHRIST,? SCIENTIST|CHRISTIAN SCIENCE|UNITARIAN|UNIVERSALIST|SOCIETY OF FRIENDS|SPIRITUALIST|UNIFICATION|IGLESIA NI CRISTO|ETHICAL CULTURE|SCIENTOLOGY|UNITY CENTER"
ON=r"ONENESS|APOST\b|S\.? ?C\.? MADISON|MADISON, S C|WHOLE TRUTH|APOSTOLIC FAITH|UNITED PENTECOSTAL|JESUS'? NAME|PENTECOSTAL ASSEMBLIES OF THE WORLD|OF THE APOSTOLIC|APOSTOLIC CH"
C=r"7 ?DA|7TH|7.DAY|NORTH.?EAST(ERN)?.? ?(CON|ETC)|GREATER N(EW)? ?Y(ORK)? C(OR)?P|\bGTR NYC CP|\bMETH\b|\bM E\b|\bEPIS\b|\bBAP\b|\b2BPT|PENT[AE]?C|WESLEYAN|EV FREE|ANGLICAN|MINISTERIO|MISION|MISSN|CRISTIAN|\bCHRI\b|CHRUCH|CHRSTN|CHISTIAN|GREEK|HELLENIC|UKRA|RUSSIAN|REVIV|ANNUNCIATION|IMMACULATE|\bLADY\b|RESURRECTION|RECTOR WARDENS|PRINCE OF P|CAPUCHIN|REDEMPTORIST|PASSIONIST|SISTERS OF|NOVITIATE|EGISE|PADRE HIJO|CENTRO BIBLICO|\bMENN\b|DOMESTIC MISS REF|SPANISH EASTERN DISTRICT|\bCME\b|\bB C\$|SOUL SAVING|ALFARERO|EDIFICADORES|\bROCA DE|PRAISE|PSALM|\bHOREB|\bMNYS\b|CHRCH|CHURC|\bCHU\b|\bORTH\b|\bCATH\b|PRESB|PRSB|EPISCPL|SEVENTH|\bPENT\b|\bCHR\b|CHURCH|\bCH\b|CHUR\b|IGLESIA|CHRIST|BAPT|\bBPT\b|CATHOLIC|\bR\.? ?C\.?\b|\bST\.? |SAINT|\bSTS\b|GOSPEL|LUTH|METHODIST|\bA\.? ?M\.? ?E\b|\bU\.? ?M\.? ?C\b|EPISCOP|\bP\.? ?E\.?\b|PRESBY|PENTECOST|ASSEMBL|TABERNAC|EGLISE|MINISTR|CHAPEL|DIOCES|APOSTOL|ORTHODOX|ADVENT|SALVATION ARMY|\bZION\b|BIBLE|HOLY|REFORMED|REFRMD|\bOUR LADY\b|TRINITY|CALVARY|EVANGEL|MISSION|NAZARENE|CATHEDRAL|PARISH|JESUS|\bGOD\b|DIOS|CRISTO|EBENEZER|BETHEL|EMMANUEL|FELLOWSHIP|WORSHIP|FAITH|GRACE|REDEEM|SHILOH|MT\.? |MOUNT |ARCHBISH|MORAVIAN|MENNONITE|COVENANT|DELIVERANCE|PRAYER|TEMPLO|KOREAN|CONGREGATIONAL"
def faith(n):
    n=(n or '').upper()
    if re.search(X,n): return 'left out: non-Trinitarian or not a church'
    if re.search(ON,n): return 'check: name pattern some Oneness churches use'
    if re.search(M,n): return 'Muslim'
    if re.search(O,n): return 'other faith'
    if re.search(r'CONGREGATIONAL',n) or (re.search(C,n) and not re.search(J,n)): return 'Christian (by name)'
    if re.search(J,n): return 'Jewish'
    if re.search(r'\bLLC\b|L\.L\.C|\bCORP\b|REALTY|\bLP\b|L\.P\.|\bINC\b|TRUST\b|ASSOCIATES|CITY OF NEW YORK|NYC |PORT AUTH|UNIVERSITY|SCHOOL|, [A-Z]',n): return 'owner is a company, public body or individual'
    return 'unclear from name'
rows=[]
for b in sorted(set(pl)|set(ex)):
    p=pl.get(b,{}); e=ex.get(b,[])
    rel=[x for x in e if x['exmp_code'] in('1021','1522')]; cl=[x for x in e if x['exmp_code'] in('1101','1102')]
    cls=p.get('bldgclass') or (e[0]['bldg_class'] if e else '')
    exn='; '.join(sorted({(x.get('exname') or '').strip() for x in rel or cl}))
    f=faith(exn) if exn else 'unclear from name'
    if f=='unclear from name': f=faith(p.get('ownername'))
    if cls=='M1': t='house of worship building (class M1)'
    elif cls[:1]=='M': t='other religious building (M2 mission, M3 parsonage, M4 convent, M9)'
    elif rel and cls[:1] in 'KSOCDELHIJNPQYZRAB' and cls[:1] not in 'AB': t='religious-exempt lot, not a church building class: possible storefront or hall'
    elif rel and cls[:1] in 'AB': t='religious-exempt house: possible house church or residence'
    elif rel: t='religious-exempt lot: school, vacant land, parking or other'
    else: t='clergy residence exemption only'
    n=nta.get((p.get('bct2020') or ''),{})
    rows.append(dict(bbl=b,borough={'MN':'Manhattan','BX':'Bronx','BK':'Brooklyn','QN':'Queens','SI':'Staten Island'}.get(p.get('borough'),{'1':'Manhattan','2':'Bronx','3':'Brooklyn','4':'Queens','5':'Staten Island'}[b[0]]),
        address=p.get('address',''),zip=p.get('zipcode',''),lat=p.get('latitude',''),lon=p.get('longitude',''),
        bldg_class=cls,site_kind=t,faith_by_name=f,exempt_name=exn,pluto_owner=p.get('ownername',''),
        religious_exempt=int(bool(rel)),clergy_residence_exempt=int(bool(cl)),
        bldg_floor_area=p.get('bldgarea',''),bldg_year=p.get('yearbuilt',''),
        nta2020=n.get('ntacode',''),nta_name=n.get('ntaname',''),cd=p.get('cd',''),tract2020=p.get('bct2020',''),in_pluto=int(bool(p))))
# Privacy (scope_rules.md section 7): names of individuals are not published. A name is withheld when it carries
# no religious, company or public-body word, or is a personal or family trust. The rule errs towards withholding:
# some organisations with unusual names are withheld too. Full names remain in the City's own files under raw/.
ORG=r"\bLLC\b|L\.L\.C|\bCORP|REALTY|\bLP\b|L\.P\.|\bINC\b|\bLTD\b|ASSOCIAT|\bASSN\b|CITY|NYC |PORT AUTH|UNIVERSITY|SCHOOL|SOCIETY|\bSOC\b|FOUNDATION|FUND\b|CENTER|CENTRE|COMMUNIT|MUSEUM|CLUB|\bETC\b|ET ?AL|COMPANY|\bCO\b|BANK|HOUSING|DEVELOP|PROPERT|HOLDING|ORGANIZ|GROUP|COMMITTEE|SEMINARY|CONFER|\bMEM\b|MEMORIAL|OUTREACH|MALL|ESTATES|PARTNERS|MANOR|SERVICE|PROJECT|LEAGUE|\bLEA\b|TRUSTEES|UNAVAILABLE|NEW YORK|AMERICA|CHINESE|SPANISH|TURKISH|CONGREG|CONSER|NEIGHBOR|HISTORICAL|DEPARTMENT|SECY OF"
def withhold(nm):
    if not nm: return nm
    out=[]
    for part in nm.split('; '):
        f=faith(part)
        person=(f in('unclear from name','owner is a company, public body or individual')) and (re.search(r'REVOCABLE|IRREVOCABLE|LIVING TRUST|LAND TRUST|/TR\b',part.upper()) or not re.search(ORG,part.upper()))
        sure=re.search(r"REVOCABLE|IRREVOCABLE|LIVING TRUST|LAND TRUST|/TR\b|AS TRUSTEE|^[A-Z'\- ]+, ?[A-Z]",part.upper())
        out.append(('(individual or family trust, name withheld)' if sure else '(name withheld: not recognised as an organisation)') if person else part)
    return '; '.join(out)
wh=0
for r in rows:
    for k in ('exempt_name','pluto_owner'):
        v=withhold(r[k]); wh+=v!=r[k]; r[k]=v
print('names withheld',wh)
with open('phase2/sites_v0.csv','w',newline='',encoding='utf-8') as fh:
    w=csv.DictWriter(fh,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
c=collections.Counter
print('lots',len(rows),'not in PLUTO',sum(1-r['in_pluto'] for r in rows))
print(c(r['site_kind'] for r in rows).most_common())
m1=[r for r in rows if r['bldg_class']=='M1']
print('M1',len(m1),'M1 with religious exemption',sum(r['religious_exempt'] for r in m1))
print('M1 faith',c(r['faith_by_name'] for r in m1).most_common())
print('M1 Christian by borough',c(r['borough'] for r in m1 if r['faith_by_name'].startswith('Christian')).most_common())
sf=[r for r in rows if 'storefront' in r['site_kind'] or 'house church' in r['site_kind']]
print('non-M exempt faith',c(r['faith_by_name'] for r in sf).most_common())
print('unclear M1 sample',[r['exempt_name'] or r['pluto_owner'] for r in m1 if r['faith_by_name']=='unclear from name'][:40])

import collections as _c
k=_c.Counter(r['nta2020'] for r in m1 if r['faith_by_name'].startswith('Christian'))
res=[r for r in nta.values() if r['ntatype']=='0']; codes={r['ntacode']:r['ntaname'] for r in res}
print('residential NTAs',len(codes),'with zero Christian-named M1 lots',sum(1 for c in codes if k[c]==0))
print('top',[(codes.get(c,c),n) for c,n in k.most_common(6)])
print('zero',sorted(codes[c] for c in codes if k[c]==0))
