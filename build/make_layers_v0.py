"""Phase 4, step 4: map layers for the Layers tab, cut down and simplified for the page.
  subway lines     MTA Subway Service Lines (data.ny.gov s692-irgq): one line per service, simplified, coloured by trunk line as on the MTA map
  subway stations  MTA Subway Stations (data.ny.gov 39hk-dx4f): one point per station complex, with the daytime routes and step-free access
  public housing   NYCHA Public Housing Developments (NYC Open Data phvi-damg): development outlines and names
Inputs in raw/layers/. Output: phase4/layers_v0.json. Prints counts."""
import json,collections,sys
sys.path.insert(0,'build')
def dp(pts,tol):
    if len(pts)<3:return pts
    keep=[False]*len(pts);keep[0]=keep[-1]=True;st=[(0,len(pts)-1)]
    while st:
        a,b=st.pop();ax,ay=pts[a];bx,by=pts[b];dx,dy=bx-ax,by-ay;L=dx*dx+dy*dy;m=0;mi=-1
        for i in range(a+1,b):
            px,py=pts[i]
            if L==0:d=(px-ax)**2+(py-ay)**2
            else:
                t=max(0,min(1,((px-ax)*dx+(py-ay)*dy)/L));d=(px-ax-t*dx)**2+(py-ay-t*dy)**2
            if d>m:m=d;mi=i
        if m>tol*tol:keep[mi]=True;st+=[(a,mi),(mi,b)]
    return [p for p,k in zip(pts,keep) if k]
COL={'1':'#EE352E','2':'#EE352E','3':'#EE352E','4':'#00933C','5':'#00933C','5 Peak':'#00933C','6':'#00933C','7':'#B933AD','A':'#0039A6','C':'#0039A6','E':'#0039A6',
     'B':'#FF6319','D':'#FF6319','F':'#FF6319','M':'#FF6319','G':'#6CBE45','J':'#996633','Z':'#996633','L':'#A7A9AC','N':'#FCCC0A','Q':'#FCCC0A','R':'#FCCC0A','W':'#FCCC0A',
     'SF':'#808183','ST':'#808183','SR':'#808183','SIR':'#0039A6'}
lines=collections.defaultdict(set);n0=n1=0
for f in json.load(open('raw/layers/mta_subway_lines.geojson'))['features']:
    s=f['properties']['service'];g=f['geometry'];parts=g['coordinates'] if g['type']=='MultiLineString' else [g['coordinates']]
    for p in parts:
        n0+=len(p);q=tuple((round(x,5),round(y,5)) for x,y in dp([(c[0],c[1]) for c in p],0.00008))
        if len(q)>=2 and q[::-1] not in lines[COL[s]]:lines[COL[s]].add(q)
L=[{'c':c,'g':[[list(pt) for pt in q] for q in sorted(qs)]} for c,qs in sorted(lines.items())];n1=sum(len(q) for x in L for q in x['g'])
cx=collections.defaultdict(list)
for s in json.load(open('raw/layers/mta_subway_stations.json')):cx[s['complex_id']].append(s)
ST=[]
for k,v in sorted(cx.items(),key=lambda kv:int(kv[0])):
    routes=[];[routes.append(r) for s in v for r in s['daytime_routes'].split() if r not in routes]
    names=[];[names.append(s['stop_name']) for s in v if s['stop_name'] not in names]
    ada=min(int(s['ada']) for s in v)   # 1 only when every platform in the complex is step-free; 2 (partly) counts as not
    ST.append([round(sum(float(s['gtfs_latitude']) for s in v)/len(v),5),round(sum(float(s['gtfs_longitude']) for s in v)/len(v),5),' / '.join(names),' '.join(routes),1 if ada==1 else 0])
NY=[]
for f in json.load(open('raw/layers/nycha_developments.geojson'))['features']:
    g=f['geometry']
    if not g:continue
    polys=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']];out=[]
    for poly in polys:
        r=[[round(x,5),round(y,5)] for x,y in dp([(c[0],c[1]) for c in poly[0]],0.00006)]
        if len(r)>=4:out.append([r])
    if out:NY.append({'n':f['properties']['developmen'].title(),'g':out})
json.dump({'lines':L,'st':ST,'nycha':NY},open('phase4/layers_v0.json','w'),separators=(',',':'))
import os
print('line points',n0,'->',n1,'colours',len(L),'station complexes',len(ST),'step-free',sum(s[4] for s in ST),'developments',len(NY),'bytes',os.path.getsize('phase4/layers_v0.json'))
