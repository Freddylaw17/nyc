"""Phase 4 check: the large new-housing sites (100 or more homes) with no church shown within 500 m.
For each site every other record within 500 m is counted: places not shown (one record only, or no settled name), any OpenStreetMap
place of worship, Buildings filings that state worship use, Christian-named church lots on the tax roll; and directory churches of
the same neighbourhood that have no point (address withheld or not found). The nearest church shown is measured.
Reading: "no record" = no list of any kind has a church within 500 m; "record, not shown" = a list has one, the map does not show it.
A web check of each site (phase4/housing_gaps_webcheck_v0.csv, by hand) is joined when present.
Writes phase4/housing_gaps_v0.csv and prints the summary."""
import csv,math,os,collections
rd=lambda f:list(csv.DictReader(open(f,encoding='utf-8')))
dist=lambda a,b,c,d:math.hypot((float(a)-float(c))*111320,(float(b)-float(d))*84400)
H=[r for r in rd('data/nyc_new_housing_sites.csv') if float(r['net_homes'])>=100 and r['churches_shown_within_500m']=='0']
C=rd('phase3/congregations_v2.csv');shown=[c for c in C if c['lat']];nopt=collections.Counter(c['nta2020'] for c in C if not c['lat'])
U=[u for u in rd('phase3/unconfirmed_points_v2.csv') if u['lat']]
O=[o for o in rd('phase2/osm_pofw_v0.csv') if o.get('lat') and o['fclass'].startswith('christian')]
NN={r['nta2020']:r['neighbourhood'] for r in rd('data/nyc_neighbourhoods.csv')}
D=[d for d in rd('phase2/dob_worship_v0.csv') if d['lat'] and d['dob_reading']=='worship use stated in a filing']
T=[s for s in rd('phase2/sites_v0.csv') if s['bldg_class']=='M1' and s['faith_by_name']=='Christian (by name)' and s['lat']]
W={r['address']:r for r in rd('phase4/housing_gaps_webcheck_v0.csv')} if os.path.exists('phase4/housing_gaps_webcheck_v0.csv') else {}
n=lambda L,r:sum(1 for x in L if dist(r['lat'],r['lon'],x['lat'],x['lon'])<=500)
out=[]
for r in sorted(H,key=lambda r:-float(r['net_homes'])):
    near=min(shown,key=lambda c:dist(r['lat'],r['lon'],c['lat'],c['lon']))
    a=dict(address=r['address'],borough=r['borough'],nta_name=NN.get(r['nta2020'],''),nta2020=r['nta2020'],net_homes=r['net_homes'],status=r['status'],year=r['year'],
        not_shown_places_500m=n(U,r),osm_places_of_worship_500m=n(O,r),buildings_worship_filings_500m=n(D,r),tax_roll_church_lots_500m=n(T,r),
        directory_churches_without_point_in_neighbourhood=nopt[r['nta2020']],nearest_church_shown=near['name'],nearest_church_shown_m=round(dist(r['lat'],r['lon'],near['lat'],near['lon'])))
    rec=a['not_shown_places_500m']+a['osm_places_of_worship_500m']+a['buildings_worship_filings_500m']+a['tax_roll_church_lots_500m']
    a['records_reading']='record, not shown' if rec else 'no record in any list'
    w=W.get(r['address'],{})
    a['web_check']=w.get('finding','not checked');a['web_check_churches_found']=w.get('churches_found','');a['web_check_note']=w.get('note','')
    out.append(a)
with open('phase4/housing_gaps_v0.csv','w',newline='',encoding='utf-8') as fh:
    w=csv.DictWriter(fh,fieldnames=list(out[0]));w.writeheader();w.writerows(out)
print(len(out),'sites',sum(float(a['net_homes']) for a in out),'homes',collections.Counter(a['records_reading'] for a in out),collections.Counter(a['web_check'] for a in out))
for a in out:print('%5s %-28s %-34s U%d O%d D%d T%d nopt%d  %dm %s'%(a['net_homes'],a['address'][:28],a['nta_name'][:34],a['not_shown_places_500m'],a['osm_places_of_worship_500m'],a['buildings_worship_filings_500m'],a['tax_roll_church_lots_500m'],a['directory_churches_without_point_in_neighbourhood'],a['nearest_church_shown_m'],a['web_check']))
