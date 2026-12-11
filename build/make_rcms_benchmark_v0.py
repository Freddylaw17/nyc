"""Phase 5, step 1: compare our counts with the 2020 U.S. Religion Census (Religious Congregations & Adherents Study), borough by borough.
Source: 2020_USRC_Group_Detail.xlsx, sheet '2020 Group by County', from www.usreligioncensus.org.
(c) 2022 Association of Statisticians of American Religious Bodies, all rights reserved: the file is NOT kept in this repository.
Fetch it to the path given as the first argument (the five NYC county rows as JSON, made by the snippet in phase5/README.md).
Only borough totals derived for this comparison are written out. Output: phase5/rcms_benchmark_v0.csv"""
import json,csv,re,sys,collections
d=json.load(open(sys.argv[1]))
B={'36005':'Bronx','36047':'Brooklyn','36061':'Manhattan','36081':'Queens','36085':'Staten Island'}
OTHER=r"Juda|Muslim|Buddh|Hindu|Sikh|Jain|Baha|Tao\b|Vedanta|Ethical Union|Zoroast"
LEFT=r"Jehovah|Latter-day|Christ, Scientist|Unity Churches|Unitarian|Unification|Swedenborg|New Jerusalem|Christadelph|United Pentecostal Church|Apostolic Faith, Inc|Pentecostal Assemblies of the World|Saints of Christ|Bickertonites|Messianic"
def kind(n):
    return 'other faith' if re.search(OTHER,n) else 'left out by the scope rules' if re.search(LEFT,n) else 'in scope'
R=collections.defaultdict(collections.Counter)
for r in d['rows']:
    b=B[r['A']];n=int(float(r.get('F') or 0));g=r['E'];R[b][kind(g)]+=n
    if g=='Catholic Church':R[b]['Catholic']+=n
    if g=='Episcopal Church':R[b]['Episcopal']+=n
    if g=='Presbyterian Church (U.S.A.)':R[b]['PCUSA']+=n
ours=collections.defaultdict(collections.Counter)
for r in csv.DictReader(open('phase3/congregations_v1.csv')):ours[r['borough']][r['denom_group']]+=1
for r in csv.DictReader(open('phase2/sites_v0.csv')):
    if r['bldg_class']=='M1' and r['faith_by_name']=='Christian (by name)':ours[r['borough']]['m1']+=1
for r in csv.DictReader(open('phase2/osm_pofw_v0.csv')):ours[r['borough']]['osm']+=1
rows=[]
for b in list(B.values())+['New York City']:
    src=[b] if b!='New York City' else list(B.values())
    g=lambda k:sum(R[x][k] for x in src);o=lambda k:sum(ours[x][k] for x in src)
    pc=lambda a,c:round(100*a/c) if c else ''
    rows.append(dict(borough=b,rcms_in_scope_congregations=g('in scope'),rcms_left_out_by_scope=g('left out by the scope rules'),rcms_other_faiths=g('other faith'),
        christian_named_church_lots=o('m1'),lots_as_pct_of_rcms=pc(o('m1'),g('in scope')),osm_christian_features=o('osm'),osm_as_pct_of_rcms=pc(o('osm'),g('in scope')),
        rcms_catholic=g('Catholic'),ours_catholic=o('Catholic'),rcms_episcopal=g('Episcopal'),ours_episcopal=o('Episcopal'),rcms_pcusa=g('PCUSA'),ours_pcusa=o('Presbyterian & Reformed')))
with open('phase5/rcms_benchmark_v0.csv','w',newline='') as fh:
    w=csv.DictWriter(fh,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
for r in rows:print(r)
