"""Static pages in the pattern of churchmaps.org/london/facts/ and /london/borough/, computed from New York's own files:
  facts/index.html            key facts as questions and answers (with FAQ markup)
  borough/index.html          the five boroughs side by side
  borough/<name>/index.html   one page per borough: figures, neighbourhood table, churches shown
Every figure is computed here from phase3/congregations_v2.csv, phase4/nta_more_v0.csv, phase4/nta_acs_v0.csv, phase2/nta_v0.csv and phase5/coverage_v2.csv.
No figure for the share of residents who are Christian is given: the U.S. census does not ask, and modelled figures are not quoted as counts."""
import csv,json,collections,html,os,re,sys
sys.path.insert(0,'build')
DATE='15 December 2026';ISO='2026-12-15';BASE='https://churchmaps.org/nyc/';E=html.escape
rows=list(csv.DictReader(open('phase3/congregations_v2.csv',encoding='utf-8')))
more={r['nta2020']:r for r in csv.DictReader(open('phase4/nta_more_v0.csv'))};acs={r['nta2020']:r for r in csv.DictReader(open('phase4/nta_acs_v0.csv'))};n0={r['nta2020']:r for r in csv.DictReader(open('phase2/nta_v0.csv'))}
cov={r['area']:r for r in csv.DictReader(open('phase5/coverage_v2.csv'))}
# a neighbourhood's borough is the one the city's NTA file gives (as on the map), so Kingsbridge-Marble Hill and Rikers Island count in the Bronx
for ft in json.load(open('raw/nta2020.geojson'))['features']:n0[ft['properties']['nta2020']]['borough']=ft['properties']['boroname']
BORO=['Bronx','Brooklyn','Manhattan','Queens','Staten Island'];f=lambda v:float(v) if v not in('',None) else None
N=len(rows);ND=sum(r['tier']=='official directory' for r in rows);NS=N-ND
B={}
for b in BORO:
    nt=[g for g in n0 if n0[g]['borough']==b];res=[g for g in nt if n0[g]['residential']=='1'];pop=sum(float(n0[g]['pop_2020'] or 0) for g in nt)
    def wmean(src,col,gs=res):
        s=w=0
        for g in gs:
            v=f(src[g].get(col));p=float(n0[g]['pop_2020'] or 0)
            if v is not None and p:s+=v*p;w+=p
        return s/w if w else None
    ch=[r for r in rows if r['borough']==b];c=cov[b];rc=int(c['religion_census_2020'])
    B[b]=dict(pop=pop,ch=ch,n=len(ch),nd=sum(r['tier']=='official directory' for r in ch),per=len(ch)/pop*1e4,rc=rc,cover=100*len(ch)/rc,res=res,
        one=sum(int(more[g]['one_record_places']) for g in nt),fb=wmean(acs,'foreign_born_pct'),pov=wmean(acs,'below_poverty_pct'),u18=wmean(more,'under_18_pct'),rent=wmean(more,'renter_households_pct'),
        hisp=wmean(n0,'hispanic_pct',nt),blk=wmean(n0,'black_nh_pct',nt),asn=wmean(n0,'asian_nh_pct',nt),wht=wmean(n0,'white_nh_pct',nt),
        homes=sum(int(more[g]['homes_2020'] or 0) for g in nt),newh=sum(int(more[g]['net_homes_2021_2025'] or 0) for g in nt),
        lo=[more[g]['nta_name'] for g in res if more[g]['church_count_class']=='low on both'],hi=[more[g]['nta_name'] for g in res if more[g]['church_count_class']=='high on both'])
POP=sum(B[b]['pop'] for b in BORO);RC=int(cov['New York City']['religion_census_2020']) if 'New York City' in cov else sum(B[b]['rc'] for b in BORO)
lang=collections.Counter(x for r in rows for x in r['language_community'].split('; ') if x)
CSS='''*{box-sizing:border-box}body{margin:0;font:16px/1.6 Inter,-apple-system,"Segoe UI",sans-serif;color:#17192a;background:#f7f7fb}
main{max-width:860px;margin:0 auto;padding:20px 16px 48px}a{color:#3b2a8f}nav.crumbs{font-size:14px;color:#5d6278}
h1{font-size:28px;line-height:1.25;margin:8px 0 4px}h2{font-size:20px;margin:28px 0 8px}h3{font-size:16px;margin:18px 0 4px}.lead{font-size:18px}
.kpi{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin:16px 0}.kpi div{background:#fff;border:1px solid #d9dce6;border-radius:12px;padding:10px 12px}
.kpi b{display:block;font-size:24px}.kpi span{font-size:13px;color:#5d6278}.btn{display:inline-block;background:#3b2a8f;color:#fff;text-decoration:none;border-radius:999px;padding:10px 18px;font-weight:600;margin:6px 8px 6px 0}
.btn.alt{background:#fff;color:#3b2a8f;border:1px solid #3b2a8f}
table{width:100%;border-collapse:collapse;background:#fff;font-size:14px}th,td{text-align:left;padding:6px 8px;border-bottom:1px solid #e5e8f0;vertical-align:top}th{background:#eef0f4}
.note{font-size:14px;color:#5d6278}footer{margin-top:32px;font-size:14px;color:#5d6278}.tw{overflow-x:auto}'''
FORM='https://docs.google.com/forms/d/e/1FAIpQLSdaLDKCJtkuvz92Xxd69RItHqAGXkJtExk556lm7zQhsX7q_A/viewform'
FOOT='<footer>Data: <a href="%s">New York church map</a> (ODbL) · <a href="%sdata/nyc_churches.csv">download churches CSV</a> · <a href="%sdata/nyc_neighbourhoods.csv">neighbourhoods CSV</a> · <a href="%s" target="_blank" rel="noopener">Report a correction</a> · Made by <a href="https://linktr.ee/freddylaw">Freddy Law</a></footer>'%(BASE,BASE,BASE,FORM)
CAVEAT='A sourced directory with stated gaps, not a census: the map shows churches with a public source, about %d%% of the %s congregations counted by the 2020 U.S. Religion Census.'%(round(100*N/RC),format(RC,','))
def page(path,title,desc,crumbs,body,extra=None):
    url=BASE+path;g=[{"@type":"WebPage","url":url,"name":title,"description":desc,"inLanguage":"en","dateModified":ISO,"isPartOf":{"@type":"WebSite","name":"Church Maps","url":"https://churchmaps.org/"},"author":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"}}]+(extra or [])
    h='<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">\n<title>%s</title>\n<meta name="description" content="%s">\n<link rel="canonical" href="%s">\n'%(E(title),E(desc),url)
    h+='<meta property="og:type" content="website"><meta property="og:site_name" content="Church Maps">\n<meta property="og:title" content="%s"><meta property="og:description" content="%s">\n<meta property="og:url" content="%s"><meta property="og:image" content="https://churchmaps.org/nyc.jpg">\n<meta name="twitter:card" content="summary_large_image">\n'%(E(title),E(desc),url)
    h+='<script type="application/ld+json">'+json.dumps({"@context":"https://schema.org","@graph":g},ensure_ascii=False).replace('</','<\\/')+'</script>\n<style>'+CSS+'</style></head>\n<body><main>\n<nav class="crumbs">'+' › '.join(crumbs)+'</nav>\n'+body+'\n'+FOOT+'\n</main></body></html>\n'
    os.makedirs(os.path.dirname(path+'index.html') or '.',exist_ok=True);open(path+'index.html','w',encoding='utf-8').write(h)
HOME='<a href="https://churchmaps.org/">Church Maps</a>';NY='<a href="%s">New York</a>'%BASE
slug=lambda b:b.lower().replace(' ','-')
# ---------------- key facts
byn=sorted(BORO,key=lambda b:-B[b]['n']);byp=sorted(BORO,key=lambda b:B[b]['per'])
lo=[r for r in more.values() if r['church_count_class']=='low on both'];hi=[r for r in more.values() if r['church_count_class']=='high on both']
grow=sorted([r for r in more.values() if r['residential']=='1' and r['net_homes_2021_2025_per_100']!=''],key=lambda r:-float(r['net_homes_2021_2025_per_100']))[:3]
topl=[(k,v) for k,v in lang.most_common() if k!='English' and not k.startswith('Chinese (')][:6]
QA=[('How many churches are on the New York map?','The map shows %s churches with a public source across New York City\'s 5 boroughs and 197 residential neighbourhoods (data updated %s): %s from the churches\' own denominational directories and one Chinese community directory, and %s confirmed by two independent public records.'%(format(N,','),DATE,format(ND,','),format(NS,','))),
 ('Is that every church in New York City?','No. The 2020 U.S. Religion Census counted at least %s Christian congregations in the city, and that count is itself incomplete. The map shows about %d%% of that number. Churches that rent or share space and belong to no body with a public directory are the ones most often missing.'%(format(RC,','),round(100*N/RC))),
 ('Which borough has the most churches on the map?','%s (%s), then %s (%s) and %s (%s).'%(byn[0],format(B[byn[0]]['n'],','),byn[1],format(B[byn[1]]['n'],','),byn[2],format(B[byn[2]]['n'],','))),
 ('Which borough has the fewest churches shown per person?','%s: %s churches shown for %s residents, %.1f per 10,000 people. The most is %s (%.1f). Coverage differs by borough, from %d%% of the Religion Census count in %s to %d%% in %s, so part of this difference is a difference in the records.'%(byp[0],format(B[byp[0]]['n'],','),format(round(B[byp[0]]['pop']),','),B[byp[0]]['per'],byp[-1],B[byp[-1]]['per'],round(min(B[b]['cover'] for b in BORO)),min(BORO,key=lambda b:B[b]['cover']),round(max(B[b]['cover'] for b in BORO)),max(BORO,key=lambda b:B[b]['cover']))),
 ('How many residents are there for each church shown?','About %s: %s residents (2020 census) and %s churches shown. With every congregation counted the figure would be lower.'%(format(round(POP/N,-1),',.0f'),format(round(POP),','),format(N,','))),
 ('What share of New Yorkers are Christian?','The map gives no figure. The United States census does not ask about religion, and this project does not quote modelled estimates as counts.'),
 ('Is there a Church Presence Gap Index for New York, as for London?','No. London\'s index needs a census religion figure and a near-complete church list, and New York has neither. Instead each neighbourhood has two church counts per 10,000 residents: a lower one (churches shown) and an upper one (adding places of worship seen in one record only). %d neighbourhoods are in the lowest quarter on both counts and %d are in the highest quarter on both.'%(len(lo),len(hi))),
 ('Which neighbourhoods have few churches on both counts?','%d of 197, for example %s. A low count is a fact about the records and the neighbourhood together, not proof of a gap: some of these areas are centres of other faiths, and both counts miss churches with no public record.'%(len(lo),', '.join(sorted(r['nta_name'] for r in lo if float(r['listed_per_10k'])<=0.7)[:6]))),
 ('Which languages and communities do the churches name?','%d of the %s churches carry a language or community tag, from a directory or from the church\'s own name. The largest after English are %s. These are minimum counts: most directories publish no language.'%(sum(1 for r in rows if r['language_community']),format(N,','),', '.join('%s (%d)'%x for x in topl))),
 ('Where are homes being added fastest, and are there churches there?','%s added %.0f new homes for every 100 it had in 2020 (2021 to 2025), then %s (%.0f) and %s (%.0f). The map shows %d, %d and %d churches there.'%(grow[0]['nta_name'],float(grow[0]['net_homes_2021_2025_per_100']),grow[1]['nta_name'],float(grow[1]['net_homes_2021_2025_per_100']),grow[2]['nta_name'],float(grow[2]['net_homes_2021_2025_per_100']),int(grow[0]['listed_churches']),int(grow[1]['listed_churches']),int(grow[2]['listed_churches']))),
 ('How reliable are the churches shown from records alone?','Less reliable than directory entries. In a check of 100 record-based rows drawn at random (12 December 2026), 9 had the wrong place or name, 17 had the wrong family label and 15 could not be confirmed online. Read these rows as leads, about three in four right.'),
 ('Does the map show attendance or finances?','No. American churches do not file public accounts and almost none publish attendance. The map does not estimate either.'),
 ('Where does the data come from?','Denominational directories, a Chinese community church directory, the New York City tax roll and Buildings Department filings, IRS registrations, OpenStreetMap, the U.S. Census Bureau (2020 census and American Community Survey 2020–2024), the CDC/ATSDR Social Vulnerability Index, the Department of City Planning Housing Database, the MTA and NYCHA. The data is open under the ODbL; the method and code are on GitHub.')]
t='New York City churches: key facts and figures (%s) | Church Maps'%DATE
d='%s churches with a public source across New York City\'s 5 boroughs and 197 neighbourhoods, about %d%% of the congregations counted in 2020. %s has the most (%s).'%(format(N,','),round(100*N/RC),byn[0],format(B[byn[0]]['n'],','))
body='<h1>New York City churches: key facts and figures</h1>\n<p class="note">Data updated %s. Every figure on this page is computed from the map\'s open data.<br>Please cite: Freddy Law, <i>New York Churches and New York Data</i>, churchmaps.org/nyc. Quote the total as "churches with a public source", not as the number of churches in New York.</p>\n'%DATE
body+=''.join('<h2>%s</h2><p>%s</p>'%(E(q),E(a)) for q,a in QA)
body+='\n<p><a class="btn" href="%s">Open the map</a><a class="btn alt" href="%s#v=find">Findings</a><a class="btn alt" href="%sborough/">All 5 boroughs</a></p>'%(BASE,BASE,BASE)
page('facts/',t,d,[HOME,NY,'Key facts'],body,[{"@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in QA]}])
# ---------------- boroughs index
t='Churches in New York City\'s 5 boroughs, compared | Church Maps'
d='%s has the most churches on the map (%s) and %s the most per 10,000 residents (%.1f). %s churches with a public source across 197 neighbourhoods.'%(byn[0],format(B[byn[0]]['n'],','),byp[-1],B[byp[-1]]['per'],format(N,','))
body='<h1>Churches in New York City\'s 5 boroughs</h1>\n<p class="lead">%s</p>\n<p class="note">Ranked by churches shown per 10,000 people, fewest first: churches on the map ÷ 2020 census residents × 10,000. "Share of 2020 count" is churches shown as a share of the congregations the 2020 U.S. Religion Census counted in that borough: where it is lower, more churches are missing from the map. %s</p>\n'%(E(d),E(CAVEAT))
body+='<div class="tw"><table><tr><th>Rank</th><th>Borough</th><th>Churches shown</th><th>Residents 2020</th><th>Per 10,000</th><th>Share of 2020 count</th><th>Born outside the U.S.</th><th>Below poverty line</th><th>Few churches on both counts</th></tr>'
for i,b in enumerate(byp,1):
    x=B[b];body+='<tr><td>%d</td><td><a href="%sborough/%s/">%s</a></td><td>%s</td><td>%s</td><td>%.1f</td><td>%d%%</td><td>%.0f%%</td><td>%.0f%%</td><td>%d of %d neighbourhoods</td></tr>'%(i,BASE,slug(b),b,format(x['n'],','),format(round(x['pop']),','),x['per'],round(x['cover']),x['fb'],x['pov'],len(x['lo']),len(x['res']))
body+='</table></div>\n<p class="note">Born outside the United States and poverty are neighbourhood figures (American Community Survey 2020–2024) averaged, weighted by residents.</p>\n<p><a class="btn" href="%s">Open the map</a><a class="btn alt" href="%sfacts/">Key facts</a></p>\n<p class="note">Sources and method: <a href="https://github.com/Freddylaw17/nyc">github.com/Freddylaw17/nyc</a>.</p>'%(BASE,BASE)
page('borough/',t,d,[HOME,NY,'Boroughs'],body)
# ---------------- one page per borough
ordn=lambda k:'%d%s'%(k,'th' if 10<=k%100<=20 else {1:'st',2:'nd',3:'rd'}.get(k%10,'th'))
for b in BORO:
    x=B[b];rk=byp.index(b)+1
    lead='%s has %s churches on the map and %s residents (2020 census): %.1f churches shown per 10,000 people, %s of the 5 boroughs. %s are on a denominational or community directory and %s are confirmed by two public records. That is about %d%% of the %s congregations the 2020 U.S. Religion Census counted in the borough.'%(b,format(x['n'],','),format(round(x['pop']),','),x['per'],'the fewest' if rk==1 else 'the most' if rk==len(BORO) else 'the '+ordn(rk)+' fewest',format(x['nd'],','),format(x['n']-x['nd'],','),round(x['cover']),format(x['rc'],','))
    body='<h1>Churches in %s</h1>\n<p class="lead">%s</p>\n'%(E(b),E(lead))
    body+='<div class="kpi"><div><b>%s</b><span>churches on the map</span></div><div><b>%.1f</b><span>per 10,000 people · rank %d of 5 (1 = fewest)</span></div><div><b>%s</b><span>residents of its neighbourhoods, 2020 census · %d neighbourhoods</span></div><div><b>%d%%</b><span>of the 2020 Religion Census count (%s)</span></div><div><b>%s</b><span>more places seen in one record only: counted, not shown</span></div><div><b>%.0f%%</b><span>born outside the United States</span></div></div>\n'%(format(x['n'],','),x['per'],rk,format(round(x['pop']),','),len(x['res']),round(x['cover']),format(x['rc'],','),format(x['one'],','),x['fb'])
    body+='<p class="note">%s Method: <a href="https://github.com/Freddylaw17/nyc">github.com/Freddylaw17/nyc</a>.</p>\n'%E(CAVEAT)
    body+='<h2>Who lives in %s</h2><div class="tw"><table><tr><th>Measure</th><th>%s</th><th>New York City</th></tr>'%(E(b),E(b))
    tot=lambda k:sum(B[c][k]*B[c]['pop'] for c in BORO)/POP
    for lab,k in (('Hispanic or Latino (2020 census)','hisp'),('Black, not Hispanic','blk'),('Asian, not Hispanic','asn'),('White, not Hispanic','wht'),('Born outside the United States (ACS 2020–2024)','fb'),('Below the poverty line','pov'),('Aged under 18','u18'),('Households that rent','rent')):
        body+='<tr><td>%s</td><td>%.0f%%</td><td>%.0f%%</td></tr>'%(lab,x[k],tot(k))
    body+='<tr><td>New homes 2021–2025 per 100 homes in 2020</td><td>%.1f</td><td>%.1f</td></tr></table></div><p class="note">Survey figures are neighbourhood estimates averaged, weighted by residents. New homes: Department of City Planning Housing Database, homes completed less homes demolished.</p>\n'%(100*x['newh']/x['homes'],100*sum(B[c]['newh'] for c in BORO)/sum(B[c]['homes'] for c in BORO))
    fam=collections.Counter(r['denom_group'] for r in x['ch']);lg=collections.Counter(l for r in x['ch'] for l in r['language_community'].split('; ') if l and l!='English' and not l.startswith('Chinese ('))
    body+='<h2>Churches shown in %s, by family</h2><p>%s.</p>'%(E(b),E('; '.join('%s %d'%kv for kv in fam.most_common())))
    if lg:body+='<h3>Languages and communities named</h3><p>%s. Minimum counts: most directories publish no language.</p>'%E('; '.join('%s %d'%kv for kv in lg.most_common(12)))
    body+='<h2>Neighbourhoods of %s</h2><p class="note">Two counts per 10,000 residents: churches shown (lower) and churches plus places seen in one record only (upper). "Few on both" and "many on both" mean the lowest or highest quarter of the city\'s 197 neighbourhoods on both counts.</p>'%E(b)
    body+='<div class="tw"><table><tr><th>Neighbourhood</th><th>Residents 2020</th><th>Churches shown</th><th>One-record places</th><th>Lower count per 10,000</th><th>Upper count per 10,000</th><th>Reading</th></tr>'
    for g in sorted(x['res'],key=lambda g:(float(more[g]['listed_per_10k'] or 0),more[g]['nta_name'])):
        m=more[g];body+='<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>'%(E(m['nta_name']),format(int(float(n0[g]['pop_2020'])),','),m['listed_churches'],m['one_record_places'],m['listed_per_10k'],m['listed_plus_one_record_per_10k'],{'low on both':'few on both','high on both':'many on both'}.get(m['church_count_class'],''))
    body+='</table></div>\n<p><a class="btn" href="%s#b=%s">Open %s on the map</a><a class="btn alt" href="%sborough/">All 5 boroughs</a></p>\n'%(BASE,b.replace(' ','+'),E(b),BASE)
    body+='<h2>Churches in %s (%s)</h2><p class="note">Each church is listed in the borough given in the data. Names link to the church on the map. "Directory" means the body\'s own public list; "two records" means two independent public records agree.</p>'%(E(b),format(x['n'],','))
    body+='<div class="tw"><table><tr><th>Church</th><th>Family</th><th>Neighbourhood</th><th>Evidence</th></tr>'
    for r in sorted(x['ch'],key=lambda r:r['name'].lower()):
        nm=E(r['name'])+((' <span lang="zh-Hant">'+E(r['name_local'])+'</span>') if r.get('name_local') else '')
        body+='<tr><td><a href="%s#c=%s">%s</a></td><td>%s</td><td>%s</td><td>%s</td></tr>'%(BASE,r['cong_id'],nm,E(r['denom_group']),E(r['nta_name'] or 'ZIP '+r['zip']),'directory' if r['tier']=='official directory' else 'two records')
    body+='</table></div>'
    t='Churches in %s, New York: %s on the map, by neighbourhood | Church Maps'%(b,format(x['n'],','))
    d='%s churches with a public source in %s, %.1f per 10,000 residents, with a table of its %d neighbourhoods and the full list.'%(format(x['n'],','),b,x['per'],len(x['res']))
    page('borough/%s/'%slug(b),t,d,[HOME,NY,'<a href="%sborough/">Boroughs</a>'%BASE,b],body)
print('city',N,ND,NS,'pop',round(POP),'RC',RC)
for b in BORO:print(' %-14s n %4d pop %8d per10k %.1f cover %3d%% one-record %3d low %2d high %2d'%(b,B[b]['n'],B[b]['pop'],B[b]['per'],B[b]['cover'],B[b]['one'],len(B[b]['lo']),len(B[b]['hi'])))
print('pages written: facts/, borough/ and',len(BORO),'borough pages')
