"""Phase 4, step 1: neighbourhood measures from the American Community Survey 2020-2024 5-year estimates, each with a margin of error.
Source: Census Bureau table-based summary file (www2.census.gov/programs-surveys/acs/summary_file/2024/table-based-SF/data/5YRData/),
cut down to New York City tracts in raw/acs2024/. Tracts are added up to 2020 NTAs with raw/tract_nta_equiv.json.
Margins of error follow the Census Bureau's approximation rules (ACS General Handbook 2020, chapter 8):
  sum          MOE = sqrt(sum of MOE^2); among zero estimates only the largest MOE is counted once
  proportion   MOE = sqrt(MOE_num^2 - p^2 MOE_den^2) / den ; if the value under the root is negative, use + (ratio form)
  ratio (mean) MOE = sqrt(MOE_num^2 + r^2 MOE_den^2) / den
These rules ignore covariance between tracts, so NTA margins are approximate. All margins are at 90% confidence, as published.
Outputs: phase4/nta_acs_v0.csv; prints a check of borough totals against the Bureau's own county rows."""
import csv,json,math,collections
D='raw/acs2024/'
def load(f):
    out={}
    with open(D+f) as fh:
        rd=csv.reader(fh,delimiter='|');h=next(rd) if not f.startswith('county') else None
        for r in rd:out[r[0][-11:] if h else r[0][-5:]]=[float(x) if x not in('','null') else None for x in r[1:]]
    return out
def em(row,n):   # estimate and margin for line n (1-based); published flags below zero mean 'no value' except -555555555 = controlled, margin 0
    e,m=row[2*(n-1)],row[2*(n-1)+1]
    if e is None or e<0:return None
    if m is None or m==-555555555:m=0.0
    elif m<0:m=None
    return e,m
def add(pairs):
    pairs=[p for p in pairs if p is not None]
    if not pairs:return None
    z=[m for e,m in pairs if e==0 and m is not None];nz=[m for e,m in pairs if e!=0 and m is not None]
    return sum(e for e,_ in pairs),math.sqrt(sum(m*m for m in nz)+(max(z)**2 if z else 0))
def prop(num,den):
    if not num or not den or den[0]==0:return None
    p=num[0]/den[0];v=num[1]**2-p*p*den[1]**2
    if v<0:v=num[1]**2+p*p*den[1]**2
    return p,math.sqrt(v)/den[0]
def ratio(num,den):
    if not num or not den or den[0]==0:return None
    r=num[0]/den[0];return r,math.sqrt(num[1]**2+r*r*den[1]**2)/den[0]
T={t:load(t+'.dat') for t in ('b05002','c16001','b17001','b19025','b11001')}
LEP=list(range(5,39,3))   # C16001 lines 'speak English less than very well', one per language group
MEAS={  # name: (table, numerator lines, denominator line)
 'foreign_born':('b05002',[13],1),'below_poverty':('b17001',[2],1),
 'english_only_home':('c16001',[2],1),'spanish_home':('c16001',[3],1),'chinese_home':('c16001',[21],1),'korean_home':('c16001',[18],1),
 'russian_polish_slavic_home':('c16001',[12],1),'french_haitian_home':('c16001',[6],1),'arabic_home':('c16001',[33],1),'limited_english':('c16001',LEP,1)}
eq=json.load(open('raw/tract_nta_equiv.json'))
def build(key):
    G=collections.defaultdict(list)
    for r in eq:G[key(r)].append(r['geoid'])
    out={}
    for g,tr in G.items():
        o={'tracts':len(tr)}
        for name,(t,nl,dl) in MEAS.items():
            num=add([add([em(T[t][x],n) for n in nl]) for x in tr if x in T[t]]);den=add([em(T[t][x],dl) for x in tr if x in T[t]])
            o[name]=prop(num,den);o[name+'_n']=num
            if name=='foreign_born':o['pop']=den
        ok=[x for x in tr if x in T['b19025'] and em(T['b19025'][x],1) and em(T['b11001'][x],1)]
        o['mean_hh_income']=ratio(add([em(T['b19025'][x],1) for x in ok]),add([em(T['b11001'][x],1) for x in ok]))
        o['income_tracts_missing']=len(tr)-len(ok)
        out[g]=o
    return out
nta=build(lambda r:r['ntacode']);boro=build(lambda r:r['countyfips'])
meta={r['ntacode']:(r['ntaname'],r['boroname'],r['ntatype']) for r in eq}
def rel(p):  # coefficient of variation from the 90% margin
    if not p or p[0]==0:return ''
    cv=p[1]/1.645/p[0]*100
    return 'high' if cv<12 else 'medium' if cv<=30 else 'low'
rows=[]
for g in sorted(nta):
    o=nta[g];r=dict(nta2020=g,nta_name=meta[g][0],borough=meta[g][1],residential=1 if meta[g][2]=='0' else 0,tracts=o['tracts'],
        pop_acs=round(o['pop'][0]) if o['pop'] else '',pop_acs_moe=round(o['pop'][1]) if o['pop'] else '')
    for name in MEAS:
        p=o[name];r[name+'_pct']=round(p[0]*100,1) if p else '';r[name+'_pct_moe']=round(p[1]*100,1) if p else '';r[name+'_reliability']=rel(p)
    p=o['mean_hh_income'];r['mean_hh_income']=round(p[0]) if p else '';r['mean_hh_income_moe']=round(p[1]) if p else '';r['mean_hh_income_reliability']=rel(p)
    r['income_tracts_missing']=o['income_tracts_missing'];rows.append(r)
with open('phase4/nta_acs_v0.csv','w',newline='') as fh:
    w=csv.DictWriter(fh,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
# ---- checks against the Bureau's own county rows
C={t:load('county_'+t+'.dat') for t in ('b05002','b17001','c16001')}
print('check: borough totals built from tracts against published county rows (estimate; our approximate margin vs published margin)')
bad=0
for cf,nm in (('005','Bronx'),('047','Brooklyn'),('061','Manhattan'),('081','Queens'),('085','Staten Island')):
    for name,t,n in (('foreign_born','b05002',13),('below_poverty','b17001',2),('spanish_home','c16001',3)):
        pub=em(C[t]['36'+cf],n);mine=boro[cf][name+'_n']
        bad+=abs(pub[0]-mine[0])>0.5
        print('  %-13s %-14s tracts %9d  published %9d  margin ours %6d published %6d'%(nm,name,mine[0],pub[0],mine[1],pub[1]))
print('estimates differing from published:',bad)
res=[r for r in rows if r['residential']]
print('NTAs',len(rows),'residential',len(res),'ACS population',sum(r['pop_acs'] or 0 for r in rows))
for name in list(MEAS)+['mean_hh_income']:
    c=collections.Counter(r[name+'_reliability'] for r in res);print('  %-28s reliability high %3d medium %3d low %3d none %3d'%(name,c['high'],c['medium'],c['low'],c['']))
s=sorted(res,key=lambda r:r['foreign_born_pct'])
print('foreign-born lowest',[(r['nta_name'],r['foreign_born_pct'],r['foreign_born_pct_moe']) for r in s[:3]],'highest',[(r['nta_name'],r['foreign_born_pct'],r['foreign_born_pct_moe']) for r in s[-3:]])
s=sorted(res,key=lambda r:r['below_poverty_pct'])
print('poverty lowest',[(r['nta_name'],r['below_poverty_pct'],r['below_poverty_pct_moe']) for r in s[:3]],'highest',[(r['nta_name'],r['below_poverty_pct'],r['below_poverty_pct_moe']) for r in s[-3:]])
print('income tracts missing',sum(r['income_tracts_missing'] for r in rows))
