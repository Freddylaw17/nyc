"""Phase 3: evidence for each Catholic- or Episcopal-named church lot that make_congregations_v1.py could not tie to a directory entry.
Evidence comes from three places, and each row says which:
  record        a record read in this build: ACRIS deeds (NYC Open Data 8h5j-fqxa, bnx9-e6tj, 636b-3b5g), the owner name, or a directory page
  recollection  the analyst's memory of a parish merger; NOT checked against a source here; to be confirmed before use
  none          nothing found; goes to the street audit
Individuals named as parties in ACRIS are not copied into the output.
Buildings Department job filings (ic3t-wcy2; demolition, new building and major alteration only) are added as two columns.
Inputs: phase3/unclaimed_lots_v1.csv, raw/acris/*.json. Output: phase3/lot_review_v1.csv"""
import csv,json,re,collections
U=[x for x in csv.DictReader(open('phase3/unclaimed_lots_v1.csv')) if x['reason'].startswith('no listed')]
M={m['document_id']:m for m in json.load(open('raw/acris/master_43.json'))}
P=collections.defaultdict(list)
for p in json.load(open('raw/acris/parties_43.json')):P[p['document_id']].append(p)
docs=collections.defaultdict(set)
for l in json.load(open('raw/acris/legals_43.json')):docs[l['bbl']].add(l['document_id'])
ORG=re.compile(r'CHURCH|CHRUCH|\bCH\b|DIOCESE|DIOC|CATH|\bRCC?\b|RECTOR|BOARD|INC|CORP|\bCO\b|LLC|CITY|BANK|TRUST|ASSOC|SOCIETY|PROVINCE|NOVITIATE|AUGUSTINIAN|EGLISE|IGLESIA|\bCP\b')
org=lambda n:n if ORG.search(n) and not re.match(r"^[A-Z' -]+, [A-Z]",n) else '(individual, name withheld)'
def last_deed(b):
    d=[M[i] for i in docs[b] if i in M and M[i]['doc_type'].startswith('DEED')]
    if not d:return '','',''
    m=max(d,key=lambda m:m.get('document_date') or '')
    g=lambda t:'; '.join(sorted({org(p['name']) for p in P[m['document_id']] if p['party_type']==t}))
    return (m.get('document_date') or 'undated')[:10],g('1'),g('2')
# finding, evidence level, note
F={
'1016310068':('not Episcopal: name rule error','record','ACRIS party name is IGLESIA GETHSEMANI PENTECOSTAL, INC.; the owner name is cut short at PE. A Pentecostal church; stays in the site table, leaves this list.'),
'1020130006':('outside the two Latin dioceses','record','Owner name reads Liberal Catholic Church: not a Roman Catholic body.'),
'3010430014':('outside the two Latin dioceses','record','Owner name reads Resurrection Catholic Coptic Church (deed 1984): an Eastern-rite church, not in the Diocese of Brooklyn parish list.'),
'2040510026':('listed congregation at a different address','record','ACRIS deed of 15 Feb 2023 passes this lot to the Haitian Episcopal Church of Good Samaritan. The Asset Map lists the Haitian Congregation of the Good Samaritan at 661 E 219th St. Either the congregation moved or it holds two sites; ask the diocese.'),
'1020500001':('church of a congregation no longer listed under this name','record','No St. Luke on Convent Avenue in the Asset Map. An ACRIS document of 16 Dec 2025 on this lot names St. Martin’s Protestant Episcopal Church (listed, 230 Lenox Ave) with the diocesan mission board. Use of the building today is unknown.'),
'3026420027':('parish closed, building held by the diocese','record','ACRIS deed of 18 Dec 2020: Slovac Roman Catholic Church (of the Holy Family) to The Roman Catholic Diocese of Brooklyn. Not in the parish list. Use of the building today is unknown.'),
'3009410030':('not a church now','record','ACRIS deed of 1989 from St. Augustine’s to a development corporation, and a certificate naming a special education school. The owner name in PLUTO is out of date. St. Augustine parish itself is listed at 116 6th Avenue.'),
'3039470005':('second church of a listed parish','record','ACRIS deed of 28 Oct 2025 names Saint Michael-Saint Malachy Roman Catholic Church, which is listed at 225 Jerome Street.'),
'4136370001':('second lot of a listed parish','record','ACRIS declaration of 14 May 2025 by St Pius X RC Church, listed 168 m away.'),
'4117860001':('second church of a listed parish','record','ACRIS deed of 2019 names the Roman Catholic Church of St. Anthony of Padua; the directory lists the merged parish St. Teresa of Avila - St. Anthony of Padua 1.6 km away.'),
'1007640022':('former church of a listed parish','record','ACRIS mortgage of 5 Nov 2026 by The Church of Our Lady of Guadalupe on this lot. The directory lists Our Lady of Guadalupe Shrine at St. Bernard 279 m away. Whether Mass is still said here is not known.'),
'3006510025':('lot of a listed parish','record','Owner name Our Lady of Czenstochowa; the directory lists Our Lady of Czestochowa - St. Casimir one block away at 183 25th Street. The spelling differs, so the name rule missed it.'),
'3011680001':('church of a listed parish','record','Owner name St. Theresa’s; the directory lists Co-Cathedral of Saint Joseph - St. Teresa of Avila 871 m away. Spelling differs.'),
'3070860040':('church of a listed parish','record','Owner name Ss. Simon and Jude; the directory lists Most Precious Blood - Ss. Simon and Jude in the next ZIP.'),
'5027720058':('church of a listed parish','record','Owner name St. Anthony; the directory lists Our Lady of Pity - St. Anthony of Padua 2.9 km away.'),
'3001190043':('probably the lot of a listed church','record','Owner is the diocese, at 223 Jay Street. The Cathedral Basilica of Saint James is listed at 250 Cathedral Place, which meets Jay Street, and has no lot yet. To confirm on a map.'),
'4090900011':('probably a second church of a listed parish','record','Owner is the diocese, 243 m from the listed Nativity of the Blessed Virgin Mary - St. Stanislaus Bishop and Martyr, a two-church parish. To confirm.'),
'5010360019':('not a parish church','record','Owner is Catholic Charities of the Archdiocese; no religious exemption on the lot. Building class M1 only.'),
'4005100006':('unresolved: parish corporation still exists','record','ACRIS deed of 21 Aug 2026 names The Roman Catholic Church of St. Margaret Mary on both sides. No such parish in the Queens list (the listed St. Mark - St. Margaret Mary is in Brooklyn 11235).'),
'3028320001':('probably a church of a listed parish','recollection','St. Cecilia. Divine Mercy parish (listed, 380 m) is recalled as the merger of St. Cecilia, St. Francis of Paola and St. Nicholas. Not confirmed here.'),
'3029210005':('probably a church of a listed parish','recollection','St. Nicholas. See St. Cecilia: recalled as part of Divine Mercy parish (listed, 406 m). Not confirmed here.'),
'3016860061':('probably a church of a listed parish','recollection','Holy Rosary. St. Martin de Porres parish (listed, 891 m) is recalled as the merger of Holy Rosary, Our Lady of Victory and St. Peter Claver. Not confirmed here.'),
'3019970008':('probably a church of a listed parish','recollection','21 Claver Place is recalled as St. Peter Claver church, part of St. Martin de Porres parish. Not confirmed here.'),
'3012490038':('unresolved','recollection','St. Gregory (the Great), 244 Brooklyn Avenue. Recalled as merged with St. Matthew (listed, 1.2 km). The directory page links a St. Gregory the Great website but the only entry of that name is in Bellerose. Not confirmed.'),
'4109740216':('probably a church of a listed parish','recollection','St. Pascal Baylon. Our Lady of Light (listed, 1.4 km) is recalled as its merger with St. Catherine of Sienna. Not confirmed here.'),
'4064070001':('probably a church of a listed parish','record','Owner name St. Ann, Flushing. The directory lists Mary’s Nativity - St. Ann. To confirm the address.'),
'1008840030':('probably a closed church of a listed parish','recollection','St. Stephen, East 28th Street. Recalled as merged into Our Saviour in 2015; the directory lists Our Saviour with a chapel on East 33rd Street only. Not confirmed here.'),
'1016620035':('probably closed','recollection','228 East 113th Street is recalled as Our Lady Queen of Angels, closed in 2007. Not confirmed here. No ACRIS document on the lot.'),
'1001580001':('unresolved','none','St. Andrew, Duane Street, by the courts. No entry of this name in the Manhattan list and no ACRIS document. Street audit.'),
'2023770016':('unresolved','none','St. Adalbert, East 156th Street, Bronx. No ACRIS document. Street audit.'),
'2039720046':('unresolved','none','Santa Maria, St. Raymond Avenue, Bronx; St. Raymond’s Church is listed 450 m away. No ACRIS document. Street audit.'),
'2046790027':('unresolved: a demolition was signed off in 1995','record','St. Valentine, East 220th Street, Bronx. Buildings Department demolition job signed off 8 Aug 1995; the lot is still class M1 with a religious exemption. No ACRIS document. Street audit.'),
'3017590037':('unresolved','none','Owner is the diocese, next to the Capilla Catolica Hispana lot. No ACRIS document. Street audit.'),
'3017590039':('unresolved','none','Capilla Catolica Hispana, 134 Vernon Avenue: a chapel, not in the parish list. No ACRIS document. Street audit.'),
'4018700062':('unresolved','record','Owner name Roman Catholic Chapel; ACRIS deed of 1988 from an individual. A small building (1,064 sq ft lot). Not in the parish list. Street audit.'),
}
miss=[u['bbl'] for u in U if u['bbl'] not in F];extra=[k for k in F if k not in {u['bbl'] for u in U}]
assert not miss and not extra,(miss,extra)
J=collections.defaultdict(list)
for j in json.load(open('raw/acris/dob_jobs_43.json')):J[j['bbl']].append(j)
dm=lambda b:'; '.join(sorted({j['latest_action_date'] for j in J[b] if j['job_type']=='DM' and j.get('job_status_descrp')=='SIGNED OFF'}))
rows=[]
for u in U:
    f,lev,note=F[u['bbl']];dd,g1,g2=last_deed(u['bbl'])
    rows.append(dict(bbl=u['bbl'],kind=u['kind'],owner_name=u['owner_name'],address=u['address'],borough=u['borough'],finding=f,evidence_level=lev,note=note,
        acris_documents=len(docs[u['bbl']]),acris_last_deed_date=dd,acris_last_deed_from=g1,acris_last_deed_to=g2,dob_major_jobs=len(J[u['bbl']]),dob_demolition_signed_off=dm(u['bbl']),nearest_listed=u['nearest_listed'],nearest_m=u['nearest_m']))
with open('phase3/lot_review_v1.csv','w',newline='',encoding='utf-8') as fh:
    w=csv.DictWriter(fh,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
print(len(rows),collections.Counter(r['evidence_level'] for r in rows));
for k,v in collections.Counter(r['finding'] for r in rows).most_common():print(' ',v,k)
