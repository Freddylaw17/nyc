"""2020 Census (PL 94-171) tract populations -> NTA, joined to Christian-named house-of-worship lots.
Output phase2/tract_pop_2020.csv and phase2/nta_v0.csv. Building counts only: not a count of congregations."""
import zipfile,io,csv,json,collections
z=zipfile.ZipFile('raw/ny2020.pl.zip'); NYC={'005','047','061','081','085'}
log={}
for l in io.TextIOWrapper(z.open('nygeo2020.pl'),encoding='latin-1'):
    f=l.split('|')
    if f[2]=='140' and f[14] in NYC: log[f[7]]=f[8][-11:]
T={}
for l in io.TextIOWrapper(z.open('ny000012020.pl'),encoding='latin-1'):
    f=l.rstrip().split('|')
    if f[4] in log: T[log[f[4]]]=dict(pop=int(f[5]),hisp=int(f[77]),white_nh=int(f[80]),black_nh=int(f[81]),asian_nh=int(f[83]))
eq={r['geoid']:r for r in json.load(open('raw/tract_nta_equiv.json'))}
with open('phase2/tract_pop_2020.csv','w',newline='') as fh:
    w=csv.writer(fh);w.writerow(['geoid','nta2020','pop','hisp','white_nh','black_nh','asian_nh'])
    for g,v in sorted(T.items()): w.writerow([g,eq[g]['ntacode'],*v.values()])
print('tracts',len(T),'in equivalency',sum(g in eq for g in T),'NYC pop',sum(v['pop'] for v in T.values()))
N=collections.defaultdict(lambda:collections.Counter())
meta={}
for g,v in T.items():
    e=eq[g];N[e['ntacode']].update(v);meta[e['ntacode']]=(e['ntaname'],e['boroname'],e['ntatype'])
S=list(csv.DictReader(open('phase2/sites_v0.csv')))
k=collections.Counter(r['nta2020'] for r in S if r['bldg_class']=='M1' and r['faith_by_name'].startswith('Christian'))
k2=collections.Counter(r['nta2020'] for r in S if r['bldg_class'][:1]!='M' and r['religious_exempt']=='1' and r['faith_by_name'].startswith('Christian') and ('storefront' in r['site_kind'] or 'house church' in r['site_kind']))
rows=[]
for c,(nm,b,t) in sorted(meta.items()):
    p=N[c]['pop'];pc=lambda x:round(100*N[c][x]/p,1) if p else ''
    rows.append(dict(nta2020=c,nta_name=nm,borough=b,residential=int(t=='0'),pop_2020=p,hispanic_pct=pc('hisp'),black_nh_pct=pc('black_nh'),asian_nh_pct=pc('asian_nh'),white_nh_pct=pc('white_nh'),
        christian_named_m1_lots=k[c],christian_named_other_exempt_lots=k2[c],m1_lots_per_10k=round(k[c]/p*1e4,1) if p>=1000 else ''))
with open('phase2/nta_v0.csv','w',newline='') as fh:
    w=csv.DictWriter(fh,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
B=collections.defaultdict(lambda:[0,0])
for r in rows:B[r['borough']][0]+=r['pop_2020'];B[r['borough']][1]+=r['christian_named_m1_lots']
for b,(p,n) in B.items():print(b,p,n,round(n/p*1e4,2))
tp=sum(v[0] for v in B.values());tn=sum(v[1] for v in B.values());print('NYC',tp,tn,round(tn/tp*1e4,2),'unassigned lots',sum(k.values())-tn+k[''])
res=sorted([r for r in rows if r['residential'] and r['m1_lots_per_10k']!=''],key=lambda r:r['m1_lots_per_10k'])
print('lowest',[(r['nta_name'],r['pop_2020'],r['christian_named_m1_lots'],r['m1_lots_per_10k']) for r in res[:8]])
print('highest',[(r['nta_name'],r['pop_2020'],r['christian_named_m1_lots'],r['m1_lots_per_10k']) for r in res[-5:]])
