"""Phase 5: draw the census tracts for the street audit. 40 residential tracts with at least 1,000 residents (2020),
allocated to boroughs in proportion to residents (at least 4 each), and spread evenly across the poverty range inside each
borough by systematic sampling on tracts sorted by poverty rate (ACS 2020-2024 table B17001), random start, seed 20261212.
Output: phase5/street_audit_sample_v0.csv."""
import csv,json,random,collections
eq={r['geoid']:r for r in json.load(open('raw/tract_nta_equiv.json'))}
pov={}
for r in csv.DictReader(open('raw/acs2024/b17001.dat'),delimiter='|'):
    g=r['GEO_ID'][-11:]
    try:
        d=float(r['B17001_E001']);pov[g]=100*float(r['B17001_E002'])/d if d>0 else None
    except ValueError:pov[g]=None
lots=collections.Counter(s['tract2020'] for s in csv.DictReader(open('phase2/sites_v0.csv')) if s['bldg_class']=='M1' and s['faith_by_name']=='Christian (by name)')
T=[]
for r in csv.DictReader(open('phase2/tract_pop_2020.csv')):
    e=eq.get(r['geoid'])
    if not e or e['ntatype']!='0' or int(r['pop'])<1000 or pov.get(r['geoid']) is None:continue
    T.append(dict(geoid=r['geoid'],borough=e['boroname'],tract=e['ctlabel'],nta2020=e['ntacode'],nta_name=e['ntaname'],residents_2020=int(r['pop']),poverty_pct=round(pov[r['geoid']],1),
                  known_church_lots=lots.get(e['boroct2020'],0)))
tot=sum(t['residents_2020'] for t in T);B=['Manhattan','Bronx','Brooklyn','Queens','Staten Island']
share={b:sum(t['residents_2020'] for t in T if t['borough']==b)/tot for b in B}
alloc={b:max(4,round(40*share[b])) for b in B}
while sum(alloc.values())>40:alloc[max([b for b in B if alloc[b]>4],key=lambda b:alloc[b]-40*share[b])]-=1
while sum(alloc.values())<40:alloc[min(alloc,key=lambda b:alloc[b]-40*share[b])]+=1
random.seed(20261212);out=[]
for b in B:
    a=sorted([t for t in T if t['borough']==b],key=lambda t:(t['poverty_pct'],t['geoid']));n=alloc[b];step=len(a)/n;st=random.random()*step
    for i in range(n):
        t=dict(a[int(st+i*step)]);t['poverty_rank_in_borough']='%d of %d'%(int(st+i*step)+1,len(a));t['inclusion_probability']=round(n/len(a),4);out.append(t)
w=csv.DictWriter(open('phase5/street_audit_sample_v0.csv','w',newline='',encoding='utf-8'),fieldnames=list(out[0]));w.writeheader();w.writerows(out)
print('eligible tracts',len(T),'allocation',alloc)
print('sample: residents',sum(t['residents_2020'] for t in out),'known church lots',sum(t['known_church_lots'] for t in out),'poverty min/median/max',min(t['poverty_pct'] for t in out),sorted(t['poverty_pct'] for t in out)[20],max(t['poverty_pct'] for t in out))
print('all eligible: median poverty',sorted(t['poverty_pct'] for t in T)[len(T)//2],'church lots per tract',round(sum(t['known_church_lots'] for t in T)/len(T),2),'sample',round(sum(t['known_church_lots'] for t in out)/40,2))
