"""Phase 4, step 2: CDC/ATSDR Social Vulnerability Index 2022 by NTA.
Source: svi.cdc.gov/Documents/Data/2022/csv/states/NewYork.csv (public domain), cut to NYC tracts and the rank columns in raw/svi/.
RPL_THEMES is each tract's percentile rank (0 least vulnerable, 1 most) among New York State tracts.
A rank cannot be added up, so the NTA figure is the population-weighted mean of its tracts' ranks, with the spread shown beside it.
Output: phase4/nta_svi_v0.csv"""
import csv,json,collections,statistics
T={r['FIPS']:r for r in csv.DictReader(open('raw/svi/svi2022_nyc_tracts.csv'))}
eq=json.load(open('raw/tract_nta_equiv.json'));G=collections.defaultdict(list);meta={}
for r in eq:G[r['ntacode']].append(r['geoid']);meta[r['ntacode']]=(r['ntaname'],r['boroname'],r['ntatype'])
print('tracts in SVI file',len(T),'of 2327; not in file',sum(1 for r in eq if r['geoid'] not in T))
TH=['RPL_THEMES','RPL_THEME1','RPL_THEME2','RPL_THEME3','RPL_THEME4'];LAB=['svi_overall','svi_socioeconomic','svi_household','svi_minority_language','svi_housing_transport']
rows=[]
for g in sorted(G):
    o=dict(nta2020=g,nta_name=meta[g][0],borough=meta[g][1],residential=1 if meta[g][2]=='0' else 0,tracts=len(G[g]))
    for th,lab in zip(TH,LAB):
        v=[(float(T[t][th]),float(T[t]['E_TOTPOP'])) for t in G[g] if t in T and float(T[t][th])>=0 and float(T[t]['E_TOTPOP'])>0]
        w=sum(p for _,p in v)
        o[lab]=round(sum(x*p for x,p in v)/w,3) if w else ''
        if lab=='svi_overall':
            o['tracts_ranked']=len(v);o['svi_overall_min']=min(x for x,_ in v) if v else '';o['svi_overall_max']=max(x for x,_ in v) if v else ''
    rows.append(o)
with open('phase4/nta_svi_v0.csv','w',newline='') as fh:
    w=csv.DictWriter(fh,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
res=[r for r in rows if r['residential'] and r['svi_overall']!='']
print('residential NTAs with a value',len(res),'of 197');s=sorted(res,key=lambda r:r['svi_overall'])
print('least vulnerable',[(r['nta_name'],r['svi_overall']) for r in s[:4]]);print('most vulnerable',[(r['nta_name'],r['svi_overall']) for r in s[-4:]])
# agreement with the ACS poverty share built separately
A={r['nta2020']:r for r in csv.DictReader(open('phase4/nta_acs_v0.csv'))}
x=[r['svi_overall'] for r in res];y=[float(A[r['nta2020']]['below_poverty_pct']) for r in res]
rk=lambda v:[sorted(v).index(a) for a in v]
print('Spearman rank correlation, SVI overall vs ACS poverty share: %.2f'%statistics.correlation(rk(x),rk(y)))
print('NTAs whose tracts span more than 0.5 of the rank scale',sum(1 for r in res if r['svi_overall_max']-r['svi_overall_min']>0.5))
