"""Phase 2, step 9: the tax-roll building class of every directory address that is not on a known religious lot.
Purpose: ETHICS.md rule 2 (an address on a one- to three-family or walk-up residential lot, with no religious exemption, is
treated as a home and is not published) and a point for directory rows that come with an address but no coordinates.
Reads phase2/directories_v0.csv (rows with no lot), asks the City's tax-lot table (PLUTO, data.cityofnewyork.us 64uk-42ks)
for lots with the same house number in the same ZIP, or failing that the nearest lot within 25 m of the directory's point.
Writes raw/pluto_directory_lookup.json: {"<normalised street>|<zip>": {bbl, bldgclass, lat, lon, unitsres, how}}.
Owner names are not requested. Run make_directories_v0.py, then this, then make_directories_v0.py again."""
import csv,json,os,re,sys,time,math,urllib.parse,subprocess,importlib.util,io,contextlib
spec=importlib.util.spec_from_file_location('c','build/make_catholic_v0.py');c=importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()): spec.loader.exec_module(c)
P='raw/pluto_directory_lookup.json';K=json.load(open(P)) if os.path.exists(P) else {}
def q(where):
    u='https://data.cityofnewyork.us/resource/64uk-42ks.json?'+urllib.parse.urlencode({'$select':'bbl,address,bldgclass,zipcode,latitude,longitude,unitsres','$where':where,'$limit':'400'})
    for i in range(3):
        o=subprocess.run(['curl','-sS','-m','40',u],capture_output=True,text=True).stdout
        try:return json.loads(o)
        except ValueError:time.sleep(3)
    return []
def street(a):return a.split(',')[0].strip()
def clean(s):return c.norm(re.sub(r'\s*(#|\bSTE\b|\bSUITE\b|\bAPT\b|\bFL\b|\bFLOOR\b|\bUNIT\b|\bRM\b|\bROOM\b).*$','',s.upper()))
rows=[r for r in csv.DictReader(open('phase2/directories_v0.csv',encoding='utf-8')) if not r['bbl'] and not r.get('address_withheld')]
n=0
for r in rows:
    s=street(r['address']);key=c.norm(s)+'|'+r['zip']
    if K.get(key) or not re.match(r'^\d',s):continue          # addresses not found earlier are tried again
    num=re.match(r'^[\d-]+',s).group(0);hit=None
    for num2 in dict.fromkeys([num,num.replace('-',''),(num[:-2]+'-'+num[-2:]) if r['zip'][:2]=='11' and r['zip'][:3]!='112' and '-' not in num and len(num)>=4 else num]):
        for x in q("zipcode=%s and address like '%s %%'"%(r['zip'],num2)):
            if re.sub(r'[- ]','',clean(x['address']))==re.sub(r'[- ]','',clean(s)):hit=dict(x,how='same house number and street in the same ZIP');break
        if hit:break
    if not hit and r['lat']:
        la,lo=float(r['lat']),float(r['lon']);best=None
        for x in q('latitude between %f and %f and longitude between %f and %f'%(la-.0004,la+.0004,lo-.0005,lo+.0005)):
            d=math.hypot((float(x['latitude'])-la)*111320,(float(x['longitude'])-lo)*84400)
            if d<=25 and (best is None or d<best[0]):best=(d,x)
        if best:hit=dict(best[1],how='nearest lot within 25 m of the directory\'s point')
    K[key]=dict(bbl=hit['bbl'].split('.')[0],bldgclass=hit.get('bldgclass',''),lat=hit.get('latitude',''),lon=hit.get('longitude',''),unitsres=hit.get('unitsres',''),how=hit['how']) if hit else {}
    n+=1
    if n%25==0:json.dump(K,open(P,'w'),indent=0,sort_keys=True);print(n,file=sys.stderr)
json.dump(K,open(P,'w'),indent=0,sort_keys=True)
print('addresses looked up',len(K),'found',sum(1 for v in K.values() if v))
