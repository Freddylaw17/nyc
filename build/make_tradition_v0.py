"""Phase 3, step 3: apply the tradition codebook (build/tradition.py, phase3/tradition_codebook.md).
Outputs: phase3/lots_tradition_v0.csv (Christian-named house-of-worship lots, classified from the owner or exemption name),
         phase3/congregations_tradition_v1.csv (directory congregations, classified from the directory body).
Prints the tables used in phase3/README.md."""
import csv,collections,sys,random
sys.path.insert(0,'build');import tradition as T
C=collections.Counter
DIR={'Catholic':('Catholic','Catholic'),'Episcopal':('Episcopal & Anglican','Mainline Protestant'),'Presbyterian & Reformed':('Presbyterian & Reformed','Mainline Protestant')}
cg=list(csv.DictReader(open('phase3/congregations_v1.csv')));out=[]
for r in cg:
    g,t=DIR[r['denom_group']];out.append(dict(cong_id=r['cong_id'],name=r['name'],denom_group=g,tradition=t,body=r['denomination'],basis='directory',rule_id=''))
w=csv.DictWriter(open('phase3/congregations_tradition_v1.csv','w',newline='',encoding='utf-8'),fieldnames=list(out[0]));w.writeheader();w.writerows(out)
print('directory congregations',len(out),C(o['tradition'] for o in out))
S=[s for s in csv.DictReader(open('phase2/sites_v0.csv')) if s['bldg_class']=='M1' and s['faith_by_name']=='Christian (by name)']
rows=[]
for s in S:
    n=s['exempt_name'] or s['pluto_owner'];g,t,b,i=T.classify(n)
    rows.append(dict(bbl=s['bbl'],borough=s['borough'],nta2020=s['nta2020'],name=n,denom_group=g,tradition=t,body=b,basis='name',rule_id=i,scope_note=T.scope(n)))
w=csv.DictWriter(open('phase3/lots_tradition_v0.csv','w',newline='',encoding='utf-8'),fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
short=lambda t:t.split(':')[0]
print('lots',len(rows));print(' tradition',C(short(r['tradition']) for r in rows).most_common());print(' family',C(r['denom_group'] or '(none)' for r in rows).most_common())
print(' cannot tell detail',C(r['tradition'][:60] for r in rows if r['tradition'].startswith('Cannot')).most_common())
print(' scope notes',C(r['scope_note'][:50] for r in rows if r['scope_note']).most_common())
for b in ('Manhattan','Bronx','Brooklyn','Queens','Staten Island'):
    a=[r for r in rows if r['borough']==b];c=C(short(r['tradition']) for r in a)
    print('  %-14s %4d | '%(b,len(a))+', '.join('%s %d%%'%(k,round(100*v/len(a))) for k,v in c.most_common()))
# The hand-check sample (phase3/tradition_handcheck_sample.csv) was drawn with random.seed(20261212); random.sample(rows,100)
# from the first version of the rules and is kept as read, so it is not redrawn here.
